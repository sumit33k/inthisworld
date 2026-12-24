"""cast_sheet.py - the cast of "Every Shadow" for approval.
  people  : everyone, full body        heads : faces and Nova's main expressions
  shadows : every owner in front of a wall with the shadow that belongs to someone else
Usage: blender -b --factory-startup -P design/cast_sheet.py -- <people|heads|shadows> <out.png> [WxH] [samples]"""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import cast, look, r6, shadows  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
which, out = a[0], a[1]
W, H = (int(v) for v in (a[2] if len(a) > 2 else '1920x1080').split('x'))
SMP = int(a[3]) if len(a) > 3 else 16

look.clear_scene()
look.world('#5a606c', 0.6)
r6.box('Floor', (200, 200, 1), (0, 0, -0.5), look.flat('Floor', '#8b8f98' if which != 'shadows' else '#b9a98f', rough=0.85), 0)


def studio(cx, cz, width, k=1.0):
    e = k * (width / 20) ** 2
    look.area('Key', (cx - width * 0.4, -width * 0.7, cz + width * 0.5), (cx, 0, cz), 8000 * e, width * 0.5, '#fff3e6')
    look.area('Fill', (cx + width * 0.55, -width * 0.6, cz + width * 0.2), (cx, 0, cz), 3500 * e, width * 0.6, '#e6eeff')


if which == 'people':
    r6.box('Backdrop', (200, 1, 60), (0, 9, 20), look.flat('Backdrop', '#6f7686', rough=0.95), 0)
    row = [('nova', 'worried', {}), ('nova', 'determined', dict(coat=True, name='NovaCoat')), ('luna', 'smile', {}), ('finn', 'sad', {}),
           ('theo', 'happy', {}), ('mom', 'worried', {}), ('teacher', 'smile', {}), ('plumber', 'neutral', {})]
    xs = [0, 4.2, 8.4, 12.6, 16.8, 21.2, 25.8, 31.4]
    for (who, face, kw), x in zip(row, xs):
        c = cast.PEOPLE[who](loc=(x, 0, 0), facing=0, **kw)
        c.face(face)
        c.pose(arm_l=(4, 6), arm_r=(4, 6))
    cx = 15.6
    studio(cx, 3.5, 30)
    look.camera((cx, -46, 6.0), (cx, 0, 3.6), lens=62)
elif which == 'heads':
    r6.box('Backdrop', (200, 1, 60), (0, 9, 20), look.flat('Backdrop', '#6f7686', rough=0.95), 0)
    row1 = [('nova', 'smile'), ('little_nova', 'happy'), ('luna', 'smile'), ('finn', 'cry'), ('theo', 'scream'), ('mom', 'shocked'),
            ('teacher', 'talk'), ('plumber', 'happy')]
    row2 = ['worried', 'shocked', 'terror', 'determined', 'cry', 'cry_smile', 'blink', 'sleep']
    heads = []
    for i, (who, face) in enumerate(row1):
        c = cast.PEOPLE[who](loc=(i * 2.3, 0, 0), name=f'{who}_h')
        c.root.scale = (1, 1, 1)
        c.root.location.z = 4.6
        c.face(face)
        heads.append(c.head)
    for i, face in enumerate(row2):
        c = cast.nova(loc=(i * 2.3, -2.0, 2.0), name=f'nova_x{i}', scale=1.0)
        c.face(face)
        heads.append(c.head)
    keep = {o.name for h in heads for o in shadows.tree_of(h)}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name not in keep and o.name not in ('Floor', 'Backdrop'):
            o.hide_render = True
    studio(8, 7.8, 18)
    look.camera((8.05, -30, 7.75), (8.05, 0, 7.75), ortho=6.6)
else:
    wall = r6.box('Wall', (200, 1, 60), (0, 3.5, 20), look.flat('Wall', '#d9c8aa', rough=0.9), 0)
    pairs = [('nova', 'shocked', 'luna', 0), ('teacher', 'talk', 'pirate', 1), ('plumber', 'happy', 'ballerina', 2),
             ('theo', 'happy', 'dog', 3), ('finn', 'sad', None, 4)]
    for who, face, kind, i in pairs:
        x = i * 10.6
        c = cast.PEOPLE[who](loc=(x - 2.5, 1.2, 0), facing=0)
        c.face(face)
        c.pose(arm_l=(4, 6), arm_r=(4, 6))
        shadows.no_real_shadow(c)
        if kind:
            sh = shadows.on_wall(shadows.make(kind), (x + 2.4, 3.0, 0), scale=1.12)
    studio(21, 4, 40, 0.7)
    look.camera((20.6, -60, 6.0), (20.6, 3, 4.0), lens=130 * 0.62)
look.render(W, H, SMP)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('wrote', out)
