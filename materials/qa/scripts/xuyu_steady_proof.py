from pathlib import Path
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

import xuyu_full_intro as film


ROOT = Path(__file__).parent
PROOF = ROOT / "guide-steady-paper-proof"
SIZE = (390, 219)
PROOF.mkdir(exist_ok=True)
TIMES = (67.625, 72.83333)
TRANSITION = (35.958333, 36.41667)
CONFIG = json.loads((ROOT / "xuyu_guide_narration.json").read_text(encoding="utf-8"))["cues"]


def video_frame(path, seconds):
    frame = subprocess.check_output([
        "ffmpeg", "-v", "error", "-ss", str(seconds), "-i", str(path), "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    return Image.frombytes("RGB", (film.W, film.H), frame)


def find_vertical_motion(before, after):
    a = np.asarray(before, dtype=np.int16)
    b = np.asarray(after, dtype=np.int16)
    x0, x1, y0, y1 = 565, 1190, 141, 536
    differences = (
        (np.abs(a[y0:y1, x0:x1] - b[y0+dy:y1+dy, x0:x1]).mean(), dy)
        for dy in range(-18, 19)
    )
    return min(differences)


def main():
    for lang in ("zh", "en"):
        sample = next(cue[lang] for cue in CONFIG if cue["id"] == "example")
        subtitles = film.caption_cues(lang, [(c["start"], c["end"], c[lang]) for c in CONFIG])
        stable = film.Film(lang, ROOT/"guide-captures", {}, sample, 4.5, subtitles)
        control = ROOT / "guide-editorial-final" / f"xuyu-{lang}.mp4"
        proof = Image.new("RGB", (816, 517), "#f1e5d4")
        d = ImageDraw.Draw(proof)
        for j, header in enumerate(("Previous video • 390 px", "Stationary version • 390 px")):
            x = 12+(SIZE[0]+12)*j
            d.text((x, 10), header, fill="#30241c")
        before = []
        after = []
        for i, second in enumerate(TIMES):
            y = 33+(SIZE[1]+24)*i
            for j, frame in enumerate((video_frame(control, second), stable.frame(second))):
                (before if j == 0 else after).append(frame)
                x = 12+(SIZE[0]+12)*j
                proof.paste(frame.resize(SIZE, Image.Resampling.LANCZOS), (x, y))
                d.text((x, y+SIZE[1]+3), f"{second:.3f}s", fill="#30241c")
        proof.save(PROOF/f"mobile-before-after-{lang}.webp", quality=94)
        print(f"{lang} graphic y displacement previous:{find_vertical_motion(*before)[1]} "
              f"stationary:{find_vertical_motion(*after)[1]}")
        stationary = 0
        for index, (start, end) in enumerate(zip(film.CUTS, film.CUTS[1:])):
            if index == 10:
                continue
            t0, t1, t2 = start, (end+start)/2, end-.05
            body = [np.asarray(stable.frame(t))[:film.FOOTER_TOP] for t in (t0,t1,t2)]
            assert np.array_equal(body[0],body[1]) and np.array_equal(body[1],body[2]), f"Moved in chapter {index}."
            stationary += 1
        fixed = [stable.frame(t) for t in TRANSITION]
        published = [video_frame(control,t) for t in TRANSITION]
        luma = lambda im: np.asarray(im.convert("L"))[:99].mean()
        print(f"{lang} {stationary} non-playback chapters pixel-fixed, "
              f"outer luma jump previous:{abs(luma(published[0])-luma(published[1])):.1f} "
              f"stationary:{abs(luma(fixed[0])-luma(fixed[1])):.1f}")


if __name__ == "__main__":
    main()
