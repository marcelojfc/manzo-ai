from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright
import sys
from enterprise_release import ROUTES
site=Path(sys.argv[1]).resolve();artifacts=Path(sys.argv[2]);artifacts.mkdir(parents=True,exist_ok=True)
with TemporaryDirectory() as root:
    (Path(root)/"manzo-ai").symlink_to(site,target_is_directory=True)
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=root))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f"http://127.0.0.1:{server.server_port}/manzo-ai/"
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True)
            for lang,r in ROUTES.items():
                page=browser.new_page(viewport={"width":390,"height":900})
                errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
                for width in (390,768,1440):
                    page.set_viewport_size({"width":width,"height":900})
                    page.goto(base+lang+"/enterprise-card-review.html")
                    assert page.locator(".ma-course-card").count()==5
                    cards=page.locator('.ma-course-card[data-ma-resource-id="autonomy"],.ma-course-card[data-ma-resource-id="compliance"],.ma-course-card[data-ma-resource-id="enterprise-nervous-system"]');assert cards.count()==3
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                    sizes=cards.evaluate_all("(els)=>els.map(e=>{const b=e.getBoundingClientRect(),a=e.querySelector('.ma-course-art').getBoundingClientRect();return {w:b.width,h:b.height,top:b.top,art:a.height}})")
                    for a in sizes:
                        for b in sizes:
                            if abs(a["top"]-b["top"])<2:assert abs(a["w"]-b["w"])<2 and abs(a["h"]-b["h"])<2,(lang,width,sizes)
                            assert abs(a["art"]-b["art"])<2,(lang,width,sizes)
                    for c in cards.all():
                        assert c.locator("a").count()==1
                        assert c.locator(".ma-course-cta").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                    page.screenshot(path=str(artifacts/f"card-{lang}-{width}.png"),full_page=True)
                target=page.locator('[data-ma-resource-id="enterprise-nervous-system"] a')
                target.focus();assert target.evaluate("(e)=>document.activeElement===e")
                target.press("Enter");page.wait_for_url(base+r+"/")
                assert page.locator("html").get_attribute("lang")==lang
                assert page.locator("#units .ps-toc-card").count()==4
                page.locator("#units .ps-toc-card").first.click()
                assert page.url.endswith(r+"/unita01/index.html")
                for width in (390,768,1440):
                    page.set_viewport_size({"width":width,"height":900})
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(lang,width)
                other=next(x for x in ROUTES if x!=lang)
                page.locator(f'.enx-languages a[hreflang="{other}"]').click()
                assert page.url.endswith(ROUTES[other]+"/unita01/index.html")
                assert page.locator("html").get_attribute("lang")==other
                assert not errors,errors
                page.close()
                print(f"PASS native card geometry + keyboard entry + route navigation {lang}")
            browser.close()
    finally:server.shutdown();server.server_close()
