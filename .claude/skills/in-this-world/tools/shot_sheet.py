"""shot_sheet.py - contact sheet of rendered shots: first, middle and last frame of each shot side by side, one row
per shot, labelled. Usage: python -I tools/shot_sheet.py <render_dir> <out.png> <shot,shot,...> [--tile 180x320]
"""
import os
import subprocess
import sys

FF = os.environ.get('FFMPEG', 'ffmpeg')
FONT = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'arialbd.ttf').replace('\\', '/').replace(':', '\\:')


def main():
    a = sys.argv[1:]
    rdir, out, shots = a[0], a[1], [int(v) for v in a[2].split(',')]
    tw, th = (int(v) for v in (a[a.index('--tile') + 1] if '--tile' in a else '180x320').split('x'))
    inputs, chains, layout, k = [], [], [], 0
    for r, n in enumerate(shots):
        d = os.path.join(rdir, f's{n:02d}')
        fr = sorted(f for f in os.listdir(d) if f.endswith('.png'))
        for c, f in enumerate((fr[0], fr[len(fr) // 2], fr[-1])):
            inputs += ['-i', os.path.join(d, f)]
            label = f's{n:02d} {f[2:-4]}'
            chains.append(f"[{k}]scale={tw}:{th},drawtext=fontfile='{FONT}':text='{label}':x=6:y=6:fontsize={th // 18}:"
                          f"fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=4[v{k}]")
            layout.append(f'{c * tw}_{r * th}')
            k += 1
    fc = ';'.join(chains) + ';' + ''.join(f'[v{i}]' for i in range(k)) + f'xstack=inputs={k}:layout={"|".join(layout)}[o]'
    subprocess.run([FF, '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[o]', '-frames:v', '1', out], check=True)
    print('wrote', out)


if __name__ == '__main__':
    main()
