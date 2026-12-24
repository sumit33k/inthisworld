"""set_sheet.py - render vertical test frames (9:16) of every set with its light, a character or creature for scale,
so the places can be checked before any shot is built. One Blender run per set, every frame a PNG in
design/out/sets/. Then tools/stills.py measures them against the references and tiles a sheet.

Usage: blender -b --factory-startup -P design/set_sheet.py -- <house|town|school|bathroom|grandma>
       [--res 540x960] [--samples 32] [--only name,name]
"""
import math as m
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lib import cast, look, monsters, props, r6, sets  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['house']
which = args[0]
res = args[args.index('--res') + 1] if '--res' in args else '540x960'
RW, RH = (int(v) for v in res.split('x'))
SAMPLES = int(args[args.index('--samples') + 1]) if '--samples' in args else 32
ONLY = set(args[args.index('--only') + 1].split(',')) if '--only' in args else None
OUT = os.path.join(ROOT, 'design', 'out', 'sets')
os.makedirs(OUT, exist_ok=True)

look.clear_scene()
look.render(RW, RH, SAMPLES)
F1, F2 = 1.0, 12.0
FRAMES = []


def frame(fn):
    FRAMES.append(fn)
    return fn


def show(chars, *visible):
    """Hide every character/creature root's hierarchy except the visible ones."""
    for c in chars:
        on = c in visible
        stack = [c.root]
        while stack:
            o = stack.pop()
            o.hide_render = o.hide_viewport = not on
            stack += list(o.children)


def sit(c, x, y, seat_z, facing, scale=1.0):
    c.root.rotation_euler = (0, 0, m.radians(facing))
    c.root.location = (x, y, seat_z - 1.5 * scale)
    c.pose(leg_l=(88, 3), leg_r=(88, 3), arm_l=(28, 6), arm_r=(28, 6), head=(0, 0, 0), torso=(0, 0, 0))


def stand(c, x, y, z, facing):
    c.root.rotation_euler = (0, 0, m.radians(facing))
    c.root.location = (x, y, z)
    c.pose(leg_l=(0, 0), leg_r=(0, 0), arm_l=(4, 5), arm_r=(4, 5), head=(0, 0, 0), torso=(0, 0, 0))


def night_world(strength=1.0):
    look.sky('#0b1220', '#3a5078', strength, ground='#1a2233')


def ext_post(fog='#2c3d5e', amount=0.55, start=25, depth=260):
    look.mist(start, depth)
    look.post(bloom=0.3, threshold=0.9, size=0.6, vignette=0.28, fog=fog, fog_amount=amount)


def int_post(vignette=0.3, **kw):
    look.mist(400, 400)
    look.post(bloom=0.25, threshold=1.0, size=0.5, vignette=vignette, **kw)


def render(name, exp=0.0):
    scn = bpy.context.scene
    look.exposure(exp)
    scn.render.filepath = os.path.join(OUT, f'{which}_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', scn.render.filepath, flush=True)


# ================================================================ Leo's house
if which == 'house':
    S = sets.leo_house()
    leo = cast.leo()
    sw = monsters.skinwalker()
    mom = cast.mom()
    sis = cast.sister()
    dad = cast.dad(name='DadNoCap', cap=False)
    chars = [leo, sw, mom, sis, dad]
    door = S.parts['front_door']
    snow_ext = sets.snowfall('SnowExt', (-6, -18, 14), (60, 28, 28), 2200)
    snow_door = sets.snowfall('SnowDoor', (-1.7, -12, 6), (16, 22, 10), 900, seed=5)

    @frame
    def exterior():                     # shot 49: the lit window upstairs, the shape beside it on the porch roof
        door.rotation_euler.z = 0
        show(chars, sw)
        sw.at((-16.0, -3.2, 12.55), 80)
        night_world(1.0)
        S.use('moon', 'moon_fill', 'porch', 'leo_lamp', 'leo_nightlight', 'leo_clock', 'hall2_night')
        ext_post()
        look.camera((-1.0, -44.0, 7.0), (-9.0, 0.0, 14.0), lens=22, dof=(44.0, 5.6))
        render('exterior', 0.6)

    @frame
    def front_door_open():              # shots 57-60: the open door, snow blowing in, the creature at the woods' edge
        door.rotation_euler.z = m.radians(105)
        show(chars, sw)
        (x, y, z), f = S.marks['woods_edge']
        sw.at((x, y, z), f)
        night_world(1.0)
        S.use('moon', 'moon_fill', 'porch')
        ext_post(amount=0.5, start=30, depth=180)
        look.camera((-1.7, 7.6, F1 + 4.0), (-1.7, -50.0, 7.0), lens=21, dof=(57.6, 4.0))
        render('front_door_open', 1)

    @frame
    def leo_room():                     # shots 5-7, 34-41: Leo's room at night, desk lamp on
        door.rotation_euler.z = 0
        show(chars, leo)
        sit(leo, -12.8, 5.4, F2 + 3.25, 70)
        leo.face('worried')
        night_world(0.35)
        S.use('moon', 'leo_lamp', 'leo_nightlight', 'leo_clock', 'leo_blue', 'hall2_door_gap')
        int_post()
        look.camera((-7.2, 10.1, F2 + 7.6), (-13.2, 2.6, F2 + 3.0), lens=17, dof=(9.5, 4.0))
        render('leo_room', 1.6)

    @frame
    def leo_room_dark():                # shots 36-38, 51: the lights are out, the room turns blue, light under the door
        show(chars, leo)
        sit(leo, -12.8, 5.4, F2 + 3.25, 70)
        leo.face('scared')
        S.parts['clock'].show('3:00')
        night_world(0.35)
        S.use('moon', 'leo_clock', 'leo_blue', 'hall2_door_gap')
        int_post(vignette=0.35)
        look.camera((-13.4, 1.6, F2 + 6.8), (-7.6, 8.2, F2 + 3.4), lens=17, dof=(9.0, 4.0))
        render('leo_room_dark', 0.3)

    @frame
    def hall_upstairs():                # shots 55-56: the hall and the stair opening
        show(chars, leo)
        stand(leo, -2.4, 10.0, F2, -20)
        leo.face('terror')
        night_world(0.35)
        S.use('moon', 'hall2_night', 'hall2', 'leo_blue')
        int_post()
        look.camera((-3.6, 2.2, F2 + 7.2), (1.0, 17.5, F2 + 2.2), lens=17, dof=(13.0, 5.6))
        render('hall_upstairs', 0.6)

    @frame
    def entrance():                     # the entrance hall from the stairs: front door, coat rack
        door.rotation_euler.z = 0
        show(chars)
        night_world(0.35)
        S.use('moon', 'hall1', 'porch')
        int_post()
        look.camera((-4.4, 19.4, F1 + 7.4), (0.0, 1.8, F1 + 3.6), lens=17, dof=(18.0, 5.6))
        render('entrance', 0)

    @frame
    def sister_room():                  # shot 46: the sister asleep in her own bed
        show(chars, sis)
        sis.root.rotation_euler = (m.radians(-90), 0, 0)
        sis.root.location = (-15.15, 15.6, F2 + 2.75)
        sis.pose(arm_l=(0, 0), arm_r=(0, 0), leg_l=(0, 0), leg_r=(0, 0))
        sis.face('sleep')
        night_world(0.35)
        S.use('moon', 'sis_nightlight', 'sis_blue')
        int_post()
        look.camera((-7.6, 14.4, F2 + 7.6), (-14.8, 18.8, F2 + 2.4), lens=18, dof=(9.0, 4.0))
        render('sister_room', 0.3)

    @frame
    def mom_room():                     # shot 43: Mom in bed, typing, terrified
        show(chars, mom)
        sit(mom, 14.8, 5.4, F2 + 3.25, -90)
        mom.pose(arm_l=(70, 8), arm_r=(70, 8), head=(14, 0, 0))
        mom.face('scared')
        night_world(0.35)
        S.use('moon', 'mom_phone', 'mom_blue')
        int_post()
        look.camera((8.2, 12.2, F2 + 6.6), (14.6, 4.6, F2 + 3.4), lens=18, dof=(10.0, 4.0))
        render('mom_room', 1.2)

    @frame
    def flashback():                    # shots 25-28: six years ago, Dad wakes up and listens (graded)
        show(chars, dad)
        sit(dad, 14.8, 9.4, F2 + 3.25, -90, 1.06)
        dad.face('listen')
        dad.pose(head=(0, -25, 0))
        night_world(0.35)
        S.use('moon', 'mom_blue')
        int_post(vignette=0.5, saturation=0.45, lift='#121a28', gain='#d6e2ff')
        look.camera((8.2, 2.2, F2 + 6.2), (14.4, 9.6, F2 + 3.6), lens=18, dof=(9.0, 4.0))
        render('flashback', 0.6)

    @frame
    def dining():                       # shot 2: the birthday cake with 13 candles
        show(chars, leo)
        stand(leo, -11.8, 4.9, F1, 180)
        leo.pose(torso=(4, 0, 0), head=(-4, 0, 0), arm_l=(30, 10), arm_r=(30, 10))
        leo.face('happy')
        night_world(0.35)
        S.use('moon', 'dining', 'cake')
        int_post()
        look.camera((-11.8, 16.8, F1 + 6.6), (-11.8, 5.4, F1 + 4.7), lens=26, dof=(9.6, 4.0))
        render('dining', 1.2)

# ================================================================ the town
elif which == 'town':
    S = sets.town()
    mia = cast.mia()
    snow = sets.snowfall('Snow', (-110, 0, 12), (80, 40, 26), 3000)
    chars = [mia]

    @frame
    def street():                       # shot 1: "In this world," - the snowy town at night
        show(chars)
        night_world(1.0)
        S.use('moon', 'street')
        ext_post(amount=0.6, start=40, depth=320)
        look.camera((-150.0, -3.0, 20.0), (-60.0, 6.0, 9.0), lens=20)
        render('street', 1.2)

    @frame
    def doors_row():                    # shot 8: three front doors in a row, a card slides under each
        (x, y, z), f = S.marks['doors_row']
        snow.location = (x - 6, 12, 8)
        night_world(1.0)
        S.use('moon', 'street')
        ext_post(amount=0.5, start=30, depth=260)
        look.camera((x - 21.0, y - 6.5, 2.2), (x + 2.0, y - 0.5, 2.6), lens=22, dof=(18.0, 4.0))
        render('doors_row', 0.8)

# ================================================================ school
elif which == 'school':
    S = sets.school()
    mia = cast.mia()
    s173 = monsters.scp173()
    chars = [mia, s173]

    @frame
    def hallway():                      # shots 11-13: Mia at her locker, SCP-173 down the hall
        show(chars, mia, s173)
        (x, y, z), f = S.marks['mia_locker']
        stand(mia, x, y, z, 60)
        mia.pose(arm_l=(10, 70), arm_r=(4, 5))
        mia.face('wink_l')
        (x, y, z), f = S.marks['statue1']
        s173.at((x, y, z), f)
        look.sky('#6fa2e8', '#d8ecff', 1.2, ground='#9aa4ae')
        S.use('lights', 'sun')
        int_post(vignette=0.2)
        look.camera((2.4, 16.0, 6.4), (-2.4, 31.0, 4.4), lens=20, dof=(11.0, 5.6))
        render('hallway', 0)

# ================================================================ the neighbour's bathroom
elif which == 'bathroom':
    S = sets.bathroom()
    nb = cast.neighbor()
    chars = [nb]

    @frame
    def bath():                         # shot 16: he shaves blind at an empty frame
        show(chars, nb)
        bpy.data.objects['Bath.Door.Leaf'].rotation_euler.z = 0
        (x, y, z), f = S.marks['sink']
        stand(nb, x + 0.3, y + 1.6, z, 180)
        nb.pose(arm_r=(115, -10), arm_l=(10, 5), head=(-4, 0, 0))
        nb.face('determined')
        look.world('#2a2f36', 0.4)
        S.use('bath')
        int_post()
        look.camera((-5.2, 1.6, 7.6), (0.0, 8.6, 5.6), lens=17, dof=(8.5, 5.6))
        render('bath', -0.2)

    @frame
    def covered_hall():                 # shot 16/68: every mirror in his house hangs under a sheet
        show(chars)
        look.world('#2a2f36', 0.4)
        S.use('hall', 'bath')
        int_post()
        look.camera((-7.4, -1.4, 7.0), (-14.2, 7.0, 5.4), lens=17, dof=(9.0, 5.6))
        render('covered_hall', -0.1)

# ================================================================ Grandma's living room
elif which == 'grandma':
    S = sets.grandma_room()
    gm = cast.grandma()
    kr = monsters.krampus()
    chars = [gm, kr]
    snow = sets.snowfall('Snow', (0, 34, 10), (50, 24, 22), 1500)

    @frame
    def living_room():                  # shots 17, 32-33: Grandma knitting, Krampus passes the window behind her
        show(chars, gm, kr)
        (x, y, z), f = S.marks['rocker']
        sit(gm, x, y + 0.1, 2.75, f, 0.96)
        gm.pose(arm_l=(55, -10), arm_r=(55, -10), head=(8, 0, 0))
        gm.face('fake_smile')
        kr.at((-5.0, 31.0, 0.0), 90)
        night_world(0.25)
        S.use('fire', 'lamp', 'fill', 'street', 'moon')
        look.area('KrampusRim', (-5.0, 40.0, 9.0), (-5.0, 31.0, 4.0), 9000, 6.0, '#9fb6ff')
        look.area('WindowSpill', (-2.5, 20.5, 6.5), (-5.0, 31.0, 4.5), 2600, 7.0, '#ffc890')         # room light falling out onto him
        int_post()
        look.camera((6.5, 2.5, 6.2), (-1.0, 13.0, 4.8), lens=18, dof=(11.0, 4.0))
        render('living_room', 1.3)

else:
    raise SystemExit(f'unknown set {which}')

for fn in FRAMES:
    if ONLY and fn.__name__ not in ONLY:
        continue
    fn()
