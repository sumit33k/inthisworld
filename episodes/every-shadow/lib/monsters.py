"""monsters.py - our own designs of the four monsters, Roblox-blocky:
  skinwalker()  9 ft (≈ 9.2 studs), gaunt bark-grey body, branch fingers, blocky deer skull, Dad's red cap
  scp173()      concrete figure with rebar and a spray-painted face (our design, not the original sculpture)
  krampus()     fur, curled horns, chains, a sack, a long tongue - funny, not scary
  mary_hand()   Bloody Mary's pale hand with long dark nails (she only ever shows a hand)
Every monster returns a Rig with .parts (joint objects) and .pose(frame, part=(x, y, z) degrees)."""
import math as m

import bmesh
import bpy
from mathutils import Vector

from . import look, r6
from .r6 import ball, box, cyl, link, mesh_obj, rbox, bevel


class Rig:
    def __init__(self, root):
        self.root = root
        self.parts = {}

    def pose(self, frame=None, **kw):
        for k, (x, y, z) in kw.items():
            o = self.parts[k]
            o.rotation_euler = (m.radians(x), m.radians(y), m.radians(z))
            if frame is not None:
                o.keyframe_insert('rotation_euler', frame=frame)
        return self

    def at(self, location=None, facing=None, frame=None):
        if location is not None:
            self.root.location = location
        if facing is not None:
            self.root.rotation_euler.z = m.radians(facing)
        if frame is not None:
            self.root.keyframe_insert('location', frame=frame)
            self.root.keyframe_insert('rotation_euler', frame=frame)
        return self


def taper_box(name, length, w0, d0, w1, d1, mat, pivot_parent, location, rot=(0, 0, 0), bev=0.04):
    """Box that narrows along -Z from (w0, d0) at the pivot to (w1, d1) at `length` below it (limbs, snouts)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        t = 0.5 - v.co.z          # 0 at top, 1 at bottom
        w, d = w0 + (w1 - w0) * t, d0 + (d1 - d0) * t
        v.co = Vector((v.co.x * w, v.co.y * d, -t * length))
    o = mesh_obj(name, bm, mat)
    o.location = location
    o.rotation_euler = [m.radians(a) for a in rot]
    link(o, pivot_parent)
    if bev:
        bevel(o, bev, 3)
    return o


def twig(name, mat, parent, location, rot, length, r0=0.07, segs=2, bend=18, spread=0.0):
    """A finger / antler: a chain of thinning cylinders, each one bent a little further."""
    prev = parent
    loc = location
    out = []
    for i in range(segs):
        r1 = r0 * (1 - 0.35 * (i + 1) / segs)
        piv = bpy.data.objects.new(f'{name}.J{i}', None)
        link(piv, prev)
        piv.location = loc
        piv.rotation_euler = [m.radians(a) for a in (rot if i == 0 else (bend, spread, 0))]
        seg = taper_box(f'{name}.S{i}', length / segs, r0 * 2, r0 * 2, r1 * 2, r1 * 2, mat, piv, (0, 0, 0), bev=0.015)
        out.append(piv)
        prev, loc, r0 = piv, (0, 0, -length / segs * 0.96), r1
    return out


# ---------------------------------------------------------------- Skinwalker
def skinwalker(loc=(0, 0, 0), facing=0.0, name='Skinwalker', cap=True):
    body = look.zones(name + '.Body', '#3c3a38', [], pattern=('noise', dict(c1='#5d5853', scale=5, detail=8, lo=0.3, hi=0.7)), rough=0.95, bump=0.6)
    bone = look.zones(name + '.Bone', '#cfc5b0', [], pattern=('noise', dict(c1='#8e8270', scale=7, detail=6, lo=0.45, hi=0.8)), rough=0.8, bump=0.3)
    dark = look.flat(name + '.Socket', '#070505', rough=1.0)
    glint = look.flat(name + '.Glint', '#ffffff', emit='#e8f4ff', emit_strength=6.0)
    root = bpy.data.objects.new(name, None)
    link(root)
    rig = Rig(root)
    hip_z = 5.1
    for s, k in ((1, 'l'), (-1, 'r')):
        hip = bpy.data.objects.new(f'{name}.Hip{k}', None)
        link(hip, root)
        hip.location = (s * 0.42, 0, hip_z)
        taper_box(f'{name}.Thigh{k}', 2.55, 0.5, 0.5, 0.36, 0.38, body, hip, (0, 0, 0))
        knee = bpy.data.objects.new(f'{name}.Knee{k}', None)
        link(knee, hip)
        knee.location = (0, 0, -2.5)
        taper_box(f'{name}.Shin{k}', 2.6, 0.36, 0.38, 0.24, 0.26, body, knee, (0, 0, 0))
        rbox(f'{name}.Foot{k}', (0.34, 0.95, 0.2), (0, -0.3, -2.58), (8, 0, 0), body, 0.06, 2, knee)
        rig.parts['leg_' + k], rig.parts['shin_' + k] = hip, knee
    spine = bpy.data.objects.new(name + '.Spine', None)
    link(spine, root)
    spine.location = (0, 0, hip_z)
    rig.parts['torso'] = spine
    rbox(name + '.Pelvis', (1.05, 0.55, 0.55), (0, 0, 0.1), (0, 0, 0), body, 0.12, 3, spine)
    # chest: narrow at the waist, wider at the shoulders
    chest = taper_box(name + '.Chest', 2.45, 1.32, 0.62, 0.85, 0.48, body, spine, (0, 0, 2.5), bev=0.1)
    for i in range(4):                                    # ribs showing through
        rbox(f'{name}.Rib{i}', (1.0 - i * 0.08, 0.1, 0.09), (0, -0.3 + i * 0.01, 2.15 - i * 0.28), (0, 0, 0), bone, 0.03, 2, spine)
    for s, k in ((1, 'l'), (-1, 'r')):
        sh = bpy.data.objects.new(f'{name}.Shoulder{k}', None)
        link(sh, spine)
        sh.location = (s * 0.8, 0, 2.3)
        ball(f'{name}.ShoulderBall{k}', 0.3, (0, 0, 0), body, parent=sh)
        taper_box(f'{name}.Upper{k}', 2.5, 0.34, 0.34, 0.26, 0.26, body, sh, (0, 0, 0))
        el = bpy.data.objects.new(f'{name}.Elbow{k}', None)
        link(el, sh)
        el.location = (0, 0, -2.45)
        taper_box(f'{name}.Fore{k}', 2.6, 0.28, 0.28, 0.2, 0.2, body, el, (0, 0, 0))
        hand = bpy.data.objects.new(f'{name}.Hand{k}', None)
        link(hand, el)
        hand.location = (0, 0, -2.55)
        rbox(f'{name}.Palm{k}', (0.32, 0.18, 0.36), (0, 0, -0.12), (0, 0, 0), body, 0.05, 2, hand)
        for j, (sx, sp) in enumerate(((-0.12, -14), (-0.04, -5), (0.04, 5), (0.12, 14))):
            twig(f'{name}.Finger{k}{j}', body, hand, (sx, 0, -0.26), (6 + j * 2, sp * s, 0), 1.05 - abs(j - 1.5) * 0.12, 0.05, 3, 14)
        twig(f'{name}.Thumb{k}', body, hand, (s * 0.16, -0.06, -0.12), (20, s * 40, 0), 0.6, 0.05, 2, 12)
        rig.parts['arm_' + k], rig.parts['fore_' + k], rig.parts['hand_' + k] = sh, el, hand
    neck = bpy.data.objects.new(name + '.Neck', None)
    link(neck, spine)
    neck.location = (0, -0.05, 2.45)
    taper_box(name + '.NeckBone', 0.7, 0.3, 0.3, 0.26, 0.26, bone, neck, (0, 0, 0.7))
    head = bpy.data.objects.new(name + '.Skull', None)
    link(head, neck)
    head.location = (0, -0.05, 0.66)
    rig.parts['neck'], rig.parts['head'] = neck, head
    rbox(name + '.Cranium', (0.86, 0.92, 0.78), (0, 0.05, 0.36), (0, 0, 0), bone, 0.22, 4, head)
    # deer snout: tapers forward and a little down
    sn_piv = bpy.data.objects.new(name + '.SnoutPivot', None)
    link(sn_piv, head)
    sn_piv.location = (0, -0.3, 0.28)
    sn_piv.rotation_euler = (m.radians(-100), 0, 0)    # forward, slightly up: the hunched neck tips it down again
    taper_box(name + '.Snout', 1.15, 0.62, 0.5, 0.3, 0.22, bone, sn_piv, (0, 0, 0), bev=0.07)
    for s in (-1, 1):
        ball(f'{name}.EyeSocket{s}', 0.16, (s * 0.27, -0.36, 0.48), dark, (1.0, 0.6, 1.15), parent=head)
        ball(f'{name}.Glint{s}', 0.028, (s * 0.26, -0.45, 0.5), glint, parent=head)
        ball(f'{name}.Nostril{s}', 0.05, (s * 0.07, -0.06, -1.08), dark, (1, 1.4, 0.5), parent=sn_piv)
    for i in range(6):                                    # teeth along the lower jaw line of the snout
        rbox(f'{name}.Tooth{i}', (0.06, 0.1, 0.05), (-0.15 + i * 0.06, 0.16 + (i % 2) * 0.02, -0.55), (0, 0, 0), bone, 0.01, 1, sn_piv)
    for s, k in ((1, 'l'), (-1, 'r')):                    # broken antlers
        base = twig(f'{name}.Antler{k}', bone, head, (s * 0.32, 0.12, 0.72), (180 - 22, s * 38, 0), 1.25, 0.09, 3, -16, s * 8)
        twig(f'{name}.AntlerTine{k}', bone, base[0], (0, 0, -0.4), (-38, s * 34, 0), 0.6, 0.06, 2, 10)
        twig(f'{name}.AntlerTine2{k}', bone, base[1], (0, 0, -0.35), (30, -s * 20, 0), 0.4, 0.05, 2, 8)
    if cap:
        capo = r6.red_cap(head, name + '.RedCap', '#c8242b', scale=0.66)
        capo.location = (0, 0.08, 0.66)
        capo.rotation_euler = (m.radians(-8), 0, m.radians(6))
        rig.cap = capo
    root.location = loc
    root.rotation_euler.z = m.radians(facing)
    # resting pose: hunched, head pushed forward, arms hanging long
    # (torso lean +X tips the top forward; a child arm then needs -X to hang straight or reach forward)
    rig.pose(torso=(14, 0, 0), neck=(20, 0, 0), head=(-6, 0, 0), arm_l=(-20, 6, 0), arm_r=(-20, -6, 0),
             fore_l=(-12, 0, 0), fore_r=(-12, 0, 0), leg_l=(-4, 0, 0), leg_r=(-4, 0, 0), shin_l=(6, 0, 0), shin_r=(6, 0, 0))
    return rig


# ---------------------------------------------------------------- SCP-173
def scp173(loc=(0, 0, 0), facing=0.0, name='SCP173', scale=1.18):
    conc = look.zones(name + '.Concrete', '#7f7c76', [], pattern=('noise', dict(c1='#65625d', scale=9, detail=10, lo=0.42, hi=0.68)), rough=0.97, bump=0.35)
    rust = look.zones(name + '.Rust', '#6e3a22', [], pattern=('noise', dict(c1='#3a2116', scale=20, lo=0.3, hi=0.7)), rough=0.85, bump=0.3)
    c = r6.R6(name, '#8b877f', 'scp173', conc, (conc, conc), (conc, conc), scale, loc, facing, head=False)
    head = r6.box(name + '.Head', (1.15, 1.05, 1.25), (0, 0, 2.62), None, 0.12, 3, (0, 0, 2.0), c.torso)
    fm, fnode = r6.face_mat(name + '.Face', '#8b877f', 'scp173', fw=2.0)   # crude paint across the whole front
    head.data.materials.append(fm)
    c.head, c.face_mat, c.face_node = head, fm, fnode
    c.parts['head'] = head
    # tall and thin, arms too long - wrong in a way you notice
    c.torso.scale = (0.8, 0.85, 1.15)
    head.scale = (1 / 0.8, 1 / 0.85, 1 / 1.15)
    c.arm_l.scale = c.arm_r.scale = (1 / 0.8 * 0.75, 1 / 0.85 * 0.8, 1.45 / 1.15)
    c.arm_l.location.x, c.arm_r.location.x = 0.95, -0.95
    c.leg_l.scale = c.leg_r.scale = (0.8, 0.85, 1.08)
    c.leg_l.location.x, c.leg_r.location.x = 0.4, -0.4
    c.leg_l.location.z = c.leg_r.location.z = c.torso.location.z = 2.16    # longer legs: hips go up too
    for i, (part, p, r) in enumerate(((c.torso, (0.85, 0.2, 2.05), (12, -20, 0)), (c.torso, (-0.7, -0.1, 2.08), (-15, 25, 0)),
                                      (c.arm_l, (0.55, 0.1, -1.6), (8, 0, 0)), (c.leg_r, (-0.5, 0.15, -0.05), (180, 10, 0)),
                                      (head, (0.3, 0.2, 1.3), (10, 15, 0)), (c.torso, (0.0, 0.52, 1.2), (90, 0, 0)))):
        cyl(f'{name}.Rebar{i}', 0.04, 0.6, p, rust, 8, rot=r, parent=part)
    return c


# ---------------------------------------------------------------- Krampus
def horn(name, parent, side, mat):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.17
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    pts = [(0.28, 0.05, 1.02), (0.5, 0.1, 1.34), (0.8, 0.2, 1.55), (1.08, 0.3, 1.5), (1.24, 0.36, 1.26), (1.18, 0.3, 1.02),
           (1.0, 0.2, 0.94), (0.88, 0.12, 1.04)]
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts):
        sp.points[i].co = (side * x, y, z, 1.0)
        sp.points[i].radius = 1.0 - 0.85 * i / (len(pts) - 1)
    sp.use_smooth = True
    cu.splines[0].order_u = 3
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(mat)
    link(o, parent)
    return o


def krampus(loc=(0, 0, 0), facing=0.0, name='Krampus', scale=1.32):
    fur_p = ('noise', dict(c1='#1f1410', scale=14, detail=10, lo=0.35, hi=0.7))
    fur = look.zones(name + '.Fur', '#4a3226', [], pattern=fur_p, rough=1.0, bump=1.0)
    legs = look.zones(name + '.Legs', '#4a3226', [('Z', -2.1, -1.55, '#141010')], pattern=fur_p, rough=1.0, bump=1.0)
    arms = look.zones(name + '.Arms', '#4a3226', [('Z', -1.6, -1.2, '#2a1c16')], pattern=fur_p, rough=1.0, bump=1.0)
    hornm = look.zones(name + '.Horn', '#2b241f', [], pattern=('noise', dict(c1='#8a7a66', scale=4, lo=0.4, hi=0.9)), rough=0.6)
    c = r6.R6(name, '#3a2a22', 'krampus', fur, (arms, arms), (legs, legs), scale, loc, facing, face_index=r6.KRAMPUS_INDEX)
    for s in (-1, 1):
        horn(f'{name}.Horn{s}', c.head, s, hornm)
        rbox(f'{name}.Ear{s}', (0.5, 0.12, 0.2), (s * 0.78, 0.05, 0.85), (0, 0, s * -20), fur, 0.05, 2, c.head)
        rbox(f'{name}.Tuft{s}', (0.8, 1.1, 0.5), (s * 1.05, 0, 1.95), (0, s * 20, 0), fur, 0.2, 3, c.torso)
    rbox(name + '.Beard', (0.6, 0.35, 0.55), (0, -0.55, 0.08), (12, 0, 0), fur, 0.15, 3, c.head)
    tongue = look.flat(name + '.Tongue', '#d4495f', rough=0.35, spec=0.6)
    rbox(name + '.Tongue', (0.22, 0.12, 0.9), (0.05, -0.68, -0.05), (-12, 0, 6), tongue, 0.06, 3, c.head)
    chain = look.flat(name + '.Chain', '#7c7f84', rough=0.3, metal=1.0)
    for i in range(9):                                    # chain across the chest
        x = -0.95 + i * 0.24
        r6.torus(f'{name}.Link{i}', 0.11, 0.032, (x, -0.56, 1.75 - i * 0.16), chain, (90 if i % 2 else 0, 0, 40), c.torso)
    sack = look.zones(name + '.Sack', '#9b7a4f', [], pattern=('noise', dict(c1='#7a5c38', scale=25, lo=0.4, hi=0.6)), rough=1.0, bump=0.4)
    ball(name + '.Sack', 0.95, (-0.5, 0.95, 1.4), sack, (1.0, 0.8, 1.15), (0, 18, 0), c.torso)
    r6.cyl(name + '.SackTie', 0.2, 0.3, (-0.15, 0.85, 2.45), sack, 12, rot=(0, 18, 0), parent=c.torso)
    c.face('grin')
    return c


# ---------------------------------------------------------------- Bloody Mary
def mary_hand(loc=(0, 0, 0), rot=(0, 0, 0), name='MaryHand', scale=1.0):
    pale = look.zones(name + '.Skin', '#c9d1d4', [('Z', -0.2, 0.25, '#a9b3b8')], rough=0.45)
    nail = look.flat(name + '.Nail', '#1a1214', rough=0.3)
    root = bpy.data.objects.new(name, None)
    link(root)
    root.location = loc
    root.rotation_euler = [m.radians(a) for a in rot]
    root.scale = (scale,) * 3
    rbox(name + '.Arm', (0.8, 0.8, 2.0), (0, 0, 1.0), (0, 0, 0), pale, 0.1, 3, root)
    for j, sx in enumerate((-0.27, -0.09, 0.09, 0.27)):
        f = twig(f'{name}.Finger{j}', pale, root, (sx, 0, 0.02), ((j - 1.5) * 3, (j - 1.5) * 6, 0), 0.75 - abs(j - 1.5) * 0.08, 0.075, 2, -10)
        ball(f'{name}.Nail{j}', 0.05, (0, -0.03, -0.36), nail, (1, 0.6, 1.4), parent=f[-1])
    twig(name + '.Thumb', pale, root, (-0.42, -0.1, 0.3), (20, -40, 0), 0.4, 0.08, 2, -10)
    return Rig(root)
