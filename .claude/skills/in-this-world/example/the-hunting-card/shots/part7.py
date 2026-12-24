"""part7.py - shots 71-84 (115.57-140.00 s), "Payoff" and "End": it steps closer, the claws, the tear, "Dad?",
the claw an inch from his eye, the warm glow in the skull, "You got so tall.", it walks back into the woods;
every night at three it knocks, Leo says goodnight, it sits in the snow under his window. Same contract as hook.py."""
import math as m

import bpy
from mathutils import Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S

F1, F2 = 1.0, 12.0
FDX = -1.7
LEO = Vector((FDX, -1.2, F1))                                   # Leo on the porch in front of the open door
SW = Vector((FDX, -11.6, 0.0))                                  # it stands at the foot of the porch steps
LEO_HEAD = Vector((-14.6, 7.7, F2 + 3.3))


class Ctx:
    pass


def ext_post(amount=0.45, vig=0.36):
    look.mist(30, 260)
    look.post(bloom=0.32, threshold=0.9, size=0.6, vignette=vig, fog='#2c3d5e', fog_amount=amount)


def night_post():
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.34)


def lie(c, head_at, mattress_z, scale=1.0):
    c.root.rotation_euler = (m.radians(-90), 0, 0)
    c.root.location = Vector(head_at) - Vector((0, 4.6 * scale, 0))
    c.root.location.z = mattress_z + 0.5 * scale
    c.pose(arm_l=(0, 4), arm_r=(0, 4), leg_l=(0, 0), leg_r=(0, 0), head=(0, 0, 0), torso=(0, 0, 0))


SW_REST = dict(torso=(14, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), arm_l=(-20, 6, 0), arm_r=(-20, -6, 0),
               fore_l=(-12, 0, 0), fore_r=(-12, 0, 0), leg_l=(-4, 0, 0), leg_r=(-4, 0, 0), shin_l=(6, 0, 0), shin_r=(6, 0, 0))
LEO_EYE = LEO + Vector((0.14, -0.62, 4.75))                     # Leo's left eye, the claw stops in front of it


def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.leo = cast.leo()
    c.sw = monsters.skinwalker()
    c.chars = [c.leo, c.sw]
    c.snow = sets.snowfall('Snow', (0, -20, 10), (40, 30, 20), 2200)
    blanket = bpy.data.materials['LeoBed.Blanket']
    c.duvet = sets.B('Duvet', -17.0, -12.2, 2.4, 7.0, F2 + 3.0, F2 + 4.15, blanket, 0.32, 4)
    prints = look.flat('Footprint', '#9fb0c8', rough=0.9)       # its footprints in the snow, from the woods
    for i in range(9):
        y = -48.0 + i * 4.4
        r6.rbox(f'Print{i}', (0.9, 2.2, 0.05), (FDX + (0.6 if i % 2 else -0.6), y, 0.01), (0, 0, 0), prints, 0.0)
    warm = look.emit('SkullWarm', '#ffb060', 0.0)               # the warm glow inside the skull (shot 77)
    c.glow_balls = [r6.ball(f'SkullGlow{s}', 0.13, (s * 0.27, -0.33, 0.48), warm, parent=c.sw.parts['head'], seg=14) for s in (-1, 1)]
    c.temp = []
    return c


def base(c, inside=False):
    for name in c.temp:
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    c.temp = []
    S.show(c.chars)
    c.duvet.hide_render = True
    c.duvet.location = (0, 0, 0)
    for k in ('front_door', 'leo_door'):
        c.set.parts[k].rotation_euler = (0, 0, 0)
    c.set.parts['clock'].show('3:00')
    c.sw.at(tuple(SW), 180)
    c.sw.pose(**SW_REST)
    for g in c.glow_balls:
        g.hide_render = True
    for i in range(9):
        bpy.data.objects[f'Print{i}'].hide_render = inside
    moon = bpy.data.objects['Moon']
    moon.location = (24, -900, 150)
    look.look_at(moon, (0, 0, 10))
    porch_light(c, 900)
    look.sky('#0b1220', '#3a5078', 0.35 if inside else 1.0, ground='#1a2233')
    if inside:
        night_post()
    else:
        ext_post()


def temp(c, o):
    c.temp.append(o.name)
    return o


def porch_light(c, energy):
    for L in c.set.lights.get('porch', []):
        L.data.energy = energy


def scene_porch(c, leo_face='terror'):
    """Leo in the doorway on the porch, the creature at the foot of the steps bending down to him."""
    c.set.use('moon', 'moon_fill', 'porch')
    c.set.parts['front_door'].rotation_euler.z = m.radians(105)
    S.show(c.chars, c.leo, c.sw)
    S.stand(c.leo, tuple(LEO), 0)
    c.leo.face(leo_face)
    porch_light(c, 260)                                          # moonlight rules: the lantern only warms the doorway
    temp(c, look.spot('LeoFace', tuple(LEO + Vector((2.5, -5.0, 6.0))), tuple(LEO + Vector((0, 0, 4.6))), 2500, 18, 0.5, '#b8ccff'))
    temp(c, look.spot('SwRimP', tuple(SW + Vector((-5.0, -8.0, 12.0))), tuple(SW + Vector((0, 0, 7.0))), 16000, 26, 0.5, '#b8ccff'))


def claw_pose(c, reach_target, extra=None):
    """Bend down and reach: the fingertips of its right hand end at reach_target. The bend and the arm are chosen so
    the feet stay on the snow (the root only slides along the ground, never floats)."""
    target = Vector(reach_target)
    best = None
    for torso in (38, 32, 26, 20, 14, 8):
        for arm in (-74, -82, -90, -98, -106, -114, -122):
            pose = dict(SW_REST, torso=(torso, 0, 0), neck=(8, 0, 0), head=(10, 0, 0), arm_r=(arm, -4, 0), fore_r=(-8, 0, 0))
            if extra:
                pose.update(extra)
            c.sw.at(tuple(SW), 180)
            c.sw.pose(**pose)
            bpy.context.view_layer.update()
            t = c.sw.parts['hand_r'].matrix_world @ Vector((0, 0, -1.2))
            score = abs(target.z - t.z) - 0.01 * torso
            if best is None or score < best[0]:
                best = (score, pose, t.copy())
    _, pose, _ = best
    c.sw.at(tuple(SW), 180)
    c.sw.pose(**pose)
    bpy.context.view_layer.update()
    t = c.sw.parts['hand_r'].matrix_world @ Vector((0, 0, -1.2))
    d = target - t
    d.z = max(-0.6, min(0.3, d.z))                             # sink a little into the snow at most
    c.sw.root.location = Vector(c.sw.root.location) + d
    return pose


# ================================================================ 71-80
def s71(c, f0, f1):
    """'It steps toward me,' - a huge foot comes down in the snow next to its old footprints. Low, tracking."""
    base(c)
    c.set.use('moon', 'moon_fill', 'porch')
    S.show(c.chars, c.sw)
    p0, p1 = SW + Vector((0, -6.0, 0)), SW + Vector((0, -2.5, 0))
    S.move(c.sw.root, f0, f1, tuple(p0), tuple(p1), 'linear')
    c.sw.root.rotation_euler = (0, 0, m.radians(180))
    for i, f in enumerate(range(f0, f1 + 1, 8)):
        s = 1 if i % 2 else -1
        S.key(c.sw.parts['leg_l'], 'rotation_euler', f, (m.radians(-4 + 22 * s), 0, 0))
        S.key(c.sw.parts['leg_r'], 'rotation_euler', f, (m.radians(-4 - 22 * s), 0, 0))
    c.snow.location = tuple(SW + Vector((2, 0, 4)))
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.1)
    foot = SW + Vector((0.4, -3.0, 0.3))
    cam = S.Cam('Cam71', (0, 0, 0), (0, 0, 0), lens=24, fstop=2.8)
    cam.path(f0, f1, tuple(foot + Vector((3.4, -1.0, 0.5))), tuple(foot + Vector((3.2, 1.8, 0.5))), tuple(foot + Vector((0, -1.5, 0.2))), tuple(foot + Vector((0, 0.8, 0.3))), 'linear')
    return cam.bind(f0)


def s72(c, f0, f1):
    """'and its claws reach for my face.' - over Leo's shoulder: the claws come closer. Slow push."""
    base(c)
    scene_porch(c, 'terror')
    pose = claw_pose(c, LEO_EYE + Vector((0, -1.5, 0.2)))
    start = dict(pose, arm_r=(-30, -4, 0), torso=(26, 0, 0))
    c.sw.pose(**start)
    for part in start:
        S.key(c.sw.parts[part], 'rotation_euler', f0, None)
    c.sw.pose(**pose)
    for part in pose:
        S.key(c.sw.parts[part], 'rotation_euler', f1, None)
    look.exposure(1.1)
    head = LEO + Vector((0, 0, 4.6))
    cam = S.Cam('Cam72', (0, 0, 0), (0, 0, 0), lens=26, fstop=3.2)
    cam.path(f0, f1, tuple(head + Vector((1.6, 3.2, 1.0))), tuple(head + Vector((1.3, 2.6, 0.8))), tuple(head + Vector((0, -5, 1.6))), tuple(head + Vector((0, -4, 1.2))))
    return cam.bind(f0)


def s73(c, f0, f1):
    """'If I answer, it can take me.' - Leo's eyes, extreme close; a tear."""
    base(c)
    scene_porch(c, 'cry_scared')
    claw_pose(c, LEO_EYE + Vector((0, -1.4, 0.1)))
    look.exposure(1.15)
    eyes = LEO + Vector((0, -0.62, 4.75))
    cam = S.Cam('Cam73', (0, 0, 0), (0, 0, 0), lens=50, fstop=1.8)
    cam.path(f0, f1, tuple(eyes + Vector((0.3, -2.8, 0.1))), tuple(eyes + Vector((0.2, -2.3, 0.05))), tuple(eyes), tuple(eyes))
    return cam.bind(f0)


def s74(c, f0, f1):
    """'I answer anyway.' - he breathes in, determined. Push."""
    base(c)
    scene_porch(c, 'cry_scared')
    claw_pose(c, LEO_EYE + Vector((0, -1.2, 0.1)))
    S.face(c.leo, f0 + int((f1 - f0) * 0.4), 'determined')
    S.key(c.leo.parts['head'], 'rotation_euler', f0, (0, 0, 0))
    S.key(c.leo.parts['head'], 'rotation_euler', f1, (m.radians(-8), 0, 0))
    S.key(c.leo.parts['torso'], 'rotation_euler', f0, (0, 0, 0))
    S.key(c.leo.parts['torso'], 'rotation_euler', f1, (m.radians(-3), 0, 0))
    look.exposure(1.15)
    face = LEO + Vector((0, -0.2, 4.6))
    cam = S.Cam('Cam74', (0, 0, 0), (0, 0, 0), lens=34, fstop=2.2)
    cam.path(f0, f1, tuple(face + Vector((-0.6, -5.2, 0.0))), tuple(face + Vector((-0.4, -3.6, 0.0))), tuple(face), tuple(face))
    return cam.bind(f0)


def s75(c, f0, f1):
    """'Dad?' - wide and held: tiny Leo before the giant bent over him. (The music cuts out.)"""
    base(c)
    scene_porch(c, 'determined')
    claw_pose(c, LEO_EYE + Vector((0, -1.0, 0.1)))
    c.snow.location = tuple(LEO + Vector((-4, -6, 6)))
    S.snow_fall(c.snow, f0, f1, speed=1.0)
    look.exposure(1.1)
    cam = S.Cam('Cam75', (0, 0, 0), (0, 0, 0), lens=18, fstop=6.0)
    cam.path(f0, f1, (-12.0, -14.5, 5.2), (-11.8, -14.2, 5.2), (-2.0, -5.5, 7.4), (-2.0, -5.5, 7.4), 'linear')    # from the yard, over the porch rail
    return cam.bind(f0)


def s76(c, f0, f1):
    """'It stops with its claws an inch from my eyes.' - macro: the claw tip and Leo's eye."""
    base(c)
    scene_porch(c, 'determined')
    claw_pose(c, LEO_EYE + Vector((0, -0.45, 0.05)))
    look.exposure(1.15)
    mid = LEO_EYE + Vector((0.0, -0.22, 0.0))                   # between the eye and the claw tip
    temp(c, look.spot('ClawRim', tuple(LEO_EYE + Vector((2.0, -2.6, 2.4))), tuple(LEO_EYE + Vector((0, -0.45, 0.1))), 1800, 12, 0.4, '#c8d8ff'))
    cam = S.Cam('Cam76', (0, 0, 0), (0, 0, 0), lens=50, fstop=2.8)
    cam.path(f0, f1, tuple(mid + Vector((-1.5, -2.7, 0.25))), tuple(mid + Vector((-1.3, -2.3, 0.2))), tuple(mid), tuple(mid))
    return cam.bind(f0)


def s77(c, f0, f1):
    """'And for one second, the voice that comes out of it is really his.' - the skull tilts, warm light behind the eyes."""
    base(c)
    scene_porch(c, 'determined')
    claw_pose(c, LEO_EYE + Vector((0, -0.45, 0.05)))
    head = c.sw.parts['head']
    S.key(head, 'rotation_euler', f0, (m.radians(10), 0, 0))
    S.key(head, 'rotation_euler', f1, (m.radians(14), m.radians(18), 0), 'smooth')     # the head tilts
    warm = next(n for n in bpy.data.materials['SkullWarm'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for g in c.glow_balls:
        g.hide_render = False
    fw = f0 + int((f1 - f0) * 0.3)
    S.key(warm.inputs['Emission Strength'], 'default_value', fw, 0.0, 'smooth')
    S.key(warm.inputs['Emission Strength'], 'default_value', fw + 20, 9.0, 'smooth')
    S.key(warm.inputs['Emission Strength'], 'default_value', f1, 6.0, 'smooth')
    bpy.context.view_layer.update()
    skull = head.matrix_world @ Vector((0, -0.3, 0.35))
    lamp = temp(c, look.point('SkullLight', tuple(skull + Vector((0, -0.9, 0))), 0.0, '#ffb060', 0.4))
    S.key(lamp.data, 'energy', fw, 0.0, 'smooth')
    S.key(lamp.data, 'energy', fw + 20, 60.0, 'smooth')
    look.exposure(1.15)
    cam = S.Cam('Cam77', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.2)                # Leo's view, up at the skull
    cam.path(f0, f1, tuple(skull + Vector((0.9, 3.4, -3.3))), tuple(skull + Vector((0.6, 2.6, -2.6))), tuple(skull), tuple(skull))
    return cam.bind(f0)


def s78(c, f0, f1):
    """'You got so tall.' - Leo, crying and smiling. Close."""
    base(c)
    scene_porch(c, 'cry_smile')
    claw_pose(c, LEO_EYE + Vector((1.2, -1.1, 0.7)))            # the claws beside his face, his eyes free
    for g in c.glow_balls:
        g.hide_render = False
    warm = next(n for n in bpy.data.materials['SkullWarm'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    S.key(warm.inputs['Emission Strength'], 'default_value', f0, 6.0, 'linear')
    temp(c, look.point('WarmOnLeo', tuple(LEO + Vector((0, -2.6, 5.4))), 45.0, '#ffb060', 0.6))
    S.blinks(c.leo, f0, f1, 'cry_smile', seed=78)
    look.exposure(1.15)
    face = LEO + Vector((0, -0.2, 4.6))
    cam = S.Cam('Cam78', (0, 0, 0), (0, 0, 0), lens=40, fstop=2.0)
    cam.path(f0, f1, tuple(face + Vector((0.6, -3.6, 0.1))), tuple(face + Vector((0.4, -3.1, 0.05))), tuple(face), tuple(face))
    return cam.bind(f0)


def s79(c, f0, f1):
    """'Then it turns around' - it straightens up and turns away. Orbit."""
    base(c)
    scene_porch(c, 'cry_smile')
    S.key(c.sw.root, 'rotation_euler', f0, (0, 0, m.radians(180)), 'smooth')
    S.key(c.sw.root, 'rotation_euler', f1, (0, 0, m.radians(20)), 'smooth')
    S.key(c.sw.parts['torso'], 'rotation_euler', f0, (m.radians(30), 0, 0))
    S.key(c.sw.parts['torso'], 'rotation_euler', f1, (m.radians(14), 0, 0))
    centre = SW + Vector((0, 0, 6.0))
    look.exposure(1.1)
    cam = S.Cam('Cam79', (0, 0, 0), (0, 0, 0), lens=22, fstop=4.0)
    cam.keys(S.orbit_points(tuple(centre), 12.0, -1.0, -150, -120, f0, f1, 2), 'linear')
    return cam.bind(f0)


def s80(c, f0, f1):
    """'and walks back into the woods.' - wide and still: it walks into the trees; the red cap is the last we see."""
    base(c)
    c.set.use('moon', 'moon_fill', 'porch')
    S.show(c.chars, c.sw)
    p0, p1 = SW + Vector((0, -1.0, 0)), Vector((FDX + 3.0, -66.0, 0.0))
    S.move(c.sw.root, f0, f1, tuple(p0), tuple(p1), 'linear')
    c.sw.root.rotation_euler = (0, 0, m.radians(4))
    for i, f in enumerate(range(f0, f1 + 1, 9)):
        s = 1 if i % 2 else -1
        S.key(c.sw.parts['leg_l'], 'rotation_euler', f, (m.radians(-4 + 20 * s), 0, 0))
        S.key(c.sw.parts['leg_r'], 'rotation_euler', f, (m.radians(-4 - 20 * s), 0, 0))
    c.snow.location = (FDX, -16, 8)
    S.snow_fall(c.snow, f0, f1)
    look.exposure(1.0)
    cam = S.Cam('Cam80', (0, 0, 0), (0, 0, 0), lens=24, fstop=8.0)
    cam.path(f0, f1, (FDX + 0.6, -0.6, F1 + 5.0), (FDX + 0.6, -0.6, F1 + 5.0), (FDX + 1.0, -40.0, 6.0), (FDX + 1.0, -40.0, 6.0), 'linear')
    return cam.bind(f0)


# ================================================================ 81-84
def s81(c, f0, f1):
    """'Every night at three,' - the clock: 3:00. Macro."""
    base(c, inside=True)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    look.exposure(1.2)
    clk = c.set.parts['clock']
    bpy.context.view_layer.update()
    cp = clk.rt.matrix_world @ Vector((0.3, -0.5, 0.62))         # the middle of the digits
    out = clk.rt.matrix_world.to_3x3() @ Vector((0, -1, 0))
    cam = S.Cam('Cam81', (0, 0, 0), (0, 0, 0), lens=28, fstop=2.2)
    cam.path(f0, f1, tuple(cp + out * 4.6 + Vector((0, 0, 0.3))), tuple(cp + out * 4.1 + Vector((0, 0, 0.25))), tuple(cp), tuple(cp))
    return cam.bind(f0)


def s82(c, f0, f1):
    """'someone still knocks on my door.' - the door, three knocks, the light under it. Locked."""
    base(c, inside=True)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2', 'hall2_door_gap')
    leaf = c.set.parts['leo_door']
    for f in (f0 + 6, f0 + 14, f0 + 22):
        S.key(leaf, 'rotation_euler', f - 1, (0, 0, 0), 'linear')
        S.key(leaf, 'rotation_euler', f, (0, 0, m.radians(-0.35)), 'linear')
        S.key(leaf, 'rotation_euler', f + 2, (0, 0, 0), 'linear')
    look.exposure(1.3)
    cam = S.Cam('Cam82', (0, 0, 0), (0, 0, 0), lens=22, fstop=4.0)                # the whole door and the light under it
    cam.path(f0, f1, (-12.4, 6.6, F2 + 2.4), (-12.4, 6.6, F2 + 2.4), (-6.3, 7.4, F2 + 2.6), (-6.3, 7.4, F2 + 2.6), 'linear')
    return cam.bind(f0)


def s83(c, f0, f1):
    """'I never open it.' - Leo in bed looks at the door, calm. Drift."""
    base(c, inside=True)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2_door_gap', 'leo_nightlight')
    S.show(c.chars, c.leo)
    lie(c.leo, LEO_HEAD, F2 + 2.8)
    c.leo.pose(head=(0, 0, -40))                                # head turned toward the door
    c.leo.face('relief')
    c.duvet.hide_render = False
    c.duvet.location = (0, 0.2, 0.0)
    look.exposure(1.5)
    face = LEO_HEAD + Vector((0.3, -0.1, 0.55))
    cam = S.Cam('Cam83', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, f1, tuple(face + Vector((3.4, -1.6, 2.2))), tuple(face + Vector((3.0, -1.2, 2.0))), tuple(face), tuple(face))
    return cam.bind(f0)


def s84(c, f0, f1):
    """'But I always say goodnight.' - outside: it sits in the snow under his lit window, the red cap, the moon. Pull out."""
    base(c)
    c.set.use('moon', 'moon_fill', 'porch', 'leo_lamp', 'leo_nightlight')
    S.show(c.chars, c.sw)
    seat = Vector((-11.8, -11.0, 0.0))
    c.sw.at((seat.x, seat.y, -1.6), 180)                        # sitting: hips low, knees up, looking up at the window
    c.sw.pose(**dict(SW_REST, torso=(24, 0, 0), neck=(-10, 0, 0), head=(-30, 0, 0), leg_l=(-95, 8, 0), leg_r=(-95, -8, 0),
                     shin_l=(110, 0, 0), shin_r=(110, 0, 0), arm_l=(-60, 16, 0), arm_r=(-60, -16, 0), fore_l=(-30, 0, 0), fore_r=(-30, 0, 0)))
    moon = bpy.data.objects['Moon']                             # the moon above the roof, behind the house
    moon.location = (-140.0, 700.0, 330.0)
    look.look_at(moon, (-11.8, -20, 10))
    temp(c, look.spot('SitRim', (-11.8, 4.0, 14.0), tuple(seat + Vector((0, 0, 4.0))), 9000, 28, 0.5, '#b8ccff'))
    c.snow.location = (-11.8, -20, 8)
    S.snow_fall(c.snow, f0, f1, speed=1.4)
    look.exposure(0.75)
    cam = S.Cam('Cam84', (0, 0, 0), (0, 0, 0), lens=24, fstop=6.0)
    cam.path(f0, f1, (-9.0, -24.0, 4.0), (-8.0, -38.0, 6.5), (-11.8, -6.0, 9.0), (-11.0, 0.0, 13.0), 'soft_out')
    return cam.bind(f0)


SETS = {
    'house': (build_house, {71: s71, 72: s72, 73: s73, 74: s74, 75: s75, 76: s76, 77: s77, 78: s78, 79: s79, 80: s80,
                            81: s81, 82: s82, 83: s83, 84: s84}),
}
