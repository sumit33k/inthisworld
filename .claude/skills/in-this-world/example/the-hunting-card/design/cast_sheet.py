"""cast_sheet.py - render the cast on a grey studio floor so every character can be checked before any scene is built.
  humans   : all eight people side by side, full body, with name labels
  monsters : Leo for scale next to the Skinwalker, SCP-173, Krampus and Bloody Mary's hand
  heads    : row 1 every person's head with a typical face, row 2 Leo's main expressions
Usage: blender -b --factory-startup -P design/cast_sheet.py -- <humans|monsters|heads> <out.png>
"""
import math as m
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import cast, look, monsters, r6  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['humans']
which = args[0]
out = args[1] if len(args) > 1 else os.path.join(ROOT, 'design', 'out', f'cast_{which}.png')

look.clear_scene()
look.render(1920, 1080, 48)
look.world('#3a3f48', 0.55)
floor = look.flat('Floor', '#7b7e84', rough=0.8)
r6.box('Floor', (200, 200, 1), (0, 0, -0.5), floor, 0)
r6.box('Backdrop', (200, 1, 60), (0, 14, 20), look.flat('Backdrop', '#868a91', rough=0.9), 0)


def label(text, x, y=-1.6, size=0.5):
    cu = bpy.data.curves.new('L_' + text, 'FONT')
    cu.body = text
    cu.size = size
    cu.align_x = 'CENTER'
    o = bpy.data.objects.new('L_' + text, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, 0.01)
    o.data.materials.append(look.flat('Label', '#f4f4f0', rough=0.9))
    return o


def studio(cx, cz, width):
    look.area('Key', (cx - width * 0.45, -width * 0.7, cz + width * 0.5), (cx, 0, cz), 9000 * (width / 20) ** 2, width * 0.5, '#fff3e6')
    look.area('Fill', (cx + width * 0.55, -width * 0.6, cz + width * 0.2), (cx, 0, cz), 3500 * (width / 20) ** 2, width * 0.6, '#e6eeff')
    look.area('Rim', (cx, 10, cz + width * 0.6), (cx, 0, cz), 4000 * (width / 20) ** 2, width * 0.4, '#ffffff')


if which == 'humans':
    order = [('leo', 'worried'), ('little_leo', 'happy'), ('dad', 'smile'), ('mom', 'worried'), ('sister', 'smile'),
             ('grandma', 'fake_smile'), ('mia', 'wink_l'), ('neighbor', 'neutral')]
    xs = [i * 3.4 for i in range(len(order))]
    cx = sum(xs) / len(xs)
    for (who, face), x in zip(order, xs):
        c = cast.PEOPLE[who](loc=(x, 0, 0), facing=0)
        c.face(face)
        c.pose(arm_l=(4, 6), arm_r=(4, 6), head=(0, 0, 0))
        label(who.upper().replace('_', ' '), x)
    studio(cx, 3, 28)
    look.camera((cx, -27.5, 6.5), (cx, 0, 3.0), lens=34)
elif which == 'monsters':
    leo = cast.leo(loc=(0, 0, 0))
    leo.face('terror')
    leo.pose(arm_l=(10, 10), arm_r=(10, 10))
    label('LEO', 0)
    sw = monsters.skinwalker(loc=(5.2, 1.0, 0), facing=-12)
    label('SKINWALKER', 5.2)
    s173 = monsters.scp173(loc=(11.0, 0, 0), facing=0)
    label('SCP-173', 11.0)
    kr = monsters.krampus(loc=(17.0, 0, 0), facing=-8)
    kr.pose(arm_r=(25, 15), arm_l=(-10, 10))
    label('KRAMPUS', 17.0)
    monsters.mary_hand(loc=(22.0, 0, 6.2), rot=(0, 0, 0), scale=1.2)
    label('BLOODY MARY', 22.0)
    studio(11, 4.5, 30)
    look.camera((11, -28, 7.0), (11, 0, 4.4), lens=36)
elif which == 'heads':
    row1 = [('leo', 'scared'), ('little_leo', 'sleep'), ('dad', 'listen'), ('mom', 'worried'), ('sister', 'smile'),
            ('grandma', 'whisper'), ('mia', 'wink_l'), ('neighbor', 'shocked')]
    row2 = ['neutral', 'worried', 'terror', 'determined', 'cry', 'cry_smile', 'whisper', 'blink']
    heads = []
    for i, (who, face) in enumerate(row1):
        c = cast.PEOPLE[who](loc=(i * 1.85, 0, 0), name=f'{who}_h')
        c.root.location.z = 7.6 - 4.6 * c.root.scale.z      # every head centre at z 7.6
        c.face(face)
        heads.append(c.head)
    for i, face in enumerate(row2):
        c = cast.leo(loc=(i * 1.85, -2.0, 5.5 - 4.6), name=f'leo_x{i}')
        c.face(face)
        heads.append(c.head)
    keep = set()
    for h in heads:                                           # show only heads (+ hair, hats, glasses)
        stack = [h]
        while stack:
            o = stack.pop()
            keep.add(o.name)
            stack += list(o.children)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE') and o.name not in keep and o.name not in ('Floor', 'Backdrop'):
            o.hide_render = True
    studio(6.5, 6.5, 14)
    look.camera((6.475, -30, 6.55), (6.475, 0, 6.55), lens=40, ortho=8.9)
look.render(1920, 1080, 48)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
