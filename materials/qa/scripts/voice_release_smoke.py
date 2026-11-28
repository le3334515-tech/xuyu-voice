"""Browser checks for the Chinese and English microphone journeys in an export."""

import argparse
import asyncio
import json
import re
from email import policy
from email.parser import BytesParser
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import async_playwright, expect


PUBLIC = 'https://xuyu-voice-ss4l4jfsras.qoder.zone'
PREVIEW = 'https://xuyu-preview-test.invalid/'
CORS = {'access-control-allow-origin': '*', 'access-control-allow-headers': '*',
        'access-control-allow-methods': 'GET, POST, OPTIONS'}
LABELS = {
    'en': dict(reply='We can meet tomorrow at three.', transcript='What time are we meeting tomorrow?',
               self_transcript='We can talk about the project tomorrow.', finish='Finish recording',
               link='Open the published site', off='Microphone off', deny=r'microphone',
               done=r'Transcribing|Switching to backup'),
    'zh': dict(reply='我们可以明天下午三点见面。', transcript='我们明天几点见面？',
               self_transcript='我们明天可以聊聊这个项目。', finish='完成录音',
               link='打开正式网站', off='麦克风关闭', deny=r'麦克风|录音',
               done=r'转写|备用|换条线路'),
}
EXTRA_REPLIES = {
    'en': ['Tomorrow works for me.', 'Could we meet in the morning?', 'Let’s check our calendars.',
           'I will send a reminder.', 'Please tell me where to meet.', 'We can talk this afternoon.',
           'I need a little longer to decide.', 'Let us confirm the time later.', 'I will see you then.'],
    'zh': ['明天我有空。', '我们可以上午见面吗？', '我先看一下日程。', '我会提前发个提醒。',
           '请告诉我见面的地点。', '我们可以今天下午聊。', '我还需要一点时间想想。',
           '我们晚点再确认时间。', '到时候见。'],
}


VOICE_FIXTURE = r"""(() => {
  globalThis.testUtterances = [];
  globalThis.testCancelCount = 0;
  try { sessionStorage.setItem('xuyu.intro.seen', '1'); } catch {}
  Object.defineProperty(window, 'speechSynthesis', {configurable: true, value: {
    getVoices: () => [], cancel: () => { globalThis.testCancelCount += 1; }, addEventListener: () => {},
    removeEventListener: () => {}, speak: (utterance) => {
      globalThis.testUtterances.push({text: utterance.text, lang: utterance.lang});
      setTimeout(() => utterance.onstart?.({}), 0);
      setTimeout(() => utterance.onboundary?.({charIndex: 0}), 5);
      if (!globalThis.testHoldSpeech) setTimeout(() => utterance.onend?.({}), 20);
    }
  }});
})()"""


class ProviderFixture:
    def __init__(self, lang, mode, fallback):
        self.lang = lang
        self.transcript = LABELS[lang]['self_transcript' if mode == 'self' else 'transcript']
        self.reply = LABELS[lang]['reply']
        self.fallback = fallback
        self.calls = []
        self.primary_audio = None
        self.audio_sent = asyncio.Event()
        self.transcribe_resume = asyncio.Event()

    async def handle(self, route):
        req = route.request
        path = urlparse(req.url).path
        if req.method == 'OPTIONS':
            await route.fulfill(status=204, headers=CORS)
            return
        self.calls.append((req.method, path))
        status = 200
        if path.endswith('/audio/transcriptions'):
            header = f"Content-Type: {req.headers['content-type']}\r\n\r\n".encode()
            multipart = BytesParser(policy=policy.default).parsebytes(header + (req.post_data_buffer or b''))
            self.primary_audio = next(part.get_payload(decode=True) for part in multipart.iter_parts()
                                      if part.get_param('name', header='content-disposition') == 'file')
            assert len(self.primary_audio) > 1000, 'empty recorded audio'
            self.audio_sent.set()
            await self.transcribe_resume.wait()
            if self.fallback:
                status, response = 503, {'error': {'message': 'fixture provider unavailable'}}
            else:
                response = {'text': self.transcript}
        elif path == '/v2/upload':
            assert req.post_data_buffer == self.primary_audio, 'fallback did not reuse captured audio'
            response = {'upload_url': 'https://fixture.invalid/test-audio'}
        elif path == '/v2/transcript':
            assert req.post_data_json.get('language_code') == self.lang, 'wrong fallback language'
            response = {'id': 'xuyu-smoke'}
        elif path == '/v2/transcript/xuyu-smoke':
            response = {'status': 'completed', 'text': self.transcript}
        elif path.endswith('/chat/completions'):
            replies = [self.reply, *EXTRA_REPLIES[self.lang]]
            response = {'choices': [{'message': {'content': json.dumps(replies, ensure_ascii=False)}}]}
        else:
            status, response = 404, {'error': 'unexpected provider route'}
        await route.fulfill(status=status, json=response, headers=CORS)


async def open_studio(page, target, lang, embedded=False):
    if embedded:
        parts = urlparse(target)
        local = parts.hostname in ('localhost', '127.0.0.1')
        preview = f'{parts.scheme}://{parts.netloc}/_preview_fixture' if local else PREVIEW
        policy = "allow=\"microphone 'none'\"" if local else ''
        await page.route(preview, lambda route: route.fulfill(
            status=200, content_type='text/html', body=f'<iframe src="{target}" {policy} width="920" height="840"></iframe>'
        ))
        await page.goto(preview, wait_until='domcontentloaded')
        studio = page.frame_locator('iframe')
    else:
        await page.goto(target, wait_until='domcontentloaded')
        studio = page
    panel = studio.locator('.conversation-assist')
    await expect(panel).to_be_visible(timeout=20000)
    if lang == 'en':
        await studio.get_by_role('button', name=re.compile(r'English', re.I)).first.click()
    return studio, panel


async def open_question_editor(panel):
    editor = panel.locator('.question-editor')
    if await editor.get_attribute('open') is None:
        await editor.locator('summary').click()
    return editor


async def check_mobile_width(page, locator=None):
    width, document_width, touch = await page.evaluate('''() => [innerWidth,
        document.documentElement.scrollWidth, navigator.maxTouchPoints > 0]''')
    assert width == page.viewport_size['width'] and touch, (width, page.viewport_size, touch)
    assert document_width <= width + 1, f'document overflows horizontally: {document_width}px with {width}px viewport'
    if locator:
        await locator.scroll_into_view_if_needed()
        box = await locator.bounding_box()
        assert box and box['x'] >= -1 and box['x'] + box['width'] <= width + 1, box
        assert box['y'] < page.viewport_size['height'] and box['y'] + box['height'] > 0, box


async def exercise(browser, target, lang, mode, scenario, legacy, device=None):
    context = await browser.new_context(permissions=['microphone'], **(device or {}))
    provider = ProviderFixture(lang, mode, scenario == 'fallback')
    for origin in ('https://api.siliconflow.cn/**', 'https://api.assemblyai.com/**'):
        await context.route(origin, provider.handle)
    await context.add_init_script(VOICE_FIXTURE)
    page = await context.new_page()
    labels = LABELS[lang]
    try:
        studio, panel = await open_studio(page, target, lang, scenario == 'denied')
        consent = panel.locator('.listening-consent input')
        mode_card = panel.locator('.mode-card').nth(1 if mode == 'self' else 0)
        start = panel.locator('.listen-button.primary')
        if device:
            await consent.tap()
            await expect(consent).to_be_checked()
            await mode_card.tap()
            await check_mobile_width(page, start)
            await start.tap()
        else:
            await consent.check()
            await mode_card.click()
            await start.click()

        if scenario == 'denied':
            await expect(panel.locator('.conversation-notice')).to_contain_text(re.compile(labels['deny'], re.I), timeout=8000)
            if not legacy:
                link = panel.get_by_role('link', name=labels['link'])
                await expect(link).to_be_visible()
                await expect(link).to_have_attribute('href', re.compile(r'^' + re.escape(PUBLIC)))
            await expect(panel.locator('.listen-state')).to_contain_text(labels['off'], ignore_case=True)
            assert not provider.calls, f'microphone denial made provider calls {provider.calls}'
            editor = await open_question_editor(panel)
            await expect(editor.locator('textarea')).to_be_editable()
            return

        await expect(studio.locator('.conversation-listening')).to_be_visible(timeout=12000)
        if scenario == 'manual':
            # Wait for at least one captured audio sample before asking to finish.
            await expect(panel.locator('.listening-bars[data-live="1"]')).to_be_attached(timeout=6000)
            await page.wait_for_timeout(500)
            finish = panel.get_by_role('button', name=labels['finish'])
            if device:
                await check_mobile_width(page, finish)
                await finish.tap()
            else:
                await finish.click()

        await asyncio.wait_for(provider.audio_sent.wait(), timeout=25)
        if not legacy:
            await expect(studio.locator('.conversation-transcribing')).to_be_visible()
            await expect(panel.locator('.listen-state')).to_contain_text(labels['off'], ignore_case=True)
        provider.transcribe_resume.set()
        field = panel.locator('.heard-fragment' if mode == 'self' else '.heard-question')
        await expect(field).to_contain_text(provider.transcript, timeout=10000)
        if mode == 'hear':
            editor = await open_question_editor(panel)
            reply_button = editor.locator('button')
            if device:
                await check_mobile_width(page, reply_button)
                await reply_button.tap(timeout=6000)
            else:
                await reply_button.click(timeout=6000)
        await expect(panel.locator('.reply-option')).to_have_count(10, timeout=10000)
        await expect(panel.locator('.reply-option').first).to_contain_text(provider.reply)
        expected_calls = [('POST', '/v1/audio/transcriptions')]
        if scenario == 'fallback':
            expected_calls += [('POST', '/v2/upload'), ('POST', '/v2/transcript'), ('GET', '/v2/transcript/xuyu-smoke')]
        expected_calls.append(('POST', '/v1/chat/completions'))
        assert provider.calls == expected_calls, f'out-of-order or duplicate provider requests {provider.calls}'

        speak = panel.locator('.reply-speak').first
        if device:
            await page.evaluate('globalThis.testHoldSpeech = true')
            await check_mobile_width(page, speak)
            await speak.tap()
        else:
            await speak.click()
        await page.wait_for_function('globalThis.testUtterances.length > 0')
        spoken = await page.evaluate('globalThis.testUtterances.at(-1)')
        assert spoken == {'text': provider.reply, 'lang': 'en-US' if lang == 'en' else 'zh-CN'}, spoken
        edit = panel.locator('.reply-edit').first
        draft = studio.locator('.compose-panel textarea')
        if device:
            stop = panel.locator('.stop-button')
            await expect(stop).to_be_visible()
            await check_mobile_width(page, stop)
            count = await page.evaluate('globalThis.testCancelCount')
            await stop.tap()
            assert await page.evaluate('globalThis.testCancelCount') > count, 'speech stop did not cancel'
            await edit.tap()
            await check_mobile_width(page, draft)
        else:
            await edit.click()
        await expect(draft).to_have_value(provider.reply)
    finally:
        provider.transcribe_resume.set()
        await context.close()


async def exercise_intro(browser, base, device, duration, sizes):
    context = await browser.new_context(**device)
    page = await context.new_page()
    intro = page.get_by_role('dialog')
    served_sizes = {}

    def remember_video_response(response):
        name = urlparse(response.url).path.rsplit('/', 1)[-1]
        if name not in ('xuyu-en.mp4', 'xuyu-zh.mp4') or response.status not in (200, 206):
            return
        headers = response.headers
        size = headers.get('content-range', '').split('/')[-1] if response.status == 206 else headers.get('content-length', '')
        if size.isdigit():
            served_sizes[name] = int(size)

    page.on('response', remember_video_response)
    try:
        await page.goto(base.rstrip('/') + '/', wait_until='domcontentloaded')
        await expect(intro.get_by_role('heading', name='有些话，值得等一等')).to_be_visible(timeout=15000)
        await check_mobile_width(page, intro.get_by_role('button', name='跳过，进入网站'))
        await intro.get_by_role('button', name='Switch to English').tap()
        await expect(intro.get_by_role('heading', name='Your words are worth the wait')).to_be_visible()
        clip = intro.locator('video')
        await expect(clip).to_have_attribute('src', re.compile(r'/intro/xuyu-en\.mp4$'))
        await expect(clip.locator('track')).to_have_attribute('srclang', 'en')
        await intro.get_by_role('button', name='Play film').tap()
        await page.wait_for_function('document.querySelector("dialog video")?.currentTime > 0.15', timeout=18000)
        video_state = await clip.evaluate('(video) => [video.controls, video.duration, video.playsInline]')
        assert video_state[0] and video_state[1] > 1 and video_state[2], video_state
        if duration is not None:
            assert abs(video_state[1] - duration) < 0.2, ('English MP4 duration', video_state[1], duration)
        await clip.evaluate('(video) => { video.textTracks[0].mode = "hidden"; }')
        await page.wait_for_function('document.querySelector("dialog video")?.textTracks[0].cues?.length > 0', timeout=6000)
        await intro.get_by_role('button', name='Continue to site').tap()
        await expect(intro).not_to_be_visible()
        await page.wait_for_function('sessionStorage.getItem("xuyu.intro.seen") === "1"')
        await page.reload(wait_until='domcontentloaded')
        launch = page.get_by_role('button', name='Watch the intro')
        await expect(launch).to_be_visible()
        await expect(intro).not_to_be_visible()
        await launch.tap()
        await intro.get_by_role('button', name='切换为中文').tap()
        await expect(intro.get_by_role('heading', name='有些话，值得等一等')).to_be_visible()
        await expect(clip).to_have_attribute('src', re.compile(r'/intro/xuyu-zh\.mp4$'))
        await expect(clip.locator('track')).to_have_attribute('srclang', 'zh')
        await intro.get_by_role('button', name='观看短片').tap()
        await page.wait_for_function('document.querySelector("dialog video")?.currentTime > 0.15', timeout=18000)
        if duration is not None:
            chinese_duration = await clip.evaluate('(video) => video.duration')
            assert abs(chinese_duration - duration) < 0.2, ('Chinese MP4 duration', chinese_duration, duration)
        await clip.evaluate('(video) => { video.textTracks[0].mode = "hidden"; }')
        await page.wait_for_function('document.querySelector("dialog video")?.textTracks[0].cues?.length > 0', timeout=6000)
        await page.keyboard.press('Escape')
        await expect(intro).not_to_be_visible()
        await page.get_by_role('button', name='观看项目短片').tap()
        await intro.get_by_role('button', name='跳过，进入网站').tap()
        await expect(intro).not_to_be_visible()
        await expect(page.get_by_role('link', name='开始说话').first).to_be_visible()

        studio = await context.new_page()
        await studio.goto(base.rstrip('/') + '/speak/index.html?lang=en', wait_until='domcontentloaded')
        direct_intro = studio.get_by_role('dialog', name='Your words are worth the wait')
        await expect(direct_intro).to_be_visible(timeout=15000)
        await direct_intro.get_by_role('button', name='Skip to site').tap()
        await expect(direct_intro).not_to_be_visible()
        await expect(studio.locator('.conversation-assist')).to_be_visible()
        await studio.close()
        if sizes is not None:
            expected = {'xuyu-en.mp4': sizes[0], 'xuyu-zh.mp4': sizes[1]}
            assert served_sizes == expected, ('played media sizes', served_sizes, expected)
    finally:
        await context.close()


async def run(base, legacy, only, intro_duration, intro_sizes):
    target = base.rstrip('/') + '/speak/index.html'
    wav = Path(__file__).with_name('deployed-probe-mic.wav').resolve()
    scenarios = [(lang, mode, 'auto') for lang in LABELS for mode in ('hear', 'self')]
    scenarios += [(lang, 'hear', 'denied') for lang in LABELS]
    if not legacy:
        scenarios += [('en', 'hear', 'manual'), ('zh', 'self', 'manual'),
                      ('en', 'self', 'fallback'), ('zh', 'hear', 'fallback')]
    if only:
        scenarios = [scenario for scenario in scenarios if scenario[-1] == only]
    async with async_playwright() as driver:
        browser = await driver.chromium.launch(headless=True, args=[
            '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
            f'--use-file-for-fake-audio-capture={wav}',
        ])
        slots = asyncio.Semaphore(3)

        def profile(name, width, height):
            profile = dict(driver.devices[name])
            profile.pop('default_browser_type', None)
            profile.update(viewport={'width': width, 'height': height}, screen={'width': width, 'height': height})
            return profile

        devices = {
            'iPhone-like 390x844': profile('iPhone 13', 390, 844),
            'Android-like 360x800': profile('Pixel 7', 360, 800),
        }

        async def bounded(lang, mode, scenario, device_name=None):
            async with slots:
                label = f'{device_name or "desktop"} {lang} {mode} {scenario}'
                try:
                    await exercise(browser, target, lang, mode, scenario, legacy, devices.get(device_name))
                except Exception as exc:
                    print(f'FAIL {label}: {exc}', flush=True)
                    return False
                print(f'PASS {label}', flush=True)
                return True

        results = await asyncio.gather(*(bounded(*scenario) for scenario in scenarios))
        if only == 'mobile':
            mobile = [(lang, mode, 'manual' if mode == 'self' else 'auto', name)
                      for name in devices for lang in LABELS for mode in ('hear', 'self')]
            results.extend(await asyncio.gather(*(bounded(*scenario) for scenario in mobile)))
        if only == 'intro':
            async def intro_result(name, device):
                try:
                    await exercise_intro(browser, base, device, intro_duration, intro_sizes)
                except Exception as exc:
                    print(f'FAIL {name} intro watch, switch, skip, restore: {exc}', flush=True)
                    return False
                print(f'PASS {name} intro Chinese and English video, switch, skip, reopen, session dismissal', flush=True)
                return True

            results.extend(await asyncio.gather(*(intro_result(name, device) for name, device in devices.items())))
        await browser.close()
    return all(results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', nargs='?', default=PUBLIC)
    parser.add_argument('--legacy', action='store_true', help='skip new preview and recording assertions')
    parser.add_argument('--only', choices=['auto', 'manual', 'fallback', 'denied', 'intro', 'mobile'])
    parser.add_argument('--intro-duration', type=float, help='expected duration in seconds for both intro films')
    parser.add_argument('--intro-sizes', type=int, nargs=2, metavar=('EN', 'ZH'), help='expected published MP4 byte sizes')
    args = parser.parse_args()
    raise SystemExit(0 if asyncio.run(run(args.base, args.legacy, args.only, args.intro_duration, args.intro_sizes)) else 1)
