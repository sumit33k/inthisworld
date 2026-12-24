"""stills.py - measure test frames like tools/measure_vertical.py measures the reference videos (mean luma
Rec.601 on 180x320, saturation, share of near-black pixels) and tile them into one labelled sheet.

Usage: python -I tools/stills.py <out_sheet.png> <frame.png> [<frame.png> ...] [--cols 5] [--tile 270x480]
Needs ffmpeg on PATH (or FFMPEG=...).
"""
import os
import subprocess
import sys

import numpy as np

FF = os.environ.get('FFMPEG', 'ffmpeg')
FONT = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'arialbd.ttf').replace('\\', '/').replace(':', '\\:')


def load(path, w=180, h=320):
    b = subprocess.run([FF, '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'],
                       stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32)


def stats(path):
    s = load(path)
    luma = (0.299 * s[..., 0] + 0.587 * s[..., 1] + 0.114 * s[..., 2]) / 255
    mx, mn = s.max(-1), s.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    return float(luma.mean()), float(sat.mean()), float((luma < 0.06).mean()), float(np.percentile(luma, 90))


def sheet(out, paths, cols, tw, th):
    n = len(paths)
    rows = (n + cols - 1) // cols
    inputs, chains, layout = [], [], []
    for i, p in enumerate(paths):
        inputs += ['-i', p]
        label = os.path.splitext(os.path.basename(p))[0].replace('_', ' ')
        chains.append(f"[{i}]scale={tw}:{th}:flags=lanczos,drawtext=fontfile='{FONT}':text='{label}':x=10:y=10:fontsize={th // 22}:"
                      f"fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6[v{i}]")
        layout.append(f'{(i % cols) * tw}_{(i // cols) * th}')
    for j in range(n, rows * cols):                       # pad the last row with black tiles
        chains.append(f'color=c=black:s={tw}x{th}:d=1[v{j}]')
        layout.append(f'{(j % cols) * tw}_{(j // cols) * th}')
    k = rows * cols
    fc = ';'.join(chains) + ';' + ''.join(f'[v{i}]' for i in range(k)) + f'xstack=inputs={k}:layout={"|".join(layout)}[out]'
    subprocess.run([FF, '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[out]', '-frames:v', '1', out], check=True)


def main():
    a = sys.argv[1:]
    cols = int(a[a.index('--cols') + 1]) if '--cols' in a else 5
    tw, th = (int(v) for v in (a[a.index('--tile') + 1] if '--tile' in a else '270x480').split('x'))
    a = [x for i, x in enumerate(a) if x not in ('--cols', '--tile') and (i == 0 or a[i - 1] not in ('--cols', '--tile'))]
    out, paths = a[0], a[1:]
    print(f'{"frame":32s} luma   sat  dark<0.06  p90')
    for p in paths:
        l, s, d, p90 = stats(p)
        flag = '  <- too dark' if l < 0.2 else ('  <- bright' if l > 0.55 else '')
        print(f'{os.path.basename(p):32s} {l:.3f}  {s:.2f}  {100 * d:5.1f} %   {p90:.2f}{flag}')
    sheet(out, paths, cols, tw, th)
    print('sheet', out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
