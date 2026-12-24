"""card_art.py - render the monster portrait for each hunting card from our own models: dark red-black backdrop,
cold key light, red rim light. Writes assets/cards/<key>.png (540x500, the card's picture window).

Usage: blender -b --factory-startup -P design/card_art.py -- [skinwalker,scp173,krampus,mary]
"""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import look, monsters, r6  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
keys = args[0].split(',') if args else ['skinwalker', 'scp173', 'krampus', 'mary']
OUT = os.path.join(ROOT, 'assets', 'cards')
os.makedirs(OUT, exist_ok=True)

# key: (build, camera location, camera target, lens, key light)
SHOTS = {
    'skinwalker': (lambda: monsters.skinwalker(facing=-14), (0.6, -9.4, 8.3), (-0.75, -1.0, 8.2), 50, 1100),
    'scp173': (lambda: monsters.scp173(facing=-10), (1.0, -9.4, 6.4), (0.0, 0.0, 6.0), 50, 1800),
    'krampus': (lambda: monsters.krampus(facing=-12), (1.4, -8.4, 7.0), (0.0, 0.0, 6.6), 50, 2000),
    'mary': (lambda: monsters.mary_hand(loc=(0, 0, 6.2), scale=1.2), (0.6, -6.4, 5.8), (0.0, 0.0, 5.9), 45, 500),
}

for key in keys:
    look.clear_scene()
    look.render(540, 500, 48)
    build, cam, target, lens, key_e = SHOTS[key]
    build()
    look.world('#1a0608', 0.6)
    r6.box('Backdrop', (60, 1, 60), (0, 9, 10), look.zones('CardBack', '#2a080a', pattern=('noise', dict(c1='#0c0304', scale=0.35, lo=0.3, hi=0.75))), 0)
    look.area('Key', (cam[0] - 5, cam[1] + 1, target[2] + 4), target, key_e, 4.0, '#cfe0ff')
    look.area('RimL', (-4.5, 5.0, target[2] + 2.5), target, 6000, 2.5, '#ff2a1a')
    look.area('RimR', (4.5, 5.0, target[2] + 1.0), target, 4000, 2.5, '#ff4a2a')
    look.point('Halo', (0, 3.0, target[2]), 1500, '#ff3a1a', 2.0)
    look.camera(cam, target, lens=lens)
    look.mist(400, 400)
    look.post(bloom=0.45, threshold=0.8, size=0.6, vignette=0.45)
    bpy.context.scene.render.filepath = os.path.join(OUT, f'{key}.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', bpy.context.scene.render.filepath, flush=True)
