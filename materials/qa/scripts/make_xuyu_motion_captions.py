"""Create compact, pause-aware Xuyu captions from the approved narration."""

from collections import Counter
import json
from pathlib import Path
import re
import wave

import numpy as np


ROOT = Path(__file__).parent.resolve()
NARRATION = ROOT / 'xuyu_guide_narration.json'
VOICES = ROOT / 'guide-voice-natural'
OUTPUT = ROOT / 'motion-caption-cues.json'
MIN_DISPLAY = 0.70

SPLITS = {
    'zh': {
        '01': ('开口有困难时，|续语传心帮你听懂对方、|组织想法，再把选好的话说出来。', '开口有困难|听懂对方|说出来'),
        '02': ('先在首页听示例，|看看怎么朗读、打断和修订。|准备好后，点开始说话。', '听示例|朗读、打断和修订|开始说话'),
        '03': ('可以自己输入，|也可以选一句起手句。|常用的话存为短语，|下次一点就能放回草稿。', '自己输入|起手句|存为短语|草稿'),
        '04': ('点听对方说，征得同意后录音。|对方的提问会变成文字。', '听对方说|变成文字'),
        '05': ('先校对转写，再点给我几个说法。|人工智能会给你不同的答法。', '校对转写|不同的答法'),
        '06': ('写几个关键词：|不加份、少盐、不辣。|点按这个意思写。', '关键词|少盐、不辣|按这个意思写'),
        '07': ('人工智能按你的意思|续写成完整回复。|你可以改一改，再决定念哪一句。', '你的意思|完整回复|改一改'),
        '08': ('说不出完整句也可以。|切到我自己说，|录下能说出的几个词。', '也可以|我自己说|几个词'),
        '09': ('人工智能把这些片段理顺，|给你几个完整句子。|你来选，朗读前也能再改。', '片段理顺|完整句子|你来选'),
        '10': ('选朗读语言和设备音色，先试听。|点念出来后，还能继续写下一句。', '先试听|继续写下一句'),
        'example': ('不用加份了，|麻烦少放盐，不要辣。', '不用加份|少放盐，不要辣'),
        '11': ('可以随时停止。|记录会保留念到哪里。|把这句放回草稿，改好再念。', '随时停止|念到哪里|改好再念'),
        '12': ('不方便出声，就点显示给他看。|整句话会以大字显示。', '显示给他看|大字显示'),
        '13': ('不用麦克风也能手打问题，|或试用示例。|高级设置还能切换语音识别服务。', '手打问题|试用示例|语音识别服务'),
        '14': ('文字能放大，|也有高对比和暗色模式。|中英文随时切换。|想说什么，由你决定。', '文字能放大|高对比和暗色模式|中英文|由你决定'),
    },
    'en': {
        '01': ('When speaking is hard,|Xuyu helps you find your words|and say them at your own pace.', 'speaking is hard|find your words|your own pace'),
        '02': ('Try the home page demo|to hear a message,|interrupt it, and revise it.|Then open the studio.', 'home page demo|hear a message|revise it|open the studio'),
        '03': ('Type your own message|or choose a starter.|Save anything you often say as a phrase,|and tap it to reuse it.', 'your own message|a starter|as a phrase|reuse it'),
        '04': ("Choose Hear them out,|then record with permission.|The other person's question appears as text.", 'Hear them out|record with permission|appears as text'),
        '05': ('Correct the transcript if needed.|Tap Suggest replies|to get different ways to answer.', 'Correct the transcript|Suggest replies|ways to answer'),
        '06': ('Add a few words:|no extra serving, less salt, not spicy.|Tap Shape my reply.', 'a few words|less salt, not spicy|Shape my reply'),
        '07': ('Xuyu turns those clues into full replies.|Edit one to make it yours,|or choose it to speak.', 'full replies|make it yours|speak'),
        '08': ("If a full sentence is hard to say,|choose I'll speak|and record the words you can manage.", "hard to say|I'll speak|the words you can manage"),
        '09': ('Xuyu turns those fragments into complete sentences.|You choose what fits|and can edit it before speaking.', 'complete sentences|what fits|edit it'),
        '10': ('Pick a speech language and device voice.|Preview it, then press Speak.|You can keep writing the next line.', 'device voice|press Speak|keep writing'),
        'example': ('No extra, thanks.|Could you use less salt|and make it mild?', 'No extra|less salt|make it mild'),
        '11': ('Stop any time.|History shows where you left off.|Bring the line back,|revise it, and speak again.', 'Stop any time|where you left off|Bring the line back|speak again'),
        '12': ("When speaking out loud isn't right,|tap Show message.|The other person can read it in large type.", "speaking out loud|Show message|large type"),
        '13': ('You can also type a question|or try a sample without a microphone.|Advanced settings let you choose|your recognition service.', 'type a question|without a microphone|Advanced settings|recognition service'),
        '14': ('Use larger type, high contrast, or dark mode.|Switch between Chinese and English anytime.|What you say is always up to you.', 'larger type|Chinese and English|up to you'),
    },
}


def speech_weight(text, language):
    pauses = sum(0.70 if char in '、，,：:' else 1.05 if char in '。.!?？！' else 0.0 for char in text[:-1])
    if language == 'zh':
        return len(re.findall(r'[\u4e00-\u9fff]', text)) + pauses
    words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text.lower())
    syllables = [max(1, len(re.findall(r'[aeiouy]+', word.rstrip('e')))) for word in words]
    return sum(0.44 + 0.39 * count + 0.08 * len(word) for word, count in zip(words, syllables)) + pauses


def read_envelope(path):
    with wave.open(str(path), 'rb') as audio:
        if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, 48000):
            raise ValueError(f'Unexpected WAV format: {path.name}')
        chunks = np.frombuffer(audio.readframes(audio.getnframes()), dtype='<i2').astype(np.float64)
    samples_per_frame = 480
    windows = chunks[:len(chunks) // samples_per_frame * samples_per_frame].reshape(-1, samples_per_frame)
    envelope = np.sqrt(np.mean(windows ** 2, axis=1)) / 32768
    duration = len(chunks) / 48000
    return np.convolve(envelope, np.ones(3) / 3, mode='same'), duration


def measured_boundaries(phrases, language, source):
    envelope, duration = read_envelope(source)
    weights = np.array([speech_weight(phrase, language) for phrase in phrases])
    shares = np.cumsum(weights)[:-1] / weights.sum()
    floor = max(0.002, float(np.quantile(envelope, 0.68)) * 0.07)
    quiet = envelope < floor
    pairs = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2)
    gaps = [(0.005 * (first + last), 0.01 * (last - first)) for first, last in pairs if last - first >= 5]
    activity = np.cumsum(~quiet)
    centers = 0.01 * np.searchsorted(activity, shares * activity[-1])
    centers = 0.3 * duration * shares + 0.7 * centers
    result = [0.0]
    methods = []
    for index, center in enumerate(centers):
        punctuation = phrases[index][-1] in '、，,。.!?？！：:'
        window = 0.52 if punctuation else 0.32
        lo = result[-1] + MIN_DISPLAY
        hi = duration - MIN_DISPLAY * (len(phrases) - index - 1)
        target = max(lo, min(hi, center))
        candidates = [(when, span) for when, span in gaps if lo <= when <= hi and abs(when - target) <= window]
        if candidates:
            when, _ = min(candidates, key=lambda gap: abs(gap[0] - target) - min(gap[1], 0.4) * (0.8 if punctuation else 0.35))
            methods.append('detected_pause')
        else:
            when = target
            methods.append('estimated')
        result.append(when)
    return [*result, duration], methods


def flat_caption_rows(source, language, expected):
    rows = []
    match_stats = Counter()
    compact = lambda value: re.sub(r'\s+', '', value)
    for cue in source['cues']:
        identity = cue['id']
        raw_phrases, raw_emphasis = SPLITS[language][identity]
        phrases = raw_phrases.split('|')
        emphasis = raw_emphasis.split('|')
        if compact(''.join(phrases)) != compact(cue[language]):
            raise ValueError(f'{identity} {language}: subtitle text differs from source')
        if len(emphasis) != len(phrases) or any(marker not in phrase for marker, phrase in zip(emphasis, phrases)):
            raise ValueError(f'{identity} {language}: invalid emphasis marker')
        wav = VOICES / f'{language}-{identity}.wav'
        bounds, methods = measured_boundaries(phrases, language, wav)
        if abs(bounds[-1] - expected[(language, identity)]) > 0.015 or cue['start'] + bounds[-1] > cue['end']:
            raise ValueError(f'{identity} {language}: actual WAV does not fit the approved window')
        match_stats.update(methods)
        for text, marker, start, end in zip(phrases, emphasis, bounds, bounds[1:]):
            rows.append({'cue_id': identity, 'text': text, 'emphasis': marker,
                         'start': round(cue['start'] + start, 3), 'end': round(cue['start'] + end, 3)})
    if any(previous['end'] > current['start'] for previous, current in zip(rows, rows[1:])):
        raise ValueError(f'{language}: overlapping phrase cues')
    print(f'{language}: {len(rows)} phrases, {dict(match_stats)}; durations '
          f'{min(r["end"]-r["start"] for r in rows):.2f}–{max(r["end"]-r["start"] for r in rows):.2f}s')
    return rows


def main():
    narration = json.loads(NARRATION.read_text(encoding='utf-8-sig'))
    voice_timings = json.loads((VOICES / 'timings.json').read_text(encoding='utf-8-sig'))
    expected = {(row['language'], row['id']): row['duration'] for row in voice_timings}
    result = {'duration': narration['duration']}
    for language in ('zh', 'en'):
        result[language] = flat_caption_rows(narration, language, expected)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
