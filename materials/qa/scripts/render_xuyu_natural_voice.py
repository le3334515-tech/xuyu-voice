"""Render the published Xuyu narration with conversational Edge voices."""

import asyncio
import json
import math
from pathlib import Path
import subprocess
import wave

import edge_tts
import numpy as np

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'guide-voice-natural'
SCRATCH = ROOT / 'guide-voice-natural-raw'
SAMPLE_RATE = 48000
NARRATORS = {'zh': ('zh-CN-XiaoyiNeural', -4), 'en': ('en-US-AvaNeural', -8)}
DEMO_VOICES = {'zh': ('zh-CN-XiaoxiaoNeural', -6), 'en': ('en-US-JennyNeural', -5)}


def pcm(source, tempo=1.0):
    command = ['ffmpeg', '-v', 'error', '-i', str(source), '-ar', str(SAMPLE_RATE), '-ac', '1']
    if tempo != 1.0:
        command += ['-af', f'atempo={tempo:.6f}']
    sound = subprocess.check_output([*command, '-f', 'f32le', '-'])
    return np.frombuffer(sound, dtype='<f4')


def without_extra_silence(sound):
    step = SAMPLE_RATE // 100
    frames = sound[:len(sound) // step * step].reshape(-1, step)
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    active = np.flatnonzero(rms > max(0.0005, float(rms.max()) * 0.006))
    if not len(active):
        raise ValueError('Speech file has no active audio')
    start = max(0, (active[0] - 6) * step)
    end = min(len(sound), (active[-1] + 13) * step)
    return sound[start:end]


def save_wav(path, sound):
    peak = float(np.abs(sound).max())
    rms = float(np.sqrt(np.mean(sound ** 2)))
    gain = min(10 ** (-21.5 / 20) / rms, 0.81 / peak)
    data = np.rint(sound * gain * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as output:
        output.setparams((1, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
        output.writeframes(data.tobytes())
    return 20 * math.log10(rms * gain), 20 * math.log10(peak * gain)


async def get_clip(text, voice, rate, cache):
    for attempt in range(2):
        try:
            synthesis = edge_tts.Communicate(text, voice, rate=f'{rate:+d}%', connect_timeout=12, receive_timeout=15)
            await asyncio.wait_for(synthesis.save(str(cache)), timeout=27)
            return
        except (OSError, TimeoutError, edge_tts.exceptions.NoAudioReceived):
            if attempt:
                raise
            await asyncio.sleep(1)


async def render(lang, cue, slots):
    async with slots:
        identity = cue['id']
        label = f'{lang}-{identity}'
        voice, rate = DEMO_VOICES[lang] if identity == 'example' else NARRATORS[lang]
        original_rate = rate
        duration = cue['end'] - cue['start']
        allowed = duration - 0.19
        temporary = None
        measured = float('inf')
        for _ in range(3):
            temporary = SCRATCH / f'{label}-{rate:+d}.mp3'
            await get_clip(cue[lang], voice, rate, temporary)
            raw = await asyncio.to_thread(pcm, temporary)
            sample = without_extra_silence(raw)
            measured = len(sample) / SAMPLE_RATE
            if measured <= allowed or rate >= 16:
                break
            revised = math.ceil((100 + rate) * (measured / allowed) - 100) + 1
            rate = min(16, max(rate + 2, revised))

        tempo = 1.0
        if measured > allowed:
            tempo = (measured + 0.025) / allowed
            if tempo > 1.12:
                raise ValueError(f'{label} requires too much acceleration ({rate:+}% × {tempo:.3f})')
            raw = await asyncio.to_thread(pcm, temporary, tempo)
            sample = without_extra_silence(raw)
            measured = len(sample) / SAMPLE_RATE
        if measured > duration - 0.12:
            raise ValueError(f'{label} overruns cue: {measured:.2f}s of {duration:.2f}s')
        out = OUTPUT / f'{label}.wav'
        rms, peak = save_wav(out, sample)
        metadata = {'id': identity, 'language': lang, 'file': str(out), 'start': cue['start'], 'end': cue['end'],
                    'duration': measured, 'voice': voice, 'original_rate': original_rate, 'engine_rate': rate,
                    'tempo': tempo, 'rms_dbfs': rms, 'peak_dbfs': peak}
        print(f'{label} {measured:.2f}/{duration:.2f}s | {rate:+}% × {tempo:.3f} | {rms:.1f} dBFS RMS', flush=True)
        return metadata


async def main():
    OUTPUT.mkdir(exist_ok=True)
    SCRATCH.mkdir(exist_ok=True)
    cues = json.loads((ROOT / 'xuyu_guide_narration.json').read_text(encoding='utf-8-sig'))['cues']
    slots = asyncio.Semaphore(5)
    results = await asyncio.gather(*(render(lang, cue, slots) for cue in cues for lang in ('zh', 'en')), return_exceptions=True)
    mistakes = [str(result) for result in results if isinstance(result, BaseException)]
    if mistakes:
        raise RuntimeError('\n'.join(mistakes))
    (OUTPUT / 'timings.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    asyncio.run(main())
