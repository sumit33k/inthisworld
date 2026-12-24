"""voice_check.py - compare a narration take with its script, word by word (whisper word timings), and list every
difference, plus tempo and the length of the pauses the script marks with [pause].

Usage: python -I tools/voice_check.py <script.txt> <take.words.json> [<take.words.json> ...]
"""
import difflib
import json
import re
import sys

NUM = {'13th': 'thirteenth', '173': 'one seventy three', '3': 'three', 'scp173': 'scp one seventy three'}


def norm(words):
    out = []
    for w in words:
        w = w.lower().replace('’', "'")
        w = re.sub(r"[^a-z0-9'\- ]", '', w).replace('-', ' ')
        for p in w.split():
            out += NUM.get(p, p).split()
    return out


def script_words(path):
    txt = open(path, encoding='utf-8').read()
    txt = re.sub(r'\[[^\]]*\]', ' ', txt)
    return norm(txt.split())


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ref = script_words(sys.argv[1])
    for wj in sys.argv[2:]:
        data = json.load(open(wj, encoding='utf-8'))
        words = data['words'] if isinstance(data, dict) else data
        words = [dict(word=w.get('word', w.get('w')), start=w.get('start', w.get('s')), end=w.get('end', w.get('e'))) for w in words]
        heard = norm([w['word'] for w in words])
        sm = difflib.SequenceMatcher(a=ref, b=heard, autojunk=False)
        diffs = [(op, ' '.join(ref[i1:i2]), ' '.join(heard[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
        t0, t1 = words[0]['start'], words[-1]['end']
        gaps = sorted(((words[i + 1]['start'] - words[i]['end']), words[i]['word']) for i in range(len(words) - 1))
        print(f'== {wj}\n   {len(heard)} words heard / {len(ref)} in script, {t1 - t0:.1f} s, {len(heard) / (t1 - t0):.2f} w/s')
        print(f'   differences ({len(diffs)}):')
        for op, a, b in diffs:
            print(f'     {op:8s} script: "{a}"  heard: "{b}"')
        print('   longest pauses: ' + ', '.join(f'{g:.2f}s after "{w}"' for g, w in gaps[::-1][:8]))


if __name__ == '__main__':
    main()
