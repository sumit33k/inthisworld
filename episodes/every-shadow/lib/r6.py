"""r6.py - Roblox R6 characters built from code: six rounded blocks (head, torso, two arms, two legs) with real joint
pivots, a face decal that swaps expressions by atlas index, clothes as colour zones plus a few real pieces (hood,
pocket, collar, buttons), hair and hats from rounded blocks. No rig file needed.

Units: 1 Blender unit = 1 Roblox stud (Leo is 5.2 tall). Characters face -Y (toward a camera at -Y).
Joints like Roblox Motor6D: shoulders at the torso edge 0.5 below its top, hips under the torso, neck on top.
Pose with c.pose(frame, arm_l=(fwd, side), ...) in degrees; faces with c.face('scared', frame).
"""
import json
import math as m
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import look
from .look import srgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACES = os.path.join(ROOT, 'assets', 'faces')
_FJ = json.load(open(os.path.join(FACES, 'faces.json')))
GRID = _FJ['grid']
FACE_INDEX = {n: i for i, n in enumerate(_FJ['faces'])}
KRAMPUS_INDEX = {n: i for i, n in enumerate(_FJ['krampus'])}

HEAD_R, HEAD_H = 0.62, 1.2
FACE_W, FACE_H, FACE_DV = 1.45, 1.45, -0.03   # size of the face cell on the head front: bigger = bigger features
                                               # (1.45 puts the eyes 0.39 apart, a third of the head, like Roblox)


# ---------------------------------------------------------------- mesh helpers
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def mesh_obj(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return bpy.data.objects.new(name, me)


def bevel(o, width, seg=4, angle=40):
    mod = o.modifiers.new('Bevel', 'BEVEL')
    mod.width = width
    mod.segments = seg
    mod.limit_method = 'ANGLE'
    mod.angle_limit = m.radians(angle)
    mod.harden_normals = True
    return mod


def box(name, size, center, mat=None, bev=0.08, seg=4, pivot=(0, 0, 0), parent=None):
    """Rounded box. The object's origin is `pivot` (a joint); `center` is where the box sits (both in the
    parent's space)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    off = Vector(center) - Vector(pivot)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + off
    o = mesh_obj(name, bm, mat)
    o.location = pivot
    link(o, parent)
    if bev:
        bevel(o, bev, seg)
    return o


def rbox(name, size, center, rot=(0, 0, 0), mat=None, bev=0.06, seg=3, parent=None):
    """Rounded box with its own rotation (degrees), origin at its centre."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = mesh_obj(name, bm, mat)
    o.location = center
    o.rotation_euler = [m.radians(a) for a in rot]
    link(o, parent)
    if bev:
        bevel(o, bev, seg)
    return o


def cyl(name, r, h, center, mat=None, seg=32, r2=None, rot=(0, 0, 0), bev=0.0, parent=None, pivot=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = mesh_obj(name, bm, mat)
    o.location = center
    o.rotation_euler = [m.radians(a) for a in rot]
    link(o, parent)
    if bev:
        bevel(o, bev, 4, 30)
    return o


def ball(name, r, center, mat=None, scale=(1, 1, 1), rot=(0, 0, 0), parent=None, seg=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    o = mesh_obj(name, bm, mat)
    o.location = center
    o.rotation_euler = [m.radians(a) for a in rot]
    link(o, parent)
    return o


def torus(name, R, r, center, mat=None, rot=(0, 0, 0), parent=None):
    bm = bmesh.new()
    segs, rings = 24, 10
    verts = []
    for i in range(segs):
        a = 2 * m.pi * i / segs
        row = []
        for j in range(rings):
            b = 2 * m.pi * j / rings
            row.append(bm.verts.new(((R + r * m.cos(b)) * m.cos(a), (R + r * m.cos(b)) * m.sin(a), r * m.sin(b))))
        verts.append(row)
    for i in range(segs):
        for j in range(rings):
            bm.faces.new((verts[i][j], verts[(i + 1) % segs][j], verts[(i + 1) % segs][(j + 1) % rings], verts[i][(j + 1) % rings]))
    o = mesh_obj(name, bm, mat)
    o.location = center
    o.rotation_euler = [m.radians(a) for a in rot]
    link(o, parent)
    return o


def head_mesh(name, mat, parent, pivot=(0, 0, 4.0), r=HEAD_R, h=HEAD_H):
    """The classic Roblox head: a rounded cylinder sitting on the neck pivot."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    o = mesh_obj(name, bm, mat)
    o.location = pivot
    link(o, parent)
    bevel(o, 0.24, 7, 30)
    return o


# ---------------------------------------------------------------- face decal material
def face_mat(name, skin, atlas, fw=None):
    """Skin with the expression atlas on the front of the head. Value node 'FaceIdx' picks the cell.
    fw = size of the face cell on the head (default FACE_W)."""
    fw = fw or FACE_W
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.5
    bsdf.inputs['Specular IOR Level'].default_value = 0.3
    N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs[0])

    def math(op, a, b=None, val=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L.new(x, n.inputs[i])
        if op in ('MULTIPLY_ADD',):
            n.inputs[2].default_value = val
        return n.outputs[0]

    u = math('ADD', math('DIVIDE', sep.outputs[0], fw), 0.5)
    v = math('ADD', math('DIVIDE', math('SUBTRACT', sep.outputs[2], HEAD_H / 2), fw * FACE_H / FACE_W), 0.5 + FACE_DV)
    u = math('MINIMUM', math('MAXIMUM', u, 0.002), 0.998)
    v = math('MINIMUM', math('MAXIMUM', v, 0.002), 0.998)
    idx = N.new('ShaderNodeValue')
    idx.name = idx.label = 'FaceIdx'
    idx.outputs[0].default_value = 0
    col = math('FLOOR', math('MODULO', idx.outputs[0], GRID))
    row = math('FLOOR', math('DIVIDE', idx.outputs[0], GRID))
    au = math('DIVIDE', math('ADD', col, u), GRID)
    av = math('DIVIDE', math('ADD', math('SUBTRACT', GRID - 1, row), v), GRID)
    comb = N.new('ShaderNodeCombineXYZ')
    L.new(au, comb.inputs[0])
    L.new(av, comb.inputs[1])
    tex = N.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(os.path.join(FACES, atlas + '.png'), check_existing=True)
    tex.extension = 'CLIP'
    tex.interpolation = 'Cubic'
    L.new(comb.outputs[0], tex.inputs['Vector'])
    front = N.new('ShaderNodeMapRange')
    front.inputs['From Min'].default_value, front.inputs['From Max'].default_value = 0.0, -0.3
    L.new(sep.outputs[1], front.inputs['Value'])
    a = math('MULTIPLY', tex.outputs['Alpha'], front.outputs[0])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(a, mix.inputs[0])
    next(s for s in mix.inputs if s.name == 'A' and s.type == 'RGBA').default_value = srgb(skin)
    L.new(tex.outputs['Color'], next(s for s in mix.inputs if s.name == 'B' and s.type == 'RGBA'))
    L.new(next(s for s in mix.outputs if s.name == 'Result' and s.type == 'RGBA'), bsdf.inputs['Base Color'])
    return mat, idx


# ---------------------------------------------------------------- animation helpers
def fcurves(id_data):
    ad = getattr(id_data, 'animation_data', None)
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, 'fcurves'):
        return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            bag = strip.channelbag(ad.action_slot)
            if bag:
                out += list(bag.fcurves)
    return out


def constant(id_data, contains):
    for fc in fcurves(id_data):
        if contains in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


# ---------------------------------------------------------------- the character
class R6:
    """parts: root (feet), torso (hip pivot), head (neck pivot), arm_l/arm_r (shoulder pivots), leg_l/leg_r (hip pivots).
    _l = the character's left = +X (screen right when it faces the camera)."""

    def __init__(self, name, skin, atlas, shirt, arms=None, legs=None, scale=1.0, location=(0, 0, 0), facing=0.0,
                 face_index=None, head=True):
        self.name = name
        self.root = bpy.data.objects.new(name, None)
        self.root.empty_display_size = 0.5
        link(self.root)
        self.skin = skin
        self.face_index = face_index or FACE_INDEX
        self.torso = box(f'{name}.Torso', (2, 1, 2), (0, 0, 3), shirt, 0.1, 4, (0, 0, 2), self.root)
        if head:
            self.face_mat, self.face_node = face_mat(f'{name}.Face', skin, atlas)
            self.head = head_mesh(f'{name}.Head', self.face_mat, self.torso, (0, 0, 2.0))
        else:
            self.head = None
        arms = arms or (shirt, shirt)
        legs = legs or (shirt, shirt)
        # child positions are relative to the torso's pivot (hips at z 2)
        self.arm_r = box(f'{name}.ArmR', (1, 1, 2), (-1.5, 0, 1.0), arms[0], 0.1, 4, (-1.0, 0, 1.5), self.torso)
        self.arm_l = box(f'{name}.ArmL', (1, 1, 2), (1.5, 0, 1.0), arms[1], 0.1, 4, (1.0, 0, 1.5), self.torso)
        self.leg_r = box(f'{name}.LegR', (1, 1, 2), (-0.5, 0, 1.0), legs[0], 0.1, 4, (-0.5, 0, 2.0), self.root)
        self.leg_l = box(f'{name}.LegL', (1, 1, 2), (0.5, 0, 1.0), legs[1], 0.1, 4, (0.5, 0, 2.0), self.root)
        self.root.location = location
        self.root.rotation_euler.z = m.radians(facing)
        self.root.scale = (scale,) * 3
        self.parts = dict(torso=self.torso, head=self.head, arm_l=self.arm_l, arm_r=self.arm_r, leg_l=self.leg_l, leg_r=self.leg_r)

    # ---- posing: angles in degrees. arm/leg = (forward swing, sideways out, twist); head = (nod, turn, tilt)
    def pose(self, frame=None, **kw):
        for part, ang in kw.items():
            o = self.parts[part]
            if part in ('arm_l', 'arm_r', 'leg_l', 'leg_r'):
                fwd, out = ang[0], ang[1] if len(ang) > 1 else 0
                tw = ang[2] if len(ang) > 2 else 0
                side = 1 if part.endswith('_l') else -1
                o.rotation_euler = (m.radians(-fwd), m.radians(-out * side), m.radians(tw))
            elif part in ('head', 'torso'):      # (nod / lean forward, turn to its left, tilt)
                o.rotation_euler = (m.radians(ang[0]), m.radians(ang[2] if len(ang) > 2 else 0), m.radians(ang[1]))
            if frame is not None:
                o.keyframe_insert('rotation_euler', frame=frame)
        return self

    def face(self, name, frame=None):
        self.face_node.outputs[0].default_value = self.face_index[name] if isinstance(name, str) else name
        if frame is not None:
            self.face_node.outputs[0].keyframe_insert('default_value', frame=frame)
            constant(self.face_mat.node_tree, 'default_value')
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


# ---------------------------------------------------------------- hair, hats, accessories (parented to the head)
# head-local space: origin on the neck, z up to 1.2, front = -y, radius 0.62
def hair_shell(name, mat, head, low=0.78, back_low=0.3, r=HEAD_R + 0.06):
    """Cap of hair over the top and down the back of the head, leaving the face free."""
    parts = []
    bm = bmesh.new()
    top = HEAD_H + 0.1
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=top - low)
    for v in bm.verts:
        v.co.z += (top + low) / 2
    o = mesh_obj(name, bm, mat)
    link(o, head)
    bevel(o, 0.26, 6, 30)
    parts.append(o)
    # the back of the head
    parts.append(rbox(name + '.Back', (2 * r * 0.92, r, top - back_low), (0, r * 0.5, (top + back_low) / 2), mat=mat, bev=0.2, parent=head))
    return parts


def hair_curtain(mat, head, name, low=0.3, high=1.0, front=-0.3, r=HEAD_R + 0.07, thick=0.12):
    """Hair hanging around the back and the sides of the head (open at the front): bobs, long hair, locks."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=r, radius2=r, depth=high - low)
    for v in bm.verts:
        v.co.z += (high + low) / 2
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < front], context='FACES')
    o = mesh_obj(name, bm, mat)
    link(o, head)
    o.modifiers.new('Solid', 'SOLIDIFY').thickness = thick
    bevel(o, 0.04, 2)
    return o


def hair_messy(mat, head, name):
    p = hair_shell(name, mat, head, low=0.86)
    spikes = [((-0.42, -0.36, 1.12), (25, 0, 30)), ((-0.12, -0.44, 1.16), (34, 0, 8)), ((0.2, -0.42, 1.14), (30, 0, -18)),
              ((0.46, -0.3, 1.08), (20, 0, -38)), ((-0.25, 0.05, 1.32), (8, -14, 18)), ((0.18, 0.1, 1.33), (-6, 12, -12)),
              ((0.0, -0.18, 1.3), (22, 0, 0)), ((-0.55, 0.1, 1.05), (0, -32, 0)), ((0.57, 0.12, 1.05), (0, 30, 0))]
    for i, (c, r) in enumerate(spikes):
        p.append(rbox(f'{name}.Spike{i}', (0.36, 0.32, 0.42), c, r, mat, 0.09, 3, head))
    p.append(rbox(f'{name}.Fringe', (0.5, 0.2, 0.26), (-0.18, -0.6, 0.98), (14, 0, 12), mat, 0.08, 3, head))
    return p


def hair_ponytail(mat, head, name, tie='#c94a5a'):
    p = hair_shell(name, mat, head, low=0.9)
    p.append(hair_curtain(mat, head, name + '.Sides', low=0.42, high=1.0, front=-0.42))
    for s in (-1, 1):       # swept fringe from a side part
        p.append(rbox(f'{name}.Sweep{s}', (0.62, 0.2, 0.26), (s * 0.3, -0.6, 1.0), (14, 0, s * -14), mat, 0.09, 3, head))
    p.append(ball(f'{name}.Knot', 0.24, (0, 0.72, 0.95), mat, parent=head))
    p.append(rbox(f'{name}.Tail', (0.32, 0.3, 1.0), (0, 0.86, 0.45), (-12, 0, 0), mat, 0.14, 4, head))
    p.append(torus(f'{name}.Tie', 0.15, 0.05, (0, 0.8, 0.9), look.flat('Tie' + name, tie), (70, 0, 0), head))
    return p


def hair_pigtails(mat, head, name, band='#ff6fa0'):
    p = hair_shell(name, mat, head, low=0.9)
    p.append(rbox(f'{name}.Fringe', (1.0, 0.2, 0.24), (0, -0.6, 1.0), (14, 0, 0), mat, 0.08, 3, head))
    bm = look.flat('Band' + name, band)
    for s in (-1, 1):
        p.append(ball(f'{name}.Tail{s}', 0.3, (s * 0.85, 0.1, 0.62), mat, (0.8, 0.8, 1.3), (0, s * 18, 0), head))
        p.append(torus(f'{name}.Band{s}', 0.14, 0.06, (s * 0.72, 0.08, 0.85), bm, (0, s * 70, 0), head))
    return p


def hair_bun(mat, head, name):
    p = hair_shell(name, mat, head, low=0.92)
    p.append(ball(f'{name}.Bun', 0.34, (0, 0.25, 1.38), mat, (1, 1, 0.85), parent=head))
    for i, x in enumerate((-0.3, 0.0, 0.3)):
        p.append(rbox(f'{name}.Wave{i}', (0.34, 0.16, 0.14), (x, -0.62, 1.02), (16, 0, 0), mat, 0.06, 3, head))
    return p


def hair_bob(mat, head, name):
    p = hair_shell(name, mat, head, low=0.95, back_low=0.12)
    p.append(hair_curtain(mat, head, name + '.Curtain', low=0.22, high=1.0, front=-0.36, thick=0.16))
    p.append(rbox(f'{name}.Bangs', (1.15, 0.22, 0.3), (0, -0.6, 1.02), (10, 0, 0), mat, 0.1, 3, head))
    return p


def hair_short(mat, head, name):
    return hair_shell(name, mat, head, low=0.98, back_low=0.4, r=HEAD_R + 0.035)


def hair_horseshoe(mat, head, name):
    """Bald on top, a ring of hair around the back and the sides."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=HEAD_R + 0.05, radius2=HEAD_R + 0.05, depth=0.42)
    for v in bm.verts:
        v.co.z += 0.72
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -0.25], context='FACES')
    o = mesh_obj(name, bm, mat)
    link(o, head)
    o.modifiers.new('Solid', 'SOLIDIFY').thickness = 0.08
    bevel(o, 0.03, 2)
    return [o]


def red_cap(head, name='RedCap', color='#c8242b', scale=1.0):
    """Dad's baseball cap - the key prop (the same object type sits on the Skinwalker's skull)."""
    mat = look.flat('RedCap', color, rough=0.75)
    dark = look.flat('RedCapDark', '#7d1418', rough=0.8)
    root = bpy.data.objects.new(name, None)
    link(root, head)
    root.location = (0, 0, HEAD_H * 0.86)
    root.scale = (scale,) * 3
    crown = ball(name + '.Crown', 0.7, (0, 0.02, 0.0), mat, (1.0, 1.02, 0.74), parent=root)
    bm = bmesh.new()
    bm.from_mesh(crown.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context='VERTS')
    bm.to_mesh(crown.data)
    bm.free()
    crown.modifiers.new('Solid', 'SOLIDIFY').thickness = 0.05
    rbox(name + '.Brim', (1.05, 0.8, 0.07), (0, -0.84, -0.02), (14, 0, 0), dark, 0.05, 3, root)
    ball(name + '.Button', 0.08, (0, 0.02, 0.52), mat, (1, 1, 0.6), parent=root)
    rbox(name + '.Band', (1.38, 1.38, 0.08), (0, 0.02, 0.03), (0, 0, 0), dark, 0.04, 2, root)
    return root


def glasses(head, name='Glasses', color='#3a2e2a'):
    mat = look.flat(name, color, rough=0.35, metal=0.4)
    lens = look.flat(name + 'Lens', '#dfe9ee', rough=0.05)
    y = -HEAD_R - 0.06
    z = HEAD_H / 2 + (0.555 - 0.5 - FACE_DV) * FACE_H
    dx = (0.5 - 0.365) * FACE_W
    for s in (-1, 1):
        torus(f'{name}.Rim{s}', 0.13, 0.022, (s * dx, y, z), mat, (90, 0, 0), head)
    rbox(name + '.Bridge', (0.1, 0.03, 0.03), (0, y, z + 0.03), mat=mat, bev=0.01, parent=head)
    for s in (-1, 1):
        rbox(f'{name}.Arm{s}', (0.03, 0.62, 0.03), (s * 0.6, -0.3, z), mat=mat, bev=0.01, parent=head)
    return mat


# ---------------------------------------------------------------- clothes (materials) and pieces
def shirt_mats(name, kind, color, color2=None, pants='#2d3340', shoes='#1d1d22', skin='#ecc49c', inner='#f2efe6'):
    """(torso, (arm_r, arm_l), (leg_r, leg_l)) materials. Object coords: torso z 0..2 above the hip pivot,
    arms z -1.5..0.5 around the shoulder pivot (hands at the bottom), legs z -2..0."""
    hand = ('Z', -1.6, -1.18, skin)
    pants_band = ('Z', 0.0, 0.32, pants)
    if kind == 'hoodie':
        torso = look.zones(name + '.Shirt', color, [pants_band], rough=0.8, bump=0.15)
        arm = look.zones(name + '.Sleeve', color, [('Z', -1.32, -1.18, color2 or color), hand], rough=0.8, bump=0.15)
    elif kind == 'flannel':
        pat = ('plaid', dict(c1=color2 or '#2a2a2a', c2='#e8d9b0', scale=2.6))
        torso = look.zones(name + '.Shirt', color, [pants_band], pattern=pat, rough=0.85)
        arm = look.zones(name + '.Sleeve', color, [hand], pattern=pat, rough=0.85)
    elif kind == 'cardigan':
        knit = ('knit', dict(c1=color2 or '#ffffff', scale=16))
        torso = look.zones(name + '.Shirt', color, [('X', -0.22, 0.22, inner), pants_band], pattern=knit, rough=0.9)
        arm = look.zones(name + '.Sleeve', color, [hand], pattern=knit, rough=0.9)
    elif kind == 'pajamas':
        dots = ('dots', dict(c1=color2 or '#ffffff', scale=5.5, size=0.12))
        torso = look.zones(name + '.Shirt', color, [], pattern=dots, rough=0.8)
        arm = look.zones(name + '.Sleeve', color, [hand], pattern=dots, rough=0.8)
        pants = color
    elif kind == 'jacket':
        torso = look.zones(name + '.Shirt', color, [('X', -0.05, 0.05, color2 or '#d8d8d8'), pants_band], rough=0.55)
        arm = look.zones(name + '.Sleeve', color, [hand], rough=0.55)
    elif kind == 'robe':
        torso = look.zones(name + '.Shirt', color, [('X', -0.18, 0.18, inner)], pattern=('noise', dict(c1=color2 or color, scale=12, lo=0.4, hi=0.6)), rough=0.95)
        arm = look.zones(name + '.Sleeve', color, [hand], pattern=('noise', dict(c1=color2 or color, scale=12, lo=0.4, hi=0.6)), rough=0.95)
    else:
        torso = look.zones(name + '.Shirt', color, [pants_band], rough=0.7)
        arm = look.zones(name + '.Sleeve', color, [('Z', -1.6, -0.35, skin)], rough=0.7)
    if kind == 'pajamas':
        leg = look.zones(name + '.Pants', pants, [('Z', -2.1, -1.7, skin)], pattern=('dots', dict(c1=color2 or '#ffffff', scale=5.5, size=0.12)), rough=0.8)
    else:
        leg = look.zones(name + '.Pants', pants, [('Z', -2.1, -1.62, shoes)], rough=0.75)
    return torso, (arm, arm), (leg, leg)


def hood(c, color):
    """Hoodie: hood lying behind the neck, front pocket, two strings."""
    mat = look.zones(c.name + '.Hood', color, [], rough=0.8, bump=0.15)
    rbox(c.name + '.HoodBack', (1.6, 0.5, 0.55), (0, 0.55, 1.98), (-18, 0, 0), mat, 0.2, 4, c.torso)
    rbox(c.name + '.Pocket', (1.3, 0.06, 0.55), (0, -0.52, 0.6), (0, 0, 0), mat, 0.04, 2, c.torso)
    strings = look.flat(c.name + '.String', '#f1efe8', rough=0.6)
    for s in (-1, 1):
        cyl(f'{c.name}.String{s}', 0.035, 0.55, (s * 0.22, -0.53, 1.68), strings, 8, parent=c.torso)


def collar(c, color):
    mat = look.flat(c.name + '.Collar', color, rough=0.8)
    for s in (-1, 1):
        rbox(f'{c.name}.Collar{s}', (0.5, 0.12, 0.3), (s * 0.28, -0.5, 1.88), (0, 0, s * 35), mat, 0.04, 2, c.torso)


def buttons(c, color='#e8e2d4', n=4, x=0.27):
    mat = look.flat(c.name + '.Btn', color, rough=0.4)
    for i in range(n):
        cyl(f'{c.name}.Btn{i}', 0.055, 0.04, (x, -0.52, 1.65 - i * 0.38), mat, 12, rot=(90, 0, 0), parent=c.torso)


def backpack(c, color='#2f7fd1', strap='#1d3e66'):
    mat = look.zones(c.name + '.Pack', color, [('Z', 0.85, 1.05, strap)], rough=0.6)
    rbox(c.name + '.Pack', (1.5, 0.6, 1.6), (0, 0.8, 1.05), (0, 0, 0), mat, 0.18, 4, c.torso)
    sm = look.flat(c.name + '.Strap', strap, rough=0.7)
    for s in (-1, 1):
        rbox(f'{c.name}.Strap{s}', (0.22, 0.08, 1.95), (s * 0.55, -0.52, 1.0), (0, 0, 0), sm, 0.03, 2, c.torso)


def robe_skirt(c, color, belt='#8a5a3a'):
    mat = look.zones(c.name + '.RobeSkirt', color, [], pattern=('noise', dict(c1=color, scale=12)), rough=0.95)
    rbox(c.name + '.Skirt', (2.08, 1.08, 1.3), (0, 0, -0.55), (0, 0, 0), mat, 0.1, 3, c.torso)
    rbox(c.name + '.Belt', (2.1, 1.1, 0.18), (0, 0, 0.3), (0, 0, 0), look.flat(c.name + '.Belt', belt), 0.05, 2, c.torso)
