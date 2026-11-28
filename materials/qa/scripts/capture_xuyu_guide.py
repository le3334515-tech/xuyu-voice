from __future__ import annotations

import argparse
import io
import json
import re
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright


SITE = "https://xuyu-voice-ss4l4jfsras.qoder.zone"
WORK = Path(__file__).resolve().parent
OUT = WORK / "guide-captures"
VOICE = """
(() => {
  sessionStorage.setItem('xuyu.intro.seen', '1');
  window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  let timer;
  let index = 0;
  const voices = [
    { name: 'Microsoft Huihui', voiceURI: 'fixture-zh-huihui', lang: 'zh-CN' },
    { name: 'Microsoft Yaoyao', voiceURI: 'fixture-zh-yaoyao', lang: 'zh-CN' },
    { name: 'Microsoft Zira', voiceURI: 'fixture-en-zira', lang: 'en-US' },
    { name: 'Microsoft David', voiceURI: 'fixture-en-david', lang: 'en-US' },
  ];
  Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: {
    getVoices: () => voices,
    addEventListener() {},
    removeEventListener() {},
    cancel() { clearInterval(timer); },
    speak(utterance) {
      index = 0;
      setTimeout(() => utterance.onstart?.({}), 20);
      timer = setInterval(() => {
        if (index >= utterance.text.length) {
          clearInterval(timer);
          utterance.onend?.({});
          return;
        }
        utterance.onboundary?.({ charIndex: index, name: 'word' });
        index += utterance.lang === 'zh-CN' ? 2 : 5;
      }, 330);
    }
  }});
})();
"""
CORS = {
    "access-control-allow-origin": "*",
    "access-control-allow-headers": "*",
    "access-control-allow-methods": "GET, POST, OPTIONS",
}

COPY = {
    "zh": {
        "question": "还要再加一份吗？",
        "fragment": "不加……少盐……不辣……",
        "intent": "不加份、少盐、不辣",
        "message": "不用加份了，麻烦少放盐，不要辣。",
        "shaped": ["不用加份了，麻烦少放盐，不要辣。", "不需要加一份了，我想要少盐、不辣的。", "原来一份就够了，麻烦少放盐，不要辣。"],
        "self": ["不用再加了，请少放盐，也不要辣。", "不用加份，麻烦清淡一些，不要辣。", "一份就好，麻烦少盐，不放辣。"],
        "general": ["好呀，请再来一份。", "不用了，谢谢，一份就够。", "我先看看，还没决定。", "可以只加半份吗？", "能先告诉我份量吗？"],
    },
    "en": {
        "question": "Would you like another serving?",
        "fragment": "No extra… less salt… not spicy…",
        "intent": "no extra serving, less salt, not spicy",
        "message": "No extra, thanks. Could you use less salt and make it mild?",
        "shaped": ["No extra, thanks. Could you use less salt and make it mild?", "One serving is enough. Less salt and no spice, please.", "I'll keep the one serving. Could you make it with less salt and no chili?"],
        "self": ["No extra serving, please. Less salt and no spice, please.", "One serving is enough. Could you use less salt and skip the chili?", "No extra portion for me, thanks. Please keep it light on salt and not spicy."],
        "general": ["Yes, please bring one more.", "No thanks, one is enough.", "May I have a moment to decide?", "Could I have just half a serving?", "How big is the extra serving?"],
    },
}


def capture(page, target, lang, label, max_height=None):
    target.wait_for(state="visible", timeout=10_000)
    target.scroll_into_view_if_needed()
    page.wait_for_timeout(120)
    raw = target.screenshot(animations="disabled")
    picture = Image.open(io.BytesIO(raw))
    if max_height and picture.height > max_height:
        picture = picture.crop((0, 0, picture.width, max_height))
    picture.save(OUT / f"{lang}-{label}.png")
    print(f"{lang}-{label} {picture.width}x{picture.height}", flush=True)


def guide(browser, lang):
    c = COPY[lang]
    data = {"mode": "question"}
    context = browser.new_context(viewport={"width": 1200, "height": 920}, permissions=["microphone"])
    context.add_init_script(VOICE)

    def serve(route):
        request = route.request
        if request.method == "OPTIONS":
            route.fulfill(status=204, headers=CORS)
        elif request.url.endswith("/audio/transcriptions"):
            route.fulfill(status=200, headers=CORS,
                          json={"text": c["fragment"] if data["mode"] == "self" else c["question"]})
        else:
            values = c["self"] if data["mode"] == "self" else (
                c["shaped"] if data["mode"] == "shape" else c["general"]
            )
            route.fulfill(status=200, headers=CORS,
                          json={"choices": [{"message": {"content": json.dumps(values, ensure_ascii=False)}}]})

    context.route("https://api.siliconflow.cn/**", serve)
    page = context.new_page()
    page.set_default_timeout(10_000)
    page.goto(f"{SITE}/?lang={lang}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    capture(page, page.locator(".hero"), lang, "home")
    capture(page, page.locator("#experience"), lang, "demo", 660)

    page.goto(f"{SITE}/speak/index.html?lang={lang}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    panel = page.locator(".conversation-assist")
    compose = page.locator(".compose-panel")
    draft = compose.locator("textarea")
    page.locator(".phrase-section").first.locator("button").first.click()
    capture(page, page.locator(".phrase-section").first, lang, "starters")
    draft.fill(c["message"])
    capture(page, compose.locator(".editor-card"), lang, "write")
    compose.get_by_role("button", name=re.compile("存为短语|Save phrase")).click()
    capture(page, page.locator(".saved-section"), lang, "phrases")

    consent = panel.locator(".listening-consent input")
    consent.check()
    capture(page, panel.locator(".conversation-start"), lang, "hear", 400)
    panel.locator(".listen-button.primary").click()
    expect(panel).to_have_class(re.compile("conversation-listening"), timeout=7_000)
    expect(panel.locator('.listening-bars[data-live="1"]')).to_be_attached(timeout=8_000)
    page.wait_for_timeout(700)
    panel.locator(".listen-button.primary").click()
    field = panel.locator(".question-editor textarea")
    expect(field).to_have_value(c["question"], timeout=12_000)
    capture(page, panel.locator(".question-panel"), lang, "question")
    panel.locator(".question-editor button").click()
    expect(panel.locator(".reply-option").first).to_contain_text(c["general"][0], timeout=9_000)
    capture(page, panel.locator(".reply-panel"), lang, "suggestions", 470)

    data["mode"] = "shape"
    panel.locator(".intent-form input").fill(c["intent"])
    capture(page, panel.locator(".intent-form"), lang, "intent")
    panel.locator(".intent-form button").click()
    expect(panel.locator(".reply-option").first).to_contain_text(c["shaped"][0], timeout=9_000)
    capture(page, panel.locator(".reply-panel"), lang, "shaped", 410)
    panel.locator(".reply-edit").first.click()
    expect(draft).to_have_value(c["shaped"][0])

    data["mode"] = "self"
    panel.locator(".mode-card").nth(1).click()
    capture(page, panel.locator(".conversation-start"), lang, "self", 400)
    panel.locator(".listen-button.primary").click()
    expect(panel).to_have_class(re.compile("conversation-listening"), timeout=7_000)
    expect(panel.locator('.listening-bars[data-live="1"]')).to_be_attached(timeout=8_000)
    page.wait_for_timeout(700)
    panel.locator(".listen-button.primary").click()
    expect(panel.locator(".heard-fragment")).to_contain_text(c["fragment"], timeout=12_000)
    expect(panel.locator(".reply-option").first).to_contain_text(c["self"][0], timeout=9_000)
    capture(page, panel.locator(".heard-fragment"), lang, "fragment")
    capture(page, panel.locator(".reply-panel"), lang, "refined", 410)

    draft.fill(c["message"])
    capture(page, compose.locator(".voice-settings"), lang, "voice")
    capture(page, compose.locator(".voice-audition"), lang, "preview")
    start = compose.locator(".speak-button")
    start.click()
    expect(page.locator(".output-card")).to_have_class(re.compile("is-speaking"))
    page.wait_for_timeout(420)
    capture(page, page.locator(".output-card"), lang, "playback")
    compose.locator(".stop-button").click()
    capture(page, page.locator(".output-card"), lang, "revise")
    capture(page, page.locator(".history-section"), lang, "history")
    compose.locator(".show-button").click()
    expect(page.locator(".listener-dialog")).to_be_visible()
    capture(page, page.locator(".listener-dialog"), lang, "show", 640)
    page.locator(".listener-dialog button").first.click()

    panel.locator(".mode-card").first.click()
    capture(page, panel.locator(".conversation-start"), lang, "alternate", 545)
    panel.locator(".listening-key summary").click()
    capture(page, panel.locator(".listening-key summary"), lang, "advanced")
    capture(page, page.locator("header").first, lang, "accessibility", 140)
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=["zh", "en", "both"], default="both", nargs="?")
    arguments = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as driver:
        sample = WORK / "deployed-probe-mic.wav"
        browser = driver.chromium.launch(args=[
            "--use-fake-ui-for-media-stream",
            "--use-fake-device-for-media-stream",
            f"--use-file-for-fake-audio-capture={sample}",
        ])
        for language in ("zh", "en") if arguments.lang == "both" else (arguments.lang,):
            guide(browser, language)
        browser.close()
