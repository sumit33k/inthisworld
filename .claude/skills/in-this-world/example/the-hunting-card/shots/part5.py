"""part5.py - shots 47-66 (78.10-107.49 s), "Escalation": the knocking moves to the window, the shape on the porch
roof, scratches, the lights die, the voice under the bed, the run, the open door, the creature in the moonlight,
its legs, arms, skull, the red cap, the photo, the flashback. Shots 59-60 are one held, symmetric push.
Same contract as hook.py."""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S

F1, F2 = 1.0, 12.0
FDX = -1.7                                                     # front door x
EDGE = Vector((FDX, -50.0, 0.0))                               # where it stands, at the woods' edge
LEO_HEAD = Vector((-14.6, 7.7, F2 + 3.3))


class Ctx:
    pass


def fwd(facing):
    return Vector((m.sin(m.radians(facing)), -m.cos(m.radians(facing)), 0))


def night_post(vig=0.34):
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=vig)


def ext_post(amount=0.5):
    look.mist(30, 260)
    look.post(bloom=0.35, threshold=0.85, size=0.65, vignette=0.32, fog='#2c3d5e', fog_amount=amount)


def flashback_post():
    look.mist(400, 400)
    look.post(bloom=0.22, threshold=1.0, size=0.5, vignette=0.5, saturation=0.45, lift='#121a28', gain='#d6e2ff')


def lie(c, head_at, mattress_z, scale=1.0):
    c.root.rotation_euler = (m.radians(-90), 0, 0)
    c.root.location = Vector(head_at) - Vector((0, 4.6 * scale, 0))
    c.root.location.z = mattress_z + 0.5 * scale
    c.pose(arm_l=(0, 4), arm_r=(0, 4), leg_l=(0, 0), leg_r=(0, 0), head=(0, 0, 0), torso=(0, 0, 0))


def hide_tree(o, hidden=True):
    stack = [o]
    while stack:
        x = stack.pop()
        x.hide_render = x.hide_viewport = hidden
        stack += list(x.children)


def temp(c, o):
    c.temp.append(o.name)
    return o


def tip(rig, hand='hand_l', length=1.2):
    bpy.context.view_layer.update()
    return rig.parts[hand].matrix_world @ Vector((0, 0, -length))


def reach_to(rig, pose, target, hand='hand_l'):
    """Pose the rig, then slide its root so the fingertips land exactly on target."""
    rig.pose(**pose)
    t = tip(rig, hand)
    rig.root.location = Vector(rig.root.location) + (Vector(target) - t)
    bpy.context.view_layer.update()


SW_REST = dict(torso=(14, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), arm_l=(-20, 6, 0), arm_r=(-20, -6, 0),
               fore_l=(-12, 0, 0), fore_r=(-12, 0, 0), leg_l=(-4, 0, 0), leg_r=(-4, 0, 0), shin_l=(6, 0, 0), shin_r=(6, 0, 0))


# ================================================================ build
def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.leo = cast.leo()
    c.sw = monsters.skinwalker()
    c.dad = cast.dad()
    c.chars = [c.leo, c.sw, c.dad]
    blanket = bpy.data.materials['LeoBed.Blanket']
    c.duvet = sets.B('Duvet', -17.0, -12.2, 2.4, 7.0, F2 + 3.0, F2 + 4.15, blanket, 0.32, 4)
    eye_m = look.emit('BedEyes', '#e8f4ff', 5.0)              # two pale eyes in the dark under the bed
    c.bed_eyes = [r6.ball(f'BedEye{i}', 0.11, (-14.1, 4.6 + s * 0.3, F2 + 0.6), eye_m, (0.5, 0.75, 0.42)) for i, s in enumerate((-1, 1))]
    crack_m = look.flat('Crack', '#1a1c22', rough=0.9)          # cracks in Leo's ceiling
    for i, (x, y, a, ln) in enumerate(((-12.0, 5.0, 20, 2.6), (-10.6, 5.9, -35, 1.8), (-13.2, 4.4, 60, 1.4))):
        r6.rbox(f'Crack{i}', (ln, 0.06, 0.02), (x, y, 21.99), (0, 0, a), crack_m, 0.0)
    c.dust = sets.snowfall('CeilingDust', (-11.8, 5.2, 21.0), (3.0, 2.0, 0.5), 260, seed=7, r=(0.015, 0.04))
    c.snow_in = sets.snowfall('SnowIn', (FDX, 1.5, F1 + 1.2), (5.0, 3.0, 2.2), 900, seed=8, r=(0.02, 0.05))
    pile = look.zones('FloorSnow', '#eef3fa', pattern=('noise', dict(c1='#dfe7f2', scale=1.2)), rough=0.8)
    c.drift = r6.ball('DoorDrift', 1.6, (FDX - 0.3, 1.6, F1 - 0.05), pile, (1.4, 1.0, 0.16), seg=24)
    c.snow = sets.snowfall('Snow', (0, -30, 12), (60, 40, 26), 2600)
    capsnow = props.mat('snow')                                 # snow sitting on Dad's cap on the creature
    c.cap_snow = [r6.ball(f'CapSnow{i}', 0.14, p, capsnow, (1.3, 1.0, 0.45), parent=c.sw.cap, seg=12)
                  for i, p in enumerate(((0.12, 0.05, 0.74), (-0.18, 0.12, 0.7), (0.02, -0.3, 0.6)))]
    c.temp = []
    return c


def base(c, inside=True):
    for name in c.temp:
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    c.temp = []
    S.show(c.chars)
    c.duvet.hide_render = True
    c.duvet.location = (0, 0, 0)
    for o in c.bed_eyes + [c.dust, c.snow_in, c.drift] + [bpy.data.objects[f'Crack{i}'] for i in range(3)]:
        o.hide_render = True
    c.snow.location = (0, 0, -200)
    for k in ('front_door', 'leo_door', 'mom_door', 'sis_door'):
        c.set.parts[k].rotation_euler = (0, 0, 0)
    c.set.parts['clock'].show('3:00')
    c.set.parts['leo_window_glow'].hide_render = False
    c.sw.at(tuple(EDGE), 180)
    c.sw.pose(**SW_REST)
    bpy.data.objects['Moon'].location = (24, -900, 150)
    look.look_at(bpy.data.objects['Moon'], (0, 0, 10))
    look.sky('#0b1220', '#3a5078', 0.35 if inside else 1.0, ground='#1a2233')
    if inside:
        night_post()
    else:
        ext_post()


def leo_in_bed(c, face):
    S.show(c.chars, c.leo)
    lie(c.leo, LEO_HEAD, F2 + 2.8)
    c.leo.face(face)
    c.duvet.hide_render = False
    c.duvet.location = (0, 0.65, 0.0)                           # pulled up over his mouth


# ================================================================ 47-54: the room
def s47(c, f0, f1):
    """'Then the knocking moves,' - Leo, in bed, slowly lifts his head toward the window. Orbit."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'leo_nightlight', 'leo_lamp')
    leo_in_bed(c, 'terror')
    S.key(c.leo.parts['head'], 'rotation_euler', f0, (0, 0, 0))
    S.key(c.leo.parts['head'], 'rotation_euler', f1, (m.radians(28), 0, 0), 'soft_out')
    S.blinks(c.leo, f0, f1, 'terror', seed=47)
    look.exposure(1.5)
    eyes = LEO_HEAD + Vector((0, -0.2, 0.62))
    cam = S.Cam('Cam47', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.0)
    cam.keys([(f0, tuple(eyes + Vector((2.6, -1.6, 2.2))), tuple(eyes)), (f1, tuple(eyes + Vector((1.2, -2.8, 2.0))), tuple(eyes))])
    return cam.bind(f0)


def s48(c, f0, f1):
    """'from my door to my window.' - the frosty window from inside; a long finger knocks on the glass. Push."""
    base(c, inside=False)                                       # outside: the finger against his warm window
    c.set.use('moon', 'moon_fill', 'leo_blue', 'leo_clock', 'leo_nightlight', 'leo_lamp')
    S.show(c.chars, c.sw)
    c.sw.at((-15.6, -3.4, F2 + 0.55), 75)
    target = Vector((-10.6, 0.2, F2 + 4.6))                     # fingertip on the outside of the lower right pane
    temp(c, look.spot('FingerKey', (-8.6, -4.5, F2 + 8.0), tuple(target), 700, 16, 0.5, '#b8ccff'))
    reach = dict(SW_REST, torso=(10, 0, 0), arm_l=(-120, 30, 0), fore_l=(-20, 0, 0))
    reach_to(c.sw, reach, target)
    hand = c.sw.parts['hand_l']
    for i, f in enumerate((f0 + 8, f0 + 16, f0 + 24)):         # three knocks
        S.key(hand, 'rotation_euler', f - 2, (0, 0, 0), 'linear')
        S.key(hand, 'rotation_euler', f, (m.radians(-22), 0, 0), 'linear')
        S.key(hand, 'rotation_euler', f + 3, (0, 0, 0), 'linear')
    c.snow.location = (-10.6, -4.0, F2 + 6.0)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.1)
    aim = target + Vector((0.0, 0.05, 0.1))
    cam = S.Cam('Cam48', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.8)
    cam.path(f0, f1, tuple(aim + Vector((1.4, -4.8, 1.0))), tuple(aim + Vector((0.9, -3.5, 0.4))), tuple(aim), tuple(aim))
    return cam.bind(f0)


def s49(c, f0, f1):
    """'And my room is on the second floor.' - outside: the lit window upstairs, the tall shape beside it. Crane."""
    base(c, inside=False)
    c.set.use('moon', 'moon_fill', 'porch', 'leo_lamp', 'leo_nightlight', 'leo_clock')
    S.show(c.chars, c.sw)
    c.sw.at((-15.8, -3.0, F2 + 0.55), 80)
    c.sw.pose(**dict(SW_REST, head=(-6, 0, 24)))
    c.snow.location = (-6, -18, 14)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(0.65)
    cam = S.Cam('Cam49', (0, 0, 0), (0, 0, 0), lens=22, fstop=5.6)
    cam.path(f0, f1, (-5.0, -38.0, 4.5), (-5.5, -42.0, 9.0), (-12.0, 0.0, 15.0), (-12.0, 0.0, 14.0))
    return cam.bind(f0)


def s50(c, f0, f1):
    """'Something scratches across the roof,' - Leo's ceiling: snow dust trickles from the cracks. Shake."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'leo_nightlight', 'leo_lamp')
    for o in [c.dust] + [bpy.data.objects[f'Crack{i}'] for i in range(3)]:
        o.hide_render = False
    S.move(c.dust, f0, f1, (-11.8, 5.2, 21.2), (-11.8, 5.2, 18.6), 'linear')
    look.exposure(1.5)
    cam = S.Cam('Cam50', (0, 0, 0), (0, 0, 0), lens=22, fstop=4.0)
    cam.path(f0, f1, (-10.4, 2.4, F2 + 4.6), (-10.6, 2.6, F2 + 4.8), (-11.8, 5.2, 22.0), (-11.8, 5.2, 22.0))
    cam.shake(f0, f1, 0.08, 9)
    return cam.bind(f0)


def s51(c, f0, f1):
    """'and the lights go out.' - the lamp and the night light die; the room turns blue. Locked."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'leo_nightlight', 'leo_lamp')
    leo_in_bed(c, 'terror')
    fo = f0 + int((f1 - f0) * 0.4)
    for grp in ('leo_lamp', 'leo_nightlight'):
        for L in c.set.lights[grp]:
            e = L.data.energy
            S.key(L.data, 'energy', fo - 2, e, 'linear')
            S.key(L.data, 'energy', fo - 1, e * 0.3, 'linear')
            S.key(L.data, 'energy', fo, e * 0.8, 'linear')
            S.key(L.data, 'energy', fo + 2, 0.0, 'hold')
    for mname in ('LeoDeskLamp.Shade', 'LeoNightLight.Glow'):
        mt = bpy.data.materials.get(mname)
        if mt:
            b = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            v = b.inputs['Emission Strength'].default_value
            S.key(b.inputs['Emission Strength'], 'default_value', fo + 1, v, 'hold')
            S.key(b.inputs['Emission Strength'], 'default_value', fo + 2, 0.0, 'hold')
    look.exposure(1.3)
    cam = S.Cam('Cam51', (0, 0, 0), (0, 0, 0), lens=19, fstop=5.6)
    cam.path(f0, f1, (-9.0, 2.0, F2 + 6.6), (-9.0, 2.0, F2 + 6.6), (-10.0, 9.4, F2 + 2.2), (-10.0, 9.4, F2 + 2.2), 'linear')
    return cam.bind(f0)


def s52(c, f0, f1):
    """'Then, from under my bed,' - floor level, pushing into the dark under the bed."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    temp(c, look.point('UnderBedFill', (-9.0, 4.6, F2 + 0.4), 150.0, '#6f86c0', 0.3))
    look.exposure(1.6)
    cam = S.Cam('Cam52', (0, 0, 0), (0, 0, 0), lens=24, fstop=2.4)
    cam.path(f0, f1, (-9.6, 4.4, F2 + 0.55), (-11.0, 4.5, F2 + 0.55), (-15.0, 4.6, F2 + 0.6), (-15.0, 4.6, F2 + 0.6))
    return cam.bind(f0)


def s53(c, f0, f1):
    """'a voice whispers, "Leo."' - two pale eyes open in the dark under the bed. Snap."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    fe = f0 + 10
    for e in c.bed_eyes:
        e.hide_render = False
        S.key(e, 'scale', fe - 1, (0.5, 0.75, 0.04), 'hold')       # side by side, seen from the room: they open
        S.key(e, 'scale', fe + 3, (0.5, 0.75, 0.42), 'soft_out')
    temp(c, look.point('UnderBedFill', (-9.0, 4.6, F2 + 0.4), 40.0, '#6f86c0', 0.3))
    look.exposure(1.5)
    cam = S.Cam('Cam53', (0, 0, 0), (0, 0, 0), lens=24, fstop=2.4)
    cam.path(f0, f1, (-11.0, 4.5, F2 + 0.55), (-11.4, 4.55, F2 + 0.55), (-13.8, 4.6, F2 + 0.6), (-13.8, 4.6, F2 + 0.6))
    cam.lens(fe + 2, 24, 'out')
    cam.lens(fe + 6, 40, 'out')
    cam.shake(fe + 3, fe + 14, 0.03, 10)
    return cam.bind(f0)


def s54(c, f0, f1):
    """'It's my voice.' - Leo's terrified face. Fast push-in."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    leo_in_bed(c, 'terror')
    c.duvet.location = (0, 0.2, 0.0)
    S.key(c.leo.parts['head'], 'rotation_euler', f0, (m.radians(20), 0, 0))
    look.exposure(1.4)
    face = LEO_HEAD + Vector((0, -0.1, 0.62))
    cam = S.Cam('Cam54', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.0)
    cam.path(f0, f1, tuple(face + Vector((1.4, -3.4, 3.2))), tuple(face + Vector((0.5, -1.2, 1.4))), tuple(face), tuple(face), 'in')
    return cam.bind(f0)


# ================================================================ 55-60: the run
def run(c, f0, f1, p0, p1, facing, step=5):
    S.walk(c, f0, f1, p0, p1, facing, step=step, swing=52)
    c.pose(torso=(16, 0, 0), head=(-8, 0, 0))
    S.key(c.parts['torso'], 'rotation_euler', f0, None)
    S.key(c.parts['head'], 'rotation_euler', f0, None)


def s55(c, f0, f1):
    """'I run down the hall' - Leo runs down the hall toward the stairs, the camera right behind him."""
    base(c)
    c.set.use('moon', 'hall2_night', 'hall2', 'leo_blue')
    S.show(c.chars, c.leo)
    c.leo.face('terror')
    p0, p1 = Vector((-2.2, 8.0, F2)), Vector((-1.6, 17.6, F2))
    run(c.leo, f0, f1, tuple(p0), tuple(p1), 180)
    temp(c, look.point('RunFill', (-1.8, 3.6, F2 + 6.5), 500.0, '#ffd9a8', 1.0))
    look.exposure(1.5)
    cam = S.Cam('Cam55', (0, 0, 0), (0, 0, 0), lens=20, fstop=4.0)
    cam.path(f0, f1, tuple(p0 + Vector((0.8, -5.0, 4.4))), tuple(p1 + Vector((0.6, -5.4, 4.2))), tuple(p0 + Vector((0, 2, 3.2))), tuple(p1 + Vector((1.0, 2, 3.0))), 'linear')
    cam.shake(f0, f1, 0.06, 6)
    return cam.bind(f0)


def s56(c, f0, f1):
    """'and down the stairs.' - Leo leaps down the stairs; whip pan."""
    base(c)
    c.set.use('moon', 'hall2_night', 'hall2', 'hall1')
    S.show(c.chars, c.leo)
    c.leo.face('terror')
    p0, p1 = Vector((4.3, 18.4, F2 - 0.6)), Vector((4.3, 7.0, F1 + 1.2))
    run(c.leo, f0, f1, tuple(p0), tuple(p1), 0, step=6)
    look.exposure(1.8)
    cam = S.Cam('Cam56', (0, 0, 0), (0, 0, 0), lens=20, fstop=4.0)        # foot of the stairs, he runs at us
    cam.path(f0, f1, (4.3, 3.2, F1 + 5.5), (4.0, 2.4, F1 + 4.2), tuple(p0 + Vector((0, 0, 3.5))), tuple(p1 + Vector((0, 0, 3.0))), 'in')
    return cam.bind(f0)


def s57(c, f0, f1):
    """'The front door is wide open,' - the entrance, the door open, moonlight pouring in. Wide."""
    base(c)
    c.set.use('moon', 'moon_fill')
    c.set.parts['front_door'].rotation_euler.z = m.radians(105)
    S.show(c.chars, c.leo)
    S.stand(c.leo, (2.2, 6.2, F1), 160)
    c.leo.face('terror')
    for o in (c.snow_in, c.drift):
        o.hide_render = False
    S.move(c.snow_in, f0, f1, (FDX, 0.0, F1 + 1.2), (FDX + 0.6, 4.0, F1 + 0.9), 'linear')
    look.exposure(1.6)
    cam = S.Cam('Cam57', (0, 0, 0), (0, 0, 0), lens=17, fstop=5.6)
    cam.path(f0, f1, (-4.6, 16.0, F1 + 7.0), (-4.4, 15.6, F1 + 6.8), (FDX, 0.5, F1 + 3.6), (FDX, 0.5, F1 + 3.6))
    return cam.bind(f0)


def s58(c, f0, f1):
    """'and snow is blowing in.' - floor level at the threshold: snow swirls across the boards."""
    base(c)
    c.set.use('moon', 'moon_fill')
    c.set.parts['front_door'].rotation_euler.z = m.radians(105)
    for o in (c.snow_in, c.drift):
        o.hide_render = False
    c.snow_in.visible_shadow = False                            # flake shadows read as dirt on the runner
    S.move(c.snow_in, f0, f1, (FDX, -2.8, F1 + 0.8), (FDX + 0.5, -0.4, F1 + 0.6), 'linear')
    look.exposure(1.6)
    cam = S.Cam('Cam58', (0, 0, 0), (0, 0, 0), lens=20, fstop=3.2)
    cam.path(f0, f1, (FDX + 1.6, 6.4, F1 + 0.45), (FDX + 1.2, 5.4, F1 + 0.45), (FDX, 0.0, F1 + 0.6), (FDX - 0.2, -1.0, F1 + 0.8))
    return cam.bind(f0)


def _reveal(c):
    c.set.use('moon', 'moon_fill')
    c.set.parts['front_door'].rotation_euler.z = m.radians(105)
    S.show(c.chars, c.sw)
    c.drift.hide_render = False
    moon = bpy.data.objects['Moon']                            # the moon right behind its head
    moon.location = (FDX, -900.0, 66.0)
    look.look_at(moon, (FDX, 0, 6))
    temp(c, look.spot('SwRim', (FDX, -64.0, 14.0), (FDX, -50.0, 6.0), 26000, 24, 0.4, '#b8ccff'))


def s59(c, f0, f1):
    """'And there, in the moonlight,' - the doorway frames the yard; slow push toward it (continues into 60)."""
    base(c, inside=False)
    _reveal(c)
    look.exposure(1.0)
    c.snow.location = (FDX, -14, 8)
    S.snow_fall(c.snow, f0, f1)
    cam = S.Cam('Cam59', (0, 0, 0), (0, 0, 0), lens=21, fstop=8.0)
    cam.path(f0, f1, (FDX, 9.4, F1 + 4.0), (FDX, 7.2, F1 + 4.0), (FDX, -50.0, 5.2), (FDX, -50.0, 5.2), 'linear')
    return cam.bind(f0)


def s60(c, f0, f1):
    """'it's standing.' - held and symmetric: the Skinwalker at the woods' edge, the moon behind its head."""
    base(c, inside=False)
    _reveal(c)
    look.exposure(1.0)
    c.snow.location = (FDX, -14, 8)
    S.snow_fall(c.snow, f0 - 53, f1)
    cam = S.Cam('Cam60', (0, 0, 0), (0, 0, 0), lens=21, fstop=8.0)
    cam.path(f0, f1, (FDX, 7.2, F1 + 4.0), (FDX, 6.0, F1 + 4.0), (FDX, -50.0, 5.2), (FDX, -50.0, 5.2), 'linear')
    cam.lens(f0, 21, 'smooth')
    cam.lens(f1, 26, 'smooth')
    return cam.bind(f0)


# ================================================================ 61-64: what it looks like
def s61(c, f0, f1):
    """'It's nine feet tall,' - low angle: tilt up its long legs."""
    base(c, inside=False)
    c.set.use('moon', 'moon_fill')
    S.show(c.chars, c.sw)
    temp(c, look.spot('SwKey61', tuple(EDGE + Vector((6.0, 9.0, 3.0))), tuple(EDGE + Vector((0, 0, 4.0))), 9000, 30, 0.5, '#9fb6ff'))
    c.snow.location = tuple(EDGE + Vector((2, 8, 6)))
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.2)
    cam = S.Cam('Cam61', (0, 0, 0), (0, 0, 0), lens=20, fstop=4.0)
    cam.path(f0, f1, tuple(EDGE + Vector((1.8, 5.2, 0.6))), tuple(EDGE + Vector((1.9, 5.4, 0.8))), tuple(EDGE + Vector((0, 0, 1.2))), tuple(EDGE + Vector((0, 0, 7.6))))
    return cam.bind(f0)


def s62(c, f0, f1):
    """'with arms like dead branches' - tracking along the long arm down to the branch fingers."""
    base(c, inside=False)
    c.set.use('moon', 'moon_fill')
    S.show(c.chars, c.sw)
    temp(c, look.spot('SwKey62', tuple(EDGE + Vector((5.0, 8.0, 7.0))), tuple(EDGE + Vector((0, 0, 4.0))), 9000, 30, 0.5, '#9fb6ff'))
    bpy.context.view_layer.update()
    sh = c.sw.parts['arm_r'].matrix_world.translation.copy()
    hand = tip(c.sw, 'hand_r', 0.6)
    c.snow.location = tuple(EDGE + Vector((-2, 8, 6)))
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.2)
    side = Vector((-3.4, 3.0, 0.4))
    cam = S.Cam('Cam62', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.8)
    cam.path(f0, f1, tuple(sh + side), tuple(hand + side), tuple(sh), tuple(hand), 'smooth')
    return cam.bind(f0)


def s63(c, f0, f1):
    """'and a face like a deer skull.' - the skull, close; the faint glints of its eyes. Slow push."""
    base(c, inside=False)
    c.set.use('moon', 'moon_fill')
    S.show(c.chars, c.sw)
    bpy.context.view_layer.update()
    skull = c.sw.parts['head'].matrix_world @ Vector((0, -0.3, 0.35))
    temp(c, look.spot('SwKey63', tuple(skull + Vector((3.0, 5.0, 2.0))), tuple(skull), 4000, 20, 0.5, '#c8d6ff'))
    look.exposure(1.2)
    cam = S.Cam('Cam63', (0, 0, 0), (0, 0, 0), lens=36, fstop=2.4)
    cam.path(f0, f1, tuple(skull + Vector((0.8, 6.2, -0.4))), tuple(skull + Vector((0.5, 4.4, -0.2))), tuple(skull), tuple(skull))
    return cam.bind(f0)


def s64(c, f0, f1):
    """'And on its head is a red cap.' - macro on Dad's red cap, snow on it."""
    base(c, inside=False)
    c.set.use('moon', 'moon_fill')
    S.show(c.chars, c.sw)
    for o in c.cap_snow:
        o.hide_render = False
    bpy.context.view_layer.update()
    cap = c.sw.cap.matrix_world.translation + Vector((0, 0, 0.35))
    temp(c, look.spot('CapKey', tuple(cap + Vector((2.0, 4.0, 1.5))), tuple(cap), 3000, 16, 0.5, '#fff0dc'))
    c.snow.location = tuple(cap + Vector((0, 4, 0)))
    S.snow_fall(c.snow, f0, f1, speed=1.2)
    look.exposure(1.2)
    cam = S.Cam('Cam64', (0, 0, 0), (0, 0, 0), lens=45, fstop=2.0)
    cam.path(f0, f1, tuple(cap + Vector((0.6, 4.6, 0.5))), tuple(cap + Vector((0.4, 3.4, 0.4))), tuple(cap), tuple(cap))
    return cam.bind(f0)


# ================================================================ 65-66: Dad's cap
def s65(c, f0, f1):
    """'Dad's red cap,' - match cut: the cap in the photo on Leo's desk (the end of shot 7)."""
    base(c)
    c.set.use('moon', 'leo_lamp', 'leo_blue')
    look.exposure(1.5)
    ph = c.set.parts['dad_photo']
    bpy.context.view_layer.update()
    out = Vector((m.sin(m.radians(-100)), -m.cos(m.radians(-100)), 0))
    capp = ph.matrix_world @ Vector((-0.18, 0, 1.4 / 2 + 0.05 + 0.33))
    cam = S.Cam('Cam65', (0, 0, 0), (0, 0, 0), lens=50, fstop=2.8)
    cam.path(f0, f1, tuple(capp + out * 1.5 + Vector((0, 0, 0.1))), tuple(capp + out * 1.25 + Vector((0, 0, 0.08))), tuple(capp), tuple(capp))
    return cam.bind(f0)


def s66(c, f0, f1):
    """'the one he wore the night he disappeared.' - flashback: Dad pulls the cap down onto his head."""
    base(c)
    c.set.use('moon', 'mom_blue')
    flashback_post()
    S.show(c.chars, c.dad)
    S.stand(c.dad, (10.0, 3.0, F2), 180)                       # by the window, his back to it
    S.key(c.dad.parts['arm_r'], 'rotation_euler', f0, (m.radians(-170), m.radians(8), 0))
    S.key(c.dad.parts['arm_r'], 'rotation_euler', f0 + 22, (m.radians(-150), m.radians(8), 0))
    S.key(c.dad.parts['arm_r'], 'rotation_euler', f1, (m.radians(-10), m.radians(6), 0))
    c.dad.face('determined')
    look.exposure(1.5)
    face = Vector((10.0, 3.0, F2 + 4.6 * 1.06))
    cam = S.Cam('Cam66', (0, 0, 0), (0, 0, 0), lens=34, fstop=2.4)
    cam.path(f0, f1, tuple(face + fwd(180) * 4.6 + Vector((0, 0, 0.6))), tuple(face + fwd(180) * 3.8 + Vector((0, 0, 0.5))), tuple(face + Vector((0, 0, 0.4))), tuple(face + Vector((0, 0, 0.3))))
    return cam.bind(f0)


SETS = {
    'house': (build_house, {47: s47, 48: s48, 49: s49, 50: s50, 51: s51, 52: s52, 53: s53, 54: s54, 55: s55, 56: s56,
                            57: s57, 58: s58, 59: s59, 60: s60, 61: s61, 62: s62, 63: s63, 64: s64, 65: s65, 66: s66}),
}
