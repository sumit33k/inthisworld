"""hook.py - shots 1-10 of "The Hunting Card" (0.0-16.0 s): the world, the card, Leo, Dad's photo, the rule.

Each shot is a function (ctx, f0, f1) -> Cam. ctx holds the set, the cast and props of the Blender run
(built by build_<set>()). Shots only use frames f0..f1 of the global voice timeline.
"""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, sets
from lib import shot as S

F1, F2 = 1.0, 12.0


class Ctx:
    pass


# ================================================================ house
def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.leo = cast.leo()
    c.chars = [c.leo]
    c.card = props.card('HeroCard', 'skinwalker', (0, 0, -50), (90, 0, 0))
    c.glow = bpy.data.objects[c.card['glow']]
    eye_m = look.emit('GapEyes', '#e8f4ff', 10.0)
    c.eyes = [S.r6.ball(f'GapEye{i}', 0.12, (-5.75, 7.4 + s * 0.3, F2 + 0.16), eye_m, (0.6, 1, 0.75)) for i, s in enumerate((-1, 1))]
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.32)
    return c


def house_base(c):
    """Night state shared by the house shots: doors shut, clock 2:59, card hidden, eyes hidden."""
    c.card.parent = None                                      # first free the card (a shot may have put it in hands),
    c.card.rotation_mode = 'XYZ'                              # then hide the people - not the other way round
    c.card.scale = (1, 1, 1)
    c.card.location = (0, 0, -50)
    stack = [c.card]
    while stack:
        o = stack.pop()
        o.hide_render = o.hide_viewport = False
        stack += list(o.children)
    S.show(c.chars)
    c.set.parts['front_door'].rotation_euler.z = 0
    c.set.parts['leo_door'].rotation_euler.z = 0
    c.set.parts['clock'].show('2:59')
    c.glow.data.energy = 0.0
    for e in c.eyes:
        e.hide_render = True
    look.sky('#0b1220', '#3a5078', 0.35, ground='#1a2233')
    bpy.context.scene.world.mist_settings.start = 400


def s02(c, f0, f1):
    """'on your thirteenth birthday,' - the cake with 13 candles, Leo leans in and blows."""
    house_base(c)
    c.set.use('moon', 'dining', 'cake')
    S.show(c.chars, c.leo)
    S.stand(c.leo, (-11.8, 4.9, F1), 180)
    fb = f0 + int((f1 - f0) * 0.55)                           # the blow
    S.pose_key(c.leo, f0, torso=(4, 0, 0), head=(-4, 0, 0), arm_l=(30, 10), arm_r=(30, 10))
    S.pose_key(c.leo, fb - 6, torso=(12, 0, 0), head=(4, 0, 0), arm_l=(36, 10), arm_r=(36, 10))
    S.pose_key(c.leo, f1, torso=(13, 0, 0), head=(5, 0, 0), arm_l=(36, 10), arm_r=(36, 10))
    S.face(c.leo, f0, 'happy')
    S.face(c.leo, fb - 5, 'whisper')
    cake = bpy.data.objects['Cake']
    for name in cake['flames'].split(','):                    # flames lean away and go out
        fl = bpy.data.objects[name]
        S.key(fl, 'scale', f0, (1, 1, 2.0))
        S.key(fl, 'rotation_euler', f0, (0, 0, 0))
        S.key(fl, 'scale', fb, (1, 1, 2.0), 'in')
        S.key(fl, 'rotation_euler', fb, (0, 0, 0), 'in')
        S.key(fl, 'rotation_euler', fb + 4, (m.radians(-40), 0, 0), 'in')
        S.key(fl, 'scale', fb + 7, (0, 0, 0), 'hold')
    glow = bpy.data.objects['Cake.Glow']
    S.key(glow.data, 'energy', fb, 420.0, 'in')
    S.key(glow.data, 'energy', fb + 7, 40.0, 'linear')
    look.exposure(1.2)
    cam = S.Cam('Cam02', (0, 0, 0), (0, 0, 0), lens=40, fstop=2.8)
    cam.path(f0, f1, (-12.3, 11.6, F1 + 6.1), (-12.0, 10.9, F1 + 5.95), (-11.8, 6.2, F1 + 4.75), (-11.8, 5.9, F1 + 4.85))
    return cam.bind(f0)


def s03(c, f0, f1):
    """'you find out which monster' - the black card slides under Leo's door, floor level, the camera tracks it."""
    house_base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2', 'hall2_door_gap')
    a, b = (-5.0, 7.4, F2 + 0.05), (-8.6, 7.4, F2 + 0.05)
    S.card_slide(c.card, f0 + 2, f1 - 2, a, b, 90, 104)
    look.exposure(1.3)
    cam = S.Cam('Cam03', (0, 0, 0), (0, 0, 0), lens=24, fstop=2.2)
    cam.path(f0, f1, (-9.0, 10.1, F2 + 0.5), (-9.4, 9.7, F2 + 0.5), (-6.2, 7.4, F2 + 0.2), (-8.4, 7.4, F2 + 0.1), 'soft_out')
    return cam.bind(f0)


def s04(c, f0, f1):
    """'will hunt you forever.' - the card flips, red glow, pale eyes in the gap under the door, snap zoom."""
    house_base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2_door_gap')
    at = (-8.6, 7.4, F2 + 0.05)
    c.card.location = at
    c.card.rotation_euler = (m.radians(90), 0, m.radians(104))
    ff = f0 + 3
    S.card_flip(c.card, ff, at, 104, lift=0.8, frames=8)
    S.key(c.glow.data, 'energy', ff + 6, 0.0, 'linear')
    S.key(c.glow.data, 'energy', ff + 12, 90.0, 'soft_out')
    for e in c.eyes:                                          # something is standing right outside
        e.hide_render = False
        S.key(e, 'scale', f0, (0, 0, 0), 'hold')
        S.key(e, 'scale', ff + 12, (0, 0, 0), 'soft_out')
        S.key(e, 'scale', ff + 15, (1, 1, 1), 'soft_out')
    look.exposure(1.2)
    cam = S.Cam('Cam04', (0, 0, 0), (0, 0, 0), lens=17, fstop=2.4)
    cam.path(f0, f1, (-11.6, 7.4, F2 + 1.05), (-11.4, 7.4, F2 + 1.0), (-7.4, 7.4, F2 + 0.15), (-7.2, 7.4, F2 + 0.15))
    cam.lens(ff + 10, 17, 'out')
    cam.lens(ff + 14, 26, 'out')
    cam.shake(ff + 10, ff + 22, 0.05, 9)
    return cam.bind(f0)


def _leo_on_bed(c, face):
    S.show(c.chars, c.leo)
    S.sit(c.leo, (-12.8, 5.4), F2 + 3.25, 70)
    c.leo.face(face)


def s05(c, f0, f1):
    """'My name is Leo,' - Leo on his bed, worried, push-in (the name label comes in the edit)."""
    house_base(c)
    c.set.use('moon', 'leo_lamp', 'leo_nightlight', 'leo_clock', 'leo_blue', 'hall2_door_gap')
    _leo_on_bed(c, 'worried')
    S.idle(c.leo, f0, f1, seed=5)
    S.blinks(c.leo, f0, f1, 'worried', seed=5)
    look.exposure(1.6)
    face = Vector((-12.8, 5.4, F2 + 6.3))
    cam = S.Cam('Cam05', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.4)
    cam.path(f0, f1, (-7.6, 2.0, F2 + 6.9), (-8.9, 3.0, F2 + 6.7), tuple(face + Vector((0, 0, -0.3))), tuple(face + Vector((0, 0, -0.1))))
    return cam.bind(f0)


def s06(c, f0, f1):
    """'and yesterday, I got the one' - over his shoulder: the Skinwalker card in his hands."""
    house_base(c)
    c.set.use('moon', 'leo_lamp', 'leo_nightlight', 'leo_clock', 'leo_blue')
    _leo_on_bed(c, 'scared')
    c.leo.pose(arm_l=(58, -16), arm_r=(58, -16), head=(24, 0, 0))
    fwd = Vector((m.sin(m.radians(70)), -m.cos(m.radians(70)), 0))
    right = Vector((-m.cos(m.radians(70)), -m.sin(m.radians(70)), 0))    # the character's right-hand side
    head = Vector((-12.8, 5.4, F2 + 6.3))
    cpos = Vector((-12.8, 5.4, F2 + 4.3)) + fwd * 1.75                # between his hands, in front of his chest
    c.card.scale = (0.8, 0.8, 0.8)
    c.card.location = cpos
    c.card.rotation_mode = 'QUATERNION'                        # its face turned up to his eyes
    c.card.rotation_quaternion = (head - cpos).to_track_quat('-Y', 'Z')
    S.key(c.glow.data, 'energy', f0, 25.0, 'linear')
    S.key(c.glow.data, 'energy', f1, 45.0, 'linear')
    S.idle(c.leo, f0, f1, base=dict(head=(24, 0, 0)), seed=6, amount=0.6)
    S.blinks(c.leo, f0, f1, 'scared', seed=6)
    look.exposure(1.5)
    p0 = head - fwd * 2.4 + right * 2.5 + Vector((0, 0, 2.3))     # high over his right shoulder, looking down
    p1 = head - fwd * 2.1 + right * 2.2 + Vector((0, 0, 2.0))
    cam = S.Cam('Cam06', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.0)
    cam.path(f0, f1, tuple(p0), tuple(p1), tuple(cpos), tuple(cpos + Vector((0, 0, 0.05))))
    return cam.bind(f0)


def s07(c, f0, f1):
    """'that took my dad.' - the photo on the desk: Dad in his red cap with little Leo; push in on the cap."""
    house_base(c)
    c.set.use('moon', 'leo_lamp', 'leo_blue')
    ph = c.set.parts['dad_photo']
    bpy.context.view_layer.update()
    center = ph.matrix_world @ Vector((0, 0, 1.4 / 2 + 0.05))
    out = Vector((m.sin(m.radians(-100)), -m.cos(m.radians(-100)), 0))
    cap = ph.matrix_world @ Vector((-0.18, 0, 1.4 / 2 + 0.05 + 0.33))     # the cap sits upper left in the print
    look.exposure(1.5)
    cam = S.Cam('Cam07', (0, 0, 0), (0, 0, 0), lens=50, fstop=2.8)
    cam.path(f0, f1, tuple(center + out * 4.2 + Vector((0, 0, 0.5))), tuple(cap + out * 1.7 + Vector((0, 0, 0.1))),
             tuple(center), tuple(cap), 'smooth')
    return cam.bind(f0)


def s09(c, f0, f1):
    """'Every monster has one rule.' - the card on the floor, close; the camera tilts down to RULE:, which glows."""
    house_base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'leo_nightlight')
    at = Vector((-8.6, 7.4, F2 + 0.07))
    c.card.location = at
    c.card.rotation_euler = (m.radians(90), m.radians(180), m.radians(104))
    S.key(c.glow.data, 'energy', f0, 60.0, 'linear')
    bpy.context.view_layer.update()
    art = c.card.matrix_world @ Vector((0, -0.03, 0.42))
    rule = c.card.matrix_world @ Vector((0, -0.03, -0.62))
    gold = bpy.data.materials['CardGold'].node_tree
    white = bpy.data.materials['CardWhite'].node_tree
    for nt, lo, hi in ((gold, 0.25, 2.4), (white, 0.25, 1.4)):
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        S.key(b.inputs['Emission Strength'], 'default_value', f0 + 8, lo, 'smooth')
        S.key(b.inputs['Emission Strength'], 'default_value', f1 - 4, hi, 'smooth')
    look.exposure(1.3)
    cam = S.Cam('Cam09', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.0)
    up = Vector((0, 0, 1))
    text_up = (art - rule).normalized()                       # stand at the bottom edge of the card so the text reads
    cam.path(f0, f1, tuple(art - text_up * 1.5 + up * 2.6), tuple(rule - text_up * 1.4 + up * 2.2), tuple(art), tuple(rule))
    return cam.bind(f0)


# ================================================================ town
def build_town():
    c = Ctx()
    c.set = sets.town()
    c.mia = cast.mia()
    c.sw = monsters.skinwalker()
    c.chars = [c.mia, c.sw]
    c.cards = [props.card(f'TownCard{i}', 'skinwalker', (0, 0, -50), (90, 0, 0), scale=1.35) for i in range(3)]
    c.snow = sets.snowfall('Snow', (0, 0, -100), (60, 40, 26), 2600)
    look.sky('#0b1220', '#3a5078', 1.0, ground='#1a2233')
    look.mist(30, 300)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.28, fog='#2c3d5e', fog_amount=0.55)
    return c


def town_base(c):
    S.show(c.chars)
    for cd in c.cards:
        cd.location = (0, 0, -50)
    c.set.use('moon', 'street')


def s01(c, f0, f1):
    """'In this world,' - the snowy town at night, warm windows; slow push-in."""
    town_base(c)
    c.snow.location = (-118, 0, 16)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.2)
    cam = S.Cam('Cam01', (0, 0, 0), (0, 0, 0), lens=20)
    cam.path(f0, f1, (-152, -3.0, 20.0), (-143, -2.6, 18.6), (-60, 6, 9.0), (-60, 6, 8.4), 'linear')
    return cam.bind(f0)


def s08(c, f0, f1):
    """'You see, it comes on a black card under your door.' - three doors in a row, a card slides under each."""
    town_base(c)
    (x, y, z), _ = c.set.marks['doors_row']
    doors = [x - 12, x, x + 12]
    n = f1 - f0
    for i, (cd, dx) in enumerate(zip(c.cards, doors)):
        a = f0 + 4 + int(i * n * 0.27)
        S.card_slide(cd, a, a + 22, (dx + 1.0, y - 2.9, 1.2), (dx, y + 1.2, 1.2), 165, 180)
        gl = bpy.data.objects[cd['glow']]                      # a faint red glow while it slides: magic, and it reads
        S.key(gl.data, 'energy', a - 1, 0.0, 'linear')
        S.key(gl.data, 'energy', a + 3, 22.0, 'linear')
        S.key(gl.data, 'energy', a + 22, 0.0, 'linear')
    c.snow.location = (x - 14, y - 12, 8)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(0.8)
    cam = S.Cam('Cam08', (0, 0, 0), (0, 0, 0), lens=24, fstop=4.0)    # low, close, down the row of doors
    cam.path(f0, f1, (x - 21, y - 5.6, 2.7), (x - 16, y - 5.2, 2.6), (x - 5, y - 0.4, 1.2), (x + 4, y - 0.4, 1.2), 'linear')
    return cam.bind(f0)


def s10(c, f0, f1):
    """'Follow it, and it can never touch you.' - a branch claw reaches for calm Mia and stops at an invisible wall."""
    town_base(c)
    mia_at = Vector((-100.0, 13.6, 0.45))
    S.show(c.chars, c.mia, c.sw)
    S.stand(c.mia, tuple(mia_at), 0)
    c.mia.face('neutral')
    S.idle(c.mia, f0, f1, seed=10, amount=0.7)
    face_z = mia_at.z + 4.6 * 0.98                              # Mia's face height
    wall_x = mia_at.x + 1.5                                      # the invisible wall, a hand's width before her face
    sw_at = mia_at + Vector((8.0, 0.6, 0))
    c.sw.at(tuple(sw_at), -90)
    rest = dict(torso=(14, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), arm_l=(-20, 6, 0), fore_l=(-12, 0, 0))
    reach = dict(torso=(26, 0, 0), neck=(10, 0, 0), head=(4, 0, 0), arm_l=(-70, 4, 0), fore_l=(-6, 0, 0))

    def tip_of(p):                                              # claw tip for a pose, before any keyframes exist
        c.sw.pose(**p)
        bpy.context.view_layer.update()
        return c.sw.parts['hand_l'].matrix_world @ Vector((0, 0, -1.2))
    best = min((abs(tip_of(dict(reach, arm_l=(a, 4, 0))).z - face_z), a) for a in range(-50, -100, -4))[1]
    reach['arm_l'] = (best, 4, 0)                              # the reach that ends at her face height ...
    tip = tip_of(reach)
    c.sw.at(tuple(sw_at + Vector((wall_x - tip.x, 0, 0))), -90)    # ... and stops exactly at the wall
    tip = tip_of(reach)
    hit = Vector((wall_x, tip.y, tip.z))
    fh = f0 + 16                                               # the claw hits the wall
    for f, p in ((f0, rest), (fh, reach), (fh + 3, dict(reach, arm_l=(best + 4, 4, 0))), (f1, dict(reach, arm_l=(best + 2, 4, 0)))):
        c.sw.pose(**p)
        for part in p:
            S.key(c.sw.parts[part], 'rotation_euler', f, None, 'soft_out' if f == f0 else 'smooth')
    S.sparks('Sparks10', tuple(hit), fh, n=30, normal=(1, -0.2, 0.3), seed=3)
    S.barrier('Wall10', tuple(hit), (1, 0, 0), fh, radius=2.6)
    flash = look.point('Flash10', tuple(hit + Vector((0.4, -0.8, 0))), 0.0, '#9fdcff', 0.4)
    S.key(flash.data, 'energy', fh - 1, 0.0, 'linear')
    S.key(flash.data, 'energy', fh + 1, 900.0, 'soft_out')
    S.key(flash.data, 'energy', fh + 12, 0.0, 'linear')
    S.face(c.mia, fh + 6, 'smile')
    c.snow.location = tuple(mia_at + Vector((2, -6, 6)))
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.25)
    center = mia_at + Vector((1.6, 0, 4.0))
    cam = S.Cam('Cam10', (0, 0, 0), (0, 0, 0), lens=26, fstop=2.8)
    cam.keys(S.orbit_points(tuple(center), 10.5, 0.8, -32, 18, f0, f1, 4), 'linear')
    cam.shake(fh, fh + 10, 0.08, 10)
    return cam.bind(f0)


SETS = {
    'house': (build_house, {2: s02, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 9: s09}),
    'town': (build_town, {1: s01, 8: s08, 10: s10}),
}
