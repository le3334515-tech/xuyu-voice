from pathlib import Path
from playwright.sync_api import sync_playwright
import re
import sys
from urllib.parse import urlparse

SITE = 'https://xuyu-voice-ss4l4jfsras.qoder.zone'
with sync_playwright() as driver:
    flags = ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream']
    if len(sys.argv) > 1 and Path(sys.argv[1]).is_file():
        flags.append('--use-file-for-fake-audio-capture=' + str(Path(sys.argv[1]).resolve()))
    browser = driver.chromium.launch(headless=True, args=flags)
    for lang in (('en',) if '--live' in sys.argv else ('en', 'zh')):
        for mode in ('hear', 'self'):
            mobile = {}
            if '--mobile' in sys.argv:
                mobile = dict(driver.devices['Pixel 7' if mode == 'hear' else 'iPhone 13'])
                mobile.pop('default_browser_type', None)
                size = {'width': 360, 'height': 800} if mode == 'hear' else {'width': 390, 'height': 844}
                mobile.update(viewport=size, screen=size)
            ctx = browser.new_context(permissions=['microphone'], **mobile)
            ctx.add_init_script("try { sessionStorage.setItem('xuyu.intro.seen', '1') } catch {}")
            if '--live' not in sys.argv:
                def mock(route):
                    if route.request.method == 'POST':
                        print('API', route.request.method, route.request.url, len(route.request.post_data_buffer or b''), flush=True)
                        route.fulfill(status=503, json={'error':'intentionally intercepted before transmission'})
                    else:
                        route.continue_()
                ctx.route('**/*', mock)
            page = ctx.new_page()
            results = []
            def response(resp):
                parsed = urlparse(resp.url)
                if resp.request.method == 'POST' and parsed.netloc in ('api.siliconflow.cn', 'api.assemblyai.com'):
                    results.append((parsed.path, resp.status))
                    print('RESPONSE', resp.request.method, parsed.netloc + parsed.path, resp.status, flush=True)
            page.on('pageerror', lambda err: print('PAGE ERROR', err, flush=True))
            page.on('requestfailed', lambda req: print('FAILED', req.method, urlparse(req.url).netloc + urlparse(req.url).path, req.failure, flush=True) if req.method == 'POST' else None)
            page.on('response', response)
            page.goto(SITE + '/speak/index.html', wait_until='domcontentloaded', timeout=30000)
            page.locator('button').first.wait_for(timeout=15000)
            if lang == 'en':
                page.get_by_role('button', name=re.compile('EN|English')).first.click(timeout=5000)
            choices = {'en':{'hear':('Hear them out','Listen to a question'),'self':("I'll speak",'Start talking')},'zh':{'hear':('听对方','听一个问题'),'self':('我自己说','开始说')}}
            choice, start = choices[lang][mode]
            consent = page.locator('input[type=checkbox]').first
            if not consent.is_checked():
                consent.check()
            page.get_by_role('button', name=re.compile(choice)).first.click(timeout=5000)
            b = page.get_by_role('button', name=re.compile(start)).first
            print(lang, mode, 'button', b.inner_text(timeout=5000), 'enabled', b.is_enabled(), flush=True)
            if mobile:
                b.tap(timeout=5000)
            else:
                b.click(timeout=5000)
            for cycle in range(7):
                page.wait_for_timeout(1300 if cycle < 4 else 2700)
                panel = page.locator('.mode-card').first.locator('xpath=../../..')
                print(lang, mode, cycle, 'panel', ' | '.join(panel.inner_text().splitlines())[:500], flush=True)
                if b.is_visible() and b.is_enabled() and cycle > 2:
                    break
            print(lang, mode, 'final', ' | '.join(page.locator('body').inner_text().splitlines()[:100])[:2600], flush=True)
            if '--live' in sys.argv:
                assert any(200 <= status < 300 and path in ('/v1/audio/transcriptions', '/v2/upload') for path, status in results), results
                if mode == 'self':
                    assert page.locator('.heard-fragment').inner_text(timeout=4000).strip()
                    assert page.locator('.reply-option').count() > 0, 'self mode did not produce replies'
                else:
                    assert page.locator('.question-editor textarea').input_value(timeout=4000).strip()
            ctx.close()
