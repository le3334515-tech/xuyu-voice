"""Compare recorded frame positions in the previous and replacement intros."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np


CUTS = (0, 8, 18, 29, 36, 43, 50, 58, 65, 73, 82, 88, 96, 103, 112, 122.5)
STATIC_CAPTURES = (4, 5, 6, 8, 9, 12, 13, 14)


def read_frame(video: cv2.VideoCapture, seconds: float) -> np.ndarray:
    frame_index = round(seconds * video.get(cv2.CAP_PROP_FPS))
    video.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
    ok, pixels = video.read()
    if not ok:
        raise AssertionError(f"Could not decode frame {frame_index}")
    return cv2.cvtColor(pixels, cv2.COLOR_BGR2GRAY)


def mean_difference(first: np.ndarray, second: np.ndarray) -> float:
    return float(cv2.absdiff(first, second).mean())


def check(path: Path, strict: bool) -> None:
    video = cv2.VideoCapture(str(path))
    if not video.isOpened():
        raise AssertionError(f"Could not open {path}")
    duration = video.get(cv2.CAP_PROP_FRAME_COUNT) / video.get(cv2.CAP_PROP_FPS)
    assert abs(duration - 122.5) < 0.1, duration
    art_roi = np.s_[:574, :]
    card_roi = np.s_[105:556, 555:1215]
    opening = [read_frame(video, timestamp)[art_roi] for timestamp in (0.12, 0.46, 2.0, 6.8)]
    hero_delta = max(mean_difference(opening[0], frame) for frame in opening[1:])
    per_scene = []
    for scene in STATIC_CAPTURES:
        begin = CUTS[scene]
        end = CUTS[scene + 1]
        timestamps = (begin+0.13, begin+0.50, begin+1.80, (begin+end)/2, end-0.33)
        frames = [read_frame(video, duration)[card_roi] for duration in timestamps]
        differences = [mean_difference(frames[0], frame) for frame in frames[1:]]
        per_scene.append((begin, max(differences)))
    video.release()
    print(f"{path.name}: opening max luma delta {hero_delta:.3f}; "
          f"panel max luma delta by scene {', '.join(f'{second:g}s={value:.3f}' for second, value in per_scene)}")
    if strict:
        assert hero_delta < 0.25, f"Opening artwork moved ({hero_delta:.3f})"
        assert all(delta < 0.25 for _, delta in per_scene), f"Panel moved: {per_scene}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    for language in ("zh", "en"):
        check(args.directory / f"xuyu-{language}.mp4", args.strict)
