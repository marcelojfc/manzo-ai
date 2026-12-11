#!/usr/bin/env python3
"""Learner actions, local work export and complete course locale parity."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
ORIGIN='http://127.0.0.1:8765/manzo-ai/'
ROUTES={'it':'it/formazione/leggere-verificare-documenti-ia','en':'en/learning/read-verify-documents-ai','es':'es/formacion/leer-verificar-documentos-ia'}

def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for loc,route in ROUTES.items():
   t=json.loads((ROOT/'editorial/learning/document-literacy'/f'{loc}.json').read_text())
   for width in (1280,390):
    page=browser.new_page(viewport={'width':width,'height':900 if width>400 else 844})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(ORIGIN+route+'/',wait_until='load')
    assert page.locator('.dc-unit').count()==6
    assert page.locator('.dc-document').count()==3
    assert page.locator('.manzo-mobile-bar').count()==0
    page.locator('[data-open-unit="unit-3"]').first.click()
    assert page.locator('#unit-3').get_attribute('open') is not None
    page.locator('#dc-check').click()
    assert t['ui']['incomplete'] in page.locator('#dc-result').inner_text()
    for i,c in enumerate(t['claims'],1):
     page.locator(f'#status-{i}').select_option(c['status'])
     page.locator(f'#source-{i}').select_option(c['source'])
     page.locator(f'#reason-{i}').fill(c['reference'])
    page.locator('#dc-check').click()
    assert '12 / 12' in page.locator('#dc-result').inner_text()
    assert page.locator('.dc-answer:visible').count()==6
    assert t['ui']['yours'] in page.locator('#feedback-1').inner_text()
    assert t['ui']['expected'] in page.locator('#feedback-1').inner_text()
    page.locator('#dc-rewrite').fill('My reviewed summary — learner work')
    assert page.locator('.dc-answer:visible').count()==6
    with page.expect_download() as downloaded:page.locator('#dc-export').click()
    exported=Path(downloaded.value.path()).read_text()
    assert 'My reviewed summary — learner work' in exported
    page.locator('#reason-1').fill('changed evidence')
    assert page.locator('.dc-answer:visible').count()==0
    page.locator('#rubric-1').select_option('2')
    page.reload(wait_until='load')
    assert page.locator('#reason-1').input_value()=='changed evidence'
    assert page.locator('#dc-rewrite').input_value()=='My reviewed summary — learner work'
    assert page.locator('#rubric-1').input_value()=='2'
    assert t['ui']['restored'] in page.locator('#dc-draft-status').inner_text()
    trigger=page.locator('.dc-section-nav [data-dc-consult]')
    trigger.click()
    assert page.locator('#dc-quick-dossier').is_visible()
    assert page.locator('#dc-quick-dossier details').count()==3
    page.keyboard.press('Escape')
    assert not page.locator('#dc-quick-dossier').is_visible()
    page.once('dialog',lambda dialog:dialog.dismiss())
    page.locator('#dc-reset').click()
    assert page.locator('#reason-1').input_value()=='changed evidence'
    page.once('dialog',lambda dialog:dialog.accept())
    page.locator('#dc-reset').click()
    assert page.locator('#reason-1').input_value()==''
    page.reload(wait_until='load')
    assert page.locator('#dc-rewrite').input_value()==''
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
    assert not errors,errors
    page.close()
   nojs=browser.new_page(java_script_enabled=False)
   nojs.goto(ORIGIN+route+'/',wait_until='load')
   assert nojs.locator('.dc-document').count()==3
   nojs.close()
  browser.close()
 print('PASS document course IT/EN/ES: readings, sources, evidence check, feedback, export, mobile and no-JS')

if __name__=='__main__':main()
