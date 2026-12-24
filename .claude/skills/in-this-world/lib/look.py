"""look.py - small Blender helpers shared by every scene: colours, materials (flat, zones, patterns), lights,
camera, render settings. Blender 5.2, EEVEE."""
import math as m

import bpy
from mathutils import Vector


def srgb(h, a=1.0):
    """'#rrggbb' (sRGB) -> linear RGBA tuple for Blender colour sockets."""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, a)


def _new_mat(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat, False
    mat = bpy.data.materials.new(name)
    return mat, True


def _bsdf(mat):
    nt = mat.node_tree
    return next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def flat(name, color, rough=0.55, metal=0.0, spec=0.35, emit=None, emit_strength=0.0):
    """Plain material (Roblox plastic look by default)."""
    mat, new = _new_mat(name)
    if not new:
        return mat
    b = _bsdf(mat)
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = srgb(emit)
        b.inputs['Emission Strength'].default_value = emit_strength
    return mat


def _coord(nt, space='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs[space], sep.inputs[0])
    return tc, sep


def _mix(nt, fac, a, b):
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    nt.links.new(fac, mx.inputs[0]) if not isinstance(fac, float) else None
    if isinstance(fac, float):
        mx.inputs[0].default_value = fac
    ia = next(s for s in mx.inputs if s.name == 'A' and s.type == 'RGBA')
    ib = next(s for s in mx.inputs if s.name == 'B' and s.type == 'RGBA')
    for sock, v in ((ia, a), (ib, b)):
        if isinstance(v, tuple):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return next(s for s in mx.outputs if s.name == 'Result' and s.type == 'RGBA')


def _band(nt, sep, axis, lo, hi, soft=0.004):
    """1 inside lo..hi on the object axis (X/Y/Z), 0 outside, slightly soft edges."""
    i = 'XYZ'.index(axis)
    a = nt.nodes.new('ShaderNodeMapRange')
    a.inputs['From Min'].default_value, a.inputs['From Max'].default_value = lo - soft, lo + soft
    nt.links.new(sep.outputs[i], a.inputs['Value'])
    b = nt.nodes.new('ShaderNodeMapRange')
    b.inputs['From Min'].default_value, b.inputs['From Max'].default_value = hi + soft, hi - soft
    nt.links.new(sep.outputs[i], b.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    nt.links.new(a.outputs[0], mul.inputs[0])
    nt.links.new(b.outputs[0], mul.inputs[1])
    return mul.outputs[0]


def _pattern(nt, tc, kind, base, p):
    """Returns a colour socket for the pattern on top of base."""
    if kind == 'plaid':                                     # flannel: two crossing stripe sets
        mapn = nt.nodes.new('ShaderNodeMapping')
        nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
        mapn.inputs['Scale'].default_value = (p.get('scale', 3.0),) * 3
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(mapn.outputs[0], sep.inputs[0])
        col = srgb(base)
        out = None
        for idx, (axis_i, color, width) in enumerate(((0, p['c1'], 0.32), (2, p['c1'], 0.32), (0, p['c2'], 0.08), (2, p['c2'], 0.08))):
            fr = nt.nodes.new('ShaderNodeMath')
            fr.operation = 'FRACT'
            add = nt.nodes.new('ShaderNodeMath')
            add.operation = 'ADD'
            add.inputs[1].default_value = 0.5 * (idx // 2)
            nt.links.new(sep.outputs[axis_i], add.inputs[0])
            nt.links.new(add.outputs[0], fr.inputs[0])
            lt = nt.nodes.new('ShaderNodeMath')
            lt.operation = 'LESS_THAN'
            lt.inputs[1].default_value = width
            nt.links.new(fr.outputs[0], lt.inputs[0])
            k = nt.nodes.new('ShaderNodeMath')
            k.operation = 'MULTIPLY'
            k.inputs[1].default_value = 0.55 if idx < 2 else 0.9
            nt.links.new(lt.outputs[0], k.inputs[0])
            out = _mix(nt, k.outputs[0], out if out is not None else col, srgb(color))
        return out
    if kind == 'dots':                                      # pyjama stars / dots
        vor = nt.nodes.new('ShaderNodeTexVoronoi')
        vor.inputs['Scale'].default_value = p.get('scale', 6.0)
        nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
        lt = nt.nodes.new('ShaderNodeMath')
        lt.operation = 'LESS_THAN'
        lt.inputs[1].default_value = p.get('size', 0.16)
        nt.links.new(vor.outputs['Distance'], lt.inputs[0])
        return _mix(nt, lt.outputs[0], srgb(base), srgb(p['c1']))
    if kind == 'noise':                                     # concrete, bark, fur, bone
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = p.get('scale', 6.0)
        nz.inputs['Detail'].default_value = p.get('detail', 6.0)
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = p.get('lo', 0.35)
        ramp.color_ramp.elements[1].position = p.get('hi', 0.65)
        ramp.color_ramp.elements[0].color = srgb(base)
        ramp.color_ramp.elements[1].color = srgb(p['c1'])
        nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
        return ramp.outputs[0]
    if kind == 'brick':                                     # bricks, wood planks, siding, tiles, shingles
        # p: c1, c2 (alternating brick colours), mortar, w (brick length, studs), h (row height), gap (mortar width),
        #    plane 'xy' | 'xz' | 'yz' (which object axes the pattern lies on), offset (0.5 = staggered), bias
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs[p.get('space', 'Object')], sep.inputs[0])
        cmb = nt.nodes.new('ShaderNodeCombineXYZ')
        a, b = {'xy': (0, 1), 'xz': (0, 2), 'yz': (1, 2), 'zx': (2, 0), 'zy': (2, 1)}[p.get('plane', 'xy')]
        nt.links.new(sep.outputs[a], cmb.inputs[0])
        nt.links.new(sep.outputs[b], cmb.inputs[1])
        br = nt.nodes.new('ShaderNodeTexBrick')
        br.offset = p.get('offset', 0.5)
        nt.links.new(cmb.outputs[0], br.inputs['Vector'])
        br.inputs['Color1'].default_value = srgb(p.get('c1', base))
        br.inputs['Color2'].default_value = srgb(p.get('c2', base))
        br.inputs['Mortar'].default_value = srgb(p.get('mortar', '#2a2522'))
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = p.get('gap', 0.04)
        br.inputs['Mortar Smooth'].default_value = p.get('smooth', 0.2)
        br.inputs['Bias'].default_value = p.get('bias', 0.0)
        br.inputs['Brick Width'].default_value = p.get('w', 2.0)
        br.inputs['Row Height'].default_value = p.get('h', 0.6)
        col = br.outputs['Color']
        if p.get('grain'):                                  # faint wood grain / grime on top
            nz = nt.nodes.new('ShaderNodeTexNoise')
            nz.inputs['Scale'].default_value = p.get('grain_scale', 3.0)
            nz.inputs['Detail'].default_value = 4.0
            nt.links.new(cmb.outputs[0], nz.inputs['Vector'])
            k = nt.nodes.new('ShaderNodeMath')
            k.operation = 'MULTIPLY'
            k.inputs[1].default_value = p['grain']
            nt.links.new(nz.outputs['Fac'], k.inputs[0])
            col = _mix(nt, k.outputs[0], col, srgb(p.get('grain_color', '#000000')))
        return col
    if kind == 'checker':                                   # school floor tiles
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        cmb = nt.nodes.new('ShaderNodeCombineXYZ')
        a, b = {'xy': (0, 1), 'xz': (0, 2), 'yz': (1, 2)}[p.get('plane', 'xy')]
        nt.links.new(sep.outputs[a], cmb.inputs[0])
        nt.links.new(sep.outputs[b], cmb.inputs[1])
        ch = nt.nodes.new('ShaderNodeTexChecker')
        ch.inputs['Scale'].default_value = 1.0 / p.get('size', 2.0)
        ch.inputs['Color1'].default_value = srgb(base)
        ch.inputs['Color2'].default_value = srgb(p['c1'])
        nt.links.new(cmb.outputs[0], ch.inputs['Vector'])
        return ch.outputs['Color']
    if kind == 'knit':                                      # cardigan / sweater ribs
        wave = nt.nodes.new('ShaderNodeTexWave')
        wave.inputs['Scale'].default_value = p.get('scale', 14.0)
        wave.wave_type = 'BANDS'
        wave.bands_direction = 'X'
        nt.links.new(tc.outputs['Object'], wave.inputs['Vector'])
        k = nt.nodes.new('ShaderNodeMath')
        k.operation = 'MULTIPLY'
        k.inputs[1].default_value = 0.25
        nt.links.new(wave.outputs['Fac'], k.inputs[0])
        return _mix(nt, k.outputs[0], srgb(base), srgb(p['c1']))
    raise ValueError(kind)


def zones(name, base, zone_list=(), pattern=None, rough=0.6, spec=0.3, bump=0.0, space='Object', metal=0.0):
    """Material = base colour (or a pattern) with colour zones on object axes, e.g. a sleeve that ends at the elbow,
    shoes at the bottom of a leg, a pants band at the bottom of the torso.
    zone_list: [(axis, lo, hi, '#color'), ...] applied in order (later wins). pattern: (kind, params) or None.
    space='Generated' measures the zones in 0..1 of each object's bounding box (one material for many sizes)."""
    mat, new = _new_mat(name)
    if not new:
        return mat
    nt = mat.node_tree
    b = _bsdf(mat)
    b.inputs['Metallic'].default_value = metal
    tc, sep = _coord(nt, space)
    col = _pattern(nt, tc, pattern[0], base, pattern[1]) if pattern else srgb(base)
    for axis, lo, hi, color in zone_list:
        col = _mix(nt, _band(nt, sep, axis, lo, hi), col, srgb(color))
    if isinstance(col, tuple):
        b.inputs['Base Color'].default_value = col
    else:
        nt.links.new(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if bump:
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 18.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return mat


def glass(name, tint='#b8c8d8', alpha=0.1, rough=0.04, frost=0.0, frost_color='#e8f0fa'):
    """Window glass: mostly see-through, a little reflective. frost > 0 adds icy patches that grow from the bottom
    edge (object z, so give each pane its own object origin at the centre)."""
    mat, new = _new_mat(name)
    if not new:
        return mat
    nt = mat.node_tree
    b = _bsdf(mat)
    b.inputs['Base Color'].default_value = srgb(tint)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.35
    b.inputs['Alpha'].default_value = alpha
    if frost:
        tc, sep = _coord(nt, 'Generated')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 9.0
        nz.inputs['Detail'].default_value = 8.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        edge = nt.nodes.new('ShaderNodeMapRange')               # 1 at the bottom of the pane, 0 from 60 % up
        edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.6, 0.0
        nt.links.new(sep.outputs[2], edge.inputs['Value'])
        side = nt.nodes.new('ShaderNodeMath')                    # plus a little from the sides
        side.operation = 'PINGPONG'
        side.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[0], side.inputs[0])
        sd = nt.nodes.new('ShaderNodeMapRange')
        sd.inputs['From Min'].default_value, sd.inputs['From Max'].default_value = 0.12, 0.0
        nt.links.new(side.outputs[0], sd.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMath')
        mx.operation = 'MAXIMUM'
        nt.links.new(edge.outputs[0], mx.inputs[0])
        nt.links.new(sd.outputs[0], mx.inputs[1])
        add = nt.nodes.new('ShaderNodeMath')
        add.operation = 'ADD'
        nt.links.new(mx.outputs[0], add.inputs[0])
        nt.links.new(nz.outputs['Fac'], add.inputs[1])
        thr = nt.nodes.new('ShaderNodeMapRange')
        thr.inputs['From Min'].default_value, thr.inputs['From Max'].default_value = 0.85, 1.25
        nt.links.new(add.outputs[0], thr.inputs['Value'])
        k = nt.nodes.new('ShaderNodeMath')
        k.operation = 'MULTIPLY'
        k.inputs[1].default_value = frost
        nt.links.new(thr.outputs[0], k.inputs[0])
        nt.links.new(_mix(nt, k.outputs[0], srgb(tint), srgb(frost_color)), b.inputs['Base Color'])
        al = nt.nodes.new('ShaderNodeMath')
        al.operation = 'MULTIPLY_ADD'
        al.inputs[1].default_value = 0.8
        al.inputs[2].default_value = alpha
        nt.links.new(k.outputs[0], al.inputs[0])
        nt.links.new(al.outputs[0], b.inputs['Alpha'])
        ro = nt.nodes.new('ShaderNodeMath')
        ro.operation = 'MULTIPLY_ADD'
        ro.inputs[1].default_value = 0.6
        ro.inputs[2].default_value = rough
        nt.links.new(k.outputs[0], ro.inputs[0])
        nt.links.new(ro.outputs[0], b.inputs['Roughness'])
    for attr, val in (('surface_render_method', 'DITHERED'), ('use_transparent_shadow', True)):
        try:
            setattr(mat, attr, val)
        except (AttributeError, TypeError):
            pass
    return mat


def one_way_glow(name, color, strength=2.5, alpha=0.85):
    """Glows only when seen from behind its normal (outside a lit window), invisible from the front (inside the
    room). Use on a single-sided plane whose normal points into the room."""
    mat, new = _new_mat(name)
    if not new:
        return mat
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    tr1 = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr2 = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = srgb(color)
    em.inputs['Strength'].default_value = strength
    glow = nt.nodes.new('ShaderNodeMixShader')
    glow.inputs[0].default_value = alpha
    nt.links.new(tr2.outputs[0], glow.inputs[1])
    nt.links.new(em.outputs[0], glow.inputs[2])
    side = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], side.inputs[0])
    nt.links.new(tr1.outputs[0], side.inputs[1])
    nt.links.new(glow.outputs[0], side.inputs[2])
    nt.links.new(side.outputs[0], out.inputs['Surface'])
    mat.use_backface_culling = False
    for attr, val in (('surface_render_method', 'DITHERED'), ('use_transparent_shadow', True)):
        try:
            setattr(mat, attr, val)
        except (AttributeError, TypeError):
            pass
    return mat


def emit(name, color, strength=4.0):
    """Pure glow (Roblox 'Neon'): lamp bulbs, lit windows of houses without interiors, flames, the moon."""
    mat, new = _new_mat(name)
    if not new:
        return mat
    b = _bsdf(mat)
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Emission Color'].default_value = srgb(color)
    b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = 0.9
    return mat


# ---------------------------------------------------------------- lights, camera, world, render
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = d.to_track_quat('-Z', 'Y')


def area(name, loc, target, energy, size, color='#ffffff', size_y=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = srgb(color)[:3]
    data.shape = 'RECTANGLE' if size_y else 'SQUARE'
    data.size = size
    if size_y:
        data.size_y = size_y
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def sun(name, direction, energy, color='#ffffff', angle=2.0):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = energy
    data.color = srgb(color)[:3]
    data.angle = m.radians(angle)
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector(direction).to_track_quat('-Z', 'Y')
    return o


def spot(name, loc, target, energy, angle=15.0, blend=0.3, color='#ffffff', radius=0.2):
    """A narrow spot: lights one thing (a creature on a roof) without washing the whole set."""
    data = bpy.data.lights.new(name, 'SPOT')
    data.energy = energy
    data.color = srgb(color)[:3]
    data.spot_size = m.radians(angle)
    data.spot_blend = blend
    data.shadow_soft_size = radius
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    return o


def point(name, loc, energy, color='#ffffff', radius=0.1):
    data = bpy.data.lights.new(name, 'POINT')
    data.energy = energy
    data.color = srgb(color)[:3]
    data.shadow_soft_size = radius
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def camera(loc, target, lens=35, name='Cam', ortho=None, dof=None):
    """dof = f-stop (focus on the target) or (focus distance, f-stop). Our sensor is 24 mm high, so f/2-f/4 gives
    the soft game-shader background of the references."""
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.sensor_fit = 'VERTICAL'
    data.sensor_height = 24
    if ortho:
        data.type = 'ORTHO'
        data.ortho_scale = ortho
    data.clip_start, data.clip_end = 0.05, 2000
    if dof:
        dist, fstop = dof if isinstance(dof, tuple) else ((Vector(target) - Vector(loc)).length, dof)
        data.dof.use_dof = True
        data.dof.focus_distance = dist
        data.dof.aperture_fstop = fstop
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    look_at(o, target)
    bpy.context.scene.camera = o
    return o


def world(color='#30343c', strength=1.0):
    w = bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = srgb(color)
    bg.inputs['Strength'].default_value = strength
    return w


def sky(zenith='#0b1220', horizon='#33476a', strength=1.0, ground='#1a2233'):
    """Night or day sky: a gradient from the horizon to the top (it also lights the scene softly)."""
    w = bpy.data.worlds.new('Sky')
    bpy.context.scene.world = w
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.42, srgb(ground)
    els[1].position, els[1].color = 1.0, srgb(zenith)
    e = els.new(0.5)
    e.color = srgb(horizon)
    e2 = els.new(0.62)
    e2.color = _lerp(srgb(horizon), srgb(zenith), 0.55)
    mr = nt.nodes.new('ShaderNodeMapRange')                  # direction z -1..1 -> 0..1
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -1.0, 1.0
    nt.links.new(sep.outputs[2], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w


def _lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def mist(start=20.0, depth=200.0, falloff='QUADRATIC'):
    """Distance fog for post(): the scene's mist pass (0 near, 1 at start+depth)."""
    scn = bpy.context.scene
    scn.view_layers[0].use_pass_mist = True
    ms = scn.world.mist_settings
    ms.start, ms.depth, ms.falloff = start, depth, falloff


def post(bloom=0.25, threshold=1.0, size=0.55, vignette=0.25, saturation=1.0, lift=None, gain=None,
         fog=None, fog_amount=0.6):
    """Compositor: distance fog (needs mist()), bloom, colour balance, saturation, vignette. Blender 5.x API."""
    scn = bpy.context.scene
    ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree')
    scn.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = ng.nodes, ng.links
    rl = N.new('CompositorNodeRLayers')
    out = N.new('NodeGroupOutput')
    img = rl.outputs['Image']

    def mix(fac, a, b, blend='MIX'):
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = blend
        f = next(s for s in mx.inputs if s.name == 'Factor' and s.type == 'VALUE')
        sa = next(s for s in mx.inputs if s.name == 'A' and s.type == 'RGBA')
        sb = next(s for s in mx.inputs if s.name == 'B' and s.type == 'RGBA')
        for sock, v in ((f, fac), (sa, a), (sb, b)):
            if isinstance(v, (float, int)):
                sock.default_value = v
            elif isinstance(v, tuple):
                sock.default_value = v
            else:
                L.new(v, sock)
        return next(s for s in mx.outputs if s.name == 'Result' and s.type == 'RGBA')

    if fog:
        k = N.new('ShaderNodeMath')
        k.operation = 'MULTIPLY'
        k.inputs[1].default_value = fog_amount
        L.new(rl.outputs['Mist'], k.inputs[0])
        img = mix(k.outputs[0], img, srgb(fog))
    if bloom:
        g = N.new('CompositorNodeGlare')
        g.inputs['Type'].default_value = 'Bloom'
        g.inputs['Quality'].default_value = 'High'
        g.inputs['Threshold'].default_value = threshold
        g.inputs['Strength'].default_value = bloom
        g.inputs['Size'].default_value = size
        L.new(img, g.inputs['Image'])
        img = g.outputs['Image']
    if gain:                                                 # tint / dim the highlights (white = no change)
        cb = N.new('CompositorNodeColorBalance')
        try:
            cb.inputs['Type'].default_value = 'Lift/Gamma/Gain'
        except Exception:
            pass
        for s in cb.inputs:
            if s.name.startswith('Gain') and s.type == 'RGBA':
                s.default_value = srgb(gain)
                break
        L.new(img, cb.inputs['Image'])
        img = cb.outputs['Image']
    if lift:                                                 # raise the blacks toward a colour (flashback haze)
        img = mix(1.0, img, srgb(lift), 'ADD')
    if saturation != 1.0:
        hs = N.new('CompositorNodeHueSat')
        hs.inputs['Saturation'].default_value = saturation
        L.new(img, hs.inputs['Image'])
        img = hs.outputs['Image']
    if vignette:
        em = N.new('CompositorNodeEllipseMask')
        em.inputs['Size'].default_value = (1.2, 1.05)
        bl = N.new('CompositorNodeBlur')
        bl.inputs['Size'].default_value = (260, 260)
        L.new(em.outputs['Mask'], bl.inputs['Image'])
        img = mix(vignette, img, bl.outputs['Image'], 'MULTIPLY')
    L.new(img, out.inputs[0])
    return ng


def exposure(stops):
    bpy.context.scene.view_settings.exposure = stops


def render(w=1080, h=1920, samples=32, view='Khronos PBR Neutral', exposure=0.0):
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_EEVEE'
    scn.render.fps = 30
    scn.render.resolution_x, scn.render.resolution_y = w, h
    scn.render.resolution_percentage = 100
    ee = scn.eevee
    ee.taa_render_samples = samples
    ee.use_shadows = True
    ee.use_raytracing = True
    ee.ray_tracing_method = 'SCREEN'
    ee.use_fast_gi = True
    scn.view_settings.view_transform = view
    scn.view_settings.exposure = exposure
    scn.render.image_settings.file_format = 'PNG'
    scn.render.image_settings.color_mode = 'RGB'
    return scn


def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.images):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
