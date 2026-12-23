#!/usr/bin/env python3
"""Real-browser walk through "Spot the error" in _site (Playwright), every path, 3 languages.

Paths: start → pre-test (with the "no error marked" warning) → practice (a wrong tap, then the
right one, five times) → post-test → result → extra test → result; then reload and resume;
then start over. Checks the score, overflow at 375 px, console errors and that no request
leaves the page after it has loaded. Screenshots go to home-2027-screenshots/spot-*.png.
"""
import functools
import http.server
import json
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "home-2027-screenshots"
SHOTS.mkdir(exist_ok=True)
web = Path(tempfile.mkdtemp())
(web / "manzo-ai").symlink_to(ROOT / "_site")
ROUTES = {loc: json.loads((ROOT / f"editorial/learning/spot-the-error/{loc}.json").read_text(encoding="utf-8"))["route"]
          for loc in ("it", "es", "en")}
LESSON = {"it": "it/impara/come-verificare-le-risposte-ai/", "es": "es/aprende/como-verificar-las-respuestas-de-ia/",
          "en": "en/learn/how-to-verify-ai-answers/"}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(web)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/manzo-ai/"


def shot(page, name):
    page.screenshot(path=str(SHOTS / f"spot-{name}.png"), full_page=False)


def last_action(page):
    page.locator(".spot-app .actions button").last.click()


def no_overflow(page, where):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), "Overflow " + where


with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in ((375, 812), (1280, 900)):
        for loc, route in ROUTES.items():
            tag = f"{loc}-{width}"
            context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
            page = context.new_page()
            errors, late = [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            page.goto(base + route + "/")
            page.wait_for_load_state("networkidle")
            page.on("request", lambda r: late.append(r.url))
            data = json.loads(page.locator("#spot-data").text_content())
            ui = data["ui"]
            assert page.locator("h1").count() == 1
            no_overflow(page, "intro " + tag)
            shot(page, f"1-intro-{tag}")

            page.locator("[data-spot-start]").click()
            state = lambda: page.evaluate("JSON.parse(sessionStorage.getItem('manzo-spot-error-v1'))")
            pre, post = data["sets"][state()["pre"]], data["sets"][state()["post"]]
            assert state()["pre"] != state()["post"], "pre and post must use different sets"
            # Pre-test: first case marks its first error and one correct part; second nothing (warning); third all errors.
            first = pre[0]["parts"]
            err0 = next(i for i, x in enumerate(first) if x.get("type"))
            ok0 = next(i for i, x in enumerate(first) if not x.get("type"))
            parts = page.locator(".spot-part")
            parts.nth(err0).click()
            parts.nth(ok0).click()
            assert parts.nth(err0).get_attribute("aria-pressed") == "true"
            no_overflow(page, "pre-test " + tag)
            shot(page, f"2-pretest-{tag}")
            last_action(page)
            last_action(page)  # nothing marked: the warning appears instead of moving on
            assert page.locator(".spot-warn").is_visible(), "empty answer must ask for confirmation"
            page.get_by_role("button", name=ui["confirmEmpty"]).click()
            for i, x in enumerate(pre[2]["parts"]):
                if x.get("type"):
                    page.locator(".spot-part").nth(i).click()
            last_action(page)
            expected_pre = 1 + 0 + sum(1 for x in pre[2]["parts"] if x.get("type"))

            assert page.locator("h2").count() == 1
            last_action(page)  # bridge → method
            no_overflow(page, "method " + tag)
            last_action(page)  # method → step 1
            for n, step in enumerate(data["lesson"]):
                options = page.locator(".spot-try .spot-part")
                right = next(i for i, x in enumerate(step["practice"]["parts"]) if x.get("type"))
                wrong = 0 if right else 1
                assert not page.locator(".spot-app p.actions").is_visible(), "Next must wait for the answer"
                options.nth(wrong).click()
                assert ui["wrong"] in page.locator(".spot-feedback").inner_text()
                options.nth(right).click()
                assert ui["right"] in page.locator(".spot-feedback").inner_text()
                no_overflow(page, f"practice {n} " + tag)
                if n == 0:
                    page.locator(".spot-feedback").scroll_into_view_if_needed()
                    shot(page, f"3-practice-{tag}")
                last_action(page)
            last_action(page)  # bridge → post-test
            # Post-test: find every error and mark nothing else.
            for case in post:
                for i, x in enumerate(case["parts"]):
                    if x.get("type"):
                        page.locator(".spot-part").nth(i).click()
                last_action(page)
            text = page.locator(".spot-app").inner_text()
            assert f"{expected_pre} {ui['of']} 5" in text and f"5 {ui['of']} 5" in text, "score " + tag
            assert ui["missedNone"] in text and "null" not in text
            no_overflow(page, "result " + tag)
            page.evaluate("window.scrollTo(0,0)")
            shot(page, f"4-result-{tag}")

            page.get_by_role("button", name=ui["bonusStart"]).click()
            words = page.locator(".spot-word")
            bonus_err = next(i for i, x in enumerate(data["bonus"]["parts"]) if x.get("type"))
            page.locator(f'.spot-word[data-part="{bonus_err}"]').first.click()
            words.first.focus()
            page.keyboard.press("ArrowRight")
            page.keyboard.press("Enter")
            assert words.nth(1).get_attribute("aria-pressed") == "true", "keyboard marking"
            page.locator("[data-bonus-actions] button").click()
            no_overflow(page, "bonus " + tag)
            page.locator("[data-bonus-actions]").scroll_into_view_if_needed()
            shot(page, f"5-bonus-{tag}")
            assert state()["bonus"] == {"f": 1, "t": 2, "a": 1}, state()["bonus"]
            page.locator("[data-bonus-actions] button").last.click()
            assert page.locator(".spot-bonus-result").is_visible()

            assert not late, "the page sent requests: " + ", ".join(late)
            page.reload()
            page.get_by_role("button", name=ui["resume"]).click()
            assert page.locator(".spot-bonus-result").is_visible(), "resume must return to the result"
            page.get_by_role("button", name=ui["restart"]).last.click()
            assert state()["stage"] == "test" and state()["answers"] == {"pre": [], "post": []}
            assert not errors, errors
            context.close()
        print(f"PASS spot the error {width}px: it, es, en")

    # Entry points: the Home exercise and the three lessons link the practice.
    page = browser.new_page()
    for loc, route in ROUTES.items():
        page.goto(base + loc + "/")
        page.locator("[data-invented]").click()
        assert page.locator(f'[data-solution] a[href="/manzo-ai/{route}/"]').is_visible(), "Home link " + loc
        page.goto(base + LESSON[loc])
        assert page.locator(f'a[data-ma-spot-error][href="/manzo-ai/{route}/"]').count() == 1, "lesson link " + loc
    browser.close()
print("PASS spot the error: every path in three languages, phone and desktop")
