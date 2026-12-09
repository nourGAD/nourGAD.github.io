"""Browser regression suite. Run on a local static server, never production."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('PORTFOLIO_TEST_URL','http://127.0.0.1:8765')
with sync_playwright() as pw:
    browser=pw.chromium.launch()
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
        page.locator('#portfolio-search').fill('Kubernetes')
        assert 0<page.locator('#search-results li:visible').count()<page.locator('#search-results li').count()
        page.locator('#recruiter-question').fill('Kubernetes')
        page.locator('#recruiter-form button').click()
        assert 'KCNA' in page.locator('#assistant-answer').inner_text()
        page.locator('[data-country]').select_option('SA')
        assert 'Saudi Arabia' in page.locator('#country-result').inner_text()
        assert page.locator('.v2-map circle.active').get_attribute('data-code')=='SA'
        page.locator('#analytics-opt').check()
        assert 'Page views' in page.locator('#analytics-status').inner_text()
        page.locator('#analytics-opt').uncheck()
        assert 'disabled' in page.locator('#analytics-status').inner_text()
        page.locator('[data-theme-toggle]').click()
        page.goto(BASE+'/ar.html')
        assert page.locator('html').get_attribute('dir')=='rtl'
        page.goto(BASE+'/app-qetaatak.html')
        page.locator('[data-next]').click()
        assert page.locator('[data-demo-status]').inner_text()=='2 / 4'
        page.goto(BASE+'/devops.html')
        page.locator('[data-arch-detail]').first.click()
        assert 'source repository' in page.locator('.v2-arch output').first.inner_text()
        assert not errors,errors
        page.close()
    browser.close()
print('PASS: 375/768/1440px pages, themes, navigation, RTL, search, assistant, map, local analytics, app walkthrough and architecture controls.')
