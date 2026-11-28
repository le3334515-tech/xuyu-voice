"""Headless acceptance of the new Qoder scratch app. No app writes."""

import argparse
import re

from playwright.sync_api import expect, sync_playwright


SPEECH = '''(() => {
  const voices = [{name:'Test Mandarin',lang:'zh-CN',voiceURI:'test-zh',default:true,localService:true},
                  {name:'Test English',lang:'en-US',voiceURI:'test-en',default:false,localService:true}];
  const record = globalThis.xuyuV1Probe = {utterances:[],cancels:0};
  let active = null;
  class TestUtterance extends EventTarget {
    constructor(text='') {super(); this.text=text; this.lang=''; this.rate=1; this.pitch=1; this.volume=1; this.voice=null;}
    emit(name) {const event=new Event(name); this.dispatchEvent(event); this['on'+name]?.(event);}
  }
  const engine = new EventTarget();
  Object.defineProperty(engine,'speaking',{get:()=>Boolean(active)});
  Object.assign(engine,{getVoices:()=>voices,speak(utterance) {
    active=utterance;
    record.utterances.push({text:utterance.text,lang:utterance.lang,voice:utterance.voice?.lang});
    queueMicrotask(() => utterance.emit('start'));
  }, cancel() {
    record.cancels += 1;
    const previous=active; active=null;
    if (previous) queueMicrotask(() => previous.emit('end'));
  }, pause(){}, resume(){}});
  Object.defineProperty(window,'speechSynthesis',{configurable:true,value:engine});
  Object.defineProperty(window,'SpeechSynthesisUtterance',{configurable:true,value:TestUtterance});
})()'''


def run(url):
    with sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True)
        for size in ((1366, 900), (390, 844)):
            page = browser.new_page(viewport={'width': size[0], 'height': size[1]}, has_touch=size[0] < 400)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.add_init_script(SPEECH)
            response = page.goto(url, wait_until='networkidle', timeout=16000)
            assert response and response.ok, response
            print(f'{size[0]}×{size[1]} title={page.title()!r} buttons={page.get_by_role("button").all_inner_texts()}', flush=True)
            edit = page.locator('#message')
            expect(edit).to_be_editable(timeout=6000)
            phrase = '请给我一点时间，让我把话说完。'
            edit.fill(phrase)
            speak = page.locator('#speak-button')
            expect(speak).to_be_enabled(timeout=6000)
            speak.click()
            page.wait_for_function('globalThis.xuyuV1Probe.utterances.length > 0', timeout=6000)
            said = page.evaluate('globalThis.xuyuV1Probe.utterances.at(-1)')
            assert said['text'] == phrase, said
            stop = page.get_by_role('button', name=re.compile(r'停止|停下|stop', re.I)).first
            stop_available = stop.is_visible() and stop.is_enabled()
            if stop_available:
                cancel_count = page.evaluate('globalThis.xuyuV1Probe.cancels')
                stop.click()
                assert page.evaluate('globalThis.xuyuV1Probe.cancels') > cancel_count
            show = page.locator('#show-button')
            expect(show).to_be_enabled(timeout=6000)
            show.click()
            dialog = page.locator('#display-dialog[open]')
            expect(dialog).to_be_visible(timeout=6000)
            shown = dialog.locator('#display-text')
            expect(shown).to_be_visible(timeout=6000)
            expect(shown).to_have_text(phrase)
            font_size = shown.evaluate('(node) => parseFloat(getComputedStyle(node).fontSize)')
            assert font_size >= 25, font_size
            viewport, scroll = page.evaluate('() => [innerWidth,document.documentElement.scrollWidth]')
            assert scroll <= viewport + 1, (viewport, scroll)
            dialog.locator('#close-button').click()
            expect(dialog).not_to_be_visible()
            expect(edit).to_have_value(phrase)
            assert not errors, errors
            print(f'PASS {size[0]}×{size[1]} typed phrase → browser speech API {said!r}; stop={stop_available}; '
                  f'large-message font {font_size}px; no overflow or uncaught errors', flush=True)
            page.close()
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('url')
    run(parser.parse_args().url)
