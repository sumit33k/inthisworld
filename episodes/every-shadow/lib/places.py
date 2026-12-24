"""places.py - the locations of "Every Shadow", from the skill's building blocks (sets.py, props.py), without snow:
  street()     the rainy street at night, Finn's lit doorway at its end      driveway()   the plumber's garage, evening
  finn()       Finn's doorway close                                          square()     the rule stone
  bedroom()    the sisters' room                                             posters()    the wall of the missing
  kitchen()    birthday night and the last morning                           classroom()
  hall()       stairs, front door, the raincoat on its hook
Every builder returns a Set (marks, light groups, parts). Rooms: the camera looks toward +y. Units: studs."""
import math as m
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import cast, look, props, r6, shadows
from .props import mat
from .sets import B, Set, ceiling_lamp, door, gable_roof, house_shell, pendant, room, stairs, stars, tree, wall, wall_lantern, window


# ---------------------------------------------------------------- shared
def planks(name='FloorPlanks', c1='#9d6c45', c2='#8e603c', mortar='#5a3a24'):
    return look.zones(name, c1, pattern=('brick', dict(c1=c1, c2=c2, mortar=mortar, w=7.0, h=0.75, gap=0.02, plane='xy', grain=0.18, grain_scale=1.5)), rough=0.45)


def desnow():
    """The skill's town is a winter town: take the snow off."""
    for o in list(bpy.data.objects):
        if 'Snow' in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
    snow = bpy.data.materials.get('Snow')
    ridge = look.flat('RidgeTile', '#2c3038', rough=0.7)
    leaf = look.flat('PineTip', '#2c5242', rough=0.85)
    if snow:
        for me in bpy.data.meshes:
            for i, mt in enumerate(me.materials):
                if mt == snow:
                    me.materials[i] = leaf if me.name.startswith('Pine') else ridge


def rain(name, center, size, n=1400, seed=3, slant=0.12, length=(0.7, 1.5), w=0.009):
    """Falling rain as one mesh of thin streaks; the shots move it down and loop it."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for _ in range(n):
        p = Vector([rnd.uniform(-0.5, 0.5) * s for s in size])
        ln = rnd.uniform(*length)
        d = Vector((slant * ln, 0, ln))
        for q in (Vector((w, 0, 0)), Vector((0, w, 0))):
            bm.faces.new([bm.verts.new(p + v) for v in (-q, q, q + d, d - q)])
    o = r6.mesh_obj(name, bm, look.flat('Rain', '#c6d6f2', rough=0.3, emit='#b9cdf5', emit_strength=0.55), smooth=False)
    o.visible_shadow = False
    r6.link(o)
    o.location = center
    return o


def wet(name='WetRoad', c='#262a33', c1='#1b1e26', rough=0.13):
    return look.zones(name, c, pattern=('noise', dict(c1=c1, scale=0.35)), rough=rough, spec=0.7)


def hung_raincoat(name, loc, rot=0):
    """Luna's coat on a hook."""
    rt = props.root(name, loc, rot)
    y, d = look.flat('Raincoat', cast.RAINCOAT, rough=0.24, spec=0.6), look.flat('RaincoatDark', cast.RAINCOAT_DARK, rough=0.3, spec=0.5)
    props.C(rt, 'Hook', 0.07, 0.6, (0, -0.2, 0.1), mat('brass'), rot=(70, 0, 0), seg=10)
    props.R(rt, 'Hood', (1.1, 0.55, 0.9), (0, -0.4, -0.35), (0, 0, 0), y, 0.26)
    props.R(rt, 'Body', (1.8, 0.62, 2.2), (0, -0.42, -1.8), (0, 0, 0), y, 0.2)
    props.R(rt, 'Skirt', (2.05, 0.72, 1.0), (0, -0.42, -3.1), (0, 0, 0), y, 0.16)
    props.R(rt, 'Line', (0.1, 0.05, 2.8), (0, -0.79, -2.2), (0, 0, 0), d, 0.01)
    for s in (-1, 1):
        props.R(rt, f'Arm{s}', (0.62, 0.55, 2.3), (s * 1.12, -0.42, -2.0), (0, -s * 9, 0), y, 0.18)
        props.R(rt, f'Cuff{s}', (0.68, 0.6, 0.2), (s * 1.3, -0.42, -3.05), (0, -s * 9, 0), d, 0.05)
        props.R(rt, f'Pocket{s}', (0.55, 0.06, 0.45), (s * 0.55, -0.8, -2.95), (0, 0, 0), d, 0.02)
    for i in range(4):
        props.C(rt, f'Btn{i}', 0.08, 0.05, (0.2, -0.78, -1.1 - i * 0.5), look.flat('CoatBtn', '#3a3f55', rough=0.4), rot=(90, 0, 0), seg=14)
    return rt


def puddle(name, loc, r=1.2, sx=1.4):
    o = r6.cyl(name, r, 0.02, (loc[0], loc[1], loc[2] + 0.012), look.flat('Puddle', '#4a5668', rough=0.04, spec=0.9), 40)
    o.scale = (sx, 0.8, 1)
    return o


def birthday_cake(loc, scale=0.8, lit=True):
    return props.cake('Cake', loc, 0, candles=12, scale=scale, lit=lit)


# ---------------------------------------------------------------- the sisters' bedroom
def bedroom():
    """x -12..7, y 0..13. Nova's bed under the window, Luna's made-up bed beside it (left). The bare wall on the right
    is where the shadow stands up."""
    S = Set('bedroom')
    wm = look.zones('BedWall', '#c4b8a6', [('Z', -99, 3.2, '#e9e4dc')], rough=0.8)
    win = (-4.6, -0.6, 5.2, 9.0)
    room('Bed', -12, 7, 0, 13, 0, 10.5, wm, planks(), look.flat('Ceiling', '#e8e4dc', rough=0.8), holes={'back': [win]})
    B('Bed.Rail', -12, 7, 12.85, 13.0, 3.1, 3.35, look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45), 0.03)
    window('Bed.Win', 'x', -2.6, 13.15, 5.2, 4.0, 3.8, 0.3, -1, frost=0.25, curtains='#b9605a', mull=(1, 1))
    b = props.bed('NovaBed', (-2.6, 8.4, 0), 0, w=5.0, l=8.4, frame='white_paint', blanket='#e07f74', blanket2='#ffe3d6', pillow='#f4f1fa')
    S.mark('nova_bed', (-2.6, 8.9, b['top']), 0)
    props.bed('LunaBed', (-9.2, 8.4, 0), 0, w=5.0, l=8.4, frame='white_paint', blanket='#e3b93a', blanket2='#fff3c4', pillow='#fff8e4')
    props.nightstand('Night', (1.1, 11.8, 0), 0, 'white_paint', w=1.9)
    ml = props.lamp('MoonLamp', (1.1, 11.8, 2.6), 0, shade='#ffe0b0', energy=260, height=0.9)
    S.light('lamp', ml['light'])
    props.rug('BedRug', (1.6, 6.0, 0), 5.0, 5.0, '#e9d3b0', '#ffffff', round_=True)
    for i, (x, z, c) in enumerate(((-5.9, 7.3, '#c8a07a'), (0.5, 7.2, '#9ab0c8'))):
        props.photo(f'BedPic{i}', (x, 12.95, z), 0, 1.3, 1.6, standing=False, frame='#ece9e2', tint=c)
    for i in range(14):                                                 # fairy lights over the bed
        x = -6.6 + i * 0.95
        r6.ball(f'Fairy{i}', 0.09, (x, 12.8, 9.75 - 0.35 * abs(m.sin(i * 0.78))), look.emit('Fairy', '#ffd9a0', 5.0), seg=8)
    S.mark('shadow_wall', (4.3, 13.0, 0), 0)
    S.light('moon', look.area('BedMoon', (5.5, 0.6, 9.5), (3.6, 13, 3.2), 1500, 2.4, '#b4c4ff'))
    S.light('fill', look.area('BedFill', (-3, 0.8, 9.6), (-2, 9, 2), 420, 6.0, '#a3aee0'))
    S.light('window', look.area('BedWin', (-2.6, 16, 9), (-2.6, 8, 2), 900, 4.0, '#8fa8ff'))
    B('Bed.Night', -30, 30, 24, 25, -10, 40, look.emit('NightBlue', '#1c2a4c', 0.8), 0)
    return S


# ---------------------------------------------------------------- the kitchen
def kitchen():
    """x -8.5..8.5, y 0..14. The table in the middle, the bare back wall for the shadow, the garden door on the right."""
    S = Set('kitchen')
    wm = look.zones('KitWall', '#d9c39a', [('Z', -99, 3.4, '#7fa39a')], rough=0.8)
    win = (4.6, 9.0, 4.2, 8.8)
    floor = look.zones('KitFloor', '#e4dccb', pattern=('checker', dict(c1='#a9b8b0', size=1.7)), rough=0.3, spec=0.5)
    room('Kit', -8.5, 8.5, 0, 14, 0, 10.8, wm, floor, look.flat('Ceiling', '#e8e4dc', rough=0.8), holes={'left': [win]})
    B('Kit.Rail', -8.5, 8.5, 13.85, 14.0, 3.3, 3.6, look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45), 0.03)
    window('Kit.Win', 'y', 6.8, -8.65, 4.2, 4.4, 4.6, 0.3, 1, frost=0.05, curtains='#c96f4a', mull=(1, 1))
    cab = look.flat('Cabinet', '#5f8a80', rough=0.5)
    top = look.flat('Counter', '#efe6d6', rough=0.25, spec=0.6)
    for i, y in enumerate((2.0, 4.6, 7.2, 9.8)):                        # counter under the window
        B(f'Cab{i}', -8.4, -6.2, y - 1.28, y + 1.28, 0.3, 3.2, cab, 0.06)
        B(f'CabD{i}', -6.2, -6.08, y - 1.1, y + 1.1, 0.6, 3.0, look.flat('CabinetDoor', '#6c9a8f', rough=0.45), 0.05)
        r6.ball(f'CabK{i}', 0.12, (-6.0, y + 0.8, 2.5), mat('brass'), seg=12)
    B('Counter', -8.45, -6.0, 0.6, 11.2, 3.2, 3.5, top, 0.05)
    fr = look.flat('Fridge', '#e7ebee', rough=0.3, spec=0.6)            # fridge with drawings
    B('Fridge', -8.3, -5.4, 11.3, 13.8, 0, 8.0, fr, 0.2, 3)
    B('FridgeGap', -8.2, -5.5, 11.24, 11.3, 5.2, 5.3, look.flat('FridgeGap', '#9aa4ac'), 0)
    B('FridgeH', -5.9, -5.7, 11.05, 11.25, 5.6, 7.2, mat('metal'), 0.05)
    props.table('KitTable', (-2.0, 7.6, 0), 0, w=5.0, l=3.4, h=2.5, col='wood', cloth='#f4efe4')
    for i, (x, y, r) in enumerate(((-3.6, 5.0, 184),)):
        props.chair(f'KitChair{i}', (x, y, 0), r, 'wood', seat_col='#c96f4a')
    S.parts['cake'] = birthday_cake((-1.9, 7.6, 2.7), 0.5)
    S.light('candles', 'Cake.Glow')
    pd = pendant('KitPendant', (-2.0, 7.6, 10.8), energy=900, drop=0.9)
    S.light('pendant', pd['light'])
    S.mark('birthday', (-2.0, 10.6, 0), 0)
    S.mark('shadow_wall', (2.9, 14.0, 0), 0)
    S.light('party_fill', look.area('KitFill', (0, 0.6, 9.6), (0, 11, 3.5), 520, 6.0, '#ffd2a0'))
    S.light('morning', look.sun('KitSun', (0.86, 0.34, -0.42), 7.0, '#ffe2b4', 1.0))
    S.light('morning', look.area('KitDay', (-1, 0.5, 9.8), (0, 10, 3), 1500, 7.0, '#eaf1ff'))
    S.light('morning', look.area('KitWinDay', (-8.0, 6.8, 6.8), (2, 9, 2), 900, 4.0, '#fff0d6'))
    B('Kit.Day', -30, -29, -20, 40, -10, 40, look.emit('DaySky', '#d9ecff', 1.6), 0)
    bpy.data.objects['Kit.Day'].visible_shadow = False
    return S


# ---------------------------------------------------------------- the entrance hall
def hall():
    """x -6..6, y 0..17. The front door at the back, the raincoat on its hook left of it, the stairs on the right come
    down toward the door."""
    S = Set('hall')
    wm = look.zones('HallWallN', '#a9b7a4', [('Z', -99, 4.0, '#e4dfd2')], rough=0.8)
    ZT = 20.0
    dh = (-1.7 - 0.35, 2.7 + 0.35, 0, 8.35)
    wall('Hall.B', 'x', -6.3, 6.3, 17, 17.3, 0, ZT, wm, [dh])
    wall('Hall.L', 'y', 0, 17, -6.3, -6, 0, ZT, wm)
    wall('Hall.R', 'y', 0, 17, 6, 6.3, 0, ZT, wm)
    wall('Hall.F', 'x', -6.3, 6.3, -0.3, 0, 0, ZT, wm)
    B('Hall.Floor', -6.3, 6.3, -0.3, 17.3, -0.4, 0, planks())
    B('Hall.CeilA', -6.3, 2.6, -0.3, 17.3, 10.6, 11.2, look.flat('Ceiling', '#e8e4dc', rough=0.8))
    B('Hall.CeilTop', -6.3, 6.3, -0.3, 17.3, ZT, ZT + 0.4, look.flat('Ceiling', '#e8e4dc', rough=0.8))
    trim = look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45)
    B('Hall.RailL', -6, -5.85, 0, 17, 3.95, 4.2, trim, 0.03)
    B('Hall.RailB', -6, -2.1, 16.85, 17, 3.95, 4.2, trim, 0.03)
    st = props.root('StairRoot', (4.4, 14.0, 0), 180)
    stairs('Stairs', -1.6, 1.6, 0, 11.5, 0, 11.2, 14, rail_x=1.4, parent=st)
    fd = door('Hall.Door', 'x', 0.5, 17.15, 0, 4.4, 8.0, 0.3, -1, col='#3f6f7a', frame='#ece9e2', glass=True, hinge=1)
    S.parts['front_door'] = bpy.data.objects[fd['leaf']]
    B('HookBoard', -5.2, -2.4, 16.8, 17.0, 7.6, 8.1, mat('wood_dark'), 0.04)
    S.parts['coat'] = hung_raincoat('HungCoat', (-3.8, 16.75, 7.75))
    puddle('CoatPuddle', (-3.8, 15.9, 0), 0.9, 1.3)
    props.rug('HallRug', (-1.4, 8.5, 0), 3.4, 11.0, '#7a4a4a', '#d8c08a')
    for i, (y, c) in enumerate(((6.0, '#c8a07a'), (10.5, '#9ab0c8'))):
        props.photo(f'HallPic{i}', (-5.95, y, 6.6), 90, 1.7, 2.1, standing=False, frame='#3a2a1e', tint=c)
    hl = ceiling_lamp('HallLamp', (-1.6, 9.0, 10.6), energy=700)
    S.light('lamp', hl['light'])
    S.light('coat', look.spot('CoatSpot', (-1.6, 9.0, 10.0), (-3.8, 17, 5.2), 2600, 34, 0.9, '#ffe3b4', 0.5))
    S.light('moon', look.area('HallMoon', (4.2, 4.0, 18.5), (3.8, 11, 3), 900, 3.0, '#8fa8ff'))
    S.light('moon', look.area('HallDoor', (0.5, 15.6, 6.4), (0.5, 9, 0), 160, 2.2, '#9db4ff'))
    S.mark('stairs_bottom', (2.0, 14.6, 0), 0)
    return S


# ---------------------------------------------------------------- the classroom
def classroom():
    """x -11..11, y 0..18, the board on the back wall, a bare wall right of it for the pirate."""
    S = Set('classroom')
    wm = look.zones('ClassWall', '#e6dcc0', [('Z', -99, 3.0, '#7d9cae')], rough=0.8)
    wins = [(2.5, 6.5, 3.6, 9.2), (9.0, 13.0, 3.6, 9.2)]
    room('Class', -11, 11, 0, 18, 0, 11.5, wm, planks('ClassFloor', '#b98a5a', '#a97b4d', '#7a5432'), look.flat('Ceiling', '#e8e4dc', rough=0.8), holes={'left': wins})
    for i, (a, b, z0, z1) in enumerate(wins):
        window(f'Class.Win{i}', 'y', (a + b) / 2, -11.15, z0, b - a, z1 - z0, 0.3, 1, mull=(1, 2))
    B('Board.Frame', -6.2, 2.4, 17.75, 18.0, 3.3, 9.3, mat('wood'), 0.06)
    B('Board', -5.9, 2.1, 17.68, 17.8, 3.6, 9.0, look.zones('Chalkboard', '#2c4f43', pattern=('noise', dict(c1='#3a6153', scale=0.6)), rough=0.8), 0.02)
    B('Board.Tray', -6.0, 2.2, 17.3, 17.75, 3.2, 3.4, mat('wood'), 0.03)
    chalk = look.flat('Chalk', '#f2f2ea', rough=1.0, emit='#f2f2ea', emit_strength=0.15)
    props.text(None, 'ChalkSum', '2 + 2 =', 1.25, (-1.0, 17.64, 7.4), chalk, extrude=0.0)
    props.text(None, 'ChalkDate', 'MONDAY', 0.5, (-1.0, 17.64, 8.5), chalk, extrude=0.0)
    B('Class.Rail', -11, 11, 17.88, 18.0, 2.95, 3.2, look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45), 0.03)
    for r in range(2):
        for k in range(4):
            x, y = -7.5 + k * 4.4, 4.2 + r * 4.6
            props.table(f'Desk{r}{k}', (x, y, 0), 0, w=3.2, l=2.0, h=2.5, col='wood_light')
            props.chair(f'Seat{r}{k}', (x, y - 1.9, 0), 180, 'wood_light')
    S.light('sun', look.sun('ClassSun', (0.8, 0.42, -0.5), 5.0, '#ffedd0', 1.0))
    S.light('sun', look.area('ClassFill', (2, 0.6, 10.5), (2, 16, 4), 2600, 8.0, '#fff4e2'))
    S.mark('teacher', (1.7, 16.1, 0), -35)
    S.mark('shadow_wall', (6.4, 18.0, 0), 0)
    B('Class.Day', -30, -29, -30, 50, -10, 40, look.emit('DaySky', '#d9ecff', 1.6), 0)
    bpy.data.objects['Class.Day'].visible_shadow = False
    return S


# ---------------------------------------------------------------- outside
def finn_house(S, loc=(0, 0, 0), facing=0):
    """The old house: a real doorway with a bare bulb and a bright empty floor. Front toward -y (before turning)."""
    rt = props.root('FinnHouse', loc, facing)
    sd = look.zones('FinnSiding', '#56635f', pattern=('brick', dict(c1='#5b6964', c2='#4f5c57', mortar='#2f3835', w=40, h=0.85, gap=0.05, offset=0.0)), rough=0.7)
    trim = look.flat('FinnTrim', '#b9b3a2', rough=0.6)
    H = 21.0
    hole = (-2.35, 2.35, 1.0, 9.45)
    wins = [(-7.6, 3.6), (7.6, 3.6), (-7.0, 13.4), (0, 13.4), (7.0, 13.4)]
    holes = [hole] + [(x - 1.7, x + 1.7, z, z + 4.8) for x, z in wins]
    wall('Finn.F', 'x', -12, 12, -0.35, 0, 1, H, sd, holes, parent=rt)
    B('Finn.L', -12, -4.3, 0, 16, 1, H, sd, 0, parent=rt)
    B('Finn.R', 4.3, 12, 0, 16, 1, H, sd, 0, parent=rt)
    B('Finn.Top', -4.3, 4.3, 0, 16, 11, H, sd, 0, parent=rt)
    B('Finn.Back', -4.3, 4.3, 10, 16, 1, 11, look.zones('FinnPaper', '#c2ad86', [('Z', -99, -2.0, '#7a5a3e')], rough=0.9), 0, parent=rt)
    pw = look.flat('FinnPaperS', '#b8a27c', rough=0.9)
    B('Finn.HL', -4.3, -4.1, 0, 10, 1, 11, pw, 0, parent=rt)
    B('Finn.HR', 4.1, 4.3, 0, 10, 1, 11, pw, 0, parent=rt)
    B('Finn.HF', -4.3, 4.3, -0.35, 10, 0.6, 1.0, planks('FinnFloor', '#b07f52', '#9f7046', '#6a4629'), 0, parent=rt)
    B('Finn.HC', -4.3, 4.3, 0, 10, 10.6, 11, look.flat('Ceiling', '#e8e4dc', rough=0.8), 0, parent=rt)
    B('Finn.Found', -12.2, 12.2, -0.5, 16.2, -0.5, 1.0, look.zones('Foundation', '#6a6560'), 0.03, parent=rt)
    for i, (x, z) in enumerate(wins):
        window(f'Finn.W{i}', 'x', x, -0.175, z, 3.4, 4.8, 0.35, 1, kind='dark', frame='#b9b3a2', parent=rt)
    for s in (-1, 1):
        B(f'Finn.Jamb{s}', s * 2.35 - 0.22, s * 2.35 + 0.22, -0.55, 0.15, 1, 9.6, trim, 0.03, parent=rt)
    B('Finn.Head', -2.6, 2.6, -0.55, 0.15, 9.3, 9.75, trim, 0.03, parent=rt)
    leaf = r6.box('Finn.Leaf', (4.4, 0.25, 8.2), (2.2, 0, 4.1), look.flat('FinnDoor', '#6b2f2a', rough=0.6), 0.04, 2, parent=rt)
    leaf.location = (-2.2, 0.2, 1.05)
    leaf.rotation_euler.z = m.radians(96)
    B('Finn.Porch', -4.2, 4.2, -4.0, -0.35, 0, 1.0, look.zones('Deck', '#5f4a3a', rough=0.35, spec=0.6), 0.04, parent=rt)
    B('Finn.Step', -3.2, 3.2, -5.2, -4.0, -0.2, 0.5, look.zones('Deck', '#5f4a3a'), 0.04, parent=rt)
    props.C(rt, 'Cord', 0.03, 1.4, (0, 1.5, 9.95), mat('black'), seg=6)
    props.S(rt, 'Bulb', 0.3, (0, 1.5, 9.0), look.emit('BareBulb', '#fff0cc', 14.0), seg=16).visible_shadow = False
    props.photo('FinnPhoto', (2.0, 9.9, 6.4), 0, 1.5, 1.9, standing=False, frame='#3a2a1e', tint='#d8b98a', parent=rt)
    L = look.point('FinnBulb', (0, 0, 0), 1100, '#ffdca0', 0.25)
    L.parent, L.location = rt, (0, 1.5, 8.7)
    S.light('finn', L)
    spill = look.spot('FinnSpill', (0, 0, 0), (0, -1, 0), 5200, 66, 0.6, '#ffd08a', 0.4)
    spill.parent = rt
    spill.location = (0, 5.5, 8.6)
    look.look_at(spill, (0, -9, 0))
    S.light('finn', spill)
    warm = look.spot('FinnFace', (0, 0, 0), (0, 1, 0), 900, 40, 0.8, '#ffdfb0', 0.5)    # the bulb on his face
    warm.parent = rt
    warm.location = (0.6, -2.6, 8.8)
    look.look_at(warm, (0, 2.6, 5.4))
    S.light('finn', warm)
    gable_roof('Finn.Roof', -12, 12, 0, 16, H, 38, 1.2, 0.9, '#33363d', parent=rt, gable_m=sd)
    S.parts['finn_root'] = rt
    return rt


def finn():
    S = Set('finn')
    finn_house(S)
    B('Finn.Yard', -80, 80, -60, 0, -1, 0, look.zones('WetGrass', '#2b4534', pattern=('noise', dict(c1='#22382b', scale=1.5)), rough=0.6), 0)
    B('Finn.Path', -2.6, 2.6, -60, -4, -0.9, 0.05, wet('WetPath', '#4b5058', '#3b4048', 0.12), 0)
    rain('RainA', (0, -8, 9), (26, 14, 20), 700)
    S.light('night', look.area('FinnNight', (-14, -26, 24), (0, 0, 6), 9000, 16, '#6f8ad8'))
    S.mark('doorway', (0, 2.6, 1.0), 0)
    desnow()
    return S


def street(night=True):
    """The road runs along +y toward Finn's house (its front at y 84). The near lamps have already gone out."""
    S = Set('street')
    B('Road', -6, 6, -40, 80, -1, 0.0, wet('WetRoad', '#5a6375', '#4b5364', 0.24), 0)
    for s in (-1, 1):
        B(f'Walk{s}', min(s * 6.6, s * 12.4), max(s * 6.6, s * 12.4), -40, 84, -0.9, 0.4, look.zones('WetWalk', '#59606c',
          pattern=('brick', dict(c1='#5f6673', c2='#525965', mortar='#343943', w=4.0, h=4.0, gap=0.03, offset=0.0)), rough=0.22, spec=0.6), 0.04)
        B(f'Curb{s}', min(s * 6, s * 6.6), max(s * 6, s * 6.6), -40, 80, -0.5, 0.5, look.flat('CurbWet', '#7a818d', rough=0.3), 0.04)
    B('Grass', -160, 160, -60, 200, -1.2, -0.05, look.zones('WetGrass', '#2b4534', rough=0.6), 0)
    for i in range(9):
        B(f'Dash{i}', -0.25, 0.25, 2 + i * 9.5, 6 + i * 9.5, -0.5, 0.015, look.flat('Dash', '#b9b39a', rough=0.25), 0)
    cols = ['#8a6a5a', '#6f8196', '#7a6a8a', '#9a8a6a']
    for k, y in enumerate((14, 41, 68)):
        house_shell(f'HL{k}', -13.0, y, 90, 24, 14, 2, cols[k], '#33363f', '#2f4a3a', {(1, 1)} if k == 1 else set(), porch=False, seed=k + 3)
        house_shell(f'HR{k}', 13.0, y, -90, 24, 14, 2, cols[(k + 2) % 4], '#33363f', '#2a3a5a', {(0, 2)} if k == 2 else set(), porch=False, seed=k + 9)
    finn_house(S, (0, 84, 0), 0)
    for i in range(5):
        for s in (-1, 1):
            y = 8 + i * 19 + (9 if s > 0 else 0)
            lp = props.lamp_post(f'Lamp{s}_{i}', (s * 7.7, y, 0.4), 0, energy=1500, height=11.5)
            on = y > 24
            bpy.data.objects[lp['light']].data.use_shadow = y < 50           # far lamps: keep EEVEE's shadow pool free
            S.light('lamps' if on else 'lamps_dead', lp['light'])
            if not on:
                bpy.data.objects[f'Lamp{s}_{i}.Lantern'].data.materials[0] = look.flat('LanternOff', '#20242c', rough=0.1, spec=0.8)
    for i, (x, y) in enumerate(((-34, 60), (34, 48), (-30, 104), (30, 106), (-18, 122), (16, 124))):
        tree(f'STree{i}', (x, y, 0), 1.3 + 0.1 * (i % 3), i)
    rain('RainA', (0, 36, 10), (30, 56, 24), 1300)
    for s in (-1, 1):                                                    # cold light along the house fronts
        for k, y in enumerate((22, 48)):
            S.light('fronts', look.area(f'Front{s}{k}', (s * 1.0, y - 6, 15), (s * 13, y + 6, 6), 4200, 5.0, '#a9bcf0', 12.0))
    S.light('moon', look.sun('StreetMoon', (0.35, 0.55, -0.6), 0.9, '#8fa8ff', 2.0))
    S.light('moon', look.area('StreetFill', (0, -14, 26), (0, 30, 0), 26000, 26, '#5f78c8'))
    desnow()
    return S


def driveway():
    """The plumber's house: a wide white garage door in the evening sun."""
    S = Set('driveway')
    B('Grass', -120, 120, -60, 160, -1, 0, look.zones('Grass', '#6f9a4f', pattern=('noise', dict(c1='#5f8a45', scale=1.2)), rough=0.9), 0)
    B('Drive', -8, 8, -40, 4, -0.9, 0.06, look.zones('Drive', '#b4aea2', pattern=('brick', dict(c1='#b9b3a7', c2='#aca699', mortar='#8a8478', w=8, h=8, gap=0.02, offset=0)), rough=0.8), 0)
    sd = look.zones('GarageSiding', '#5f87a0', pattern=('brick', dict(c1='#6690a9', c2='#5a8199', mortar='#3e5c70', w=40, h=0.85, gap=0.05, offset=0.0)), rough=0.6)
    trim = look.flat('Trim_#ece9e2', '#ece9e2', rough=0.45)
    wall('Gar.F', 'x', -10, 10, 3.6, 4.0, 0, 12.5, sd, [(-7, 7, 0, 9.6)])
    B('Gar.Body', -10, 10, 4.6, 20, 0, 12.5, sd, 0)
    for i in range(4):
        B(f'Gar.Panel{i}', -7, 7, 4.0, 4.4, i * 2.4 + 0.03, i * 2.4 + 2.37, look.flat('GarageDoor', '#f2eee4', rough=0.6), 0.03)
    for s in (-1, 1):
        B(f'Gar.Jamb{s}', s * 7.3 - 0.35, s * 7.3 + 0.35, 3.45, 4.1, 0, 10.1, trim, 0.03)
    B('Gar.Head', -7.6, 7.6, 3.45, 4.1, 9.6, 10.3, trim, 0.03)
    gable_roof('Gar.Roof', -10, 10, 4, 20, 12.5, 30, 1.2, 0.9, '#5a3f38', gable_m=sd)
    house_shell('PHouse', -23, 6, 0, 24, 18, 2, '#5f87a0', '#5a3f38', '#e0762c', set(), porch=True, seed=4)
    binm = look.flat('Bin', '#3f5f4a', rough=0.6)
    for i, x in enumerate((8.7,)):
        r6.rbox(f'Bin{i}', (2.0, 1.9, 3.4), (x, 1.9, 1.9), (0, 0, 0), binm, 0.14, 3)
        r6.rbox(f'BinLid{i}', (2.2, 2.1, 0.3), (x, 1.9, 3.75), (0, 0, 0), look.flat('BinLid', '#2f4a39', rough=0.5), 0.1, 3)
    for i, (x, y) in enumerate(((16, 26), (24, 12), (-8, 32), (8, 34))):
        tree(f'DTree{i}', (x, y, 0), 1.3, i)
    S.light('sun', look.sun('DriveSun', (0.3, 0.75, -0.55), 4.2, '#ffd9a0', 1.2))
    S.mark('plumber', (-2.6, -0.6, 0.06), 0)
    S.mark('shadow_wall', (3.4, 4.0, 0.06), 0)
    desnow()
    return S


def trash_bag(name, parent, loc, s=1.0):
    k = look.flat('TrashBag', '#2b2e36', rough=0.25, spec=0.6)
    r6.ball(name, 0.95 * s, loc, k, (1, 0.9, 1.1), parent=parent, seg=18)
    r6.cyl(name + '.Neck', 0.16 * s, 0.6 * s, (loc[0], loc[1], loc[2] + 1.1 * s), k, 12, r2=0.32 * s, parent=parent)


def square():
    """The town square: the rule, carved in stone."""
    S = Set('square')
    B('Cobble', -90, 90, -60, 60, -1, 0, look.zones('Cobble', '#8d8a86', pattern=('brick', dict(c1='#96928d', c2='#7f7c78', mortar='#55524f', w=1.5, h=1.1, gap=0.05, plane='xy')), rough=0.6), 0)
    st = look.zones('Monolith', '#4a4f5a', pattern=('noise', dict(c1='#3d424c', scale=1.6)), rough=0.7, bump=0.2)
    light = look.zones('StepStone', '#a39e94', pattern=('noise', dict(c1='#948f85', scale=2.0)), rough=0.8)
    B('Step0', -6.4, 6.4, -3.4, 4.0, 0, 0.7, light, 0.08, 2)
    B('Step1', -5.2, 5.2, -2.2, 3.0, 0.7, 1.4, light, 0.08, 2)
    B('Slab', -4.1, 4.1, -0.7, 0.7, 1.4, 17.4, st, 0.22, 4)
    white, red = look.flat('Carve', '#f3efe4', rough=0.8, emit='#f3efe4', emit_strength=0.5), look.flat('CarveRed', '#ff3b30', rough=0.7, emit='#ff3b30', emit_strength=0.9)
    for i, (s, size, z, mt) in enumerate((('IF YOUR', 1.0, 12.4, white), ('SHADOW', 1.45, 11.0, white), ('REACHES', 1.2, 9.6, white), ('FOR YOU', 1.2, 8.3, white),
                                         ('NEVER', 1.85, 6.3, red), ('TAKE ITS', 1.2, 4.7, white), ('HAND', 1.6, 3.2, white))):
        props.text(None, f'Rule{i}', s, size, (0, -0.72, z + 3.2), mt, extrude=0.02)
    for i in range(9):                                                   # candles and flowers on the steps
        x = -4.6 + i * 1.15
        r6.cyl(f'SqCandle{i}', 0.16, 0.5 + 0.2 * (i % 3), (x, -1.7 - 0.25 * (i % 2), 1.65 + 0.1 * (i % 3)), look.flat('Wax', '#f3ead6', rough=0.5), 14)
        r6.ball(f'SqFlame{i}', 0.09, (x, -1.7 - 0.25 * (i % 2), 2.05 + 0.2 * (i % 3)), mat('flame'), (1, 1, 1.8), seg=10)
    cols = ['#9a6a5a', '#6f8196', '#b08a5a', '#7a6a8a']
    for k, x in enumerate((-42, -14, 14, 42)):
        house_shell(f'SqH{k}', x, 32, 0, 24, 16, 2 + k % 2, cols[k], '#4a3a3a', '#2f4a3a', {(1, k % 3)}, porch=False, seed=k + 40)
    for i, x in enumerate((-28, 28, -13, 13)):
        tree(f'SqTree{i}', (x, 24 if i < 2 else 20, 0), 1.0, i)
    S.light('sun', look.sun('SqSun', (0.45, 0.7, -0.6), 2.6, '#ffc890', 2.0))
    S.light('sun', look.area('SqFill', (-6, -24, 18), (0, 0, 7), 7000, 14, '#dfe6ff'))
    S.mark('front', (0, -6.5, 0), 180)
    desnow()
    return S


def poster(S, i, x, z, who, title, year, rot=0.0):
    rt = props.root(f'Poster{i}', (x, -0.12, z))
    rt.rotation_euler.y = m.radians(rot)
    paper = look.flat(f'PosterPaper{i % 3}', ['#f0e6cc', '#e6dcc4', '#f4eedd'][i % 3], rough=0.95)
    props.P(rt, 'Paper', (3.1, 0.05, 4.1), (0, 0, 0), paper, 0.0)
    red, k = look.flat('PosterRed', '#c22a22', rough=0.9), look.flat('PosterInk', '#2a2522', rough=0.9)
    props.text(rt, 'T', title, 0.6, (0, -0.04, 1.6), red, extrude=0.0)
    props.text(rt, 'Y', year, 0.42, (0, -0.04, -1.65), k, extrude=0.0)
    props.P(rt, 'Photo', (2.3, 0.02, 2.3), (0, -0.03, 0.05), look.flat(f'PosterPic{i % 4}', ['#9fb4c4', '#c9b48e', '#a9bfa4', '#c4a9a4'][i % 4], rough=0.9), 0.0)
    props.C(rt, 'Pin', 0.09, 0.08, (0, -0.06, 1.95), red, rot=(90, 0, 0), seg=12)
    if who == 'dog':
        d = shadows.make('dog', f'PDog{i}')
        for o in shadows.tree_of(d.root):
            if o.type == 'MESH':
                o.data.materials[0] = look.flat('DogFur', '#8a5a34', rough=0.9)
        d.root.parent, d.root.location, d.root.scale = rt, (0.1, -0.06, -0.85), (0.56, 0.02, 0.56)
        return
    c = who(name=f'P{i}')
    c.root.scale = (1, 1, 1)
    keep = {o.name for o in shadows.tree_of(c.head)}
    for o in shadows.tree_of(c.root):
        if o.type == 'MESH' and o.name not in keep:
            o.hide_render = True
    c.head.parent = rt
    c.head.matrix_parent_inverse = Matrix()
    c.head.location, c.head.scale = (0, -0.07, -0.95), (1.25, 0.05, 1.25)


def posters():
    """The wall of the missing. If you look closely, the pirate, the ballerina and the dog hang here."""
    S = Set('posters')
    B('PWall', -30, 30, 0, 1, -1, 30, look.zones('PosterBrick', '#8a5444', pattern=('brick', dict(c1='#92594a', c2='#7c4a3c', mortar='#b5a798', w=2.0, h=0.8, gap=0.07, plane='xz')), rough=0.9), 0)
    B('PWalk', -30, 30, -30, 0, -1, 0, look.zones('PWalk', '#8b9099', pattern=('brick', dict(c1='#9297a0', c2='#848992', mortar='#5e6268', w=4, h=4, gap=0.02, offset=0)), rough=0.6), 0)
    B('PBoard', -5.4, 5.4, -0.08, 0.05, 1.7, 15.7, look.zones('Cork', '#a9794c', pattern=('noise', dict(c1='#97683e', scale=5)), rough=0.95), 0.03)

    def pirate(name):
        c = cast.teacher(name=name)
        k = look.flat('PirateHat', '#1c1b22', rough=0.8)
        o = shadows.poly(name + '.Hat', [(-1.2, 1.5), (-1.0, 1.02), (0, 0.86), (1.0, 1.02), (1.2, 1.5), (0.6, 1.65), (0, 1.75), (-0.6, 1.65)], c.head, (0, -0.7, 0), 0.3)
        o.data.materials[0] = k
        c.face('angry')
        return c

    def ballet(name):
        c = cast.mom(name=name)
        r6.ball(name + '.Bun', 0.34, (0, 0, 1.42), look.flat(name + '.Hair', cast.BLACK_HAIR), parent=c.head, seg=16)
        c.face('smile')
        return c

    def girl(name):
        c = cast.theo(name=name)
        for o in list(c.head.children):
            bpy.data.objects.remove(o, do_unlink=True)
        r6.hair_pigtails(look.flat(name + '.Curls', '#2a1712', rough=0.8), c.head, name + '.Pig', band='#ff8a4a')
        c.face('smile')
        return c

    def with_face(fn, face):
        def go(name):
            c = fn(name=name)
            c.face(face)
            return c
        return go
    rows = [(with_face(cast.finn, 'smile'), 'MISSING', '1996'), (pirate, 'MISSING', '1721'), (ballet, 'MISSING', '1958'),
            ('dog', 'LOST DOG', '2009'), (with_face(cast.luna, 'happy'), 'MISSING', '2024'), (with_face(cast.theo, 'smile'), 'MISSING', '1987'),
            (with_face(cast.plumber, 'neutral'), 'MISSING', '1969'), (girl, 'MISSING', '2015'), (with_face(cast.mom, 'neutral'), 'MISSING', '1974')]
    for i, (who, t, y) in enumerate(rows):
        poster(S, i, -3.45 + (i % 3) * 3.45, 13.3 - (i // 3) * 4.55, who, t, y, (-2, 1.5, -1, 2, 0, -2.5, 1, -1.5, 2)[i])
    S.light('evening', look.sun('PSun', (0.5, 0.75, -0.5), 2.8, '#ffc890', 2.0))
    S.light('evening', look.area('PFill', (-5, -20, 14), (0, 0, 8), 4200, 12, '#dfe6ff'))
    return S
