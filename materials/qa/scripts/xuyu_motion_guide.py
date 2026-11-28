"""Animated companion to the original bilingual narration and product workflow."""

from pathlib import Path
from functools import lru_cache
import argparse
import bisect
import json
import math
import re
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import xuyu_action_motion as motion
import xuyu_full_intro as guide
import xuyu_intro as design


W, H, FPS = 1280, 720, 24
HERE = Path(__file__).parent
BG = "#171122"
PANEL = "#20182e"
PANEL_HIGHLIGHT = "#2a203a"
EDGE = "#533d6f"
INK = "#fcf8ff"
DIM = "#b8a5cd"
ACCENT = "#f2a7fa"
VIOLET = "#ab73ff"
FRAME = motion.Box(352, 100, 1208, 558)

SIX = {
    "zh": ("从示例开始", "写与保存", "听问题", "AI 续写", "朗读和修订", "显示与设置"),
    "en": ("Start with a demo", "Write and save", "Hear a question", "Shape a reply", "Speak and revise", "Show and settings"),
}
HEAD = {
    "zh": ("有些话，可以慢慢说。", "真实录音示例", "写与保存", "听一个问题", "给我几个说法",
           "按这个意思写", "核对完整回复", "我自己说", "把片段理顺", "试听音色",
           "念出来", "停止与修订", "显示给他看", "也可以不用开麦", "双语与辅助显示"),
    "en": ("Words can take their time.", "A real recorded demo", "Write and save", "Listen to a question",
           "Suggest replies", "Shape my reply", "Check the complete reply", "I’ll speak", "Smooth out the fragments",
           "Preview voice", "Speak message", "Stop and revise", "Show message", "Type or try a sample", "Language and accessibility"),
}
TRACK = (0, 0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4, 5, 5, 5)
GUIDE_LABELS = {
    "zh": ("原句", "打断", "修订", "对方的问题", "你的意思", "完整回复", "麦克风已开", "转写", "补成句子", "示例录音"),
    "en": ("Original", "Interrupt", "Revise", "Question", "Your meaning", "Complete reply", "Mic on", "Transcribe", "Complete it", "Recorded example"),
}
HIGHLIGHTS = {
    "zh": ("按这个意思写", "显示给他看", "我自己说", "听对方说", "给我几个说法", "不是", "少盐", "不辣",
           "存为短语", "试听", "高对比", "暗色模式", "大字", "声"),
    "en": ("Shape my reply", "Show message", "Hear them out", "Suggest replies", "I'll speak", "not spicy",
           "less salt", "Save", "Preview", "high contrast", "dark mode", "large type", "Chinese and English", "revise"),
}


def font(lang, size, weight="body"):
    return design.font(lang, weight, size)


def label(d, lang, value, location, size=28, color=INK, anchor="lt", weight="body"):
    d.text(location, value, font=font(lang, size, weight), fill=color, anchor=anchor)


def fit(d, lang, value, x, y, width, size, color=INK, weight="bold"):
    while font(lang, size, weight).getlength(value) > width and size > 15:
        size -= 1
    label(d, lang, value, (x, y), size, color, weight=weight)


def rounded(d, box, fill, outline=None, radius=12, width=1):
    rect = box.as_pixels() if isinstance(box, motion.Box) else box
    d.rounded_rectangle(rect, radius, fill=fill, outline=outline, width=width)


def shade(a, b, weight):
    return tuple(round(x+(y-x)*weight) for x, y in zip(a, b))


def reveal_by_words(value, lang, local, duration):
    tokens = list(value) if lang == "zh" else re.findall(r"\S+\s*", value)
    return "".join(tokens[:round(len(tokens)*min(1, max(0, local/duration)))])


def subtitle_break(value, lang, width=1062):
    return guide.line_wrap(value, lang, 46, width, "bold"), 46


def read_vtt(path):
    raw = path.read_text(encoding="utf-8-sig")
    to_sec = lambda value: sum(float(part)*(60**i) for i, part in enumerate(reversed(value.split(":"))))
    out = []
    for block in re.split(r"\r?\n\r?\n",raw):
        lines = block.strip().splitlines()
        if lines and " --> " in lines[0]:
            start, end = lines[0].split(" --> ",1)
            out.append((to_sec(start),to_sec(end)," ".join(lines[1:])))
    return out


@lru_cache
def violet_background():
    xx = np.linspace(0,1,W,dtype=np.float32)[None,:]
    yy = np.linspace(0,1,H,dtype=np.float32)[:,None]
    indigo = np.exp(-((xx-.87)**2/.12+(yy-.16)**2/.40))
    plum = np.exp(-((xx-.14)**2/.21+(yy-.86)**2/.58))
    start = np.asarray((20,15,29),np.float32)
    color = start+indigo[:,:,None]*np.asarray((21,12,39))+plum[:,:,None]*np.asarray((17,5,25))
    return Image.fromarray(np.uint8(color), "RGB")


@lru_cache
def soft_glow(phase):
    # A stationary edge wash. Low-contrast intensity changes stay outside the UI.
    a = .4+.6*(phase/11)
    x = np.linspace(-1,1,300,dtype=np.float32)[None,:]
    y = np.linspace(-1,1,96,dtype=np.float32)[:,None]
    alpha = np.uint8(np.exp(-(x*x*3.8+y*y*4.9))*31*a)
    glow = Image.new("RGBA",(300,96),(159,87,233,0))
    glow.putalpha(Image.fromarray(alpha,"L"))
    return glow


class MotionFilm:
    def __init__(self, lang, directory, subtitles, sample, caption_manifest=None, live=None, live_self=None):
        self.lang = lang
        self.sample = sample
        self.source = guide.Film(lang,directory,{},sample,4.5,())
        self.cues = subtitles
        self.caption_manifest = caption_manifest or ()
        self.starts = [cue[0] for cue in subtitles]
        self.live = live
        self.live_self = live_self

    @lru_cache
    def ui(self, name, bounds):
        image = self.source.read_capture(name)
        if image is None:
            return None, None
        place = motion.Placement(image.size,bounds)
        sized = image.resize((round(image.width*place.scale),round(image.height*place.scale)), Image.Resampling.LANCZOS)
        return sized,place

    def paste(self, pic, name, bounds):
        image, placement = self.ui(name,bounds)
        if image is None:
            return None
        top_left = tuple(round(v) for v in placement.point((0,0)))
        pic.paste(image,top_left,guide.frame_mask(image.size,7))
        return placement

    @lru_cache
    def skeleton(self, idx):
        lang=self.lang
        pic=violet_background().copy()
        d=ImageDraw.Draw(pic)
        for i in range(3):
            y=52+i*6
            d.line([(65+dx,y+1.8*math.sin(dx/5+i)) for dx in range(26)],fill=ACCENT,width=2)
        fit(d,lang,"续语传心" if lang=="zh" else "Xuyu",103,44,200,32)
        d.line((64,84,1208,84),fill="#4c3664",width=1)
        fit(d,lang,"辅助沟通" if lang=="zh" else "Communication studio",930,50,278,20,DIM,"body")
        rounded(d,FRAME,PANEL,EDGE,17,2)
        divider = 161 if (idx in (5,6) and self.live) or (idx==7 and self.live_self) else 177
        d.line((FRAME.left+19,divider,FRAME.right-19,divider),fill="#443253",width=1)
        fit(d,lang,HEAD[lang][idx],374,121,775,35)
        for i, title in enumerate(SIX[lang]):
            y=155+61*i
            active=i==TRACK[idx]
            if active:
                rounded(d,(63,y,319,y+48),"#49285f","#9463b1",10)
                d.rounded_rectangle((63,y+7,68,y+41),3,fill=ACCENT)
            d.ellipse((78,y+20,86,y+28),fill=ACCENT if active else "#755986")
            fit(d,lang,title,101,y+11,201,26,INK if active else DIM,"bold")
        return pic

    def upper_caption(self, pic, t):
        i=bisect.bisect_right(self.starts,t)-1
        if i<0:
            return
        start,end,original=self.cues[i]
        if not start<=t<end:
            return
        phase = next((c for c in self.caption_manifest if c["start"]<=t<c["end"]),None)
        text=phase["text"] if phase else original
        emphasis=phase.get("emphasis","") if phase else ""
        emphasis=emphasis or next((term for term in HIGHLIGHTS[self.lang] if term.casefold() in text.casefold()),"")
        rows,size=subtitle_break(text,self.lang)
        if len(rows)>2:
            # The original exact cue remains available to the optional subtitle track.
            mark=min(len(rows)-2,int((t-start)/(end-start)*len(rows)/2)*2)
            rows=rows[mark:mark+2]
        d=ImageDraw.Draw(pic)
        opacity=motion.smooth((t-(phase["start"] if phase else start))/.11)
        white=shade((200,184,219),(252,248,255),opacity)
        highlight=shade((191,145,221),(247,165,255),opacity)
        ft=font(self.lang,size,"bold")
        width=math.ceil(max(ft.getlength(row) for row in rows))+47
        x=(W-width)//2
        rounded(d,(x,590,x+width,652+44*(len(rows)-1)),"#21182d","#4c385f",19)
        for j,row in enumerate(rows):
            y=(642 if self.lang=="zh" else 638)+j*44
            x=W/2-ft.getlength(row)/2
            index=row.casefold().find(emphasis.casefold()) if emphasis else -1
            if index<0:
                d.text((x,y),row,font=ft,fill=white,anchor="ls")
            else:
                parts=(row[:index],row[index:index+len(emphasis)],row[index+len(emphasis):])
                for k,part in enumerate(parts):
                    d.text((x,y),part,font=ft,fill=highlight if k==1 else white,anchor="ls")
                    x+=ft.getlength(part)

    def pointer(self, pic, seconds, stop, at):
        layer=Image.new("RGBA",(W,H))
        p=motion.cursor_at(seconds,((max(0,at-.48),(stop[0]+58,stop[1]+32)),(at-.08,stop),(at+.45,stop)))
        motion.draw_click(layer,stop,seconds-at,(225,139,252))
        motion.draw_cursor(layer,p,.8)
        pic.paste(layer,(0,0),layer)

    def focus(self,pic,box,hue=VIOLET):
        rounded(ImageDraw.Draw(pic),box,None,hue,8,3)

    def chip(self,pic,text,position,width,active=False):
        x,y=position
        d=ImageDraw.Draw(pic)
        rounded(d,(x,y,x+width,y+41),"#4a2861" if active else "#2a203d","#aa70d2" if active else EDGE,20)
        label(d,self.lang,text,(x+width/2,y+21),19,INK if active else DIM,"mm","bold")

    def wave(self,pic,bounds,seconds,active=True):
        values=[]
        for i in range(34):
            center=1-abs(i-16.5)/18
            env=abs(math.sin(seconds*8.1+i*.58)*.75+math.sin(seconds*3.3-i*.36)*.21)
            values.append(center*env if active else .075)
        motion.draw_voice_bars(pic,bounds,values,fill=VIOLET,baseline="#55396f")

    def intent(self,pic,sec):
        lang=self.lang
        c=guide.STORY[lang]
        ui=self.paste(pic,"intent",motion.Box(407,225,1155,477))
        d=ImageDraw.Draw(pic)
        fit(d,lang,c["question"],387,190,795,25,DIM)
        if ui:
            field=ui.box(motion.Box(4,80,469,111))
            mark=motion.typing_marks(c["intent"],1.22,.072 if lang=="en" else .170)
            motion.draw_typed_input(pic,field,c["intent"],mark,sec,font(lang,round(16*ui.scale)),
                                    baseline=ui.point((4,103))[1],ink="#241c21",field="#f6f3ec",caret="#7e39b1",shows_caret=sec<5.61)
            hit=ui.point((76 if lang=="zh" else 87,147))
            tap=6.36
            if .3<=sec<=1.45:
                self.pointer(pic,sec,(field.left+21,field.center[1]),.98)
            if tap-.5<=sec<tap+.57:
                self.focus(pic,ui.box(motion.Box(0,122,145 if lang=="zh" else 159,169)))
                self.pointer(pic,sec,hit,tap)
        label_strip=GUIDE_LABELS[lang][3:6]
        for i,value in enumerate(label_strip):
            self.chip(pic,value,(394+250*i,493),224,i==1)

    def ai_reply(self,pic,sec):
        lang=self.lang
        c=guide.STORY[lang]
        d=ImageDraw.Draw(pic)
        fit(d,lang,c["intent"],388,190,775,28,ACCENT)
        # The result stays in one exact inset. Only its appearance changes.
        if sec<.84:
            for i in range(3):
                pulse=motion.smooth((sec-i*.11)/.25)
                center=755+i*26
                d.ellipse((center-6,324,center+6,336),fill=shade((86,61,112),(239,170,251),pulse))
        else:
            self.paste(pic,"shaped",motion.Box(386,218,1178,405))
            d=ImageDraw.Draw(pic)
            rounded(d,(387,421,1175,476),PANEL_HIGHLIGHT,EDGE,10)
            wording=reveal_by_words(c["shaped"],lang,sec-1.03,1.13)
            fit(d,lang,wording,403,433,751,28,INK)
        for i,value in enumerate(GUIDE_LABELS[lang][3:6]):
            self.chip(pic,value,(394+250*i,493),224,i==2)

    def live_intent(self, pic, t):
        action = ((43, 0), (44, .542), (44.32, .833), (47.41, 3.375),
                  (49.37, 4.167), (49.81, 4.375), (50.72, 4.958), (54.2, 7.458), (58, 7.458))
        times, frames = zip(*action)
        clip_time = float(np.interp(t,times,frames))
        self.live.draw(pic,clip_time)
        if 54.25<=t<57.5:
            target=self.live.box(motion.Box(737,114,809,154))
            self.focus(pic,target,hue="#ae60bd")

    def live_own_speech(self, pic, sec):
        action=((0,0),(.65,.15),(1.25,.5),(1.60,.792),(3.30,2.0),(3.53,2.167),
                (4.35,2.833),(5.17,3.667),(7,6.208))
        times,frames=zip(*action)
        playback=float(np.interp(sec,times,frames))
        self.live_self.draw(pic,playback)
        active=0 if playback<2.167 else 1 if playback<3.667 else 2
        for i,step in enumerate(GUIDE_LABELS[self.lang][6:9]):
            self.chip(pic,step,(945,249+62*i),221,i==active)

    def hero(self,pic,sec):
        lang=self.lang
        d=ImageDraw.Draw(pic)
        copy=("听清。","组织。","开口。") if lang=="zh" else ("Hear it.","Shape it.","Say it.")
        for i,value in enumerate(copy):
            age=sec-i*.41-.27
            if age>=0:
                strength=motion.smooth(age/.25)
                tone=shade((91,63,122),(242,167,250) if i==1 else (252,248,255),strength)
                fit(d,lang,value,417,208+i*70,735,59,tone)
        note="用自己的话，按自己的节奏。" if lang=="zh" else "Your words, at your pace."
        fit(d,lang,note,420,451,745,28,DIM,"body")
        self.wave(pic,motion.Box(421,501,1158,531),sec,sec<5.7)

    def play(self,pic,sec):
        d=ImageDraw.Draw(pic)
        lang=self.lang
        rounded(d,(385,207,1172,451),"#2a1d3d","#ad72d5",11)
        passed=min(1,max(0,sec/self.sample_length))
        words=list(self.sample) if lang=="zh" else re.findall(r"\S+\s*",self.sample)
        current=math.floor(passed*len(words))
        f=font(lang,45,"bold")
        timed=[motion.TimedWord(word,0,0) for word in words]
        body=motion.Box(407,243,1144,396)
        positions=motion.word_positions(timed,body,f)
        for i,(word,xy) in enumerate(positions):
            d.text(xy,word.value,font=f,anchor="ls",fill=ACCENT if i==current else INK if i<current else DIM)
        self.chip(pic,"正在朗读" if lang=="zh" else "Speaking",(388,488),207,sec<self.sample_length)
        self.chip(pic,"停止" if lang=="zh" else "Stop",(609,488),137,False)
        self.wave(pic,motion.Box(790,497,1169,531),sec,sec<self.sample_length)

    def actual_inset(self,pic,idx,sec):
        lang=self.lang
        c=guide.STORY[lang]
        d=ImageDraw.Draw(pic)
        if idx==1:
            self.paste(pic,"home",motion.Box(376,182,681,293))
            place=self.paste(pic,"demo",motion.Box(383,277,1167,538))
            for i,step in enumerate(GUIDE_LABELS[lang][:3]):
                self.chip(pic,step,(713+i*147,207),131,i==min(2,int(sec/3.25)))
            if place and 3.08<=sec<=3.94:
                self.pointer(pic,sec,place.point((848,92)),3.51)
        elif idx==2:
            edit=self.paste(pic,"write",motion.Box(376,192,832,539))
            self.paste(pic,"starters",motion.Box(847,211,1186,349))
            self.paste(pic,"phrases",motion.Box(847,363,1186,514))
            if edit and 4.35<=sec<=5.36:
                self.pointer(pic,sec,edit.point((467,177)),4.88)
        elif idx in (3,7):
            listening=idx==3
            name="hear" if listening else "self"
            p=self.paste(pic,name,motion.Box(378,199,890,379))
            other="question" if listening else "fragment"
            if sec>=2.95:
                self.paste(pic,other,motion.Box(909,214,1175,473))
            else:
                box=motion.Box(909,216,1175,467)
                rounded(d,box,"#2a203a",EDGE,12)
                self.wave(pic,motion.Box(932,314,1150,353),sec,1.3<sec<2.95)
            steps=GUIDE_LABELS[lang][6:9]
            for i,value in enumerate(steps):
                self.chip(pic,value,(384+173*i,405),154,i==0 if sec<3.8 else i==1)
            self.wave(pic,motion.Box(396,480,891,531),sec,1.3<sec<4.0)
            if p and .45<=sec<=1.4:
                self.pointer(pic,sec,p.point((108,170 if listening else 72)),.94)
        elif idx in (4,8):
            p=self.paste(pic,"suggestions" if idx==4 else "refined",motion.Box(381,195,1175,468))
            selected=c["choices"][1] if idx==4 else c["refined"]
            fit(d,lang,reveal_by_words(selected,lang,sec-2,1.1),387,497,773,33,ACCENT)
            if p and 2.1<=sec<=3.1:
                self.pointer(pic,sec,p.point((513,122)),2.58)
        elif idx==9:
            self.paste(pic,"write",motion.Box(385,196,1171,403))
            self.paste(pic,"voice",motion.Box(394,403,1167,474))
            p=self.paste(pic,"preview",motion.Box(394,478,1167,540))
            if p and 2.94<=sec<=4.05:
                self.pointer(pic,sec,p.point((523,29)),3.48)
        elif idx==11:
            p=self.paste(pic,"revise",motion.Box(382,208,836,533))
            self.paste(pic,"history",motion.Box(848,219,1175,511))
            if p and 1.6<=sec<=2.7:
                self.pointer(pic,sec,p.point((110,217)),2.16)
        elif idx==12:
            self.paste(pic,"show",motion.Box(402,207,1154,503))
            if sec<1.1:
                self.chip(pic,HEAD[lang][12],(701,491),240,True)
        elif idx==13:
            self.paste(pic,"alternate",motion.Box(394,206,1164,455))
            p=self.paste(pic,"advanced",motion.Box(400,463,916,533))
            if p and 3.32<=sec<=4.46:
                self.pointer(pic,sec,p.point((78,p.source_size[1]/2)),3.89)
        elif idx==14:
            self.paste(pic,"accessibility-active",motion.Box(389,191,1172,472))
            for i,value in enumerate(c["access"]):
                self.chip(pic,value,(392+251*i,489),227,i==min(2,int(sec/3.2)))
            if sec>=6.5:
                self.chip(pic,c["cta"],(64,513),255,True)

    def frame(self,t):
        idx=guide.cut_index(t)
        sec=t-guide.CUTS[idx]
        pic=self.skeleton(idx).copy()
        glow=soft_glow(round(5.5+5.5*math.sin(t*.85)))
        pic.paste(glow,(915,-25),glow)
        if idx==0:
            self.hero(pic,sec)
        elif idx in (5,6) and self.live:
            self.live_intent(pic,t)
        elif idx==7 and self.live_self:
            self.live_own_speech(pic,sec)
        elif idx==5:
            self.intent(pic,sec)
        elif idx==6:
            self.ai_reply(pic,sec)
        elif idx==10:
            self.play(pic,sec)
        else:
            self.actual_inset(pic,idx,sec)
        self.upper_caption(pic,t)
        d=ImageDraw.Draw(pic)
        d.line((65,705,1209,705),fill="#4b3565",width=1)
        d.line((65,705,65+round(1144*t/guide.CUTS[-1]),705),fill="#b473dd",width=2)
        return pic


class LiveInset:
    def __init__(self, path, frame=motion.Box(377,169,1183,546)):
        metadata=json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        w,h=metadata["width"],metadata["height"]
        outer=motion.Placement((w,h),frame)
        self.size=(round(w*outer.scale),round(h*outer.scale))
        self.top=tuple(round(v) for v in outer.point((0,0)))
        self.placement=outer
        self.fps=metadata["fps"]
        self.data=subprocess.check_output([
            "ffmpeg","-v","error","-i",str(path),"-an","-vf",f"scale={self.size[0]}:{self.size[1]}",
            "-f","rawvideo","-pix_fmt","rgb24","-",
        ])
        self.length=self.size[0]*self.size[1]*3
        self.count=len(self.data)//self.length
        self.mask=guide.frame_mask(self.size,8)

    def draw(self, pic, seconds):
        frame=min(self.count-1,max(0,round(self.fps*seconds)))
        start=frame*self.length
        image=Image.frombytes("RGB",self.size,self.data[start:start+self.length])
        pic.paste(image,self.top,self.mask)

    def box(self, bounds):
        return self.placement.box(bounds)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("lang",choices=("zh","en"))
    ap.add_argument("--scratch",type=Path,required=True)
    ap.add_argument("--proof",nargs=2,type=float)
    ap.add_argument("--captures",type=Path,default=HERE/"guide-captures")
    ap.add_argument("--before",type=Path,default=HERE/"guide-steady-paper-final")
    ap.add_argument("--caption-manifest",type=Path,default=HERE/"motion-caption-cues.json")
    ap.add_argument("--live",type=Path,default=HERE/"motion-live")
    args=ap.parse_args()
    args.scratch.mkdir(exist_ok=True,parents=True)
    name=f"xuyu-{args.lang}"
    source=args.before/f"{name}.mp4"
    sidecar=args.before/f"{name}.vtt"
    config=json.loads((HERE/"xuyu_guide_narration.json").read_text(encoding="utf-8"))["cues"]
    sample=next(record[args.lang] for record in config if record["id"]=="example")
    captions=read_vtt(sidecar)
    manifest=(json.loads(args.caption_manifest.read_text(encoding="utf-8-sig"))[args.lang]
              if args.caption_manifest.exists() else None)
    live_path=args.live/f"{args.lang}-intent.mp4"
    footage=LiveInset(live_path) if live_path.is_file() else None
    own_path=args.live/f"{args.lang}-self.mp4"
    own=LiveInset(own_path,motion.Box(373,169,927,546)) if own_path.is_file() else None
    reel=MotionFilm(args.lang,args.captures,captions,sample,manifest,footage,own)
    reel.sample_length=max(end for start,end,_ in captions if guide.SAMPLE_START<=start<guide.SAMPLE_END)-guide.SAMPLE_START
    proof=args.proof is not None
    start,end=args.proof if proof else (0,guide.CUTS[-1])
    duration=end-start
    output=args.scratch/f"{name}{'-proof' if proof else ''}.mp4"
    for moment in ((start+.95,start+3.3,end-1.1) if proof else (0,32,46,54,59.8,62.3,64.2,84,100)):
        reel.frame(moment).save(args.scratch/f"{name}-{moment:g}s.webp",quality=92)
    stdin_args=["-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-"]
    audio_args=(["-ss",str(start),"-t",str(duration)] if proof else [])+["-i",str(source)]
    codec=(["-c:a","aac","-b:a","112k"] if proof else ["-c:a","copy"])
    command=(["ffmpeg","-hide_banner","-v","error","-y"]+stdin_args+audio_args+[
        "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-crf","22",
        "-pix_fmt","yuv420p","-threads","3",
    ]+codec+["-movflags","+faststart","-t",str(duration),str(output)])
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for frame in range(round(duration*FPS)):
            encoder.stdin.write(reel.frame(start+frame/FPS).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoding failed.")
    if not proof:
        reel.frame(0).save(args.scratch/f"{name}.webp",quality=89)
        shutil.copy2(sidecar,args.scratch/sidecar.name)
    print(output,output.stat().st_size)


if __name__=="__main__":
    main()
