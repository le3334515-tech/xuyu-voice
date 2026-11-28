"""Verify final orientation films, captions, and narration sync."""

from pathlib import Path
import argparse
import json
import re
import subprocess

import numpy as np


RATE = 8000
ROOT = Path(__file__).resolve().parent


def process(*args):
    return subprocess.check_output([str(arg) for arg in args])


def waveform(src):
    data = process('ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', src,
                   '-map', '0:a:0', '-ac', 1, '-ar', RATE, '-f', 'f32le', '-')
    return np.frombuffer(data, dtype='<f4').astype(np.float64)


def sync_voice(film, clip, t):
    center = int(t * RATE)
    low = max(0, center - int(0.14 * RATE))
    end = min(film.size, center + clip.size + int(0.14 * RATE))
    window = film[low:end]
    grid = 1 << (int(window.size + clip.size) - 1).bit_length()
    correlation = np.fft.irfft(np.fft.rfft(window, grid) * np.fft.rfft(clip[::-1], grid), grid)
    correlation = correlation[clip.size - 1:window.size]
    power = np.r_[0., np.cumsum(window * window)]
    energy = power[clip.size:] - power[:-clip.size]
    scores = correlation / np.maximum(1e-9, np.sqrt(energy * np.dot(clip, clip)))
    best = int(np.argmax(scores))
    return float(scores[best]), (best + low - center) / RATE


def seconds(timestamp):
    total = 0.0
    for part in timestamp.split(':'):
        total = total * 60 + float(part)
    return total


def validate(lang, work, cues, duration, voice_dir, timings):
    stem = work / f'xuyu-{lang}'
    video, vtt, poster = [stem.with_suffix(ext) for ext in ('.mp4', '.vtt', '.webp')]
    metadata = json.loads(process('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', video))
    streams = metadata['streams']
    picture = next(stream for stream in streams if stream['codec_type'] == 'video')
    audio = next(stream for stream in streams if stream['codec_type'] == 'audio')
    actual = float(metadata['format']['duration'])
    assert abs(actual - duration) <= 0.2, actual
    assert picture['codec_name'] == 'h264' and picture['pix_fmt'] == 'yuv420p', picture
    assert picture['width'] >= 960 and picture['height'] >= 540, picture
    assert audio['codec_name'] == 'aac' and int(audio['sample_rate']) >= 44100, audio
    poster_header = poster.read_bytes()[:12]
    assert poster_header[:4] == b'RIFF' and poster_header[8:12] == b'WEBP', poster
    subtitle = vtt.read_text(encoding='utf-8-sig')
    assert subtitle.startswith('WEBVTT'), vtt
    segments = re.findall(r'([0-9:.]+)\s+-->\s+([0-9:.]+)[^\n]*\n(.*?)(?:\n\n|\Z)', subtitle, flags=re.S)
    assert len(segments) >= len(cues), (len(segments), len(cues))
    previous = 0.0
    videowave = waveform(video)
    assert max(abs(videowave)) < 1, 'unexpected clipped decoded audio'
    results = []
    normalize = lambda line: ('' if lang == 'zh' else ' ').join(line.strip().split())
    at = 0
    for cue in cues:
        parts = []
        while at < len(segments) and seconds(segments[at][0]) < cue['end']:
            start, end, line = segments[at]
            begin, finish = seconds(start), seconds(end)
            assert previous <= begin < finish <= actual, (previous, begin, finish, actual)
            previous = finish
            parts.append((begin, finish, line))
            at += 1
        assert parts, (lang, cue['id'], 'missing caption')
        begin, finish = parts[0][0], parts[-1][1]
        expected_end = cue['start'] + timings[lang, cue['id']]
        assert abs(begin - cue['start']) <= 0.05 and abs(finish - expected_end) <= 0.05, (cue, begin, finish)
        line = ' '.join(part[2] for part in parts)
        assert normalize(line) == normalize(cue[lang]), (cue, line)
        clip = waveform(voice_dir / f'{lang}-{cue["id"]}.wav')
        score, shift = sync_voice(videowave, clip, begin)
        assert score > 0.60 and abs(shift) < 0.10, (lang, cue['id'], score, shift)
        results.append((cue['id'], score, shift))
    assert at == len(segments), (at, len(segments))
    worst = min(results, key=lambda item: item[1])
    offset = max(results, key=lambda item: abs(item[2]))
    print(f'{lang} {picture["width"]}x{picture["height"]} {actual:.3f}s; {len(segments)} matching timed cues; '
          f'lowest audio alignment {worst[1]:.3f} ({worst[0]}); biggest offset {offset[2]*1000:.1f} ms ({offset[0]})', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', nargs='?', type=Path, default=ROOT / 'guide-final')
    parser.add_argument('--language', choices=['zh', 'en'])
    parser.add_argument('--voice-dir', type=Path, default=ROOT / 'guide-voice')
    config = parser.parse_args()
    guide = json.loads((ROOT / 'xuyu_guide_narration.json').read_text(encoding='utf-8-sig'))
    timing_rows = json.loads((config.voice_dir / 'timings.json').read_text(encoding='utf-8-sig'))
    timings = {(row['language'], row['id']): row['duration'] for row in timing_rows}
    for lang in ([config.language] if config.language else ['zh', 'en']):
        validate(lang, config.directory, guide['cues'], guide['duration'], config.voice_dir, timings)
