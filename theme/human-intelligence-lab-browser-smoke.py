#!/usr/bin/env python3
"""Read-only browser QA for HIL and the native Academy card."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
BASE="http://127.0.0.1:8765/manzo-ai/"
ROUTES={"it":"it/formazione/human-intelligence-lab","en":"en/learning/human-intelligence-lab","es":"es/formacion/human-intelligence-lab"}
HUBS={"it":"it/academy","en":"en/academy","es":"es/academia"}
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for loc,route in ROUTES.items():
            context=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
            page=context.new_page()
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto(BASE+route+"/",wait_until="networkidle")
            assert page.locator("html").get_attribute("lang")==loc
            assert page.locator(".ps-reading").count()==6
            assert page.locator(".ft-viz").count()==4
            assert page.locator('link[hreflang]').count()>=3
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
            for n in range(1,7):
                page.locator(f'[data-open-reading="ft-reading-{n}"]').first.click()
                page.locator(f"#ft-reading-{n} .ps-read-check").check()
            assert "6 / 6" in page.locator("#ft-progress").inner_text()
            stages=page.locator("[data-hil-stage]")
            assert stages.count()==4 and stages.nth(1).is_hidden()
            page.locator("[data-hil-next='1']").click()
            assert page.locator("#hil-status").inner_text()
            for n in range(1,5):
                assert stages.nth(n-1).is_visible()
                page.locator(f"#hil-answer-{n}").fill("Synthetic educational response "+str(n))
                if n<4:
                    page.locator(f"[data-hil-next='{n}']").click()
                    assert page.locator(f"#hil-answer-{n}").get_attribute("readonly") is not None
            with page.expect_download() as downloaded:
                page.locator("[data-hil-export]").click()
            assert downloaded.value.suggested_filename.endswith(loc+".txt")
            squares=page.locator(".ft-cross-cell input")
            assert squares.count()>=27
            for i in range(squares.count()):
                box=squares.nth(i);box.fill(box.get_attribute("data-answer"))
            page.locator("#ft-cross-check").click()
            assert f"{squares.count()} / {squares.count()}" in page.locator("#ft-cross-result").inner_text()
            page.locator("#ft-cross-clear").click()
            assert squares.first.input_value()==""
            payload=json.loads(page.locator("#ft-payload").text_content())
            assert len(payload["quiz"])==10
            for i,q in enumerate(payload["quiz"]):
                page.locator(f'input[name="ft-q-{i}"][value="{q["answer"]}"]').check()
            page.locator("#ft-quiz-host button[type=submit]").click()
            assert "10/10" in page.locator("#ft-quiz-host .ft-result").inner_text()
            assert not errors,errors
            for width in (390,768,1440):
                page.set_viewport_size({"width":width,"height":900})
                page.goto(BASE+HUBS[loc]+"/",wait_until="networkidle")
                card=page.locator('[data-ma-resource-id="human-intelligence-lab"]')
                assert card.count()==1
                assert card.locator(".ma-course-link").get_attribute("href")=="/manzo-ai/"+route+"/"
                assert card.locator(".ma-course-art").count()==1
                for other in ("augmented","reliability"):
                    reference=page.locator(f'[data-ma-resource-id="{other}"]')
                    assert reference.count()==1
                    for part in (".ma-course-art",".ma-course-info"):
                        a=card.locator(part).bounding_box();b=reference.locator(part).bounding_box()
                        assert a and b
                        assert abs(a["width"]-b["width"])<=2,(loc,width,part,a,b)
                        if part==".ma-course-art":assert abs(a["height"]-b["height"])<=2
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2")
            context.close()
            print("HIL browser and card",loc,"PASS")
        browser.close()
if __name__=="__main__":main()
