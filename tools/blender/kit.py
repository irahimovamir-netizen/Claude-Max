"""Shared Blender kit: primitives, worn PBR materials, atlas baking, glTF export.

Convention: metres, Z up, models face +Y (becomes -Z in Godot).
"""
import math, os
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
R = math.radians


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


# ---------------------------------------------------------------- geometry
def obj(name, V, F, mat, smooth=35, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if uv is not None:
        me.uv_layers.new(name='src').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    sm(ob, smooth)
    return ob


def sm(ob, ang=35):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = ang > 0
    if ang < 180:
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < R(ang)
    bm.to_mesh(me)
    bm.free()


def _fin(bm, name, mat, loc, rot, bevel, seg, smooth=35, taper=None):
    if bevel:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > R(28)]
        bmesh.ops.bevel(bm, geom=ed, offset=bevel, segments=seg, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Translation(loc) @ rotm(rot))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    sm(ob, smooth)
    return ob


def rotm(r):
    if isinstance(r, Matrix):
        return r.to_4x4()
    return Matrix.Rotation(R(r[2]), 4, 'Z') @ Matrix.Rotation(R(r[1]), 4, 'Y') @ Matrix.Rotation(R(r[0]), 4, 'X')


def box(mat, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.01, seg=1, name='box'):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    return _fin(bm, name, mat, loc, rot, min(bevel, min(size) * .45), seg)


def cyl(mat, r, h, loc=(0, 0, 0), axis='z', n=20, r2=None, bevel=0., rot=None, name='cyl'):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    q = rot if rot is not None else {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis]
    return _fin(bm, name, mat, loc, q, bevel, 1, 40)


def rod(mat, a, b, r, n=10, r2=None, name='rod'):
    a, b = Vector(a), Vector(b)
    d = b - a
    return cyl(mat, r, d.length, (a + b) / 2, n=n, r2=r2, rot=d.to_track_quat('Z', 'Y').to_matrix(), name=name)


def lathe(mat, prof, loc=(0, 0, 0), axis='z', n=24, smooth=35, name='lathe', scale=(1, 1, 1)):
    """prof: list of (radius, height)."""
    V, F = [], []
    for r, h in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            V.append((r * math.cos(a) * scale[0], r * math.sin(a) * scale[1], h * scale[2]))
    for j in range(len(prof) - 1):
        for i in range(n):
            k = (i + 1) % n
            F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    ob = obj(name, V, F, mat, smooth)
    weld(ob)
    q = {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis]
    ob.data.transform(Matrix.Translation(loc) @ rotm(q))
    return ob


def weld(ob, d=1e-5):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=d)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def prism(mat, pts, t, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.008, seg=1, name='prism', smooth=35):
    """Extrude a 2D polygon (x,y) along z by t, centred."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, -t / 2)) for x, y in pts]
    f = bm.faces.new(vs)
    e = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in e['geom']:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z += t
    return _fin(bm, name, mat, loc, rot, bevel, seg, smooth)


# rotation that maps polygon (x,y)->(world y, world z), extrusion -> world x
SIDE = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))
# polygon (x,y)->(world x, world z), extrusion -> world y
FRONT = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))


def hull(mat, pts, bevel=.02, seg=2, name='hull', smooth=35, loc=(0, 0, 0)):
    """Convex solid from points: used for armour plates and cast shapes."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=R(2), verts=bm.verts, edges=bm.edges)
    return _fin(bm, name, mat, loc, (0, 0, 0), bevel, seg, smooth)


def loft(mat, rings, closed=True, caps=True, smooth=60, name='loft'):
    n = len(rings[0])
    V = [tuple(p) for r in rings for p in r]
    F = []
    for j in range(len(rings) - 1):
        for i in range(n if closed else n - 1):
            k = (i + 1) % n
            F.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    if caps and closed:
        F.append(tuple(range(n))[::-1])
        F.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    ob = obj(name, V, F, mat, smooth)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    sm(ob, smooth)
    return ob


def tube(mat, path, r, n=8, closed=False, name='tube', flat=1.0):
    P = [Vector(p) for p in path]
    rings = []
    m = len(P)
    up = Vector((0, 0, 1))
    for i in range(m):
        a = P[(i - 1) % m] if closed or i else P[0]
        b = P[(i + 1) % m] if closed or i < m - 1 else P[-1]
        t = (b - a).normalized()
        s = t.cross(up)
        if s.length < .05:
            s = t.cross(Vector((0, 1, 0)))
        s.normalize()
        u = s.cross(t)
        rr = r[i] if isinstance(r, (list, tuple, np.ndarray)) else r
        rings.append([P[i] + (s * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n) * flat) * rr for k in range(n)])
    if closed:
        rings.append(rings[0])
    return loft(mat, rings, caps=not closed, smooth=70, name=name)


def grid(mat, nx, ny, fn, name='grid', smooth=60, thick=0):
    V = [fn(i / (nx - 1), j / (ny - 1)) for j in range(ny) for i in range(nx)]
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    ob = obj(name, V, F, mat, smooth)
    if thick:
        solid(ob, thick)
    return ob


def solid(ob, t):
    m = ob.modifiers.new('s', 'SOLIDIFY')
    m.thickness = t
    apply(ob)


def apply(ob):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    return ob


def xf(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    m = Matrix.Translation(loc) @ rotm(rot)
    if scale:
        m = m @ Matrix.Diagonal((*scale, 1))
    ob.data.transform(m)
    if scale and scale[0] * scale[1] * scale[2] < 0:
        ob.data.flip_normals()
    return ob


def dup(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    o = ob.copy()
    o.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(o)
    return xf(o, loc, rot, scale)


def mirror(ob):
    return dup(ob, scale=(-1, 1, 1))


def both(fn, *a, **k):
    o = fn(*a, **k)
    return [o, mirror(o)]


def join(obs, name='joined'):
    obs = [o for o in obs if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o


def everything():
    return [o for o in bpy.context.scene.objects if o.type == 'MESH']


def bolts(mat, pts, r=.012, h=.008, normal=(0, 0, 1), n=6):
    q = Vector(normal).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bm = bmesh.new()
    for p in pts:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r * .75, depth=h, matrix=Matrix.Translation(p) @ q)
    me = bpy.data.meshes.new('bolts')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('bolts', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def line(a, b, n):
    a, b = np.array(a, float), np.array(b, float)
    return [tuple(a + (b - a) * i / (n - 1)) for i in range(n)]


def roughen(ob, amp, scale, seed=0, axis=None):
    """Displace vertices with noise so nothing is perfectly straight."""
    from mathutils import noise
    for v in ob.data.vertices:
        p = v.co * scale + Vector((seed * 7.1, seed * 3.3, seed))
        d = noise.noise_vector(p) * amp
        if axis is not None:
            d = Vector([d[i] if i in axis else 0 for i in range(3)])
        v.co += d
    return ob


def subdiv(ob, cuts):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=cuts, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


# ---------------------------------------------------------------- materials
_mats = {}


class G:
    """Tiny shader-graph helper."""

    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = s.t.nodes['Principled BSDF']
        s.geo = s.n('ShaderNodeNewGeometry')
        s.pos = s.geo.outputs['Position']
        s.ao_ = None

    def n(s, typ, **k):
        x = s.t.nodes.new(typ)
        for a, v in k.items():
            setattr(x, a, v)
        return x

    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, sock)
        elif v is not None:
            if sock.type == 'RGBA' and len(v) == 3:
                v = (*v, 1)
            sock.default_value = v

    def math(s, op, a, b=None, c=None):
        x = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                s.put(x.inputs[i], v)
        return x.outputs[0]

    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def add(s, a, b): return s.math('ADD', a, b)
    def mx(s, a, b): return s.math('MAXIMUM', a, b)

    def ramp(s, x, a, b, lo=0., hi=1.):
        r = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((x, a, b, lo, hi)):
            s.put(r.inputs[i], v)
        return r.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        r = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.put(r.inputs[0], f)
        s.put(r.inputs[6], a)
        s.put(r.inputs[7], b)
        return r.outputs[2]

    def noise(s, scale, detail=5, rough=.6, stretch=None, co=None, dist=0.):
        co = co or s.pos
        if stretch:
            vm = s.n('ShaderNodeVectorMath', operation='MULTIPLY')
            s.put(vm.inputs[0], co)
            vm.inputs[1].default_value = stretch
            co = vm.outputs[0]
        r = s.n('ShaderNodeTexNoise')
        s.put(r.inputs['Vector'], co)
        r.inputs['Scale'].default_value = scale
        r.inputs['Detail'].default_value = detail
        r.inputs['Roughness'].default_value = rough
        r.inputs['Distortion'].default_value = dist
        return r.outputs[0]

    def voro(s, scale, feature='F1', out=0, co=None):
        r = s.n('ShaderNodeTexVoronoi', feature=feature)
        s.put(r.inputs['Vector'], co or s.pos)
        r.inputs['Scale'].default_value = scale
        return r.outputs[out]

    def xyz(s, v=None):
        r = s.n('ShaderNodeSeparateXYZ')
        s.put(r.inputs[0], v or s.pos)
        return r.outputs

    def img(s, path, uv='src', cs='sRGB'):
        t = s.n('ShaderNodeTexImage')
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = cs
        u = s.n('ShaderNodeUVMap', uv_map=uv)
        s.t.links.new(u.outputs[0], t.inputs[0])
        return t.outputs[0]

    def ao(s, d=.25):
        r = s.n('ShaderNodeAmbientOcclusion', samples=3)
        r.inputs['Distance'].default_value = d
        return r.outputs[1]

    def edge(s, r=.012):
        bv = s.n('ShaderNodeBevel', samples=4)
        bv.inputs[0].default_value = r
        vm = s.n('ShaderNodeVectorMath', operation='DOT_PRODUCT')
        s.put(vm.inputs[0], bv.outputs[0])
        s.put(vm.inputs[1], s.geo.outputs['Normal'])
        return s.ramp(vm.outputs['Value'], .995, .86)

    def up(s): return s.xyz(s.geo.outputs['Normal'])[2]

    def bump(s, h, strength=.4, dist=.01, normal=None):
        r = s.n('ShaderNodeBump')
        r.inputs['Strength'].default_value = strength
        r.inputs['Distance'].default_value = dist
        s.put(r.inputs['Height'], h)
        if normal:
            s.put(r.inputs['Normal'], normal)
        return r.outputs[0]

    def out(s, col, rough=.7, metal=0., normal=None, ao=.25, aostr=.7):
        a = s.ao(ao) if ao else None
        if a:
            col = s.mix(1., col, s.mix(aostr, (1, 1, 1), a), 'MULTIPLY')
        s.put(s.b.inputs['Base Color'], col)
        s.put(s.b.inputs['Roughness'], rough)
        s.put(s.b.inputs['Metallic'], metal)
        if normal:
            s.put(s.b.inputs['Normal'], normal)
        return s.m


def cached(f):
    def w(*a, **k):
        key = (f.__name__, str(a), str(sorted(k.items())))
        if key not in _mats:
            _mats[key] = f(*a, **k)
        return _mats[key]
    return w


@cached
def paint(col, wear=.5, mud=.6, mudz=.9, mudcol=(.17, .125, .08), camo=None, rust=.3):
    """Tank paint: fading, chips on edges, streaks, dust on top, mud below."""
    g = G('paint')
    c = g.mix(g.ramp(g.noise(1.3, 4), .3, .7), [x * .82 for x in col], [min(1, x * 1.2) for x in col])
    if camo:
        for i, cc in enumerate(camo):
            c = g.mix(g.ramp(g.noise(1.1 + i * .3, 1.5, .4, co=None, stretch=(1, .7 + i * .5, 1.1 + i)), .56, .59), c, cc)
    c = g.mix(g.mul(g.ramp(g.up(), .4, 1), .35), c, [min(1, x * 1.5 + .03) for x in col])
    st = g.mul(g.ramp(g.noise(9, 3, .6, (1, 1, .06)), .48, .68), g.ramp(g.up(), .8, .1))
    c = g.mix(g.mul(st, .6), c, (.035, .028, .02))
    c = g.mix(g.mul(g.ramp(g.noise(5, 6, .7), .58, .72), rust), c, (.16, .065, .025))
    z = g.xyz()[2]
    grime = g.noise(3.5, 7, .7)
    m = g.mul(g.ramp(g.add(z, g.mul(grime, .9)), mudz + .62, mudz + .05), mud)
    spl = g.mul(g.mul(g.ramp(g.noise(22, 5, .7), .56, .62), g.ramp(z, mudz + .7, mudz - .2)), mud)
    m = g.mx(m, spl)
    mu = g.mix(g.noise(18, 5, .7), [x * .5 for x in mudcol], [x * 1.6 for x in mudcol])
    c = g.mix(m, c, mu)
    dust = g.mul(g.mul(g.ramp(g.up(), .5, 1), g.ramp(grime, .38, .62)), .55)
    c = g.mix(dust, c, [x * 1.9 for x in mudcol])
    e = g.edge(.03)
    chip = g.mul(g.ramp(g.add(g.mul(e, .75), g.mul(g.noise(17, 6, .8), .9)), .86, .93), wear * 1.6)
    spots = g.mul(g.ramp(g.noise(21, 4, .75), .66, .68), wear)
    scr = g.mul(g.ramp(g.noise(6, 3, .6, (1.2, .5, 9)), .70, .72), wear * .8)
    ch = g.mx(g.mx(chip, spots), scr)
    c = g.mix(ch, c, g.mix(g.noise(40, 3), (.10, .06, .04), (.22, .20, .185)))
    rough = g.ramp(m, 0, 1, .62, .95)
    return g.out(c, g.mix(ch, _r(g, rough), (.38,) * 3), g.mul(ch, .8), g.bump(g.add(g.mul(grime, .25), g.mul(g.noise(60, 4), .3)), .25, .006), .3)


def _r(g, x):
    c = g.n('ShaderNodeCombineColor')
    for i in range(3):
        g.put(c.inputs[i], x)
    return c.outputs[0]


@cached
def steel(col=(.16, .155, .15), rust=.5, mud=0., rough=.45, er=.008, es=.6):
    g = G('steel')
    c = g.mix(g.noise(8, 5), [x * .7 for x in col], [x * 1.35 for x in col])
    r = g.mul(g.ramp(g.noise(6, 7, .7), .45, .65), rust)
    c = g.mix(r, c, g.mix(g.noise(30, 4), (.09, .035, .015), (.25, .10, .04)))
    e = g.edge(er)
    c = g.mix(g.mul(g.mul(e, es), g.ramp(g.noise(60, 4, .7), .3, .6)), c, (.42, .40, .38))
    if mud:
        m = g.mul(g.ramp(g.noise(9, 6, .7), .35, .6), mud)
        c = g.mix(m, c, g.mix(g.noise(25, 3), (.10, .075, .045), (.22, .165, .11)))
        r = g.mx(r, m)
    return g.out(c, _add(g, r, rough), g.ramp(r, .1, .7, .9, .1), g.bump(g.noise(45, 4), .2, .004), .15)


def _add(g, x, base): return g.ramp(x, 0, .8, base, .9)


@cached
def rubber():
    g = G('rubber')
    c = g.mix(g.ramp(g.noise(12, 6), .35, .7), (.022, .021, .02), (.14, .11, .08))
    return g.out(c, .88, 0, g.bump(g.noise(50, 3), .2, .004))


@cached
def wood(col=(.24, .16, .09), axis=1, gray=.4, scale=1., soot=0.):
    g = G('wood')
    st = [22, 22, 22]
    st[axis] = 1.2
    gr = g.noise(1.0 * scale, 6, .65, st, dist=.6)
    c = g.mix(gr, [x * .45 for x in col], [min(1, x * 1.6) for x in col])
    lum = sum(col) / 3
    c = g.mix(g.mul(g.ramp(g.noise(1.6, 4), .3, .7), gray), c, (lum * .95, lum * .92, lum * .85))
    c = g.mix(g.mul(g.ramp(g.noise(1.2, 6), .4, .62), max(.25, soot)), c, (.025, .02, .017))
    return g.out(c, .86, 0, g.bump(gr, .55, .008), .2)


@cached
def bark():
    g = G('bark')
    n = g.noise(1, 7, .7, (16, 16, 2.4), dist=.7)
    c = g.mix(n, (.05, .035, .022), (.26, .19, .125))
    return g.out(c, .93, 0, g.bump(n, .9, .02), .2)


@cached
def birch():
    g = G('birch')
    c = g.mix(g.noise(4, 5), (.55, .53, .48), (.82, .80, .75))
    l = g.ramp(g.noise(1, 5, .65, (3, 3, 26)), .6, .66)
    p = g.ramp(g.noise(1, 4, .6, (2.2, 2.2, 3)), .64, .7)
    lowz = g.ramp(g.add(g.xyz()[2], g.mul(g.noise(2), 1.5)), 2.2, .7)
    m = g.mx(g.mx(l, p), g.mul(lowz, .85))
    c = g.mix(m, c, (.045, .04, .037))
    return g.out(c, .8, 0, g.bump(m, -.5, .01), .2)


@cached
def concrete(col=(.36, .345, .32), board=.5, soot=.4, stain=.6):
    g = G('concrete')
    z = g.xyz()[2]
    c = g.mix(g.noise(2.2, 7, .65), [x * .68 for x in col], [min(1, x * 1.25) for x in col])
    b = g.math('FRACT', g.mul(z, 5.2))
    seam = g.mul(g.ramp(g.math('ABSOLUTE', g.math('SUBTRACT', b, .5)), .455, .49), board)
    c = g.mix(g.mul(seam, .5), c, (.12, .11, .10))
    bt = g.noise(1.1, 2, .5, (1, 1, 5.2))
    c = g.mix(g.mul(bt, board * .35), c, (.22, .21, .19))
    st = g.mul(g.ramp(g.noise(4, 5, .65, (1, 1, .09)), .5, .72), stain)
    c = g.mix(g.mul(st, .6), c, (.10, .085, .07))
    c = g.mix(g.mul(g.ramp(g.noise(.9, 5), .5, .68), soot), c, (.045, .04, .037))
    pit = g.ramp(g.voro(16), .16, .05)
    pit = g.mul(pit, g.ramp(g.noise(3, 3), .45, .6))
    c = g.mix(g.mul(pit, .6), c, (.14, .13, .12))
    e = g.mul(g.edge(.03), g.ramp(g.noise(9, 5), .4, .6))
    c = g.mix(g.mul(e, .6), c, (.50, .48, .44))
    h = g.add(g.mul(g.noise(24, 6, .7), .4), g.mul(g.mx(pit, seam), -.8))
    return g.out(c, .92, 0, g.bump(h, .6, .015), .5, .8)


@cached
def brick(col=(.33, .13, .075), plaster=0., soot=.4, pcol=(.44, .40, .33)):
    """Brick by world position: triplanar-ish via normal choice."""
    g = G('brick')
    x, y, z = g.xyz()[0], g.xyz()[1], g.xyz()[2]
    nx = g.math('ABSOLUTE', g.xyz(g.geo.outputs['True Normal'])[0])
    side = g.math('GREATER_THAN', nx, .6)
    u = g.add(g.mul(side, y), g.mul(g.math('SUBTRACT', 1., side), x))
    cv = g.n('ShaderNodeCombineXYZ')
    g.put(cv.inputs[0], u)
    g.put(cv.inputs[1], z)
    br = g.n('ShaderNodeTexBrick')
    g.put(br.inputs['Vector'], cv.outputs[0])
    br.inputs['Scale'].default_value = 1
    br.inputs['Brick Width'].default_value = .27
    br.inputs['Row Height'].default_value = .085
    br.inputs['Mortar Size'].default_value = .007
    br.inputs['Mortar Smooth'].default_value = .3
    br.inputs['Color1'].default_value = (*[c * .65 for c in col], 1)
    br.inputs['Color2'].default_value = (*[c * 1.45 for c in col], 1)
    br.inputs['Mortar'].default_value = (.30, .275, .24, 1)
    br.inputs['Bias'].default_value = -.1
    c = g.mix(g.mul(g.noise(7, 6, .7), .7), br.outputs[0], [q * .8 + .03 for q in col])
    h = g.mul(br.outputs[1], -1.)
    if plaster:
        pm = g.ramp(g.add(g.noise(.7, 8, .62), g.mul(g.ramp(z, 0, 14), -.05)), .52 + (.5 - plaster) * .35, .535 + (.5 - plaster) * .35)
        pc = g.mix(g.noise(2.5, 6), [q * .7 for q in pcol], [min(1, q * 1.2) for q in pcol])
        c = g.mix(pm, c, pc)
        h = g.add(g.mul(h, g.math('SUBTRACT', 1., pm)), g.mul(pm, 2.))
    c = g.mix(g.mul(g.ramp(g.noise(.5, 6, .6), .48, .66), soot), c, (.03, .026, .024))
    st = g.mul(g.ramp(g.noise(3, 5, .65, (1, 1, .08)), .52, .75), .5)
    c = g.mix(st, c, (.07, .06, .05))
    c = g.mix(g.mul(g.ramp(g.up(), .4, .9), .8), c, g.mix(g.noise(12, 5), (.14, .105, .085), (.33, .27, .22)))
    h = g.add(h, g.mul(g.noise(40, 5), .5))
    return g.out(c, .93, 0, g.bump(h, .7, .012), .5, .8)


@cached
def cloth(col, var=.25, mud=.5, bump=.3, mudz=.5):
    g = G('cloth')
    c = g.mix(g.noise(7, 6, .65), [x * (1 - var) for x in col], [min(1, x * (1 + var)) for x in col])
    m = g.mul(g.ramp(g.noise(5, 6, .7), .5, .7), mud)
    c = g.mix(m, c, (.13, .10, .07))
    c = g.mix(g.mul(g.edge(.01), .35), c, [min(1, x * 1.5) for x in col])
    f = g.add(g.mul(g.noise(14, 4, .55), 1), g.mul(g.noise(160, 2), .12))
    return g.out(c, .95, 0, g.bump(f, bump, .012), .12)


@cached
def leather(col=(.075, .045, .028)):
    g = G('leather')
    c = g.mix(g.noise(15, 6), [x * .6 for x in col], [x * 1.7 for x in col])
    c = g.mix(g.mul(g.edge(.006), .6), c, [min(1, x * 3 + .03) for x in col])
    c = g.mix(g.mul(g.ramp(g.noise(6, 5), .5, .72), .5), c, (.16, .125, .085))
    return g.out(c, .6, 0, g.bump(g.noise(60, 4), .25, .004), .1)


@cached
def earth(col=(.15, .11, .075), grass=0., stones=.5):
    g = G('earth')
    c = g.mix(g.noise(3, 8, .7), [x * .5 for x in col], [min(1, x * 1.7) for x in col])
    s = g.mul(g.ramp(g.voro(11), .3, .12), stones)
    c = g.mix(g.mul(s, g.ramp(g.noise(5), .5, .6)), c, (.33, .30, .26))
    if grass:
        gm = g.mul(g.ramp(g.up(), .3, .75), g.mul(g.ramp(g.noise(1.6, 6, .7), .35, .55), grass))
        c = g.mix(gm, c, g.mix(g.noise(20, 4), (.075, .08, .03), (.24, .215, .10)))
    h = g.add(g.noise(8, 8, .72), g.mul(s, .6))
    return g.out(c, .97, 0, g.bump(h, .9, .05), .5, .8)


# ---------------------------------------------------------------- baking
def select(obs):
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def uv_atlas(ob, keep_src=False, margin=.003, angle=66):
    me = ob.data
    if 'atlas' not in me.uv_layers:
        me.uv_layers.new(name='atlas')
    me.uv_layers.active = me.uv_layers['atlas']
    me.uv_layers['atlas'].active_render = True
    select([ob])
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    if not keep_src:
        bpy.ops.uv.smart_project(angle_limit=R(angle), island_margin=margin, area_weight=.3, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def _cycles(s):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = s
    sc.cycles.use_denoising = False
    sc.render.bake.margin = 8
    sc.render.bake.use_clear = True


def bake(ob, name, res=1024, samples=12, outdir=None, others=()):
    """Bake every material of `ob` to one albedo / normal / ORM set and swap it in."""
    outdir = outdir or os.path.join(ROOT, 'build', 'bake')
    os.makedirs(outdir, exist_ok=True)
    mats = [m for m in ob.data.materials]
    ob.data.uv_layers.active = ob.data.uv_layers['atlas']
    paths = {}
    for kind in ('albedo', 'orm', 'normal'):
        n_ = res // 2 if kind == 'orm' and res > 1024 else res        # roughness needs no more, and it is the slowest map
        im = bpy.data.images.new(f'{name}_{kind}', n_, n_, alpha=False)
        im.colorspace_settings.name = 'sRGB' if kind == 'albedo' else 'Non-Color'
        undo = []
        for m in set(mats):
            t = m.node_tree
            n = t.nodes.new('ShaderNodeTexImage')
            n.image = im
            t.nodes.active = n
            undo.append((t, n))
            if kind != 'normal':
                b = t.nodes['Principled BSDF']
                o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
                em = t.nodes.new('ShaderNodeEmission')

                def src(k, dst):
                    s = b.inputs[k]
                    if s.is_linked:
                        t.links.new(s.links[0].from_socket, dst)
                    else:
                        v = s.default_value
                        dst.default_value = v if dst.type != 'RGBA' or not isinstance(v, float) else (v, v, v, 1)
                if kind == 'albedo':
                    src('Base Color', em.inputs[0])
                else:
                    cc = t.nodes.new('ShaderNodeCombineColor')
                    a = t.nodes.new('ShaderNodeAmbientOcclusion')
                    a.samples = 4
                    a.inputs['Distance'].default_value = .35
                    t.links.new(a.outputs[1], cc.inputs[0])
                    src('Roughness', cc.inputs[1])
                    src('Metallic', cc.inputs[2])
                    t.links.new(cc.outputs[0], em.inputs[0])
                    undo += [(t, cc), (t, a)]
                t.links.new(em.outputs[0], o.inputs[0])
                undo.append((t, em))
        _cycles(samples if kind != 'normal' else 4)
        select([ob])
        if kind == 'normal':
            for m in set(mats):
                t = m.node_tree
                o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
                t.links.new(t.nodes['Principled BSDF'].outputs[0], o.inputs[0])
            bpy.ops.object.bake(type='NORMAL')
        else:
            bpy.ops.object.bake(type='EMIT')
        for t, n in undo:
            t.nodes.remove(n)
        for m in set(mats):
            t = m.node_tree
            o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL')
            t.links.new(t.nodes['Principled BSDF'].outputs[0], o.inputs[0])
        p = os.path.join(outdir, f'{name}_{kind}.png')
        im.filepath_raw = p
        im.file_format = 'PNG'
        im.save()
        paths[kind] = p
        bpy.data.images.remove(im)
    return paths


def baked_material(name, paths):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes['Principled BSDF']

    def tex(p, cs):
        n = t.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(p)
        n.image.colorspace_settings.name = cs
        return n.outputs[0]
    t.links.new(tex(paths['albedo'], 'sRGB'), b.inputs['Base Color'])
    s = t.nodes.new('ShaderNodeSeparateColor')
    t.links.new(tex(paths['orm'], 'Non-Color'), s.inputs[0])
    t.links.new(s.outputs[1], b.inputs['Roughness'])
    t.links.new(s.outputs[2], b.inputs['Metallic'])
    nm = t.nodes.new('ShaderNodeNormalMap')
    t.links.new(tex(paths['normal'], 'Non-Color'), nm.inputs[1])
    t.links.new(nm.outputs[0], b.inputs['Normal'])
    return m


def set_material(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons))
    for l in [l.name for l in ob.data.uv_layers if l.name != 'atlas']:
        ob.data.uv_layers.remove(ob.data.uv_layers[l])


def finish(parts, name, res=1024, samples=12, keep_src=False, angle=66, uvgroups=None):
    """parts: {node name: [objects]}. Joins, unwraps to ONE atlas, bakes, returns {name: object}."""
    out = {}
    for k, obs in parts.items():
        o = join(obs, k)
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o['part'] = k
        out[k] = o
    # one shared atlas: join, unwrap, bake, split again by vertex group
    for k, o in out.items():
        vg = o.vertex_groups.new(name='P_' + k)
        vg.add(range(len(o.data.vertices)), 1, 'REPLACE')
    big = join(list(out.values()), name)
    uv_atlas(big, keep_src, angle=angle)
    paths = bake(big, name, res, samples)
    set_material(big, baked_material(name, paths))
    if len(parts) == 1:
        big.name = big.data.name = list(parts)[0]
        big.vertex_groups.clear()
        return {list(parts)[0]: big}
    res_ = {}
    for k in parts:
        o = big.copy()
        o.data = big.data.copy()
        bpy.context.scene.collection.objects.link(o)
        gi = o.vertex_groups['P_' + k].index
        bm = bmesh.new()
        bm.from_mesh(o.data)
        d = bm.verts.layers.deform.active
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if gi not in v[d]], context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
        o.vertex_groups.clear()
        res_[k] = o
    bpy.data.objects.remove(big)
    for k, o in res_.items():
        o.name = o.data.name = k
    return res_


def origin(ob, p):
    ob.data.transform(Matrix.Translation(-Vector(p)))
    ob.location = p
    return ob


def empty(name, loc, parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = [R(a) for a in rot]
    if parent:
        parent_to(e, parent)
    return e


def parent_to(o, p):
    bpy.context.view_layer.update()
    m = o.matrix_world.copy()
    o.parent = p
    o.matrix_parent_inverse = Matrix()
    bpy.context.view_layer.update()
    o.matrix_local = p.matrix_world.inverted() @ m


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def export(path, obs=None, anim=False, quality=88, skins=False, fmt='JPEG'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if obs:
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            o.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=bool(obs), export_yup=True, export_apply=not skins,
              export_animations=anim, export_skins=skins, export_image_format=fmt, export_jpeg_quality=quality,
              export_tangents=False, export_extras=False)
    bpy.ops.export_scene.gltf(**kw)
    print('EXPORT', os.path.relpath(path, ROOT), round(os.path.getsize(path) / 1e6, 2), 'MB', {o.name: tris(o) for o in everything()})
