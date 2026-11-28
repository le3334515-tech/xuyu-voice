from __future__ import annotations

import io
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import expect, sync_playwright

from capture_xuyu_guide import COPY, CORS, SITE, WORK


DEST = WORK / "motion-live"
WIDTH, HEIGHT = 900, 780
FPS, TOTAL_FRAMES = 24, 180


def center(locator, offset_x=0):
    rect = locator.bounding_box()
    return [(rect["x"] + rect["width"]/2 + offset_x), (rect["y"] + rect["height"]/2)]


def cursor(picture, point, pressed=False):
    if not point:
        return
    x, y = [round(value) for value in point]
    d = ImageDraw.Draw(picture)
    if pressed:
        d.ellipse((x-17, y-17, x+17, y+17), outline="#8062bd", width=3)
    d.polygon(
        [(x, y), (x, y+21), (x+5, y+16), (x+9, y+23), (x+13, y+21),
         (x+9, y+14), (x+16, y+13)],
        fill="#1b1523", outline="#fffdf7", width=2,
    )


def run(browser, lang):
    c = COPY[lang]
    context = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT},
                                  device_scale_factor=1, reduced_motion="reduce")
    context.add_init_script("sessionStorage.setItem('xuyu.intro.seen', '1');")
    pending = []
    attempted = []

    def handle(route):
        req = route.request
        if req.method == "OPTIONS":
            route.fulfill(status=204, headers=CORS)
            return
        if req.method == "POST" and req.url.endswith("/v1/chat/completions"):
            attempted.append(req.post_data_json)
            pending.append(route)
            return
        route.abort()

    context.route("https://api.siliconflow.cn/**", handle)
    context.route("https://api.assemblyai.com/**", lambda route: route.abort())
    page = context.new_page()
    page.goto(f"{SITE}/speak/index.html?lang={lang}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    panel = page.locator(".conversation-assist")
    expect(panel).to_be_visible()
    editor = panel.locator(".question-editor")
    editor.locator("summary").click()
    editor.locator("textarea").fill(c["question"])
    editor.locator("summary").click()
    intent = panel.locator(".intent-form input")
    shaped = panel.locator(".intent-form button")
    flow = panel.locator(".conversation-flow")
    expect(intent).to_be_visible()

    # Keep both app columns in a stable recording crop when their result list grows.
    page.evaluate("""() => {
      const scrollIntoView = Element.prototype.scrollIntoView;
      Element.prototype.scrollIntoView = function (...args) {
        if (!this.classList.contains('reply-panel')) return scrollIntoView.apply(this, args);
      };
      window.scrollTo(0, window.scrollY + document.querySelector('.conversation-flow').getBoundingClientRect().top - 100);
    }""")
    box = flow.bounding_box()
    left = round(box["x"])
    top = round(box["y"])
    w = math.floor(box["width"]/2)*2
    h = 436
    crop = (left, top, left+w, top+h)
    input_box = intent.bounding_box()
    focus_point = (input_box["x"]+32, input_box["y"]+input_box["height"]/2)
    button_box = shaped.bounding_box()
    assert button_box["y"] + button_box["height"] <= top+h
    click_point = center(shaped, offset_x=button_box["width"]*.32)

    frames = []

    def take(frame, point=None, pressed=False, label=None):
        assert not frames or frames[-1][0] < frame, (frames[-1][0], frame)
        png = page.screenshot(caret="initial")
        picture = Image.open(io.BytesIO(png)).convert("RGB").crop(crop)
        if point:
            cursor(picture, (point[0]-left, point[1]-top), pressed)
        frames.append((frame, picture))
        if label:
            picture.save(DEST / f"{lang}-intent-{label}.webp", quality=91)

    take(0, (focus_point[0]-140, focus_point[1]+48))
    for n in range(1, 7):
        progress = n/6
        point = (focus_point[0]-140*(1-progress), focus_point[1]+48*(1-progress))
        take(6+n, point)
    page.mouse.click(*focus_point)
    expect(intent).to_be_focused()
    take(13, focus_point, True)

    text = c["intent"]
    typing_start, typing_end = 20, 81
    marks = []
    for i, char in enumerate(text):
        step = round(typing_start+(typing_end-typing_start)*i/max(1, len(text)-1))
        page.keyboard.insert_text(char)
        take(step)
        marks.append(step)
    expect(intent).to_have_value(text)

    for n in range(1, 10):
        progress = n/9
        point = tuple(a+(b-a)*progress for a, b in zip(focus_point, click_point))
        take(86+n, point)
    page.mouse.move(*click_point)
    page.mouse.down()
    take(100, click_point, True)
    page.mouse.up()
    expect(panel).to_have_class("conversation-assist conversation-thinking")
    take(105, click_point, label="thinking")
    assert pending and len(attempted) == 1
    assert c["intent"] in attempted[0]["messages"][1]["content"]
    pending[0].fulfill(status=200, headers=CORS,
                       json={"choices": [{"message": {"content": json.dumps(c["shaped"], ensure_ascii=False)}}]})
    first = panel.locator(".reply-option").first
    second = panel.locator(".reply-option").nth(1)
    expect(first).to_contain_text(c["shaped"][0])
    expect(second).to_contain_text(c["shaped"][1])
    assert second.bounding_box()["y"] + second.bounding_box()["height"] <= top+h
    take(119, click_point, label="results")
    take(132, (click_point[0]+30, click_point[1]+16))

    video = DEST / f"{lang}-intent.mp4"
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
            "-pixel_format", "rgb24", "-video_size", f"{w}x{h}", "-framerate", str(FPS),
            "-i", "-", "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
        for index, (start, picture) in enumerate(frames):
            finish = frames[index+1][0] if index+1 < len(frames) else TOTAL_FRAMES
            serialized = picture.tobytes()
            for _ in range(start, finish):
                process.stdin.write(serialized)
        process.stdin.close()
        assert process.wait() == 0

    events = {
        "language": lang,
        "duration_seconds": TOTAL_FRAMES/FPS,
        "fps": FPS,
        "width": w,
        "height": h,
        "viewport": [WIDTH, HEIGHT],
        "crop_viewport_xywh": [left, top, w, h],
        "source": f"{SITE}/speak/index.html?lang={lang}",
        "provider": "local deterministic response fixture within browser, no external request",
        "events": {name: round(frame/FPS, 4) for name, frame in {
            "focus_click": 13, "type_start": marks[0], "typing_end": marks[-1], "button_press": 100,
            "request_and_thinking": 105, "first_two_candidates": 119
        }.items()},
    }
    (DEST / f"{lang}-intent.json").write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{lang}: {video.name} {w}x{h}, {TOTAL_FRAMES/FPS:.2f}s, {events['events']}", flush=True)
    context.close()


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True)
        for language in ("zh", "en"):
            run(browser, language)
        browser.close()
