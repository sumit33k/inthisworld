"""cast.py - the people of "Every Shadow", built from r6.py. Every function returns an R6 you can pose and give faces.
Luna's yellow raincoat is the only strong yellow in the film: nobody else wears it."""
import math as m

import bpy

from . import look, r6

RAINCOAT, RAINCOAT_DARK = '#ffd21f', '#e5a800'
SKIN = dict(nova='#e9bd94', finn='#ead9cf', theo='#8f5d3f', mom='#e2b48c', teacher='#d9a57c', plumber='#e8b594')
BLACK_HAIR = '#1b181d'


# ---------------------------------------------------------------- hair and clothes of this film
def hair_pixie(mat, head, name):
    """Nova: short black hair that ends above the ears, a swept fringe."""
    p = r6.hair_shell(name, mat, head, low=0.84, back_low=0.34)
    p.append(r6.hair_curtain(mat, head, name + '.Sides', low=0.44, high=1.0, front=-0.3, thick=0.16))
    for i, (x, rz) in enumerate(((-0.34, 16), (0.04, 8), (0.38, -20))):
        p.append(r6.rbox(f'{name}.Fringe{i}', (0.46, 0.22, 0.34), (x, -0.59, 1.0), (14, 14, rz), mat, 0.1, 3, head))
    return p


def braids(mat, head, name, swing=12.0, length=5, tie='#ff7aa8', front=-0.3):
    """Two long braids. swing = degrees outward (12 = hanging, 50+ = flying). Returns the two pivots to animate."""
    tm = look.flat(name + '.Tie', tie)
    out = []
    for s in (-1, 1):
        rt = bpy.data.objects.new(f'{name}.Braid{s}', None)
        r6.link(rt, head)
        rt.location = (s * 0.62, front, 0.62)
        rt.rotation_euler = (m.radians(-24 if swing < 30 else -6), m.radians(-s * swing), 0)
        r6.torus(f'{name}.Band{s}', 0.17, 0.06, (0, 0, -0.08), tm, parent=rt)
        for i in range(length):
            w = 0.46 - 0.03 * i
            r6.rbox(f'{name}.B{s}{i}', (w, 0.36, 0.4), (0.05 * (-1) ** i, 0, -0.3 - i * 0.34), (0, 16 * (-1) ** i, 0), mat, 0.13, 3, rt)
        z = -0.3 - length * 0.34
        r6.torus(f'{name}.Tie{s}', 0.14, 0.06, (0, 0, z + 0.08), tm, parent=rt)
        r6.cyl(f'{name}.End{s}', 0.1, 0.36, (0, 0, z - 0.14), mat, 10, r2=0.17, bev=0.03, parent=rt)
        out.append(rt)
    return out


def hair_luna(mat, head, name, swing=12.0):
    p = r6.hair_shell(name, mat, head, low=0.86, back_low=0.2)
    p.append(r6.hair_curtain(mat, head, name + '.Sides', low=0.5, high=1.0, front=-0.3, thick=0.13))
    p.append(r6.rbox(f'{name}.Fringe', (1.1, 0.22, 0.3), (0, -0.6, 1.02), (12, 0, 0), mat, 0.1, 3, head))
    return p, braids(mat, head, name, swing)


def hair_bowl(mat, head, name):
    """Finn: a 1990s bowl cut."""
    p = r6.hair_shell(name, mat, head, low=0.8, back_low=0.42, r=r6.HEAD_R + 0.09)
    p.append(r6.hair_curtain(mat, head, name + '.Bowl', low=0.62, high=1.02, front=-0.5, thick=0.2))
    p.append(r6.rbox(f'{name}.Fringe', (1.06, 0.24, 0.36), (0, -0.62, 0.99), (8, 0, 0), mat, 0.08, 3, head))
    return p


def hair_curly(mat, head, name):
    p = r6.hair_shell(name, mat, head, low=0.92, back_low=0.42)
    for i in range(24):
        a = 2.4 * i
        k = (i + 0.5) / 24
        r = 0.66 * m.sqrt(k)
        y = r * m.sin(a)
        p.append(r6.ball(f'{name}.Curl{i}', 0.25, (r * m.cos(a), y, 1.42 - 0.34 * k), mat, parent=head, seg=12))
    return p


def raincoat(c, up=False):
    """Luna's raincoat over whatever the character wears: coat with a skirt, sleeves, hood, buttons, yellow boots."""
    n = c.name
    coat = look.zones(n + '.Coat', RAINCOAT, [('X', -0.06, 0.06, RAINCOAT_DARK)], rough=0.24, spec=0.6)
    plain = look.flat('Raincoat', RAINCOAT, rough=0.24, spec=0.6)
    dark = look.flat('RaincoatDark', RAINCOAT_DARK, rough=0.3, spec=0.5)
    r6.rbox(n + '.CoatBody', (2.1, 1.1, 1.98), (0, 0, 1.0), mat=coat, bev=0.12, seg=4, parent=c.torso)
    r6.rbox(n + '.CoatSkirt', (2.28, 1.26, 0.95), (0, 0, -0.32), mat=coat, bev=0.12, seg=4, parent=c.torso)
    for arm, s in ((c.arm_r, -1), (c.arm_l, 1)):
        r6.rbox(f'{n}.Sleeve{s}', (1.09, 1.09, 1.72), (s * 0.5, 0, -0.33), mat=plain, bev=0.12, seg=4, parent=arm)
        r6.rbox(f'{n}.Cuff{s}', (1.13, 1.13, 0.2), (s * 0.5, 0, -1.12), mat=dark, bev=0.05, seg=2, parent=arm)
    for i in range(4):
        r6.cyl(f'{n}.CoatBtn{i}', 0.085, 0.06, (0.22, -0.57, 1.62 - i * 0.45), look.flat('CoatBtn', '#3a3f55', rough=0.4), 14, rot=(90, 0, 0), parent=c.torso)
    for s in (-1, 1):
        r6.rbox(f'{n}.CoatPocket{s}', (0.62, 0.08, 0.5), (s * 0.62, -0.64, -0.2), mat=dark, bev=0.03, seg=2, parent=c.torso)
    r6.rbox(n + '.CoatHood', (1.7, 0.6, 0.62), (0, 0.6, 1.98), (-18, 0, 0), plain, 0.24, 4, c.torso)
    for leg, s in ((c.leg_r, -1), (c.leg_l, 1)):
        r6.rbox(f'{n}.Boot{s}', (1.07, 1.07, 0.85), (0, 0, -1.56), mat=dark, bev=0.1, seg=3, parent=leg)
    return c


# ---------------------------------------------------------------- people
def nova(loc=(0, 0, 0), facing=0.0, scale=0.92, name='Nova', coat=False, atlas='nova', outfit='pajamas', color='#dd6f5e'):
    """outfit 'pajamas' (birthday night, the chase) or 'day' (hoodie in `color`, jeans)."""
    skin = SKIN['nova']
    if outfit == 'day':
        t, arms, legs = r6.shirt_mats(name, 'hoodie', color, color, pants='#46618f', shoes='#f1efe8', skin=skin)
    else:
        t, arms, legs = r6.shirt_mats(name, 'pajamas', '#8d7ae0', '#e9e2ff', skin=skin)
    c = r6.R6(name, skin, atlas, t, arms, legs, scale, loc, facing)
    hair_pixie(look.flat(name + '.Hair', BLACK_HAIR, rough=0.5), c.head, name + '.Hair')
    if coat:
        raincoat(c)
    return c


def little_nova(loc=(0, 0, 0), facing=0.0, scale=0.74, name='LittleNova'):
    return nova(loc, facing, scale, name, atlas='little_nova')


def luna(loc=(0, 0, 0), facing=0.0, scale=0.94, name='Luna', coat=True, swing=12.0):
    skin = SKIN['nova']
    t, arms, legs = r6.shirt_mats(name, 'tee', '#f3f0ea', pants='#4a6fa5', shoes='#e9e6df', skin=skin)
    c = r6.R6(name, skin, 'luna', t, arms, legs, scale, loc, facing)
    _, c.braids = hair_luna(look.flat(name + '.Hair', BLACK_HAIR, rough=0.5), c.head, name + '.Hair', swing)
    if coat:
        raincoat(c)
    return c


def finn(loc=(0, 0, 0), facing=0.0, scale=0.93, name='Finn'):
    """Missing since 1996: a colour-block windbreaker, light jeans, a bowl cut, very pale."""
    skin = SKIN['finn']
    hand = ('Z', -1.6, -1.18, skin)
    torso = look.zones(name + '.Shirt', '#2f8f95', [('Z', 0.85, 1.2, '#ece7dd'), ('Z', 0.0, 0.85, '#6b4a94'), ('X', -0.04, 0.04, '#d8d4ca')], rough=0.45)
    arm = look.zones(name + '.Sleeve', '#2f8f95', [('Z', -0.55, -0.25, '#ece7dd'), ('Z', -1.18, -0.55, '#6b4a94'), hand], rough=0.45)
    leg = look.zones(name + '.Pants', '#93aecb', [('Z', -2.1, -1.62, '#e6e2da')], pattern=('noise', dict(c1='#b4c8dc', scale=2.5)), rough=0.85)
    c = r6.R6(name, skin, 'finn', torso, (arm, arm), (leg, leg), scale, loc, facing)
    r6.collar(c, '#2f8f95')
    hair_bowl(look.flat(name + '.Hair', '#b98d50', rough=0.65), c.head, name + '.Hair')
    return c


def theo(loc=(0, 0, 0), facing=0.0, scale=0.96, name='Theo'):
    skin = SKIN['theo']
    t, arms, legs = r6.shirt_mats(name, 'hoodie', '#2f8a5b', '#236b46', pants='#4b4f5e', shoes='#f1efe8', skin=skin)
    c = r6.R6(name, skin, 'theo', t, arms, legs, scale, loc, facing)
    r6.hood(c, '#2f8a5b')
    hair_curly(look.flat(name + '.Hair', '#1c1210', rough=0.85), c.head, name + '.Hair')
    return c


def mom(loc=(0, 0, 0), facing=0.0, scale=1.06, name='Mom'):
    skin = SKIN['mom']
    t, arms, legs = r6.shirt_mats(name, 'cardigan', '#6f86a8', '#8ba0c0', pants='#33374a', shoes='#22222a', skin=skin, inner='#e9e4d8')
    c = r6.R6(name, skin, 'mom', t, arms, legs, scale, loc, facing)
    r6.buttons(c, '#e9e4d8')
    r6.hair_ponytail(look.flat(name + '.Hair', BLACK_HAIR, rough=0.55), c.head, name + '.Hair', tie='#6f86a8')
    return c


def teacher(loc=(0, 0, 0), facing=0.0, scale=1.06, name='Teacher'):
    skin = SKIN['teacher']
    t, arms, legs = r6.shirt_mats(name, 'jacket', '#7c5a3c', '#efe9dc', pants='#4d463f', shoes='#2a211b', skin=skin)
    c = r6.R6(name, skin, 'teacher', t, arms, legs, scale, loc, facing)
    r6.rbox(name + '.Front', (0.62, 0.05, 1.1), (0, -0.5, 1.42), mat=look.flat(name + '.ShirtFront', '#efe9dc', rough=0.8), bev=0.02, parent=c.torso)
    bow = look.flat(name + '.Bow', '#2f6f73', rough=0.7)
    for s in (-1, 1):
        r6.rbox(f'{name}.Bow{s}', (0.32, 0.12, 0.26), (s * 0.18, -0.58, 1.82), (0, s * 12, 0), bow, 0.05, 2, c.torso)
        r6.rbox(f'{name}.Lapel{s}', (0.26, 0.08, 1.15), (s * 0.4, -0.52, 1.38), (0, s * 10, 0), look.flat(name + '.Lapel', '#5f432b', rough=0.7), 0.03, 2, c.torso)
    r6.hair_short(look.flat(name + '.Hair', '#8d857e', rough=0.75), c.head, name + '.Hair')
    r6.glasses(c.head, name + '.Glasses')
    return c


def plumber(loc=(0, 0, 0), facing=0.0, scale=1.42, name='Plumber'):
    """A giant: bald, a big ginger beard, grey work coverall, tool belt with a wrench."""
    skin = SKIN['plumber']
    hand = ('Z', -1.6, -1.18, skin)
    torso = look.zones(name + '.Shirt', '#66707c', [('X', -0.05, 0.05, '#c8ccd2'), ('Z', 1.0, 1.14, '#e0762c')], rough=0.8)
    arm = look.zones(name + '.Sleeve', '#66707c', [('Z', -0.32, -0.16, '#e0762c'), hand], rough=0.8)
    leg = look.zones(name + '.Pants', '#66707c', [('Z', -2.1, -1.5, '#3b2a20')], rough=0.8)
    c = r6.R6(name, skin, 'plumber', torso, (arm, arm), (leg, leg), scale, loc, facing)
    hair = look.flat(name + '.Beard', '#a84a20', rough=0.85)
    r6.rbox(name + '.Beard', (1.12, 0.42, 0.52), (0, -0.46, 0.05), (-8, 0, 0), hair, 0.16, 4, c.head)
    for s in (-1, 1):
        r6.rbox(f'{name}.Burn{s}', (0.16, 0.46, 0.62), (s * 0.6, -0.16, 0.34), (0, 0, 0), hair, 0.07, 3, c.head)
    belt = look.flat(name + '.Belt', '#4a2f1d', rough=0.7)
    r6.rbox(name + '.ToolBelt', (2.14, 1.14, 0.3), (0, 0, 0.14), mat=belt, bev=0.05, parent=c.torso)
    r6.rbox(name + '.Pouch', (0.6, 0.28, 0.6), (-0.66, -0.62, -0.02), mat=belt, bev=0.08, parent=c.torso)
    st = look.flat(name + '.Steel', '#b8bec6', rough=0.3, metal=0.9)
    r6.rbox(name + '.Wrench', (0.14, 0.1, 0.8), (0.72, -0.64, 0.06), (0, 12, 0), st, 0.03, parent=c.torso)
    r6.rbox(name + '.WrenchHead', (0.38, 0.12, 0.26), (0.81, -0.64, 0.46), (0, 12, 0), st, 0.05, parent=c.torso)
    return c


PEOPLE = dict(nova=nova, little_nova=little_nova, luna=luna, finn=finn, theo=theo, mom=mom, teacher=teacher, plumber=plumber)
