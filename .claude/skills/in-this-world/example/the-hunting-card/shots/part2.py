"""part2.py - shots 11-20 (15.95-33.03 s), "You see": Mia and SCP-173, the neighbour and Bloody Mary, Grandma and
Krampus. Same contract as hook.py: each shot is fn(ctx, f0, f1) -> Cam, grouped by set in SETS."""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S


class Ctx:
    pass


def fwd(facing):
    return Vector((m.sin(m.radians(facing)), -m.cos(m.radians(facing)), 0))


def card_turn(card, f, at, facing_from, facing_to, frames=9, lift=0.25):
    """An upright card spinning half a turn about its vertical axis (back -> face), a little overshoot."""
    p = Vector(at)
    S.key(card, 'location', f, p, 'smooth')
    S.key(card, 'rotation_euler', f, (0, 0, m.radians(facing_from)), 'smooth')
    S.key(card, 'location', f + frames // 2, p + Vector((0, 0, lift)), 'smooth')
    over = facing_to + (facing_to - facing_from) * 0.06
    S.key(card, 'rotation_euler', f + frames, (0, 0, m.radians(over)), 'smooth')
    S.key(card, 'location', f + frames, p, 'smooth')
    S.key(card, 'rotation_euler', f + frames + 4, (0, 0, m.radians(facing_to)), 'smooth')


def hide_tree(o, hidden=True):
    stack = [o]
    while stack:
        x = stack.pop()
        x.hide_render = x.hide_viewport = hidden
        stack += list(x.children)


# ================================================================ school
def build_school():
    c = Ctx()
    c.set = sets.school()
    c.mia = cast.mia()
    c.s173 = monsters.scp173()
    c.chars = [c.mia, c.s173]
    c.card = props.card('MiaCard', 'scp173', (0, 0, -50), (0, 0, 0), scale=0.8)
    c.glow = bpy.data.objects[c.card['glow']]
    look.sky('#6fa2e8', '#d8ecff', 1.2, ground='#9aa4ae')
    look.mist(400, 400)
    look.post(bloom=0.25, threshold=1.0, size=0.5, vignette=0.2)
    return c


def school_base(c):
    c.card.location = (0, 0, -50)
    c.card.rotation_euler = (0, 0, 0)
    c.glow.data.energy = 0.0
    S.show(c.chars)
    c.set.use('lights', 'sun')
    look.exposure(0.0)


MIA = Vector((-4.2, 26.0, 0.0))
MIA_F = 60


def s11(c, f0, f1):
    """'My best friend Mia' - Mia at her locker waves (label MIA in the edit), push-in."""
    school_base(c)
    S.show(c.chars, c.mia)
    S.stand(c.mia, tuple(MIA), MIA_F)
    S.wave(c.mia, f0, f1, 'arm_l')
    S.face(c.mia, f0, 'smile')
    S.idle(c.mia, f0, f1, seed=11, amount=0.6)
    face = MIA + Vector((0, 0, 4.9))
    cam = S.Cam('Cam11', (0, 0, 0), (0, 0, 0), lens=28, fstop=2.8)
    cam.path(f0, f1, tuple(face + fwd(MIA_F) * 9.0 + Vector((1.2, 0, 0.9))), tuple(face + fwd(MIA_F) * 6.8 + Vector((0.8, 0, 0.6))),
             tuple(face + Vector((0, 0, -0.6))), tuple(face + Vector((0, 0, -0.4))))
    return cam.bind(f0)


def s12(c, f0, f1):
    """'got SCP-173.' - the card in her hands turns round: SCP-173; red glow, snap zoom, her face goes blank."""
    school_base(c)
    S.show(c.chars, c.mia)
    S.stand(c.mia, tuple(MIA), MIA_F)
    c.mia.pose(arm_l=(70, -14), arm_r=(70, -14), head=(10, 0, 0))
    at = MIA + fwd(MIA_F) * 1.9 + Vector((0, 0, 3.7))
    ff = f0 + 6
    c.card.location = at
    card_turn(c.card, ff, at, MIA_F + 180, MIA_F, frames=9)
    S.key(c.glow.data, 'energy', ff + 5, 0.0, 'linear')
    S.key(c.glow.data, 'energy', ff + 12, 60.0, 'soft_out')
    S.face(c.mia, f0, 'smile')
    S.face(c.mia, ff + 12, 'shocked')
    cam = S.Cam('Cam12', (0, 0, 0), (0, 0, 0), lens=26, fstop=2.2)
    p0 = at + fwd(MIA_F) * 3.6 + Vector((0.4, 0, 0.5))
    p1 = at + fwd(MIA_F) * 3.2 + Vector((0.3, 0, 0.4))
    cam.path(f0, f1, tuple(p0), tuple(p1), tuple(at), tuple(at + Vector((0, 0, 0.05))))
    cam.lens(ff + 10, 26, 'out')
    cam.lens(ff + 14, 38, 'out')
    cam.shake(ff + 10, ff + 20, 0.03, 9)
    return cam.bind(f0)


def s13(c, f0, f1):
    """'It can only move when you blink,' - locked down the hall: on every flicker the statue is closer."""
    school_base(c)
    S.show(c.chars, c.s173)
    n = f1 - f0
    jumps = [f0, f0 + n // 4, f0 + n // 2, f0 + 3 * n // 4]
    ys = [76.0, 63.0, 50.0, 39.0]
    for f, y in zip(jumps, ys):
        S.key(c.s173.root, 'location', f, Vector((2.0, y, 0.0)), 'hold')
    c.s173.root.rotation_euler = (0, 0, 0)
    lights = c.set.lights['lights']
    panel = next(nn for nn in bpy.data.materials['PanelLight'].node_tree.nodes if nn.type == 'BSDF_PRINCIPLED')
    for f in jumps[1:]:                                       # the lights stutter on every jump
        for L in lights:
            S.key(L.data, 'energy', f - 3, 420.0, 'hold')
            S.key(L.data, 'energy', f - 2, 40.0, 'hold')
            S.key(L.data, 'energy', f, 420.0, 'hold')
        S.key(panel.inputs['Emission Strength'], 'default_value', f - 3, 3.5, 'hold')
        S.key(panel.inputs['Emission Strength'], 'default_value', f - 2, 0.3, 'hold')
        S.key(panel.inputs['Emission Strength'], 'default_value', f, 3.5, 'hold')
    cam = S.Cam('Cam13', (1.2, 21.0, 5.4), (1.8, 60.0, 4.2), lens=30, fstop=8.0)
    cam.path(f0, f1, (1.2, 21.0, 5.4), (1.2, 21.0, 5.4), (1.8, 60.0, 4.2), (1.8, 60.0, 4.2), 'linear')
    return cam.bind(f0)


def s14(c, f0, f1):
    """'so Mia learned to blink one eye at a time.' - close on Mia: left eye, right eye, a proud little smile."""
    school_base(c)
    S.show(c.chars, c.mia)
    S.stand(c.mia, tuple(MIA), MIA_F)
    S.idle(c.mia, f0, f1, seed=14, amount=0.5)
    n = f1 - f0
    for f, fc in ((f0, 'determined'), (f0 + int(n * 0.18), 'wink_l'), (f0 + int(n * 0.36), 'determined'),
                  (f0 + int(n * 0.52), 'wink_r'), (f0 + int(n * 0.70), 'determined'), (f0 + int(n * 0.84), 'smile')):
        S.face(c.mia, f, fc)
    face = MIA + Vector((0, 0, 4.55))
    cam = S.Cam('Cam14', (0, 0, 0), (0, 0, 0), lens=40, fstop=2.0)
    pts = []
    for i in range(5):                                         # a gentle bob
        f = f0 + int(n * i / 4)
        pts.append((f, tuple(face + fwd(MIA_F) * (3.6 - 0.15 * i) + Vector((0.2, 0, 0.25 + 0.07 * (-1) ** i))), tuple(face)))
    cam.keys(pts)
    return cam.bind(f0)


# ================================================================ the neighbour's bathroom
def build_bathroom():
    c = Ctx()
    c.set = sets.bathroom()
    c.nb = cast.neighbor()
    c.chars = [c.nb]
    look.world('#2a2f36', 0.4)
    look.mist(400, 400)
    look.post(bloom=0.25, threshold=1.0, size=0.5, vignette=0.3)
    foam = look.flat('Foam', '#fbfbf8', rough=0.9, spec=0.2)                  # shaving foam on his face
    for i, (p, sc) in enumerate((((0, -0.68, 0.5), (1.1, 0.8, 0.95)), ((0.12, -0.6, 0.12), (1.5, 0.7, 0.7)))):
        r6.ball(f'Foam{i}', 0.14, p, foam, sc, parent=c.nb.head, seg=16)
    razor = look.flat('Razor', '#3a8ad8', rough=0.3)
    r6.box('Razor.Handle', (0.14, 0.14, 0.95), (-0.5, -0.45, -2.15), razor, 0.04, 2, parent=c.nb.arm_r)
    r6.box('Razor.Head', (0.5, 0.16, 0.16), (-0.5, -0.5, -2.65), props.mat('metal'), 0.03, 2, parent=c.nb.arm_r)
    return c


def s16(c, f0, f1):
    """'so there isn't a single mirror in his house.' - he shaves blind, eyes shut, foam on his nose; the empty frame."""
    S.show(c.chars, c.nb)
    c.set.use('bath')
    look.exposure(-0.1)
    nb = Vector((-0.4, 7.0, 0.0))
    S.stand(c.nb, tuple(nb), 50)
    for i, f in enumerate(range(f0, f1 + 1, 8)):              # the razor strokes down his cheek
        c.nb.pose(arm_r=(140 if i % 2 else 128, -32, 0), head=(-6, 0, 4))
        S.key(c.nb.parts['arm_r'], 'rotation_euler', f, None)
    S.key(c.nb.parts['head'], 'rotation_euler', f0, None)
    c.nb.face('sleep')
    cam = S.Cam('Cam16', (0, 0, 0), (0, 0, 0), lens=21, fstop=2.8)
    face = nb + Vector((0, 0, 5.0))
    cam.path(f0, f1, (1.2, 2.6, 7.1), (1.0, 3.1, 6.9), tuple(face + Vector((-0.4, 1.4, -0.4))), tuple(face + Vector((-0.3, 1.2, -0.3))))
    return cam.bind(f0)


# ================================================================ Grandma's living room
def build_grandma():
    c = Ctx()
    c.set = sets.grandma_room()
    c.gm = cast.grandma()
    c.kr = monsters.krampus()
    c.chars = [c.gm, c.kr]
    c.snow = sets.snowfall('Snow', (0, 34, 10), (50, 24, 22), 1500)
    needle = look.flat('Needle', '#d8d2c4', metal=0.6, rough=0.3)
    for s, arm in ((1, c.gm.arm_l), (-1, c.gm.arm_r)):        # knitting needles in her hands, crossing
        r6.rbox(f'GmNeedle{s}', (0.07, 0.07, 1.9), (s * 0.5 - s * 0.55, -0.55, -2.25), (0, s * 52, 0), needle, 0.02, parent=arm)
    r6.ball('GmYarn', 0.42, (0, 0, 0), look.zones('Yarn_lap', '#b3262a', pattern=('knit', dict(c1='#000000', scale=14)), rough=0.95))
    look.area('KrampusRim', (-7.0, 40.0, 9.0), (-7.0, 31.0, 4.0), 9000, 9.0, '#9fb6ff')         # Krampus outside the window
    look.area('WindowSpill', (-5.0, 20.5, 6.5), (-7.0, 31.0, 4.5), 3200, 9.0, '#ffc890')
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.3)
    return c


def s17(c, f0, f1):
    """'And my grandma got Krampus.' - Grandma knitting in her rocker; behind her Krampus walks past the window."""
    S.show(c.chars, c.gm, c.kr)
    look.sky('#0b1220', '#3a5078', 0.25, ground='#1a2233')
    c.set.use('fire', 'lamp', 'fill', 'street', 'moon')
    look.exposure(1.3)
    (x, y, z), f = c.set.marks['rocker']
    S.sit(c.gm, (x, y + 0.1), 2.75, f, 0.96)
    S.knit(c.gm, f0, f1)
    S.idle(c.gm, f0, f1, base=dict(head=(10, 0, 0)), seed=17, amount=0.6)
    S.blinks(c.gm, f0, f1, 'smile', seed=17)
    bpy.data.objects['GmYarn'].location = tuple(Vector((x, y, 0)) + fwd(f) * 1.0 + Vector((0, 0, 2.9)))
    S.walk(c.kr, f0, f1, (-12.5, 31.0, 0.0), (-2.0, 31.0, 0.0), 90, step=10, swing=26)
    c.kr.face('grin')
    S.snow_fall(c.snow, f0, f1)
    cam = S.Cam('Cam17', (0, 0, 0), (0, 0, 0), lens=18, fstop=4.0)
    cam.path(f0, f1, (6.6, 2.4, 6.2), (6.2, 2.9, 6.1), (-1.6, 13.0, 4.8), (0.2, 13.0, 4.8), 'smooth')
    return cam.bind(f0)


# ================================================================ the town
def build_town():
    c = Ctx()
    c.set = sets.town()
    c.nb = cast.neighbor()
    c.gm = cast.grandma()
    c.om = cast.old_man()
    c.kr = monsters.krampus()
    c.chars = [c.nb, c.gm, c.om, c.kr]
    c.card = props.card('MaryCard', 'mary', (0, 0, -50), (0, 0, 0), scale=0.8)
    c.legs = cast.burglar_legs('Burglar', parent=c.kr.torso, loc=(-0.45, 0.95, 2.1), rot=(0, 18, 0))
    c.snow = sets.snowfall('Snow', (0, 0, -100), (60, 40, 26), 2600)
    plate = look.flat('CookiePlate', '#eef0f2', rough=0.3)                     # Grandma's plate of cookies
    c.plate = r6.cyl('GmPlate', 0.8, 0.06, (0.5, -0.9, -2.0), plate, 32, parent=c.gm.arm_l)
    ck = look.zones('Cookie', '#c98a4a', pattern=('dots', dict(c1='#4a2a18', scale=9, size=0.18)), rough=0.8)
    for i, (dx, dy) in enumerate(((-0.25, 0.1), (0.25, -0.1), (0.0, 0.3), (0.05, -0.3))):
        r6.cyl(f'GmCookie{i}', 0.28, 0.08, (0.5 + dx, -0.9 + dy, -1.93), ck, 18, parent=c.gm.arm_l)
    for i in range(7):                                         # a zebra crossing
        sets.B(f'Zebra{i}', -62.0, -58.0, -9.0 + i * 2.6, -7.8 + i * 2.6, 0.02, 0.05, look.flat('ZebraWhite', '#e9ecef', rough=0.7), 0.0)
    look.sky('#0b1220', '#3a5078', 1.0, ground='#1a2233')
    look.mist(30, 300)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.28, fog='#2c3d5e', fog_amount=0.55)
    return c


def town_base(c):
    c.card.location = (0, 0, -50)
    c.glow = bpy.data.objects[c.card['glow']]
    c.glow.data.energy = 0.0
    S.show(c.chars)
    hide_tree(c.legs[0], True)
    for o in [c.plate] + [bpy.data.objects[f'GmCookie{i}'] for i in range(4)]:
        o.hide_render = False
    c.set.use('moon', 'street')
    look.exposure(1.2)


def s15(c, f0, f1):
    """'My neighbor got Bloody Mary,' - the neighbour on his doorstep holding the card, low angle."""
    town_base(c)
    (x, y, z), _ = c.set.marks['doors_row']
    S.show(c.chars, c.nb)
    at = Vector((x, y - 1.6, 1.12))
    S.stand(c.nb, tuple(at), 0)
    c.nb.pose(arm_l=(72, -14), arm_r=(72, -14), head=(8, 0, 0))
    S.idle(c.nb, f0, f1, base=dict(head=(8, 0, 0)), seed=15, amount=0.6)
    S.blinks(c.nb, f0, f1, 'scared', seed=15)
    card_at = at + Vector((0, -1.95, 3.55))
    c.card.location = card_at
    c.card.rotation_euler = (m.radians(-8), 0, 0)
    S.key(c.glow.data, 'energy', f0, 30.0, 'linear')
    look.exposure(0.9)
    c.snow.location = (x + 2, y - 9, 8)
    S.snow_fall(c.snow, f0, f1)
    cam = S.Cam('Cam15', (0, 0, 0), (0, 0, 0), lens=26, fstop=3.2)
    cam.path(f0, f1, (x + 3.2, y - 12.4, 2.0), (x + 2.8, y - 11.4, 1.9), tuple(at + Vector((0, -0.8, 3.9))), tuple(at + Vector((0, -0.8, 4.0))))
    return cam.bind(f0)


def s18(c, f0, f1):
    """'He only takes bad people,' - Krampus marches down the street, a burglar's legs kicking out of his sack."""
    town_base(c)
    S.show(c.chars, c.kr)
    hide_tree(c.legs[0], False)
    bpy.data.objects['Krampus.SackTie'].hide_render = True
    p0, p1 = Vector((-96.0, -13.4, 0.45)), Vector((-90.5, -13.4, 0.45))
    S.walk(c.kr, f0, f1, tuple(p0), tuple(p1), 90, step=8, swing=28)
    c.kr.pose(arm_r=(150, 30))                                 # reaching back over the shoulder to hold the sack
    S.key(c.kr.parts['arm_r'], 'rotation_euler', f0, None)
    c.kr.face('grin')
    _, ll, lr = c.legs
    for i, f in enumerate(range(f0, f1 + 1, 4)):               # kicking
        s = 1 if i % 2 else -1
        S.key(ll, 'rotation_euler', f, (m.radians(25 * s), m.radians(-10), 0))
        S.key(lr, 'rotation_euler', f, (m.radians(-25 * s), m.radians(10), 0))
    c.snow.location = (-92, -6, 8)
    S.snow_fall(c.snow, f0, f1)
    look.area('KrKey', tuple(p1 + Vector((6.0, -6.0, 8.0))), tuple(p1 + Vector((-2.0, 0, 4.5))), 4500, 6.0, '#ffd2a0')
    look.area('KrRim', tuple(p0 + Vector((-4.0, 6.0, 7.0))), tuple(p1 + Vector((-2.0, 0, 5.0))), 6000, 6.0, '#9fb6ff')
    cam = S.Cam('Cam18', (0, 0, 0), (0, 0, 0), lens=24, fstop=3.2)
    cam.path(f0, f1, tuple(p0 + Vector((9.0, -6.5, 3.8))), tuple(p1 + Vector((7.5, -6.0, 3.8))),
             tuple(p0 + Vector((0, 0, 5.2))), tuple(p1 + Vector((0, 0, 5.2))), 'linear')
    return cam.bind(f0)


def s19(c, f0, f1):
    """'so now she's the nicest person in town.' - Grandma walks an old man across the street, cookies in her hand."""
    town_base(c)
    S.show(c.chars, c.gm, c.om)
    g0, g1 = Vector((-59.0, -9.5, 0.0)), Vector((-59.0, -2.5, 0.0))
    o_off = Vector((-1.9, 0, 0))
    S.walk(c.gm, f0, f1, tuple(g0), tuple(g1), 180, step=12, swing=18, arms=False)
    S.walk(c.om, f0, f1, tuple(g0 + o_off), tuple(g1 + o_off), 180, step=12, swing=14, arms=False)
    c.gm.pose(arm_l=(60, 8), arm_r=(30, 40))                   # plate out front, the other hand on his arm
    c.om.pose(arm_l=(20, -30), arm_r=(16, 6))
    for ch in (c.gm, c.om):
        for part in ('arm_l', 'arm_r'):
            S.key(ch.parts[part], 'rotation_euler', f0, None)
    c.gm.face('smile')
    c.om.face('happy')
    c.snow.location = (-59, -10, 8)
    S.snow_fall(c.snow, f0, f1)
    pts = []
    for i in range(4):                                         # an arc that travels with them
        t = i / 3
        mid = g0.lerp(g1, t) + Vector((-0.95, 0, 4.2))
        a = m.radians(-140 + 50 * t)
        pts.append((f0 + int((f1 - f0) * t), tuple(mid + Vector((9.5 * m.sin(a), -9.5 * m.cos(a), 0.8))), tuple(mid)))
    cam = S.Cam('Cam19', (0, 0, 0), (0, 0, 0), lens=26, fstop=3.2)
    cam.keys(pts, 'linear')
    return cam.bind(f0)


def s20(c, f0, f1):
    """'Out of pure fear.' - Grandma's frozen smile, one eye twitching; up on a roof behind her stands Krampus."""
    town_base(c)
    S.show(c.chars, c.gm, c.kr)
    bpy.context.view_layer.update()                            # world positions of the houses must be evaluated
    ridges = [o for o in bpy.data.objects if o.name.startswith('N') and o.name.endswith('.Roof.Ridge')]
    ridge = min(ridges, key=lambda o: abs(o.matrix_world.translation.x + 59.0))
    top = ridge.matrix_world.translation
    g = Vector((top.x + 7.0, 12.8, 0.45))                    # in front of the house Krampus stands on, clear of the lantern
    S.stand(c.gm, tuple(g), 0)
    c.gm.pose(arm_l=(6, 6), arm_r=(6, 6))
    for o in [c.plate] + [bpy.data.objects[f'GmCookie{i}'] for i in range(4)]:
        o.hide_render = True
    n = f1 - f0
    S.face(c.gm, f0, 'fake_smile')
    for k in (0.35, 0.52, 0.72):                               # the twitch
        f = f0 + int(n * k)
        S.face(c.gm, f, 'wink_r')
        S.face(c.gm, f + 2, 'fake_smile')
    body = bpy.data.objects[ridge.name.split('.')[0] + '.Body']        # stand at the front edge of the roof, over the street
    zs = [(body.matrix_world @ Vector(v)).z for v in body.bound_box]
    ys = [(body.matrix_world @ Vector(v)).y for v in body.bound_box]
    kr_at = Vector((top.x + 4.6, min(ys) - 0.9, max(zs) - 0.55))  # on the very edge of the eave, leaning out
    c.kr.at(tuple(kr_at), 0)
    c.kr.pose(torso=(16, 0, 0), head=(-10, 0, 0), arm_l=(30, 25), arm_r=(30, 25))
    look.spot('KrRoofKey', tuple(kr_at + Vector((3.0, -12.0, -10.0))), tuple(kr_at + Vector((0, 0, 5.0))), 14000, 14, 0.4, '#ffcf9a')
    look.spot('KrRoofRim', tuple(kr_at + Vector((-4.0, 9.0, 9.0))), tuple(kr_at + Vector((0, 0, 5.0))), 16000, 16, 0.4, '#9fb6ff')
    c.kr.face('grin')
    c.snow.location = (g.x, 6, 8)
    S.snow_fall(c.snow, f0, f1)
    face = g + Vector((0, 0, 4.4))
    cam = S.Cam('Cam20', (0, 0, 0), (0, 0, 0), lens=20, fstop=2.8)
    cam.path(f0, f1, (g.x + 0.8, 5.4, 2.0), (g.x + 0.5, 7.0, 2.5), tuple(face + Vector((0, 4, 5.6))), tuple(face + Vector((0, 3, 4.6))))
    return cam.bind(f0)


SETS = {
    'school': (build_school, {11: s11, 12: s12, 13: s13, 14: s14}),
    'bathroom': (build_bathroom, {16: s16}),
    'grandma': (build_grandma, {17: s17}),
    'town': (build_town, {15: s15, 18: s18, 19: s19, 20: s20}),
}
