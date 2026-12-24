"""sets.py - the places of "The Hunting Card", built from code in the Roblox block style.

  leo_house()    Leo's house: rooms you can walk through (hall with stairs, Leo's room, the sister's room, Mom's room,
                 dining room), porch, roof, yard, fence, the pine woods and the moon. One model for every house shot,
                 so the chase (room -> hall -> stairs -> open front door -> the woods) is one real path.
  town()         the snowy little street at night (warm windows, lanterns, three front doors in a row)
  school()       school hallway with lockers (daytime, Mia and SCP-173)
  bathroom()     the neighbour's bathroom (empty mirror frame) and his hall of covered mirrors
  grandma_room() Grandma's living room (fireplace, rocking chair, window to the snowy street)

Every builder returns a Set: .marks (named spots: (x, y, z), facing in degrees), .lights (named light groups),
.parts (doors, clock, photo ...) and .use(*groups) to switch the light groups for a shot.
Units are studs (Leo is 5.2 tall). Facing: 0 = toward -y, 90 = toward +x, 180 = toward +y, -90 = toward -x.
"""
import math as m
import os
import random

import bmesh
import bpy
from mathutils import Vector

from . import look, props, r6
from .props import mat

T = 0.3          # one wall layer; a wall between two rooms is two layers (0.6), an outside wall is shell + layer


class Set:
    def __init__(self, name):
        self.name = name
        self.marks = {}
        self.lights = {}
        self.parts = {}

    def light(self, group, obj):
        if isinstance(obj, str):
            obj = bpy.data.objects[obj]
        self.lights.setdefault(group, []).append(obj)
        return obj

    def use(self, *groups):
        """Switch on only these light groups (every other group of this set goes dark)."""
        for g, ls in self.lights.items():
            for L in ls:
                L.hide_render = L.hide_viewport = g not in groups
        return self

    def mark(self, key, loc, facing=0.0):
        self.marks[key] = (tuple(loc), facing)


# ---------------------------------------------------------------- building blocks
def B(name, x0, x1, y0, y1, z0, z1, mt, bev=0.03, seg=1, parent=None):
    """Box by its extents (world space, or the parent's space)."""
    return r6.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mt, bev, seg,
                  parent=parent)


def wall(name, run, a0, a1, c0, c1, z0, z1, mt, holes=(), parent=None, bev=0.02):
    """A wall slab along `run` ('x' or 'y') from a0 to a1, from c0 to c1 across, z0..z1, with rectangular openings
    holes = [(h0, h1, hz0, hz1)] (doors, windows; openings may be stacked, e.g. a window above a door).
    Built from boxes around the openings, no booleans: the run is cut at every opening edge, each strip gets the
    pieces between the openings that cross it, and neighbouring strips with the same openings are merged."""
    cuts = sorted({a0, a1} | {min(max(v, a0), a1) for h in holes for v in h[:2]})
    strips = []
    for p0, p1 in zip(cuts, cuts[1:]):
        if p1 - p0 < 1e-6:
            continue
        mid = (p0 + p1) / 2
        cov = tuple(sorted((hz0, hz1) for h0, h1, hz0, hz1 in holes if h0 < mid < h1))
        if strips and strips[-1][2] == cov and abs(strips[-1][1] - p0) < 1e-6:
            strips[-1][1] = p1
        else:
            strips.append([p0, p1, cov])
    pieces = []
    for p0, p1, cov in strips:
        z = z0
        for hz0, hz1 in cov:
            if hz0 > z:
                pieces.append((p0, p1, z, min(hz0, z1)))
            z = max(z, hz1)
        if z < z1:
            pieces.append((p0, p1, z, z1))
    out = []
    for k, (p0, p1, q0, q1) in enumerate(pieces):
        if run == 'x':
            out.append(B(f'{name}.{k}', p0, p1, c0, c1, q0, q1, mt, bev, parent=parent))
        else:
            out.append(B(f'{name}.{k}', c0, c1, p0, p1, q0, q1, mt, bev, parent=parent))
    return out


def room(name, x0, x1, y0, y1, z0, z1, wall_m, floor_m=None, ceil_m=None, holes=None, base='#ece9e2', base_h=0.55):
    """Inside surfaces of one room; x0..x1, y0..y1 is the clear floor, z0 the floor top, z1 the ceiling.
    holes: {'front' (wall at y0), 'back' (y1), 'left' (x0), 'right' (x1): [(a0, a1, z0, z1)]} in world coordinates
    along that wall. Baseboards run along every wall and stop at doors."""
    holes = holes or {}
    wall(f'{name}.WallF', 'x', x0 - T, x1 + T, y0 - T, y0, z0, z1, wall_m, holes.get('front', ()))
    wall(f'{name}.WallB', 'x', x0 - T, x1 + T, y1, y1 + T, z0, z1, wall_m, holes.get('back', ()))
    wall(f'{name}.WallL', 'y', y0, y1, x0 - T, x0, z0, z1, wall_m, holes.get('left', ()))
    wall(f'{name}.WallR', 'y', y0, y1, x1, x1 + T, z0, z1, wall_m, holes.get('right', ()))
    if floor_m:
        B(f'{name}.Floor', x0 - T, x1 + T, y0 - T, y1 + T, z0 - 0.4, z0, floor_m)
    if ceil_m:
        B(f'{name}.Ceil', x0 - T, x1 + T, y0 - T, y1 + T, z1, z1 + 0.4, ceil_m)
    if base:
        bm = look.flat(f'Base_{base}', base, rough=0.5)
        doors = {k: [h for h in v if h[2] <= z0 + 0.05] for k, v in holes.items()}
        wall(f'{name}.BaseF', 'x', x0, x1, y0, y0 + 0.12, z0, z0 + base_h, bm, doors.get('front', ()))
        wall(f'{name}.BaseB', 'x', x0, x1, y1 - 0.12, y1, z0, z0 + base_h, bm, doors.get('back', ()))
        wall(f'{name}.BaseL', 'y', y0, y1, x0, x0 + 0.12, z0, z0 + base_h, bm, doors.get('left', ()))
        wall(f'{name}.BaseR', 'y', y0, y1, x1 - 0.12, x1, z0, z0 + base_h, bm, doors.get('right', ()))


_ROT = {('x', 1): 0, ('x', -1): 180, ('y', 1): -90, ('y', -1): 90}


def _opening_root(name, run, a, c, z, inside, parent=None):
    loc = (a, c, z) if run == 'x' else (c, a, z)
    return props.root(name, loc, _ROT[(run, inside)], parent)


def window(name, run, a, c, zs, w, h, thick, inside=1, kind='glass', frost=0.0, curtains=None, frame='#ece9e2',
           mull=(1, 1), lit='#ffcf8a', parent=None, glow=None):
    """Window in a wall. The wall runs along `run`; `a` = window centre along it, `c` = wall centre across it,
    zs = sill (bottom of the opening), w x h = the opening, thick = full wall thickness.
    inside = +1/-1: the room side (+y/-y for an x-wall, -x/+x ... see _ROT: +1 = +y or +x).
    kind: 'glass' (see-through, optional frost), 'lit' (glowing curtains, for houses without a room behind),
          'dark' (unlit: dark glass and curtains). glow: a warm 'lit room' seen only from outside.
    rt['hole'] = the wall opening."""
    rt = _opening_root(name, run, a, c, zs, inside, parent)
    fm = look.flat(f'Trim_{frame}', frame, rough=0.45)
    fw, d = 0.32, thick / 2 + 0.06
    P = props.P
    P(rt, 'FL', (fw, 2 * d, h), (-w / 2 + fw / 2, 0, h / 2), fm, 0.03)
    P(rt, 'FR', (fw, 2 * d, h), (w / 2 - fw / 2, 0, h / 2), fm, 0.03)
    P(rt, 'FT', (w, 2 * d, fw), (0, 0, h - fw / 2), fm, 0.03)
    P(rt, 'FB', (w, 2 * d, fw), (0, 0, fw / 2), fm, 0.03)
    P(rt, 'SillIn', (w + 0.7, 0.7, 0.22), (0, d + 0.25, 0.05), fm, 0.04)
    P(rt, 'SillOut', (w + 0.6, 0.6, 0.22), (0, -d - 0.2, 0.0), fm, 0.04)
    P(rt, 'HeadOut', (w + 0.8, 0.25, 0.4), (0, -d - 0.05, h + 0.15), fm, 0.04)
    P(rt, 'SnowSill', (w + 0.4, 0.55, 0.2), (0, -d - 0.2, 0.2), mat('snow'), 0.08)
    iw, ih = w - 2 * fw, h - 2 * fw
    cols, rows = mull[0] + 1, mull[1] + 1
    for i in range(1, cols):
        P(rt, f'MV{i}', (0.16, 0.3, ih), (-iw / 2 + iw * i / cols, 0, h / 2), fm, 0.02)
    for j in range(1, rows):
        P(rt, f'MH{j}', (iw, 0.3, 0.16), (0, 0, fw + ih * j / rows), fm, 0.02)
    if kind == 'glass':
        gm = look.glass(f'Frost{int(frost * 100)}', frost=frost) if frost else look.glass('Glass')
        for i in range(cols):
            for j in range(rows):
                cx = -iw / 2 + iw * (i + 0.5) / cols
                cz = fw + ih * (j + 0.5) / rows
                r6.rbox(f'{name}.Pane{i}{j}', (iw / cols - 0.1, 0.05, ih / rows - 0.1), (cx, 0, cz), (0, 0, 0), gm, 0, parent=rt)
        if glow:                                               # warm 'lit room' seen from outside only
            bm = bmesh.new()
            vs = [bm.verts.new((x, 0.12, z)) for x, z in ((-iw / 2, fw), (iw / 2, fw), (iw / 2, h - fw), (-iw / 2, h - fw))]
            bm.faces.new(vs)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            f = bm.faces[0]
            f.normal_update()
            if f.normal.y < 0:                                 # normal must point into the room (+y)
                f.normal_flip()
            g = r6.mesh_obj(f'{name}.Glow', bm, look.one_way_glow(f'WinGlow_{glow}', glow, 2.2), smooth=False)
            r6.link(g, rt)
            g.visible_shadow = False
            rt['glow'] = g.name
    else:
        if kind == 'lit':
            pm = look.emit(f'WinLit_{lit}', lit, 2.2)
            cm = look.flat(f'CurtainLit_{lit}', lit, rough=0.9, emit=lit, emit_strength=0.9)
        else:
            pm = look.flat('WinDark', '#18202c', rough=0.08, spec=0.8)
            cm = look.flat('CurtainDark', '#2a2630', rough=0.9)
        P(rt, 'Pane', (iw, 0.05, ih), (0, 0.12, h / 2), pm, 0.0)
        for sx in (-1, 1):
            P(rt, f'Cur{sx}', (iw * 0.28, 0.05, ih), (sx * iw * 0.36, 0.08, h / 2), cm, 0.0)
    if curtains:
        cm = look.zones(f'Curtain_{curtains}', curtains, pattern=('knit', dict(c1='#000000', scale=5)), rough=0.95, spec=0.15)
        for sx in (-1, 1):
            P(rt, f'Curtain{sx}', (1.1, 0.35, h + 1.3), (sx * (w / 2 + 0.25), d + 0.45, h / 2 + 0.2), cm, 0.12, 3)
        props.C(rt, 'Rod', 0.07, w + 3.4, (0, d + 0.5, h + 0.95), mat('brass'), rot=(0, 90, 0), seg=10)
    rt['hole'] = (a - w / 2, a + w / 2, zs, zs + h)
    return rt


def door(name, run, a, c, z0, w=4.0, h=7.6, thick=0.6, inside=1, col='#ece9e2', frame='#ece9e2', gap=0.3,
         hinge=-1, lock=False, glass=False, parent=None, outside_col=None):
    """Door in a wall (same placement rules as window()). The leaf turns on its hinge: rt['leaf'] is the leaf
    object, leaf.rotation_euler.z > 0 opens it into the room (the +y side of the door root). gap = the light gap
    under the door. outside_col paints the outer face (front door: red outside, white inside)."""
    rt = _opening_root(name, run, a, c, z0, inside, parent)
    fm = look.flat(f'Trim_{frame}', frame, rough=0.45)
    dm = look.flat(f'Door_{col}', col, rough=0.45)
    om = look.flat(f'Door_{outside_col}', outside_col, rough=0.4) if outside_col else dm
    leaf_m = look.zones(f'DoorLeaf_{col}_{outside_col}', col, [('Y', -99, 0.0, outside_col)], rough=0.45) if outside_col else dm
    d = thick / 2 + 0.08
    P = props.P
    for sx in (-1, 1):
        P(rt, f'Jamb{sx}', (0.35, 2 * d, h + 0.35), (sx * (w / 2 + 0.175), 0, (h + 0.35) / 2), fm, 0.03)
    P(rt, 'Head', (w + 0.7, 2 * d, 0.35), (0, 0, h + 0.175), fm, 0.03)
    yl = d - 0.3
    leaf = r6.box(f'{name}.Leaf', (w - 0.08, 0.32, h - gap - 0.04), (0, yl, gap + (h - gap) / 2), leaf_m, 0.04, 2,
                  pivot=(hinge * w / 2, yl, 0), parent=rt)
    lx = -hinge * w / 2                                        # leaf space: hinge at x 0, the leaf centre at lx
    lh = h - gap
    for side, mt in ((1, dm), (-1, om)):                       # raised panels on both faces
        for i, (px, pc, pw, ph) in enumerate(((-0.24, 0.735, 0.36, 0.37), (0.24, 0.735, 0.36, 0.37),
                                               (-0.24, 0.265, 0.36, 0.37), (0.24, 0.265, 0.36, 0.37))):
            if glass and i < 2:
                continue
            r6.box(f'{name}.Pan{side}{i}', (w * pw, 0.06, lh * ph), (lx + px * w, side * 0.18, gap + lh * pc), mt, 0.03, 2, parent=leaf)
    if glass:                                                  # frosted window in the upper half: warm from outside,
        for side, (base, glow) in ((-1, ('#b8a88a', '#ffcf8a')), (1, ('#8aa0c8', '#9fb6ff'))):     # moon-blue inside
            gm = look.flat(f'DoorWin{side}', base, rough=0.25, spec=0.7, emit=glow, emit_strength=0.35)
            r6.box(f'{name}.Win{side}', (w * 0.72, 0.05, lh * 0.34), (lx, side * 0.175, gap + lh * 0.72), gm, 0.02, 1, parent=leaf)
            r6.box(f'{name}.WinBar{side}', (0.1, 0.06, lh * 0.34), (lx, side * 0.2, gap + lh * 0.72), dm if side > 0 else om, 0.01, 1, parent=leaf)
    kx = lx + (-hinge) * (w / 2 - 0.5)
    for side in (1, -1):
        r6.ball(f'{name}.Knob{side}', 0.2, (kx, side * 0.32, 3.4), mat('brass'), parent=leaf, seg=14)
        r6.box(f'{name}.Rose{side}', (0.32, 0.05, 0.32), (kx, side * 0.17, 3.4), mat('brass'), 0.04, 2, parent=leaf)
    if lock:                                                   # deadbolt thumb-turn on the room side
        r6.cyl(f'{name}.LockRose', 0.2, 0.06, (kx, 0.19, 4.6), mat('brass'), 20, rot=(90, 0, 0), parent=leaf)
        r6.box(f'{name}.LockTurn', (0.1, 0.18, 0.34), (kx, 0.27, 4.6), mat('brass'), 0.03, 2, pivot=(kx, 0.27, 4.6), parent=leaf)   # turns on itself
    rt['leaf'] = leaf.name
    rt['hole'] = (a - w / 2 - 0.35, a + w / 2 + 0.35, z0, z0 + h + 0.35)
    return rt


def stairs(name, x0, x1, y0, y1, z0, z1, n, tread='wood_dark', riser='#ece9e2', rail_x=None, parent=None):
    """Solid staircase rising along +y from (y0, z0) to (y1, z1) in n steps, with a banister on rail_x."""
    run, rise = (y1 - y0) / n, (z1 - z0) / n
    rm = look.flat(f'Riser_{riser}', riser, rough=0.5)
    tm = mat(tread)
    for i in range(n):
        ya, top = y0 + i * run, z0 + (i + 1) * rise
        B(f'{name}.S{i}', x0, x1, ya, ya + run, z0, top - 0.18, rm, 0.02, parent=parent)
        B(f'{name}.T{i}', x0 - 0.05, x1 + 0.05, ya - 0.12, ya + run, top - 0.18, top, tm, 0.03, parent=parent)
    if rail_x is not None:
        wm = mat('wood_dark')
        bal = look.flat('Baluster', '#ece9e2', rough=0.5)
        ang = m.degrees(m.atan2(rise, run))
        for i in range(n):
            ya, top = y0 + (i + 0.5) * run, z0 + (i + 1) * rise
            B(f'{name}.Bal{i}', rail_x - 0.1, rail_x + 0.1, ya - 0.1, ya + 0.1, top, top + 3.4, bal, 0.02, parent=parent)
        B(f'{name}.Newel0', rail_x - 0.3, rail_x + 0.3, y0 + 0.05, y0 + 0.65, z0, z0 + rise + 4.0, wm, 0.05, parent=parent)
        L = Vector((0, y1 - y0, z1 - z0)).length
        r6.rbox(f'{name}.Rail', (0.35, L, 0.3), (rail_x, (y0 + y1) / 2, (z0 + z1) / 2 + rise / 2 + 3.5), (ang, 0, 0), wm, 0.06,
                parent=parent)


def prism(name, pts_yz, x0, x1, mt, parent=None):
    """Extrude a polygon given in (y, z) from x0 to x1 (gable ends of a roof)."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in pts_yz]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    n = len(pts_yz)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = r6.mesh_obj(name, bm, mt, smooth=False)
    r6.link(o, parent)
    return o


def gable_roof(name, x0, x1, y0, y1, z_wall, pitch=32, over=1.2, side_over=1.0, roof='#3b3f4a', snow=True, parent=None,
               gable_m=None):
    """Two roof slabs with the ridge along x, meeting the front and back walls (y0, y1) at z_wall; shingles, snow,
    and (gable_m) the two triangular gable walls. Returns the rise from z_wall to the ridge."""
    tn = m.tan(m.radians(pitch))
    yc = (y0 + y1) / 2
    half = (y1 - y0) / 2 + over
    z_eave = z_wall - over * tn
    rise = half * tn
    L = half / m.cos(m.radians(pitch)) + 0.3
    sh = look.zones(f'Shingle_{roof}', roof, pattern=('brick', dict(c1=roof, c2='#2f333c', mortar='#1d1f24', w=1.6, h=0.7,
                                                                       gap=0.05, plane='xy', bias=0.1)), rough=0.8)
    for s in (-1, 1):                                          # s=-1 front slope (toward -y), +1 back slope
        cy = yc + s * half / 2
        cz = z_eave + rise / 2
        nrm = Vector((0, s * m.sin(m.radians(pitch)), m.cos(m.radians(pitch))))
        rot = (-s * pitch, 0, 0)
        c = Vector((0, cy, cz)) + nrm * 0.3
        r6.rbox(f'{name}.Slope{s}', (x1 - x0 + 2 * side_over, L, 0.6), ((x0 + x1) / 2, c.y, c.z), rot, sh, 0.05, parent=parent)
        if snow:
            c2 = Vector((0, cy, cz)) + nrm * 0.75
            r6.rbox(f'{name}.Snow{s}', (x1 - x0 + 2 * side_over - 0.2, L - 0.5, 0.45), ((x0 + x1) / 2, c2.y + s * 0.2, c2.z - 0.15),
                    rot, mat('snow'), 0.2, parent=parent)
    r6.rbox(f'{name}.Ridge', (x1 - x0 + 2 * side_over, 0.9, 0.6), ((x0 + x1) / 2, yc, z_eave + rise + 0.75), (0, 0, 0),
            mat('snow') if snow else sh, 0.25, parent=parent)
    wr = (y1 - y0) / 2 * tn
    if gable_m:
        pts = [(y0 + 0.05, z_wall), (y1 - 0.05, z_wall), (yc, z_wall + wr)]
        prism(f'{name}.GableL', pts, x0, x0 + 0.35, gable_m, parent)
        prism(f'{name}.GableR', pts, x1 - 0.35, x1, gable_m, parent)
    return wr


def pine_meshes():
    """Three low-poly snowy pine variants (one mesh each: bark, needles, snow caps)."""
    if 'Pine0' in bpy.data.meshes:
        return [bpy.data.meshes[f'Pine{i}'] for i in range(3)]
    bark = look.flat('Bark', '#4a3626', rough=0.9)
    needles = look.zones('Needles', '#1f3a30', pattern=('noise', dict(c1='#16302a', scale=2.0, lo=0.35, hi=0.7)), rough=0.85)
    snow = mat('snow')
    out = []
    for v in range(3):
        rnd = random.Random(v + 7)
        bm = bmesh.new()

        def cone(r1, r2, depth, z, mi, segs=8, rot=0.0):
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth)
            vs = res['verts']
            ca, sa = m.cos(rot), m.sin(rot)
            for vv in vs:
                x, y = vv.co.x, vv.co.y
                vv.co.x, vv.co.y = x * ca - y * sa, x * sa + y * ca
                vv.co.z += z
            for f in {f for vv in vs for f in vv.link_faces}:
                f.material_index = mi
        tiers = 4 + (v % 2)
        h0 = 3.0
        cone(0.55, 0.45, h0 + 1.0, (h0 + 1.0) / 2, 0)
        z = h0
        r = 4.2 + rnd.uniform(-0.4, 0.5)
        for t in range(tiers):
            th = 4.6 - t * 0.45
            rot = rnd.uniform(0, 1)
            cone(r, r * 0.12, th, z + th / 2, 1, 8, rot)
            cone(r * 0.62, 0.05, th * 0.52, z + th - th * 0.52 / 2 + 0.12, 2, 8, rot)     # snow on the tier's top
            z += th * 0.58
            r *= 0.76
        me = bpy.data.meshes.new(f'Pine{v}')
        bm.to_mesh(me)
        bm.free()
        for mt in (bark, needles, snow):
            me.materials.append(mt)
        out.append(me)
    return out


def dead_tree(name, loc, h=14.0, seed=0, parent=None):
    rnd = random.Random(seed)
    rt = props.root(name, loc, rnd.uniform(0, 360), parent)
    bark = look.flat('BarkGrey', '#3d3a36', rough=0.95)
    props.C(rt, 'Trunk', 0.55, h, (0, 0, h / 2), bark, r2=0.2, seg=8)
    for i in range(5):
        z = h * rnd.uniform(0.35, 0.85)
        a = rnd.uniform(0, 360)
        ln = rnd.uniform(2.5, 4.5)
        tilt = rnd.uniform(35, 65)
        d = Vector((m.cos(m.radians(a)) * m.sin(m.radians(tilt)), m.sin(m.radians(a)) * m.sin(m.radians(tilt)), m.cos(m.radians(tilt))))
        c = Vector((0, 0, z)) + d * ln / 2
        rot = d.to_track_quat('Z', 'Y').to_euler()
        props.C(rt, f'Br{i}', 0.18, ln, tuple(c), bark, rot=tuple(m.degrees(x) for x in rot), r2=0.05, seg=6)
    return rt


def forest(name, area, n, seed=1, keep_out=(), scale=(0.8, 1.5), dead=0.0, parent=None):
    """Scatter n pines in area=(x0, x1, y0, y1), away from keep_out boxes [(x0, x1, y0, y1)]."""
    meshes = pine_meshes()
    rnd = random.Random(seed)
    placed = tries = 0
    while placed < n and tries < n * 20:
        tries += 1
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if any(k[0] < x < k[1] and k[2] < y < k[3] for k in keep_out):
            continue
        if dead and rnd.random() < dead:
            dead_tree(f'{name}.Dead{placed}', (x, y, 0), rnd.uniform(11, 17), placed, parent)
        else:
            o = bpy.data.objects.new(f'{name}.{placed}', meshes[placed % 3])
            r6.link(o, parent)
            o.location = (x, y, -0.2)
            o.rotation_euler = (m.radians(rnd.uniform(-3, 3)), m.radians(rnd.uniform(-3, 3)), rnd.uniform(0, 6.28))
            s = rnd.uniform(*scale)
            o.scale = (s, s, s * rnd.uniform(0.95, 1.15))
        placed += 1


def tree(name, loc, s=1.0, v=0, parent=None):
    o = bpy.data.objects.new(name, pine_meshes()[v % 3])
    r6.link(o, parent)
    o.location = loc
    o.scale = (s,) * 3
    o.rotation_euler.z = v * 1.3
    return o


def ground(name='Ground', x0=-400, x1=400, y0=-500, y1=300, z=0.0):
    return B(name, x0, x1, y0, y1, z - 1.0, z, mat('snow'), 0.0)


def snowfall(name, center, size, n=1500, seed=3, r=(0.03, 0.07), parent=None):
    """Falling snow as one mesh of tiny flakes (slightly glowing so it reads at night). The shots move it down and
    loop it; for stills it just hangs in the air."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(*r))
        off = Vector((rnd.uniform(-0.5, 0.5) * size[0], rnd.uniform(-0.5, 0.5) * size[1], rnd.uniform(-0.5, 0.5) * size[2]))
        for v in res['verts']:
            v.co += off
    o = r6.mesh_obj(name, bm, look.flat('Flake', '#f4f8ff', rough=0.6, emit='#dfe9ff', emit_strength=0.35), smooth=False)
    r6.link(o, parent)
    o.location = center
    return o


def moon(name='Moon', loc=(0, -700, 120), r=42.0, facing_to=(0, 0, 10), strength=3.0):
    """Big full moon: a glowing disc with a few darker 'seas', turned to face facing_to."""
    rt = props.root(name, loc)
    look.look_at(rt, facing_to)                              # local -z points at the scene
    mm = look.emit('MoonGlow', '#eef1ff', strength)
    sea = look.emit('MoonSea', '#c3c9da', strength * 0.82)
    r6.cyl(f'{name}.Disc', r, 0.5, (0, 0, 0), mm, 64, parent=rt)
    rnd = random.Random(5)
    for i in range(7):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.62) * r
        r6.cyl(f'{name}.Sea{i}', r * rnd.uniform(0.1, 0.24), 0.5, (d * m.cos(a), d * m.sin(a), -0.3), sea, 32, parent=rt)
    return rt


def stars(name='Stars', n=450, radius=1400, seed=9):
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        az, el = rnd.uniform(0, 2 * m.pi), rnd.uniform(0.12, 1.4)
        d = Vector((m.cos(az) * m.cos(el), m.sin(az) * m.cos(el), m.sin(el))) * radius
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.9, 2.2))
        for v in res['verts']:
            v.co += d
    o = r6.mesh_obj(name, bm, look.emit('Star', '#ffffff', 2.5), smooth=False)
    r6.link(o)
    return o


def ceiling_lamp(name, loc, energy=400.0, color='#ffd9a8', parent=None, glow=True):
    rt = props.root(name, loc, 0, parent)
    props.C(rt, 'Base', 0.7, 0.15, (0, 0, -0.08), mat('white_paint'), seg=24)
    props.S(rt, 'Dome', 0.9, (0, 0, -0.15), look.emit('LampDome', '#fff1dc', 2.5) if glow else mat('white_paint'), (1, 1, 0.45), seg=24)
    L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.6)
    L.parent = rt
    L.location = (0, 0, -0.9)
    rt['light'] = L.name
    return rt


def pendant(name, loc, energy=500.0, color='#ffc98a', drop=3.0, parent=None):
    rt = props.root(name, loc, 0, parent)
    props.C(rt, 'Cord', 0.04, drop, (0, 0, -drop / 2), mat('black'), seg=6)
    props.C(rt, 'Shade', 1.3, 1.0, (0, 0, -drop - 0.3), look.flat('PendantShade', '#2a2c30', rough=0.4, metal=0.5), r2=0.35, seg=28)
    props.S(rt, 'Bulb', 0.35, (0, 0, -drop - 0.75), mat('bulb_warm'), seg=14)
    L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.4)
    L.parent = rt
    L.location = (0, 0, -drop - 1.0)
    rt['light'] = L.name
    return rt


def wall_lantern(name, loc, rot=0, energy=250.0, color='#ffbd70', parent=None):
    rt = props.root(name, loc, rot, parent)
    pm = look.flat('LampPost', '#1f2226', rough=0.4, metal=0.6)
    props.P(rt, 'Plate', (0.6, 0.15, 1.0), (0, 0.1, 0), pm, 0.03)
    props.P(rt, 'Arm', (0.15, 0.7, 0.15), (0, -0.3, 0.2), pm, 0.02)
    props.P(rt, 'Glass', (0.75, 0.75, 1.0), (0, -0.75, -0.1), look.emit('LanternGlass', '#ffdca0', 5.0), 0.04)
    props.C(rt, 'Hat', 0.6, 0.35, (0, -0.75, 0.55), pm, r2=0.1, seg=4, rot=(0, 0, 45))
    L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.3)
    L.parent = rt
    L.location = (0, -1.3, -0.1)
    rt['light'] = L.name
    return rt


# ---------------------------------------------------------------- materials of the house
def _house_mats():
    return dict(
        siding=look.zones('Siding', '#6f8196', pattern=('brick', dict(c1='#71849a', c2='#6b7e93', mortar='#4a5768', w=40, h=0.85,
                                                                        gap=0.05, offset=0.0)), rough=0.6),
        trim=look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45),
        found=look.zones('Foundation', '#6a6560', pattern=('brick', dict(c1='#6f6a64', c2='#5f5a55', mortar='#3e3a37', w=1.8, h=0.7,
                                                                           gap=0.05, plane='xz')), rough=0.9),
        planks=look.zones('FloorPlanks', '#9a6a44', pattern=('brick', dict(c1='#9d6c45', c2='#8e603c', mortar='#5a3a24', w=7.0, h=0.75,
                                                                             gap=0.02, plane='xy', grain=0.18, grain_scale=1.5)), rough=0.45),
        deck=look.zones('Deck', '#7a5a42', pattern=('brick', dict(c1='#7d5c44', c2='#6f513b', mortar='#3e2c20', w=9.0, h=0.9,
                                                                    gap=0.04, plane='xy')), rough=0.7),
        ceiling=look.flat('Ceiling', '#e8e4dc', rough=0.8),
        leo_wall=look.flat('LeoWall', '#4a6688', rough=0.75),           # dusty blue, a boy's room
        sister_wall=look.flat('SisterWall', '#e6b8c4', rough=0.8),      # soft pink
        mom_wall=look.flat('MomWall', '#c9b9a0', rough=0.8),            # warm beige
        hall_wall=look.zones('HallWall', '#cdbf9f', [('Z', -99, 4.6, '#7a5a42')], rough=0.75),   # wainscot below
        hall_wall2=look.zones('HallWall2', '#cdbf9f', [('Z', 1.0, 5.6, '#7a5a42'), ('Z', 12.0, 16.6, '#7a5a42')], rough=0.75),
        dining_wall=look.flat('DiningWall', '#a8b99a', rough=0.8),      # sage
    )


def leo_house(with_woods=True, seed=1):
    """Leo's house at the edge of the woods. House x -18..18, y 0..22, front toward -y (yard, woods, moon).
    Ground floor top z 1, upstairs floor top z 12, ceilings at 11 and 22.
    Upstairs: Leo's room front left, the sister's room back left, the hall with the stair opening in the middle,
    Mom's room front right. Downstairs: dining room left, entrance hall with the stairs, kitchen (closed) right.
    The stairs rise from the front (y 5) to the back (y 19.4): running from Leo's door you go back along the hall,
    down the stairs and arrive facing the front door."""
    S = Set('leo_house')
    M = _house_mats()
    F1, C1, F2, C2 = 1.0, 11.0, 12.0, 22.0
    SH = 0.35                                                   # outside shell thickness
    W = SH + T                                                  # full outside wall
    XL, XR = -18.0, 18.0
    # ---------------- openings: (run, along, wall centre, sill, width, height, side)
    win = dict(
        leo=('x', -11.8, W / 2, F2 + 2.6, 4.8, 5.2, 'front'),
        mom=('x', 12.1, W / 2, F2 + 2.6, 4.8, 5.2, 'front'),
        hall2=('x', -1.7, W / 2, F2 + 3.2, 3.2, 4.4, 'front'),
        din1=('x', -14.6, W / 2, F1 + 2.8, 3.4, 5.6, 'front'),
        din2=('x', -9.0, W / 2, F1 + 2.8, 3.4, 5.6, 'front'),
        kit=('x', 12.1, W / 2, F1 + 2.8, 4.8, 5.6, 'front'),
        sis=('y', 16.3, XL + W / 2, F2 + 2.8, 4.2, 4.6, 'left'),
        dinL=('y', 16.0, XL + W / 2, F1 + 2.8, 3.4, 5.6, 'left'),
        bath=('y', 17.6, XR - W / 2, F2 + 4.0, 2.6, 3.0, 'right'),
        kitR=('y', 10.0, XR - W / 2, F1 + 2.8, 3.4, 5.6, 'right'),
    )

    def hole(k):
        r, a, c, zs, w, h, side = win[k]
        return (a - w / 2, a + w / 2, zs, zs + h)
    FDX, FDW, FDH = -1.7, 4.4, 8.0                              # front door: x, width, height
    fd_hole = (FDX - FDW / 2 - 0.35, FDX + FDW / 2 + 0.35, F1, F1 + FDH + 0.35)
    leo_door, sis_door, mom_door, kit_door = 7.4, 16.6, 2.8, 2.9

    def dhole(a, w, h, z0):
        return (a - w / 2 - 0.35, a + w / 2 + 0.35, z0, z0 + h + 0.35)

    # ---------------- shell, foundation, trim, roof
    front_holes = [hole(k) for k in ('leo', 'mom', 'hall2', 'din1', 'din2', 'kit')] + [fd_hole]
    wall('Shell.F', 'x', XL, XR, 0, SH, F1, C2 + 0.6, M['siding'], front_holes)
    wall('Shell.B', 'x', XL, XR, 22 - SH, 22, F1, C2 + 0.6, M['siding'])
    wall('Shell.L', 'y', SH, 22 - SH, XL, XL + SH, F1, C2 + 0.6, M['siding'], [hole('sis'), hole('dinL')])
    wall('Shell.R', 'y', SH, 22 - SH, XR - SH, XR, F1, C2 + 0.6, M['siding'], [hole('bath'), hole('kitR')])
    B('Foundation', XL - 0.2, XR + 0.2, -0.2, 22.2, -0.5, F1, M['found'], 0.04)
    for x in (XL - 0.05, XR - 0.45):
        for y in (-0.05, 21.55):
            B(f'Corner{x}{y}', x, x + 0.5, y, y + 0.5, F1, C2 + 0.6, M['trim'], 0.03)
    B('Band', XL - 0.1, XR + 0.1, -0.12, 0.05, C1 + 0.3, C1 + 0.8, M['trim'], 0.03)
    rise = gable_roof('Roof', XL, XR, 0, 22, C2 + 0.6, 32, 1.2, 1.0, gable_m=M['siding'])
    B('Chimney', 10.0, 13.0, 14.0, 17.0, C2, C2 + 0.6 + rise + 4.0, mat('stone'), 0.05)
    B('ChimneyCap', 9.7, 13.3, 13.7, 17.3, C2 + 0.6 + rise + 4.0, C2 + 0.6 + rise + 4.5, mat('stone'), 0.05)
    B('ChimneySnow', 9.8, 13.2, 13.8, 17.2, C2 + 0.6 + rise + 4.5, C2 + 0.6 + rise + 4.9, mat('snow'), 0.15)
    B('AtticFloor', XL + SH, XR - SH, SH, 22 - SH, C2 + 0.4, C2 + 0.6, M['trim'], 0.0)

    # ---------------- rooms
    din_hole = (7.0, 13.0, F1, F1 + 8.0)
    room('Dining', -17.35, -6.3, W, 22 - W, F1, C1, M['dining_wall'], M['planks'], M['ceiling'],
         holes={'front': [hole('din1'), hole('din2')], 'left': [hole('dinL')], 'right': [din_hole]})
    room('Hall1', -5.7, 6.3, W, 22 - W, F1, C1, M['hall_wall'], M['planks'], None,
         holes={'front': [fd_hole], 'left': [din_hole], 'right': [dhole(kit_door, 3.4, 7.6, F1)]})
    B('Hall1.CeilA', -6.0, 2.3, W - T, 22 - W + T, C1, C1 + 0.4, M['ceiling'])      # ceiling around the stair opening
    B('Hall1.CeilB', 2.3, 6.6, W - T, 5.0, C1, C1 + 0.4, M['ceiling'])
    B('Hall1.CeilC', 2.3, 6.6, 19.4, 22 - W + T, C1, C1 + 0.4, M['ceiling'])
    room('LeoRoom', -17.35, -6.3, W, 10.7, F2, C2, M['leo_wall'], M['planks'], M['ceiling'],
         holes={'front': [hole('leo')], 'right': [dhole(leo_door, 4.0, 7.6, F2)]})
    room('SisRoom', -17.35, -6.3, 11.3, 22 - W, F2, C2, M['sister_wall'], M['planks'], M['ceiling'],
         holes={'left': [hole('sis')], 'right': [dhole(sis_door, 3.6, 7.2, F2)]})
    room('MomRoom', 6.9, 17.35, W, 13.3, F2, C2, M['mom_wall'], M['planks'], M['ceiling'],
         holes={'front': [hole('mom')], 'left': [dhole(mom_door, 3.4, 7.6, F2)]})
    room('BathClosed', 6.9, 17.35, 13.9, 22 - W, F2, C2, M['ceiling'], None, None, holes={'right': [hole('bath')]}, base=None)
    room('Hall2', -5.7, 6.3, W, 22 - W, F2, C2, M['hall_wall2'], None, M['ceiling'],
         holes={'front': [hole('hall2')], 'left': [dhole(leo_door, 4.0, 7.6, F2), dhole(sis_door, 3.6, 7.2, F2)],
                'right': [dhole(mom_door, 3.4, 7.6, F2)]})
    B('Hall2.FloorA', -6.0, 2.3, W - T, 22 - W + T, F2 - 0.4, F2, M['planks'])
    B('Hall2.FloorB', 2.3, 6.6, W - T, 5.0, F2 - 0.4, F2, M['planks'])
    B('Hall2.FloorC', 2.3, 6.6, 19.4, 22 - W + T, F2 - 0.4, F2, M['planks'])
    B('Hall2.Edge', 2.3, 6.3, 4.6, 5.0, F2 - 1.4, F2, M['trim'])                 # floor edge over the stair bottom
    B('Void.EdgeL', 2.1, 2.3, 5.0, 19.4, C1, F2, M['trim'], 0.02)                 # close the slab edges of the opening
    B('Void.EdgeB', 2.3, 6.3, 19.4, 19.6, C1, F2, M['trim'], 0.02)
    B('Void.WallR', 6.3, 6.6, 5.0, 19.4, C1, F2, M['hall_wall'], 0.0)
    B('Kitchen.Shut', 6.6, 17.0, 1.0, 21.35, F1, C1, M['trim'], 0.0)              # kitchen block (no room inside)
    stairs('Stairs', 2.3, 6.3, 5.0, 19.4, F1, F2, 15, rail_x=2.5)
    bal = look.flat('Baluster', '#ece9e2', rough=0.5)                              # upstairs railing round the opening
    for i in range(16):
        y = 5.4 + i * 0.9
        if y > 19.2:
            break
        B(f'Rail2.B{i}', 2.2, 2.4, y - 0.1, y + 0.1, F2, F2 + 3.6, bal, 0.02)
    B('Rail2.Top', 2.1, 2.5, 5.0, 19.4, F2 + 3.6, F2 + 3.95, mat('wood_dark'), 0.05)
    for i in range(4):
        x = 2.8 + i * 1.0
        B(f'Rail2.F{i}', x - 0.1, x + 0.1, 4.9, 5.1, F2, F2 + 3.6, bal, 0.02)
    B('Rail2.FTop', 2.1, 6.3, 4.8, 5.2, F2 + 3.6, F2 + 3.95, mat('wood_dark'), 0.05)

    # ---------------- windows and doors (frames fill the wall thickness)
    def mk_window(k, **kw):
        r, a, c, zs, w, h, side = win[k]
        inside = {'front': 1, 'left': 1, 'right': -1}[side]
        return window(f'Win.{k}', r, a, c, zs, w, h, W, inside, **kw)
    lw = mk_window('leo', frost=0.75, curtains='#2c3a5a', mull=(1, 1), glow='#ffc27a')
    S.parts['leo_window_glow'] = bpy.data.objects[lw['glow']]
    mk_window('mom', frost=0.55, curtains='#8a5a4a', mull=(1, 1))
    mk_window('hall2', frost=0.5, mull=(1, 1))
    for k in ('din1', 'din2', 'dinL'):
        mk_window(k, frost=0.4, curtains='#6a2f3a', mull=(1, 2))
    mk_window('sis', frost=0.6, curtains='#f4e3a0', mull=(1, 1))
    mk_window('kit', kind='dark', mull=(1, 2))
    mk_window('kitR', kind='dark', mull=(1, 2))
    mk_window('bath', kind='dark', mull=(0, 0))
    fd = door('Door.Front', 'x', FDX, W / 2, F1, FDW, FDH, W, 1, col='#ece9e2', outside_col='#7a1f24', glass=True, hinge=-1)
    door('Door.Leo', 'y', leo_door, -6.0, F2, 4.0, 7.6, 0.6, -1, lock=True, hinge=1)
    door('Door.Sis', 'y', sis_door, -6.0, F2, 3.6, 7.2, 0.6, -1, hinge=1)
    door('Door.Mom', 'y', mom_door, 6.6, F2, 3.4, 7.6, 0.6, 1, hinge=-1)
    door('Door.Kitchen', 'y', kit_door, 6.6, F1, 3.4, 7.6, 0.6, 1, hinge=-1)
    for i, (y0, y1) in enumerate(((din_hole[0] - 0.35, din_hole[0]), (din_hole[1], din_hole[1] + 0.35))):
        B(f'Case{i}', -6.45, -5.55, y0, y1, F1, F1 + 8.35, M['trim'], 0.03)       # cased opening dining <-> hall
    B('CaseTop', -6.45, -5.55, din_hole[0] - 0.35, din_hole[1] + 0.35, F1 + 8.0, F1 + 8.4, M['trim'], 0.03)
    S.parts['front_door'] = bpy.data.objects[fd['leaf']]
    S.parts['leo_door'] = bpy.data.objects['Door.Leo.Leaf']
    S.parts['mom_door'] = bpy.data.objects['Door.Mom.Leaf']
    S.parts['sis_door'] = bpy.data.objects['Door.Sis.Leaf']

    # ---------------- porch (its roof runs under Leo's window: the creature can stand there)
    PX0, PX1 = XL - 0.6, 4.4
    B('Porch.Deck', PX0, PX1, -8.0, 0.0, 0.0, F1, M['deck'], 0.04)
    B('Porch.Skirt', PX0 + 0.1, PX1 - 0.1, -7.9, -0.1, -0.4, 0.4, M['found'], 0.02)
    for i in range(2):
        B(f'Porch.Step{i}', FDX - 3.0, FDX + 3.0, -8.0 - (i + 1) * 1.1, -8.0 - i * 1.1, -0.5, F1 - (i + 1) * 0.36, M['deck'], 0.04)
        B(f'Porch.StepSnow{i}', FDX - 2.9, FDX + 2.9, -8.0 - (i + 1) * 1.1 + 0.15, -8.0 - i * 1.1, F1 - (i + 1) * 0.36,
          F1 - (i + 1) * 0.36 + 0.12, mat('snow'), 0.05)
    post_x = (PX0 + 0.5, -12.0, FDX - 3.4, FDX + 3.4, PX1 - 0.5)
    for i, x in enumerate(post_x):
        B(f'Porch.Post{i}', x - 0.35, x + 0.35, -7.8, -7.1, F1, C1 + 0.2, M['trim'], 0.05)
    for i, (x0, x1) in enumerate(((post_x[0], post_x[1]), (post_x[1], post_x[2]), (post_x[3], post_x[4]))):
        B(f'Porch.Rail{i}', x0, x1, -7.6, -7.3, F1 + 3.2, F1 + 3.5, M['trim'], 0.03)
        B(f'Porch.RailSnow{i}', x0, x1, -7.7, -7.2, F1 + 3.5, F1 + 3.68, mat('snow'), 0.05)
        n = int((x1 - x0) / 0.8)
        for j in range(1, n):
            x = x0 + (x1 - x0) * j / n
            B(f'Porch.Bal{i}_{j}', x - 0.09, x + 0.09, -7.5, -7.4, F1, F1 + 3.2, M['trim'], 0.01)
    ang = m.degrees(m.atan2(1.0, 8.6))
    pcx = (PX0 + PX1) / 2
    r6.rbox('Porch.Roof', (PX1 - PX0 + 0.8, 8.9, 0.45), (pcx, -3.95, C1 + 0.75), (ang, 0, 0), look.zones('PorchShingle', '#3b3f4a',
            pattern=('brick', dict(c1='#3b3f4a', c2='#2f333c', mortar='#1d1f24', w=1.6, h=0.7, gap=0.05, plane='xy'))), 0.04)
    r6.rbox('Porch.RoofSnow', (PX1 - PX0 + 0.6, 8.7, 0.5), (pcx, -3.9, C1 + 1.15), (ang, 0, 0), mat('snow'), 0.2)
    B('Porch.Beam', PX0 - 0.1, PX1 + 0.1, -8.1, -7.0, C1 - 0.2, C1 + 0.4, M['trim'], 0.03)
    S.mark('porch_roof', (-11.8, -2.5, 12.6), 180)               # where the creature crouches by Leo's window
    wl = wall_lantern('PorchLantern', (FDX + 3.2, -0.15, F1 + 6.2), 0, energy=900)
    S.light('porch', wl['light'])
    props.P(props.root('DoorMat', (FDX, -1.4, F1)), 'Mat', (3.6, 2.0, 0.08), (0, 0, 0.04), look.flat('DoorMat', '#5a3a2a', rough=1.0), 0.02)

    # ---------------- Leo's room (x -17.35..-6.3, y 0.65..10.7)
    lb = props.bed('LeoBed', (-14.6, 6.35, F2), 0, w=5.0, l=8.4, frame='wood_dark', blanket='#2a3f6e', pillow='#e9edf3')
    S.mark('leo_bed', (-14.6, 6.35, F2 + lb['top']), 0)
    props.nightstand('LeoNight', (-10.9, 9.55, F2), 0)
    S.parts['clock'] = props.Clock('LeoClock', (-10.9, 9.5, F2 + 2.6), -25)
    S.parts['clock'].show('2:59')
    S.light('leo_clock', S.parts['clock'].light)
    props.desk('LeoDesk', (-7.7, 2.9, F2), -90, w=4.2)
    props.chair('LeoChair', (-9.9, 2.9, F2), 90, seat_col='#2a3f6e')
    dl = props.lamp('LeoDeskLamp', (-7.3, 1.5, F2 + 3.12), 0, shade='#e8dcc0', energy=600, height=1.3)
    S.light('leo_lamp', dl['light'])
    S.parts['dad_photo'] = props.photo('DadPhoto', (-7.5, 3.9, F2 + 3.12), -100, 1.1, 1.4,
                                       image=os.path.join(r6.ROOT, 'assets', 'photo_dad.png'))
    props.P(props.root('LeoBooks', (-7.3, 2.4, F2 + 3.12)), 'Stack', (0.9, 1.3, 0.5), (0, 0, 0.25), look.flat('Book_r', '#b33a3a'), 0.03)
    props.poster('LeoPoster1', (-17.3, 5.2, F2 + 7.4), 90, 3.0, 4.0, 'space')
    props.poster('LeoPoster2', (-8.4, 10.65, F2 + 7.0), 0, 2.8, 3.8, 'game')
    props.rug('LeoRug', (-10.6, 5.2, F2), 5.2, 4.2, '#3a4a6a', '#c9b98a')
    props.bookshelf('LeoShelf', (-16.0, 1.35, F2), 180, 2.6, 6.4, 'wood_dark', seed=4, toys=True)
    nl = props.night_light('LeoNightLight', (-7.4, 10.62, F2 + 1.3), 0, energy=60)
    S.light('leo_nightlight', nl['light'])
    S.light('leo_blue', look.area('LeoBlue', (-11.8, 2.0, F2 + 8.5), (-13.0, 7.0, F2 + 2.0), 1300, 5.0, '#7f98d8'))

    # ---------------- sister's room (x -17.35..-6.3, y 11.3..21.35)
    sb = props.bed('SisBed', (-15.15, 17.85, F2), 0, w=4.2, l=6.8, frame='white_paint', blanket='#f2c94c', blanket2='#ffffff',
                   pillow='#ffe9f0', legs=1.0, head_h=3.4)
    S.mark('sis_bed', (-15.15, 17.85, F2 + sb['top']), 0)
    props.plush_bunny('SisBunny', (-16.3, 19.8, F2 + sb['top'] - 0.2), -30, scale=0.9)
    props.toy_box('SisToys', (-9.5, 20.25, F2), 0)
    props.wardrobe('SisWardrobe', (-9.5, 12.55, F2), 180, '#f4efe6', 4.0, 7.2)
    props.poster('SisDrawing', (-12.0, 21.3, F2 + 6.4), 0, 2.6, 2.0, 'drawing')
    props.rug('SisRug', (-11.6, 16.6, F2), 4.6, 4.6, '#f29ab8', '#ffffff', round_=True)
    sl = props.night_light('SisNightLight', (-6.4, 20.4, F2 + 1.3), -90, color='#ffc2e0', energy=70, shape='star')
    S.light('sis_nightlight', sl['light'])
    S.light('sis_blue', look.area('SisBlue', (-15.0, 14.0, F2 + 8.5), (-14.0, 18.0, F2 + 2.0), 1100, 4.0, '#8aa0d8'))

    # ---------------- Mom's room (x 6.9..17.35, y 0.65..13.3) - Dad's room too, in the flashback
    mb = props.bed('MomBed', (13.05, 7.4, F2), -90, l=8.4, frame='wood', blanket='#8a4a4a', pillow='#f2eee6', double=True)
    S.mark('mom_bed_l', (13.05, 5.4, F2 + mb['top']), -90)            # her side, toward the window
    S.mark('mom_bed_r', (13.05, 9.4, F2 + mb['top']), -90)            # Dad's side
    props.nightstand('MomNight1', (16.2, 2.5, F2), -90, w=1.8)
    props.nightstand('MomNight2', (16.2, 12.3, F2), -90, w=1.8)
    ml = props.lamp('MomLamp', (16.4, 2.4, F2 + 2.6), 0, shade='#f3e3c4', energy=450, height=1.2)
    S.light('mom_lamp', ml['light'])
    S.parts['mom_phone'] = props.phone('MomPhone', (15.9, 2.9, F2 + 2.62), -70)
    S.light('mom_phone', look.point('MomPhone.Glow', (15.2, 3.2, F2 + 4.2), 45.0, '#bcd6ff', 0.3))
    props.photo('MomPhoto', (16.3, 12.3, F2 + 2.6), -110, 1.0, 1.2)
    props.photo('FamilyPic', (17.3, 7.4, F2 + 7.2), -90, 2.6, 2.0, standing=False, frame='#3a2a1e', tint='#c8a07a')
    props.rug('MomRug', (9.6, 7.4, F2), 3.0, 7.0, '#7a5a3a', '#e0d2b2')
    S.light('mom_blue', look.area('MomBlue', (12.1, 2.0, F2 + 8.5), (13.0, 7.0, F2 + 2.0), 1200, 5.0, '#7f98d8'))

    # ---------------- halls
    hl2 = ceiling_lamp('Hall2Lamp', (-1.7, 11.0, C2), energy=1600)
    S.light('hall2', hl2['light'])
    props.rug('Hall2Runner', (-1.7, 11.0, F2), 3.6, 17.0, '#6a2f3a', '#c9a86a')
    for i, (y, c) in enumerate(((12.1, '#9ab0c8'), (2.6, '#c8a07a'))):
        props.photo(f'HallPic{i}', (-5.65, y, F2 + 5.8), 90, 1.8, 2.2, standing=False, frame='#3a2a1e', tint=c)
    hall_nl = props.night_light('HallNightLight', (-5.6, 20.3, F2 + 1.3), 90, energy=50)
    S.light('hall2_night', hall_nl['light'])
    S.light('hall2_door_gap', look.point('Hall2Gap', (-5.0, leo_door, F2 + 1.0), 220, '#ffd9a8', 0.4))
    hl1 = ceiling_lamp('Hall1Lamp', (-1.7, 9.0, C1), energy=1600)
    S.light('hall1', hl1['light'])
    props.coat_rack('CoatRack', (-4.6, 2.2, F1))
    props.P(props.root('ShoeShelf', (-4.8, 4.6, F1), 90), 'Shelf', (3.0, 1.2, 1.6), (0, 0, 0.8), mat('wood_dark'), 0.05)
    props.rug('Hall1Runner', (-1.7, 10.0, F1), 3.6, 16.0, '#6a2f3a', '#c9a86a')

    # ---------------- dining room (the birthday)
    props.table('DinTable', (-11.8, 11.0, F1), 90, w=9.0, l=5.0, h=2.4, col='wood', cloth='#f2efe6')
    props.cake('Cake', (-11.8, 7.6, F1 + 2.6), 0, scale=0.75)
    for i, (x, y, r) in enumerate(((-15.3, 9.2, 90), (-15.3, 13.4, 90), (-8.3, 9.2, -90), (-8.3, 13.4, -90))):
        props.chair(f'DinChair{i}', (x, y, F1), r, 'wood')
    pd = pendant('DinPendant', (-11.8, 11.0, C1), energy=1500, drop=2.4)
    S.light('dining', pd['light'])
    S.light('cake', 'Cake.Glow')
    props.banner('Banner', (-17.3, 8.0, F1 + 8.6), 90, span=9.0)
    for i, (y, c) in enumerate(((3.2, '#ff6f9e'), (4.3, '#6fb6ff'), (19.2, '#ffd23a'), (20.2, '#7ee08a'))):
        props.balloon(f'Balloon{i}', (-16.3, y, F1), c, h=6.6 + (i % 2) * 0.6)
    props.bookshelf('DinShelf', (-7.0, 18.0, F1), -90, 4.0, 7.0, 'wood_dark', seed=8)
    S.mark('cake_seat', (-11.8, 4.9, F1), 180)

    # ---------------- outside: yard, fence, woods, moon, stars
    ground()
    B('Path', FDX - 2.2, FDX + 2.2, -40, -10.2, -0.95, 0.03,
      look.zones('PathSnow', '#d9e0ea', pattern=('noise', dict(c1='#c5cfdc', scale=0.8)), rough=0.85), 0.0)
    rnd = random.Random(seed)
    for i in range(14):                                            # soft drifts
        x, y = rnd.uniform(-60, 60), rnd.uniform(-48, -12)
        if abs(x - FDX) < 6:
            continue
        props.snow_pile(f'Drift{i}', (x, y, -0.3), rnd.uniform(3, 7), rnd.uniform(0.8, 1.8), seed=i)
    for x in (XL - 3, XR + 2):
        props.snow_pile(f'HouseDrift{x}', (x, 4, -0.2), 4.0, 1.6, seed=int(x))
    props.fence('FenceL', (-70, -40), (FDX - 3.2, -40))
    props.fence('FenceR', (FDX + 3.2, -40), (70, -40))
    props.mailbox('Mailbox', (FDX + 5.0, -41.5, 0), 0)
    props.snowman('Snowman', (17, -22, 0), -25)
    for i, (x, y, s) in enumerate(((-28, -6, 1.3), (-32, 14, 1.5), (29, -4, 1.2), (33, 16, 1.6), (-26, 30, 1.4), (24, 32, 1.5))):
        tree(f'YardPine{i}', (x, y, -0.2), s, i)
    if with_woods:
        forest('Woods', (-260, 260, -230, -52), 260, seed=4, keep_out=[(-14, 11, -400, -52)], scale=(1.1, 2.1), dead=0.08)   # a path into the woods: the moon shows through
        forest('WoodsSide', (-200, -45, -52, 80), 70, seed=5, scale=(1.0, 1.9))
        forest('WoodsSide2', (45, 200, -52, 80), 70, seed=6, scale=(1.0, 1.9))
        forest('WoodsBack', (-200, 200, 45, 160), 90, seed=7, scale=(1.0, 1.9))
        dead_tree('EdgeDead1', (-11, -55, 0), 15, 2)
        dead_tree('EdgeDead2', (8, -58, 0), 13, 3)
    S.mark('woods_edge', (FDX, -50.0, 0.0), 180)                      # the creature stands here, facing the house
    S.mark('yard', (FDX, -20.0, 0.0), 180)
    S.mark('front_door_in', (FDX, 3.5, F1), 0)
    S.mark('stairs_top', (4.3, 20.3, F2), 0)
    S.mark('stairs_bottom', (4.3, 3.8, F1), 0)
    S.mark('leo_door_in', (-8.6, leo_door, F2), 90)
    S.mark('hall2_by_leo', (-3.6, leo_door, F2), -90)
    S.mark('sis_door', (-3.6, sis_door, F2), -90)
    S.mark('mom_door', (5.0, mom_door, F2), 90)
    S.mark('mom_door_in', (8.8, mom_door, F2), -90)
    S.light('moon', look.sun('MoonLight', (0.25, 1.0, -0.55), 2.4, '#9fb6ff', 1.2))
    S.light('moon_fill', look.area('SkyFill', (0, -60, 60), (0, 0, 8), 90000, 80, '#5a6f9a'))
    moon('Moon', (24, -900, 150), 52, (0, 0, 10))
    stars()
    return S


# ---------------------------------------------------------------- the town
def house_shell(name, x, y, facing=0, w=24, d=18, floors=2, siding='#8a6a5a', roof='#3b3f4a', door_col='#2f4a3a',
                lit=(), porch=True, wreath=False, lights=False, seed=0, chimney=True, doors=1):
    """A town house seen only from outside: walls, gable roof, windows (lit ones glow warm), front doors with a
    gap under them (for the card shot), canopies, lanterns, wreaths and string lights. Front faces -y in its root
    space (facing 0 = toward -y). lit = {(floor, column)} of glowing windows."""
    rt = props.root(name, (x, y, 0), facing)
    rnd = random.Random(seed)
    sd = look.zones(f'Siding_{siding}', siding, pattern=('brick', dict(c1=siding, c2=siding, mortar='#2a2a30', w=60, h=0.85, gap=0.05,
                                                                     offset=0.0)), rough=0.6)
    trim = look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45)
    storey = 11.0
    H = 1.0 + floors * storey
    win_w = 3.6
    cols = max(2, int(w / 8))
    holes, wins = [], []
    door_xs = [(-w / 2 + w * (i + 0.5) / doors) for i in range(doors)]
    for f in range(floors):
        for c in range(cols):
            wx = -w / 2 + w * (c + 0.5) / cols
            if f == 0 and any(abs(wx - dx) < 4.2 for dx in door_xs):
                continue
            zs = 1.0 + f * storey + 2.8
            holes.append((wx - win_w / 2, wx + win_w / 2, zs, zs + 5.0))
            wins.append((wx, zs, (f, c) in lit))
    for dx in door_xs:
        holes.append((dx - 2.35, dx + 2.35, 1.0, 9.35))
    wall(f'{name}.F', 'x', -w / 2, w / 2, -0.35, 0.0, 1.0, H, sd, holes, parent=rt)
    B(f'{name}.Body', -w / 2, w / 2, 0.0, d, 1.0, H, sd, 0.02, parent=rt)
    B(f'{name}.Found', -w / 2 - 0.2, w / 2 + 0.2, -0.55, d + 0.2, -0.5, 1.0, look.zones('Foundation', '#6a6560'), 0.03, parent=rt)
    for i, (wx, zs, on) in enumerate(wins):
        window(f'{name}.W{i}', 'x', wx, -0.175, zs, win_w, 5.0, 0.35, 1, kind='lit' if on else 'dark', mull=(1, 1),
               lit=rnd.choice(['#ffcf8a', '#ffc070', '#ffd9a0']), parent=rt)
    for k, dx in enumerate(door_xs):
        door(f'{name}.Door{k}', 'x', dx, -0.175, 1.0, 4.0, 8.0, 0.35, 1, col=door_col, parent=rt, hinge=-1)
        B(f'{name}.Step{k}', dx - 3.0, dx + 3.0, -3.2, -0.3, 0.0, 1.0, look.flat('Stoop', '#8a8580', rough=0.8), 0.04, parent=rt)
        B(f'{name}.StepSnow{k}', dx - 2.9, dx + 2.9, -3.1, -0.4, 1.0, 1.12, mat('snow'), 0.05, parent=rt)
        if porch:
            r6.rbox(f'{name}.Canopy{k}', (6.4, 3.4, 0.35), (dx, -1.6, 10.2), (8, 0, 0), look.flat(f'Canopy_{roof}', roof), 0.04, parent=rt)
            r6.rbox(f'{name}.CanopySnow{k}', (6.2, 3.2, 0.4), (dx, -1.55, 10.55), (8, 0, 0), mat('snow'), 0.15, parent=rt)
            for sx in (-1, 1):
                B(f'{name}.Brk{k}{sx}', dx + sx * 2.9 - 0.15, dx + sx * 2.9 + 0.15, -1.2, -0.3, 9.0, 10.0, trim, 0.02, parent=rt)
        lt = wall_lantern(f'{name}.Lantern{k}', (dx + 3.0, -0.4, 7.4), 0, energy=700, parent=rt)
        bpy.data.objects[lt['light']].data.use_shadow = False     # decorative: keeps EEVEE's shadow pool for the big lights
        if wreath:
            r6.torus(f'{name}.Wreath{k}', 0.75, 0.24, (dx, -0.55, 6.6), look.flat('Wreath', '#24553a', rough=0.9), rot=(90, 0, 0), parent=rt)
            r6.ball(f'{name}.Bow{k}', 0.22, (dx, -0.8, 5.9), look.flat('Bow', '#c8302b'), parent=rt, seg=12)
    for sx in (-1, 1):
        B(f'{name}.Corner{sx}', sx * w / 2 - 0.25, sx * w / 2 + 0.25, -0.45, 0.05, 1.0, H, trim, 0.03, parent=rt)
    rise = gable_roof(f'{name}.Roof', -w / 2, w / 2, 0, d, H, rnd.choice((28, 32, 36)), 1.2, 0.9, roof, parent=rt, gable_m=sd)
    if chimney:
        cx = rnd.uniform(-w / 3, w / 3)
        top = H + rise * 0.55 + 4.0
        B(f'{name}.Chim', cx - 1.4, cx + 1.4, d * 0.62, d * 0.62 + 2.8, H, top, mat('stone'), 0.04, parent=rt)
        B(f'{name}.ChimSnow', cx - 1.5, cx + 1.5, d * 0.62 - 0.1, d * 0.62 + 2.9, top, top + 0.4, mat('snow'), 0.12, parent=rt)
    if lights:                                                    # string of coloured bulbs under the eave
        cols_ = ['#ff4a4a', '#ffd23a', '#4aff7a', '#4ab4ff', '#ff7ad8']
        n = int(w / 1.2)
        for i in range(n):
            bx = -w / 2 + w * (i + 0.5) / n
            sag = 0.4 * m.sin(m.pi * ((i % 6) + 0.5) / 6)
            r6.ball(f'{name}.Bulb{i}', 0.16, (bx, -1.0, H - 0.6 - sag), look.emit(f'Bulb_{cols_[i % 5]}', cols_[i % 5], 6.0), parent=rt, seg=8)
    return rt


def town(seed=2):
    """The street at night: houses on both sides of the road (along x), lanterns, cars, snowbanks, woods behind,
    a little church at the far end, the moon. Marks: 'doors_row' (the terrace with three doors, shot 8)."""
    S = Set('town')
    rnd = random.Random(seed)
    ground()
    asphalt = look.zones('Road', '#3a3e46', pattern=('noise', dict(c1='#2f333a', scale=0.3)), rough=0.5, spec=0.5)
    B('Road', -200, 200, -10, 10, -0.95, 0.02, asphalt, 0.0)
    for s in (-1, 1):
        B(f'Tracks{s}', -200, 200, s * 3.0 - 1.0, s * 3.0 + 1.0, -0.9, 0.04, look.flat('Slush', '#5a606a', rough=0.6), 0.0)
        B(f'Walk{s}', -200, 200, min(s * 10.6, s * 17), max(s * 10.6, s * 17), -0.9, 0.45, look.zones('Sidewalk', '#8f949b',
          pattern=('brick', dict(c1='#9a9fa6', c2='#8a8f96', mortar='#5e6268', w=4.0, h=4.0, gap=0.02, offset=0.0))), 0.04)
        B(f'WalkSnow{s}', -200, 200, min(s * 15.5, s * 17), max(s * 15.5, s * 17), 0.4, 0.7, mat('snow'), 0.1)
        B(f'Curb{s}', -200, 200, min(s * 10, s * 10.6), max(s * 10, s * 10.6), -0.5, 0.6, look.flat('Curb', '#a3a7ad'), 0.04)
        for i in range(26):                                        # snowbanks along the curb
            props.snow_pile(f'Bank{s}_{i}', (-190 + i * 15 + rnd.uniform(-3, 3), s * 9.4, 0.0), rnd.uniform(2.5, 4.0),
                            rnd.uniform(1.0, 1.6), seed=i + 50 * (s + 1))
    sidings = ['#8a6a5a', '#6f8196', '#9a8a6a', '#7a5a6a', '#6a7a6a', '#a07a5a', '#5f6f86', '#8e7c6e']
    doors = ['#7a1f24', '#2f4a3a', '#2a3a5a', '#5a3a2a', '#e9e6df']
    x, k, terrace_x = -150, 0, None
    while x < 150:                                                 # north side, fronts toward the road (-y)
        w = rnd.choice((22, 24, 26, 28))
        if k == 5:                                                 # the terrace with three doors in a row (shot 8)
            w = 36
            terrace_x = x + w / 2
            house_shell(f'N{k}', x + w / 2, 24, 0, w, 18, 2, '#7d5a4a', '#33373f', '#7a1f24', {(0, 0), (1, 1), (1, 3), (0, 3)},
                        porch=True, wreath=True, seed=k, doors=3)
        else:
            lit = {(rnd.randrange(2), rnd.randrange(3)) for _ in range(rnd.randint(1, 3))}
            house_shell(f'N{k}', x + w / 2, 24, 0, w, 18, rnd.choice((2, 2, 3)), sidings[k % len(sidings)], '#3b3f4a',
                        rnd.choice(doors), lit, porch=rnd.random() < 0.7, wreath=rnd.random() < 0.5, lights=k in (1, 6), seed=k)
        tree(f'NTree{k}', (x + w + 3.5, 30, 0), rnd.uniform(1.1, 1.5), k)
        x += w + 7
        k += 1
    x, k = -146, 0
    while x < 150:                                                 # south side, fronts toward the road (+y)
        w = rnd.choice((22, 24, 26, 28))
        lit = {(rnd.randrange(2), rnd.randrange(3)) for _ in range(rnd.randint(1, 3))}
        house_shell(f'S{k}', x + w / 2, -24, 180, w, 18, rnd.choice((2, 2, 3)), sidings[(k + 3) % len(sidings)], '#3b3f4a',
                    rnd.choice(doors), lit, porch=rnd.random() < 0.7, wreath=rnd.random() < 0.5, lights=k in (2, 5), seed=k + 20)
        tree(f'STree{k}', (x + w + 3.5, -30, 0), rnd.uniform(1.1, 1.5), k + 1)
        x += w + 7
        k += 1
    for i in range(10):                                            # lanterns, both sides, staggered
        for s in (-1, 1):
            lp = props.lamp_post(f'Lamp{s}_{i}', (-135 + i * 30 + (15 if s < 0 else 0), s * 12.5, 0.45), 0, energy=1400)
            S.light('street', lp['light'])
    props.car('Car1', (-22, -6.0, 0.0), 90, '#7a2a2a')
    props.car('Car2', (34, 6.0, 0.0), -90, '#2a4a6a')
    props.car('Car3', (88, -6.0, 0.0), 90, '#d8d4c8')
    forest('TownWoods', (-260, 260, 60, 220), 160, seed=11, scale=(1.2, 2.2))
    forest('TownWoodsS', (-260, 260, -220, -60), 160, seed=12, scale=(1.2, 2.2))
    forest('TownEnd', (215, 320, -60, 60), 60, seed=13, scale=(1.2, 2.2))
    stone = look.flat('ChurchWall', '#a9a294')                      # a little church at the far end, its window lit
    B('Church', 190, 214, -12, 12, 0, 22, stone, 0.05)
    gable_roof('ChurchRoof', 190, 214, -12, 12, 22, 40, 1.0, 1.0, '#3a2f2f', gable_m=stone)
    B('Steeple', 182, 192, -5, 5, 0, 48, stone, 0.05)
    r6.cyl('Spire', 6.5, 18, (187, 0, 57), look.flat('Spire', '#3a2f2f'), 4, 0.1, (0, 0, 45))
    B('ChurchWin', 181.7, 182.0, -1.6, 1.6, 30, 36, look.emit('ChurchGlow', '#ffc070', 3.0), 0.0)
    if terrace_x is not None:
        S.mark('doors_row', (terrace_x, 24.0, 1.0), 0)
    S.light('moon', look.sun('MoonLight', (0.5, -0.3, -0.6), 1.3, '#9fb6ff', 1.2))
    moon('Moon', (900, 120, 240), 60, (0, 0, 10))
    stars()
    return S


# ---------------------------------------------------------------- school hallway (day)
def school():
    """Corridor along +y (x -7..7, y 0..90, z 0..12), lockers on both walls, classroom doors, windows at the far end.
    Marks: 'mia_locker' (Mia's spot), 'statue0..3' (SCP-173, a bit closer on every cut)."""
    S = Set('school')
    wall_m = look.zones('SchoolWall', '#e8e2cf', [('Z', -99, 1.0, '#5a6a7a')], rough=0.7)
    floor_m = look.zones('SchoolFloor', '#d8d2c2', pattern=('checker', dict(c1='#9aa4ae', size=2.5)), rough=0.25, spec=0.6)
    ceil_m = look.zones('SchoolCeil', '#efede6', pattern=('brick', dict(c1='#efede6', c2='#e9e7e0', mortar='#c9c6bd', w=4, h=4, gap=0.02,
                                                                       offset=0.0)), rough=0.9)
    end_holes = [(-5.5, -0.6, 2.5, 10.5), (0.6, 5.5, 2.5, 10.5)]
    side_doors = [(18.0 - 2.35, 18.0 + 2.35, 0.0, 8.35), (52.0 - 2.35, 52.0 + 2.35, 0.0, 8.35)]
    room('Corridor', -7, 7, 0, 90, 0.0, 12.0, wall_m, floor_m, ceil_m, holes={'back': end_holes, 'left': side_doors, 'right': side_doors},
         base='#5a6a7a', base_h=0.6)
    for i, (h0, h1, z0, z1) in enumerate(end_holes):
        window(f'EndWin{i}', 'x', (h0 + h1) / 2, 90 + T / 2, z0, h1 - h0, z1 - z0, T, -1, mull=(1, 2), frame='#dcd8cc')
    B('Outside', -40, 40, 98, 99, -10, 40, look.emit('DaySky', '#d9ecff', 2.2), 0.0)      # bright day behind the far windows
    for s in (-1, 1):
        for j, y in enumerate((18.0, 52.0)):
            door(f'ClassDoor{s}{j}', 'y', y, s * (7 + T / 2), 0.0, 4.0, 8.0, T, -s, col='#a8744a', glass=True, hinge=1)
        for k, (y0, y1) in enumerate(((2.0, 15.3), (20.7, 30.6), (39.4, 49.3), (54.7, 86.0))):
            n = int((y1 - y0) / 1.9)
            col = ['#2f5f9a', '#9a2f3a'][(k + (s > 0)) % 2]
            if s < 0:
                props.lockers(f'Lockers{s}{k}', (-5.95, y0, 0.0), 90, n, col, seed=k)
            else:
                props.lockers(f'Lockers{s}{k}', (5.95, y0 + n * 1.9, 0.0), -90, n, col, seed=k + 10)
        props.bulletin(f'Board{s}', (s * 6.85, 35.0, 6.2), -90 * s, 6.0, 3.4)
    for i in range(10):                                            # ceiling panel lights
        y = 5 + i * 9
        B(f'Panel{i}', -2.5, 2.5, y - 1.2, y + 1.2, 11.85, 12.0, look.emit('PanelLight', '#f4f6ff', 3.5), 0.0)
        S.light('lights', look.area(f'PanelL{i}', (0, y, 11.7), (0, y, 0), 420, 4.0, '#f4f6ff'))
    B('Exit', -1.2, 1.2, 89.6, 89.9, 11.0, 11.8, look.emit('ExitSign', '#3aff7a', 2.5), 0.03)
    S.light('sun', look.sun('Sun', (-0.3, -1.0, -0.45), 3.0, '#fff2dc', 2.0))
    S.mark('mia_locker', (-4.2, 26.0, 0.0), 90)
    for i in range(4):
        S.mark(f'statue{i}', (2.0, 74.0 - i * 14.0, 0.0), 0)
    return S


# ---------------------------------------------------------------- the neighbour's bathroom (+ hall of covered mirrors)
def bathroom():
    """Bathroom x -6..6, y 0..10 (sink + empty mirror frame on the back wall); its door (left wall) opens to a short
    hall x -15..-6.6 where every mirror hangs under a sheet."""
    S = Set('bathroom')
    tiles = look.zones('BathTiles', '#e9ecee', pattern=('brick', dict(c1='#eef1f3', c2='#e4e8ea', mortar='#b9c0c6', w=1.0, h=1.0, gap=0.03,
                                                                       offset=0.0, plane='xz')), rough=0.2, spec=0.6)
    tiles_y = look.zones('BathTilesY', '#e9ecee', pattern=('brick', dict(c1='#eef1f3', c2='#e4e8ea', mortar='#b9c0c6', w=1.0, h=1.0, gap=0.03,
                                                                         offset=0.0, plane='yz')), rough=0.2, spec=0.6)
    paint = look.flat('BathPaint', '#a9cfc4', rough=0.7)
    floor_m = look.zones('BathFloor', '#3a4450', pattern=('checker', dict(c1='#e4e2dc', size=1.0)), rough=0.3, spec=0.5)
    ceil_m = look.flat('Ceiling', '#e8e4dc', rough=0.8)
    door_y = 2.6
    door_hole = (door_y - 2.15, door_y + 2.15, 0.0, 7.95)
    win_hole = (4.0, 7.0, 5.0, 8.5)
    room('Bath', -6, 6, 0, 10, 0.0, 10.5, paint, floor_m, ceil_m, holes={'left': [door_hole], 'right': [win_hole]}, base=None)
    wall('Bath.TileB', 'x', -6, 6, 9.9, 10.0, 0.0, 5.0, tiles)                     # tiles up to 5 in front of the paint
    wall('Bath.TileF', 'x', -6, 6, 0.0, 0.1, 0.0, 5.0, tiles)
    wall('Bath.TileL', 'y', 0.1, 9.9, -6.0, -5.9, 0.0, 5.0, tiles_y, [door_hole])
    wall('Bath.TileR', 'y', 0.1, 9.9, 5.9, 6.0, 0.0, 5.0, tiles_y)
    B('Bath.TileCap', -6, 6, 9.8, 10.0, 5.0, 5.2, look.flat('TileCap', '#7aa89a'), 0.03)
    dr = door('Bath.Door', 'y', door_y, -6.3, 0.0, 3.6, 7.6, 0.6, 1, col='#ece9e2', hinge=-1)
    bpy.data.objects[dr['leaf']].rotation_euler.z = m.radians(80)
    window('Bath.Win', 'y', 5.5, 6 + T / 2, 5.0, 3.0, 3.5, 2 * T, -1, frost=0.9, mull=(0, 0))
    props.sink('Sink', (-0.6, 8.7, 0.0), 0)
    props.mirror_frame('EmptyMirror', (-0.6, 9.8, 7.0), 0, 3.4, 4.0)
    S.mark('sink', (-0.6, 5.4, 0.0), 180)
    props.toilet('Toilet', (-4.3, 8.4, 0.0), 0)
    props.bathtub('Tub', (3.9, 5.0, 0.0), 0)
    props.towel('Towel', (-5.85, 6.6, 6.0), 90)
    bl = ceiling_lamp('BathLamp', (0, 5, 10.5), energy=1100, color='#fff0dc')
    S.light('bath', bl['light'])
    S.light('bath', look.area('BathWinLight', (11, 5.5, 8.0), (0, 5.5, 3), 2200, 3.0, '#dfe9ff'))
    B('Bath.Outside', 12, 13, -10, 20, -5, 20, look.emit('BathDay', '#c9dcf2', 1.5), 0.0)
    hall_m = look.zones('NbHall', '#b9a98a', [('Z', -99, 3.6, '#6a5040')], rough=0.8)
    room('NbHall', -15, -6.6, -2, 10, 0.0, 10.5, hall_m, look.zones('NbFloor', '#7a5a42', pattern=('brick', dict(c1='#7d5c44', c2='#6f513b',
         mortar='#3e2c20', w=6.0, h=0.7, gap=0.02))), ceil_m, holes={'right': [door_hole]})
    for i, (y, w, h) in enumerate(((0.5, 2.4, 3.2), (4.2, 2.0, 2.6), (7.8, 2.6, 3.6))):
        props.covered_frame(f'Covered{i}', (-14.7, y, 6.2), 90, w, h)
    props.covered_frame('CoveredBig', (-10.8, 9.7, 5.6), 0, 3.4, 4.6)
    hl = ceiling_lamp('NbHallLamp', (-10.8, 4, 10.5), energy=1000)
    S.light('hall', hl['light'])
    S.mark('hall', (-10.8, 2.0, 0.0), 0)
    return S


# ---------------------------------------------------------------- Grandma's living room
def grandma_room():
    """Room x -12..12, y 0..18, z 0..11; the big window in the back wall looks onto the snowy street (Krampus walks
    past it). Fireplace on the left wall, Grandma's rocking chair in front of the window."""
    S = Set('grandma_room')
    stripes = dict(c1='#bba47c', c2='#ad946c', mortar='#ad946c', w=0.7, h=200, gap=0.0, offset=0.0)
    paper = look.zones('Wallpaper', '#b9a27a', [('Z', -99, 3.8, '#6a4a32')], pattern=('brick', dict(stripes, plane='xz')), rough=0.85)
    paper_y = look.zones('WallpaperY', '#b9a27a', [('Z', -99, 3.8, '#6a4a32')], pattern=('brick', dict(stripes, plane='yz')), rough=0.85)
    planks = _house_mats()['planks']
    ceil_m = look.flat('Ceiling', '#e8e4dc', rough=0.8)
    big_win = (-4.5, 4.5, 2.6, 9.0)
    wall('GR.WallB', 'x', -12.3, 12.3, 18, 18.3, 0, 11, paper, [big_win])
    wall('GR.WallF', 'x', -12.3, 12.3, -0.3, 0, 0, 11, paper)
    wall('GR.WallL', 'y', 0, 18, -12.3, -12, 0, 11, paper_y)
    wall('GR.WallR', 'y', 0, 18, 12, 12.3, 0, 11, paper_y, [(5.95, 10.45, 0, 7.95)])
    B('GR.Floor', -12.3, 12.3, -0.3, 18.3, -0.4, 0, planks)
    B('GR.Ceil', -12.3, 12.3, -0.3, 18.3, 11, 11.4, ceil_m)
    B('GR.Rail', -12, 12, 17.85, 18.0, 3.8, 4.1, mat('wood_dark'), 0.03)
    window('GR.Win', 'x', 0, 18.15, 2.6, 9.0, 6.4, 0.3, -1, frost=0.08, curtains='#7a2f3a', mull=(2, 1))
    door('GR.Door', 'y', 8.2, 12.15, 0, 3.8, 7.6, 0.3, -1, col='#6a4a32', hinge=1)
    fp = props.fireplace('Fire', (-11.0, 9.0, 0), 90)
    S.light('fire', fp['light'])
    props.rocking_chair('Rocker', (0.0, 11.6, 0), -20)
    S.mark('rocker', (0.0, 11.6, 0.0), -20)
    props.armchair('Armchair', (7.6, 7.6, 0), -110)
    props.side_table('SideTable', (-3.6, 10.2, 0), 0, cookies=True)
    props.knitting_basket('Basket', (2.9, 10.4, 0), 20)
    props.rug('GRRug', (0.0, 9.0, 0), 11.0, 0, '#7a2f3a', '#d8b878', round_=True)
    props.bookshelf('GRShelf', (11.0, 2.8, 0), -90, 4.4, 7.6, 'wood_dark', seed=12)
    fl = props.lamp('FloorLamp', (10.0, 12.8, 0), 0, shade='#e8d2a8', energy=1400, height=6.0)
    S.light('lamp', fl['light'])
    for i, (x, z, c) in enumerate(((-9.0, 7.6, '#9ab0c8'), (-6.8, 8.3, '#c8a07a'), (8.0, 7.4, '#a8b89a'))):
        props.photo(f'GRPic{i}', (x, 17.95, z), 0, 1.6, 2.0, standing=False, frame='#3a2a1e', tint=c)
    props.photo('MantelPic', (-10.7, 8.0, 5.68), 90, 0.9, 1.1)
    S.light('fill', look.area('GRFill', (0, -4, 8), (0, 9, 3), 5000, 8.0, '#ffeedd'))
    ground(z=-0.05)                                                # outside the window: the street
    B('GR.OutRoad', -80, 80, 38, 52, -0.95, 0.03, look.flat('Slush', '#5a606a', rough=0.6), 0.0)
    house_shell('GROpp1', -18, 66, 0, 24, 18, 2, '#7a5a6a', '#3b3f4a', '#2f4a3a', {(0, 0), (1, 2)}, seed=31)
    house_shell('GROpp2', 14, 66, 0, 26, 18, 2, '#6f8196', '#3b3f4a', '#7a1f24', {(1, 0)}, seed=32, lights=True)
    lp = props.lamp_post('GRLamp', (6, 34, 0), 0, energy=1600)
    S.light('street', lp['light'])
    tree('GRTree', (-26, 30, 0), 1.4, 1)
    forest('GRWoods', (-200, 200, 95, 240), 90, seed=21, scale=(1.2, 2.0))
    S.mark('window_out', (-30.0, 30.0, 0.0), 90)
    S.light('moon', look.sun('MoonLight', (0.3, -0.6, -0.6), 1.0, '#9fb6ff', 1.2))
    stars()
    return S
