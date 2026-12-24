"""photo_dad.py - the framed photo on Leo's desk: a summer day, Dad in his red cap, little Leo on his shoulders,
both laughing. Rendered from our own figures, warm and a little faded like a print. Writes assets/photo_dad.png.

Usage: blender -b --factory-startup -P design/photo_dad.py
"""
import math as m
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import cast, look, props, r6, sets  # noqa: E402

look.clear_scene()
look.render(590, 750, 64)
look.sky('#5a8fd8', '#cfe4f8', 1.4, ground='#6a8a4a')
r6.box('Grass', (300, 300, 1), (0, 0, -0.5), look.zones('Grass', '#5d8f3a', pattern=('noise', dict(c1='#4a7a2e', scale=0.6))), 0)
for i, (x, y, s) in enumerate(((-14, 30, 1.6), (12, 34, 1.9), (26, 50, 2.2), (-30, 46, 2.0))):
    o = sets.tree(f'SummerPine{i}', (x, y, 0), s, i)
props.fence('Fence', (-40, 18), (40, 18), col='#f2efe8')
dad = cast.dad(loc=(-1.15, 0, 0), facing=8)                       # side by side, Dad's arm round his son
kid = cast.little_leo(loc=(1.35, -0.2, 0), facing=-6, outfit='summer')
dad.pose(arm_l=(14, 52), arm_r=(6, 6), head=(-3, -6, 4))
dad.face('happy')
kid.pose(arm_r=(10, 30), arm_l=(165, 18), head=(-4, 8, -5))      # waving at the camera
kid.face('happy')
look.sun('Sun', (-0.4, 0.8, -0.6), 4.5, '#fff1d8', 3.0)
look.area('Fill', (6, -10, 6), (0, 0, 5), 2500, 8, '#dfe8ff')
look.camera((0.4, -12.5, 4.6), (0.1, 0, 3.9), lens=50, dof=(12.5, 4.0))
look.mist(60, 200)
look.post(bloom=0.2, threshold=1.0, vignette=0.35, saturation=0.85, lift='#1c1610', gain='#fff0d8')
out = os.path.join(ROOT, 'assets', 'photo_dad.png')
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
