"""card_sheet.py - the four hunting cards (front) and the back of the Skinwalker card, side by side, for approval.
Usage: blender -b --factory-startup -P design/card_sheet.py -- [out.png]
"""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import look, props, r6  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = args[0] if args else os.path.join(ROOT, 'design', 'out', 'cards.png')

look.clear_scene()
look.render(1920, 1080, 48)
look.world('#101216', 0.5)
r6.box('Table', (40, 40, 1), (0, 0, -0.5), look.zones('Felt', '#1c1f26', pattern=('noise', dict(c1='#14161b', scale=3))), 0)
for i, key in enumerate(['skinwalker', 'scp173', 'krampus', 'mary']):
    props.card(f'Card_{key}', key, (-4.2 + i * 2.1, 0, 1.3), (0, 0, 0))
props.card('Card_back', 'skinwalker', (4.4, 0, 1.3), (0, 0, 180))
look.area('Key', (-3, -8, 6), (0, 0, 1.3), 900, 6, '#fff4e6')
look.area('Fill', (6, -6, 2), (0, 0, 1.3), 300, 6, '#dfe8ff')
look.camera((0.1, -14.0, 1.4), (0.1, 0, 1.3), lens=50)
look.mist(400, 400)
look.post(bloom=0.25, threshold=1.0, vignette=0.2)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
