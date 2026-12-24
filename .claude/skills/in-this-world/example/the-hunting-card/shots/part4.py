"""part4.py - shots 29-46 (44.72-78.10 s), "Turn": Leo's card, Grandma's whisper, the lock, 3:00, the knocking in
Mom's voice, Mom's text, the long thin legs, the sister's voice. Shots 39 and 45 (over 3.5 s) cut inside: a second
camera takes over at their middle (timeline marker). Same contract as hook.py."""
import math as m

import bpy
from mathutils import Matrix, Vector

from lib import cast, look, monsters, props, r6, sets
from lib import shot as S

F1, F2 = 1.0, 12.0
DOOR = Vector((-6.3, 7.4, F2))                                  # Leo's door, room side of the wall


class Ctx:
    pass


def hand_tip(arm):
    """World position of the end of an R6 arm (the middle of its lowest face)."""
    bb = [Vector(v) for v in arm.bound_box]
    zmin = min(v.z for v in bb)
    low = [v for v in bb if abs(v.z - zmin) < 1e-4]
    return arm.matrix_world @ (sum(low, Vector()) / len(low))


def fwd(facing):
    return Vector((m.sin(m.radians(facing)), -m.cos(m.radians(facing)), 0))


def night_post():
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.34)


def lie(c, head_at, mattress_z, scale=1.0):
    """On his back, head toward +y, the head centre at head_at."""
    c.root.rotation_euler = (m.radians(-90), 0, 0)
    c.root.location = Vector(head_at) - Vector((0, 4.6 * scale, 0))
    c.root.location.z = mattress_z + 0.5 * scale
    c.pose(arm_l=(0, 4), arm_r=(0, 4), leg_l=(0, 0), leg_r=(0, 0), head=(0, 0, 0), torso=(0, 0, 0))


def hide_tree(o, hidden=True):
    stack = [o]
    while stack:
        x = stack.pop()
        x.hide_render = x.hide_viewport = hidden
        stack += list(x.children)


# ================================================================ house
LEO_HEAD = Vector((-14.6, 7.7, F2 + 3.3))                      # Leo lying in bed, head in front of the pillow


def build_house():
    c = Ctx()
    c.set = sets.leo_house()
    c.leo = cast.leo()
    c.mom = cast.mom()
    c.sis = cast.sister()
    c.sw = monsters.skinwalker()
    c.chars = [c.leo, c.mom, c.sis, c.sw]
    c.card = props.card('LeoCard', 'skinwalker', (0, 0, -50), (90, 0, 0))
    c.glow = bpy.data.objects[c.card['glow']]
    blanket = bpy.data.materials['LeoBed.Blanket']
    c.duvet = sets.B('Duvet', -17.0, -12.2, 2.4, 7.0, F2 + 3.0, F2 + 4.15, blanket, 0.32, 4)   # ends at his neck   # pulled up over him
    c.duvet_head = r6.ball('DuvetHead', 1.0, tuple(LEO_HEAD + Vector((0, 0.1, 0.25))), blanket, (1.25, 1.0, 0.85), seg=24)
    c.phone = props.phone('LeoPhone', (0, 0, -50), 0, screen='#cfe0ff', strength=3.0)
    c.phone_light = look.point('LeoPhoneLight', (0, 0, -50), 0.0, '#bcd6ff', 0.25)
    c.feet = [sets.B(f'GapFoot{i}', -5.6 + 0.0, -4.6, 6.75 + i * 0.75, 7.3 + i * 0.75, F2, F2 + 0.55, look.flat('Slipper', '#3a2f2a'), 0.12, 3)
              for i in range(2)]
    # the phone screen insert (shot 42): a big phone far below the house, its own little world
    ui = props.root('PhoneUI', (0, 0, -300), 0, None, 6.0)
    props.P(ui, 'Body', (0.78, 0.09, 1.5), (0, 0.05, 0), look.flat('PhoneBody', '#121316', rough=0.3, metal=0.3), 0.07, 3)
    props.P(ui, 'Screen', (0.7, 0.01, 1.4), (0, -0.002, 0), look.emit('PhoneUIScreen', '#0e1217', 1.0), 0.03, 2)
    props.P(ui, 'Bar', (0.7, 0.012, 0.16), (0, -0.006, 0.6), look.emit('PhoneUIBar', '#1c232c', 1.0), 0.0, 1)
    props.text(ui, 'Name', 'Mom', 0.07, (0, -0.012, 0.6), look.emit('PhoneUIName', '#ffffff', 1.5), kind='bold', extrude=0.001)
    props.P(ui, 'Bubble', (0.5, 0.012, 0.26), (-0.06, -0.008, 0.2), look.emit('PhoneUIBubble', '#2c3440', 1.0), 0.05, 3)
    c.ui_text = props.text(ui, 'Msg', "Are you awake?\nDon't leave your room.", 0.042, (-0.06, -0.016, 0.2),
                           look.emit('PhoneUIText', '#ffffff', 1.8), kind='bold', extrude=0.001, spacing=1.1)
    props.text(ui, 'Time', '3:00', 0.035, (0.26, -0.012, 0.67), look.emit('PhoneUITime', '#ffffff', 1.2), kind='bold', extrude=0.001)
    c.ui = ui
    look.point('PhoneUILight', (0, -6, -300), 300.0, '#ffffff', 1.0)
    return c


def temp(c, o):
    c.temp.append(o.name)
    return o


def base(c):
    for name in getattr(c, 'temp', []):                        # lights a shot made for itself
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    c.temp = []
    for o in (c.duvet, c.duvet_head):
        o.hide_render = True
    c.duvet.location = (0, 0, 0)
    hide_tree(c.set.parts.get('leo_door'), False)
    hide_tree(c.set.parts['dad_photo'], False)
    for f in c.feet:
        f.hide_render = True
    c.card.parent = None
    c.card.rotation_mode = 'XYZ'
    c.card.scale = (1, 1, 1)
    c.card.location = (0, 0, -50)
    hide_tree(c.card, False)
    c.glow.data.energy = 0.0
    c.phone.parent = None
    c.phone.location = (0, 0, -50)
    c.phone_light.data.energy = 0.0
    S.show(c.chars)
    for k in ('front_door', 'leo_door', 'mom_door', 'sis_door'):
        c.set.parts[k].rotation_euler = (0, 0, 0)
    bpy.data.objects['Door.Leo.LockTurn'].rotation_euler = (0, 0, 0)
    c.set.parts['clock'].show('2:59')
    look.sky('#0b1220', '#3a5078', 0.35, ground='#1a2233')
    night_post()


def leo_in_bed(c, face='scared', covered=False):
    S.show(c.chars, c.leo)
    lie(c.leo, LEO_HEAD, F2 + 2.8)
    c.leo.face(face)
    c.duvet.hide_render = False
    c.duvet_head.hide_render = not covered


def s29(c, f0, f1):
    """'Yesterday, my card slid under the door.' - floor level by Leo's door, the card slides in, Leo's feet behind."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_lamp', 'hall2', 'hall2_door_gap')
    S.show(c.chars, c.leo)
    S.stand(c.leo, (-10.6, 5.4, F2), 60)                       # standing in his room, turned toward the sound
    S.idle(c.leo, f0, f1, seed=29, amount=0.5)
    S.card_slide(c.card, f0 + 10, f1 - 6, (-4.9, 7.4, F2 + 0.05), (-8.4, 7.0, F2 + 0.05), 90, 112)
    look.exposure(1.4)
    cam = S.Cam('Cam29', (0, 0, 0), (0, 0, 0), lens=22, fstop=2.2)
    cam.path(f0, f1, (-9.2, 10.2, F2 + 0.45), (-9.5, 9.8, F2 + 0.45), (-6.3, 7.4, F2 + 0.25), (-8.2, 7.2, F2 + 0.2), 'soft_out')
    return cam.bind(f0)


def s30(c, f0, f1):
    """'I turned it over.' - close on his hand: the card turns over in his fingers."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_lamp', 'hall2_door_gap')
    S.show(c.chars, c.leo)
    facing = -30                                                # open floor in front of him, the shelf clock behind
    S.stand(c.leo, (-8.6, 6.6, F2), facing)
    c.leo.pose(arm_r=(78, -18), head=(28, 0, 0))
    bpy.context.view_layer.update()
    fw = fwd(facing)
    right = Vector((fw.y, -fw.x, 0.0))
    hand = hand_tip(c.leo.arm_r)
    d = (Vector((0, 0, 1)) + right * 0.45 - fw * 0.35).normalized()   # card -> camera: beside his head, looking down
    up = Vector((0, 0, 1))
    top = (up - d * up.dot(d)).normalized()                    # the card's top = up in the frame: it reads upright
    y = -d                                                     # the card's front faces its -y
    side = y.cross(top)                                        # = right in the frame
    ctr = hand + top * 0.85 + side * 0.5                       # held by its lower left corner: name and art stay free
    rot = Matrix((side, y, top)).transposed()
    piv = temp(c, bpy.data.objects.new('CardPivot30', None))
    bpy.context.scene.collection.objects.link(piv)
    piv.location = ctr
    piv.rotation_euler = rot.to_euler()
    c.card.parent = piv
    c.card.location = (0, 0, 0)
    c.card.scale = (0.75, 0.75, 0.75)
    S.key(c.card, 'rotation_euler', f0, (0, 0, m.radians(180)), 'hold')        # back first: the gold eye
    S.key(c.card, 'rotation_euler', f0 + 6, (0, 0, m.radians(180)), 'smooth')  # turns over on its long axis
    S.key(c.card, 'rotation_euler', f0 + 20, (0, 0, m.radians(-6)), 'smooth')
    S.key(c.card, 'rotation_euler', f0 + 26, (0, 0, 0), 'smooth')
    S.key(c.glow.data, 'energy', f0 + 16, 0.0, 'linear')
    S.key(c.glow.data, 'energy', f0 + 24, 40.0, 'soft_out')
    look.exposure(1.4)
    cam = S.Cam('Cam30', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.0)
    cam.path(f0, f1, tuple(ctr + d * 3.0), tuple(ctr + d * 2.6), tuple(ctr), tuple(ctr))
    return cam.bind(f0)


def s31(c, f0, f1):
    """'Skinwalker.' - his face, lit red from below by the card: two snap zooms."""
    base(c)
    c.set.use('moon', 'leo_blue', 'hall2_door_gap')
    S.show(c.chars, c.leo)
    S.stand(c.leo, (-8.2, 7.0, F2), -100)
    c.leo.pose(arm_r=(70, -18), arm_l=(70, -18), head=(14, 0, 0))
    c.leo.face('terror')
    red = temp(c, look.point('CardUplight', tuple(Vector((-8.2, 7.0, F2)) + fwd(-100) * 1.6 + Vector((0, 0, 3.6))), 140.0, '#ff2a1a', 0.4))
    face = Vector((-8.2, 7.0, F2 + 4.75))
    look.exposure(1.3)
    cam = S.Cam('Cam31', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.0)
    cam.path(f0, f1, tuple(face + fwd(-100) * 4.2 + Vector((0, 0, -0.2))), tuple(face + fwd(-100) * 4.0 + Vector((0, 0, -0.2))), tuple(face), tuple(face))
    cam.lens(f0 + 3, 30, 'out')
    cam.lens(f0 + 6, 44, 'out')
    cam.lens(f0 + 12, 44, 'out')
    cam.lens(f0 + 15, 62, 'out')
    cam.shake(f0 + 4, f1, 0.03, 12)
    c.extra = red
    return cam.bind(f0)


def s34(c, f0, f1):
    """'That night, I lock my door,' - close on the lock: his hand turns it."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2_door_gap')
    hide_tree(c.set.parts['dad_photo'], True)                  # it stood between the camera and the lock
    S.show(c.chars, c.leo)
    S.stand(c.leo, (-8.65, 8.25, F2), 90)
    bpy.context.view_layer.update()
    rose = bpy.data.objects['Door.Leo.LockRose'].matrix_world.translation.copy()
    goal = rose + Vector((-0.22, 0, -0.6))                     # hand against the door, top edge at the thumb-turn
    best = None
    for fa in range(70, 165, 5):                                # raise the arm until the hand is at the lock's height
        for sa in (-30, -20, -10, 0):
            c.leo.pose(arm_r=(fa, sa), head=(-6, 0, 0))
            bpy.context.view_layer.update()
            s = abs(hand_tip(c.leo.arm_r).z - goal.z) + 0.004 * abs(sa)
            if best is None or s < best[0]:
                best = (s, fa, sa)
    _, fa, sa = best
    c.leo.pose(arm_r=(fa, sa), head=(-6, 0, 0))
    bpy.context.view_layer.update()
    d = goal - hand_tip(c.leo.arm_r)
    d.z = 0.0
    c.leo.root.location = Vector(c.leo.root.location) + d      # step to the door so the hand lands on the lock
    lock = bpy.data.objects['Door.Leo.LockTurn']
    S.key(lock, 'rotation_euler', f0 + 10, (0, 0, 0), 'smooth')
    S.key(lock, 'rotation_euler', f0 + 22, (0, m.radians(90), 0), 'back')
    S.key(c.leo.parts['arm_r'], 'rotation_euler', f0 + 10, None)
    c.leo.pose(arm_r=(fa, sa, -30))
    S.key(c.leo.parts['arm_r'], 'rotation_euler', f0 + 22, None)
    look.exposure(1.4)
    bpy.context.view_layer.update()
    lp = lock.matrix_world.translation.copy()
    cam = S.Cam('Cam34', (0, 0, 0), (0, 0, 0), lens=34, fstop=2.2)
    aim = rose + Vector((-0.1, 0, -0.3))                       # low, from his right: the turn above the hand, turning
    cam.path(f0, f1, tuple(rose + Vector((-2.1, -2.5, 0.5))), tuple(rose + Vector((-1.85, -2.2, 0.45))), tuple(aim), tuple(aim))
    return cam.bind(f0)


def s35(c, f0, f1):
    """'pull the blanket over my head,' - top down: the shape under the blanket, phone glow leaking out."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    leo_in_bed(c, 'scared', covered=True)
    hide_tree(c.leo.head, True)
    c.phone_light.location = tuple(LEO_HEAD + Vector((0, -0.9, 0.6)))
    S.key(c.phone_light.data, 'energy', f0, 70.0, 'linear')
    S.key(c.phone_light.data, 'energy', f1, 95.0, 'linear')
    edge = temp(c, look.point('PhoneLeak', tuple(LEO_HEAD + Vector((0.0, 0.5, 0.5))), 70.0, '#9fc4ff', 0.4))
    temp(c, sets.B('PhoneSlit', LEO_HEAD.x - 1.6, LEO_HEAD.x + 1.6, 7.0, 7.12, F2 + 3.0, F2 + 3.12,
                   look.emit('PhoneSlitGlow', '#a8c8ff', 3.0), 0.0))          # screen light leaking out under the edge
    look.exposure(1.5)
    cam = S.Cam('Cam35', (0, 0, 0), (0, 0, 0), lens=17, fstop=4.0)
    cam.path(f0, f1, tuple(LEO_HEAD + Vector((1.6, -3.4, 6.3))), tuple(LEO_HEAD + Vector((1.4, -3.0, 6.0))),
             tuple(LEO_HEAD + Vector((0, -2.4, 0))), tuple(LEO_HEAD + Vector((0, -2.2, 0))))
    c.extra = edge
    return cam.bind(f0)


def s36(c, f0, f1):
    """'and wait.' - the dark room, wide; only the clock glows on the nightstand."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    leo_in_bed(c, 'scared', covered=True)
    hide_tree(c.leo.head, True)
    look.exposure(1.2)
    cam = S.Cam('Cam36', (0, 0, 0), (0, 0, 0), lens=17, fstop=5.6)
    cam.path(f0, f1, (-7.4, 1.6, F2 + 8.2), (-7.5, 1.7, F2 + 8.1), (-12.6, 8.0, F2 + 2.4), (-12.6, 8.0, F2 + 2.4), 'linear')
    return cam.bind(f0)


def s37(c, f0, f1):
    """'At three o'clock exactly,' - macro on the clock: 2:59 becomes 3:00."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    clk = c.set.parts['clock']
    clk.show('2:59', f0)
    clk.show('3:00', f0 + int((f1 - f0) * 0.55))
    look.exposure(1.2)
    bpy.context.view_layer.update()
    cp = clk.rt.matrix_world @ Vector((0, -0.5, 0.62))
    out = clk.rt.matrix_world.to_3x3() @ Vector((0, -1, 0))
    cam = S.Cam('Cam37', (0, 0, 0), (0, 0, 0), lens=34, fstop=2.0)
    cam.path(f0, f1, tuple(cp + out * 3.4 + Vector((0, 0, 0.2))), tuple(cp + out * 2.9 + Vector((0, 0, 0.15))), tuple(cp), tuple(cp))
    return cam.bind(f0)


def _knocks(c, frames, amount=0.35):
    leaf = c.set.parts['leo_door']
    for f in frames:
        S.key(leaf, 'rotation_euler', f - 1, (0, 0, 0), 'linear')
        S.key(leaf, 'rotation_euler', f, (0, 0, m.radians(-amount)), 'linear')
        S.key(leaf, 'rotation_euler', f + 2, (0, 0, 0), 'linear')


def s38(c, f0, f1):
    """'someone knocks.' - the door from inside, three knocks, two feet in the light under it. Locked."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2', 'hall2_door_gap')
    for f in c.feet:
        f.hide_render = False
    _knocks(c, (f0 + 3, f0 + 10, f0 + 17))
    look.exposure(1.3)
    cam = S.Cam('Cam38', (0, 0, 0), (0, 0, 0), lens=24, fstop=4.0)
    cam.path(f0, f1, (-11.4, 7.0, F2 + 3.2), (-11.4, 7.0, F2 + 3.2), (-6.3, 7.4, F2 + 3.0), (-6.3, 7.4, F2 + 3.0), 'linear')
    return cam.bind(f0)


def s39(c, f0, f1):
    """'Leo, honey? It's Mom. Open the door.' - (a) the gap: the feet shift; (b) the door strains against the lock."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2', 'hall2_door_gap')
    for f in c.feet:
        f.hide_render = False
    fm = f0 + (f1 - f0) // 2
    S.key(c.feet[0], 'location', f0 + 18, (0, 0, 0), 'smooth')
    S.key(c.feet[0], 'location', f0 + 34, (0.25, -0.2, 0), 'smooth')
    S.key(c.feet[1], 'location', f0 + 24, (0, 0, 0), 'smooth')
    S.key(c.feet[1], 'location', f0 + 40, (0.3, 0.1, 0), 'smooth')
    leaf = c.set.parts['leo_door']
    for i, f in enumerate(range(fm + 8, f1 - 4, 5)):          # someone tries the door
        S.key(leaf, 'rotation_euler', f, (0, 0, m.radians(-0.6 if i % 2 else 0.0)), 'linear')
    look.exposure(1.3)
    cam = S.Cam('Cam39a', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, fm, (-10.6, 7.6, F2 + 0.55), (-9.8, 7.5, F2 + 0.5), (-6.3, 7.4, F2 + 0.2), (-6.3, 7.4, F2 + 0.2))
    cam.bind(f0)
    cam2 = S.Cam('Cam39b', (0, 0, 0), (0, 0, 0), lens=24, fstop=3.2)
    cam2.path(fm, f1, (-9.6, 9.6, F2 + 4.6), (-9.1, 9.3, F2 + 4.4), (-6.3, 7.0, F2 + 3.6), (-6.3, 7.0, F2 + 3.6))
    cam2.bind(fm)
    bpy.context.scene.camera = cam.cam
    return cam


def s40(c, f0, f1):
    """'I don't move,' - extreme close: his eyes over the edge of the blanket."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    leo_in_bed(c, 'terror')
    c.duvet.location = (0, 0.65, 0.0)                           # pulled up over his mouth
    look.exposure(1.5)
    eyes = LEO_HEAD + Vector((0, -0.25, 0.62))
    cam = S.Cam('Cam40', (0, 0, 0), (0, 0, 0), lens=50, fstop=1.8)
    cam.path(f0, f1, tuple(eyes + Vector((0.2, -0.6, 2.4))), tuple(eyes + Vector((0.15, -0.5, 2.1))), tuple(eyes), tuple(eyes))
    return cam.bind(f0)


def s41(c, f0, f1):
    """'and then my phone lights up with a text from Mom:' - the phone glows on his face. Push."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock')
    leo_in_bed(c, 'scared')
    c.duvet.location = (0, 0.2, 0.0)
    c.leo.pose(arm_l=(170, -10), arm_r=(170, -10))             # holding the phone up over his face
    ph = LEO_HEAD + Vector((0, -0.9, 1.8))
    c.phone.location = ph
    c.phone.rotation_euler = (m.radians(180), 0, 0)
    c.phone_light.location = tuple(ph + Vector((0, 0, -0.4)))
    scr = next(n for n in bpy.data.materials['LeoPhone.Screen'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fl = f0 + 8
    S.key(scr.inputs['Emission Strength'], 'default_value', fl - 1, 0.0, 'hold')
    S.key(scr.inputs['Emission Strength'], 'default_value', fl, 3.0, 'linear')
    S.key(c.phone_light.data, 'energy', fl - 1, 0.0, 'hold')
    S.key(c.phone_light.data, 'energy', fl, 40.0, 'linear')
    S.face(c.leo, f0, 'scared')
    S.face(c.leo, fl + 6, 'shocked')
    look.exposure(1.4)
    face = LEO_HEAD + Vector((0, -0.2, 0.62))
    cam = S.Cam('Cam41', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.2)
    cam.path(f0, f1, tuple(face + Vector((2.6, -3.4, 2.6))), tuple(face + Vector((1.8, -2.4, 2.0))), tuple(face), tuple(face))
    return cam.bind(f0)


def s42(c, f0, f1):
    """'Are you awake? Don't leave your room.' - the phone screen, the message bubble pops in."""
    base(c)
    look.world('#05070a', 0.2)
    look.exposure(0.0)
    bub = [bpy.data.objects[n] for n in ('PhoneUI.Bubble', 'PhoneUI.Msg')]
    for o in bub:
        S.key(o, 'scale', f0 + 4, (0.0, 0.0, 0.0), 'hold')
        S.key(o, 'scale', f0 + 5, (0.6, 0.6, 0.6), 'back')
        S.key(o, 'scale', f0 + 11, (1.0, 1.0, 1.0), 'back')
    centre = Vector((0, 0, -300)) + Vector((-0.06 * 6, 0, 0.3 * 6))
    cam = S.Cam('Cam42', (0, 0, 0), (0, 0, 0), lens=40, fstop=4.0)
    cam.path(f0, f1, tuple(centre + Vector((0.4, -13.0, 0.3))), tuple(centre + Vector((0.2, -11.5, 0.2))), tuple(centre), tuple(centre))
    return cam.bind(f0)


def s43(c, f0, f1):
    """'She's in her room,' - Mom in bed, typing on her phone, terrified. Handheld."""
    base(c)
    c.set.use('moon', 'mom_phone', 'mom_blue')
    S.show(c.chars, c.mom)
    S.sit(c.mom, (14.8, 5.4), F2 + 3.25, -90)
    for i, f in enumerate(range(f0, f1 + 1, 4)):              # thumbs typing
        c.mom.pose(arm_l=(72 + (4 if i % 2 else 0), 8), arm_r=(72 + (0 if i % 2 else 4), 8), head=(16, 0, 0))
        for p in ('arm_l', 'arm_r', 'head'):
            S.key(c.mom.parts[p], 'rotation_euler', f, None)
    c.mom.face('terror')
    ph = Vector((14.8, 5.4, F2)) + fwd(-90) * 1.7 + Vector((0, 0, 3.9))
    c.phone.location = ph
    c.phone.rotation_euler = (m.radians(-60), 0, m.radians(-90))
    look.exposure(1.3)
    face = Vector((14.8, 5.4, F2 + 3.25 - 1.5 + 4.6))
    cam = S.Cam('Cam43', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, f1, tuple(face + fwd(-90) * 4.6 + Vector((0, -1.4, 0.2))), tuple(face + fwd(-90) * 4.2 + Vector((0, -1.2, 0.1))), tuple(face), tuple(face))
    cam.shake(f0, f1, 0.06, 2.5)
    return cam.bind(f0)


def s44(c, f0, f1):
    """'so who's at my door?' - the gap again: now the shadow has long, thin legs. Push, shake."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2', 'hall2_door_gap')
    S.show(c.chars, c.sw)
    c.sw.at((-4.6, 7.4, F2), -90)                              # standing right outside, facing the door
    look.exposure(1.3)
    cam = S.Cam('Cam44', (0, 0, 0), (0, 0, 0), lens=30, fstop=2.4)
    cam.path(f0, f1, (-10.8, 7.5, F2 + 0.5), (-9.4, 7.45, F2 + 0.42), (-6.3, 7.4, F2 + 0.2), (-6.3, 7.4, F2 + 0.18))
    cam.shake(f0 + 10, f1, 0.05, 8)
    return cam.bind(f0)


def s45(c, f0, f1):
    """'Leo? I'm scared, let me in.' - (a) low angle: small knocks down low on the door; (b) Leo's frightened eyes."""
    base(c)
    c.set.use('moon', 'leo_blue', 'leo_clock', 'hall2_door_gap')
    fm = f0 + (f1 - f0) // 2
    _knocks(c, (f0 + 8, f0 + 16, f0 + 24, f0 + 36), amount=0.2)
    S.show(c.chars, c.leo)
    lie(c.leo, LEO_HEAD, F2 + 2.8)
    c.duvet.hide_render = False
    c.duvet.location = (0, 0.65, 0.0)
    S.face(c.leo, f0, 'terror')
    S.face(c.leo, fm + 14, 'cry')
    look.exposure(1.3)
    cam = S.Cam('Cam45a', (0, 0, 0), (0, 0, 0), lens=20, fstop=3.2)
    cam.path(f0, fm, (-9.0, 6.2, F2 + 0.35), (-8.7, 6.4, F2 + 0.35), (-6.3, 7.4, F2 + 1.6), (-6.3, 7.4, F2 + 1.5))
    cam.bind(f0)
    eyes = LEO_HEAD + Vector((0, -0.25, 0.62))
    cam2 = S.Cam('Cam45b', (0, 0, 0), (0, 0, 0), lens=45, fstop=1.8)
    cam2.path(fm, f1, tuple(eyes + Vector((1.2, -0.8, 2.2))), tuple(eyes + Vector((1.0, -0.6, 1.9))), tuple(eyes), tuple(eyes))
    cam2.bind(fm)
    bpy.context.scene.camera = cam.cam
    return cam


def s46(c, f0, f1):
    """'Now it sounds like my little sister.' - the sister asleep in her own bed. Drift."""
    base(c)
    c.set.use('moon', 'sis_nightlight', 'sis_blue')
    S.show(c.chars, c.sis)
    c.sis.root.rotation_euler = (m.radians(-90), 0, 0)
    c.sis.root.location = (-15.15, 16.2, F2 + 2.75)
    c.sis.pose(arm_l=(0, 0), arm_r=(0, 0), leg_l=(0, 0), leg_r=(0, 0), head=(0, 0, 0), torso=(0, 0, 0))
    c.sis.face('sleep')
    look.exposure(0.4)
    head = Vector((-15.15, 16.2 + 4.6 * 0.7, F2 + 2.75))
    cam = S.Cam('Cam46', (0, 0, 0), (0, 0, 0), lens=28, fstop=2.4)
    cam.path(f0, f1, tuple(head + Vector((4.4, -4.6, 3.4))), tuple(head + Vector((3.8, -3.8, 3.0))), tuple(head), tuple(head))
    return cam.bind(f0)


# ================================================================ Grandma's living room
def build_grandma():
    c = Ctx()
    c.set = sets.grandma_room()
    c.gm = cast.grandma()
    c.leo = cast.leo()
    c.kr = monsters.krampus()
    c.chars = [c.gm, c.leo, c.kr]
    c.snow = sets.snowfall('Snow', (0, 34, 10), (50, 24, 22), 1500)
    look.area('KrampusRim', (-2.0, 40.0, 9.0), (-2.0, 28.0, 4.0), 9000, 9.0, '#9fb6ff')
    look.area('WindowSpill', (-1.0, 20.5, 6.5), (-2.0, 28.0, 4.5), 3600, 9.0, '#ffc890')
    look.mist(400, 400)
    look.post(bloom=0.28, threshold=1.0, size=0.5, vignette=0.3)
    return c


def gm_base(c):
    S.show(c.chars)
    look.sky('#0b1220', '#3a5078', 0.25, ground='#1a2233')
    c.set.use('fire', 'lamp', 'fill', 'street', 'moon')
    look.exposure(1.3)
    (x, y, z), f = c.set.marks['rocker']
    S.sit(c.gm, (x, y + 0.1), 2.75, f, 0.96)
    return Vector((x, y, 0)), f


def s32(c, f0, f1):
    """'Grandma just whispered,' - two-shot: Grandma in her rocker holds Leo's hand."""
    g, gf = gm_base(c)
    S.show(c.chars, c.gm, c.leo)
    S.stand(c.leo, tuple(g + Vector((3.2, -1.2, 0))), -110)
    c.leo.pose(arm_l=(46, 4), head=(10, 0, 0))
    c.gm.pose(arm_r=(52, 22), arm_l=(30, 6), head=(4, -18, 0))
    c.leo.face('sad')
    S.face(c.gm, f0, 'smile')
    S.idle(c.leo, f0, f1, base=dict(head=(10, 0, 0)), seed=32, amount=0.6)
    S.blinks(c.leo, f0, f1, 'sad', seed=32)
    S.snow_fall(c.snow, f0, f1)
    mid = g + Vector((1.6, -0.6, 4.4))
    cam = S.Cam('Cam32', (0, 0, 0), (0, 0, 0), lens=26, fstop=3.2)
    cam.path(f0, f1, tuple(mid + Vector((1.2, -9.0, 1.0))), tuple(mid + Vector((0.6, -8.2, 0.9))), tuple(mid), tuple(mid))
    return cam.bind(f0)


def s33(c, f0, f1):
    """'Monsters weren't always monsters.' - Grandma's eyes, close; outside the window Krampus stands and stares in."""
    g, gf = gm_base(c)
    S.show(c.chars, c.gm, c.kr)
    c.gm.pose(arm_l=(30, 6), arm_r=(30, 6), head=(-4, 0, 0))
    S.face(c.gm, f0, 'whisper')
    S.face(c.gm, f0 + int((f1 - f0) * 0.75), 'sad')
    face = g + Vector((0, 0, 2.75 - 1.5 * 0.96 + 4.6 * 0.96))
    cam_end = face + fwd(gf) * 3.4 + Vector((0.3, 0, 0.25))
    d = face - cam_end
    x_ray = cam_end.x + d.x * (27.0 - cam_end.y) / d.y            # where her head hides the window at y 27
    c.kr.at((max(-4.0, min(4.0, x_ray - 3.0)), 27.0, 0.0), 0)     # out in the snow beside her head, staring in
    c.kr.face('grin')
    S.snow_fall(c.snow, f0, f1)
    cam = S.Cam('Cam33', (0, 0, 0), (0, 0, 0), lens=32, fstop=2.8)
    cam.path(f0, f1, tuple(face + fwd(gf) * 5.6 + Vector((0.6, 0, 0.4))), tuple(face + fwd(gf) * 3.4 + Vector((0.3, 0, 0.25))),
             tuple(face + Vector((0, 0, 0.3))), tuple(face + Vector((0, 0, 0.15))))
    return cam.bind(f0)


SETS = {
    'house': (build_house, {29: s29, 30: s30, 31: s31, 34: s34, 35: s35, 36: s36, 37: s37, 38: s38, 39: s39, 40: s40,
                            41: s41, 42: s42, 43: s43, 44: s44, 45: s45, 46: s46}),
    'grandma': (build_grandma, {32: s32, 33: s33}),
}
