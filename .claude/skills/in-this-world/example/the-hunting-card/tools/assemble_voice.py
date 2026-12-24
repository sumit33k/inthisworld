"""assemble_voice.py - build the finished voice track of "The Hunting Card" from the narration take and the character
lines, with the pauses of the reference stories and the "slightly wrong" imitations.

  1. narration: cut a doubled word if needed, then set every pause from the punctuation before it (energy-based gaps,
     cut or padded in the middle, words untouched): sentence 0.32 s, question 0.40 s, comma 0.20 s, inside a
     phrase at most 0.12 s; story beats get their own length (DRAMA), e.g. the silence before "Dad?".
  2. character lines go into the gaps after their anchor words (LINES). Mom and the sister are heard through the door
     (muffled); all three imitations get a low shadow voice underneath, run 6 % slow and have a short dropout.
     Grandma and Dad stay clean.
  3. the whole track is sped up at most x1.08 toward TARGET seconds, de-essed and set to -16 LUFS (the final mix
     sets -14 LUFS).
Writes voice/voice.wav, voice/voice.mp3 and voice/timeline.json (every word with its speaker, start, end).

Usage: python -I tools/assemble_voice.py   (paths below; needs ffmpeg on PATH)
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'voice')
TK = os.path.join(V, 'takes')
TX = os.path.join(TK, '_tx')
FF = os.environ.get('FFMPEG', 'ffmpeg')
SR = 48000
TARGET = 140.0                       # seconds for the whole story (bible: 2:00-2:30)
EDGE = 0.05                          # silence kept untouched next to every word

NARRATION = 'narration_a'
CUT_DOUBLES = []                     # (from, to, word): a doubled word in this window is cut once. Check by ear
                                     # first: whisper sometimes hears one word twice ("I I"), cutting then removes it
SCRIPT = os.path.join(V, 'narration_v4.txt')
# Every pause comes from the SCRIPT (whisper's own punctuation is unreliable): the script is aligned to the take word
# by word. Pause after a word: a character line if the script line ends in [pause] (LINES, in order), else
# OVERRIDE, else 0.60 after a mid-line [pause] (0.45 [short pause]) or at a section end (blank line), else PAUSE by
# the word's punctuation, else 0.12 inside a phrase.
PAUSE = {'.': 0.24, '!': 0.24, '?': 0.32, ',': 0.14, ';': 0.14, ':': 0.18, '...': 0.28}
SECTION, TAG_PAUSE, TAG_SHORT, PHRASE = 0.50, 0.55, 0.40, 0.10
OVERRIDE = {('anyway.', 1): 0.90, ('Dad?', 1): 0.70, ('woods.', 1): 0.80, ('dad.', 1): 0.45}   # silence before "Dad?"
LINES = [                            # take, speaker, processing - inserted at the script's line-end [pause]s in order
    ('grandma_a', 'grandma', 'clean'),
    ('mom_a', 'mom', 'door'),
    ('sister_a', 'sister', 'door'),
    ('leo_whisper_a', 'leo_fake', 'near'),
    ('dad_a', 'dad', 'warm'),
]
GAP_BEFORE, GAP_AFTER = 0.30, 0.22
NUM = {'13th': 'thirteenth', '173': 'one seventy three', '3': 'three', 'scp173': 'scp one seventy three'}


def norm(w):
    w = w.lower().replace('’', "'")
    w = re.sub(r"[^a-z0-9' -]", '', w).replace('-', ' ')
    out = []
    for p in w.split():
        out += NUM.get(p, p).split()
    return out


def parse_script(path):
    """Script words with the pause the story wants after each: list of dict(w, target, line)."""
    toks, lines_i, seen = [], 0, {}
    for raw in open(path, encoding='utf-8').read().split('\n'):
        parts = re.findall(r'\[[^\]]+\]|[^\s\[]+', raw)
        if not raw.strip():
            if toks:
                toks[-1]['section'] = True
            continue
        for p in parts:
            if p.startswith('['):
                if toks:
                    toks[-1]['tags'].append(p[1:-1])
            else:
                toks.append(dict(w=p, tags=[]))
        if parts and parts[-1] == '[pause]':
            toks[-1]['insert'] = True
    for t in toks:
        seen[t['w']] = seen.get(t['w'], 0) + 1
        m = re.search(r'(\.\.\.|[.!?,;:])["”]?$', t['w'])
        if t.get('insert'):
            t['line'] = LINES[lines_i]
            lines_i += 1
            t['target'] = GAP_BEFORE
        elif (t['w'], seen[t['w']]) in OVERRIDE:
            t['target'] = OVERRIDE[(t['w'], seen[t['w']])]
        elif 'pause' in t['tags'] or 'long pause' in t['tags']:
            t['target'] = TAG_PAUSE
        elif 'short pause' in t['tags']:
            t['target'] = TAG_SHORT
        elif t.get('section'):
            t['target'] = SECTION
        else:
            t['target'] = PAUSE[m.group(1)] if m else PHRASE
    if lines_i != len(LINES):
        raise SystemExit(f'{lines_i} line-end [pause]s in the script, {len(LINES)} LINES')
    return toks


def align(script, words):
    """For every heard word the index of its script word (difflib on normalized sub-words)."""
    import difflib
    a, ai, b, bi = [], [], [], []
    for i, t in enumerate(script):
        for p in norm(t['w']):
            a.append(p)
            ai.append(i)
    for k, w in enumerate(words):
        for p in norm(w['w']):
            b.append(p)
            bi.append(k)
    m = [None] * len(words)
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for j in range(blk.size):
            m[bi[blk.b + j]] = ai[blk.a + j]
    last = 0
    for k in range(len(m)):                                    # unmatched words take their neighbour's index
        if m[k] is None:
            m[k] = last
        last = m[k]
    return m


def run(args):
    subprocess.run(args, check=True)


def read(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write(path, x):
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', path], stdin=subprocess.PIPE)
    p.communicate(x.astype(np.float32).tobytes())


def words_of(name):
    w = json.load(open(os.path.join(TX, name + '.words.json'), encoding='utf-8'))
    return [dict(w=x['w'].strip(), s=x['s'], e=x['e']) for x in w]


LEVEL = {'clean': -0.5, 'warm': -1.0, 'door': -3.0, 'near': -4.0}   # dB against the narrator's voiced level


def voiced_db(s):
    """Level of the voiced part (10 ms frames above the median), in dB."""
    hop = SR // 100
    n = len(s) // hop
    r = np.sqrt((s[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    r = r[r > np.percentile(r, 50)]
    return 20 * np.log10(np.sqrt((r ** 2).mean()))


def process_line(name, kind):
    """ffmpeg treatment of one character line -> float array at SR."""
    src = os.path.join(TK, name + '.mp3')
    out = os.path.join(TX, name + f'.{kind}.wav')
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True, check=True).stdout)
    if kind in ('door', 'near'):
        d0 = dur * 0.56
        shadow = 'rubberband=pitch=0.76,volume=0.42' if kind == 'door' else 'rubberband=pitch=0.70,volume=0.55'
        room = 'highpass=f=220,lowpass=f=2400,aecho=0.6:0.4:18:0.25' if kind == 'door' else 'aecho=0.7:0.45:35:0.22'
        fc = (f"[0]aresample={SR},rubberband=tempo=0.94,asplit[a][b];[b]{shadow}[s];"
              f"[a][s]amix=inputs=2:normalize=0,vibrato=f=4.5:d=0.06,{room},"
              f"volume=enable='between(t,{d0:.3f},{d0 + 0.07:.3f})':volume=0.04[o]")
    elif kind == 'warm':
        fc = f"[0]aresample={SR},equalizer=f=200:t=q:w=0.9:g=2,equalizer=f=4000:t=q:w=1:g=-1.5[o]"
    else:
        fc = f"[0]aresample={SR}[o]"
    run([FF, '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[o]', '-ac', '1', out])
    x = read(out)
    nz = np.nonzero(np.abs(x) > 0.004)[0]                     # trim the take's own leading/trailing silence
    return x[max(0, nz[0] - int(0.02 * SR)):nz[-1] + int(0.06 * SR)] if len(nz) else x


def gaps(x, min_len=0.09):
    """Silent runs (start, end) in seconds from a 10 ms RMS envelope."""
    hop = SR // 100
    n = len(x) // hop
    rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    thr = np.percentile(db, 95) - 38
    quiet = db < thr
    out, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) / 100 >= min_len:
                out.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    x = read(os.path.join(TK, NARRATION + '.mp3'))
    words = words_of(NARRATION)
    # 1a. doubled word
    for a, b, wd in CUT_DOUBLES:
        for k in range(len(words) - 1):
            if a <= words[k]['s'] <= b and words[k]['w'].strip('.,').lower() == wd.lower() and \
                    words[k + 1]['w'].strip('.,').lower() == wd.lower():
                c0, c1 = words[k]['s'], words[k + 1]['s']
                i0, i1 = int(c0 * SR), int(c1 * SR)
                x = np.concatenate([x[:i0], x[i1:]])
                d = c1 - c0
                for w in words[k + 1:]:
                    w['s'] -= d
                    w['e'] -= d
                print(f'cut doubled "{wd}" at {c0:.2f} s ({d:.2f} s)')
                del words[k]
                break
    # 1b. every gap gets the pause its script word wants (the last word ending before the gap)
    script = parse_script(SCRIPT)
    sidx = align(script, words)
    last_of = {}                                               # script word -> last heard word that belongs to it
    for k, i in enumerate(sidx):
        last_of[i] = k
    plan, used = [], set()                                     # (gap start, gap end, target, line or None)
    for g0, g1 in gaps(x):
        before = [k for k, w in enumerate(words) if w['e'] <= g0 + 0.25 and w['s'] < g0]
        if not before:
            continue
        k = before[-1]
        i = sidx[k]
        t = script[i]
        if last_of.get(i) != k or i in used:                   # a breath inside a word group: phrase pause
            plan.append((g0, g1, PHRASE, None))
            continue
        used.add(i)
        plan.append((g0, g1, t['target'], t.get('line')))
    for i, t in enumerate(script):                             # beats and lines where the take ran on without a gap
        if i in used or (t['target'] <= PAUSE['.'] and not t.get('line')) or i not in last_of:
            continue
        e = words[last_of[i]]['e'] + 0.03
        if any(g0 - 0.4 < e < g1 + 0.4 for g0, g1, _, _ in plan):
            continue
        plan.append((e, e, t['target'], t.get('line')))
        print(f'pause added after "{t["w"]}" at {e:.2f} s (no gap in the take)')
    plan.sort(key=lambda p: p[0])
    missing = [t['line'][1] for i, t in enumerate(script) if t.get('line') and not any(p[3] is t['line'] for p in plan)]
    if missing:
        raise SystemExit(f'no place found for: {missing}')
    # 2. rebuild
    pieces, cur, shift, cuts = [], 0.0, [], []                           # shift: (old time, new - old)
    out_len = 0.0
    timeline = []
    for g0, g1, tgt, ln in plan:
        if g0 < cur:                                           # never step back in time (no doubled audio)
            continue
        gl = g1 - g0
        mid = (g0 + g1) / 2
        keep = min(gl, tgt)
        left_end = g0 + keep / 2 if gl > 2 * EDGE else mid
        right_start = g1 - keep / 2 if gl > 2 * EDGE else mid
        seg = x[int(cur * SR):int(left_end * SR)]
        pieces.append(seg)
        shift.append((cur, out_len - cur))
        out_len += len(seg) / SR
        pad = max(0.0, tgt - keep)
        if ln is not None:
            take, who, kind = ln
            y = process_line(take, kind)
            y = y * 10 ** ((voiced_db(x) + LEVEL[kind] - voiced_db(y)) / 20)     # fixed level against the narrator
            pieces.append(np.zeros(int(pad * SR), np.float32))
            out_len += pad
            lw = words_of(take)
            t_line = out_len
            for w in lw:
                timeline.append(dict(w=w['w'], s=round(t_line + w['s'] / (0.94 if kind in ('door', 'near') else 1.0), 3),
                                     e=round(t_line + w['e'] / (0.94 if kind in ('door', 'near') else 1.0), 3), who=who))
            pieces.append(y)
            out_len += len(y) / SR
            pieces.append(np.zeros(int(GAP_AFTER * SR), np.float32))
            out_len += GAP_AFTER
            print(f'{who:9s} line at {t_line:7.2f} s ({len(y) / SR:.2f} s, {kind})')
        else:
            pieces.append(np.zeros(int(pad * SR), np.float32))
            out_len += pad
        cuts.append((left_end, right_start))
        cur = right_start
    pieces.append(x[int(cur * SR):])
    shift.append((cur, out_len - cur))
    y = np.concatenate(pieces)

    def remap(t):
        for a, b in cuts:                                      # a word edge inside a removed stretch of silence
            if a < t < b:
                t = b
        d = 0.0
        for t0, dd in shift:
            if t >= t0:
                d = dd
        return t + d
    for w in words:
        timeline.append(dict(w=w['w'], s=round(remap(w['s']), 3), e=round(remap(w['e']), 3), who='narrator'))
    timeline.sort(key=lambda w: w['s'])
    # 3. tempo, polish, level
    dur = len(y) / SR
    tempo = min(1.08, max(1.0, dur / TARGET))
    raw = os.path.join(TX, 'assembled_raw.wav')
    write(raw, y)
    out = os.path.join(V, 'voice.wav')
    run([FF, '-v', 'error', '-y', '-i', raw, '-af',
         f'atempo={tempo:.4f},equalizer=f=3500:t=q:w=1:g=-2,deesser=i=0.35,loudnorm=I=-16:TP=-1.5:LRA=11',
         '-ar', str(SR), out])
    run([FF, '-v', 'error', '-y', '-i', out, '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(V, 'voice.mp3')])
    for w in timeline:
        w['s'], w['e'] = round(w['s'] / tempo, 3), round(w['e'] / tempo, 3)
    json.dump(dict(tempo=tempo, duration=round(dur / tempo, 3), words=timeline),
              open(os.path.join(V, 'timeline.json'), 'w', encoding='utf-8'), indent=1)
    n = sum(1 for w in timeline)
    print(f'assembled {dur:.1f} s -> tempo x{tempo:.3f} -> {dur / tempo:.1f} s, {n} words, {n / (dur / tempo):.2f} w/s')


if __name__ == '__main__':
    main()
