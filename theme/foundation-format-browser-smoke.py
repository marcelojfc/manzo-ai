#!/usr/bin/env python3
"""Exercise the shared reading format, deep links, quiz disclosures and real menu."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
spec=spec_from_file_location('foundation_format',ROOT/'publish-foundation-format.py');fmt=module_from_spec(spec);spec.loader.exec_module(fmt)
BASE='http://127.0.0.1:8765/manzo-ai/'
def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for lang in fmt.COPY:
   for width in (1440,390):
    page=browser.new_page(viewport={'width':width,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    for row in fmt.targets(lang):
     guided=row['id'] in ('intro','model','prompt','checking','workflow')
     url=BASE+row['route']+'/'
     page.goto(url+('?journey=0' if guided else ''),wait_until='load')
     units=page.locator('.fd-unit');toc=page.locator('.fd-toc a');assert units.count()==toc.count()>=6
     assert page.locator('[data-ma-pedagogy-block]').evaluate_all('(nodes)=>nodes.map(n=>n.dataset.maPedagogyBlock)')==['orientation','transparency','case','sequence','practice','closure']
     expect(page.locator('.fd-hero h1')).to_be_visible();assert page.locator('.fd-hero .dc-flow').inner_text()
     toc.last.click();expect(units.last).to_have_attribute('open','');expect(units.last.locator('.fd-reading')).to_be_visible()
     first=units.first.locator(':scope > summary');first.click();expect(units.first).not_to_have_attribute('open','');first.press('Enter');expect(units.first).to_have_attribute('open','')
     nested=page.locator('.fd-unit:has(.fd-reading details)')
     if nested.count():
      nested.first.locator(':scope > summary').click();answer=nested.first.locator('.fd-reading details').first
      answer.locator(':scope > summary').click();expect(answer).to_have_attribute('open','')
     if guided:assert page.locator('[data-ma-journey-continuity]:visible').count()==1
     if row['id']=='model':
      deep=page.locator('.fd-reading h3[id]').first.get_attribute('id');page.goto(url+'#'+deep,wait_until='load')
      expect(page.locator('#'+deep)).to_be_visible()
      expect(page.locator('.fd-unit:has(#'+deep+')')).to_have_attribute('open','')
     if width<500:
      page.locator('.manzo-mobile-toggle').click();expect(page.locator('.manzo-mobile-toggle')).to_have_attribute('aria-expanded','true')
      assert page.locator('.manzo-mobile-navlink').count()==13
      page.keyboard.press('Escape');expect(page.locator('.manzo-mobile-toggle')).to_have_attribute('aria-expanded','false')
     assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),(lang,width,row['id'])
    assert not errors,errors;page.close()
   page=browser.new_page(java_script_enabled=False);row=next(r for r in fmt.targets(lang) if r['id']=='model');page.goto(BASE+row['route']+'/')
   unit=page.locator('.fd-unit').last;unit.locator(':scope > summary').click();expect(unit.locator('.fd-reading')).to_be_visible();page.close()
  browser.close()
 print('PASS foundation format: 21 lessons + 3 technical lab editions × desktop/mobile, outline, keyboard, nested quiz answers, deep anchors, guided path, mobile menu and no-JS readings')
if __name__=='__main__':main()
