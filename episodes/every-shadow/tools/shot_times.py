"""shot_times.py - put the 84 shots of STORY.md on the voice: every shot starts with the first word of its phrase
(voice/timeline.json) and ends where the next shot starts. Writes voice/shots.tsv and prints the cut numbers next
to the targets of the style bible (35-40 cuts per minute, median shot ~1.3 s).

Usage: python -I tools/shot_times.py
"""
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(w):
    w = w.lower().replace('’', "'")
    w = re.sub(r"[^a-z0-9' ]", ' ', w.replace('-', ' '))
    out = []
    for p in w.split():
        out += {'13th': ['thirteenth'], '173': ['one', 'seventy', 'three'], 'scp173': ['scp', 'one', 'seventy', 'three'],
                'goodnight': ['good', 'night'], 'o': [], "'clock": ['oclock'], "o'clock": ['oclock'], '3': ['three'], '9': ['nine'],
                '6': ['six'], '13': ['thirteen']}.get(p, [p])
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows = []
    for line in open(os.path.join(ROOT, 'STORY.md'), encoding='utf-8'):
        m = re.match(r'\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$', line)
        if m:
            rows.append((int(m.group(1)), m.group(2).strip('"“” '), m.group(3), m.group(4)))
    tl = json.load(open(os.path.join(ROOT, 'voice', 'timeline.json'), encoding='utf-8'))
    toks = []                                                  # (normalized sub-word, word index)
    for k, w in enumerate(tl['words']):
        for p in norm(w['w']):
            toks.append((p, k))
    pos, starts = 0, []
    for n, phrase, shot, cam in rows:
        first = norm(phrase)[:3]
        hit = None
        for j in range(pos, len(toks)):
            if [t[0] for t in toks[j:j + len(first)]] == first:
                hit = j
                break
        if hit is None:
            raise SystemExit(f'shot {n}: "{phrase}" not found after token {pos}')
        starts.append(tl['words'][toks[hit][1]]['s'])
        pos = hit + 1
    end = tl['duration']
    out = os.path.join(ROOT, 'voice', 'shots.tsv')
    lens = []
    with open(out, 'w', encoding='utf-8') as f:
        f.write('shot\tstart\tend\tlen\twords\tpicture\tcamera\n')
        for i, (n, phrase, shot, cam) in enumerate(rows):
            s = 0.0 if i == 0 else starts[i]
            e = starts[i + 1] if i + 1 < len(rows) else end
            lens.append(e - s)
            f.write(f'{n}\t{s:.2f}\t{e:.2f}\t{e - s:.2f}\t{phrase}\t{shot}\t{cam}\n')
    short = [(rows[i][0], round(l, 2)) for i, l in enumerate(lens) if l < 0.6]
    long_ = [(rows[i][0], round(l, 2)) for i, l in enumerate(lens) if l > 3.5]
    print(f'{len(rows)} shots over {end:.1f} s: {60 * len(rows) / end:.1f} cuts/min (target 35-40), '
          f'median {statistics.median(lens):.2f} s (target ~1.3), min {min(lens):.2f}, max {max(lens):.2f}')
    print('shorter than 0.6 s:', short)
    print('longer than 3.5 s:', long_)
    print('wrote', out)


if __name__ == '__main__':
    main()
