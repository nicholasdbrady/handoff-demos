"""Isolated UI checks. All intercepted demo results are OFFLINE FIXTURE, never live evidence."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:3087")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--functional-only", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    issues = []
    screenshots = []
    commands = []
    state = {"value": "UNAVAILABLE", "viewer": False, "outage": False}

    def check(condition, message):
        if not condition:
            issues.append(message)

    def status():
        return {
            "api_version": "1",
            "state": state["value"],
            "execution": "OFFLINE FIXTURE",
            "task": "UI test only: find a fictional blue notebook, add two, fill dummy shipping fields, and stop at review. Never place an order.",
            "run_id": "offline-ui-test",
            "setup_ms": None,
            "start_skew_ms": None,
            "blockers": [{"code": "offline_ui_test", "detail": "No cloud calls in this test."}],
            "lanes": [
                {
                    "id": lane,
                    "model": {"b": "Microsoft-Decision-1.1 + gpt-6.1-terra", "a": "gpt-6.1-terra"}[lane],
                    "state": state["value"],
                    "execution": "OFFLINE FIXTURE",
                    "elapsed_ms": None,
                    "terra_calls": None,
                    "decision_calls": None,
                    "browser_calls": None,
                    "verified": None,
                    "viewer_available": state["viewer"],
                    "viewer_state": "available" if state["viewer"] else "none",
                    "events": [{"t": "0", "kind": "test", "summary": "UI test only. No browser action executed."}],
                }
                for lane in ["a", "b"]
            ],
        }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            fixture_page = browser.new_page(viewport={"width": 1024, "height": 640})
            fixture_page.set_content("""
                <body style="margin:0;padding:64px;background:#f4f6f8;color:#101820;font:24px sans-serif">
                <h1>OFFLINE UI TEST INPUT</h1><p>This picture tests layout, not a model.</p>
                <section style="margin-top:60px;background:white;border:1px solid #c8d0d8;padding:32px">
                <h2>Fictional cart</h2><p>Notebook &nbsp; Blue &nbsp; Quantity 2</p>
                <p>Review details are partially obscured.</p></section></body>
            """)
            image = fixture_page.screenshot()
            fixture_page.close()
            sha = hashlib.sha256(image).hexdigest()
            fixture = {
                "id": "ui-test", "title": "UI test: ambiguous review", "bytes": len(image),
                "sha256": sha, "width": 1024, "height": 640,
                "image_url": "/images/fixtures/ui-test.png", "question": "Is the review state visible?",
                "choices": [{"id": "yes", "label": "Yes"}, {"id": "no", "label": "No"}, {"id": "unclear", "label": "Unclear"}],
            }

            def route_runtime(route):
                path = urlparse(route.request.url).path.removeprefix("/demo-api")
                if state["outage"]:
                    route.abort("connectionrefused")
                    return
                if path == "/images/fixtures/ui-test.png":
                    route.fulfill(content_type="image/png", body=image)
                    return
                if path == "/images/fixtures":
                    body = {"api_version": "1", "fixtures": [fixture]}
                elif path == "/images/run":
                    commands.append(path)
                    body = {
                        "api_version": "1", "fixture_id": "ui-test", "sha256": sha, "same_bytes": True,
                        "results": [
                            {"lane": "decision", "model": "Microsoft-Decision-1.1", "execution": "OFFLINE FIXTURE",
                             "answer": None, "valid": True, "correct": None, "abstained": True},
                            {"lane": "luna", "model": "gpt-6-luna", "execution": "ERROR",
                             "answer": None, "valid": False, "correct": None, "abstained": False},
                        ],
                    }
                elif path == "/browser/status":
                    body = status()
                elif path in ["/browser/run", "/browser/stop", "/browser/reset", "/browser/prepare"]:
                    commands.append(path)
                    check(route.request.post_data in (None, ""), f"{path}: unexpected body")
                    state["value"] = {
                        "/browser/run": "RUNNING", "/browser/stop": "STOPPED",
                        "/browser/reset": "IDLE", "/browser/prepare": "READY",
                    }[path]
                    body = status()
                elif path == "/browser/viewer":
                    commands.append(path)
                    body = {"api_version": "1", "opened": False}
                else:
                    issues.append(f"Unexpected runtime route: {path}")
                    route.fulfill(status=404, json={"error": "OFFLINE_TEST_ROUTE_MISSING"})
                    return
                route.fulfill(json=body)

            def capture(page, name):
                layout = page.locator(".slidev-layout:visible").first
                page.wait_for_function("document.getAnimations().every(animation => animation.playState !== 'running')")
                page.evaluate("document.fonts.ready")
                overflow = layout.evaluate("""root => {
                    const box = root.getBoundingClientRect();
                    return [...root.querySelectorAll('h1,h2,h3,p,li,button,select,summary,img,output,dt,dd')].filter(el => {
                        if (!el.checkVisibility()) return false;
                        const r = el.getBoundingClientRect();
                        return r.width && r.height && (r.right > box.right + 2 || r.bottom > box.bottom + 2 || r.left < box.left - 2 || r.top < box.top - 2);
                    }).map(el => ({tag:el.tagName,text:el.textContent?.trim().slice(0,90),bottom:Math.round(el.getBoundingClientRect().bottom),right:Math.round(el.getBoundingClientRect().right)}));
                }""")
                if overflow:
                    issues.append({"capture": name, "overflow": overflow})
                if not args.functional_only:
                    path = args.output / f"offline-{name}.png"
                    page.screenshot(path=str(path))
                    screenshots.append(str(path))

            for width, height in ([] if args.functional_only else [(1280, 720), (1920, 1080)]):
                for theme in ["light", "dark"]:
                    context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme)
                    context.add_init_script("localStorage.setItem('slidev-wake-lock', 'false')")
                    context.route("**/demo-api/**", route_runtime)
                    page = context.new_page()
                    page.on("pageerror", lambda error: issues.append(f"Browser exception: {error}"))
                    for slide in range(1, 12):
                        page.goto(f"{args.url}/{slide}", wait_until="networkidle")
                        check(page.locator("html").evaluate("el => el.classList.contains('dark')") == (theme == "dark"), f"Theme mismatch: {theme}")
                        capture(page, f"{width}-{theme}-{slide:02d}")
                    context.close()

            context = browser.new_context(viewport={"width": 1280, "height": 720})
            context.add_init_script("localStorage.setItem('slidev-wake-lock', 'false')")
            context.route("**/demo-api/**", route_runtime)
            context.route("**/captures/manifest.json", lambda route: route.fulfill(json={
                "schemaVersion": 1,
                "updatedAt": "2026-12-07T00:00:00Z",
                "demos": [
                    {"id": demo_id, "title": title, "readiness": "BLOCKED",
                     "detail": "OFFLINE UI TEST: captures intentionally unavailable.", "captures": []}
                    for demo_id, title in [
                        ("image-decisions", "Image decisions"),
                        ("browser-comparison", "Browser automation comparison"),
                        ("mai-transcription", "Live and fast transcription"),
                    ]
                ],
            }))
            context.route("http://127.0.0.1:7867/**", lambda route: route.fulfill(
                content_type="text/html", body="<title>OFFLINE recording-window lifecycle test</title><p>No microphone access.</p>"))
            page = context.new_page()
            page.on("pageerror", lambda error: issues.append(f"Browser exception: {error}"))
            page.goto(f"{args.url}/3", wait_until="networkidle")
            page.get_by_role("button", name="Run both models").click()
            page.get_by_text("abstained", exact=True).wait_for()
            check(page.get_by_text("ERROR", exact=True).first.is_visible(), "Partial image failure was hidden")
            capture(page, "image-partial-error")
            page.get_by_role("button", name="Captured results", exact=True).click()
            page.get_by_text("BLOCKED", exact=True).wait_for()
            check(page.get_by_text("BLOCKED", exact=True).is_visible(), "Missing capture was presented as available")
            capture(page, "image-no-capture")

            state["value"] = "READY"
            page.goto(f"{args.url}/5", wait_until="networkidle")
            check(page.locator(".browser-lane h2").all_text_contents() == ["Decision-1.1 + Terra", "Terra"], "Lane order is wrong")
            check(page.get_by_role("button", name="Run both", exact=True).is_disabled(), "Run enabled without observable viewers")
            for side in ["left", "right"]:
                expect(page.get_by_role("button", name=f"Open {side} Live View", exact=True)).to_be_enabled()
            state["viewer"] = True
            expect(page.get_by_role("button", name="Run both", exact=True)).to_be_enabled()
            for side in ["left", "right"]:
                check(page.get_by_role("button", name=f"Open {side} Live View", exact=True).is_disabled(), "Open viewer could be opened again")
            page.get_by_role("button", name="Run both", exact=True).click()
            page.get_by_role("button", name="Stop both", exact=True).wait_for(state="visible")
            page.wait_for_function("document.querySelector('.browser-lane .state-label')?.textContent === 'RUNNING'")
            check(page.get_by_role("button", name="Run both", exact=True).is_disabled(), "Duplicate browser dispatch is enabled")
            capture(page, "browser-running")
            page.get_by_role("button", name="Stop both", exact=True).click()
            page.wait_for_function("document.querySelector('.browser-lane .state-label')?.textContent === 'STOPPED'")
            page.get_by_role("button", name="Reset", exact=True).click()
            page.wait_for_function("document.querySelector('.browser-lane .state-label')?.textContent === 'IDLE'")
            state["viewer"] = False
            page.get_by_role("button", name="Prepare / New browsers", exact=True).click()
            page.wait_for_function("document.querySelector('.browser-lane .state-label')?.textContent === 'READY'")
            page.locator("summary").click()
            capture(page, "browser-exact-task")
            page.locator("summary").click()
            expect(page.get_by_role("button", name="Open left Live View", exact=True)).to_be_enabled()
            page.get_by_role("button", name="Open left Live View", exact=True).click()
            page.get_by_role("alert").wait_for()
            capture(page, "browser-viewer-error")
            state["outage"] = True
            page.get_by_text("Status unavailable; displayed measurements may be stale.", exact=False).wait_for()
            check(page.get_by_role("button", name="Run both", exact=True).is_disabled(), "Stale status allowed a new run")
            check(page.get_by_role("button", name="Stop both", exact=True).is_enabled(), "Lost status disabled the safety stop")
            capture(page, "browser-network-outage")
            state["outage"] = False

            page.goto(f"{args.url}/1", wait_until="networkidle")
            with context.expect_page() as popup_event:
                page.get_by_role("button", name="Open the transcription app").click()
            popup = popup_event.value
            popup.wait_for_load_state()
            opened = len(context.pages)
            for _ in range(7):
                page.get_by_role("button", name="Go to next slide", exact=True).click()
            page.get_by_role("button", name="Return to the recording app").wait_for()
            page.get_by_role("button", name="Return to the recording app").click()
            check(len(context.pages) == opened, "Closing slide replaced the recording window")
            check(popup.title() == "OFFLINE recording-window lifecycle test", "Recording tab was navigated")
            page.reload(wait_until="networkidle")
            page.get_by_role("button", name="Return to the recording app").click()
            page.get_by_text("Switch to your existing Gradio recording tab.", exact=False).wait_for()
            check(len(context.pages) == opened, "Lost window reference created a replacement")
            capture(page, "speech-manual-return")
            check(commands.count("/browser/run") == 1, "Browser Run dispatched more than once")
            check(commands.count("/browser/stop") == 1, "Browser Stop dispatched more than once")
            context.close()
        finally:
            browser.close()

    result = {"execution": "OFFLINE FIXTURE", "screenshots": screenshots, "issues": issues, "commands": commands}
    (args.output / "report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"screenshots": len(screenshots), "issues": issues, "commands": commands}))
    raise SystemExit(1 if issues else 0)


if __name__ == "__main__":
    main()
