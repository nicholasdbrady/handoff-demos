"""Verify that static replay and Slidev exports cannot dispatch runtime operations."""

import argparse
import hashlib
import json

from playwright.sync_api import sync_playwright


parser = argparse.ArgumentParser()
parser.add_argument("--export", action="store_true", help="Check print/export mode on the live deck instead of static preview.")
args = parser.parse_args()
origin = "http://127.0.0.1:3087" if args.export else "http://127.0.0.1:3088"
suffix = "?print=true" if args.export else ""

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    try:
        context = browser.new_context()
        context.add_init_script("localStorage.setItem('slidev-wake-lock', 'false')")
        page = context.new_page()
        calls = []
        page.on("request", lambda request: calls.append(request.url) if "/demo-api/" in request.url else None)
        for slide, button in [(1, "Open the transcription app"), (3, "Live comparison"),
                              (5, "Live comparison"), (8, "Return to the recording app")]:
            page.goto(f"{origin}/{slide}{suffix}", wait_until="networkidle")
            assert page.get_by_role("button", name=button, exact=True).is_disabled(), f"Live control enabled on slide {slide}"
        if args.export:
            page.goto(f"{origin}/print?print=true", wait_until="networkidle")
            controls = page.get_by_role("button", name="Live comparison", exact=True, include_hidden=True).all()
            assert len(controls) == 2 and all(control.is_disabled() for control in controls), "PDF print page enables live controls"
            page.goto(f"{origin}/export", wait_until="networkidle")
        else:
            response = context.request.get(f"{origin}/demo-api/health")
            assert "text/html" in response.headers.get("content-type", ""), "Static preview inherited the runtime proxy"
            manifest = context.request.get(f"{origin}/captures/manifest.json").json()
            captures = [capture for demo in manifest["demos"] for capture in demo["captures"]]
            for capture in captures:
                receipt_response = context.request.get(origin + capture["receipt"])
                assert receipt_response.ok, "Bundled receipt is missing"
                receipt = receipt_response.json()
                if capture["model"].startswith("MAI-"):
                    assert receipt["model"] == capture["model"]
                    assert receipt["input_sha256"] == capture["fixtureSha256"]
                    assert receipt["started_utc"] == capture["capturedAt"]
                    assert receipt["state"] == "CAPTURED VERIFIED"
                elif capture["model"] == "Microsoft-Decision-1.1 + gpt-6-luna":
                    assert receipt["execution"] == "CAPTURED"
                    assert receipt["source_execution"] == "LIVE INFERENCE"
                    assert receipt["captured_at"] == capture["capturedAt"]
                    assert receipt["receipt"]["sha256"] == capture["fixtureSha256"]
                    assert receipt["receipt"]["same_bytes"] is True
                    assert {lane["model"].lower() for lane in receipt["receipt"]["results"]} == {"microsoft-decision-1.1", "gpt-6-luna"}
                    image = context.request.get(origin + receipt["input_asset"])
                    assert image.ok and hashlib.sha256(image.body()).hexdigest() == capture["fixtureSha256"]
                elif capture["model"] == "Microsoft-Decision-1.1 + gpt-6.1-terra":
                    assert receipt["execution"] == "CAPTURED"
                    assert receipt["source_execution"] == "LIVE INFERENCE"
                    assert receipt["captured_at"] == capture["capturedAt"]
                    assert receipt["results"]["run"]["fixture_hash"] == capture["fixtureSha256"]
                    assert receipt["status"]["start_skew_ms"] <= 1
                    lanes = {lane["id"]: lane for lane in receipt["status"]["lanes"]}
                    assert set(lanes) == {"a", "b"}
                    assert receipt["reset"]["state"] == "IDLE" and receipt["reset"]["viewer_windows_after"] == 0
                    if receipt["stop"]:
                        assert receipt["stop"]["http"] == 202 and receipt["status"]["state"] == "STOPPED"
                        assert all(lane["verified"] is None for lane in lanes.values())
                    else:
                        assert receipt["status"]["state"] == "COMPLETE"
                        assert all(lane["verified"] is True for lane in lanes.values())
                if capture.get("media"):
                    media = context.request.get(origin + capture["media"])
                    assert media.ok and media.headers.get("content-type", "").startswith(capture["mediaType"] + "/")
            for width, height in [(1280, 720), (1920, 1080)]:
                for theme in ["light", "dark"]:
                    page.set_viewport_size({"width": width, "height": height})
                    page.emulate_media(color_scheme=theme)
                    page.goto(f"{origin}/10", wait_until="networkidle")
                    page.locator(".evidence-row").last.wait_for()
                    page.wait_for_function("document.getAnimations().every(animation => animation.playState !== 'running')")
                    page.evaluate("document.fonts.ready")
                    overflow = page.locator(".slidev-layout:visible").first.evaluate("""root => {
                        const box = root.getBoundingClientRect();
                        return [...root.querySelectorAll('h1,h2,p,button')].filter(el => {
                            if (!el.checkVisibility()) return false;
                            const r = el.getBoundingClientRect();
                            return r.right > box.right + 2 || r.bottom > box.bottom + 2;
                        }).map(el => el.textContent.trim());
                    }""")
                    assert not overflow, f"Captured evidence overflows at {width}/{theme}: {overflow}"
            for capture in captures:
                prefix = "Play captured" if capture.get("media") else "Inspect captured"
                opener = page.get_by_role("button", name=f"{prefix}: {capture['title']}", exact=True)
                opener.focus()
                page.keyboard.press("Enter")
                page.wait_for_function("document.activeElement.textContent.trim() === 'Close playback'")
                assert page.get_by_text("CAPTURED", exact=True).is_visible()
                page.keyboard.press("Tab")
                assert page.evaluate("!!document.activeElement.closest('.capture-player')"), "Playback focus moved behind the player"
                if capture.get("mediaType") == "video":
                    page.wait_for_function("() => document.querySelector('.capture-player video')?.readyState >= 1")
                    video = page.locator(".capture-player video")
                    assert video.evaluate("v => Number.isFinite(v.duration) && v.duration > 0")
                    video.evaluate("async v => { v.muted = true; await v.play(); }")
                    page.wait_for_function("document.querySelector('.capture-player video').currentTime > 0.3")
                    assert video.evaluate("v => !v.error && v.getVideoPlaybackQuality().totalVideoFrames > 0")
                    page.keyboard.press("Escape")
                elif not capture.get("media"):
                    assert page.get_by_text("Receipt-only capture.", exact=False).is_visible()
                    page.get_by_role("button", name="Close playback", exact=True).click()
                else:
                    page.get_by_role("button", name="Close playback", exact=True).click()
                assert opener.evaluate("el => el === document.activeElement"), "Playback did not return focus to its opener"
        assert not calls, "Replay/export called the runtime"
        result = {"mode": "EXPORT REPLAY" if args.export else "STATIC REPLAY", "live_controls_disabled": 4, "runtime_requests": len(calls)}
        if not args.export:
            result["runtime_proxy"] = False
            result["captures_verified"] = len(captures)
        print(json.dumps(result))
    finally:
        browser.close()
