"""Check every slide and presenter note in Microsoft Edge, without cloud calls."""

import argparse
import json
import re
from pathlib import Path

from playwright.sync_api import Page, sync_playwright


def notes_from_source() -> list[str]:
    text = Path(__file__).with_name("slides.md").read_text(encoding="utf-8")
    assert re.findall(r"^# ([1-9])\. ", text, re.M) == list("123456789"), "Ranked updates must remain in supplied order"
    notes = re.findall(r"<!--\s*(.*?)\s*-->", text, re.S)
    assert len(notes) >= 23, f"Expected complete baseline coverage, got {len(notes)} notes"
    for index, note in enumerate(notes, 1):
        speech = re.split(r"\n\s*Sources?,", note)[0]
        count = len(speech.split())
        assert 60 <= count <= 120, (index, count)
        assert "https://" in note, f"Slide {index} has no first-party source URL"
        assert re.search(r"2026-\d\d-\d\d", note), f"Slide {index} has no dated source"
    return notes


def check_context_scale(page: Page, slide_url: str) -> None:
    page.goto(slide_url, wait_until="networkidle")
    slide = page.locator(".slidev-page").filter(visible=True).first
    scale = slide.locator(".kimi-window")
    assert scale.locator(".kimi-window-track").get_attribute("width") == "560"
    assert scale.locator(".kimi-window-out").get_attribute("width") == "140"
    assert scale.locator("button, .kimi-window-reference, figcaption").count() == 0
    assert slide.locator(".kimi-group").count() == 0
    assert slide.locator(".kimi-price tbody tr").all_text_contents() == [
        "Kimi K3.1 Pro$2.30$0.23$11.50",
        "GPT-6.1 Sol$2–4$0.10–0.20$10–15",
        "Claude Sonnet 5.5$2$0.10$10",
    ]


def check_improvement_loop(page: Page, slide_url: str, output: Path, phase: str) -> None:
    for width, height in [(1280, 720), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        for theme in ("light", "dark"):
            page.emulate_media(color_scheme=theme, reduced_motion="no-preference")
            page.goto(slide_url, wait_until="networkidle")
            page.evaluate("(dark) => document.documentElement.classList.toggle('dark', dark)", theme == "dark")
            loop = page.locator(".improvement-loop").filter(visible=True)
            playback = loop.locator(".loop-playback")
            loop.get_by_role("button", name="Pause loop", exact=True).wait_for()
            playback.click()
            loop.locator(".loop-stage").nth(1).click()
            playback.click()
            geometry = loop.evaluate("""root => {
              const slide = root.closest('.slidev-layout').getBoundingClientRect();
              const stages = [...root.querySelectorAll('.loop-stage')];
              const markers = [...root.querySelectorAll('.loop-marker-halo')];
              return {
                heightRatio: root.querySelector('.loop-diagram').getBoundingClientRect().height / slide.height,
                aligned: stages.every((stage, i) => {
                  const a = stage.getBoundingClientRect(), b = markers[i].getBoundingClientRect();
                  return Math.abs(a.x + a.width / 2 - b.x - b.width / 2) < 2;
                }),
                fits: stages.every(stage => stage.scrollWidth <= stage.clientWidth + 1
                  && stage.scrollHeight <= stage.clientHeight + 1),
                targetHeight: root.querySelector('.loop-playback').offsetHeight,
              };
            }""")
            assert geometry["heightRatio"] >= 0.4, geometry
            assert geometry["aligned"] and geometry["fits"], geometry
            assert geometry["targetHeight"] >= 44, geometry
            for state in ("playing", "paused"):
                assert playback.get_attribute("aria-pressed") == str(state == "playing").lower()
                for hovered in (False, True):
                    (playback if hovered else loop.locator(".loop-header")).hover()
                    contrast = playback.evaluate("""button => {
                      const rgb = value => value.match(/[\\d.]+/g).map(Number);
                      const luminance = color => color.slice(0, 3).map(v => {
                        v /= 255;
                        return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
                      }).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
                      let node = button, background;
                      while (node) {
                        background = rgb(getComputedStyle(node).backgroundColor);
                        if (background.length === 3 || background[3] === 1) break;
                        node = node.parentElement;
                      }
                      const a = luminance(rgb(getComputedStyle(button).color));
                      const b = luminance(background);
                      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
                    }""")
                    assert contrast >= 4.5, (width, theme, state, hovered, contrast)
                loop.locator(".loop-header").hover()
                page.screenshot(path=str(output / f"{phase}-loop-{theme}-{width}-{state}.png"))
                if state == "playing":
                    playback.click()

    stages = loop.locator(".loop-stage")
    stages.nth(1).click()
    playback.focus()
    page.keyboard.press("Space")
    assert playback.get_attribute("aria-pressed") == "true"
    assert playback.evaluate("button => parseFloat(getComputedStyle(button).outlineWidth)") >= 3
    page.wait_for_function(
        "() => [...document.querySelectorAll('.improvement-loop')].find(el => el.checkVisibility())"
        ".querySelectorAll('.loop-stage')[2].getAttribute('aria-pressed') === 'true'",
        timeout=5_000,
    )
    playback.click()
    selected = stages.evaluate_all("buttons => buttons.map(button => button.getAttribute('aria-pressed'))")
    page.wait_for_timeout(3_400)
    assert stages.evaluate_all("buttons => buttons.map(button => button.getAttribute('aria-pressed'))") == selected
    playback.click()
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function(
        "() => [...document.querySelectorAll('.improvement-loop')].find(el => el.checkVisibility())"
        ".querySelector('.loop-playback').disabled",
    )
    assert playback.is_disabled()
    assert playback.get_attribute("aria-pressed") == "false"
    loop.get_by_text("Auto-play off · reduced motion", exact=True).wait_for()
    stages.nth(4).click()
    assert stages.nth(4).get_attribute("aria-pressed") == "true"
    loop.evaluate("root => root.style.width = '840px'")
    assert loop.locator(".loop-track").is_hidden()
    assert stages.nth(1).bounding_box()["y"] > stages.nth(0).bounding_box()["y"]
    assert loop.evaluate("root => root.scrollHeight <= root.clientHeight + 1")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:3080")
    parser.add_argument("--phase", default="baseline")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    notes = notes_from_source()
    evidence = []
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        context.add_init_script("""if (window === window.top) localStorage.setItem('slidev-sync-directions', JSON.stringify({
          viewerSend:false, viewerReceive:false, presenterSend:false, presenterReceive:false
        }))""")
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.goto(f"{args.url}/presenter/1", wait_until="networkidle", timeout=90_000)
        counters = re.findall(r"\b\d+\s*/\s*(\d+)\b", page.locator("body").inner_text())
        assert counters and int(counters[-1]) == len(notes), "Rendered slide count must match notes; check slide separators."
        for width, height in [(1280, 720), (1920, 1080)]:
            page.set_viewport_size({"width": width, "height": height})
            for theme in ["light", "dark"]:
                page.emulate_media(color_scheme=theme, reduced_motion="reduce")
                for slide in range(1, len(notes) + 1):
                    page.goto(f"{args.url}/{slide}", wait_until="networkidle", timeout=90_000)
                    page.evaluate("(dark) => document.documentElement.classList.toggle('dark', dark)", theme == "dark")
                    root = page.locator(".slidev-page").filter(visible=True).first
                    root.wait_for()
                    page.wait_for_timeout(100)
                    layout = root.evaluate("""root => {
                      const slide = root.querySelector('.slidev-layout') || root;
                      const box = slide.getBoundingClientRect();
                      const defects = [];
                      for (const limits of slide.querySelectorAll('.demo-limits')) {
                        if (!limits.checkVisibility()) continue;
                        if (limits.querySelectorAll('p').length > 3)
                          defects.push({tag:'demo-limits',text:'More than three on-screen caveats'});
                        const panel=limits.closest('aside');
                        if (panel && (panel.scrollHeight>panel.clientHeight+2 || panel.scrollWidth>panel.clientWidth+2))
                          defects.push({tag:'demo-limits',text:'Demo caveats require scrolling'});
                        if (/clone|TLS|Do not hide|Do not present|global unavailability|show-planning estimate/i.test(limits.textContent))
                          defects.push({tag:'demo-limits',text:'Operator evidence leaked into presentation copy'});
                      }
                      const clips = node => {
                        for (let p=node.parentElement; p && p!==slide; p=p.parentElement) {
                          const css=getComputedStyle(p);
                          if (/(auto|scroll)/.test(css.overflow+css.overflowX+css.overflowY)) return true;
                        }
                        return false;
                      };
                      for (const node of slide.querySelectorAll('h1,h2,p,table,svg,button,figure,.brief-window,.brief-quad,.brief-cards,.brief-migrations')) {
                        if (!node.checkVisibility() || clips(node)) continue;
                        const r=node.getBoundingClientRect();
                        if (r.left<box.left-2 || r.right>box.right+2 || r.bottom>box.bottom+2 || r.top<box.top-2)
                          defects.push({tag:node.tagName,text:node.textContent.slice(0,100),x:r.x,y:r.y,w:r.width,h:r.height});
                      }
                      const walker=document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
                      while(walker.nextNode()) {
                        const text=walker.currentNode, node=text.parentElement;
                        if(!text.textContent.trim() || !node || !node.checkVisibility() || clips(node)) continue;
                        const range=document.createRange(); range.selectNodeContents(text);
                        const r=range.getBoundingClientRect();
                        if(!r.width || !r.height) continue;
                        let boundary=box;
                        for(let p=node; p && p!==slide; p=p.parentElement) {
                          const css=getComputedStyle(p);
                          if(/(hidden|clip)/.test(css.overflow+css.overflowX+css.overflowY)) {
                            const clip=p.getBoundingClientRect();
                            boundary={left:Math.max(boundary.left,clip.left),right:Math.min(boundary.right,clip.right),
                              top:Math.max(boundary.top,clip.top),bottom:Math.min(boundary.bottom,clip.bottom)};
                          }
                        }
                        if(r.left<boundary.left-2 || r.right>boundary.right+2 || r.top<boundary.top-2 || r.bottom>boundary.bottom+2)
                          defects.push({tag:'text',text:text.textContent.slice(0,100),x:r.x,y:r.y,w:r.width,h:r.height});
                      }
                      return {width:box.width,height:box.height,defects,text:slide.innerText};
                    }""")
                    page.screenshot(path=str(args.output / f"{args.phase}-{slide:02d}-{theme}-{width}.png"))
                    evidence.append({"slide": slide, "theme": theme, "width": width, "layout": layout})
        # Check all notes in the actual presenter surface, not only Markdown comments.
        page.set_viewport_size({"width": 1920, "height": 1080})
        for index, note in enumerate(notes, 1):
            page.goto(f"{args.url}/presenter/{index}", wait_until="networkidle", timeout=90_000)
            phrase = " ".join(note.split()[:10])
            page.wait_for_function(
                "phrase => document.body.innerText.replace(/\\s+/g,' ').includes(phrase)",
                arg=phrase, timeout=15_000,
            )
            evidence.append({"presenter_slide": index, "notes_visible": True})
        page.screenshot(path=str(args.output / f"{args.phase}-presenter.png"))
        loop_slide = next(index for index, note in enumerate(notes, 1) if note.startswith("I am presenting an implementation pattern"))
        check_improvement_loop(page, f"{args.url}/{loop_slide}", args.output, args.phase)
        kimi_slide = next(index for index, note in enumerate(notes, 1) if note.startswith("Kimi K3.1 Pro is Moonshot"))
        check_context_scale(page, f"{args.url}/{kimi_slide}")
        verification_slide = next(index for index, note in enumerate(notes, 1) if "ThinkingBox evaluates executable tasks" in note)
        page.goto(f"{args.url}/{verification_slide}", wait_until="networkidle")
        page.get_by_role("button", name="Check final state", exact=True).click()
        page.get_by_text("report.csv is missing", exact=True).wait_for()
        page.screenshot(path=str(args.output / f"{args.phase}-verified-state-interaction.png"))

        comparison_slide = next(index for index, note in enumerate(notes, 1) if "One Foundry coding agent built" in note)
        comparison = json.loads(
            (Path(__file__).parent / "public" / "demos" / "writers-room-skill-compare" / "comparison.json")
            .read_text(encoding="utf-8")
        )
        page.goto(f"{args.url}/{comparison_slide}", wait_until="networkidle")
        page.get_by_text("Both original local runs failed unaided.", exact=False).wait_for()
        assert all(comparison["variants"][key]["original_run"]["success"] is False for key in ("baseline", "skill"))
        for index, key in enumerate(("baseline", "skill")):
            card = page.locator(".writers-room-card").nth(index)
            run = comparison["hosted"]["variants"][key]
            assert f'{comparison["variants"][key]["build"]["tokens"]["total_tokens"]:,}' in card.inner_text()
            assert f'{run["latency_s"]:.1f} s' in card.inner_text()
            assert f'{run["web_search_calls"]} web searches' in card.inner_text()
        page.locator(".writers-room-detail").nth(1).locator("summary").click()
        for key in ("baseline", "skill"):
            assert page.get_by_text(comparison["hosted"]["variants"][key]["response_id"], exact=True).is_visible()

        without_local = json.loads(json.dumps(comparison))
        for key in ("baseline", "skill"):
            without_local["variants"][key]["original_run"] = None
        route = "**/demos/writers-room-skill-compare/comparison.json"
        page.route(route, lambda request: request.fulfill(json=without_local))
        page.get_by_role("button", name="Refresh", exact=True).click()
        page.get_by_text("Original local outcomes are not both recorded as failures.", exact=False).wait_for()
        page.unroute(route)
        browser.close()
    defects = [row for row in evidence if row.get("layout", {}).get("defects")]
    result = {"browser": "Microsoft Edge", "slides": len(notes), "captures": len(notes) * 4,
              "evidence": evidence, "errors": errors, "overflow_count": len(defects)}
    (args.output / f"{args.phase}-evidence.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    assert not defects, json.dumps(defects, indent=2)
    assert not errors, "\n".join(errors)
    print(f"Edge: all {len(notes)} slides, {len(notes) * 4} theme/resolution captures, all presenter notes visible; no overflow or runtime errors.")


if __name__ == "__main__":
    main()
