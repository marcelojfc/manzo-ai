#!/usr/bin/env python3
"""Real-browser check of the entrance and the three Homes in _site (Playwright)."""
import functools
import http.server
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "home-2027-screenshots"
SHOTS.mkdir(exist_ok=True)
web = Path(tempfile.mkdtemp())
(web / "manzo-ai").symlink_to(ROOT / "_site")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(web)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/manzo-ai/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (320, 390, 768, 1024, 1440):
        context = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        for route in ("", "it/", "es/", "en/"):
            where = f"{route or 'entrance'} {width}"
            page.goto(base + route)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), "Overflow " + where
            if width in (390, 1440):
                page.screenshot(path=str(SHOTS / f"{route.strip('/') or 'entrance'}-{width}.png"), full_page=True)
            if not route:
                assert page.locator(".door").count() == 3, where
                continue
            parts, solution = page.locator("[data-part]"), page.locator("[data-solution]")
            assert not solution.is_visible(), "Answer shown too early " + where
            parts.nth(0).click()
            assert page.locator(".trial-result").inner_text().strip(), "No reply to a wrong choice " + where
            parts.nth(2).focus()
            page.keyboard.press("Enter")
            assert solution.is_visible(), "Answer missing " + where
            if width <= 1040:
                page.locator(".bar-menu summary").click()
                assert page.locator(".bar-menu nav a").first.is_visible(), "Menu " + where
                page.keyboard.press("Escape")
                assert page.locator(".bar-menu[open]").count() == 0, "Menu stays open " + where
        assert not errors, errors
        context.close()
    for width in (390, 1440):
        moving = browser.new_context(viewport={"width": width, "height": 900}).new_page()
        moved = []
        moving.on("pageerror", lambda error: moved.append(str(error)))
        moving.goto(base)
        assert moving.locator(".mech .mech-plate").count() == 5, "Emblem plates missing"
        assert moving.locator(".mech-replay").is_visible(), "Replay button missing"
        moving.evaluate("document.getAnimations().forEach(a=>a.finish())")
        assert moving.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"Overflow while assembling {width}"
        assert moving.locator(".door").first.is_visible(), "Doors hidden after the assembly"
        assert moving.get_by_role("heading", level=1).inner_text().count("MANZO AI") >= 1
        moving.locator(".mech-replay").click()
        assert moving.evaluate("document.getAnimations().length") > 0, "Replay does nothing"
        moving.screenshot(path=str(SHOTS / f"entrance-assembling-{width}.png"))
        assert not moved, moved
        moving.context.close()
    plain = browser.new_context(java_script_enabled=False).new_page()
    plain.goto(base + "it/")
    assert plain.locator("[data-solution]").is_visible(), "Answer must be readable without JavaScript"
    browser.close()
print("PASS Home 2027 browser: 4 pages, 5 widths, keyboard, phone menu, entrance assembly and no-JavaScript reading")
