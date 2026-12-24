"""props.py - furniture and props in the Roblox block style, all from rounded boxes, cylinders and balls.

Every prop has its own root empty (location + turn), its parts are built in the root's space:
  x = width, y = depth (the prop's front faces -y, like the characters), z = up from the floor.
Units are studs (Leo is 5.2 tall, a door 7.5, a room 10.5 high).
"""
import math as m
import os
import random

import bmesh
import bpy
from mathutils import Vector

from . import look, r6
from .look import srgb

FONT_DIR = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')


# ---------------------------------------------------------------- basics
def root(name, loc=(0, 0, 0), rot=0.0, parent=None, scale=1.0):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.4
    r6.link(e, parent)
    e.location = loc
    e.rotation_euler.z = m.radians(rot)
    e.scale = (scale,) * 3
    return e


def P(rt, name, size, center, mat, bev=0.05, seg=2):
    """Axis box inside a prop root."""
    return r6.box(f'{rt.name}.{name}', size, center, mat, bev, seg, parent=rt)


def R(rt, name, size, center, rot, mat, bev=0.04):
    return r6.rbox(f'{rt.name}.{name}', size, center, rot, mat, bev, 2, parent=rt)


def C(rt, name, r, h, center, mat, rot=(0, 0, 0), r2=None, seg=24, bev=0.0):
    return r6.cyl(f'{rt.name}.{name}', r, h, center, mat, seg, r2, rot, bev, parent=rt)


def S(rt, name, r, center, mat, scale=(1, 1, 1), rot=(0, 0, 0), seg=20):
    return r6.ball(f'{rt.name}.{name}', r, center, mat, scale, rot, parent=rt, seg=seg)


def font(kind='bold'):
    files = {'bold': 'arialbd.ttf', 'black': 'ariblk.ttf', 'round': 'seguibl.ttf', 'impact': 'impact.ttf',
             'horror': 'CHILLER.TTF', 'digital': 'bahnschrift.ttf'}
    path = os.path.join(FONT_DIR, files.get(kind, 'arialbd.ttf'))
    if os.path.exists(path):
        return bpy.data.fonts.load(path, check_existing=True)
    for path in ('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(path):                         # Linux
            return bpy.data.fonts.load(path, check_existing=True)
    return None                                          # Blender's own font


def text(rt, name, body, size, center, mat, rot=(90, 0, 0), kind='bold', extrude=0.01, align='CENTER', width=None,
         spacing=1.0):
    cu = bpy.data.curves.new(f'{rt.name}.{name}' if rt else name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.space_line = spacing
    f = font(kind)
    if f:
        cu.font = f
    if width:
        cu.text_boxes[0].width = width
        cu.text_boxes[0].x = -width / 2
    o = bpy.data.objects.new(cu.name, cu)
    r6.link(o, rt)
    o.location = center
    o.rotation_euler = [m.radians(a) for a in rot]
    o.data.materials.append(mat)
    return o


# ---------------------------------------------------------------- shared materials
def mat(key):
    F, Z, E = look.flat, look.zones, look.emit
    table = {
        'wood': lambda: Z('Wood', '#8a5a3a', pattern=('noise', dict(c1='#6e4429', scale=3.0, lo=0.3, hi=0.8)), rough=0.6),
        'wood_dark': lambda: Z('WoodDark', '#5a3a26', pattern=('noise', dict(c1='#3f281a', scale=3.0, lo=0.3, hi=0.8)), rough=0.55),
        'wood_light': lambda: Z('WoodLight', '#c39a6b', pattern=('noise', dict(c1='#a98256', scale=3.0, lo=0.3, hi=0.8)), rough=0.6),
        'white_paint': lambda: F('WhitePaint', '#ece9e2', rough=0.5),
        'metal': lambda: F('Metal', '#9aa0a8', rough=0.35, metal=0.8),
        'metal_dark': lambda: F('MetalDark', '#3a3d42', rough=0.4, metal=0.7),
        'black': lambda: F('BlackPlastic', '#1a1b1e', rough=0.45),
        'gold': lambda: F('Gold', '#d9a640', rough=0.3, metal=1.0),
        'brass': lambda: F('Brass', '#b88a3e', rough=0.35, metal=1.0),
        'paper': lambda: F('Paper', '#f1ece0', rough=0.85),
        'snow': lambda: Z('Snow', '#eef3fa', pattern=('noise', dict(c1='#dfe7f2', scale=1.2, lo=0.35, hi=0.75)), rough=0.8, spec=0.35, bump=0.12),
        'cloth_white': lambda: F('ClothWhite', '#e9e6df', rough=0.9, spec=0.2),
        'glass_dark': lambda: F('GlassDark', '#1c2633', rough=0.08, spec=0.8),
        'bulb_warm': lambda: E('BulbWarm', '#ffd9a0', 6.0),
        'bulb_white': lambda: E('BulbWhite', '#fff4e4', 5.0),
        'flame': lambda: E('Flame', '#ffb03a', 9.0),
        'flame_core': lambda: E('FlameCore', '#fff0b0', 12.0),
        'red_led': lambda: E('RedLED', '#ff2a1a', 7.0),
        'red_led_off': lambda: F('RedLEDOff', '#2a0c0c', rough=0.4),
        'stone': lambda: Z('Stone', '#7d7973', pattern=('brick', dict(c1='#8a857e', c2='#6f6a64', mortar='#4a4642', w=1.8, h=0.9, gap=0.06, plane='xz', bias=0.2)), rough=0.85),
        'soot': lambda: F('Soot', '#141212', rough=0.95),
    }
    return table[key]()


# ---------------------------------------------------------------- bedroom
def bed(name, loc, rot=0, w=5.4, l=8.6, frame='wood', blanket='#2f4a7a', blanket2=None, pillow='#eeeae2',
        legs=1.35, head_h=3.8, kid=False, double=False, parent=None):
    """Head at +y (against the wall), foot toward -y. legs = clear height under the bed (the under-bed shot)."""
    rt = root(name, loc, rot, parent)
    fm = mat(frame) if isinstance(frame, str) and frame in ('wood', 'wood_dark', 'wood_light', 'white_paint') else look.flat(f'{name}.Frame', frame)
    if double:
        w = 8.0
    hw, hl = w / 2, l / 2
    for sx in (-1, 1):                                       # legs and side rails
        for sy in (-1, 1):
            P(rt, f'Leg{sx}{sy}', (0.5, 0.5, legs + 0.6), (sx * (hw - 0.25), sy * (hl - 0.25), (legs + 0.6) / 2), fm, 0.06)
        P(rt, f'Rail{sx}', (0.35, l, 0.6), (sx * (hw - 0.17), 0, legs + 0.3), fm, 0.06)
    P(rt, 'Head', (w, 0.45, head_h), (0, hl - 0.22, head_h / 2), fm, 0.12, 3)
    P(rt, 'Foot', (w, 0.4, legs + 1.4), (0, -hl + 0.2, (legs + 1.4) / 2), fm, 0.1, 3)
    P(rt, 'Mattress', (w - 0.5, l - 0.8, 1.1), (0, 0, legs + 0.9), look.flat('Mattress', '#f2efe8', rough=0.9), 0.3, 4)
    bmat = look.zones(f'{name}.Blanket', blanket,
                      pattern=('dots', dict(c1=blanket2, scale=1.6, size=0.12)) if blanket2 else None, rough=0.9, spec=0.2)
    P(rt, 'Blanket', (w - 0.2, l - 2.4, 0.55), (0, -1.0, legs + 1.6), bmat, 0.24, 4)
    P(rt, 'Fold', (w - 0.15, 0.9, 0.62), (0, 1.95 - 0.6, legs + 1.62), look.flat(f'{name}.Sheet', '#f4f1ea', rough=0.9), 0.25, 4)
    px = (-hw / 2 + 0.2, hw / 2 - 0.2) if double else (0,)
    for i, x in enumerate(px):
        P(rt, f'Pillow{i}', (min(3.4, w - 1.2), 1.5, 0.75), (x, hl - 1.35, legs + 1.75), look.flat(f'{name}.Pillow', pillow, rough=0.9), 0.32, 4)
    rt['pillow'] = (0, hl - 1.35, legs + 2.1)
    rt['top'] = legs + 1.9
    return rt


def nightstand(name, loc, rot=0, col='wood', parent=None, w=2.2):
    rt = root(name, loc, rot, parent)
    wm = mat(col) if col in ('wood', 'wood_dark', 'wood_light', 'white_paint') else look.flat(f'{name}.Body', col)
    P(rt, 'Body', (w, 2.0, 2.6), (0, 0, 1.3), wm, 0.08)
    P(rt, 'Drawer', (w - 0.3, 0.1, 0.9), (0, -1.02, 1.85), wm, 0.04)
    S(rt, 'Knob', 0.12, (0, -1.12, 1.85), mat('brass'))
    rt['top'] = 2.6
    return rt


def lamp(name, loc, rot=0, shade='#f3e3c4', energy=60.0, color='#ffcf8f', parent=None, height=1.6, light=True):
    """Table lamp with a real point light inside the shade."""
    rt = root(name, loc, rot, parent)
    C(rt, 'Base', 0.45, 0.2, (0, 0, 0.1), mat('brass'))
    C(rt, 'Stem', 0.08, height, (0, 0, 0.2 + height / 2), mat('brass'))
    sm = look.flat(f'{name}.Shade', shade, rough=0.9, emit=shade, emit_strength=0.6 if light else 0.0)
    shade_o = C(rt, 'Shade', 0.75, 0.9, (0, 0, height + 0.45), sm, r2=0.45, seg=28)
    shade_o.visible_shadow = False                         # the bulb's light must get out of the shade
    rt['light'] = ''
    if light:
        L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.25)
        L.parent = rt
        L.location = (0, 0, height + 0.25)
        rt['light'] = L.name
    return rt


def desk(name, loc, rot=0, col='wood', w=6.0, parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat(col)
    P(rt, 'Top', (w, 2.6, 0.25), (0, 0, 3.0), wm, 0.06)
    for sx in (-1, 1):
        P(rt, f'Leg{sx}', (0.3, 2.3, 2.9), (sx * (w / 2 - 0.3), 0, 1.45), wm, 0.05)
    P(rt, 'Drawers', (1.8, 2.2, 2.7), (w / 2 - 1.3, 0, 1.55), wm, 0.06)
    for i in range(2):
        S(rt, f'Knob{i}', 0.1, (w / 2 - 1.3, -1.14, 2.3 - i * 1.1), mat('brass'))
        P(rt, f'Dr{i}', (1.6, 0.08, 0.95), (w / 2 - 1.3, -1.12, 2.3 - i * 1.1), wm, 0.03)
    rt['top'] = 3.12
    return rt


def chair(name, loc, rot=0, col='wood', seat_col=None, parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat(col) if col in ('wood', 'wood_dark', 'wood_light', 'white_paint') else look.flat(f'{name}.Wood', col)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P(rt, f'Leg{sx}{sy}', (0.25, 0.25, 1.9), (sx * 0.85, sy * 0.85, 0.95), wm, 0.04)
    P(rt, 'Seat', (2.0, 2.0, 0.25), (0, 0, 2.0), look.flat(f'{name}.Seat', seat_col) if seat_col else wm, 0.06)
    P(rt, 'Back', (2.0, 0.25, 2.0), (0, 0.88, 3.1), wm, 0.06)
    return rt


def photo(name, loc, rot=0, w=1.1, h=1.4, image=None, frame='#2b211b', parent=None, standing=True, tint='#c9a27a'):
    """Picture frame. image = path to a PNG (the photo of Dad); without it a warm placeholder print."""
    rt = root(name, loc, rot, parent)
    fm = look.flat(f'{name}.Frame', frame, rough=0.4)
    z0 = h / 2 + 0.05 if standing else 0
    P(rt, 'Frame', (w, 0.12, h), (0, 0, z0), fm, 0.03)
    pm = bpy.data.materials.new(f'{name}.Print')
    b = next(n for n in pm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.35
    if image and os.path.exists(image):
        tex = pm.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(image, check_existing=True)
        tc = pm.node_tree.nodes.new('ShaderNodeTexCoord')    # plane x/z -> image u/v
        sep = pm.node_tree.nodes.new('ShaderNodeSeparateXYZ')
        cmb = pm.node_tree.nodes.new('ShaderNodeCombineXYZ')
        pm.node_tree.links.new(tc.outputs['Generated'], sep.inputs[0])
        pm.node_tree.links.new(sep.outputs[0], cmb.inputs[0])
        pm.node_tree.links.new(sep.outputs[2], cmb.inputs[1])
        pm.node_tree.links.new(cmb.outputs[0], tex.inputs['Vector'])
        pm.node_tree.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = srgb(tint)
    pr = r6.rbox(f'{name}.PrintPlane', (w - 0.24, 0.02, h - 0.24), (0, -0.07, z0), (0, 0, 0), pm, 0, parent=rt)
    if standing:
        R(rt, 'Stand', (0.25, 0.8, 0.08), (0, 0.35, 0.5), (60, 0, 0), fm, 0.02)
    rt['print'] = pr.name
    return rt


class Clock:
    """Bedside digital clock with real 7-segment digits: clock.show('2:59', frame) / clock.show('3:00', frame)."""
    SEG = {'a': (0, 1, True), 'b': (1, 0.5, False), 'c': (1, -0.5, False), 'd': (0, -1, True), 'e': (-1, -0.5, False),
           'f': (-1, 0.5, False), 'g': (0, 0, True)}
    DIGITS = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
              '8': 'abcdefg', '9': 'abcdfg', ' ': ''}

    def __init__(self, name, loc, rot=0, parent=None, scale=1.0):
        self.rt = rt = root(name, loc, rot, parent, scale)
        body = look.flat(f'{name}.Body', '#16171a', rough=0.35)
        P(rt, 'Body', (2.6, 1.0, 1.2), (0, 0, 0.6), body, 0.12, 3)
        P(rt, 'Face', (2.3, 0.05, 0.9), (0, -0.5, 0.62), look.flat(f'{name}.Glass', '#0a0b0d', rough=0.1, spec=0.8), 0.03)
        self.on, self.off = mat('red_led'), mat('red_led_off')
        self.segs = []
        dw, dh, t = 0.36, 0.62, 0.07
        for di, cx in enumerate((-0.82, -0.36, 0.28, 0.74)):
            d = {}
            for key, (sx, sz, horiz) in self.SEG.items():
                size = (dw - 0.06, 0.03, t) if horiz else (t, 0.03, dh / 2 - 0.06)
                c = (cx + sx * dw / 2, -0.53, 0.62 + sz * dh / 2)
                P(rt, f'Off{di}{key}', size, c, self.off, 0.01, 1)
                d[key] = P(rt, f'On{di}{key}', size, (c[0], c[1] - 0.005, c[2]), self.on, 0.01, 1)
            self.segs.append(d)
        self.colon = [P(rt, f'Colon{i}', (0.07, 0.03, 0.07), (0.0, -0.535, 0.62 + s * 0.15), self.on, 0.01, 1) for i, s in enumerate((-1, 1))]
        self.light = look.point(f'{name}.Glow', (0, 0, 0), 14.0, '#ff3a20', 0.3)
        self.light.parent = rt
        self.light.location = (0, -1.0, 0.65)

    def show(self, hhmm, frame=None):
        s = hhmm.replace(':', '').rjust(4)
        for d, ch in zip(self.segs, s):
            lit = self.DIGITS[ch]
            for key, o in d.items():
                o.hide_render = o.hide_viewport = key not in lit
                if frame is not None:
                    o.keyframe_insert('hide_render', frame=frame)
        return self


def night_light(name, loc, rot=0, color='#ffd28a', energy=8.0, parent=None, shape='moon'):
    rt = root(name, loc, rot, parent)
    P(rt, 'Plug', (0.6, 0.25, 0.8), (0, 0, 0), mat('white_paint'), 0.08)
    gm = look.emit(f'{name}.Glow', color, 3.0)
    if shape == 'moon':
        S(rt, 'Moon', 0.38, (0, -0.2, 0.1), gm, (1, 0.5, 1))
    else:
        S(rt, 'Star', 0.3, (0, -0.2, 0.1), gm, (1, 0.5, 1))
    L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.2)
    L.parent = rt
    L.location = (0, -0.6, 0.1)
    rt['light'] = L.name
    return rt


def poster(name, loc, rot=0, w=3.0, h=4.0, kind='space', parent=None):
    """Wall poster, flat on a wall facing -y of its root."""
    rt = root(name, loc, rot, parent)
    if kind == 'space':
        P(rt, 'Board', (w, 0.05, h), (0, 0, 0), look.flat(f'{name}.Bg', '#1b2450', rough=0.7), 0.01, 1)
        S(rt, 'Planet', w * 0.24, (-w * 0.12, -0.05, h * 0.12), look.flat(f'{name}.Planet', '#e08a3c'), (1, 0.15, 1))
        R(rt, 'Ring', (w * 0.78, 0.04, 0.12), (-w * 0.12, -0.09, h * 0.12), (0, -18, 0), look.flat(f'{name}.Ring', '#f4d28a'), 0.02)
        rnd = random.Random(3)
        for i in range(14):
            S(rt, f'St{i}', 0.04 + rnd.random() * 0.04, ((rnd.random() - 0.5) * w * 0.9, -0.05, (rnd.random() - 0.5) * h * 0.9),
              look.emit('PosterStar', '#fff6d8', 1.5), (1, 0.3, 1), seg=8)
        R(rt, 'Rocket', (0.35, 0.05, 1.0), (w * 0.25, -0.05, -h * 0.22), (0, 30, 0), look.flat(f'{name}.Rocket', '#e9e6df'), 0.06)
    elif kind == 'game':
        P(rt, 'Board', (w, 0.05, h), (0, 0, 0), look.flat(f'{name}.Bg', '#b3262a', rough=0.7), 0.01, 1)
        P(rt, 'Blade', (0.35, 0.05, h * 0.55), (0, -0.05, h * 0.08), look.flat(f'{name}.Blade', '#d6dde6', metal=0.6, rough=0.3), 0.02)
        P(rt, 'Guard', (1.3, 0.05, 0.25), (0, -0.06, -h * 0.2), mat('gold'), 0.02)
        text(rt, 'Title', 'LEVEL 99', w * 0.17, (0, -0.06, h * 0.38), look.flat('PosterText', '#ffe9a8'), kind='black')
    else:                                                     # drawing / family picture by a kid
        P(rt, 'Board', (w, 0.05, h), (0, 0, 0), mat('paper'), 0.01, 1)
        S(rt, 'Sun', w * 0.12, (w * 0.28, -0.05, h * 0.3), look.flat('Crayon1', '#f2b620'), (1, 0.2, 1))
        for i, (x, c) in enumerate(((-0.3, '#d83a3a'), (0.0, '#3a6fd8'), (0.25, '#e07ab0'))):
            P(rt, f'Kid{i}', (w * 0.12, 0.05, h * 0.3), (x * w, -0.05, -h * 0.15), look.flat(f'Crayon_{c}', c), 0.02)
    return rt


def rug(name, loc, w, l, col='#7a3b3b', border='#d8c9a8', rot=0, parent=None, round_=False):
    rt = root(name, loc, rot, parent)
    if round_:
        C(rt, 'Border', w / 2, 0.06, (0, 0, 0.03), look.flat(f'{name}.B', border, rough=0.95), seg=40)
        C(rt, 'Rug', w / 2 - 0.4, 0.08, (0, 0, 0.04), look.flat(f'{name}.R', col, rough=0.95), seg=40)
    else:
        P(rt, 'Border', (w, l, 0.06), (0, 0, 0.03), look.flat(f'{name}.B', border, rough=0.95), 0.02, 1)
        P(rt, 'Rug', (w - 0.8, l - 0.8, 0.08), (0, 0, 0.04), look.flat(f'{name}.R', col, rough=0.95), 0.02, 1)
    return rt


def wardrobe(name, loc, rot=0, col='wood', w=5.0, h=8.5, parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat(col) if col in ('wood', 'wood_dark', 'wood_light', 'white_paint') else look.flat(f'{name}.Body', col)
    P(rt, 'Body', (w, 2.4, h), (0, 0, h / 2), wm, 0.08)
    for sx in (-1, 1):
        P(rt, f'Door{sx}', (w / 2 - 0.15, 0.1, h - 0.6), (sx * w / 4, -1.22, h / 2), wm, 0.04)
        P(rt, f'Handle{sx}', (0.1, 0.12, 0.8), (sx * 0.3, -1.32, h / 2), mat('brass'), 0.03)
    return rt


def bookshelf(name, loc, rot=0, w=4.5, h=7.5, col='wood_dark', seed=1, parent=None, toys=False):
    rt = root(name, loc, rot, parent)
    wm = mat(col)
    P(rt, 'Back', (w, 0.2, h), (0, 0.6, h / 2), wm, 0.03)
    for sx in (-1, 1):
        P(rt, f'Side{sx}', (0.25, 1.4, h), (sx * (w / 2 - 0.12), 0, h / 2), wm, 0.04)
    rnd = random.Random(seed)
    cols = ['#b33a3a', '#3a6db3', '#3a9a5a', '#d8a93a', '#7a4ab3', '#e9e6df', '#2d2d33', '#c96a2a']
    shelves = [0.25 + i * (h - 0.3) / 4 for i in range(5)]
    for i, z in enumerate(shelves):
        P(rt, f'Shelf{i}', (w - 0.3, 1.3, 0.18), (0, 0, z), wm, 0.03)
        if i == 4:
            break
        x = -w / 2 + 0.4
        while x < w / 2 - 0.6:
            bw = 0.22 + rnd.random() * 0.2
            bh = 1.0 + rnd.random() * 0.4
            if toys and rnd.random() < 0.18:
                S(rt, f'Toy{i}{x:.1f}', 0.35, (x + 0.3, 0, z + 0.45), look.flat(f'Toy_{i % 4}', cols[(i + 3) % len(cols)]), seg=14)
                x += 0.8
                continue
            tilt = 12 if rnd.random() < 0.08 else 0
            R(rt, f'Book{i}{x:.1f}', (bw, 1.0, bh), (x + bw / 2, 0, z + 0.09 + bh / 2), (0, tilt, 0),
              look.flat(f'Book_{rnd.randrange(len(cols))}', cols[rnd.randrange(len(cols))], rough=0.7), 0.02)
            x += bw + 0.03
    return rt


def toy_box(name, loc, rot=0, col='#d8a93a', parent=None):
    rt = root(name, loc, rot, parent)
    P(rt, 'Box', (3.0, 2.0, 1.8), (0, 0, 0.9), look.flat(f'{name}.Box', col), 0.1)
    R(rt, 'Lid', (3.1, 2.1, 0.25), (0, 0.6, 2.2), (-28, 0, 0), look.flat(f'{name}.Lid', '#c94a5a'), 0.08)
    S(rt, 'Ball', 0.55, (-0.6, -0.2, 2.0), look.flat('ToyBall', '#3a6db3'))
    P(rt, 'Block', (0.7, 0.7, 0.7), (0.7, -0.2, 1.95), look.flat('ToyBlock', '#3a9a5a'), 0.06)
    return rt


def plush_bunny(name, loc, rot=0, col='#f2d6e4', parent=None, scale=1.0):
    rt = root(name, loc, rot, parent, scale)
    fm = look.flat(f'{name}.Fur', col, rough=0.95, spec=0.15)
    S(rt, 'Body', 0.55, (0, 0, 0.55), fm, (1, 0.9, 1.05))
    S(rt, 'Head', 0.45, (0, -0.05, 1.35), fm)
    for sx in (-1, 1):
        S(rt, f'Ear{sx}', 0.16, (sx * 0.2, 0, 2.0), fm, (1, 0.6, 3.2), (0, sx * 12, 0))
    for sx in (-1, 1):
        S(rt, f'Eye{sx}', 0.06, (sx * 0.16, -0.43, 1.42), mat('black'), seg=10)
    return rt


def phone(name, loc=(0, 0, 0), rot=0, parent=None, screen='#bcd6ff', strength=2.5):
    """Phone lying on its back (screen up) or held - turn the root. Returns root, rt['screen'] = screen object."""
    rt = root(name, loc, rot, parent)
    P(rt, 'Body', (0.7, 1.4, 0.09), (0, 0, 0.045), look.flat('PhoneBody', '#121316', rough=0.3, metal=0.3), 0.06, 3)
    sm = look.emit(f'{name}.Screen', screen, strength)
    sc = P(rt, 'Screen', (0.62, 1.3, 0.01), (0, 0, 0.095), sm, 0.03, 2)
    rt['screen'] = sc.name
    return rt


# ---------------------------------------------------------------- the hunting card
CARDS = {
    'skinwalker': ('SKINWALKER', 'Never answer when it calls you with the voice of someone you love.'),
    'scp173': ('SCP-173', 'It can only move when you blink.'),
    'krampus': ('KRAMPUS', 'He only takes bad people.'),
    'mary': ('BLOODY MARY', 'Never look into a mirror at night.'),
}
CARD_DIR = os.path.join(r6.ROOT, 'assets', 'cards')


def _image_mat(name, path, emit=0.0):
    pm = bpy.data.materials.new(name)
    nt = pm.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.55
    if os.path.exists(path):
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(path, check_existing=True)
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        cmb = nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        nt.links.new(sep.outputs[0], cmb.inputs[0])
        nt.links.new(sep.outputs[2], cmb.inputs[1])
        nt.links.new(cmb.outputs[0], tex.inputs['Vector'])
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
        if emit:
            nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = emit
    else:
        b.inputs['Base Color'].default_value = srgb('#3a0a0c')
    return pm


def card(name, key='skinwalker', loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1.0):
    """The black card that slides under your door: matte black, gold border, the monster in a gold frame, its name in
    red capitals, RULE: and the rule in white. The back is black with a gold eye. Front faces -y (the root's).
    rt['glow'] = a red light for the reveal (energy 0 until a shot raises it). Size 1.65 x 2.4 studs at scale 1."""
    rt = root(name, loc, 0, parent, scale)
    rt.rotation_euler = [m.radians(a) for a in rot]
    title, rule = CARDS[key]
    black = look.flat('CardBlack', '#0c0c0f', rough=0.7, spec=0.25)
    gold = look.flat('CardGold', '#e0b24a', rough=0.3, metal=1.0, emit='#ffcf6a', emit_strength=0.25)
    red = look.flat('CardRed', '#e0262b', rough=0.4, emit='#ff2a22', emit_strength=1.2)
    white = look.flat('CardWhite', '#f2efe8', rough=0.5, emit='#ffffff', emit_strength=0.25)
    W, H, D = 1.65, 2.4, 0.04
    P(rt, 'Body', (W, D, H), (0, 0, 0), black, 0.06, 3)
    for side in (-1, 1):                                       # gold border on both faces
        y = side * (D / 2 + 0.004)
        i = 0.09
        P(rt, f'BT{side}', (W - 2 * i, 0.008, 0.03), (0, y, H / 2 - i), gold, 0.0, 1)
        P(rt, f'BB{side}', (W - 2 * i, 0.008, 0.03), (0, y, -H / 2 + i), gold, 0.0, 1)
        P(rt, f'BL{side}', (0.03, 0.008, H - 2 * i), (-W / 2 + i, y, 0), gold, 0.0, 1)
        P(rt, f'BR{side}', (0.03, 0.008, H - 2 * i), (W / 2 - i, y, 0), gold, 0.0, 1)
        for cx in (-1, 1):
            for cz in (-1, 1):
                R(rt, f'Dia{side}{cx}{cz}', (0.09, 0.01, 0.09), (cx * (W / 2 - i), y, cz * (H / 2 - i)), (0, 45, 0), gold, 0.0)
    # front: picture window
    aw, ah, az = 1.3, 1.2, 0.42
    pic = _image_mat(f'CardArt_{key}', os.path.join(CARD_DIR, f'{key}.png'), emit=0.35)
    r6.rbox(f'{name}.Art', (aw, 0.006, ah), (0, -D / 2 - 0.005, az), (0, 0, 0), pic, 0, parent=rt)
    fy = -D / 2 - 0.008
    P(rt, 'AT', (aw + 0.06, 0.01, 0.03), (0, fy, az + ah / 2 + 0.015), gold, 0.0, 1)
    P(rt, 'AB', (aw + 0.06, 0.01, 0.03), (0, fy, az - ah / 2 - 0.015), gold, 0.0, 1)
    P(rt, 'AL', (0.03, 0.01, ah), (-aw / 2 - 0.015, fy, az), gold, 0.0, 1)
    P(rt, 'AR', (0.03, 0.01, ah), (aw / 2 + 0.015, fy, az), gold, 0.0, 1)
    size = 0.19 if len(title) <= 8 else 0.16
    text(rt, 'Name', title, size, (0, -D / 2 - 0.006, -0.36), red, kind='impact', extrude=0.004)
    text(rt, 'RuleTag', 'RULE:', 0.09, (0, -D / 2 - 0.006, -0.57), gold, kind='black', extrude=0.003)
    text(rt, 'Rule', rule, 0.095, (0, -D / 2 - 0.006, -0.82), white, kind='bold', extrude=0.003, width=1.36, spacing=1.0)
    # back: a gold eye
    by = D / 2 + 0.006
    torus_m = r6.torus(f'{name}.EyeRing', 0.32, 0.025, (0, by, 0.05), gold, rot=(90, 0, 0), parent=rt)
    torus_m.scale = (1.0, 0.55, 1.0)
    S(rt, 'Pupil', 0.11, (0, by, 0.05), red, (1, 0.2, 1), seg=16)
    for i, a in enumerate((-50, -25, 0, 25, 50)):              # lashes
        R(rt, f'Lash{i}', (0.025, 0.01, 0.14), (m.sin(m.radians(a)) * 0.34, by, 0.05 + 0.22 + m.cos(m.radians(a)) * 0.04), (0, a, 0), gold, 0.0)
    text(rt, 'Back13', '13', 0.16, (0, by, -0.55), gold, rot=(90, 0, 180), kind='black', extrude=0.003)
    L = look.point(f'{name}.Glow', (0, 0, 0), 0.0, '#ff2a1a', 0.4)
    L.parent = rt
    L.location = (0, -0.8, 0.2)
    rt['glow'] = L.name
    return rt


# ---------------------------------------------------------------- living room, dining, kitchen
def table(name, loc, rot=0, w=8.0, l=5.0, h=3.0, col='wood', cloth=None, parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat(col)
    P(rt, 'Top', (w, l, 0.3), (0, 0, h), wm, 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P(rt, f'Leg{sx}{sy}', (0.4, 0.4, h - 0.15), (sx * (w / 2 - 0.5), sy * (l / 2 - 0.5), (h - 0.15) / 2), wm, 0.05)
    if cloth:
        P(rt, 'Cloth', (w + 0.3, l + 0.3, 0.06), (0, 0, h + 0.17), look.flat(f'{name}.Cloth', cloth, rough=0.9), 0.02, 1)
    rt['top'] = h + 0.2
    return rt


def cake(name, loc, rot=0, candles=13, parent=None, lit=True, scale=1.0):
    """Two-tier birthday cake with a ring of candles (13 for Leo). rt['flames'] = flame object names, rt['light']."""
    rt = root(name, loc, rot, parent, scale)
    C(rt, 'Plate', 1.75, 0.08, (0, 0, 0.04), look.flat('CakePlate', '#f4f2ee', rough=0.3), seg=40)
    sponge = look.zones('CakeSponge', '#f7efe4', [('Z', 0.0, 0.18, '#f3d7e3')], space='Generated', rough=0.6)
    C(rt, 'Tier1', 1.45, 1.05, (0, 0, 0.6), sponge, seg=40, bev=0.06)
    C(rt, 'Tier2', 0.95, 0.85, (0, 0, 1.55), sponge, seg=40, bev=0.06)
    drip = look.flat('CakeDrip', '#e85d8c', rough=0.35)
    for tier, (r, z) in enumerate(((1.47, 1.02), (0.97, 1.88))):
        C(rt, f'Icing{tier}', r, 0.16, (0, 0, z), drip, seg=40, bev=0.04)
        n = 16 if tier == 0 else 11
        for i in range(n):
            a = 2 * m.pi * i / n
            ln = 0.25 + 0.2 * ((i * 7) % 3) / 2
            S(rt, f'Drip{tier}_{i}', 0.09, (r * m.cos(a), r * m.sin(a), z - ln / 2), drip, (1, 1, ln / 0.18), seg=10)
    rnd = random.Random(13)
    cols = ['#ff6f9e', '#6fb6ff', '#ffd23a', '#7ee08a', '#c08aff']
    flames = []
    for i in range(candles):
        a = 2 * m.pi * i / candles + 0.2
        rr = 0.7 if i % 2 else 0.55
        if candles > 10 and i < 6:
            rr = 0.7
        x, y = rr * m.cos(a), rr * m.sin(a)
        C(rt, f'Candle{i}', 0.055, 0.55, (x, y, 2.25), look.flat(f'Candle_{i % 5}', cols[i % 5], rough=0.5), seg=10)
        C(rt, f'Wick{i}', 0.012, 0.08, (x, y, 2.56), mat('black'), seg=6)
        if lit:
            f = S(rt, f'Flame{i}', 0.06, (x, y, 2.68), mat('flame'), (1, 1, 2.0), seg=10)
            S(rt, f'Core{i}', 0.03, (x, y, 2.64), mat('flame_core'), (1, 1, 1.6), seg=8)
            flames.append(f.name)
    rt['flames'] = ','.join(flames)
    if lit:
        L = look.point(f'{name}.Glow', (0, 0, 0), 420.0, '#ffb35a', 0.6)
        L.parent = rt
        L.location = (0, 0, 3.0)
        rt['light'] = L.name
    return rt


def balloon(name, loc, col, parent=None, h=3.0):
    rt = root(name, loc, 0, parent)
    S(rt, 'Ball', 0.7, (0, 0, h), look.flat(f'Balloon_{col}', col, rough=0.25, spec=0.6), (1, 1, 1.2))
    C(rt, 'String', 0.015, h - 0.8, (0, 0, (h - 0.8) / 2), look.flat('String', '#e9e6df'), seg=6)
    return rt


def banner(name, loc, rot=0, body='HAPPY BIRTHDAY', parent=None, span=9.0):
    """Pennant garland with letters."""
    rt = root(name, loc, rot, parent)
    cols = ['#ff6f9e', '#6fb6ff', '#ffd23a', '#7ee08a', '#c08aff']
    letters = [c for c in body]
    n = len(letters)
    C(rt, 'Cord', 0.02, span, (0, 0, 0), look.flat('String', '#e9e6df'), rot=(0, 90, 0), seg=6)
    lm = look.flat('BannerLetter', '#ffffff', rough=0.6)
    for i, ch in enumerate(letters):
        if ch == ' ':
            continue
        x = -span / 2 + span * (i + 0.5) / n
        sag = -0.35 * (1 - ((x / (span / 2)) ** 2))
        R(rt, f'Flag{i}', (span / n * 0.86, 0.04, 0.95), (x, 0, sag - 0.5), (0, 0, 0), look.flat(f'Flag_{i % 5}', cols[i % 5], rough=0.8), 0.02)
        text(rt, f'Ch{i}', ch, 0.55, (x, -0.04, sag - 0.48), lm, kind='black', extrude=0.005)
    return rt


def fireplace(name, loc, rot=0, parent=None, lit=True):
    """Stone fireplace with a wooden mantel, logs, flames, two stockings. rt['light'] flickers in the shots."""
    rt = root(name, loc, rot, parent)
    st = mat('stone')
    P(rt, 'Left', (1.6, 2.0, 5.2), (-2.7, 0, 2.6), st, 0.06)
    P(rt, 'Right', (1.6, 2.0, 5.2), (2.7, 0, 2.6), st, 0.06)
    P(rt, 'Top', (7.0, 2.0, 1.6), (0, 0, 4.4), st, 0.06)
    P(rt, 'Hearth', (8.0, 3.2, 0.5), (0, -0.4, 0.25), st, 0.06)
    P(rt, 'Inside', (3.9, 0.3, 3.7), (0, 0.85, 2.3), mat('soot'), 0.02)
    P(rt, 'InL', (0.2, 1.8, 3.7), (-1.9, 0, 2.3), mat('soot'), 0.0)
    P(rt, 'InR', (0.2, 1.8, 3.7), (1.9, 0, 2.3), mat('soot'), 0.0)
    P(rt, 'InTop', (3.9, 1.8, 0.2), (0, 0, 4.1), mat('soot'), 0.0)
    P(rt, 'Mantel', (8.2, 2.6, 0.45), (0, -0.2, 5.45), mat('wood_dark'), 0.08)
    P(rt, 'Chimney', (5.6, 1.8, 6.0), (0, 0.1, 8.6), st, 0.05)
    logm = look.zones('Log', '#5a3a26', pattern=('noise', dict(c1='#3a2416', scale=4, lo=0.3, hi=0.7)))
    for i, (x, yy, a) in enumerate(((-0.6, 0.1, 12), (0.6, 0.0, -10), (0.0, 0.3, 90))):
        C(rt, f'Log{i}', 0.28, 2.6, (x * 0.6, yy, 0.82 + (0.35 if i == 2 else 0)), logm, rot=(90, 0, a) if i < 2 else (0, 90, 0), seg=12)
    names = []
    if lit:
        for i, (x, h, s) in enumerate(((-0.7, 1.3, 0.38), (0.0, 1.9, 0.5), (0.65, 1.4, 0.4), (-0.25, 1.0, 0.3), (0.35, 1.1, 0.3))):
            f = S(rt, f'Flame{i}', s, (x, -0.1, 1.15 + h / 2), mat('flame'), (1, 0.6, h / s / 2), seg=14)
            S(rt, f'Core{i}', s * 0.5, (x, -0.2, 1.0 + h * 0.35), mat('flame_core'), (1, 0.6, h / s / 2.4), seg=12)
            names.append(f.name)
    rt['flames'] = ','.join(names)
    if lit:
        L = look.point(f'{name}.Fire', (0, 0, 0), 4500.0, '#ff8a32', 0.9)
        L.parent = rt
        L.location = (0, -1.6, 1.8)
        rt['light'] = L.name
    for i, (x, c) in enumerate(((-2.2, '#b3262a'), (2.0, '#2f7a4a'))):
        sm = look.zones(f'Stocking{i}', c, [('Z', 0.78, 1.01, '#f2efe8')], space='Generated', rough=0.9)
        P(rt, f'Stock{i}', (0.7, 0.3, 1.5), (x, -1.4, 4.55), sm, 0.12)
        P(rt, f'Toe{i}', (0.7, 0.3, 0.45), (x - 0.3, -1.4, 4.0), sm, 0.15)
    return rt


def rocking_chair(name, loc, rot=0, col='wood', cushion='#9a3b4a', parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat(col)
    for sx in (-1, 1):                                        # curved runners from short segments
        n = 7
        for i in range(n):
            t = (i - (n - 1) / 2) / ((n - 1) / 2)
            y = t * 1.9
            z = 0.25 + 0.35 * t * t
            ang = m.degrees(m.atan(0.7 * t / 1.9 * 2))
            R(rt, f'Run{sx}{i}', (0.3, 0.7, 0.25), (sx * 1.05, y, z), (ang, 0, 0), wm, 0.03)
        for sy in (-1, 1):
            P(rt, f'Leg{sx}{sy}', (0.3, 0.3, 1.9), (sx * 1.05, sy * 0.9, 1.25), wm, 0.04)
        P(rt, f'Arm{sx}', (0.35, 2.2, 0.25), (sx * 1.1, -0.2, 3.2), wm, 0.05)
        P(rt, f'ArmPost{sx}', (0.25, 0.25, 1.0), (sx * 1.1, -1.05, 2.7), wm, 0.03)
        R(rt, f'BackPost{sx}', (0.3, 0.3, 4.2), (sx * 1.05, 1.15, 4.2), (-10, 0, 0), wm, 0.04)
    P(rt, 'Seat', (2.4, 2.3, 0.3), (0, 0, 2.2), wm, 0.06)
    P(rt, 'Cushion', (2.1, 2.0, 0.35), (0, -0.05, 2.5), look.flat(f'{name}.Cushion', cushion, rough=0.9), 0.15, 3)
    for i in range(4):
        R(rt, f'Slat{i}', (0.32, 0.15, 3.4), (-0.75 + i * 0.5, 1.2, 4.3), (-10, 0, 0), wm, 0.03)
    R(rt, 'TopRail', (2.5, 0.35, 0.5), (0, 1.48, 6.1), (-10, 0, 0), wm, 0.08)
    return rt


def armchair(name, loc, rot=0, col='#6a7a4a', parent=None):
    rt = root(name, loc, rot, parent)
    um = look.zones(f'{name}.Up', col, pattern=('knit', dict(c1='#000000', scale=6)), rough=0.95, spec=0.2)
    P(rt, 'Base', (4.4, 3.8, 1.8), (0, 0, 1.2), um, 0.3, 4)
    P(rt, 'Back', (4.4, 1.0, 3.4), (0, 1.4, 3.6), um, 0.35, 4)
    for sx in (-1, 1):
        P(rt, f'Arm{sx}', (0.9, 3.6, 1.7), (sx * 1.9, 0.1, 2.5), um, 0.35, 4)
    P(rt, 'Cushion', (2.8, 2.8, 0.7), (0, -0.3, 2.4), um, 0.3, 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P(rt, f'Foot{sx}{sy}', (0.35, 0.35, 0.4), (sx * 1.8, sy * 1.5, 0.2), mat('wood_dark'), 0.05)
    return rt


def side_table(name, loc, rot=0, parent=None, cookies=False, round_=True):
    rt = root(name, loc, rot, parent)
    wm = mat('wood_dark')
    if round_:
        C(rt, 'Top', 1.4, 0.2, (0, 0, 3.0), wm, seg=32, bev=0.04)
        C(rt, 'Post', 0.18, 2.8, (0, 0, 1.5), wm, seg=12)
        C(rt, 'Foot', 0.8, 0.15, (0, 0, 0.08), wm, seg=24)
    else:
        P(rt, 'Top', (2.6, 2.6, 0.2), (0, 0, 3.0), wm, 0.04)
        for sx in (-1, 1):
            for sy in (-1, 1):
                P(rt, f'L{sx}{sy}', (0.2, 0.2, 2.9), (sx * 1.1, sy * 1.1, 1.45), wm, 0.03)
    if cookies:
        C(rt, 'Plate', 0.9, 0.06, (0, 0, 3.13), look.flat('CookiePlate', '#eef0f2', rough=0.3), seg=32)
        ck = look.zones('Cookie', '#c98a4a', pattern=('dots', dict(c1='#4a2a18', scale=9, size=0.18)), rough=0.8)
        for i, (x, y, z) in enumerate(((-0.35, -0.2, 0), (0.3, -0.25, 0), (0.0, 0.3, 0), (-0.05, -0.05, 0.12), (0.4, 0.25, 0))):
            C(rt, f'Ck{i}', 0.32, 0.09, (x, y, 3.21 + z), ck, rot=(4 * i, 0, 0), seg=18)
    rt['top'] = 3.1
    return rt


def knitting_basket(name, loc, rot=0, parent=None):
    rt = root(name, loc, rot, parent)
    bm = look.zones('Wicker', '#b98a4a', pattern=('knit', dict(c1='#6a4a22', scale=10)), rough=0.85)
    C(rt, 'Basket', 0.9, 0.9, (0, 0, 0.45), bm, r2=1.05, seg=24, bev=0.05)
    for i, (x, y, c) in enumerate(((-0.35, 0.0, '#b3262a'), (0.35, 0.15, '#3a6db3'), (0.0, -0.35, '#e8c84a'))):
        S(rt, f'Yarn{i}', 0.42, (x, y, 1.05), look.zones(f'Yarn_{c}', c, pattern=('knit', dict(c1='#000000', scale=14)), rough=0.95))
    for i, a in enumerate((-20, 15)):
        R(rt, f'Needle{i}', (0.06, 0.06, 2.0), (0.1 * i, 0, 1.6), (a, 10, 0), look.flat('Needle', '#d8d2c4', metal=0.6, rough=0.3), 0.02)
    return rt


def coat_rack(name, loc, rot=0, parent=None):
    rt = root(name, loc, rot, parent)
    wm = mat('wood_dark')
    C(rt, 'Pole', 0.15, 7.5, (0, 0, 3.75), wm, seg=12)
    C(rt, 'Foot', 0.9, 0.2, (0, 0, 0.1), wm, seg=24)
    for i, (a, c) in enumerate(((20, '#5a2a2a'), (150, '#2a3a5a'), (260, '#c8242b'))):
        if c == '#c8242b':                                     # Dad's old scarf, not the cap (the cap is with the creature)
            c = '#7a6a4a'
        x, y = 0.55 * m.cos(m.radians(a)), 0.55 * m.sin(m.radians(a))
        P(rt, f'Coat{i}', (1.3, 0.9, 3.6), (x, y, 5.0), look.flat(f'Coat_{i}', c, rough=0.9), 0.3, 3)
    return rt


# ---------------------------------------------------------------- outdoors
def lamp_post(name, loc, rot=0, parent=None, energy=900.0, color='#ffc27a', height=11.0):
    """Old street lantern with a real light and a snow cap."""
    rt = root(name, loc, rot, parent)
    pm = look.flat('LampPost', '#1f2226', rough=0.4, metal=0.6)
    C(rt, 'Base', 0.55, 1.0, (0, 0, 0.5), pm, seg=16, bev=0.05)
    C(rt, 'Pole', 0.2, height, (0, 0, height / 2), pm, seg=16)
    C(rt, 'Ring', 0.35, 0.3, (0, 0, height - 0.6), pm, seg=16)
    P(rt, 'Lantern', (1.3, 1.3, 1.6), (0, 0, height + 0.5), look.emit('LanternGlass', '#ffdca0', 5.0), 0.05).visible_shadow = False
    for sx in (-1, 1):
        for sy in (-1, 1):
            P(rt, f'Bar{sx}{sy}', (0.12, 0.12, 1.7), (sx * 0.65, sy * 0.65, height + 0.5), pm, 0.02).visible_shadow = False
    C(rt, 'Hat', 1.15, 0.7, (0, 0, height + 1.65), pm, r2=0.15, seg=4, rot=(0, 0, 45))
    C(rt, 'Snow', 0.95, 0.25, (0, 0, height + 1.9), mat('snow'), r2=0.2, seg=12)
    L = look.point(f'{name}.Light', (0, 0, 0), energy, color, 0.5)
    L.parent = rt
    L.location = (0, 0, height + 0.4)
    rt['light'] = L.name
    return rt


def fence(name, a, b, parent=None, col='#e9e6df', h=3.2, gap=1.1):
    """Picket fence from point a to b (x, y) with snow on the rails."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = b - a
    ang = m.degrees(m.atan2(d.y, d.x))
    rt = root(name, a, ang, parent)
    fm = look.flat(f'Fence_{col}', col, rough=0.6)
    ln = d.length
    n = max(2, int(ln / gap))
    for i in range(n + 1):
        x = ln * i / n
        P(rt, f'P{i}', (0.45, 0.25, h), (x, 0, h / 2), fm, 0.06)
        R(rt, f'Tip{i}', (0.32, 0.25, 0.32), (x, 0, h), (0, 45, 0), fm, 0.03)
        P(rt, f'Sn{i}', (0.5, 0.35, 0.18), (x, 0, h + 0.28), mat('snow'), 0.08)
    for z in (0.9, h - 0.8):
        P(rt, f'Rail{z}', (ln, 0.2, 0.35), (ln / 2, 0.22, z), fm, 0.04)
        P(rt, f'RailSnow{z}', (ln, 0.35, 0.14), (ln / 2, 0.22, z + 0.24), mat('snow'), 0.06)
    return rt


def mailbox(name, loc, rot=0, parent=None, col='#2a3a5a'):
    rt = root(name, loc, rot, parent)
    P(rt, 'Post', (0.35, 0.35, 3.4), (0, 0, 1.7), mat('wood_dark'), 0.04)
    C(rt, 'Box', 0.55, 1.6, (0, 0, 3.75), look.flat(f'{name}.Box', col, rough=0.4, metal=0.4), rot=(90, 0, 0), seg=20)
    P(rt, 'Flag', (0.08, 0.5, 0.35), (0.6, 0.3, 4.0), look.flat('MailFlag', '#c8302b'), 0.02)
    C(rt, 'Snow', 0.5, 0.25, (0, 0, 4.35), mat('snow'), rot=(90, 0, 0), seg=16)
    return rt


def car(name, loc, rot=0, col='#7a2a2a', parent=None):
    rt = root(name, loc, rot, parent)
    bm = look.flat(f'{name}.Paint', col, rough=0.25, spec=0.7)
    P(rt, 'Body', (6.0, 12.0, 2.4), (0, 0, 2.0), bm, 0.4, 4)
    P(rt, 'Cabin', (5.4, 6.4, 2.2), (0, 0.6, 4.1), bm, 0.4, 4)
    gm = mat('glass_dark')
    P(rt, 'Wind', (5.0, 0.2, 1.7), (0, -2.65, 4.1), gm, 0.1)
    P(rt, 'Rear', (5.0, 0.2, 1.7), (0, 3.85, 4.1), gm, 0.1)
    for sx in (-1, 1):
        P(rt, f'Side{sx}', (0.2, 5.6, 1.6), (sx * 2.72, 0.6, 4.15), gm, 0.1)
        for sy in (-1, 1):
            C(rt, f'Wheel{sx}{sy}', 1.05, 0.9, (sx * 2.7, sy * 3.9, 1.05), mat('black'), rot=(0, 90, 0), seg=24, bev=0.1)
            C(rt, f'Hub{sx}{sy}', 0.45, 0.95, (sx * 2.7, sy * 3.9, 1.05), mat('metal'), rot=(0, 90, 0), seg=16)
        P(rt, f'Head{sx}', (1.2, 0.2, 0.6), (sx * 2.0, -6.0, 2.4), look.flat('Headlight', '#f4f1e0', emit='#fff1c8', emit_strength=0.8), 0.1)
        P(rt, f'Tail{sx}', (1.0, 0.2, 0.5), (sx * 2.1, 6.0, 2.5), look.flat('Taillight', '#8a1a1a', emit='#ff2a1a', emit_strength=0.6), 0.1)
    P(rt, 'SnowRoof', (5.0, 5.6, 0.5), (0, 0.6, 5.35), mat('snow'), 0.25, 3)
    P(rt, 'SnowHood', (5.4, 3.0, 0.35), (0, -4.3, 3.35), mat('snow'), 0.18, 3)
    return rt


def snow_pile(name, loc, r=3.0, h=1.4, parent=None, seed=0):
    rnd = random.Random(seed)
    rt = root(name, loc, rnd.uniform(0, 360), parent)
    for i in range(3):
        S(rt, f'P{i}', r * rnd.uniform(0.6, 1.0), (rnd.uniform(-r, r) * 0.5, rnd.uniform(-r, r) * 0.4, 0),
          mat('snow'), (1, rnd.uniform(0.6, 1.0), h / r), seg=20)
    return rt


def snowman(name, loc, rot=0, parent=None):
    rt = root(name, loc, rot, parent)
    sm = mat('snow')
    S(rt, 'B1', 1.5, (0, 0, 1.3), sm, seg=24)
    S(rt, 'B2', 1.05, (0, 0, 3.4), sm, seg=24)
    S(rt, 'B3', 0.75, (0, 0, 4.9), sm, seg=24)
    C(rt, 'Nose', 0.12, 0.7, (0, -0.95, 4.9), look.flat('Carrot', '#e8782a'), rot=(90, 0, 0), r2=0.01, seg=10)
    for sx in (-1, 1):
        S(rt, f'Eye{sx}', 0.09, (sx * 0.25, -0.68, 5.1), mat('black'), seg=8)
    C(rt, 'Hat', 0.55, 0.9, (0, 0, 5.85), mat('black'), seg=20)
    C(rt, 'Brim', 0.8, 0.1, (0, 0, 5.45), mat('black'), seg=20)
    P(rt, 'Scarf', (1.6, 1.6, 0.3), (0, 0, 4.25), look.flat('ScarfBlue', '#3a6db3', rough=0.9), 0.14)
    return rt


# ---------------------------------------------------------------- school
def lockers(name, loc, rot=0, n=8, col='#2f5f9a', parent=None, seed=0, numbers=100):
    """A row of tall lockers along +x, fronts toward -y."""
    rt = root(name, loc, rot, parent)
    body = look.flat(f'{name}.Body', col, rough=0.35, metal=0.5)
    dark = look.flat('LockerVent', '#14181e', rough=0.6)
    w, h = 1.9, 8.2
    P(rt, 'Base', (n * w + 0.2, 1.9, 0.6), (n * w / 2, 0.1, 0.3), look.flat('LockerBase', '#24272c'), 0.03)
    P(rt, 'Top', (n * w + 0.2, 2.0, 0.3), (n * w / 2, 0.1, h + 0.75), body, 0.03)
    rnd = random.Random(seed)
    for i in range(n):
        x = w * (i + 0.5)
        P(rt, f'D{i}', (w - 0.12, 0.18, h - 0.3), (x, -0.85, 0.6 + (h - 0.3) / 2 + 0.1), body, 0.05)
        for j in range(4):
            P(rt, f'V{i}{j}', (w * 0.6, 0.04, 0.09), (x, -0.95, h - 0.4 - j * 0.3), dark, 0.01, 1)
        P(rt, f'H{i}', (0.18, 0.12, 0.9), (x + w * 0.32, -0.98, 4.6), mat('metal'), 0.03)
        P(rt, f'N{i}', (0.6, 0.04, 0.3), (x, -0.96, h - 1.6), mat('metal'), 0.02)
        if rnd.random() < 0.25:                                # a sticker
            P(rt, f'St{i}', (0.5, 0.04, 0.5), (x - 0.2, -0.96, 3.5 + rnd.random()), look.flat(f'Sticker{i % 3}', ['#ffd23a', '#ff6f9e', '#7ee08a'][i % 3]), 0.05)
    P(rt, 'Body', (n * w, 1.7, h), (n * w / 2, 0.1, 0.6 + h / 2), body, 0.02)
    rt['width'] = n * w
    return rt


def bulletin(name, loc, rot=0, w=7.0, h=4.0, parent=None, seed=2):
    rt = root(name, loc, rot, parent)
    P(rt, 'Frame', (w, 0.2, h), (0, 0, 0), mat('wood'), 0.04)
    P(rt, 'Cork', (w - 0.4, 0.1, h - 0.4), (0, -0.12, 0), look.zones('Cork', '#b88a58', pattern=('noise', dict(c1='#9a6e42', scale=12)), rough=0.9), 0.02)
    rnd = random.Random(seed)
    cols = ['#f1ece0', '#ffe48a', '#a8d8ff', '#ffb3c8', '#c8f0b0']
    for i in range(7):
        pw, ph = rnd.uniform(0.9, 1.6), rnd.uniform(1.0, 1.6)
        R(rt, f'Paper{i}', (pw, 0.03, ph), (rnd.uniform(-w / 2 + 1, w / 2 - 1), -0.2, rnd.uniform(-h / 2 + 0.9, h / 2 - 0.9)),
          (0, rnd.uniform(-8, 8), 0), look.flat(f'Note{i % 5}', cols[i % 5], rough=0.85), 0.0)
    return rt


# ---------------------------------------------------------------- bathroom
def sink(name, loc, rot=0, parent=None):
    rt = root(name, loc, rot, parent)
    por = look.flat('Porcelain', '#f2f3f4', rough=0.15, spec=0.6)
    P(rt, 'Cabinet', (4.0, 2.2, 3.0), (0, 0, 1.5), look.flat('VanityWood', '#e4ddd0', rough=0.5), 0.06)
    P(rt, 'Top', (4.3, 2.5, 0.3), (0, -0.05, 3.15), look.flat('Counter', '#cfd2d6', rough=0.25), 0.04)
    C(rt, 'Basin', 0.85, 0.32, (0, -0.15, 3.25), por, seg=28, bev=0.05)
    C(rt, 'Hole', 0.65, 0.05, (0, -0.15, 3.42), look.flat('BasinIn', '#d9dcdf', rough=0.1), seg=28)
    C(rt, 'Tap', 0.1, 0.7, (0, 0.75, 3.6), mat('metal'), seg=12)
    R(rt, 'Spout', (0.16, 0.6, 0.16), (0, 0.5, 3.95), (0, 0, 0), mat('metal'), 0.05)
    for i, (x, c) in enumerate(((-1.5, '#e9e6df'), (1.4, '#6fb6ff'))):
        C(rt, f'Bottle{i}', 0.18, 0.6, (x, 0.6, 3.6), look.flat(f'Bottle{i}', c, rough=0.3), seg=12)
    C(rt, 'Foam', 0.22, 0.75, (1.0, 0.7, 3.68), look.flat('FoamCan', '#3a8ad8', rough=0.3, metal=0.4), seg=16)
    return rt


def mirror_frame(name, loc, rot=0, w=3.4, h=4.4, parent=None, empty=True, col='#b88a3e'):
    """The neighbour's mirror: just the frame, no glass (the wall shows through)."""
    rt = root(name, loc, rot, parent)
    fm = look.flat(f'{name}.Frame', col, rough=0.35, metal=0.8)
    t = 0.35
    P(rt, 'T', (w, 0.25, t), (0, 0, h / 2 - t / 2), fm, 0.06)
    P(rt, 'B', (w, 0.25, t), (0, 0, -h / 2 + t / 2), fm, 0.06)
    P(rt, 'L', (t, 0.25, h), (-w / 2 + t / 2, 0, 0), fm, 0.06)
    P(rt, 'R', (t, 0.25, h), (w / 2 - t / 2, 0, 0), fm, 0.06)
    if not empty:
        P(rt, 'Glass', (w - 2 * t, 0.05, h - 2 * t), (0, 0.02, 0), look.flat('Mirror', '#c8d0d8', rough=0.02, metal=1.0), 0.0)
    return rt


def covered_frame(name, loc, rot=0, w=2.6, h=3.4, parent=None, col='#e6e1d6'):
    """A mirror hidden under a sheet: a soft draped cloth over a frame, its hem a bit longer at the bottom."""
    rt = root(name, loc, rot, parent)
    cm = look.flat(f'Sheet_{col}', col, rough=0.95, spec=0.15)
    P(rt, 'Frame', (w, 0.25, h), (0, 0.05, 0), look.flat('HiddenFrame', '#5a4a3a'), 0.04)
    # the sheet: a grid laid over the frame, flat on top, falling into soft folds that grow toward the hem,
    # the hem hanging past the frame and swinging back toward the wall
    rnd = random.Random(sum(map(ord, name)))
    nx, nz = 32, 30
    W, H = w + 0.6, h + 1.0
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    k = rnd.choice((3.0, 3.5, 4.0))
    bm = bmesh.new()
    vs = []
    for j in range(nz + 1):
        t = j / nz                                            # 0 top .. 1 hem
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * W
            z = h / 2 + 0.2 - t * H
            front = -0.24
            side = (abs(x) - w / 2) / 0.3                     # 0 at the frame edge .. 1 at the sheet edge
            y = front if side <= 0 else front * max(0.0, 1 - side)            # wraps back to the wall at the sides
            if z < -h / 2:                                    # below the frame it hangs closer to the wall
                y = y * 0.55 + front * 0.0
            amp = 0.025 + 0.06 * t
            y -= amp * (0.5 + 0.5 * m.sin(u * 6.283 * k + ph[0] + 0.8 * t))
            z += 0.06 * t * m.sin(u * 9.0 + ph[2])            # slightly uneven hem
            row.append(bm.verts.new((x, y - 0.03, z)))
        vs.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    o = r6.mesh_obj(f'{name}.Sheet', bm, cm)
    r6.link(o, rt)
    sol = o.modifiers.new('Thick', 'SOLIDIFY')
    sol.thickness = 0.05
    o.modifiers.new('Smooth', 'SUBSURF').levels = 1
    return rt


def toilet(name, loc, rot=0, parent=None):
    rt = root(name, loc, rot, parent)
    por = look.flat('Porcelain', '#f2f3f4', rough=0.15, spec=0.6)
    P(rt, 'Tank', (2.6, 1.0, 2.2), (0, 0.9, 3.0), por, 0.2, 3)
    C(rt, 'Bowl', 0.95, 1.6, (0, -0.4, 0.8), por, r2=1.15, seg=28, bev=0.06)
    S(rt, 'Seat', 1.15, (0, -0.4, 1.65), por, (0.95, 1.2, 0.12), seg=28)
    return rt


def bathtub(name, loc, rot=0, parent=None, curtain='#9ec7d8'):
    rt = root(name, loc, rot, parent)
    por = look.flat('Porcelain', '#f2f3f4', rough=0.15, spec=0.6)
    P(rt, 'Tub', (4.0, 9.0, 2.6), (0, 0, 1.3), por, 0.35, 4)
    P(rt, 'Water', (3.2, 8.2, 0.2), (0, 0, 2.45), look.flat('TubIn', '#dfe3e6', rough=0.1), 0.15, 3)
    C(rt, 'Rod', 0.07, 9.2, (-2.0, 0, 9.0), mat('metal'), rot=(90, 0, 0), seg=10)
    cm = look.zones(f'{name}.Curtain', curtain, pattern=('knit', dict(c1='#d8eef6', scale=4)), rough=0.8)
    for i in range(6):
        P(rt, f'C{i}', (0.35, 1.5, 6.0), (-2.0 + (0.12 if i % 2 else -0.12), -3.6 + i * 1.3, 5.9), cm, 0.12, 2)
    return rt


def towel(name, loc, rot=0, col='#d8a0b0', parent=None):
    rt = root(name, loc, rot, parent)
    C(rt, 'Bar', 0.07, 2.6, (0, 0, 0), mat('metal'), rot=(0, 90, 0), seg=10)
    P(rt, 'Towel', (2.0, 0.3, 2.6), (0, -0.1, -1.2), look.zones(f'Towel_{col}', col, [('Z', 0.08, 0.16, '#ffffff')], space='Generated', rough=0.95), 0.12, 3)
    return rt
