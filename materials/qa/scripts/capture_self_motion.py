import io
import json
import math
import re
import subprocess

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from capture_intent_motion import DEST, WIDTH, HEIGHT, FPS, center, cursor
from capture_xuyu_guide import COPY, CORS, SITE, WORK


END = 150


def finish(route, data):
    route.fulfill(status=200, headers=CORS, json=data)


def shoot(browser, lang):
    c = COPY[lang]
    ctx = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT},
                              permissions=["microphone"], reduced_motion="reduce")
    ctx.add_init_script("sessionStorage.setItem('xuyu.intro.seen','1');")
    pending = {}

    def provider(route):
        req = route.request
        if req.method == "OPTIONS":
            route.fulfill(status=204, headers=CORS)
        elif req.method == "POST" and req.url.endswith("/audio/transcriptions"):
            assert len(req.post_data_buffer or b"") > 1000
            pending["speech"] = route
        elif req.method == "POST" and req.url.endswith("/chat/completions"):
            assert c["fragment"] in req.post_data_json["messages"][1]["content"]
            pending["model"] = route
        else:
            route.abort()

    ctx.route("https://api.siliconflow.cn/**", provider)
    ctx.route("https://api.assemblyai.com/**", lambda route: route.abort())
    page = ctx.new_page()
    page.goto(f"{SITE}/speak/index.html?lang={lang}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    panel = page.locator(".conversation-assist")
    panel.locator(".listening-consent input").check()
    panel.locator(".mode-card").nth(1).click()
    page.evaluate("""() => {
      const original = Element.prototype.scrollIntoView;
      Element.prototype.scrollIntoView = function(...args) {
        if (!this.classList.contains('reply-panel')) return original.apply(this, args);
      };
      window.scrollTo(0, window.scrollY + document.querySelector('.conversation-modes').getBoundingClientRect().top - 74);
    }""")
    view = panel.locator(".conversation-flow").bounding_box()
    left, top = round(view["x"]), 69
    w, h = math.floor(view["width"]/2)*2, 610
    crop = (left, top, left+w, top+h)
    button = panel.locator(".conversation-controls .listen-button.primary")
    frames = []

    def take(frame, point=None, pressed=False, label=None):
        pic = Image.open(io.BytesIO(page.screenshot())).convert("RGB").crop(crop)
        if point:
            cursor(pic, (point[0]-left, point[1]-top), pressed)
        if label:
            pic.save(DEST / f"{lang}-self-{label}.webp", quality=91)
        frames.append((frame,pic))

    point = center(button)
    take(0, (point[0]+90, point[1]+34))
    for n in range(1, 5):
        take(n+7, (point[0]+90*(1-n/4), point[1]+34*(1-n/4)))
    page.mouse.move(*point)
    page.mouse.down()
    take(12, point, True)
    page.mouse.up()
    expect(panel).to_have_class(re.compile("conversation-listening"), timeout=8000)
    expect(panel.locator('.listening-bars[data-live="1"]')).to_be_attached(timeout=6500)
    take(19, label="listening")
    page.wait_for_timeout(580)
    point = center(button)
    page.mouse.move(*point)
    page.mouse.down()
    take(48, point, True)
    page.mouse.up()
    expect(panel).to_have_class(re.compile("conversation-transcribing"), timeout=6500)
    take(52, point, label="transcribing")
    for _ in range(12):
        if "speech" in pending:
            break
        page.wait_for_timeout(75)
    finish(pending["speech"], {"text": c["fragment"]})
    fragment = panel.locator(".heard-fragment")
    expect(panel).to_have_class(re.compile("conversation-thinking"), timeout=6500)
    for _ in range(12):
        if "model" in pending:
            break
        page.wait_for_timeout(75)
    take(68, label="thinking")
    finish(pending["model"], {"choices":[{"message":{"content":json.dumps(c["self"], ensure_ascii=False)}}]})
    reply = panel.locator(".reply-option").nth(1)
    expect(fragment).to_contain_text(c["fragment"])
    expect(reply).to_contain_text(c["self"][1])
    assert fragment.bounding_box()["y"] + fragment.bounding_box()["height"] <= top+h
    assert reply.bounding_box()["y"] + reply.bounding_box()["height"] <= top+h
    take(88, label="result")

    target = DEST / f"{lang}-self.mp4"
    args = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
            "-video_size",f"{w}x{h}","-framerate",str(FPS),"-i","-","-an","-c:v","libx264",
            "-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(target)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i,(start,pic) in enumerate(frames):
            end = frames[i+1][0] if i+1 < len(frames) else END
            pixels = pic.tobytes()
            for _ in range(start,end):
                encoder.stdin.write(pixels)
        encoder.stdin.close()
        assert encoder.wait() == 0
    events = {"language":lang,"duration_seconds":END/FPS,"fps":FPS,"width":w,"height":h,
              "crop_viewport_xywh":[left,top,w,h],"viewport":[WIDTH,HEIGHT],
              "provider":"intercepted browser fixture, no external requests",
              "events":{name:round(frame/FPS,4) for name,frame in {
                "start_recording_click":12,"listening":19,"finish_recording_click":48,
                "transcribing":52,"finding_words":68,"recognised_fragment_and_complete_replies":88}.items()}}
    (DEST / f"{lang}-self.json").write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding="utf-8")
    print(lang,target,w,h,events["events"],flush=True)
    ctx.close()


if __name__ == "__main__":
    sample = WORK / "deployed-probe-mic.wav"
    with sync_playwright() as driver:
        browser = driver.chromium.launch(args=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream",
                                               f"--use-file-for-fake-audio-capture={sample}"])
        for lang in ("zh","en"):
            shoot(browser,lang)
        browser.close()
