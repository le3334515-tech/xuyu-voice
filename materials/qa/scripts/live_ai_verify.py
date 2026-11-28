import argparse
import asyncio
import json
import re
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import async_playwright, expect
from voice_release_smoke import PUBLIC, VOICE_FIXTURE


ROOT = Path(__file__).resolve().parent
MODEL = 'https://api.siliconflow.cn/v1/chat/completions'
LABELS = {
    'en': dict(question='What would you like for lunch today?', intent='tomato pasta, no mushrooms',
               confirmed='I would like tomato pasta without mushrooms, please.',
               language='en-US', transcript=r'lunch|today', fragment=r'mushroom|pasta',
               success=r'\d+ replies for that question', clarify=r'Smoothed it out',
               fallback=r'model is unavailable', contains=r'tomato.*(?:pasta|spaghetti)|(?:pasta|spaghetti).*tomato',
               avoid=r'without (?:any )?mushrooms|no mushrooms|(?:do not|don.t) want (?:any )?mushrooms|(?:skip|omit|hold|leave out) (?:the )?mushrooms|free of mushrooms|mushroom-free|without adding mushrooms',
               unsupported=r'allerg|I hate|favorite|favourite|I dislike|I do not want tomato|I don.t want tomato'),
    'zh': dict(question='今天午餐你想吃什么？', intent='番茄意面，不要蘑菇',
               confirmed='我想要一份不加蘑菇的番茄意面，谢谢。',
               language='zh-CN', transcript=r'午餐|吃什么', fragment=r'蘑菇|意面',
               success=r'按对方的问题生成了', clarify=r'补好了',
               fallback=r'模型暂时没接上', contains=r'(?:番茄|西红柿).*(?:意面|意大利面)',
               avoid=r'不(?:想要|加|要|放|含|带).*蘑菇|没有蘑菇|去掉蘑菇|无蘑菇', unsupported=r'过敏|讨厌|最喜欢|不[想要吃]番茄'),
}


def requested_services(statuses):
    return [status for method, host, path, status in statuses
            if method == 'POST' and host == 'api.siliconflow.cn' and path == '/v1/chat/completions']


def preserve_details(options, language):
    c = LABELS[language]
    return all(re.search(c['contains'], item, re.I) and re.search(c['avoid'], item, re.I)
               and not re.search(c['unsupported'], item, re.I) for item in options)


async def capture(browser_type, base, lang, mode):
    c = LABELS[lang]
    wav = ROOT / f'ai-{lang}-{mode}.wav'
    browser = await browser_type.launch(
        headless=True, args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
                             f'--use-file-for-fake-audio-capture={wav}'])
    context = await browser.new_context(permissions=['microphone'], viewport={'width': 1440, 'height': 1180})
    await context.add_init_script(VOICE_FIXTURE)
    page = await context.new_page()
    statuses = []
    result = {'lang': lang, 'mode': mode, 'services': statuses}
    panel = page.locator('.conversation-assist')
    notice = panel.locator('.conversation-notice')

    def log_response(response):
        parsed = urlparse(response.url)
        if parsed.hostname in ('api.siliconflow.cn', 'api.assemblyai.com') and response.request.method != 'OPTIONS':
            path = re.sub(r'(/v2/transcript)/.*', r'\1/:job', parsed.path)
            statuses.append((response.request.method, parsed.hostname, path, response.status))

    page.on('response', log_response)
    try:
        await page.goto(f'{base.rstrip("/")}/speak/index.html?lang={lang}', wait_until='domcontentloaded')
        await expect(panel).to_be_visible(timeout=22000)
        await expect(page.locator('html')).to_have_attribute('lang', c['language'])
        await panel.locator('.listening-consent input').check()
        await panel.locator('.mode-card').nth(1 if mode == 'self' else 0).click()
        await panel.locator('.listen-button.primary').click()
        await expect(panel).to_have_class(re.compile(r'conversation-listening'), timeout=12000)
        if mode == 'hear':
            await expect(panel.locator('.heard-question')).to_contain_text(re.compile(c['transcript'], re.I), timeout=35000)
            question = panel.locator('.question-editor textarea')
            await expect(question).to_be_editable()
            result['transcript'] = await question.input_value()
            await question.fill(c['question'])
            suggest = panel.locator('.question-editor button')
            if lang == 'en':
                async def outage(route):
                    await route.fulfill(status=503, json={'error': 'synthetic service outage'},
                                        headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
                await page.route(MODEL, outage)
                await suggest.click()
                await expect(notice).to_contain_text(re.compile(c['fallback'], re.I), timeout=16000)
                await expect(panel.locator('.reply-option').first).to_be_visible()
                await page.unroute(MODEL, outage)
                result['fallback_displayed'] = True
            before = len(requested_services(statuses))
            await suggest.click()
            await expect(notice).to_contain_text(re.compile(c['success'], re.I), timeout=18000)
            await expect(panel.locator('.reply-option').first).to_be_visible()
            assert requested_services(statuses)[before:] == [200], 'Suggest replies did not use a successful live provider'
            result['suggest_count'] = await panel.locator('.reply-option').count()
            result['suggest_example'] = await panel.locator('.reply-option p').first.inner_text()
            await panel.locator('#reply-intent').fill(c['intent'])
            await panel.locator('.intent-form button').click()
            await expect(notice).to_contain_text(re.compile(c['success'], re.I), timeout=18000)
            await expect(panel.locator('.reply-option').first).to_be_visible()
            assert requested_services(statuses)[before:] == [200, 200], 'Shape reply did not use a successful live provider'
            result['intent'] = c['intent']
            result['intent_options'] = await panel.locator('.reply-option p').all_inner_texts()
            await page.screenshot(path=ROOT / f'ai-proof-{lang}-intent.png')
            result['quality'] = preserve_details(result['intent_options'], lang)
        else:
            await expect(panel.locator('.heard-fragment')).to_contain_text(re.compile(c['fragment'], re.I), timeout=35000)
            result['transcript'] = await panel.locator('.heard-fragment').inner_text()
            await expect(notice).to_contain_text(re.compile(c['clarify'], re.I), timeout=20000)
            await expect(panel.locator('.reply-option').first).to_be_visible()
            assert requested_services(statuses) == [200], 'AI smoothing did not use a successful live provider'
            result['repair_options'] = await panel.locator('.reply-option p').all_inner_texts()
            await page.screenshot(path=ROOT / f'ai-proof-{lang}-own.png')
            result['quality'] = preserve_details(result['repair_options'], lang)

        assert await page.evaluate('window.testUtterances.length') == 0, 'Generation did not wait for approval'
        chosen = await panel.locator('.reply-option p').first.inner_text()
        await panel.locator('.reply-edit').first.click()
        draft = page.locator('#message')
        await expect(draft).to_have_value(chosen)
        assert await page.evaluate('window.testUtterances.length') == 0, 'Editing did not wait for approval'
        await draft.fill(c['confirmed'])
        await page.locator('.speak-button').click()
        await page.wait_for_function('window.testUtterances.length === 1', timeout=7000)
        utterance = await page.evaluate('window.testUtterances[0]')
        assert utterance == {'text': c['confirmed'], 'lang': c['language']}, 'Only the approved message should reach synthesis'
        result['approval_forwarded'] = True
        result['ok'] = result['quality']
    except Exception as error:
        result['ok'] = False
        result['error'] = str(error).split('Call log:')[0].strip()
        try:
            result['notice'] = await notice.inner_text(timeout=1000)
            result['question'] = await panel.locator('.heard-question').inner_text(timeout=1000)
        except Exception:
            pass
    finally:
        print(json.dumps(result, ensure_ascii=False), flush=True)
        await browser.close()
    return result['ok']


async def main(base, only):
    async with async_playwright() as driver:
        for mode in ((only,) if only else ('hear', 'self')):
            yield await asyncio.gather(*(capture(driver.chromium, base, lang, mode) for lang in ('en', 'zh')))


async def run(base, only):
    return all(outcome for batch in [batch async for batch in main(base, only)] for outcome in batch)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', nargs='?', default=PUBLIC)
    parser.add_argument('--only', choices=['hear', 'self'])
    args = parser.parse_args()
    raise SystemExit(0 if asyncio.run(run(args.base, args.only)) else 1)
