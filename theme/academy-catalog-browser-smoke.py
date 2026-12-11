#!/usr/bin/env python3
"""Final-page QA: complete discovery and five prerequisite-safe beginner steps."""
from pathlib import Path
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
from academy_catalog import LOCALES, HUBS, BASE, FOUNDATIONS, inventory, foundational_route

ORIGIN = "http://127.0.0.1:8765"
OUT = Path("design-review-screenshots")

def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for locale in LOCALES:
            rows = inventory(locale)
            by_id = {row['id']: row for row in rows}
            for width in (1280, 390):
                page = browser.new_page(viewport={"width": width, "height": 900 if width > 400 else 844})
                errors = []; page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.goto(ORIGIN + BASE + HUBS[locale] + "/", wait_until="load")
                catalog = page.locator('[data-ma-unified-catalog="v1"]')
                cards = catalog.locator('[data-ma-resource-id]')
                assert cards.count() == len(rows)
                for row in rows:
                    card=catalog.locator(f'[data-ma-resource-id="{row["id"]}"]')
                    assert card.locator('.ma-course-info > p').inner_text()==row['summary']
                    assert card.locator('[data-ma-duration]').count()==1
                    assert card.locator('[data-ma-duration="estimated"]').count()==1
                    assert card.locator('[data-ma-duration] time').count()==len(row['duration_minutes'] or [])
                assert catalog.locator('[data-ma-count]').inner_text() == str(len(rows))
                assert page.locator('h1').count() == 1
                assert catalog.locator('[data-ma-journeys]').count() == 1
                assert catalog.locator('[data-ma-clear]').is_hidden()
                assert catalog.evaluate('(el)=>Boolean(el.querySelector("[data-ma-journeys]").compareDocumentPosition(el.querySelector("#ma-catalog-grid-heading")) & Node.DOCUMENT_POSITION_FOLLOWING)')
                for path in ("foundations", "verification", "development"):
                    catalog.locator('[data-ma-select="topic"]').select_option("path:" + path)
                    assert catalog.locator('[data-ma-count]').inner_text() == str(sum(r["path"] == path for r in rows))
                    assert all(c.get_attribute("data-ma-path") == path for c in cards.all() if c.is_visible())
                    catalog.locator('[data-ma-clear]').click()
                    assert catalog.locator('[data-ma-clear]').is_hidden()
                query = catalog.locator('#ma-course-search')
                if 'enterprise-nervous-system' in by_id:
                    entry=catalog.locator('#enterprise-nervous-system')
                    assert entry.count()==1 and entry.is_visible()
                    assert cards.nth(len(FOUNDATIONS)).get_attribute('data-ma-resource-id')=='enterprise-nervous-system'
                    assert entry.locator('.ma-course-art').count()==1
                    assert entry.locator('.ma-course-link').count()==1
                    query.fill('ERP SSOT')
                    catalog.locator('[data-ma-select="level"]').select_option('advanced')
                    catalog.locator('[data-ma-select="format"]').select_option('course')
                    assert entry.is_visible()
                    assert catalog.locator('[data-ma-count]').inner_text()=='1'
                    assert entry.locator('a').get_attribute('href')==BASE+by_id['enterprise-nervous-system']['route']+'/'
                    catalog.locator('[data-ma-clear]').click()
                    entry.scroll_into_view_if_needed()
                    OUT.mkdir(exist_ok=True)
                    entry.screenshot(path=str(OUT/f'enterprise-academy-card-{locale}-{width}.png'))
                query.fill('skill')
                assert catalog.locator('[data-ma-resource-id="prompt-skill"]').is_visible()
                assert catalog.locator('[data-ma-resource-id="skill-workshop"]').is_visible()
                catalog.locator('[data-ma-select="format"]').select_option('lab')
                assert catalog.locator('[data-ma-resource-id="skill-workshop"]').is_visible()
                assert catalog.locator('[data-ma-resource-id="prompt-skill"]').is_hidden()
                catalog.locator('[data-ma-select="level"]').select_option('base')
                assert catalog.locator('[data-ma-empty]').is_visible()
                catalog.locator('[data-ma-clear]').click()
                assert catalog.locator('[data-ma-count]').inner_text() == str(len(rows))
                assert query.input_value() == ''
                query.fill('this-resource-does-not-exist')
                assert catalog.locator('[data-ma-empty]').is_visible()
                catalog.locator('[data-ma-clear]').click()
                assert not errors, errors
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
                if width == 390:
                    OUT.mkdir(exist_ok=True)
                    page.screenshot(path=str(OUT / ('unified-academy-' + locale + '.png')))
                # The actual Home action must enter M01 with the route context.
                page.goto(ORIGIN + BASE + locale + '/', wait_until='load')
                assert page.locator('.ma-v2-primary').get_attribute('href') == foundational_route(locale)
                page.locator('.ma-v2-primary').click()
                for position, key in enumerate(FOUNDATIONS):
                    assert by_id[key]['route'] in page.url
                    nav = page.locator('[data-ma-journey-continuity="0"]:visible')
                    assert nav.count() == 1
                    assert by_id[key]['outcome'] in nav.inner_text()
                    if position < len(FOUNDATIONS) - 1:
                        target = nav.locator('.ma-journey-follow-next')
                        assert by_id[FOUNDATIONS[position + 1]]['route'] in target.get_attribute('href')
                        target.click()
                    else:
                        assert nav.locator('.ma-journey-follow-next').count() == 0
                        nav.locator('.ma-journey-follow-back').click()
                        assert page.locator('[data-ma-journey-choice="0"]').get_attribute('aria-pressed') == 'true'
                page.close()
            # Progressive enhancement: every resource remains available without scripts.
            no_js = browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 844})
            no_js.goto(ORIGIN + BASE + HUBS[locale] + '/', wait_until='load')
            assert no_js.locator('[data-ma-resource-id]:visible').count() == len(rows)
            no_js.close()
        browser.close()
    print('PASS final Academy: complete inventory × 3 locales, filters, empty/reset, mobile, no-JS and five beginner transitions')

if __name__ == '__main__':
    main()
