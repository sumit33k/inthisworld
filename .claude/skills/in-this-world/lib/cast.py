"""cast.py - the people of "The Hunting Card", built from r6.py. Every function returns an R6 you can pose and give
faces. Colours are chosen so the red cap is the only strong red in the cast (it has to pop in the dark)."""
import bpy

from . import look, r6

RED_CAP = '#c8242b'


def leo(loc=(0, 0, 0), facing=0.0, scale=1.0, name='Leo'):
    skin = '#ecc49c'
    t, arms, legs = r6.shirt_mats(name, 'hoodie', '#2b3f6b', '#22345a', pants='#5d6472', shoes='#eeeeea', skin=skin)
    c = r6.R6(name, skin, 'leo', t, arms, legs, scale, loc, facing)
    r6.hood(c, '#2b3f6b')
    r6.hair_messy(look.flat(name + '.Hair', '#5a3a22', rough=0.7), c.head, name + '.Hair')
    return c


def little_leo(loc=(0, 0, 0), facing=0.0, scale=0.74, name='LittleLeo', outfit='pajamas'):
    """outfit 'pajamas' (the flashback night) or 'summer' (yellow tee and shorts, the photo on the desk)."""
    skin = '#ecc49c'
    if outfit == 'summer':
        t, arms, legs = r6.shirt_mats(name, 'tee', '#f2c14a', pants='#4a6fa5', shoes='#e9e6df', skin=skin)
    else:
        t, arms, legs = r6.shirt_mats(name, 'pajamas', '#5aa86a', '#dff3d8', skin=skin)
    c = r6.R6(name, skin, 'little_leo', t, arms, legs, scale, loc, facing)
    r6.hair_messy(look.flat(name + '.Hair', '#6b4428', rough=0.7), c.head, name + '.Hair')
    return c


def dad(loc=(0, 0, 0), facing=0.0, scale=1.06, name='Dad', cap=True):
    skin = '#ddae86'
    t, arms, legs = r6.shirt_mats(name, 'flannel', '#3f6275', '#1d2b33', pants='#35496e', shoes='#5a3b25', skin=skin)
    c = r6.R6(name, skin, 'dad', t, arms, legs, scale, loc, facing)
    r6.collar(c, '#3f6275')
    r6.hair_short(look.flat(name + '.Hair', '#2f2017', rough=0.7), c.head, name + '.Hair')
    if cap:
        c.cap = r6.red_cap(c.head, name + '.RedCap', RED_CAP)
    return c


def mom(loc=(0, 0, 0), facing=0.0, scale=1.0, name='Mom'):
    skin = '#f0c8a6'
    t, arms, legs = r6.shirt_mats(name, 'cardigan', '#e6d8bd', '#f6efe2', pants='#3a3f52', shoes='#2a2a2e', skin=skin, inner='#7d9cc4')
    c = r6.R6(name, skin, 'mom', t, arms, legs, scale, loc, facing)
    r6.buttons(c, '#b9a37e')
    r6.hair_ponytail(look.flat(name + '.Hair', '#3b2417', rough=0.65), c.head, name + '.Hair', tie='#7d9cc4')
    return c


def sister(loc=(0, 0, 0), facing=0.0, scale=0.7, name='Sister'):
    skin = '#f4d2b2'
    t, arms, legs = r6.shirt_mats(name, 'pajamas', '#ffd34d', '#ffffff', skin=skin)
    c = r6.R6(name, skin, 'sister', t, arms, legs, scale, loc, facing)
    r6.hair_pigtails(look.flat(name + '.Hair', '#a66a3a', rough=0.65), c.head, name + '.Hair', band='#ff6fa0')
    return c


def grandma(loc=(0, 0, 0), facing=0.0, scale=0.96, name='Grandma'):
    skin = '#efcfb6'
    t, arms, legs = r6.shirt_mats(name, 'cardigan', '#d98fa6', '#f3c6d3', pants='#5f5068', shoes='#3a2c2a', skin=skin, inner='#fbf6ee')
    c = r6.R6(name, skin, 'grandma', t, arms, legs, scale, loc, facing)
    r6.buttons(c, '#fbf6ee')
    r6.robe_skirt(c, '#5f5068', belt='#5f5068')
    r6.hair_bun(look.flat(name + '.Hair', '#cdcac6', rough=0.6), c.head, name + '.Hair')
    r6.glasses(c.head, name + '.Glasses')
    return c


def mia(loc=(0, 0, 0), facing=0.0, scale=0.98, name='Mia'):
    skin = '#c68b62'
    t, arms, legs = r6.shirt_mats(name, 'jacket', '#e8742c', '#f4f1ea', pants='#2a2a33', shoes='#f2f2ee', skin=skin)
    c = r6.R6(name, skin, 'mia', t, arms, legs, scale, loc, facing)
    r6.backpack(c, '#2f7fd1', '#1d3e66')
    r6.hair_bob(look.flat(name + '.Hair', '#7d4bc4', rough=0.6), c.head, name + '.Hair')
    return c


def neighbor(loc=(0, 0, 0), facing=0.0, scale=1.04, name='Neighbor'):
    skin = '#e6bd98'
    t, arms, legs = r6.shirt_mats(name, 'robe', '#7a3b3b', '#6a3030', pants='#4a4a52', shoes='#7a5a3a', skin=skin, inner='#efece4')
    c = r6.R6(name, skin, 'neighbor', t, arms, legs, scale, loc, facing)
    r6.robe_skirt(c, '#7a3b3b', belt='#5a2a2a')
    r6.hair_horseshoe(look.flat(name + '.Hair', '#8e8781', rough=0.7), c.head, name + '.Hair')
    return c


def old_man(loc=(0, 0, 0), facing=0.0, scale=1.0, name='OldMan'):
    """A townsman Grandma helps across the street: brown cardigan, grey horseshoe hair, glasses, a cane."""
    skin = '#e9c4a2'
    t, arms, legs = r6.shirt_mats(name, 'cardigan', '#7a5a3a', '#a07a52', pants='#4a4f5a', shoes='#2a2420', skin=skin, inner='#e9e4d8')
    c = r6.R6(name, skin, 'neighbor', t, arms, legs, scale, loc, facing)
    r6.buttons(c, '#e9e4d8')
    r6.hair_horseshoe(look.flat(name + '.Hair', '#d8d4cf', rough=0.7), c.head, name + '.Hair')
    r6.glasses(c.head, name + '.Glasses')
    c.cane = r6.cyl(name + '.Cane', 0.09, 1.75, (-0.5, -0.35, -2.8), look.flat('Cane', '#3a2a1e', rough=0.6), 10, parent=c.arm_r)
    return c


def burglar_legs(name='BurglarLegs', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Only the burglar's legs: black trousers and white sneakers kicking out of Krampus' sack.
    Returns (root, leg_l, leg_r); legs pivot at the hip, pointing up out of the sack."""
    import math as m
    pants = look.zones(name + '.Pants', '#1c1d22', [('Z', 1.55, 2.05, '#f2f2ee')], rough=0.8)
    root = bpy.data.objects.new(name, None)
    r6.link(root, parent)
    root.location = loc
    root.rotation_euler = [m.radians(a) for a in rot]
    legs = []
    for s in (-1, 1):
        legs.append(r6.box(f'{name}.Leg{s}', (0.9, 0.9, 2.0), (s * 0.48, 0, 1.0), pants, 0.1, 4, (s * 0.48, 0, 0), root))
    return root, legs[0], legs[1]


PEOPLE = dict(leo=leo, little_leo=little_leo, dad=dad, mom=mom, sister=sister, grandma=grandma, mia=mia, neighbor=neighbor)
