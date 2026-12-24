"""part3.py - shots 21-28 (33.03-44.72 s), "But": Dad's card, the rule, the woods, the door, and the flashback of
the night Dad answered. Same contract as hook.py."""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S

F1, F2 = 1.0, 12.0


class Ctx:
    pass


def fwd(facing):
    return Vector((m.sin(m.radians(facing)), -m.cos(m.radians(facing)), 0))


def night_post():
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.32)


def flashback_post():
    """Six years ago: washed-out, cold, soft dark edges."""
    look.mist(400, 400)
    look.post(bloom=0.22, threshold=1.0, size=0.5, vignette=0.5, saturation=0.45, lift='#121a28', gain='#d6e2ff')


def ext_post():
    look.mist(25, 220)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.3, fog='#2c3d5e', fog_amount=0.6)


def lie(c, head_at, head_dir, mattress_z, scale):
    """Lay an R6 on its back on a bed: head_at = where the head rests, head_dir = 'y' (+y) or 'x' (+x)."""
    rz = 0 if head_dir == 'y' else -90
    c.root.rotation_euler = (m.radians(-90), 0, m.radians(rz))
    d = Vector((0, 1, 0)) if head_dir == 'y' else Vector((1, 0, 0))
    c.root.location = Vector(head_at) - d * (4.6 * scale) + Vector((0, 0, 0))
    c.root.location.z = mattress_z + 0.5 * scale
    c.pose(arm_l=(0, 4), arm_r=(0, 4), leg_l=(0, 0), leg_r=(0, 0), head=(0, 0, 0), torso=(0, 0, 0))


def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.kid = cast.little_leo()
    c.dad0 = cast.dad(name='DadNoCap', cap=False)
    c.dad = cast.dad()
    c.mom = cast.mom()
    c.sw = monsters.skinwalker()
    c.chars = [c.kid, c.dad0, c.dad, c.mom, c.sw]
    c.card = props.card('DadCard', 'skinwalker', (0, 0, -50), (90, 0, 0))
    c.glow = bpy.data.objects[c.card['glow']]
    stand = bpy.data.objects.new('CapStand', None)             # Dad's cap waiting on the nightstand
    r6.link(stand)
    stand.location = (16.3, 12.1, F2 + 2.6 - 1.2 * 0.86 * 0.9 + 0.05)
    stand.rotation_euler = (0, 0, m.radians(-70))
    stand.scale = (0.9, 0.9, 0.9)
    c.cap_stand = stand
    r6.red_cap(stand, 'NightstandCap', cast.RED_CAP)
    c.snow = sets.snowfall('Snow', (0, -40, -100), (50, 40, 26), 2400)
    return c


def base(c, cap_on_stand=False):
    c.card.location = (0, 0, -50)
    c.card.rotation_euler = (m.radians(90), 0, 0)
    c.glow.data.energy = 0.0
    S.show(c.chars)
    stack = [c.cap_stand]
    while stack:
        o = stack.pop()
        o.hide_render = not cap_on_stand
        stack += list(o.children)
    for k in ('front_door', 'leo_door', 'mom_door'):
        c.set.parts[k].rotation_euler.z = 0
    c.set.parts['clock'].show('2:59')
    look.sky('#0b1220', '#3a5078', 0.35, ground='#1a2233')
    bpy.context.scene.world.mist_settings.start = 400


# ---------------------------------------------------------------- 21-24
def s21(c, f0, f1):
    """'But my dad got the Skinwalker.' - the dark card flips on the hall floor: SKINWALKER. Snap zoom, shake."""
    base(c)
    c.set.use('moon', 'hall2_night', 'leo_blue')
    night_post()
    at = (-1.7, 8.6, F2 + 0.1)
    c.card.location = at
    c.card.rotation_euler = (m.radians(90), 0, m.radians(90))
    ff = f0 + 8
    S.card_flip(c.card, ff, at, 90, lift=0.9, frames=8)
    S.key(c.glow.data, 'energy', ff + 6, 0.0, 'linear')
    S.key(c.glow.data, 'energy', ff + 12, 65.0, 'soft_out')
    look.exposure(1.0)
    cam = S.Cam('Cam21', (0, 0, 0), (0, 0, 0), lens=20, fstop=2.2)
    cam.path(f0, f1, (-1.7, 4.4, F2 + 1.9), (-1.7, 4.9, F2 + 1.7), (-1.7, 8.4, F2 + 0.1), (-1.7, 8.5, F2 + 0.1))
    cam.lens(ff + 10, 20, 'out')
    cam.lens(ff + 14, 30, 'out')
    cam.shake(ff + 10, ff + 26, 0.07, 10)
    return cam.bind(f0)


def s22(c, f0, f1):
    """'Its rule:' - the rule on the card, close; quick tilt down to it."""
    base(c)
    c.set.use('moon', 'hall2_night', 'leo_blue')
    night_post()
    at = Vector((-1.7, 8.6, F2 + 0.12))
    c.card.location = at
    c.card.rotation_euler = (m.radians(90), m.radians(180), m.radians(90))
    S.key(c.glow.data, 'energy', f0, 65.0, 'linear')
    bpy.context.view_layer.update()
    name = c.card.matrix_world @ Vector((0, -0.03, -0.36))
    rule = c.card.matrix_world @ Vector((0, -0.03, -0.75))
    gold = next(n for n in bpy.data.materials['CardGold'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    S.key(gold.inputs['Emission Strength'], 'default_value', f0, 0.25, 'smooth')
    S.key(gold.inputs['Emission Strength'], 'default_value', f1, 2.2, 'smooth')
    look.exposure(1.0)
    up = (name - rule).normalized()
    cam = S.Cam('Cam22', (0, 0, 0), (0, 0, 0), lens=29, fstop=2.0)
    cam.path(f0, f1, tuple(name - up * 1.2 + Vector((0, 0, 1.9))), tuple(rule - up * 1.1 + Vector((0, 0, 1.7))), tuple(name), tuple(rule))
    return cam.bind(f0)


def s23(c, f0, f1):
    """'never answer when it calls you' - the dark pine woods; a tall shape stands between the trees. Slow push."""
    base(c)
    S.show(c.chars, c.sw)
    c.set.use('moon', 'moon_fill')
    ext_post()
    c.sw.at((-7.5, -64.0, 0.0), 175)
    S.key(c.sw.parts['head'], 'rotation_euler', f0, (m.radians(-6), 0, 0))
    S.key(c.sw.parts['head'], 'rotation_euler', f1, (m.radians(-4), 0, m.radians(-12)))      # it turns its head
    c.snow.location = (-3, -44, 8)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.1)
    cam = S.Cam('Cam23', (0, 0, 0), (0, 0, 0), lens=30, fstop=4.0)
    cam.path(f0, f1, (-2.0, -35.0, 5.2), (-2.6, -40.0, 5.4), (-6.5, -64.0, 7.0), (-6.8, -64.0, 7.2))
    return cam.bind(f0)


def s24(c, f0, f1):
    """'with the voice of someone you love.' - Leo's door at night, warm light under it breathing in and out."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2_door_gap')
    night_post()
    gap = c.set.lights['hall2_door_gap'][0]
    n = f1 - f0
    for i in range(5):
        S.key(gap.data, 'energy', f0 + int(n * i / 4), 140.0 if i % 2 else 380.0, 'smooth')
    look.exposure(1.25)
    cam = S.Cam('Cam24', (0, 0, 0), (0, 0, 0), lens=26, fstop=3.2)
    cam.path(f0, f1, (-12.2, 6.9, F2 + 2.4), (-12.2, 6.9, F2 + 2.4), (-6.3, 7.4, F2 + 2.2), (-6.3, 7.4, F2 + 2.2), 'linear')
    return cam.bind(f0)


# ---------------------------------------------------------------- 25-28: six years ago
def s25(c, f0, f1):
    """'Six years ago,' - little Leo asleep in his bed (flashback grade), drift."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_nightlight')
    flashback_post()
    S.show(c.chars, c.kid)
    lie(c.kid, (-14.6, 7.9, F2 + 3.7), 'y', F2 + 2.8, 0.74)            # head just in front of the pillow
    S.face(c.kid, f0, 'sleep')
    look.exposure(1.5)
    head = Vector((-14.6, 7.9, F2 + 3.2))
    cam = S.Cam('Cam25', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, f1, tuple(head + Vector((3.6, -4.2, 3.2))), tuple(head + Vector((3.0, -3.6, 2.8))), tuple(head), tuple(head + Vector((0, 0, 0.1))))
    return cam.bind(f0)


def _parents_in_bed(c, dad_face):
    S.show(c.chars, c.dad0, c.mom)
    lie(c.mom, (15.9, 5.4, F2 + 3.7), 'x', F2 + 2.8, 1.0)
    c.mom.face('sleep')
    S.sit(c.dad0, (14.9, 9.4), F2 + 3.25, -90, 1.06)
    c.dad0.face(dad_face)


def s26(c, f0, f1):
    """'it called him with my voice.' - Dad wakes up, eyes open, listening; his cap on the nightstand. Push-in."""
    base(c, cap_on_stand=True)
    c.set.use('moon', 'mom_blue')
    flashback_post()
    _parents_in_bed(c, 'listen')
    S.key(c.dad0.parts['head'], 'rotation_euler', f0, (0, 0, 0))
    S.key(c.dad0.parts['head'], 'rotation_euler', f0 + 18, (m.radians(4), 0, m.radians(-28)), 'soft_out')   # turns to the door
    S.blinks(c.dad0, f0, f1, 'listen', seed=26)
    look.exposure(1.5)
    face = Vector((14.9, 9.4, F2 + 3.25 - 1.5 * 1.06 + 4.6 * 1.06))
    cam = S.Cam('Cam26', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, f1, tuple(face + Vector((-6.0, -2.4, 0.8))), tuple(face + Vector((-4.0, -1.6, 0.5))), tuple(face), tuple(face))
    return cam.bind(f0)


def s27(c, f0, f1):
    """'He answered,' - Dad, red cap on, walks to the bedroom door. Follow."""
    base(c)
    c.set.use('moon', 'mom_blue', 'hall2_night')
    flashback_post()
    S.show(c.chars, c.dad, c.mom)
    lie(c.mom, (15.9, 5.4, F2 + 3.7), 'x', F2 + 2.8, 1.0)
    c.mom.face('sleep')
    c.set.parts['mom_door'].rotation_euler.z = m.radians(70)
    p0, p1 = Vector((12.6, 2.0, F2)), Vector((8.6, 2.4, F2))         # between the bed and the window wall
    S.walk(c.dad, f0, f1, tuple(p0), tuple(p1), -95, step=9, swing=24)
    c.dad.pose(arm_r=(165, -8))                                # pulling the cap down
    S.key(c.dad.parts['arm_r'], 'rotation_euler', f0, None)
    c.dad.pose(arm_r=(10, 6))
    S.key(c.dad.parts['arm_r'], 'rotation_euler', f0 + 12, None)
    S.face(c.dad, f0, 'listen')
    look.exposure(1.5)
    cam = S.Cam('Cam27', (0, 0, 0), (0, 0, 0), lens=19, fstop=3.2)
    cam.path(f0, f1, (16.6, 9.8, F2 + 7.8), (14.4, 9.4, F2 + 7.5),
             tuple(p0 + Vector((0, 0, 5.0))), tuple(p1 + Vector((-0.5, 0, 4.8))), 'linear')
    return cam.bind(f0)


def s28(c, f0, f1):
    """'and by morning, his bed was empty.' - morning light, Dad's side of the bed empty; pull out: Mom in the doorway."""
    base(c)
    c.set.use('mom_blue')
    flashback_post()
    look.sky('#9fb6d8', '#e8eef6', 0.7, ground='#4a4a52')
    morning = look.sun('Morning', (-0.35, 1.0, -0.42), 3.2, '#ffe6c4', 2.0)
    S.show(c.chars, c.mom)
    c.set.parts['mom_door'].rotation_euler.z = m.radians(-85)            # opened out into the hall
    S.stand(c.mom, (6.5, 2.7, F2), 90)                         # Mom in the doorway
    c.mom.pose(arm_l=(22, 6), arm_r=(60, -20), head=(4, 0, 0))
    S.face(c.mom, f0, 'worried')
    S.face(c.mom, f0 + int((f1 - f0) * 0.6), 'sad')
    look.exposure(0.6)
    pillow = Vector((15.6, 9.4, F2 + 3.4))
    cam = S.Cam('Cam28', (0, 0, 0), (0, 0, 0), lens=30, fstop=4.0)
    cam.path(f0, f1, tuple(pillow + Vector((-2.6, -1.0, 1.4))), (16.6, 12.4, F2 + 6.6), tuple(pillow), (6.6, 2.7, F2 + 4.6), 'smooth')
    c.extra = morning
    return cam.bind(f0)


SETS = {
    'house': (build_house, {21: s21, 22: s22, 23: s23, 24: s24, 25: s25, 26: s26, 27: s27, 28: s28}),
}
