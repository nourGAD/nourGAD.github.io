"""Browser regression suite. Run on a local static server, never production."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('PORTFOLIO_TEST_URL','http://127.0.0.1:8765')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('PORTFOLIO_CHROMIUM') or None)
    for width in (375,768,1440):
        page=browser.new_page(viewport={'width':width,'height':900},color_scheme='light')
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        for path in sorted(Path('.').glob('*.html')):
            page.goto(BASE+'/'+path.name)
            assert page.locator('h1').count()==1,path
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),f'{path} overflows at {width}'
            assert page.locator('[data-theme-toggle]').count()==1,path
        page.goto(BASE+'/index.html')
        if width<1170:
            page.locator('.menu-btn').click()
            assert page.locator('#navlinks').is_visible()
            page.keyboard.press('Escape')
            assert not page.locator('#navlinks').is_visible()
        page.locator('[data-theme-toggle]').click()
        assert page.locator('html').get_attribute('data-theme')=='dark'
        page.reload()
        assert page.locator('html').get_attribute('data-theme')=='dark'
        page.locator('[data-theme-toggle]').click()
        assert 'intelligent automation' in page.locator('h1').inner_text()
        assert page.locator('.v22-portrait img').evaluate('img => img.complete && img.naturalWidth > 0')
        assert page.locator('[data-loop-stage]').count()==4
        for i, phrase in [(1,'repeated work'),(2,'transferable'),(3,'shared knowledge'),(0,'reality on site')]:
            page.locator(f'[data-loop-stage="{i}"]').click()
            assert page.locator(f'[data-loop-stage="{i}"]').get_attribute('aria-pressed')=='true'
            assert phrase in page.locator('[data-loop-title]').inner_text()
        assert page.locator('[data-loop-link]').get_attribute('href')=='#experience'
        # The public portfolio is English-only; legacy URLs continue to English.
        assert page.locator('a[hreflang="ar"]').count()==0
        assert page.locator('footer').get_by_text('view source',exact=True).count()==0
        assert page.locator('#services').count()==1
        assert page.locator('#products article').count()==5
        assert page.locator('#products .v21-product-icon').count()==5
        assert page.locator('#coverage-map [data-country-code]').count()==12
        page.locator('[data-country-code="SA"]').click()
        assert page.locator('[data-map-code="SA"]').evaluate("el => el.classList.contains('active')")
        assert 'Saudi Arabia' in page.locator('[data-map-result]').inner_text()
        page.goto(BASE+'/ar.html')
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.get_by_role('link',name='Open the current English page').get_attribute('href')=='index.html'
        page.goto(BASE+'/app-pharmacy.html')
        assert 'Samar Pharmacy' in page.locator('h1').inner_text()
        assert page.locator('.v2-gallery img').count()==2
        assert page.get_by_role('link',name='Open pharmacy web app').count()==1
        page.goto(BASE+'/app-qetaatak.html')
        page.locator('[data-next]').click()
        assert page.locator('[data-demo-status]').inner_text()=='2 / 4'
        page.goto(BASE+'/devops.html')
        page.locator('[data-arch-detail]').first.click()
        assert 'source repository' in page.locator('.v2-arch output').first.inner_text()
        assert not errors,errors
        page.close()
    page=browser.new_page(viewport={'width':375,'height':900},reduced_motion='reduce')
    page.goto(BASE+'/index.html')
    assert page.locator('.v22-ring').first.evaluate("el => getComputedStyle(el).animationName")=='none'
    assert page.locator('.v22-progress').count()==0
    page.close()
    browser.close()
print('PASS: 375/768/1440px pages, motion preferences, interactive field-to-future loop, portrait, themes, navigation, English-only routing, services, country map, app gallery, app walkthrough and architecture controls.')

