"""按分段音轨和旁白时间轴生成可用于重渲染的中文混音。"""

from argparse import Namespace
from pathlib import Path
import subprocess

from xuyu_full_intro import mix_audio, narration_entries, vtt_stamp


PROJECT = Path(__file__).resolve().parents[1]


def main():
    inputs = Namespace(
        lang="zh",
        still=False,
        narration=PROJECT / "assets" / "audio" / "segments",
        transcript=PROJECT / "assets" / "subtitles" / "narration.json",
    )
    narration, example = narration_entries(inputs)
    if example is None or example[1] is None:
        raise ValueError("字幕时间轴和音轨须包含 example 朗读片段。")

    audio, captions = mix_audio(narration, example)
    output = PROJECT / "rendered"
    output.mkdir(exist_ok=True)
    audio_path = output / "xuyu-zh-remix.m4a"
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y",
            "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-",
            "-c:a", "aac", "-b:a", "112k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=8",
            "-ar", "48000", "-movflags", "+faststart", str(audio_path),
        ],
        input=audio.astype("<f4", copy=False).tobytes(),
        check=True,
    )
    blocks = [f"{vtt_stamp(start)} --> {vtt_stamp(end)}\n{line}" for start, end, line in captions]
    subtitle_path = output / "xuyu-zh-remix.vtt"
    subtitle_path.write_text("WEBVTT\n\n" + "\n\n".join(blocks) + "\n", encoding="utf-8")
    print(audio_path)
    print(subtitle_path)


if __name__ == "__main__":
    main()
