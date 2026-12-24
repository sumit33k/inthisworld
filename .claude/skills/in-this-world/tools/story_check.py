"""story_check.py - check an "In this world" narration against the numbers measured on the five reference TikToks
(STYLE_BIBLE.md): length, speaking time, sentence length, and where the story beats land.

The narration is a text file with beat markers on their own line: [HOOK] [YOU SEE] [BUT] [TURN] [ESCALATION] [TWIST]
[PAYOFF] [END]. Dialogue in "quotes" counts like narration.
Usage: python -I tools/story_check.py voice/story.txt [--wps 3.6]
"""
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
a = sys.argv[1:]
WPS = float(a[a.index('--wps') + 1]) if '--wps' in a else 3.6   # reference median 3.7 words per second
PAUSE = 0.35                                                    # breath between sentences after the pause chain

beats, cur = {}, None
for line in open(a[0], encoding='utf-8').read().splitlines():
    m = re.fullmatch(r'\[(.+)\]', line.strip())
    if m:
        cur = m.group(1)
        beats[cur] = []
    elif line.strip():
        beats[cur].append(line.strip())

words_at, total, sents = {}, 0, []
for b, lines in beats.items():
    words_at[b] = total
    text = ' '.join(lines)
    total += len(text.split())
    sents += [s for s in re.split(r'(?<=[.!?])["”]?\s+', text) if s.strip()]
lens = [len(s.split()) for s in sents]
secs = total / WPS + PAUSE * len(sents)
first = len(re.split(r'(?<=[.!?])\s+', beats['HOOK'][0])[0].split())
name_at = None
run = 0
for b, lines in beats.items():
    for s in re.split(r'(?<=[.!?])\s+', ' '.join(lines)):
        if name_at is None and re.search(r'\bmy name is\b', s, re.I):
            name_at = run
        run += len(s.split())


def pct(n):
    return 100 * n / total


checks = [
    ('words', f'{total}', 400 <= total <= 550, '400-550'),
    ('speaking time', f'{secs // 60:.0f}:{secs % 60:04.1f} at {WPS} w/s', 120 <= secs <= 150, '2:00-2:30'),
    ('line 1', f'{first} words = {first / WPS:.1f} s', first / WPS <= 4.5, '<= 4.5 s (fear 3.5 s, train 3.6 s)'),
    ('words per sentence', f'{sum(lens) / len(lens):.1f}', 8 <= sum(lens) / len(lens) <= 11, '8-11 (train 8.6, huss 9.6, fear 10.7)'),
    ('short sentences (<= 5 words)', f'{100 * sum(1 for x in lens if x <= 5) / len(lens):.0f} %',
     sum(1 for x in lens if x <= 5) / len(lens) >= 0.30, '>= 30 % (fear 36 %, huss 32 %)'),
    ('"My name is" at', f'{pct(name_at):.0f} %' if name_at is not None else 'missing', name_at is not None and pct(name_at) <= 25, '<= 25 % (8-24 %)'),
    ('"But" (my stake) at', f'{pct(words_at["BUT"]):.0f} %', pct(words_at['BUT']) <= 30, '<= 30 %'),
    ('turn at', f'{pct(words_at["TURN"]):.0f} %', 11 <= pct(words_at['TURN']) <= 36, '11-36 % (fear 30 %, train 29 %)'),
    ('twist at', f'{pct(words_at["TWIST"]):.0f} %', 60 <= pct(words_at['TWIST']) <= 78, '60-78 %'),
    ('quiet ending', f'{len(" ".join(beats["END"]).split())} words', len(' '.join(beats['END']).split()) <= 25, '<= 25 words'),
]
print(f'{a[0]}: {len(sents)} sentences\n')
for k, v, ok, want in checks:
    print(f'  {"OK  " if ok else "FIX "} {k:30} {v:28} target {want}')
print('\nbeats: ' + ' | '.join(f'{b} {pct(w):.0f} %' for b, w in words_at.items()))
