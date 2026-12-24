"""shot.py - everything a shot needs on top of a set: the voice timeline, a camera rig (moves, snap zooms, shake,
focus that follows the target), keyframe helpers with easing, idle life for the characters (breathing, blinks),
falling snow, the card sliding and flipping, sparks and a barrier flash.

Every shot lives on the global timeline of the voice (frame 1 = 0.0 s, 30 fps), so shot N renders exactly the frames
its words take. Before a shot is built, reset() clears all animation so shots never leak into each other.
"""
import csv
import math as m
import os
import random

import bpy
from mathutils import Vector

from . import look, r6

FPS = 30
ROOT = r6.ROOT


# ---------------------------------------------------------------- timeline
def load_shots(path=None):
    """{shot number: dict(f0, f1, start, end, words, picture, camera)} from voice/shots.tsv (frames inclusive)."""
    path = path or os.path.join(ROOT, 'voice', 'shots.tsv')
    out = {}
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            s, e = float(r['start']), float(r['end'])
            out[int(r['shot'])] = dict(f0=int(round(s * FPS)) + 1, f1=int(round(e * FPS)), start=s, end=e,
                                       words=r['words'], picture=r['picture'], camera=r['camera'])
    return out


def reset():
    """Clear every animation (objects, materials, lights, cameras, world, scene) before the next shot is built."""
    for o in bpy.data.objects:
        o.animation_data_clear()
    for coll in (bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
        for d in coll:
            d.animation_data_clear()
            nt = getattr(d, 'node_tree', None)
            if nt:
                nt.animation_data_clear()
    bpy.context.scene.animation_data_clear()
    for mk in list(bpy.context.scene.timeline_markers):
        bpy.context.scene.timeline_markers.remove(mk)


# ---------------------------------------------------------------- keyframes
EASE = {'linear': ('LINEAR', 'AUTO'), 'smooth': ('SINE', 'EASE_IN_OUT'), 'out': ('EXPO', 'EASE_OUT'),
        'in': ('QUAD', 'EASE_IN'), 'soft_out': ('CUBIC', 'EASE_OUT'), 'back': ('BACK', 'EASE_OUT'), 'hold': ('CONSTANT', 'AUTO')}


def key(owner, path, frame, value, ease='smooth', index=-1):
    """Set owner.path = value and keyframe it at frame; `ease` shapes the curve FROM this key to the next."""
    if value is not None:
        if index >= 0:
            getattr(owner, path)[index] = value
        else:
            setattr(owner, path, value)
    owner.keyframe_insert(path, frame=frame, index=index)
    ad = owner.animation_data if hasattr(owner, 'animation_data') else None
    if ad is None:
        ad = owner.id_data.animation_data
    interp, easing = EASE[ease]
    for fc in _fcurves(ad):
        if fc.data_path.endswith(path) and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.5:
                    kp.interpolation = interp
                    kp.easing = easing


def _fcurves(ad):
    if ad is None or ad.action is None:
        return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):                  # Blender 5 layered actions
        for strip in layer.strips:
            cb = strip.channelbag(ad.action_slot) if ad.action_slot else None
            if cb:
                out += list(cb.fcurves)
    return out


def move(obj, f0, f1, loc0, loc1, ease='smooth'):
    key(obj, 'location', f0, Vector(loc0), ease)
    key(obj, 'location', f1, Vector(loc1), ease)


def turn(obj, f0, f1, rot0, rot1, ease='smooth'):
    key(obj, 'rotation_euler', f0, [m.radians(a) for a in rot0], ease)
    key(obj, 'rotation_euler', f1, [m.radians(a) for a in rot1], ease)


# ---------------------------------------------------------------- camera
class Cam:
    """Camera that always looks at a target empty (which is also its focus). Parented to a shake empty."""

    def __init__(self, name, loc, target, lens=35, fstop=None, f0=1):
        self.rig = bpy.data.objects.new(name + '.Shake', None)
        bpy.context.scene.collection.objects.link(self.rig)
        self.tgt = bpy.data.objects.new(name + '.Target', None)
        bpy.context.scene.collection.objects.link(self.tgt)
        self.tgt.location = target
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.sensor_fit = 'VERTICAL'
        data.sensor_height = 24
        data.clip_start, data.clip_end = 0.05, 2000
        if fstop:
            data.dof.use_dof = True
            data.dof.focus_object = self.tgt
            data.dof.aperture_fstop = fstop
        self.cam = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(self.cam)
        self.cam.parent = self.rig
        self.cam.location = loc
        c = self.cam.constraints.new('TRACK_TO')
        c.target = self.tgt
        c.track_axis = 'TRACK_NEGATIVE_Z'
        c.up_axis = 'UP_Y'
        self.roll = 0.0

    def path(self, f0, f1, loc0, loc1, tgt0=None, tgt1=None, ease='smooth'):
        move(self.cam, f0, f1, loc0, loc1, ease)
        if tgt0 is not None:
            move(self.tgt, f0, f1, tgt0, tgt1 if tgt1 is not None else tgt0, ease)
        return self

    def keys(self, pts, ease='smooth'):
        """pts = [(frame, cam_loc, target), ...]"""
        for f, loc, tgt in pts:
            key(self.cam, 'location', f, Vector(loc), ease)
            key(self.tgt, 'location', f, Vector(tgt), ease)
        return self

    def lens(self, f, value, ease='smooth'):
        key(self.cam.data, 'lens', f, value, ease)
        return self

    def shake(self, f0, f1, amount=0.15, freq=6.0, seed=0):
        """Hand-held / impact shake on the parent empty (location noise in studs, fading in and out)."""
        self.rig.keyframe_insert('location', frame=f0)
        ad = self.rig.animation_data
        for i, fc in enumerate(fc for fc in _fcurves(ad) if fc.data_path == 'location'):
            mod = fc.modifiers.new('NOISE')
            mod.strength = amount * (1.0 if i != 2 else 0.6)
            mod.scale = FPS / freq
            mod.phase = seed * 17 + i * 5
            mod.use_restricted_range = True
            mod.frame_start, mod.frame_end = f0, f1
            mod.blend_in = mod.blend_out = max(1, (f1 - f0) * 0.25)
        return self

    def bind(self, f0):
        scn = bpy.context.scene
        mk = scn.timeline_markers.new(self.cam.name, frame=f0)
        mk.camera = self.cam
        scn.camera = self.cam
        return self


def orbit_points(center, radius, height, a0, a1, f0, f1, n=4):
    """Camera points on a circle around center from angle a0 to a1 (degrees, 0 = in front at -y)."""
    pts = []
    for i in range(n + 1):
        t = i / n
        a = m.radians(a0 + (a1 - a0) * t)
        loc = (center[0] + radius * m.sin(a), center[1] - radius * m.cos(a), center[2] + height)
        pts.append((round(f0 + (f1 - f0) * t), loc, center))
    return pts


# ---------------------------------------------------------------- characters
def pose_key(c, f, ease='smooth', **kw):
    """R6 pose keyed at frame f (same angles as R6.pose)."""
    c.pose(**kw)
    for part in kw:
        key(c.parts[part], 'rotation_euler', f, None, ease)


def idle(c, f0, f1, base=None, seed=0, amount=1.0):
    """Breathing and a little sway: torso and head drift by a degree or two (Roblox idle)."""
    rnd = random.Random(seed)
    base = base or {}
    t0 = base.get('torso', (0, 0, 0))
    h0 = base.get('head', (0, 0, 0))
    step = 18
    for f in range(f0, f1 + step, step):
        ph = (f - f0) / FPS * 2 * m.pi / 3.2 + seed
        c.pose(torso=(t0[0] + amount * 1.6 * m.sin(ph), t0[1] + amount * 0.8 * m.sin(ph * 0.5), t0[2] if len(t0) > 2 else 0),
               head=(h0[0] + amount * 1.5 * m.sin(ph + 1.2) + rnd.uniform(-0.5, 0.5) * amount, h0[1] + amount * 2.5 * m.sin(ph * 0.4),
                     h0[2] if len(h0) > 2 else 0))
        key(c.parts['torso'], 'rotation_euler', min(f, f1), None)
        key(c.parts['head'], 'rotation_euler', min(f, f1), None)


def face(c, f, name):
    c.face(name, f)


def blink(c, f, back, dur=3):
    """Blink at frame f for `dur` frames, then back to the face `back`."""
    c.face('blink', f)
    c.face(back, f + dur)


def blinks(c, f0, f1, back, every=(55, 95), seed=0):
    rnd = random.Random(seed)
    c.face(back, f0)                                           # the base face from the first frame on
    f = f0 + rnd.randint(8, 30)
    while f + 4 < f1:
        blink(c, f, back)
        f += rnd.randint(*every)


def walk(c, f0, f1, p0, p1, facing, step=9, swing=32, arms=True, base_arm=(4, 5), bob=0.12):
    """Roblox walk: the root slides from p0 to p1, legs and arms swing in opposition every `step` frames, a small bob."""
    move(c.root, f0, f1, p0, p1, 'linear')
    c.root.rotation_euler = (0, 0, m.radians(facing))
    s = 1
    for f in range(f0, f1 + 1, step):
        c.pose(leg_l=(swing * s, 0), leg_r=(-swing * s, 0))
        key(c.parts['leg_l'], 'rotation_euler', f, None)
        key(c.parts['leg_r'], 'rotation_euler', f, None)
        if arms:
            c.pose(arm_l=(-swing * 0.8 * s + base_arm[0], base_arm[1]), arm_r=(swing * 0.8 * s + base_arm[0], base_arm[1]))
            key(c.parts['arm_l'], 'rotation_euler', f, None)
            key(c.parts['arm_r'], 'rotation_euler', f, None)
        s = -s


def wave(c, f0, f1, arm='arm_l', every=5, lift=160, out=(15, 45)):
    """Hand raised high, waving side to side."""
    s = 0
    for f in range(f0, f1 + 1, every):
        c.pose(**{arm: (lift, out[s % 2])})
        key(c.parts[arm], 'rotation_euler', f, None)
        s += 1


def knit(c, f0, f1, every=6):
    """Both forearms (whole arms in R6) bob a little in turn, like knitting needles working."""
    s = 1
    for f in range(f0, f1 + 1, every):
        c.pose(arm_l=(58 + 5 * s, -12), arm_r=(58 - 5 * s, -12))
        key(c.parts['arm_l'], 'rotation_euler', f, None)
        key(c.parts['arm_r'], 'rotation_euler', f, None)
        s = -s


def holds(f0, f1, keys):
    """Constant (stepped) keyframes: keys = [(frame, owner, path, value)] - for jump cuts inside one shot."""
    for f, owner, path, value in keys:
        key(owner, path, f, value, 'hold')


def show(chars, *visible):
    for c in chars:
        on = c in visible
        stack = [c.root]
        while stack:
            o = stack.pop()
            o.hide_render = o.hide_viewport = not on
            stack += list(o.children)


def place(c, loc, facing=0.0, scale=None):
    c.root.location = loc
    c.root.rotation_euler = (0, 0, m.radians(facing))
    if scale:
        c.root.scale = (scale,) * 3


def sit(c, loc, seat_z, facing, scale=1.0):
    c.root.rotation_euler = (0, 0, m.radians(facing))
    c.root.location = (loc[0], loc[1], seat_z - 1.5 * scale)
    c.pose(leg_l=(88, 3), leg_r=(88, 3), arm_l=(28, 6), arm_r=(28, 6), head=(0, 0, 0), torso=(0, 0, 0))


def stand(c, loc, facing):
    c.root.rotation_euler = (0, 0, m.radians(facing))
    c.root.location = loc
    c.pose(leg_l=(0, 0), leg_r=(0, 0), arm_l=(4, 5), arm_r=(4, 5), head=(0, 0, 0), torso=(0, 0, 0))


# ---------------------------------------------------------------- snow, card, sparks
def snow_fall(snow, f0, f1, speed=2.2, drift=(0.6, 0.0)):
    """Move a snowfall mesh down (and a little sideways) through the shot."""
    p0 = Vector(snow.location)
    d = (f1 - f0) / FPS
    move(snow, f0, f1, p0, p0 + Vector((drift[0] * d, drift[1] * d, -speed * d)), 'linear')


def card_slide(card, f0, f1, p0, p1, yaw0=0.0, yaw1=0.0, face_up=False):
    """Card flat on the floor sliding from p0 to p1 (decelerating), back up unless face_up."""
    rx = -90 if face_up else 90
    key(card, 'location', f0, Vector(p0), 'soft_out')
    key(card, 'location', f1, Vector(p1), 'soft_out')
    key(card, 'rotation_euler', f0, [m.radians(rx), 0, m.radians(yaw0)], 'soft_out')
    key(card, 'rotation_euler', f1, [m.radians(rx), 0, m.radians(yaw1)], 'soft_out')


def card_flip(card, f, at, yaw=0.0, lift=0.9, frames=8):
    """Flip a face-down card face up in `frames` frames with a little overshoot, rising and landing at `at`."""
    p = Vector(at)
    key(card, 'location', f, p, 'smooth')
    key(card, 'rotation_euler', f, [m.radians(90), 0, m.radians(yaw)], 'smooth')
    key(card, 'location', f + frames // 2, p + Vector((0, 0, lift)), 'smooth')
    key(card, 'rotation_euler', f + frames, [m.radians(90), m.radians(192), m.radians(yaw)], 'smooth')
    key(card, 'location', f + frames, p + Vector((0, 0, 0.02)), 'smooth')
    key(card, 'rotation_euler', f + frames + 4, [m.radians(90), m.radians(180), m.radians(yaw)], 'smooth')


def sparks(name, origin, f, n=26, normal=(0, -1, 0), color='#bfe6ff', life=10, speed=0.35, seed=1):
    """A burst of small glowing streaks flying out of `origin` around `normal`, shrinking to nothing."""
    rnd = random.Random(seed)
    mat = look.emit(f'Spark_{color}', color, 12.0)
    nrm = Vector(normal).normalized()
    objs = []
    for i in range(n):
        d = (nrm + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1.2)))).normalized()
        o = r6.rbox(f'{name}.{i}', (0.05, 0.05, 0.32), origin, (0, 0, 0), mat, 0, parent=None)
        o.visible_shadow = False
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        v = d * speed * rnd.uniform(0.6, 1.4)
        lf = int(life * rnd.uniform(0.7, 1.3))
        key(o, 'scale', f - 1, (0, 0, 0), 'hold')
        key(o, 'scale', f, (1, 1, 1), 'linear')
        key(o, 'location', f, Vector(origin), 'soft_out')
        key(o, 'location', f + lf, Vector(origin) + v * lf + Vector((0, 0, -0.02 * lf * lf / 4)), 'soft_out')
        key(o, 'scale', f + lf, (0.2, 0.2, 0.1), 'linear')
        key(o, 'scale', f + lf + 1, (0, 0, 0), 'hold')
        objs.append(o)
    return objs


def barrier(name, center, normal, f, radius=2.4, color='#8fd8ff'):
    """The rule's invisible wall showing itself for a moment: a ripple ring and a faint disc at the contact point."""
    nrm = Vector(normal).normalized()
    q = nrm.to_track_quat('Z', 'Y')
    ring_m = look.emit(f'Barrier_{color}', color, 6.0)
    ring = r6.torus(name + '.Ring', 1.0, 0.03, center, ring_m)
    ring.rotation_mode = 'QUATERNION'
    ring.rotation_quaternion = q
    ring.visible_shadow = False
    key(ring, 'scale', f - 1, (0, 0, 0), 'hold')
    key(ring, 'scale', f, (0.1, 0.1, 0.1), 'soft_out')
    key(ring, 'scale', f + 12, (radius, radius, radius), 'linear')
    key(ring, 'scale', f + 13, (0, 0, 0), 'hold')
    disc_m = bpy.data.materials.new(name + '.DiscMat')
    nt = disc_m.node_tree
    b = next(nn for nn in nt.nodes if nn.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = look.srgb(color)
    b.inputs['Emission Color'].default_value = look.srgb(color)
    b.inputs['Emission Strength'].default_value = 3.0
    b.inputs['Alpha'].default_value = 0.0
    disc = r6.cyl(name + '.Disc', radius * 0.6, 0.02, center, disc_m, 48)
    disc.rotation_mode = 'QUATERNION'
    disc.rotation_quaternion = q
    disc.visible_shadow = False
    key(b.inputs['Alpha'], 'default_value', f - 1, 0.0, 'linear')
    key(b.inputs['Alpha'], 'default_value', f + 1, 0.35, 'soft_out')
    key(b.inputs['Alpha'], 'default_value', f + 14, 0.0, 'linear')
    return ring, disc


# ---------------------------------------------------------------- render
def render_shot(n, f0, f1, out_dir, cam, clear=True):
    scn = bpy.context.scene
    scn.frame_start, scn.frame_end = f0, f1
    scn.camera = cam.cam
    d = os.path.join(out_dir, f's{n:02d}')
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):
        if old.endswith('.png') and (clear or f0 <= int(old[2:-4]) <= f1):
            os.remove(os.path.join(d, old))
    scn.render.filepath = os.path.join(d, 'f_')
    bpy.ops.render.render(animation=True)
    print(f'shot {n}: frames {f0}-{f1} -> {d}', flush=True)
