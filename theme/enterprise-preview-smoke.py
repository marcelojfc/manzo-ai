from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    exports={lang:[] for lang in ("it","en","es")}
    for lang,n in [(lang,n) for lang in exports for n in range(1,5)]:
        page=browser.new_page(viewport={"width":390,"height":900},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(((root if lang=="it" else root/lang)/f"unita{n:02}"/"index.html").as_uri())
        assert page.locator("html").get_attribute("lang")==lang
        assert page.locator(".ps-reading").count()==6
        assert page.locator("#mappe svg").count()==4
        assert page.locator("#quiz fieldset").count()==10
        assert page.locator("#crossword input[data-letter]").count()>20
        page.locator(".ps-toc-card").nth(1).click()
        assert page.locator("#reading-2 details").get_attribute("open") is not None
        page.locator("#reading-2 .enx-read").check()
        assert page.locator("#enx-progress").inner_text()=="1 / 6"
        page.locator("#run").click()
        page.locator("#score").click()
        page.locator("#checkcross").click()
        for width in (390,768,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (f"U{n}: overflow {width}",page.evaluate("Array.from(document.querySelectorAll('body *')).filter(e => e.getBoundingClientRect().right > innerWidth+1 && e.offsetWidth > 0).slice(0,20).map(e => [e.tagName,e.className?.baseVal ?? e.className,Math.round(e.getBoundingClientRect().right)])"))
        with page.expect_download() as downloaded:
            page.locator("#export").click()
        obj=json.loads(Path(downloaded.value.path()).read_text())
        assert obj["unit"]==n and obj["simulation"] is True
        assert obj["locale"]==lang
        exports[lang].append({"name":f"unit-{n}.json","mimeType":"application/json","buffer":json.dumps(obj).encode()})
        assert page.locator(".enx-languages a").count()==3
        assert page.locator(".ps-topbar nav a").count()==5
        for link in page.locator(".enx-languages a").all():
            from urllib.parse import urlparse,unquote
            target=page.evaluate("(a)=>a.href",link.element_handle())
            assert Path(unquote(urlparse(target).path)).is_file(),target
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
            with page.expect_download() as dl:page.locator("#export").click()
            changed=json.loads(Path(dl.value.path()).read_text())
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
            with page.expect_download() as dl:page.locator("#export").click()
            blocked=json.loads(Path(dl.value.path()).read_text())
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
    for lang,files in exports.items():
        page=browser.new_page(viewport={"width":390,"height":900},accept_downloads=True)
        page.goto(((root if lang=="it" else root/lang)/"index.html").as_uri())
        assert page.locator("#units .ps-toc-card").count()==4
        assert page.locator("#export").is_disabled()
        page.locator("#files").set_input_files(files[:3])
        page.wait_for_function("!document.getElementById('files').disabled")
        assert page.locator("#export").is_disabled()
        page.locator("#files").set_input_files(files[3:])
        page.wait_for_function("!document.getElementById('export').disabled")
        with page.expect_download() as downloaded:page.locator("#export").click()
        combined=json.loads(Path(downloaded.value.path()).read_text())
        assert combined["review"]=="PENDING" and [u["unit"] for u in combined["units"]]==[1,2,3,4]
        assert all(u["locale"]==lang for u in combined["units"])
        page.locator("#reset").click()
        assert page.locator("#export").is_disabled()
        print(f"Capstone {lang}: local import/export PASS")
        page.close()
    browser.close()
