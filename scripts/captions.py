#!/usr/bin/env python3
"""Validate measured word events and create SRT; never fabricate word timings."""
import argparse
import json
import math
from pathlib import Path

def validate(words, duration):
    if not isinstance(words, list) or not words:
        raise ValueError('A nonempty measured words list is required')
    prior_start = prior_end = -1
    for word in words:
        s, e = word.get('start'), word.get('end')
        if (not isinstance(word.get('text'), str) or not word['text'].strip()
                or isinstance(s, bool) or isinstance(e, bool)
                or not isinstance(s, (int, float)) or not isinstance(e, (int, float))
                or not math.isfinite(s) or not math.isfinite(e)
                or not 0 <= s < e <= duration or s < prior_start or e < prior_end):
            raise ValueError(f'Invalid, unordered or out-of-audio word: {word}')
        prior_start, prior_end = s, e
    return words

def stamp(seconds):
    ms = round(seconds * 1000)
    hour, ms = divmod(ms, 3600000); minute, ms = divmod(ms, 60000); second, ms = divmod(ms, 1000)
    return f'{hour:02}:{minute:02}:{second:02},{ms:03}'

def srt(words, max_words=6):
    groups, current = [], []
    for w in words:
        if current and (len(current) >= max_words or w['start'] - current[-1]['end'] > 0.35):
            groups.append(current); current = []
        current.append(w)
        if w['text'].rstrip().endswith(('.', '!', '?')):
            groups.append(current); current = []
    if current:
        groups.append(current)
    lines = []
    for n, group in enumerate(groups, 1):
        end = min(group[-1]['end'], groups[n][0]['start']) if n < len(groups) else group[-1]['end']
        if round(end * 1000) <= round(group[0]['start'] * 1000):
            raise ValueError('Measured caption interval is shorter than SRT millisecond precision')
        lines.append(f"{n}\n{stamp(group[0]['start'])} --> {stamp(end)}\n{' '.join(x['text'] for x in group)}\n")
    return '\n'.join(lines)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('timing', type=Path)
    p.add_argument('--duration', type=float, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--words-per-caption', type=int, default=6)
    a = p.parse_args()
    if not math.isfinite(a.duration) or a.duration <= 0 or a.words_per_caption < 1:
        p.error('Positive finite duration and positive caption length required')
    data = json.loads(a.timing.read_text())
    words = data if isinstance(data, list) else data.get('words')
    try:
        result = srt(validate(words, a.duration), a.words_per_caption)
        with a.output.open('x') as f:
            f.write(result)
        print(json.dumps({'status': 'written', 'words': len(words), 'output': str(a.output.resolve())}))
    except (ValueError, OSError) as e:
        p.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
