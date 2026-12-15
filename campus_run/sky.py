"""Procedural Cycles skies in campus coordinates. The skyline is fixed in world space."""
import bpy
from math import radians, sin, cos


def sky(sc, mode):
    """Use a separate environment for camera / reflections and soft ambient fill."""
    if mode not in ('sunset', 'blue'):
        raise ValueError(mode)
    warm = mode == 'sunset'
    if not sc.world:
        sc.world = bpy.data.worlds.new('Campus sky')
    elif sc.world.users > 1:
        sc.world = sc.world.copy()
    world = sc.world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    def node(typ, x, y, label=''):
        n = nt.nodes.new('ShaderNode' + typ)
        n.location = (x, y)
        n.label = label
        return n

    def bind(input_socket, value):
        if hasattr(value, 'is_output'):
            nt.links.new(value, input_socket)
        else:
            input_socket.default_value = value

    def op(kind, a, b, x, y, clamp=False):
        n = node('Math', x, y)
        n.operation = kind
        n.use_clamp = clamp
        bind(n.inputs[0], a)
        bind(n.inputs[1], b)
        return n.outputs[0]

    def vec(kind, a, b, x, y):
        n = node('VectorMath', x, y)
        n.operation = kind
        bind(n.inputs[0], a)
        bind(n.inputs[1], b)
        return n.outputs['Value' if kind == 'DISTANCE' else 'Vector']

    def ramp(v, keys, x, y, label):
        n = node('ValToRGB', x, y, label)
        bind(n.inputs[0], v)
        r = n.color_ramp
        r.interpolation = 'EASE'
        for i, (t, rgb) in enumerate(keys):
            e = r.elements[i] if i < 2 else r.elements.new(t)
            e.position = t
            e.color = (*rgb, 1.0)
        return n.outputs[0]

    def noise(coord, scale, detail, rough, x, y):
        n = node('TexNoise', x, y, 'Wind streaks')
        for name, val in (('Vector',coord), ('Scale',scale), ('Detail',detail),
                          ('Roughness',rough), ('Distortion',.24)):
            bind(n.inputs[name], val)
        return n.outputs[0]

    ray = node('LightPath', 450, 900)
    # NewGeometry.Incoming points towards the camera in a world shader.
    incoming = node('NewGeometry', -1970, 150).outputs['Incoming']
    xyz = node('SeparateXYZ', -1740, 600)
    bind(xyz.inputs[0], incoming)
    height = op('MULTIPLY', xyz.outputs['Z'], -1.69, -1530, 615, True)
    # Keep the horizon luminous, then roll into a crimson/cobalt zenith.
    key = [(0., (1., .33, .175)), (.14, (1., .16, .088)), (.34, (.86, .036, .079)),
           (.68, (.31, .006, .062)), (1., (.057, .003, .042))] if warm else [
           (0., (.875, .31, .155)), (.12, (.52, .176, .238)), (.31, (.08, .092, .255)),
           (.73, (.004, .016, .077)), (1., (.001, .004, .025))]
    base = ramp(height, key, -980, 735, 'Sky gradient')
    wind = vec('MULTIPLY', incoming, (1.15, 1.18, 5.5), -1760, 135)
    n = noise(wind, 3.85, 6.2, .56, -1520, 220)
    grain = noise(wind, 10.2, 4.1, .56, -1520, -202)
    ridges = op('ADD', n, op('MULTIPLY', grain, .26, -1290, -200), -1060, 100)
    bias = op('MULTIPLY', height, .033, -1260, 345)
    cov = op('ADD', ridges, bias, -860, 120)
    mask = ramp(cov, [(.627, (0,)*3),(.671, (.18,)*3),(.694, (.8,)*3),
                      (.747,(1.,)*3)], -580, 215, 'Broken cloud cover')
    key = [(0., (.27, .029, .025)),(.13, (.36, .012, .027)),(.34, (.112, .0018, .025)),
           (.7, (.018, .0007, .015)), (1., (.008, .001, .014))] if warm else [
           (0., (.176, .056, .092)),(.16, (.109, .045, .088)),(.48, (.001, .005, .026)),
           (1., (.0004, .002, .009))]
    shade = ramp(height, key, -570, 507, 'Cloud shadow')
    mix = node('MixRGB', -222, 481, 'Clouds')
    for socket, data in zip(mix.inputs, [mask, base, shade]):
        bind(socket, data)
    color = mix.outputs[0]
    if warm:
        az, alt = radians(18), radians(9)
        d = vec('DISTANCE', incoming, (-sin(az)*cos(alt), -cos(az)*cos(alt), -sin(alt)), -1020, -455)
        key = [(0, (1., .91, .52)), (.033, (1., .91, .52)), (.038, (.39, .236, .106)),
               (.076, (.27, .125, .053)), (.143, (.125, .045, .015)), (.28, (.035, .011, .003)),
               (.55, (0,0,0)), (1., (0,0,0))]
        halo = ramp(d, key, -739, -385, 'Solar disc  /  amber bloom')
        glow = vec('MULTIPLY', halo, (17, 17, 17), -383, -325)
        color = vec('ADD', color, glow, 88, 237)
    vis = node('Background', 670, 232, 'Visible sky')
    bind(vis.inputs[0], color)
    bind(vis.inputs[1], 1.56 if warm else .96)
    amb = node('Background', 705, 477, 'Ambient fill')
    bind(amb.inputs[0], (.46, .233, .222, 1.) if warm else (.142, .174, .36, 1.))
    bind(amb.inputs[1], 1. if warm else .87)
    select = op('MAXIMUM', ray.outputs['Is Camera Ray'], ray.outputs['Is Glossy Ray'], 712, 815)
    mix = node('MixShader', 940, 470)
    for socket, data in zip(mix.inputs, [select, amb.outputs[0], vis.outputs[0]]):
        bind(socket, data)
    out = node('OutputWorld', 1194, 465)
    bind(out.inputs['Surface'], mix.outputs[0])
    return world

