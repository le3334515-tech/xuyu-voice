import asyncio
import subprocess
from pathlib import Path

import edge_tts


ROOT = Path(__file__).resolve().parent / 'natural-voice-samples'
TESTS = {
    'zh-xiaoyi': ('zh-CN-XiaoyiNeural', '先在首页听示例，看看怎么朗读、打断和修订。准备好后，点开始说话。'),
    'zh-xiaoxiao': ('zh-CN-XiaoxiaoNeural', '先在首页听示例，看看怎么朗读、打断和修订。准备好后，点开始说话。'),
    'en-aria': ('en-US-AriaNeural', 'Type your own message or choose a starter. Save anything you often say as a phrase, and tap it to reuse it.'),
    'en-ava': ('en-US-AvaNeural', 'Type your own message or choose a starter. Save anything you often say as a phrase, and tap it to reuse it.'),
    'en-jenny': ('en-US-JennyNeural', 'Type your own message or choose a starter. Save anything you often say as a phrase, and tap it to reuse it.'),
}


async def candidate(label, voice, phrase):
    mp3 = ROOT / f'{label}.mp3'
    wav = ROOT / f'{label}.wav'
    try:
        engine = edge_tts.Communicate(phrase, voice, connect_timeout=10, receive_timeout=12)
        await asyncio.wait_for(engine.save(str(mp3)), timeout=24)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp3), '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', str(wav)], check=True)
        length = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', str(wav)], text=True).strip()
        print(f'{label} {voice}: {length} seconds at {wav}', flush=True)
    except Exception as exc:
        print(f'{label} {voice}: {type(exc).__name__} {exc}', flush=True)


async def main():
    ROOT.mkdir(exist_ok=True)
    await asyncio.gather(*(candidate(label, *details) for label, details in TESTS.items()))


if __name__ == '__main__':
    asyncio.run(main())
