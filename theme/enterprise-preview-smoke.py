from pathlib import Path
import json, sys
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    contexts={lang:browser.new_context(viewport={"width":390,"height":900}) for lang in ("it","en","es")}
    for lang,n in [(lang,n) for lang in contexts for n in range(1,5)]:
        page=contexts[lang].new_page()
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(base+("" if lang=="it" else lang+"/")+f"unita{n:02}/index.html")
        page.evaluate("document.addEventListener(\x27enx:contribution\x27,e=>window.testContribution=e.detail)")
        page.locator("#lab textarea").first.fill("QA contribution "+str(n))
        assert page.locator("html").get_attribute("lang")==lang
        assert page.locator(".ps-reading").count()==6
        assert page.locator("#mappe svg").count()==4
        assert page.locator("#quiz fieldset").count()==10
        assert page.locator("#crossword input[data-letter]").count()>20
        assert page.locator("[data-ma-pedagogy-nucleus]").count()==4
        assert page.locator("[data-ma-mastery-question]").count()==3
        page.locator(".enx-nuclei [data-enx-open=reading-2]").click()
        page.wait_for_function("document.querySelector(\x27#reading-2 details\x27).open")
        assert page.locator("#reading-2 details").get_attribute("open") is not None
        page.locator("#reading-2 .enx-read").check()
        assert page.locator("#enx-progress").inner_text()=="1 / 6"
        page.locator("#run").click()
        page.locator("#score").click()
        page.locator("#checkcross").click()
        for width in (390,768,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (f"U{n}: overflow {width}",page.evaluate("Array.from(document.querySelectorAll('body *')).filter(e => e.getBoundingClientRect().right > innerWidth+1 && e.offsetWidth > 0).slice(0,20).map(e => [e.tagName,e.className?.baseVal ?? e.className,Math.round(e.getBoundingClientRect().right)])"))
        page.locator("#export").click()
        obj=page.evaluate("window.testContribution")
        assert page.locator("#enx-contribution-status").inner_text()
        assert page.evaluate("(key)=>localStorage.getItem(key) !== null",f"manzo-enterprise-v1:{lang}:unit:{n}")
        assert obj["unit"]==n and obj["simulation"] is True
        assert obj["locale"]==lang
        assert page.locator(".enx-languages a").count()==3
        assert page.locator(".ps-topbar nav a").count()==5
        for link in page.locator(".enx-languages a").all():
            from urllib.parse import urlparse,unquote
            target=page.evaluate("(a)=>a.href",link.element_handle())
            assert (root/unquote(urlparse(target).path).lstrip("/")).is_file(),target
        if n==1:
            assert obj["calculation"]["expected"]==648 and obj["calculation"]["difference"]==152
            for role,request,marker in [("warehouse","revenue",{"it":"NEGATO","en":"DENIED","es":"DENEGADO"}[lang]),("finance","date",{"it":"ASTENSIONE","en":"ABSTENTION","es":"ABSTENCIÓN"}[lang]),("finance","write",{"it":"BLOCCATO","en":"BLOCKED","es":"BLOQUEADO"}[lang])]:
                page.locator("#role").select_option(role)
                page.locator("#request").select_option(request)
                page.locator("#run").click()
                assert marker in page.locator("#result").inner_text()
            for i,answer in enumerate((1,1,2,0,2,0,1,2,0,1)):
                page.locator(f'input[name=q{i}][value="{answer}"]').check()
            page.locator("#score").click()
            assert "10/10" in page.locator("#quizscore").inner_text()
            letters=page.locator("#crossword input[data-letter]")
            for el in letters.all():el.fill(el.get_attribute("data-letter"))
            page.locator("#checkcross").click()
            assert f"{letters.count()}/{letters.count()}" in page.locator("#crossstatus").inner_text()
            assert page.locator(".enx-languages a").count()==3
            if lang!="it":assert obj["locale"]==lang
        if n==2:
            page.locator("#reset").click()
            for event,q in [("normal","36"),("duplicate","36"),("conflict","36"),("next","38"),("old","38"),("recover","39")]:
                page.locator("#event").select_option(event)
                page.locator("#run").click()
                assert page.locator("#quantity").inner_text()==q
            page.locator("#total").fill("200")
            page.locator("#good").fill("194")
            page.locator("#target").fill("99")
            assert "97" in page.locator("#sli").inner_text()
        if n==3:
            page.locator("#reset").click()
            page.locator("#request").select_option("draft")
            page.locator("#run").click()
            page.locator("#approve").click()
            page.locator("#change").click()
            page.locator("#export").click()
            changed=page.evaluate("window.testContribution")
            assert changed["approved"] is None and changed["draft"] is None and changed["shipment"]["v"]==2
            page.locator("#stop").click()
            page.locator("#run").click()
            assert "STOP" in page.locator("#result").inner_text()
        if n==4:
            assert obj["scenario"]["without"]==48 and obj["scenario"]["with"]==18
            assert obj["economics"]["tco"]==7200 and obj["economics"]["roi"]==0 and obj["economics"]["payback"]==12
            assert obj["otif"]==91
            assert obj["decision"]["eligibleForDidacticPilot"] is False
            page.locator("#event").select_option("missing")
            page.locator("#run").click()
            page.locator("#export").click()
            blocked=page.evaluate("window.testContribution")
            assert blocked["unresolved"] is True and blocked["decision"]["eligibleForDidacticPilot"] is False
        if n!=1:
            keys={2:(1,2,0,1,2,0,1,2,0,1),3:(1,2,0,1,2,0,1,2,0,1),4:(1,2,0,1,2,0,1,2,0,1)}[n]
            for i,answer in enumerate(keys):page.locator(f'input[name=q{i}][value="{answer}"]').check()
            page.locator("#score").click()
            assert "10/10" in page.locator("#quizscore").inner_text()
            letters=page.locator("#crossword input[data-letter]")
            for el in letters.all():el.fill(el.get_attribute("data-letter"))
            page.locator("#checkcross").click()
            assert f"{letters.count()}/{letters.count()}" in page.locator("#crossstatus").inner_text()
        assert not errors,errors
        print(f"U{n} {lang}: interactive smoke PASS")
        page.close()
    for lang,context in contexts.items():
        page=context.new_page()
        page.goto(base+("" if lang=="it" else lang+"/")+"index.html")
        assert page.locator("#units .ps-toc-card").count()==4
        assert page.locator("#capstone input[type=file]").count()==0
        assert "4 / 4" in page.locator("#project-progress").inner_text()
        assert page.locator("#reflection-1").input_value()==""
        page.locator(".enx-project-card details").first.locator("summary").click()
        assert "QA contribution 1" in page.locator("#contribution-1").inner_text()
        page.locator("#reflection-1").fill("QA reasoned decision")
        page.locator(".enx-criterion").first.check()
        page.locator("#project-save").click()
        page.reload()
        assert page.locator("#reflection-1").input_value()=="QA reasoned decision"
        assert page.locator(".enx-criterion").first.is_checked()
        with page.expect_download() as downloaded:page.locator("#project-export").click()
        exported=Path(downloaded.value.path()).read_text(encoding="utf-8")
        assert "QA reasoned decision" in exported and "- [x]" in exported
        page.evaluate("window.print=()=>window.printCalled=true")
        page.locator("#project-print").click()
        assert page.evaluate("window.printCalled")
        assert page.locator(".enx-project-print-value").first.text_content()=="QA reasoned decision"
        for width in (390,768,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(lang,width)
        page.on("dialog",lambda d:d.accept())
        page.locator("#project-clear").click()
        assert "0 / 4" in page.locator("#project-progress").inner_text()
        assert page.locator("#reflection-1").input_value()==""
        assert not page.locator(".enx-criterion").first.is_checked()
        # The project can be completed independently of local saving.
        page.locator("#reflection-5").fill("QA independent project")
        assert page.locator("#project-print").is_enabled()
        print(f"Capstone {lang}: guided project, saved contributions, persistence, print and clear PASS")
        context.close()
    browser.close()
server.shutdown()
