"""render_shots.py - build one set, then build and render the given shots on the voice timeline, one PNG sequence
per shot in render/<res>/sNN/.

Usage: blender -b --factory-startup -P design/render_shots.py -- <module> <set> [--shots 1,8,10] [--res 540x960]
       [--samples 16] [--blur] [--resume]   (--resume: skip shots whose frames are all on disk)
"""
import importlib
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import look  # noqa: E402
from lib import shot as S  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
mod = importlib.import_module(f'shots.{a[0]}')
which = a[1]
res = a[a.index('--res') + 1] if '--res' in a else '540x960'
RW, RH = (int(v) for v in res.split('x'))
samples = int(a[a.index('--samples') + 1]) if '--samples' in a else 16
build, shots = mod.SETS[which]
only = [(int(v) if v.isdigit() else v) for v in a[a.index('--shots') + 1].split(',')] if '--shots' in a else list(shots)

look.clear_scene()
scn = look.render(RW, RH, samples)
scn.render.use_motion_blur = '--blur' in a
scn.render.motion_blur_shutter = 0.5
timeline = S.load_shots()
ctx = build()
out = os.path.join(ROOT, 'render', f'{RW}x{RH}')
for key in only:
    n = int(str(key).rstrip('abc'))                            # '68a' = the first part of shot 68 (another set)
    t = timeline[n]
    if '--resume' in a and isinstance(key, int):               # a shot already complete on disk is kept
        d = os.path.join(out, f's{n:02d}')
        have = [f for f in os.listdir(d) if f.endswith('.png')] if os.path.isdir(d) else []
        if len(have) >= t['f1'] - t['f0'] + 1 and f"f_{t['f1']:04d}.png" in have:
            print(f'shot {n}: complete, skipped', flush=True)
            continue
    S.reset()
    res = shots[key](ctx, t['f0'], t['f1'])
    if isinstance(res, tuple):                                 # (cam, sub_f0, sub_f1): only that stretch, keep the rest
        cam, a, b = res
        S.render_shot(n, a, b, out, cam, clear=False)
    else:
        S.render_shot(n, t['f0'], t['f1'], out, res)
