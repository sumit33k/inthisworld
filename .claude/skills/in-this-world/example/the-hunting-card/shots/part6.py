"""part6.py - shots 67-70 (107.49-115.57 s), "Twist": Leo understands; every monster was once a person (three snap
cuts in three sets: Krampus' wedding ring, SCP-173's faded name tag, a hair clip on a covered mirror); Dad opening
the door that night; the long finger knocking on the doorframe. Shot 68 is split: '68a'/'68b'/'68c' each render a
third of its frames in their own set (fn returns (cam, sub_f0, sub_f1))."""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S

F1, F2 = 1.0, 12.0
FDX = -1.7


class Ctx:
    pass


def thirds(f0, f1, i):
    n = f1 - f0 + 1
    a = f0 + (n * i) // 3
    b = f0 + (n * (i + 1)) // 3 - 1
    return a, b


def gold():
    return look.flat('RingGold', '#e6b84a', rough=0.2, metal=1.0, emit='#ffcf6a', emit_strength=0.3)


# ================================================================ house: 67, 69, 70
def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.leo = cast.leo()
    c.dad = cast.dad()
    c.sw = monsters.skinwalker()
    c.chars = [c.leo, c.dad, c.sw]
    c.snow = sets.snowfall('Snow', (0, -20, 10), (40, 30, 20), 1800)
    return c


def base(c, inside=False):
    S.show(c.chars)
    c.set.parts['front_door'].rotation_euler = (0, 0, 0)
    look.sky('#0b1220', '#3a5078', 0.35 if inside else 1.0, ground='#1a2233')


def s67(c, f0, f1):
    """'Suddenly, I understand what Grandma meant.' - Leo in the open doorway, moonlight on his face. Push."""
    base(c)
    c.set.use('moon', 'moon_fill', 'porch')
    look.mist(30, 260)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.36, fog='#2c3d5e', fog_amount=0.4)
    c.set.parts['front_door'].rotation_euler.z = m.radians(105)
    S.show(c.chars, c.leo)
    S.stand(c.leo, (FDX, 0.6, F1), 0)
    S.face(c.leo, f0, 'shocked')
    S.face(c.leo, f0 + int((f1 - f0) * 0.55), 'sad')
    S.idle(c.leo, f0, f1, seed=67, amount=0.5)
    c.snow.location = (FDX, -5, 6)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.2)
    face = Vector((FDX, 0.6, F1 + 4.6))
    cam = S.Cam('Cam67', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.2)
    cam.path(f0, f1, tuple(face + Vector((0.4, -6.4, 0.2))), tuple(face + Vector((0.2, -3.6, 0.1))), tuple(face), tuple(face))
    return cam.bind(f0)


def s69(c, f0, f1):
    """'Dad answered,' - flashback: Dad, red cap on, opens the front door into the night."""
    base(c, inside=True)
    c.set.use('moon', 'moon_fill', 'hall1')
    look.mist(400, 400)
    look.post(bloom=0.22, threshold=1.0, size=0.5, vignette=0.5, saturation=0.45, lift='#121a28', gain='#d6e2ff')
    S.show(c.chars, c.dad)
    S.stand(c.dad, (FDX + 1.0, 2.0, F1), 0)
    c.dad.pose(arm_r=(60, 10))
    leaf = c.set.parts['front_door']
    S.key(leaf, 'rotation_euler', f0 + 4, (0, 0, 0), 'smooth')
    S.key(leaf, 'rotation_euler', f1, (0, 0, m.radians(75)), 'smooth')
    c.dad.face('listen')
    look.exposure(1.4)
    cam = S.Cam('Cam69', (0, 0, 0), (0, 0, 0), lens=22, fstop=3.2)
    cam.path(f0, f1, (FDX + 1.2, 8.6, F1 + 5.4), (FDX + 1.0, 7.8, F1 + 5.2), (FDX, 0.2, F1 + 4.2), (FDX, 0.2, F1 + 4.0))
    return cam.bind(f0)


def s70(c, f0, f1):
    """'and now he's the one knocking.' - its long finger knocks on the doorframe, three times. Close."""
    base(c)
    c.set.use('moon', 'moon_fill', 'porch')
    look.mist(30, 260)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.36, fog='#2c3d5e', fog_amount=0.4)
    S.show(c.chars, c.sw)
    jamb = Vector((FDX + 2.55, -0.25, F1 + 6.0))                # the outside face of the door frame
    c.sw.at((FDX + 6.0, -6.0, 0.0), 30)
    pose = dict(torso=(14, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), arm_l=(-95, 20, 0), fore_l=(-10, 0, 0),
                arm_r=(-20, -6, 0), fore_r=(-12, 0, 0))
    c.sw.pose(**pose)
    bpy.context.view_layer.update()
    t = c.sw.parts['hand_l'].matrix_world @ Vector((0, 0, -1.2))
    c.sw.root.location = Vector(c.sw.root.location) + (jamb - t)
    hand = c.sw.parts['hand_l']
    for f in (f0 + 6, f0 + 16, f0 + 26):
        S.key(hand, 'rotation_euler', f - 2, (0, 0, 0), 'linear')
        S.key(hand, 'rotation_euler', f, (m.radians(-24), 0, 0), 'linear')
        S.key(hand, 'rotation_euler', f + 3, (0, 0, 0), 'linear')
    look.spot('FingerKey70', tuple(jamb + Vector((-2.5, -4.0, 2.5))), tuple(jamb), 2500, 14, 0.5, '#c8d8ff')
    look.exposure(1.2)
    cam = S.Cam('Cam70', (0, 0, 0), (0, 0, 0), lens=45, fstop=2.4)
    cam.path(f0, f1, tuple(jamb + Vector((-1.2, -2.4, 0.3))), tuple(jamb + Vector((-1.0, -2.0, 0.25))), tuple(jamb), tuple(jamb))
    return cam.bind(f0)


# ================================================================ 68: every monster was once a person
def build_town():
    c = Ctx()
    c.set = sets.town()
    c.kr = monsters.krampus()
    look.sky('#0b1220', '#3a5078', 1.0, ground='#1a2233')
    look.mist(30, 300)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.36, fog='#2c3d5e', fog_amount=0.5)
    c.set.use('moon', 'street')
    r6.torus('KrRing', 0.56, 0.08, (-0.5, 0, -1.82), gold(), rot=(0, 0, 0), parent=c.kr.arm_r)    # a wedding ring
    return c


def s68a(c, f0, f1):
    """Krampus wears a wedding ring."""
    a, b = thirds(f0, f1, 0)
    kr = Vector((-80.0, -13.2, 0.45))
    c.kr.at(tuple(kr), 0)
    c.kr.pose(arm_r=(80, -20))
    c.kr.face('grin')
    bpy.context.view_layer.update()
    ring = bpy.data.objects['KrRing'].matrix_world.translation.copy()
    look.spot('RingKey', tuple(ring + Vector((1.5, -3.0, 2.0))), tuple(ring), 3000, 14, 0.5, '#ffe2b0')
    look.exposure(1.2)
    cam = S.Cam('Cam68a', (0, 0, 0), (0, 0, 0), lens=40, fstop=2.4)        # his furry hand with the ring
    cam.path(a, b, tuple(ring + Vector((2.2, -7.4, 1.2))), tuple(ring + Vector((1.8, -6.2, 1.0))), tuple(ring + Vector((0, 0, 0.3))), tuple(ring + Vector((0, 0, 0.3))))
    cam.bind(a)
    return cam, a, b


def build_school():
    c = Ctx()
    c.set = sets.school()
    c.s173 = monsters.scp173()
    look.sky('#6fa2e8', '#d8ecff', 1.2, ground='#9aa4ae')
    look.mist(400, 400)
    look.post(bloom=0.25, threshold=1.0, size=0.5, vignette=0.3)
    c.set.use('lights', 'sun')
    tag = props.root('NameTag', (0, -0.52, 1.35), 0, c.s173.torso)               # a faded "HELLO my name is" sticker
    props.P(tag, 'Card', (0.95, 0.03, 0.62), (0, 0, 0), look.flat('TagPaper', '#d9d4c4', rough=0.9), 0.02, 1)
    props.P(tag, 'Band', (0.95, 0.035, 0.2), (0, 0, 0.21), look.flat('TagRed', '#a8574f', rough=0.9), 0.0, 1)
    props.text(tag, 'Hello', 'HELLO', 0.1, (0, -0.02, 0.21), look.flat('TagWhite', '#ece6da'), kind='black', extrude=0.002)
    props.text(tag, 'Name', 'Daniel', 0.17, (0, -0.02, -0.07), look.flat('TagInk', '#5a6070', rough=0.9), kind='bold', extrude=0.002)
    return c


def s68b(c, f0, f1):
    """SCP-173 has a faded name tag."""
    a, b = thirds(f0, f1, 1)
    c.s173.at((0.0, 40.0, 0.0), 0)
    look.exposure(0.0)
    bpy.context.view_layer.update()
    tag = bpy.data.objects['NameTag'].matrix_world.translation.copy()
    cam = S.Cam('Cam68b', (0, 0, 0), (0, 0, 0), lens=45, fstop=2.0)
    cam.path(a, b, tuple(tag + Vector((0.5, -3.4, 0.2))), tuple(tag + Vector((0.4, -2.8, 0.15))), tuple(tag), tuple(tag))
    cam.bind(a)
    return cam, a, b


def build_bathroom():
    c = Ctx()
    c.set = sets.bathroom()
    look.world('#2a2f36', 0.4)
    look.mist(400, 400)
    look.post(bloom=0.25, threshold=1.0, size=0.5, vignette=0.36)
    c.set.use('hall', 'bath')
    clip = props.root('HairClip', (-14.36, 4.0, 7.25), 90)      # a pink butterfly hair clip on the sheet
    pink = look.flat('ClipPink', '#e56a9a', rough=0.35, spec=0.6)
    for s in (-1, 1):
        r6.ball(f'HairClip.Wing{s}', 0.17, (s * 0.15, -0.02, 0.02), pink, (1.0, 0.35, 1.25), (0, s * 25, 0), parent=clip, seg=14)
    props.P(clip, 'Bar', (0.08, 0.05, 0.3), (0, -0.04, 0), look.flat('ClipGold', '#e6b84a', rough=0.3, metal=1.0), 0.02)
    return c


def s68c(c, f0, f1):
    """A hair clip on a covered mirror."""
    a, b = thirds(f0, f1, 2)
    look.exposure(-0.1)
    bpy.context.view_layer.update()
    clip = bpy.data.objects['HairClip'].matrix_world.translation.copy()
    cam = S.Cam('Cam68c', (0, 0, 0), (0, 0, 0), lens=45, fstop=2.0)
    cam.path(a, b, tuple(clip + Vector((3.2, -0.6, 0.3))), tuple(clip + Vector((2.6, -0.5, 0.25))), tuple(clip), tuple(clip))
    cam.bind(a)
    return cam, a, b


SETS = {
    'house': (build_house, {67: s67, 69: s69, 70: s70}),
    'town': (build_town, {'68a': s68a}),
    'school': (build_school, {'68b': s68b}),
    'bathroom': (build_bathroom, {'68c': s68c}),
}
