"""edit_cut.py - cut rendered shots to the voice: the shots' PNG sequences in order, the voice underneath, captions
one word at a time (bold rounded white with a dark outline, popping in with the voice; danger words red and in
capitals), and the name labels on the first close-ups. Writes an mp4.

Usage: python -I tools/edit_cut.py <render_dir> <first_shot> <last_shot> <out.mp4> [--audio voice/voice.wav]
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.environ.get('FFMPEG', 'ffmpeg')
FPS = 30
FONTS = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
CAP_FONT = os.path.join(FONTS, 'seguibl.ttf')                 # Segoe UI Black: heavy, rounded
RED = {'monster', 'monsters', 'skinwalker', 'krampus', 'bloody', 'mary', 'scp', '173', 'scp-173', 'dad', "dad's", 'red',
       'cap', 'hunt', 'forever', 'claws', 'knocks', 'knocking', 'voice'}
LABELS = {5: 'LEO', 11: 'MIA'}                                 # shot -> name label on the first close-up


def esc_path(p):
    return p.replace('\\', '/').replace(':', '\\:')


def load_tsv():
    rows = {}
    with open(os.path.join(ROOT, 'voice', 'shots.tsv'), encoding='utf-8') as f:
        next(f)
        for line in f:
            p = line.rstrip('\n').split('\t')
            rows[int(p[0])] = (float(p[1]), float(p[2]))
    return rows


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    rdir, s0, s1, out = os.path.abspath(a[0]), int(a[1]), int(a[2]), os.path.abspath(a[3])
    audio = a[a.index('--audio') + 1] if '--audio' in a else os.path.join(ROOT, 'voice', 'voice.wav')
    shots = load_tsv()
    t0, t1 = shots[s0][0], shots[s1][1]
    work = os.path.join(os.path.dirname(os.path.abspath(out)), '_cut')
    os.makedirs(work, exist_ok=True)
    # 1. frame list
    lst = os.path.join(work, 'frames.txt')
    n = 0
    with open(lst, 'w', encoding='utf-8') as f:
        for s in range(s0, s1 + 1):
            d = os.path.join(rdir, f's{s:02d}')
            for fr in sorted(x for x in os.listdir(d) if x.endswith('.png')):
                f.write(f"file '{os.path.join(d, fr)}'\nduration {1 / FPS:.6f}\n")
                n += 1
    dur = n / FPS
    first = os.path.join(rdir, f's{s0:02d}', sorted(x for x in os.listdir(os.path.join(rdir, f's{s0:02d}')) if x.endswith('.png'))[0])
    H = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=height', '-of', 'csv=p=0', first],
                           capture_output=True, text=True, check=True).stdout.strip())
    bw, sh = max(2, round(H * 0.0075)), max(2, round(H * 0.004))
    # 2. captions
    words = [w for w in json.load(open(os.path.join(ROOT, 'voice', 'timeline.json'), encoding='utf-8'))['words']
             if t0 - 0.01 <= w['s'] < t1]
    chains = []
    for i, w in enumerate(words):
        txt = re.sub(r'[^\w\'’?!-]', '', w['w'])
        if not txt:
            continue
        key = txt.lower().strip('?!')
        red = key in RED
        txt = txt.upper() if red else txt
        tf = os.path.join(work, f'w{i:03d}.txt')
        open(tf, 'w', encoding='utf-8').write(txt)
        s = w['s'] - t0
        nxt = words[i + 1]['s'] - t0 if i + 1 < len(words) else dur
        e = min(nxt, w['e'] - t0 + 0.35)
        size = 0.088 if red else 0.076
        pop = f"h*{size}*(0.78+0.22*min(1,(t-{s:.3f})/0.07))"
        col = '0xFF3B30' if red else 'white'
        chains.append(f"drawtext=fontfile='{esc_path(CAP_FONT)}':textfile='{esc_path(tf)}':fontsize='{pop}':fontcolor={col}:"
                      f"borderw={bw}:bordercolor=black:shadowx={sh}:shadowy={sh}:shadowcolor=black@0.55:"
                      f"x=(w-text_w)/2:y=h*0.645-text_h/2:enable='between(t,{s:.3f},{e:.3f})'")
    for s, label in LABELS.items():
        if s0 <= s <= s1:
            ls, le = shots[s][0] - t0, shots[s][1] - t0
            tf = os.path.join(work, f'label{s}.txt')
            open(tf, 'w', encoding='utf-8').write(label)
            pop = f"h*0.046*(0.6+0.4*min(1,(t-{ls:.3f})/0.1))"
            chains.append(f"drawtext=fontfile='{esc_path(CAP_FONT)}':textfile='{esc_path(tf)}':fontsize='{pop}':fontcolor=0x1B2238:"
                          f"box=1:boxcolor=white@0.95:boxborderw=18:x=(w-text_w)/2:y=h*0.13:enable='between(t,{ls:.3f},{le:.3f})'")
    graph = os.path.join(work, 'graph.txt')
    open(graph, 'w', encoding='utf-8').write('[0:v]' + ','.join(['format=yuv420p'] + chains) + '[v]')
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}',
                    '-i', audio, '-/filter_complex', graph, '-map', '[v]', '-map', '1:a', '-r', str(FPS),
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', out], check=True)
    print(f'wrote {out}: shots {s0}-{s1}, {n} frames, {dur:.2f} s, {len(words)} caption words')


if __name__ == '__main__':
    main()
