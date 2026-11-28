from functools import lru_cache
from pathlib import Path
import argparse
import json
import math
import re
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import xuyu_intro as base


W, H, FPS = base.W, base.H, 24
CAPTION_FONT = 46
CAPTION_WIDTH = 1108
FOOTER_TOP = 580
CAPTION_TOP = 594
CUTS = (0, 8, 18, 29, 36, 43, 50, 58, 65, 73, 82, 88, 96, 103, 112, 122.5)
SAMPLE_START, SAMPLE_END = 82, 87.52
STAGE = {
    1: ("home", "demo"),
    2: ("write", "starters", "phrases"),
    3: ("hear", "question"),
    4: ("suggestions",),
    5: ("intent",),
    6: ("shaped",),
    7: ("self", "fragment"),
    8: ("refined",),
    9: ("write", "voice", "preview"),
    11: ("revise", "history"),
    12: ("show",),
    13: ("alternate", "advanced"),
    14: ("accessibility-active",),
}
DARK_PANELS = {4, 5, 6, 9, 14}
RAIL = {
    "zh": (
        ("中英双语辅助沟通工具", ("有些话，", "可以慢慢说。"), ("当你知道想说什么，却难以开口", "用自己的话，按自己的节奏。")),
        ("从首页开始", ("先看一个", "真实录音示例。"), ("听一遍原句，再对照停下与修订。", "看完可打开工作室自己试。")),
        ("写下你要说的话", ("先写一句", "自己的话。"), ("可以手动输入，也可以从起手句开始。", "常用表达点「存为短语」，下次直接用。")),
        ("点餐示例 · 听对方说", ("先听清", "对方的问题。"), ("征得同意后，点「听一个问题」。", "核对转写，也可以手动把问题改准确。")),
        ("点餐示例 · 回复建议", ("从几种说法中", "选一句。"), ("AI 根据问题给出可选说法。", "你可以直接念，也可以先点「改一改」。")),
        ("AI 续写 · 输入自己的意思", ("补几个词，", "让 AI 接着写。"), ("在「还想带点别的意思？」里输入要点。", "然后点击「按这个意思写」。")),
        ("AI 续写 · 查看结果", ("三个要点，", "变成一句完整的话。"), ("核对加份、少盐和不要辣这三个意思。", "点「改一改」可继续编辑。")),
        ("另一种录音方式", ("切到", "「我自己说」。"), ("麦克风开启后，尽量说出你想表达的词。", "原来的识别片段会显示出来。")),
        ("我自己说 · AI 整理", ("把断断续续的", "片段补成句子。"), ("AI 给出通顺的候选说法。", "核对意思，选一句，或者自己改。")),
        ("确认后再发声", ("选个音色，", "先试听。"), ("选择发声语言与音色，点「试听音色」。", "确认草稿后，再点「念出来」。")),
        ("这次由你决定发声", ("听见", "自己的话。"), ("高亮随朗读推进。", "播放过程中也能准备下一句。")),
        ("播放随时可停", ("停下。修订。", "按你的节奏重来。"), ("点「停止」保留草稿，再选「修订这句」。", "本次对话里念过的话也能「再用一次」。")),
        ("面对面也能用", ("用大字，", "给对方看。"), ("点「显示给他看」，整句会铺到屏幕上。", "适合嘈杂环境，或不方便放声音的时候。")),
        ("无需开麦也可用", ("手动输入，", "或者用示例。"), ("可以输入或修改问题，也可以用示例试试。", "高级设置里还能切换语音识别服务。")),
        ("中文与 English", ("表达方式，", "由你选择。"), ("切换语言，或者用大字、高对比、暗色模式。", "想说什么，由你决定。")),
    ),
    "en": (
        ("A BILINGUAL COMMUNICATION AID", ("Words can", "take their time."), ("When it’s hard to put what you mean into words.", "Your words, at your pace.")),
        ("START ON THE HOME PAGE", ("Hear a real", "recorded example."), ("Listen to a message being spoken, stopped, and revised.", "Then open the studio to try it yourself.")),
        ("WRITE YOUR MESSAGE", ("Start with", "your own words."), ("Type your draft or choose a starter phrase.", "Save a phrase you’ll want to use again.")),
        ("CAFÉ EXAMPLE · HEAR THEM OUT", ("Hear and check", "their question."), ("With consent, tap Listen to a question.", "Read the transcript and correct any mistakes.")),
        ("CAFÉ EXAMPLE · SUGGESTED REPLIES", ("Choose what", "sounds like you."), ("AI offers possible replies to their question.", "Choose Speak, or tap Edit to revise one first.")),
        ("AI CONTINUATION · ADD YOUR MEANING", ("Give it a few", "words to work with."), ("Type the details in Something else in mind?", "Then choose Shape my reply.")),
        ("AI CONTINUATION · CHECK THE RESULT", ("Three details.", "One complete reply."), ("Check that the reply keeps the meaning you entered.", "Use it as written, or tap Edit and make it yours.")),
        ("ANOTHER WAY TO RECORD", ("Choose", "I’ll speak."), ("Once the microphone is on, say whatever you can.", "You can check the words Xuyu heard.")),
        ("I’LL SPEAK · AI SMOOTHING", ("Turn fragments", "into a sentence."), ("AI suggests clearer versions of what you said.", "Pick the one you mean, or rewrite it yourself.")),
        ("SPEAK WHEN YOU CHOOSE", ("Pick a voice.", "Hear it first."), ("Set a voice and a language, then try Preview voice.", "Choose Speak message when the draft is ready.")),
        ("YOUR APPROVED MESSAGE", ("Hear", "your own words."), ("The highlights follow the speech.", "You can get your next draft ready while it plays.")),
        ("PAUSE ON YOUR TERMS", ("Stop. Revise.", "Try it again."), ("Stop playback and revise the draft anytime.", "Use earlier lines again during this conversation.")),
        ("COMMUNICATE FACE TO FACE", ("Show the words", "on the screen."), ("Show message opens your words in large text.", "Useful when audio is hard to hear or out of place.")),
        ("NO MICROPHONE NEEDED", ("Type a question.", "Or try a sample."), ("Type or correct a question, or try a recorded one.", "Choose a recognition service in advanced settings.")),
        ("CHINESE & ENGLISH", ("Make the words", "yours."), ("Switch languages or use larger text, high contrast, or dark mode.", "What you say is always up to you.")),
    ),
}
STORY = {
    "zh": {
        "question": "还要再加一份吗？",
        "choices": ("好，再加一份。", "不用加了，谢谢。", "我想再看一会儿。"),
        "intent": "不加份、少盐、不辣",
        "shaped": "不用加份了，麻烦少放盐，不要辣。",
        "fragment": "不加……少盐……不辣……",
        "refined": "不用再加了，请少放盐，也不要辣。",
        "intent_label": "还想带点别的意思？",
        "shape_button": "按这个意思写",
        "fragment_label": "你说的话（识别片段）",
        "result_label": "你可以这样说",
        "self_button": "开始说，我听着",
        "hear_button": "听一个问题",
        "speak": "念出来",
        "edit": "改一改",
        "cta": "打开工作室",
        "access": ("放大文字", "高对比", "English"),
    },
    "en": {
        "question": "Would you like another serving?",
        "choices": ("Yes, another serving, please.", "No, thank you.", "Could I have another minute?"),
        "intent": "no extra serving, less salt, not spicy",
        "shaped": "No extra, thanks. Could you use less salt and make it mild?",
        "fragment": "No extra… less salt… not spicy…",
        "refined": "No extra serving, please. Less salt and no spice, please.",
        "intent_label": "Something else in mind?",
        "shape_button": "Shape my reply",
        "fragment_label": "What you said (recognised)",
        "result_label": "YOUR POSSIBLE REPLIES",
        "self_button": "Start talking, I’m listening",
        "hear_button": "Listen to a question",
        "speak": "Speak",
        "edit": "Edit",
        "cta": "Open the studio",
        "access": ("Larger text", "High contrast", "中文"),
    },
}


def line_wrap(text, lang, size, width, family="body"):
    segments = list(text) if lang == "zh" else text.split(" ")
    join = "" if lang == "zh" else " "
    measured = base.font(lang, family, size)
    line = ""
    lines = []
    for piece in segments:
        candidate = line + join + piece if line else piece
        if line and measured.getlength(candidate) > width and not (lang == "zh" and piece in "，。？！、；：）》"):
            lines.append(line)
            line = piece
        else:
            line = candidate
    return lines + [line]


def paragraph(d, lang, text, x, y, width, size, color, family="body", spacing=1.28):
    for line in line_wrap(text, lang, size, width, family):
        base.txt(d, lang, line, x, y, size, color, family)
        y += size*spacing
    return y


@lru_cache
def frame_mask(size, radius):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0]-1, size[1]-1), radius, fill=255)
    return mask


def cut_index(t):
    return min(len(CUTS)-2, int(np.searchsorted(CUTS, t, side="right")-1))


class Film:
    def __init__(self, lang, shot_dir, manifest, sample_text, sample_length, cues):
        self.lang = lang
        self.shot_dir = shot_dir
        self.manifest = manifest
        self.sample_text = sample_text
        self.sample_length = sample_length
        self.cues = cues

    def read_capture(self, shot):
        if not self.shot_dir:
            return None
        mapping = self.manifest.get(self.lang, {}) if self.manifest else {}
        entry = mapping.get(shot)
        if isinstance(entry, str):
            entry = {"file": entry}
        if entry:
            options = [self.shot_dir / entry["file"]]
        else:
            options = list((self.shot_dir.parent/"guide-site-cuts").glob(f"{self.lang}-{shot}.*"))
            for pattern in (f"{self.lang}-{shot}.*", f"{shot}-{self.lang}.*",
                            f"{self.lang}/*{shot}.*", f"*{self.lang}*{shot}*"):
                options.extend(self.shot_dir.glob(pattern))
        primary = next((p for p in options if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")), None)
        if not primary:
            return None
        with Image.open(primary) as image:
            capture = image.convert("RGB")
        if entry and "crop" in entry:
            capture = capture.crop(entry["crop"])
        else:
            w, h = capture.size
            if shot == "home":
                capture = capture.crop((0, round(h*.17), w, round(h*.85)))
            elif shot == "write":
                top = capture.crop((0, 0, w, round(h*.48)))
                bottom = capture.crop((0, round(h*.81), w, h))
                combined = Image.new("RGB", (w, top.height+bottom.height), base.CREAM)
                combined.paste(top, (0, 0))
                combined.paste(bottom, (0, top.height))
                capture = combined
            elif shot == "revise":
                top = capture.crop((0, 0, w, round(h*.43)))
                bottom = capture.crop((0, round(h*.79), w, h))
                combined = Image.new("RGB", (w, top.height+bottom.height), base.CREAM)
                combined.paste(top, (0, 0))
                combined.paste(bottom, (0, top.height))
                capture = combined
            elif shot in ("shaped", "refined"):
                capture = capture.crop((0, 0, w, min(h, 183)))
            elif shot == "suggestions":
                capture = capture.crop((0, 0, w, min(h, 360)))
            elif shot == "question":
                top = capture.crop((0, 0, w, min(h, 120)))
                editor = capture.crop((0, min(h-1, 173), w, min(h, 293)))
                button = capture.crop((0, min(h-1, 413), w, min(h, 480)))
                combined = Image.new("RGB", (w, top.height+editor.height+button.height), base.CREAM)
                combined.paste(top, (0, 0))
                combined.paste(editor, (0, top.height))
                combined.paste(button, (0, top.height+editor.height))
                capture = combined
            elif shot == "hear":
                capture = capture.crop((0, 0, min(w, 685), min(h, 278)))
            elif shot == "self":
                top = capture.crop((min(530, w//2), 0, w, min(h, 151)))
                bottom = capture.crop((0, min(h-2, 153), min(w, 660), min(h, 239)))
                combined = Image.new("RGB", (max(top.width, bottom.width), top.height+bottom.height), base.CREAM)
                combined.paste(top, (0, 0))
                combined.paste(bottom, (0, top.height))
                capture = combined
            elif shot == "alternate":
                capture = capture.crop((0, min(125, h//2), min(w, 750), h))
            elif shot == "accessibility":
                capture = capture.crop((int(w*.45), 0, w, h))
        return capture

    @lru_cache
    def capture_group(self, shots, width, height):
        images = [self.read_capture(shot) for shot in shots]
        images = [image for image in images if image]
        if not images:
            return ()
        gap = 12
        raw = [ImageOps.contain(img, (width, height), Image.Resampling.LANCZOS) for img in images]
        limit = height-gap*(len(raw)-1)
        scale = min(1, limit / max(1,sum(img.height for img in raw)))
        return tuple(
            img.resize((round(img.width*scale), round(img.height*scale)), Image.Resampling.LANCZOS)
            for img in raw
        )

    @lru_cache
    def foundation(self, idx):
        lang = self.lang
        art = base.background(False).copy()
        d = ImageDraw.Draw(art)
        base.brand(d, lang)
        d.line((74, 100, 1205, 100), fill=base.RULER, width=1)
        accent, ink, muted = base.RED, base.INK, base.MUTED
        kicker, title, notes = RAIL[lang][idx]
        if idx == 0:
            base.track(d, lang, kicker, 80, 169, accent, 18)
            for i, label in enumerate(title):
                base.fitted(d, lang, label, 75, 236+101*i, 93 if lang == "zh" else 92, 710,
                            ink if i == 0 else accent, "serif")
            y = 449
            for note in notes:
                y = paragraph(d, lang, note, 81, y, 680, 31, muted) + 9
        elif idx == 10:
            base.track(d, lang, kicker, 81, 125, accent, 17)
            base.fitted(d, lang, " ".join(title) if lang == "en" else "".join(title),
                        78, 160, 61, 1000, ink, "serif")
        else:
            base.track(d, lang, kicker, 80, 145, accent, 15)
            for line, label in enumerate(title):
                base.fitted(d, lang, label, 75, 205+75*line, 69 if lang == "zh" else 64, 474,
                            ink if line == 0 else accent, "serif")
            y = 394
            for note in notes:
                y = paragraph(d, lang, note, 81, y, 452, 29 if lang == "zh" else 26, muted) + 12
        return art

    def right_capture(self, pic, idx):
        dark = idx in DARK_PANELS
        d = ImageDraw.Draw(pic)
        x, y, width, height = 565, 115, 637, 429
        d.rounded_rectangle((x+8, y+11, x+width+8, y+height+11), 10,
                            fill="#1d1510" if dark else "#deccb5")
        d.rounded_rectangle((x, y, x+width, y+height), 10,
                            fill="#433026" if dark else "#fffaf1", outline="#845846" if dark else base.RULER, width=2)
        repeat_text = {5: "intent", 6: "shaped", 8: "refined"}
        evidence = repeat_text.get(idx)
        reserved = 150 if evidence else 58 if idx == 3 else 0
        images = self.capture_group(STAGE[idx], width-26, height-26-reserved)
        if not images and idx == 14:
            images = self.capture_group(("accessibility",), width-26, height-26)
        if images:
            gap = 12
            total = sum(img.height for img in images)+gap*(len(images)-1)
            row = round(y+(height-reserved-total)/2)
            for cap in images:
                location = (round(x+(width-cap.width)/2), row)
                pic.paste(cap, location, frame_mask(cap.size, 5))
                row += cap.height+gap
            if evidence:
                lang = self.lang
                c = STORY[lang]
                color = base.CREAM if dark else base.INK
                accent = base.PINK if dark else base.RED
                top = y+height-reserved
                d.line((x+26, top, x+width-26, top), fill="#926357" if dark else base.RULER, width=1)
                label = c["shape_button"] if idx == 5 else c["result_label"]
                base.track(d, lang, label, x+28, top+16, accent, 18)
                paragraph(d, lang, c[evidence], x+28, top+51, width-56, 35, color, "serif", 1.19)
            if idx == 3:
                line = "停顿自动结束 / 完成录音" if self.lang == "zh" else "Pause to end, or tap Finish recording"
                base.fitted(d, self.lang, line, x+28, y+height-41, 24, width-56, base.RED, "bold")
            return

        # Design proofs can render before live screenshots are recorded.
        if idx == 2:
            card = Image.new("RGB", (W, H), "#fef6e9")
            base.write_panel(ImageDraw.Draw(card), self.lang, 6)
            inset = card.crop((670, 150, 1210, 552))
            pic.paste(inset, (int(x+47), int(y+43)))
            return
        self.fallback_card(d, idx, x, y, width)

    def fallback_card(self, d, idx, x, y, width):
        lang = self.lang
        c = STORY[lang]
        basic = base.COPY[lang]
        dark = idx in DARK_PANELS
        accent = base.PINK if dark else base.RED
        ink = base.CREAM if dark else base.INK
        muted = "#ccb4a0" if dark else base.MUTED
        box = "#392920" if dark else "#f6ebdd"
        x += 28
        y += 31
        content = width-56
        if idx == 1:
            base.track(d, lang, "录音示例" if lang == "zh" else "RECORDED EXAMPLE", x, y, accent, 16)
            for row, title in enumerate(("原句", "中途停下", "修订后") if lang == "zh" else ("Original", "Stop", "Revised")):
                base.button(d, lang, (x+187*row, y+55, x+173+187*row, y+100), title, active=row == 0)
            base.waves(d, x+content/2, y+254, .6, scale=.59)
            base.button(d, lang, (x, y+366, x+227, y+420), c["cta"], active=True)
            return
        if idx == 3 or idx == 7:
            mode = basic["tabs"][idx == 7]
            base.button(d, lang, (x, y, x+content, y+54), mode, active=True)
            base.button(d, lang, (x, y+75, x+content, y+126), c["self_button"] if idx == 7 else c["hear_button"])
            base.track(d, lang, c["fragment_label"] if idx == 7 else basic["listenlabel"], x+2, y+181, accent, 16)
            box_y = y+220
            fragment = c["fragment"] if idx == 7 else c["question"]
            d.rounded_rectangle((x, box_y, x+content, box_y+121), 5, fill=box)
            paragraph(d, lang, fragment, x+17, box_y+26, content-34, 31, ink, "serif")
            return
        if idx == 4 or idx in (6, 8):
            if idx == 4:
                pretext = c["question"]
                replies = c["choices"]
                heading = basic["listenlabel"]
            else:
                pretext = c["intent"] if idx == 6 else c["fragment"]
                replies = (c["shaped"] if idx == 6 else c["refined"],)
                heading = c["intent_label"] if idx == 6 else c["fragment_label"]
            base.track(d, lang, heading, x, y, accent, 16)
            after = paragraph(d, lang, pretext, x, y+33, content, 27, ink)
            line = after + 29
            d.line((x, line-10, x+content, line-10), fill=base.RULER if not dark else "#684b3b", width=1)
            base.track(d, lang, c["result_label"], x, line+11, accent, 16)
            card_y = line + 46
            for row, reply in enumerate(replies):
                row_h = 69 if idx == 4 else 172
                d.rounded_rectangle((x, card_y, x+content, card_y+row_h), 4,
                                    fill=box, outline="#a94b35" if row == 0 else "#a38970", width=1)
                after = paragraph(d, lang, reply, x+15, card_y+20, content-30, 25 if idx == 4 else 31, ink, "serif")
                if idx != 4:
                    base.button(d, lang, (x+15, after+8, x+132, after+48), c["speak"], active=True)
                    base.button(d, lang, (x+143, after+8, x+240, after+48), c["edit"], dark=dark)
                card_y += row_h+10
            return
        if idx == 5:
            base.track(d, lang, basic["listenlabel"], x, y, accent, 16)
            paragraph(d, lang, c["question"], x, y+37, content, 31, ink, "serif")
            base.txt(d, lang, c["intent_label"], x, y+141, 24, ink, "bold")
            d.rounded_rectangle((x, y+188, x+content, y+257), 5, fill=base.CREAM, outline=base.RED, width=2)
            base.fitted(d, lang, c["intent"], x+16, y+208, 27, content-34, base.INK)
            base.button(d, lang, (x, y+285, x+247, y+342), c["shape_button"], active=True)
            return
        if idx == 9:
            base.track(d, lang, basic["draft"], x, y, accent, 16)
            paragraph(d, lang, c["shaped"], x, y+51, content, 35, ink, "serif")
            base.button(d, lang, (x, y+201, x+content, y+258), basic["voice_option"], dark=dark)
            base.button(d, lang, (x, y+279, x+236, y+336), basic["voice_preview"], dark=dark)
            base.button(d, lang, (x+251, y+279, x+content, y+336), basic["ready"], active=True)
            return
        if idx == 11:
            base.track(d, lang, "播放与修订" if lang == "zh" else "PLAYBACK & REVISION", x, y, accent, 16)
            base.button(d, lang, (x, y+51, x+171, y+105), "停止" if lang == "zh" else "Stop", active=True)
            base.button(d, lang, (x+191, y+51, x+content, y+105), "修订这句" if lang == "zh" else "Revise this message")
            base.track(d, lang, "这段对话" if lang == "zh" else "IN THIS CONVERSATION", x, y+168, accent, 16)
            after = paragraph(d, lang, c["shaped"], x, y+216, content, 31, ink, "serif")
            base.button(d, lang, (x, after+29, x+231, after+76), "再用一次" if lang == "zh" else "Use again")
            return
        if idx == 12:
            base.track(d, lang, "给你的一句话" if lang == "zh" else "A MESSAGE FOR YOU", x, y, accent, 17)
            paragraph(d, lang, c["shaped"], x, y+87, content, 49, ink, "serif", 1.35)
            base.track(d, lang, "只有文字 · 没有在放声音" if lang == "zh" else "TEXT ONLY · NO AUDIO IS PLAYING", x, y+358, muted, 15)
            return
        if idx == 13:
            alternate = ("输入或修改问题", "用一个示例问题试试", "高级：改用我自己的语音服务") if lang == "zh" else (
                "Type or correct the question", "Try a recorded question", "Advanced: use my own speech service",
            )
            for row, label in enumerate(alternate):
                base.button(d, lang, (x, y+row*106, x+content, y+row*106+60), label, active=row==0)
        if idx == 14:
            for row, label in enumerate(c["access"]):
                base.button(d, lang, (x, y+row*79, x+content, y+row*79+55), label, dark=dark)
            base.button(d, lang, (x, y+302, x+253, y+366), c["cta"], active=True)

    def playback(self, pic, t):
        lang = self.lang
        d = ImageDraw.Draw(pic)
        dark = True
        x, y = 79, 233
        d.rounded_rectangle((x, y, 1203, 569), 10, fill="#3a2a21", outline="#795747", width=2)
        basic = base.COPY[lang]
        base.track(d, lang, basic["draft"], x+32, y+31, base.PINK, 16)
        actual = SAMPLE_START <= t < SAMPLE_START + self.sample_length
        elapsed = max(0, min(1, (t-SAMPLE_START) / max(.1, self.sample_length)))
        words = []
        for word in (list(self.sample_text) if lang == "zh" else self.sample_text.split(" ")):
            words.append(word if lang == "zh" else word+" ")
        row = 0
        position = x+33
        f = base.font(lang, "serif", 43)
        count = round(elapsed*len(words))
        for i, word in enumerate(words):
            width = f.getlength(word)
            if position+width>1165:
                position = x+33
                row += 1
            top = y+94+row*60
            active = i == count and actual
            if active:
                d.rounded_rectangle((position-3, top-6, position+width+2, top+48), 4, fill="#d68667")
            fg = base.INK if active else base.CREAM if i<count else "#d1bba9"
            d.text((position, top), word, font=f, fill=fg, anchor="lt")
            position += width
        base.button(d, lang, (x+33, y+244, x+249, y+300), basic["play"] if actual else basic["ready"], active=True, dark=dark)
        base.button(d, lang, (x+264, y+244, x+452, y+300), "停止" if lang == "zh" else "Stop", dark=dark)
        for i in range(25):
            center = 786+14*i
            height = 8+25*math.sin(i*1.44)**2
            d.rounded_rectangle((center, y+272-height/2, center+6, y+272+height/2), 3,
                                fill=base.PINK if actual else "#8a6051")

    @lru_cache
    def scene_body(self, idx):
        lang = self.lang
        pic = self.foundation(idx).copy()
        d = ImageDraw.Draw(pic)
        if idx == 0:
            base.waves(d, 964, 338, .6, scale=1.10)
        elif idx != 10:
            self.right_capture(pic, idx)
            if idx == 14:
                base.button(d, lang, (82, 517, 315, 568), STORY[lang]["cta"]+"  →", active=True, dark=True)
        return pic

    def scene(self, idx, t):
        pic = self.scene_body(idx).copy()
        if idx == 10:
            self.playback(pic, t)
        d = ImageDraw.Draw(pic)
        d.rectangle((0, FOOTER_TOP, W, H), fill="#f1e5d4")
        d.line((81, FOOTER_TOP, 1202, FOOTER_TOP), fill="#cfb69e", width=1)
        d.line((81, FOOTER_TOP, 81+(1202-81)*min(1, t/CUTS[-1]), FOOTER_TOP), fill="#ad5944", width=2)
        return pic

    @lru_cache
    def caption(self, words):
        lang = self.lang
        rows = words.splitlines()
        line_step = 54
        box_height = 51+line_step*(len(rows)-1)
        layer = Image.new("RGBA", (W, box_height))
        d = ImageDraw.Draw(layer)
        for row, line in enumerate(rows):
            base.txt(d, lang, line, W/2, 2+line_step*row, CAPTION_FONT, "#34251c", "body", "mt")
        return layer

    def frame(self, t):
        idx = cut_index(t)
        pic = self.scene(idx, t)
        active_cue = next((words for start, stop, words in self.cues if start <= t < stop), None)
        if active_cue:
            caption = self.caption(active_cue)
            pic.paste(caption, (0, CAPTION_TOP), caption)
        return pic


def locate_audio(folder, language, name):
    if not folder:
        return None
    for extension in (".wav", ".mp3", ".m4a", ".ogg"):
        for path in (folder / f"{language}-{name}{extension}", folder / language / f"{name}{extension}"):
            if path.is_file():
                return path
    return None


def decode(path, ceiling=None):
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000"]
    if ceiling:
        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(path),
        ]))
        if duration > ceiling:
            command.extend(("-af", f"atempo={min(1.45, duration/ceiling):.5f}"))
    return np.frombuffer(subprocess.check_output(command+["-f", "f32le", "-"]), dtype="<f4")


def vtt_stamp(value):
    ms = round(value*1000)
    return f"{ms//60000:02}:{ms//1000%60:02}.{ms%1000:03}"


def narration_entries(args):
    if args.narration and not args.transcript:
        raise ValueError("Narration requires copy for captions.")
    if not args.transcript:
        return [], None
    raw = json.loads(args.transcript.read_text(encoding="utf-8-sig"))
    if raw["duration"] != CUTS[-1]:
        raise ValueError("Narration and video must have the same duration.")
    items = []
    example = None
    for cue in raw["cues"]:
        ident = cue["id"]
        audio = locate_audio(args.narration, args.lang, ident)
        if args.narration and audio is None and not args.still:
            raise ValueError(f"Narration cue {ident} missing for {args.lang}.")
        if ident == "example":
            example = (cue[args.lang], audio)
        else:
            items.append((cue["start"], cue["end"], cue[args.lang], audio))
    return items, example


def mix_audio(narration, speech):
    sr = 48000
    length = int(CUTS[-1]*sr)
    bed = np.zeros(length, dtype=np.float32)
    audible = np.zeros(length, dtype=np.float32)
    duck = np.ones(length, dtype=np.float32)
    voice_cues = []
    motifs = ((48, 60, 64, 67), (50, 62, 65, 69), (53, 65, 69, 72), (55, 62, 67, 71))
    for index, start in enumerate(np.arange(.20, CUTS[-1]-1.3, 3.8)):
        pitches = motifs[index%len(motifs)]
        for j, note in enumerate(pitches):
            at = int((start+j*.41)*sr)
            n = min(length-at, int(2.2*sr))
            timer = np.arange(n)/sr
            freq = 440*2**((note-69)/12)
            phase = 2*np.pi*timer*freq
            env = (1-np.exp(-timer*55))*np.exp(-timer*2.15)
            timbre = np.sin(phase+.06*np.sin(19*timer)) + .19*np.sin(phase*2.001)*np.exp(-timer*2)
            bed[at:at+n] += np.float32(timbre*env*(.11 if j == 0 else .057))
    for start, stop, line, path in narration+[(SAMPLE_START, SAMPLE_END, speech[0], speech[1])]:
        if path is None:
            continue
        data = decode(path, stop-start)
        used = data[:round((stop-start)*sr)]
        begin = round(start*sr)
        end = begin+len(used)
        voiced_rms = np.sqrt(np.mean(used**2)) if len(used) else 0
        gain = min(.115/max(voiced_rms,.008), .74/max(.025,np.max(np.abs(used))))
        audible[begin:end] += used*gain
        flank = int(.18*sr)
        duck[begin-flank:begin] = np.minimum(duck[begin-flank:begin], np.linspace(1,.25,flank))
        duck[begin:end] = np.minimum(duck[begin:end], .25)
        duck[end:end+flank] = np.minimum(duck[end:end+flank], np.linspace(.25,1,flank))
        voice_cues.append((start, end/sr, line))
    bed *= duck
    bed[-sr:] *= np.linspace(1,0,sr,dtype=np.float32)
    return np.clip(bed+audible, -.88,.88), sorted(voice_cues)


def caption_breaks(text, lang, valid_words=None):
    if lang == "en":
        return [match.end() for match in re.finditer(r"\S+(?=\s)", text)]
    closing = "，。？！、；：）》」』】”"
    opening = "（《「『【“"
    return [
        i for i in range(1, len(text))
        if (valid_words is None or i in valid_words)
        and text[i] not in closing
        and text[i-1] not in opening
        and not (text[i-1].isascii() and text[i-1].isalnum() and text[i].isascii() and text[i].isalnum())
    ]


def break_preference(prefix, suffix, lang):
    if prefix.endswith(("。", "！", "？", ".", "!", "?")):
        return -350 if lang == "zh" else -200
    if lang == "zh" and prefix.endswith(("，", "；", "：", "、")):
        return -280
    if prefix.endswith(("，", "；", "：", ",", ";", ":")):
        return -132
    if lang == "en":
        last = prefix.rsplit(maxsplit=1)[-1].casefold()
        if last in {"a", "an", "the", "to", "your", "its", "our", "and", "or", "with", "of", "in"}:
            return 170
        if suffix.casefold().startswith(("then ", "or ", "when ", "so ", "and ")):
            return -37
    return 0


def subtitle_lines(text, lang, measure, valid_words=None):
    if measure(text) <= CAPTION_WIDTH:
        return (text,)
    options = []
    for index in caption_breaks(text, lang, valid_words):
        left, right = text[:index].strip(), text[index:].strip()
        a, b = measure(left), measure(right)
        if left and right and max(a, b) <= CAPTION_WIDTH:
            small = max(0, 415-min(a,b))*2
            options.append((abs(a-b)*.78+small+break_preference(left, right, lang), (left, right)))
    return min(options, key=lambda item: item[0])[1] if options else None


def split_subtitle(text, lang, valid_words=None):
    measure = base.font(lang, "body", CAPTION_FONT).getlength
    remaining = " ".join(text.split())
    while remaining:
        whole = subtitle_lines(remaining, lang, measure, valid_words)
        if whole:
            yield whole
            return
        candidates = []
        for offset in caption_breaks(remaining, lang, valid_words):
            chunk, rest = remaining[:offset].strip(), remaining[offset:].strip()
            if not chunk or not rest:
                continue
            width = measure(chunk)
            if width < CAPTION_WIDTH*.91:
                continue
            if width > CAPTION_WIDTH*2:
                break
            lines = subtitle_lines(chunk, lang, measure, valid_words)
            if lines:
                clause = break_preference(chunk, rest, lang)
                forward = abs(width-measure(rest))*.44
                few = max(0, CAPTION_WIDTH*.41-measure(rest))*2
                next_offset = offset + (len(remaining[offset:])-len(remaining[offset:].lstrip()))
                candidates.append((forward + few + clause, lines, rest, next_offset))
        if not candidates:
            # Inputs come from the authored narration script. This also keeps an
            # unexpectedly long single token visible without stalling rendering.
            yield tuple(line_wrap(remaining, lang, CAPTION_FONT, CAPTION_WIDTH)[:2])
            return
        _, lines, remaining, next_offset = min(candidates, key=lambda item: item[0])
        if valid_words is not None:
            valid_words = {index-next_offset for index in valid_words if index > next_offset}
        yield lines


def caption_cues(lang, speech_cues):
    compact = [" ".join(line.split()) for _, _, line in speech_cues]
    word_ends = [None]*len(compact)
    if lang == "zh":
        script = """
        const fs = require("node:fs");
        const input = JSON.parse(fs.readFileSync(0, "utf8"));
        const segmenter = new Intl.Segmenter("zh-CN", {granularity: "word"});
        process.stdout.write(JSON.stringify(input.map(text => {
          let index = 0;
          return Array.from(segmenter.segment(text), ({segment}) => index += Array.from(segment).length);
        })));
        """
        result = subprocess.check_output(["node", "-e", script], input=json.dumps(compact).encode("utf-8"))
        word_ends = [set(ends) for ends in json.loads(result)]
    split = []
    for (start, end, _), line, ends in zip(speech_cues, compact, word_ends):
        groups = ["\n".join(rows) for rows in split_subtitle(line, lang, ends)]
        counts = [max(1, len(group.replace(" ", "").replace("\n", ""))) for group in groups]
        total = sum(counts)
        cursor = start
        for words, count in zip(groups, counts):
            stop = cursor+(end-start)*count/total
            split.append((cursor, stop, words))
            cursor = stop
    return split


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lang", choices=("zh", "en"))
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--captures", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--narration", type=Path)
    parser.add_argument("--transcript", type=Path)
    parser.add_argument("--still", action="store_true")
    parser.add_argument("--at", nargs="*", type=float, default=())
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args()
    lang = args.lang
    args.scratch.mkdir(parents=True, exist_ok=True)
    recorded = args.site/"public"/"demo"/("revised-en" if lang == "en" else "revised")
    demo = json.loads(recorded.with_suffix(".json").read_text(encoding="utf-8"))
    narration, preferred = narration_entries(args)
    sample = preferred if preferred and preferred[1] else (demo["text"], recorded.with_suffix(".mp3"))
    sample_length = min(SAMPLE_END-SAMPLE_START, len(decode(sample[1], SAMPLE_END-SAMPLE_START))/48000)
    if args.still:
        cues = [(start, end, line) for start, end, line, path in narration]
        cues.append((SAMPLE_START, SAMPLE_START+sample_length, sample[0]))
    else:
        wave, cues = mix_audio(narration, sample)
    cues = caption_cues(lang, cues)
    mapping = json.loads(args.manifest.read_text(encoding="utf-8-sig")) if args.manifest else {}
    film = Film(lang, args.captures, mapping, sample[0], sample_length, cues)
    column, thumb_width, thumb_height = 2, 480, 270
    contact = Image.new("RGB", (thumb_width*column, thumb_height*math.ceil((len(CUTS)-1)/column)), base.CREAM)
    for i in range(len(CUTS)-1):
        middle = (CUTS[i]+CUTS[i+1])/2
        sample_frame = film.frame(middle).resize((thumb_width,thumb_height), Image.Resampling.LANCZOS)
        contact.paste(sample_frame, ((i%column)*thumb_width, (i//column)*thumb_height))
    contact.save(args.scratch / f"xuyu-full-{lang}-frames.webp", quality=91)
    for seconds in args.at:
        film.frame(seconds).save(args.scratch / f"xuyu-{lang}-{seconds:g}s.webp", quality=94)
    if args.still:
        return
    stem = f"xuyu-{lang}"
    audio_path = args.scratch / f"xuyu-full-{lang}.f32"
    wave.tofile(audio_path)
    video = args.scratch / f"{stem}.mp4"
    command = [
        "ffmpeg", "-hide_banner", "-v", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "1",
        "-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-threads", "3",
        "-c:a", "aac", "-b:a", "112k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=8",
        "-ar", "48000", "-movflags", "+faststart", "-shortest", str(video),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for frame_index in range(round(CUTS[-1]*FPS)):
            encoder.stdin.write(film.frame(frame_index/FPS).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoding failed")
    poster = args.scratch / f"{stem}.webp"
    film.frame(0).save(poster, quality=89)
    captions = args.scratch / f"{stem}.vtt"
    captions.write_text(
        "WEBVTT\n\n"+ "\n\n".join(f"{vtt_stamp(start)} --> {vtt_stamp(end)}\n{line}" for start, end, line in cues)+"\n",
        encoding="utf-8",
    )
    if args.install:
        asset_dir = args.site / "public" / "intro"
        asset_dir.mkdir(exist_ok=True)
        for artifact in (video, poster, captions):
            shutil.copy2(artifact, asset_dir / artifact.name)
    print(f"{lang}: {video.stat().st_size:,} bytes; {len(cues)} captions; {len(narration)} narration clips")


if __name__ == "__main__":
    main()
