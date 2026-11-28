from functools import lru_cache
from pathlib import Path
import argparse
import json
import math
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont


W, H, FPS = 1280, 720, 24
CUTS = (0, 3.85, 8.50, 13.75, 18.55, 26.25, 31.50, 35.50)
SPEECH_AT = 20.0
INK = "#232019"
MUTED = "#6d6055"
RED = "#a83b28"
RULER = "#cbb89e"
CREAM = "#fffaf1"
DARK = "#2b2019"
PINK = "#edaa92"
FONTS = Path(r"C:\Windows\Fonts")

COPY = {
    "zh": {
        "brand": "续语传心",
        "eyebrow": "辅助沟通工作室",
        "intro": ("有些话，", "可以慢慢说。"),
        "note": "用自己的话，按自己的节奏。",
        "write": ("从一句话", "开始。"),
        "write_notes": ("输入想说的话，也可以先选一句常用短句。", "写好的句子可保存，下次直接使用。"),
        "quick": "常用短句",
        "saved": "保存短句",
        "draft_example": "我需要一点时间。",
        "quick_lines": ("请等一下", "请再说一次"),
        "listen": ("先听清，", "再找一句回复。"),
        "notes": ("听一个问题，自动转成文字。", "选一句建议回复，或先编辑再说。"),
        "tabs": ("听对方说", "我自己说"),
        "prompt": "你准备好点餐了吗？",
        "reply": "我还想再看一会儿。",
        "listenlabel": "对方的问题",
        "replylabel": "可选回复",
        "self": ("自己开口，", "把话说清楚。"),
        "self_notes": ("录下自己的话，查看转写。", "选一句更顺的表达，改成自己的说法。"),
        "self_raw": "我……想……再看一下。",
        "self_revised": "我想再看一会儿，可以吗？",
        "self_label": "语音转写",
        "rewrite": "整理后的说法",
        "speak": "由你决定何时开口。",
        "draft": "你的话",
        "voice_option": "普通话",
        "voice_preview": "试听音色",
        "play": "正在朗读",
        "stop": "停止并修改",
        "ready": "念出来",
        "edit": ("停下、修改，", "也能给对方看。"),
        "edit_notes": ("朗读时随时停下，修改后再念。", "也可以放大文字给对方看，并回顾近期记录。"),
        "display": "展示文字",
        "history": "近期记录",
        "recent": "我想再看一会儿。",
        "end": "让表达回到你手中。",
        "features": "常用短句 · 大字模式 · 高对比度",
        "call": "打开工作室  →",
    },
    "en": {
        "brand": "Xuyu",
        "eyebrow": "ASSISTIVE COMMUNICATION",
        "intro": ("Words can", "take their time."),
        "note": "Your words, at your pace.",
        "write": ("Start with", "one sentence."),
        "write_notes": ("Type what you want to say, or pick a phrase.", "Save your own phrases for next time."),
        "quick": "QUICK PHRASES",
        "saved": "Save phrase",
        "draft_example": "I need a little more time.",
        "quick_lines": ("One moment, please.", "Can you say that again?"),
        "listen": ("Listen.", "Then choose a reply."),
        "notes": ("Hear a question and read its transcript.", "Choose a suggested reply or edit it first."),
        "tabs": ("Hear them out", "I’ll speak"),
        "prompt": "Are you ready to order?",
        "reply": "I’d like another minute, please.",
        "listenlabel": "THE QUESTION",
        "replylabel": "A POSSIBLE REPLY",
        "self": ("Speak first.", "Make it clearer."),
        "self_notes": ("Record your own speech and read the transcript.", "Choose a clearer version and make it yours."),
        "self_raw": "I… want to… look a bit more.",
        "self_revised": "Could I have another minute to look?",
        "self_label": "YOUR TRANSCRIPT",
        "rewrite": "A CLEARER VERSION",
        "speak": "You decide when to speak.",
        "draft": "YOUR WORDS",
        "voice_option": "English voice",
        "voice_preview": "Preview voice",
        "play": "Speaking",
        "stop": "Stop and edit",
        "ready": "Speak message",
        "edit": ("Stop, revise,", "or show the text."),
        "edit_notes": ("Stop playback and edit your words anytime.", "Show large text to others or revisit recent messages."),
        "display": "Show message",
        "history": "RECENT MESSAGES",
        "recent": "I’d like another minute, please.",
        "end": "Make the words yours.",
        "features": "Saved phrases · Larger text · High contrast",
        "call": "Open the studio  →",
    },
}


@lru_cache
def font(lang, family, size):
    files = {
        ("zh", "serif"): "STSONG.TTF",
        ("zh", "body"): "msyh.ttc",
        ("zh", "bold"): "msyhbd.ttc",
        ("en", "serif"): "georgia.ttf",
        ("en", "body"): "segoeui.ttf",
        ("en", "bold"): "segoeuib.ttf",
        ("en", "mono"): "consola.ttf",
    }
    return ImageFont.truetype(str(FONTS / files.get((lang, family), "msyh.ttc")), size)


def edge(value):
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


def txt(d, lang, text, x, y, size, color=INK, family="body", anchor="lt"):
    d.text((x, y), text, font=font(lang, family, size), fill=color, anchor=anchor)


def fitted(d, lang, text, x, y, size, width, color=INK, family="body"):
    while font(lang, family, size).getlength(text) > width:
        size -= 1
    txt(d, lang, text, x, y, size, color, family)


def track(d, lang, text, x, y, color, size=16):
    f = font(lang, "mono", size)
    gap = 1 if lang == "zh" else 2.4
    for char in text:
        d.text((x, y), char, font=f, fill=color, anchor="lt")
        x += f.getlength(char) + gap


@lru_cache
def background(dark):
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    glow = np.maximum(0, 1 - np.sqrt((x - .78) ** 2 + (y - .25) ** 2))
    fine = np.random.default_rng(29).normal(0, .54, (H, W)).astype(np.float32)
    if dark:
        start, lift = np.array((36, 27, 23)), np.array((16, 11, 8))
    else:
        start, lift = np.array((239, 227, 208)), np.array((13, 15, 17))
    matrix = start + glow[:, :, None] * lift + fine[:, :, None]
    return Image.fromarray(np.uint8(np.clip(matrix, 0, 255)), "RGB")


def waves(d, cx, cy, tick, dark=False, scale=1):
    color = "#eaab91" if dark else RED
    pale = "#6c4f42" if dark else "#d6b39e"
    for i, radius in enumerate((164, 176)):
        d.arc((cx-radius*scale, cy-radius*scale, cx+radius*scale, cy+radius*scale),
              206 + i*4, 521 - i*25, fill=pale, width=max(1, round(scale)))
    for row in (-1, 0, 1):
        y_center = cy + row * 36 * scale
        pts = []
        for idx in range(81):
            phase = idx / 80
            x = cx + (phase - .5) * 228 * scale
            amplitude = math.sin(math.pi * phase) * 20 * scale
            y = y_center + amplitude * math.sin(phase*math.tau*1.65 - tick*1.12 + row*.72)
            pts.append((x, y))
        d.line(pts, fill=color, width=max(3, round(5 * scale)), joint="curve")
    angle = tick * .59 - .83
    r = 176 * scale
    x, y = cx + r * math.cos(angle), cy + r * math.sin(angle)
    radius = max(3, 5*scale)
    d.ellipse((x-radius, y-radius, x+radius, y+radius), fill=color)


def brand(d, lang, dark=False):
    color = CREAM if dark else INK
    red = PINK if dark else RED
    for index in range(3):
        d.line([(76 + a, 56 + index * 6 + 1.9 * math.sin(a/4)) for a in range(27)],
               fill=red, width=2)
    txt(d, lang, COPY[lang]["brand"], 117, 49, 29, color, "serif")


def button(d, lang, box, line, active=False, dark=False):
    x0, y0, x1, y1 = box
    color = CREAM if active else PINK if dark else INK
    fill = RED if active else "#3b2b22" if dark else "#f7ebdd"
    d.rounded_rectangle(box, 5, fill=fill,
                        outline="#7b594a" if dark and not active else RED if active else RULER, width=1)
    size = 22
    while font(lang, "bold", size).getlength(line) > x1-x0-14:
        size -= 1
    txt(d, lang, line, (x0+x1)/2, (y0+y1)/2, size, color, "bold", "mm")


def microphone(d, cx, cy):
    d.rounded_rectangle((cx-7, cy-14, cx+7, cy+7), 7, outline=RED, width=2)
    d.arc((cx-12, cy-7, cx+12, cy+14), 0, 180, fill=RED, width=2)
    d.line((cx, cy+14, cx, cy+21), fill=RED, width=2)


def paper_card(d, section_time):
    x, y = 680, 168 + 6 * math.sin(section_time * 1.4)
    d.rounded_rectangle((x+10, y+13, x+518, y+370), 8, fill="#ded0bd")
    d.rounded_rectangle((x, y, x+510, y+360), 8, fill=CREAM, outline=RULER)
    return x, y


def write_panel(d, lang, section_time):
    c = COPY[lang]
    x, y = paper_card(d, section_time)
    track(d, lang, c["draft"], x+29, y+33, RED)
    d.rounded_rectangle((x+29, y+71, x+481, y+181), 4, fill="#fbf3e7", outline=RULER)
    text = c["draft_example"]
    count = max(1, min(len(text), round((section_time-.23) * (9 if lang == "en" else 4))))
    txt(d, lang, text[:count], x+47, y+104, 30, INK, "serif")
    cursor = x+49+font(lang, "serif", 30).getlength(text[:count])
    if math.sin(section_time*7) > -.35:
        d.line((cursor, y+105, cursor, y+134), fill=RED, width=2)
    button(d, lang, (x+306, y+195, x+481, y+239), c["saved"], active=True)
    track(d, lang, c["quick"], x+29, y+262, MUTED, 16)
    button(d, lang, (x+29, y+293, x+241, y+331), c["quick_lines"][0])
    button(d, lang, (x+253, y+293, x+481, y+331), c["quick_lines"][1])


def listen_panel(d, lang, section_time, self_mode=False):
    c = COPY[lang]
    x, y = paper_card(d, section_time)
    button(d, lang, (x+30, y+30, x+258, y+78), c["tabs"][0], active=not self_mode)
    button(d, lang, (x+269, y+30, x+480, y+78), c["tabs"][1], active=self_mode)
    microphone(d, x+45, y+121)
    track(d, lang, c["self_label" if self_mode else "listenlabel"], x+71, y+109, RED)
    fitted(d, lang, c["self_raw" if self_mode else "prompt"], x+31, y+153, 32, 444, INK, "serif")
    d.line((x+31, y+205, x+479, y+205), fill=RULER, width=1)
    reveal = edge((section_time - .52) / .75)
    if reveal > 0:
        layer = Image.new("RGBA", (W, H))
        ld = ImageDraw.Draw(layer)
        top = y + 225 + 10 * (1 - reveal)
        ld.rounded_rectangle((x+30, top, x+480, top+104), 5, fill="#f3e6d9")
        track(ld, lang, c["rewrite" if self_mode else "replylabel"], x+51, top+18, RED, 15)
        fitted(ld, lang, c["self_revised" if self_mode else "reply"], x+51, top+47, 26, 403, INK, "serif")
        return layer, reveal
    return None, 0


def edit_panel(d, lang, section_time):
    c = COPY[lang]
    x, y = 680, 171 + 5*math.sin(section_time*1.6)
    d.rounded_rectangle((x, y, x+510, y+367), 8, fill="#3a2a21", outline="#765646", width=2)
    button(d, lang, (x+24, y+24, x+244, y+75), c["stop"], active=True, dark=True)
    button(d, lang, (x+264, y+24, x+486, y+75), c["display"], dark=True)
    d.rounded_rectangle((x+24, y+99, x+486, y+233), 5, fill=CREAM)
    if lang == "zh":
        message = ("我想再", "看一会儿。")
    else:
        message = ("I’d like another", "minute, please.")
    for row, line in enumerate(message):
        txt(d, lang, line, x+255, y+136+row*52, 39, INK, "serif", "mm")
    track(d, lang, c["history"], x+27, y+262, PINK, 15)
    d.line((x+26, y+295, x+486, y+295), fill="#765646", width=1)
    fitted(d, lang, c["recent"], x+27, y+315, 24, 437, CREAM)


def speech_panel(d, lang, t, demo):
    c = COPY[lang]
    txt(d, lang, c["speak"], W/2, 120, 54, CREAM, "serif", "mt")
    x, y = 164, 225
    d.rounded_rectangle((x, y, 1116, 590), 9, fill="#3a2a21", outline="#765646", width=2)
    track(d, lang, c["draft"], x+38, y+33, PINK, 17)
    txt(d, lang, c["voice_option"], 754, y+33, 19, CREAM)
    arrow = 762 + font(lang, "body", 19).getlength(c["voice_option"])
    d.line(((arrow, y+39), (arrow+5, y+44), (arrow+10, y+39)), fill=PINK, width=2)
    button(d, lang, (905, y+15, 1078, y+54), c["voice_preview"], dark=True)
    d.line((x+38, y+65, 1078, y+65), fill="#765646", width=1)

    stamps = next(item["words"] for item in demo["frames"] if item["type"] == "WordBoundaries")
    transcript = demo["text"]
    locations = []
    next_start = 0
    for stamp in stamps:
        found = transcript.find(stamp["word"], next_start)
        if found < 0:
            break
        locations.append(found)
        next_start = found + len(stamp["word"])
    labels = (
        [transcript[start:end] for start, end in zip(locations, locations[1:] + [len(transcript)])]
        if len(locations) == len(stamps)
        else [stamp["word"] + (" " if lang == "en" else "") for stamp in stamps]
    )
    split = max(1, len(stamps)//2 + (0 if lang == "zh" else -1))
    f = font(lang, "serif", 44 if lang == "zh" else 41)
    elapsed = (t-SPEECH_AT)*1000
    actual = 0 <= elapsed < demo["durationMs"]+160
    stamped_text = list(zip(stamps, labels))
    for row, words in enumerate((stamped_text[:split], stamped_text[split:])):
        cursor = x + 38
        for word, label in words:
            advance = f.getlength(label)
            active = word["start"] <= elapsed < word["end"]+12
            fill = CREAM if elapsed >= word["start"] else "#ccb6a4"
            if active:
                d.rounded_rectangle((cursor-3, y+100+row*63, cursor+advance+2, y+153+row*63),
                                    4, fill="#c16f52")
                fill = "#231a16"
            d.text((cursor, y+105+row*63), label, font=f, fill=fill, anchor="lt")
            cursor += advance
    button(d, lang, (x+38, y+273, x+252, y+329), c["play"] if actual else c["ready"], active=True, dark=True)
    button(d, lang, (x+270, y+273, x+488, y+329), c["stop"], dark=True)
    for i in range(20):
        bar = (math.sin(i * 1.21 + t*8.7)**2 * 31 + 8) if actual else 6
        bx = 803 + 13*i
        d.rounded_rectangle((bx, y+301-bar/2, bx+5, y+301+bar/2), 3, fill=PINK if actual else "#725043")


def scene(lang, idx, t, demo):
    c = COPY[lang]
    sec = t - CUTS[idx]
    dark = idx >= 4
    pic = background(dark).copy()
    d = ImageDraw.Draw(pic)
    brand(d, lang, dark)
    rule = "#704b3f" if dark else RULER
    d.line((76, 103, 1204, 103), fill=rule, width=1)

    if idx == 0:
        track(d, lang, c["eyebrow"], 80, 175, RED, 17)
        for line, label in enumerate(c["intro"]):
            txt(d, lang, label, 75, 236+101*line, 93 if lang == "zh" else 88,
                INK if line == 0 else RED, "serif")
        txt(d, lang, c["note"], 82, 463, 31, MUTED)
        waves(d, 935, 347, t, scale=1.12)
    elif idx in (1, 2, 3, 5):
        sections = {1: ("write", "write_notes"), 2: ("listen", "notes"),
                    3: ("self", "self_notes"), 5: ("edit", "edit_notes")}
        title, notes = sections[idx]
        for line, label in enumerate(c[title]):
            text_color = (CREAM if line == 0 else PINK) if dark else (INK if line == 0 else RED)
            fitted(d, lang, label, 76, 188+84*line, 76 if lang == "zh" else 70, 579,
                   text_color, "serif")
        for line, label in enumerate(c[notes]):
            fitted(d, lang, label, 81, 387+48*line, 29 if lang == "zh" else 30, 576,
                   "#dcc0ad" if dark else MUTED)
        if idx == 1:
            write_panel(d, lang, sec)
        elif idx == 5:
            edit_panel(d, lang, sec)
        else:
            preview, opacity = listen_panel(d, lang, sec, self_mode=idx == 3)
            if preview is not None:
                pic = Image.composite(preview.convert("RGB"), pic,
                                      preview.getchannel("A").point(lambda x: int(x*opacity)))
                d = ImageDraw.Draw(pic)
    elif idx == 4:
        speech_panel(d, lang, t, demo)
    else:
        txt(d, lang, c["end"], 78, 210, 72 if lang == "zh" else 70, CREAM, "serif")
        txt(d, "zh", "中文   ·   English", 83, 328, 32, PINK, "bold")
        txt(d, lang, c["features"], 82, 392, 28, "#dcc0ad")
        button(d, lang, (80, 472, 315, 530), c["call"], active=True, dark=True)
        waves(d, 973, 367, t, dark=True, scale=.82)

    for i in range(len(CUTS)-1):
        d.line((80+i*37, 651, 103+i*37, 651), fill=(PINK if dark else RED) if i == idx else rule,
               width=3 if i == idx else 1)
    return pic


def frame(lang, t, demo):
    idx = next((i for i in range(len(CUTS)-1) if t < CUTS[i+1]), len(CUTS)-2)
    out = scene(lang, idx, t, demo)
    dissolve = .30
    if idx > 0 and t-CUTS[idx] < dissolve:
        out = Image.blend(scene(lang, idx-1, t, demo), out, edge((t-CUTS[idx])/dissolve))
    return out


def score(path):
    sr = 48000
    length = round(CUTS[-1] * sr)
    signal = np.zeros(length, dtype=np.float64)
    speech = np.frombuffer(subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]),
        dtype="<f4",
    )
    cues = (
        (.16, (48, 60, 67, 69, 64), .14),
        (3.88, (53, 65, 72, 69, 67), .125),
        (8.62, (50, 62, 67, 69, 64), .125),
        (13.83, (53, 65, 72, 69, 67), .120),
        (18.64, (48, 60, 67, 69, 64), .110),
        (24.42, (53, 65, 67, 69, 64), .100),
        (28.24, (50, 62, 67, 69, 67), .102),
        (31.52, (48, 60, 64, 67, 72), .138),
    )
    notes = (
        (at+offset, pitch, level*scale)
        for at, pitches, level in cues
        for pitch, offset, scale in zip(pitches, (0, .48, 1.04, 1.64, 2.39), (1, .74, .67, .65, .56))
    )
    for at, midi, strength in notes:
        start = int(at*sr)
        local = np.arange(min(int(2.65*sr), length-start))/sr
        hertz = 440*2**((midi-69)/12)
        env = (1-np.exp(-local*56))*np.exp(-local*(1.65 if midi<60 else 2.25))
        fm = 2*np.pi*hertz*local
        tone = (np.sin(fm + .058*np.sin(2*np.pi*3*local)) +
                .20*np.sin(fm*2.0008)*np.exp(-local*2.1) +
                .065*np.sin(fm*3.003)*np.exp(-local*4.3))
        signal[start:start+local.size] += strength*tone*env
    speech_start = round(SPEECH_AT*sr)
    speech_end = min(speech_start+len(speech), length)
    positions = np.arange(length)
    duck = np.minimum(np.clip((positions-(speech_start-.17*sr))/(.22*sr),0,1),
                      np.clip(((speech_end+.35*sr)-positions)/(.40*sr),0,1))
    signal *= 1-.63*duck
    signal[speech_start:speech_end] += .72*speech[:speech_end-speech_start] / max(.21,np.max(np.abs(speech)))
    signal *= np.clip((length-positions)/(.6*sr), 0, 1)
    return np.float32(np.clip(signal, -.86, .86))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=COPY)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--still", action="store_true")
    args = parser.parse_args()
    lang = args.lang
    demo_dir = args.site / "public" / "demo"
    clip = demo_dir / ("revised-en" if lang == "en" else "revised")
    demo = json.loads(clip.with_suffix(".json").read_text(encoding="utf-8"))
    args.scratch.mkdir(parents=True, exist_ok=True)

    proof = Image.new("RGB", (W, H*2), CREAM)
    for i,t in enumerate((2, 6, 10.8, 16, 19.3, 22.4, 28.5, 33.2)):
        shot = frame(lang, t, demo).resize((W//2,H//2), Image.Resampling.LANCZOS)
        proof.paste(shot, ((i%2)*W//2, (i//2)*H//2))
    proof.save(args.scratch / f"xuyu-{lang}-frames.webp", quality=89)
    if args.still:
        return

    audio = args.scratch / f"xuyu-{lang}.f32"
    score(clip.with_suffix(".mp3")).tofile(audio)
    media_dir = args.site / "public" / "intro"
    media_dir.mkdir(exist_ok=True)
    video = args.scratch / f"xuyu-{lang}.mp4"
    command = [
        "ffmpeg", "-hide_banner", "-v", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "1",
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-threads", "3",
        "-c:a", "aac", "-b:a", "112k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
        "-ar", "48000", "-movflags", "+faststart", "-shortest", str(video),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as renderer:
        for i in range(round(CUTS[-1]*FPS)):
            renderer.stdin.write(frame(lang, i/FPS, demo).tobytes())
        renderer.stdin.close()
        if renderer.wait() != 0:
            raise RuntimeError("Video encoding failed")
    (media_dir / f"xuyu-{lang}.mp4").write_bytes(video.read_bytes())
    frame(lang, 1.8, demo).save(media_dir / f"xuyu-{lang}.webp", quality=87)
    cue_end = { "zh": "00:25.520", "en": "00:24.584" }[lang]
    (media_dir / f"xuyu-{lang}.vtt").write_text(
        f"WEBVTT\n\n00:20.000 --> {cue_end}\n{demo['text']}\n",
        encoding="utf-8",
    )
    print(f"{lang}: {video.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
