"""Check that the motion edit retains the previously approved audio and narration."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def probe(path: Path, entries: str) -> str:
    return subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", str(path)],
        text=True,
    )


def audio_hash(path: Path) -> str:
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c:a", "copy",
         "-f", "hash", "-hash", "sha256", "-"],
        text=True,
    ).strip()


def caption_text(path: Path) -> tuple[str, int]:
    vtt = path.read_text(encoding="utf-8-sig")
    cues = re.findall(r"^\S+\s+-->\s+[^\n]+\n(.*?)(?:\n\n|\Z)", vtt, flags=re.S | re.M)
    assert cues, f"No caption text in {path}"
    joined = re.sub(r"\s+", "", "".join(cues))
    return joined, len(cues)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("previous", type=Path)
    parser.add_argument("updated", type=Path)
    args = parser.parse_args()
    for lang in ("zh", "en"):
        stem = f"xuyu-{lang}"
        old = args.previous / f"{stem}.mp4"
        new = args.updated / f"{stem}.mp4"
        video = json.loads(probe(new, "stream=codec_type,width,height,avg_frame_rate:format=duration"))
        stream = next(item for item in video["streams"] if item["codec_type"] == "video")
        duration = float(video["format"]["duration"])
        assert (stream["width"], stream["height"]) == (1280, 720), stream
        assert abs(duration - 122.5) < 0.1, duration
        assert audio_hash(old) == audio_hash(new), f"{lang} audio changed"
        old_text, old_count = caption_text(args.previous / f"{stem}.vtt")
        new_text, new_count = caption_text(args.updated / f"{stem}.vtt")
        assert old_text == new_text, f"{lang} caption wording changed"
        print(f"{lang}: {duration:.2f}s at {stream['avg_frame_rate']} fps, identical audio, "
              f"identical caption wording ({old_count} → {new_count} cues)")
