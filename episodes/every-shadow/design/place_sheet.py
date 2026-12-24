"""place_sheet.py - one vertical test frame (9:16) of every location, lit, with its characters and shadows.
Usage: blender -b --factory-startup -P design/place_sheet.py -- <name[,name]> <out_dir> [WxH] [samples]"""
import math as m
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import cast, look, places, r6, shadows  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[1]
W, H = (int(v) for v in (a[2] if len(a) > 2 else '540x960').split('x'))
SMP = int(a[3]) if len(a) > 3 else 16
FR = {}


def frame(fn):
    FR[fn.__name__] = fn
    return fn


def stand(c, loc, facing=0, face=None, **pose):
    c.at(loc, facing)
    c.pose(**{**dict(arm_l=(4, 6), arm_r=(4, 6)), **pose})
    if face:
        c.face(face)
    return c


def night(s=1.0):
    look.sky('#0c1424', '#3d5482', s, ground='#1a2233')


def day(s=1.0, z='#5f93e0', h='#ffe2bd'):
    look.sky(z, h, s, ground='#9a9488')


def post(fog=None, amount=0.5, start=30, depth=200, bloom=0.28, vignette=0.28, **kw):
    look.mist(start, depth)
    look.post(bloom=bloom, threshold=1.0, size=0.55, vignette=vignette, fog=fog, fog_amount=amount, **kw)


@frame
def bedroom():
    places.bedroom().use('moon', 'fill', 'window', 'lamp')
    n = cast.nova()
    n.at((-2.0, 8.9, 1.95), 24)
    n.pose(leg_l=(88, 3), leg_r=(88, 3), arm_l=(24, 14), arm_r=(24, 14), head=(0, 26, 0))
    n.face('scared')
    shadows.no_real_shadow(n)
    sh = shadows.on_wall(shadows.make('luna'), (4.0, 13.0, 0.0), scale=1.28, off=0.2)
    sh.pose(head=(0, 0, 6))
    night(0.4)
    post()
    look.camera((0.75, 0.3, 6.9), (0.75, 13, 4.1), lens=13.5, dof=(10.0, 4.0))
    return 0.9


@frame
def kitchen():
    places.kitchen().use('candles', 'party_fill')
    n = stand(cast.nova(), (-2.0, 10.7, 0), 14, 'shocked', arm_l=(18, 12), arm_r=(18, 12), head=(0, 24, 0))
    shadows.no_real_shadow(n)
    sh = shadows.on_wall(shadows.make('luna'), (2.9, 14.0, 0.0), scale=1.4, off=0.2)
    sh.pose(arm_r=(0, 12))
    night(0.25)
    post(vignette=0.4)
    look.camera((0.5, 0.3, 6.6), (0.55, 13, 4.6), lens=15, dof=(10.0, 4.0))
    return 0.75


@frame
def morning():
    S = places.kitchen().use('morning')
    for o in list(bpy.data.objects):                    # the party is over: the cake is gone
        if o.name.startswith('Cake'):
            o.hide_render = True
    lu = stand(cast.luna(), (2.3, 9.6, 0), -8, 'cry_smile')
    shadows.no_real_shadow(lu)
    stand(cast.mom(), (-1.6, 3.9, 0), 205, 'cry', arm_l=(62, 20), arm_r=(62, 20))
    day(1.0)
    post(vignette=0.18)
    look.camera((0.7, 0.3, 7.0), (0.6, 13, 3.6), lens=15, dof=(10.5, 4.0))
    return -0.45


@frame
def hall():
    places.hall().use('lamp', 'coat', 'moon')
    night(0.3)
    post(vignette=0.35)
    look.camera((-2.0, 0.6, 6.0), (0.0, 17, 5.2), lens=17, dof=(16.0, 5.6))
    return 0.6


@frame
def classroom():
    S = places.classroom().use('sun')
    t = stand(cast.teacher(), (1.2, 15.9, 0), 24, 'talk', arm_r=(100, 32), arm_l=(6, 8))
    shadows.no_real_shadow(t)
    shadows.on_wall(shadows.make('pirate'), (6.1, 18.0, 0.0), scale=1.15, off=0.2)
    for i, (who, x, f) in enumerate(((cast.theo, -3.1, 180), (lambda **k: cast.nova(outfit='day', **k), 1.3, 176), (lambda **k: cast.nova(outfit='day', color='#5b9bd0', **k), 5.7, 188))):
        c = who(name=f'Kid{i}', loc=(x, 6.9, 0.35), facing=f)
        c.pose(leg_l=(86, 3), leg_r=(86, 3), arm_l=(40, 6), arm_r=(40, 6))
        shadows.no_real_shadow(c)
    day(1.0)
    post(vignette=0.15)
    look.camera((1.4, 0.8, 8.4), (2.5, 18, 4.9), lens=17.5, dof=(15.5, 5.6))
    return -0.1


@frame
def street():
    places.street().use('lamps', 'finn', 'moon', 'fronts')
    n = stand(cast.nova(coat=True), (0.6, 12.0, 0.0), 176, None, arm_l=(48, 8), arm_r=(-48, 8), leg_l=(-34, 0), leg_r=(34, 0), torso=(10, 0, 0))
    shadows.no_real_shadow(n)
    sh = shadows.on_ground(shadows.make('luna'), (0.6, 14.0, 0.0), 0, 1.0, 2.0)
    sh.pose(arm_l=(0, 40), arm_r=(0, 28), leg_l=(0, 14), leg_r=(0, 14))
    for i, (kind, y, s, side) in enumerate((('pirate', 36, 2.0, -1), ('ballerina', 34, 2.0, 1), ('finn', 50, 2.0, -1), ('dog', 47, 2.2, 1))):
        q = shadows.make(kind, f'Wall{i}')              # the walls are awake
        shadows.on_wall(q, (side * 12.5, y, 0.5), 90 if side < 0 else -90, s)
        if kind == 'finn':
            q.pose(arm_l=(0, 95), arm_r=(0, 20))
    for i, (kind, x, y, hd) in enumerate((('finn', -7.4, 27, 214), ('nova', 7.4, 29, 146), ('finn', 7.6, 41, 150), ('nova', -7.6, 43, 212))):
        q = shadows.on_ground(shadows.make(kind, f'Road{i}'), (x, y, 0.45 if abs(x) > 6 else 0), hd, 1.1, 1.7)   # and they reach
        q.root.location.z = 0.56
        q.pose(arm_l=(0, 168), arm_r=(0, 160))
    night(1.0)
    post(fog='#33466e', amount=0.42, start=25, depth=190, bloom=0.4)
    look.camera((-1.0, -2.0, 7.0), (0.3, 40, 7.4), lens=17.5, dof=(16.0, 5.6))
    return 0.8


@frame
def finn():
    places.finn().use('finn', 'night')
    f = stand(cast.finn(), (0, 2.6, 1.0), 0, 'cry')
    shadows.no_real_shadow(f)
    night(0.8)
    post(fog='#2f4166', amount=0.4, start=20, depth=120, bloom=0.4)
    look.camera((1.0, -15.0, 5.2), (0, 1.0, 6.2), lens=21, dof=(17.6, 4.0))
    return 0.95


@frame
def driveway():
    places.driveway().use('sun')
    p = stand(cast.plumber(), (-3.6, -0.4, 0.06), 12, 'happy', arm_r=(20, 14), arm_l=(6, 6))
    places.trash_bag('Bag', p.arm_l, (0.5, -0.3, -2.2), 0.72)
    shadows.no_real_shadow(p)
    shadows.on_wall(shadows.make('ballerina'), (2.7, 4.0, 0.06), scale=1.35)
    day(0.8, '#6f8fd8', '#ffd0a0')
    post(vignette=0.15)
    look.camera((0.4, -18.0, 5.2), (0.0, 4, 5.6), lens=20, dof=(17, 5.6))
    return -0.1


@frame
def square():
    places.square().use('sun')
    n = stand(cast.nova(outfit='day'), (-2.6, -6.2, 0), 172)
    t = stand(cast.theo(), (2.8, -5.8, 0), 188)
    for c in (n, t):
        shadows.no_real_shadow(c)
    shadows.on_ground(shadows.make('dog'), (2.4, -7.2, 0), 176, 1.0, 1.0)
    day(0.7, '#6f7fc8', '#ffc49a')
    post(vignette=0.22)
    look.camera((0, -25.5, 4.6), (0, 0, 8.4), lens=23, dof=(20, 5.6))
    return 0.0


@frame
def posters():
    places.posters().use('evening')
    sh = shadows.on_wall(shadows.make('nova'), (4.7, -0.1, 0.0), scale=1.5)
    sh.pose(arm_r=(0, 86), arm_l=(0, 10), head=(0, 0, -6))
    day(0.7, '#6f7fc8', '#ffc49a')
    post(vignette=0.25)
    look.camera((0.6, -18.5, 7.4), (0.6, 0, 7.9), lens=20, dof=(17.5, 5.6))
    return -0.1


@frame
def walls():
    """Every shadow in town turns its head: a wet house wall, no owners in sight."""
    B, sd = places.B, look.zones('WallSiding', '#8d99a8', pattern=('brick', dict(c1='#94a0af', c2='#8592a1', mortar='#55606e', w=40, h=0.95, gap=0.05, offset=0.0)), rough=0.4, spec=0.5)
    B('Wall', -30, 30, 0, 1, -1, 30, sd, 0)
    B('Walk', -30, 30, -30, 0, -1, 0, places.wet('WetRoad2', '#4a5262', '#3b4250', 0.16), 0)
    for kind, x, z, s, mir in (('pirate', -2.5, 0, 1.2, False), ('ballerina', 3.1, 0, 1.2, False), ('dog', 2.5, 8.2, 1.2, False), ('finn', -2.9, 11.2, 0.95, False)):
        q = shadows.on_wall(shadows.make(kind), (x, 0, z), 0, s)
        if kind == 'finn':
            q.pose(arm_l=(0, 96), arm_r=(0, 12), head=(0, 0, -10))
    places.rain('Rain', (0, -5, 8), (18, 7, 20), 420)
    look.area('Lamp', (-7, -12, 12), (0, 0, 5), 9000, 5.0, '#ffd9a0')
    look.area('Sky', (9, -14, 16), (0, 0, 6), 8000, 8.0, '#8fa8ff')
    night(0.8)
    post(vignette=0.42)
    look.camera((0, -18.5, 6.8), (0, 0, 8.2), lens=20, dof=(18.5, 5.6))
    return 0.5


@frame
def hand():
    """One touch, and she's home. One touch, and I'm gone: Luna's hand comes off the wall."""
    B, sd = places.B, look.zones('FinnSiding', '#56635f', pattern=('brick', dict(c1='#7d8d87', c2='#72817b', mortar='#4a5753', w=40, h=0.85, gap=0.05, offset=0.0)), rough=0.5)
    B('Wall', -40, 40, 0, 1, -1, 40, sd, 0)
    B('Walk', -40, 40, -40, 0, -1, 0, places.wet('WetRoad2', '#4a5262', '#3b4250', 0.16), 0)
    sh = shadows.on_wall(shadows.make('luna'), (0.0, 0, 0), 0, 1.0)
    sh.parts['arm_l'].hide_render = True
    ink = look.flat('InkArm', '#07080f', rough=0.35, spec=0.5)      # out of the wall it is solid, wet and black
    r6.rbox('InkArm', (0.94, 3.0, 0.94), (1.41, -1.45, 3.3), (0, 0, 0), ink, 0.12, 4)
    bpy.data.objects['InkArm'].visible_shadow = False
    n = stand(cast.nova(coat=True), (0.0, -4.75, 0), 180, 'cry', arm_r=(88, 0), arm_l=(6, 8), head=(-2, -24, 0))
    shadows.no_real_shadow(n)
    places.rain('Rain', (0, -4, 7), (16, 8, 18), 260)
    look.area('Door', (3.0, -3.7, 7.2), (0.8, 0.0, 3.4), 2700, 3.5, '#ffe0b4')
    look.area('Rim', (8, -12, 6), (0.5, -4, 3.5), 650, 3.0, '#ffe2bd')
    look.area('Sky', (-2, -15, 13), (0, 0, 4), 3200, 7.0, '#8fa8ff')
    night(0.7)
    post(vignette=0.4)
    look.camera((10.4, -8.0, 5.0), (0.9, -2.7, 3.9), lens=23, dof=(12.0, 4.0))
    return 0.5


for nm in a[0].split(','):
    look.clear_scene()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    look.render(W, H, SMP)
    ex = FR[nm]()
    look.exposure(ex)
    bpy.context.scene.render.filepath = os.path.join(OUT, f'p_{nm}.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', nm, flush=True)
