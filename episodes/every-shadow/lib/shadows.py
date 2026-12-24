"""shadows.py - the shadows of "Every Shadow". A shadow here is a figure of its own, not a light effect: a complete
posable character in one near-black material, squashed flat against a wall or the ground. So it can wave, turn its head
and reach while its owner stands still.

  sh = shadows.make('luna'); sh.pose(arm_r=(0, 150)); shadows.on_wall(sh, (x, wall_y, z))
  shadows.no_real_shadow(owner)   the owner must not cast a second, normal shadow

Kinds: nova, luna, finn, pirate, ballerina, dog."""
import math as m

import bmesh
import bpy

from . import cast, look, r6

FLAT = 0.012
DARK = '#0a0b14'


def tree_of(o):
    out, stack = [], [o]
    while stack:
        x = stack.pop()
        out.append(x)
        stack += list(x.children)
    return out


def no_real_shadow(c):
    for o in tree_of(c.root):
        o.visible_shadow = False
    return c


def ink():
    return look.flat('ShadowInk', DARK, rough=1.0, spec=0.0)


def poly(name, pts, parent, loc=(0, 0, 0), depth=0.2):
    """A cut-out shape from (x, z) points: hats, blades, feathers."""
    bm = bmesh.new()
    a = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    b = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    n = len(pts)
    fs = [bm.faces.new(a), bm.faces.new(b[::-1])] + [bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])) for i in range(n)]
    bmesh.ops.triangulate(bm, faces=fs[:2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = r6.mesh_obj(name, bm, ink(), smooth=False)
    o.location = loc
    r6.link(o, parent)
    return o


class Fig:
    """A small figure with named pivots, for the bodies that are not R6 (the ballerina, the dog)."""

    def __init__(self, name):
        self.name = name
        self.root = bpy.data.objects.new(name, None)
        r6.link(self.root)
        self.parts = {}

    def pivot(self, key, loc, parent=None, rot=(0, 0, 0)):
        e = bpy.data.objects.new(f'{self.name}.{key}', None)
        r6.link(e, parent or self.root)
        e.location = loc
        e.rotation_euler = [m.radians(a) for a in rot]
        self.parts[key] = e
        return e

    def turn(self, key, deg, frame=None):
        """Swing a part in the plane of the wall."""
        self.parts[key].rotation_euler.y = m.radians(deg)
        if frame is not None:
            self.parts[key].keyframe_insert('rotation_euler', frame=frame)
        return self


def _person(name, scale=1.0):
    k = ink()
    return r6.R6(name, '#000000', 'nova', k, (k, k), (k, k), scale)


def _nova(name):
    c = _person(name, 0.92)
    cast.hair_pixie(ink(), c.head, name + '.Hair')
    return c


def _luna(name):
    c = _person(name, 0.94)
    _, c.braids = cast.hair_luna(ink(), c.head, name + '.Hair', swing=62)
    c.pose(arm_l=(0, 9), arm_r=(0, 9))
    return c


def _finn(name):
    c = _person(name, 0.93)
    cast.hair_bowl(ink(), c.head, name + '.Hair')
    return c


def _pirate(name):
    k = ink()
    c = _person(name, 1.08)
    h = c.head
    hat = [(-1.45, 1.72), (-1.2, 1.12), (-0.6, 0.9), (0, 0.86), (0.6, 0.9), (1.2, 1.12), (1.45, 1.72), (0.95, 1.62), (0.62, 2.02),
           (0.25, 2.2), (-0.25, 2.2), (-0.62, 2.02), (-0.95, 1.62)]
    poly(f'{name}.Hat', hat, h)
    poly(f'{name}.Feather', [(0.5, 1.75), (0.72, 2.45), (1.12, 2.95), (1.6, 3.1), (1.42, 2.6), (1.05, 2.1), (0.75, 1.7)], h)
    r6.rbox(f'{name}.Beard', (0.7, 0.2, 0.75), (0, -0.3, -0.12), (0, 45, 0), k, 0.08, 3, h)
    for s in (-1, 1):                                                    # the coat tails
        r6.rbox(f'{name}.Tail{s}', (0.95, 0.4, 1.35), (s * 0.82, 0, -0.42), (0, -s * 16, 0), k, 0.1, 3, c.torso)
    c.leg_l.hide_render = True                                           # the wooden leg
    r6.cyl(f'{name}.Peg', 0.17, 1.95, (0.62, 0, 1.0), k, 14, r2=0.3, parent=c.root)
    sw = bpy.data.objects.new(f'{name}.Sword', None)
    r6.link(sw, c.arm_r)
    sw.location = (-0.5, 0, -1.35)
    r6.rbox(f'{name}.Guard', (0.22, 0.2, 0.95), (0, 0, 0), (0, 0, 0), k, 0.06, 2, sw)
    poly(f'{name}.Blade', [(-0.05, 0.13), (-0.8, 0.16), (-1.6, 0.3), (-2.4, 0.62), (-3.0, 1.05), (-2.72, 0.4), (-1.9, -0.08), (-1.0, -0.24), (-0.05, -0.2)], sw)                                # a cutlass
    c.sword = sw
    sw.rotation_euler.y = m.radians(-42)
    c.pose(arm_r=(0, 112), arm_l=(0, 34), head=(0, 0, -5))
    return c


def _ballerina(name):
    k = ink()
    f = Fig(name)
    body = f.pivot('body', (0, 0, 2.55))
    r6.rbox(f'{name}.Bodice', (0.78, 0.4, 1.25), (0, 0, 0.7), mat=k, bev=0.18, seg=4, parent=body)
    r6.cyl(f'{name}.Tutu', 1.75, 0.34, (0, 0, 0.14), k, 40, r2=0.75, parent=body)
    r6.cyl(f'{name}.Tutu2', 1.35, 0.2, (0, 0, -0.06), k, 40, r2=1.7, parent=body)
    r6.cyl(f'{name}.Neck', 0.13, 0.5, (0, 0, 1.45), k, 12, parent=body)
    head = f.pivot('head', (0, 0, 1.6), body)
    r6.head_mesh(f'{name}.Head', k, head, (0, 0, 0), r=0.4, h=0.78)
    r6.ball(f'{name}.Bun', 0.23, (0, 0, 0.94), k, parent=head, seg=16)
    for s in (-1, 1):                                                    # arms in a round frame above the head
        a = f.pivot('arm_l' if s > 0 else 'arm_r', (s * 0.36, 0, 1.22), body, (0, s * 42, 0))
        r6.rbox(f'{name}.Upper{s}', (0.24, 0.24, 1.15), (0, 0, 0.5), mat=k, bev=0.1, seg=3, parent=a)
        e = f.pivot('hand_l' if s > 0 else 'hand_r', (0, 0, 1.02), a, (0, -s * 78, 0))
        r6.rbox(f'{name}.Fore{s}', (0.2, 0.2, 1.0), (0, 0, 0.42), mat=k, bev=0.09, seg=3, parent=e)
    st = f.pivot('leg_stand', (0.0, 0, 0), body)
    r6.cyl(f'{name}.Stand', 0.09, 2.6, (0, 0, -1.25), k, 14, r2=0.24, parent=st)
    th = f.pivot('leg_lift', (0.1, 0, 0), body, (0, -62, 0))             # passe: the knee out, the toe at the other knee
    r6.cyl(f'{name}.Thigh', 0.16, 1.35, (0, 0, -0.65), k, 14, r2=0.22, parent=th)
    kn = f.pivot('knee', (0, 0, -1.28), th, (0, 118, 0))
    r6.cyl(f'{name}.Shin', 0.07, 1.4, (0, 0, -0.66), k, 14, r2=0.17, parent=kn)
    return f


def _dog(name):
    """Seen from the side, nose toward -x."""
    k = ink()
    f = Fig(name)
    r6.rbox(f'{name}.Body', (2.3, 0.5, 1.0), (0.2, 0, 1.55), mat=k, bev=0.25, seg=4, parent=f.root)
    r6.rbox(f'{name}.Chest', (0.95, 0.5, 1.2), (-0.65, 0, 1.6), mat=k, bev=0.25, seg=4, parent=f.root)
    head = f.pivot('head', (-0.9, 0, 2.1), None, (0, 6, 0))
    r6.rbox(f'{name}.Neck', (0.6, 0.4, 0.8), (-0.08, 0, 0.1), (0, -24, 0), k, 0.15, 3, head)
    r6.rbox(f'{name}.Head', (0.95, 0.5, 0.82), (-0.4, 0, 0.62), mat=k, bev=0.18, seg=4, parent=head)
    r6.rbox(f'{name}.Snout', (0.72, 0.4, 0.42), (-1.02, 0, 0.46), mat=k, bev=0.13, seg=4, parent=head)
    r6.rbox(f'{name}.EarA', (0.3, 0.12, 0.62), (-0.12, 0, 1.2), (0, 12, 0), k, 0.1, 3, head)
    r6.rbox(f'{name}.EarB', (0.28, 0.12, 0.52), (-0.55, 0, 1.12), (0, -10, 0), k, 0.1, 3, head)
    for i, x in enumerate((-0.85, -0.4, 0.8, 1.2)):
        r6.rbox(f'{name}.Leg{i}', (0.3, 0.3, 1.3), (x, 0, 0.65), (0, (-6, 8, -8, 6)[i], 0), k, 0.1, 3, f.root)
    tail = f.pivot('tail', (1.3, 0, 1.9), None, (0, 34, 0))
    r6.rbox(f'{name}.Tail', (0.24, 0.2, 1.3), (0, 0, 0.55), mat=k, bev=0.1, seg=3, parent=tail)
    return f


KINDS = dict(nova=_nova, luna=_luna, finn=_finn, pirate=_pirate, ballerina=_ballerina, dog=_dog)


def make(kind, name=None):
    sh = KINDS[kind](name or 'Shadow.' + kind)
    k = ink()
    for o in tree_of(sh.root):
        o.visible_shadow = False
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(k)
    sh.size = sh.root.scale.x
    return sh


def on_wall(sh, loc, facing=0.0, scale=1.0, tall=1.0, mirror=False, off=0.04):
    """Flat on a wall. loc = the feet on the wall's surface; facing = where the wall looks (0 = toward -y).
    off = distance from the wall: 0.2 in rooms, so skirting boards and rails do not cut through the shadow."""
    s = sh.size * scale
    sh.root.rotation_mode = 'XYZ'
    sh.root.rotation_euler = (0, 0, m.radians(facing))
    sh.root.scale = (-s if mirror else s, FLAT, s * tall)
    d = m.radians(facing)
    sh.root.location = (loc[0] + off * m.sin(d), loc[1] - off * m.cos(d), loc[2])
    return sh


def on_ground(sh, loc, heading=0.0, scale=1.0, long=1.5):
    """Lying on the ground from the owner's feet. heading: 0 = toward +y, 90 = toward -x (degrees)."""
    s = sh.size * scale
    sh.root.rotation_mode = 'XYZ'
    sh.root.rotation_euler = (m.radians(-90), 0, m.radians(heading))
    sh.root.scale = (s, FLAT, s * long)
    sh.root.location = (loc[0], loc[1], loc[2] + 0.04)
    return sh
