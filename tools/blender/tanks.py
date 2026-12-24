"""Tanks as separate Hull / Turret / Gun / Wheels / Tracks nodes. Usage: python3 tanks.py ussr_tank_04 [--fast]"""
import json, sys
from kit import *

GREEN = (.082, .098, .042)
GREY = (.066, .076, .082)


# ---------------------------------------------------------------- running gear
def belt(circles, thick, sag=None):
    """Closed track path (y,z) around circles [(y,z,r)] as a dense uniform polyline."""
    pts = []
    for y, z, r in circles:
        a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
        pts.append(np.stack([y + (r + thick) * np.cos(a), z + (r + thick) * np.sin(a)], 1))
    from scipy.spatial import ConvexHull
    P = np.concatenate(pts)
    P = P[ConvexHull(P).vertices]
    P = np.concatenate([P, P[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L = s[-1]
    t = np.linspace(0, L, 1200, endpoint=False)
    Q = np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1)
    if sag:
        y0, y1, xs, d = sag  # top run between supports xs sags by d
        top = (Q[:, 1] > np.mean([c[1] for c in circles]) + .1) & (Q[:, 0] > min(y0, y1)) & (Q[:, 0] < max(y0, y1))
        xs = np.sort(np.array(xs + [y0, y1]))
        for a, b in zip(xs[:-1], xs[1:]):
            k = top & (Q[:, 0] > a) & (Q[:, 0] < b)
            Q[k, 1] -= d * np.sin((Q[k, 0] - a) / (b - a) * np.pi) * min(1, (b - a))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([Q, Q[:1]]), axis=0), axis=1))])
    return Q, s[-1], s


def path_table(Q, s, L, n=64):
    t = np.linspace(0, L, n, endpoint=False)
    C = np.concatenate([Q, Q[:1]])
    return np.stack([np.interp(t, s, C[:, k]) for k in (0, 1)], 1)


def frame(tab, s01):
    """Same interpolation as the Godot shader, so rest pose matches."""
    n = len(tab)
    f = (s01 % 1.) * n
    i = int(f) % n
    k = f - int(f)
    p = lambda j: tab[j % n]
    pos = p(i) * (1 - k) + p(i + 1) * k
    ta = (p(i + 1) - p(i - 1)) * (1 - k) + (p(i + 2) - p(i)) * k
    return pos, ta / np.linalg.norm(ta)


def track(name, x, width, circles, link_fn, pitch, sag=None, thick=.03):
    """Builds one link, bakes it, instances it along the belt with UV2.x = path position."""
    Q, L, s = belt(circles, thick, sag)
    tab = path_table(Q, s, L)
    n = int(round(L / pitch))
    p = L / n
    link = join(link_fn(width, p), 'link')
    uv_atlas(link)
    paths = bake(link, name, 512, 12)
    set_material(link, baked_material(name, paths))
    me = link.data
    V = np.array([v.co for v in me.vertices])
    out = []
    bms = bmesh.new()
    for i in range(n):
        c, t = frame(tab, i / n)
        # link local: x lateral, y along path, z outward (belt runs counter-clockwise in y,z => outward = (tz,-ty))
        o = np.array([t[1], -t[0]])
        W = np.stack([V[:, 0] + x, c[0] + V[:, 1] * t[0] + V[:, 2] * o[0], c[1] + V[:, 1] * t[1] + V[:, 2] * o[1]], 1)
        d = link.copy()
        d.data = me.copy()
        d.data.vertices.foreach_set('co', W.ravel().astype('f4'))
        l2 = d.data.uv_layers.new(name='path')
        l2.data.foreach_set('uv', np.tile([i / n, 1.0], len(d.data.loops)).astype('f4'))
        bpy.context.scene.collection.objects.link(d)
        out.append(d)
    bpy.data.objects.remove(link)
    o = join(out, name)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if sum(f.calc_center_median().dot(f.normal) for f in bm.faces) == 0:
        pass
    bm.to_mesh(o.data)
    bm.free()
    return o, tab, L


def link_wide(split=False, col=(.13, .12, .11), horn=.09):
    def f(w, p):
        m = steel(col, .55, .75, .5)
        t = .03
        o = [box(m, (w, p * .88, t), (0, 0, 0), bevel=0)]
        for sx in (-1, 1):
            o.append(box(m, (w * .44, p * .18, t * 1.8), (sx * w * .27, p * .16, t * .6), bevel=0))
        o.append(box(m, (w * .96, p * .12, t * 1.4), (0, -p * .24, t * .5), bevel=0))
        o.append(cyl(m, .014, w, (0, p * .46, 0), 'x', 5))
        for dx in ((-.1, .1) if split else (0,)):
            o.append(box(m, (.035 if split else .05, p * .5, horn), (dx, 0, -horn / 2), bevel=0))
        return o
    return f


def wheel_disc(mat, y, z, r, w, x, tire=.07, bolts_n=10, holes=0, dish=.05, double=True, hub=.11, rub=True):
    """Road wheel: rubber tyre, dished steel disc, hub with bolts. Outer face towards -x (left side)."""
    o = []
    g = .03 if double else 0
    for k in ((-1, 1) if double else (0,)):
        cx = x + k * (w / 4 + g)
        ww = w / 2 if double else w
        o.append(lathe(rubber() if rub else mat, [(r - tire, -ww / 2), (r - .012, -ww / 2), (r, -ww / 2 + .012), (r, ww / 2 - .012), (r - .012, ww / 2), (r - tire, ww / 2)], (cx, y, z), 'x', 28))
        if k <= 0:
            o.append(lathe(mat, [(0, -ww / 2 - .03), (hub * .55, -ww / 2 - .03), (hub * .62, -ww / 2 - .015), (hub, -ww / 2 - .01), (hub * 1.05, dish - ww / 2), (r - tire - .05, dish * .6 - ww / 2), (r - tire - .02, -ww / 2 + .004), (r - tire + .003, -ww / 2 + .004), (r - tire + .003, ww / 2)], (cx, y, z), 'x', 28))
            pts = [(cx - ww / 2 - .012, y + hub * .83 * math.cos(a), z + hub * .83 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, bolts_n, endpoint=False)]
            o.append(bolts(mat, pts, .011, .014, (-1, 0, 0)))
            if holes:
                for a in np.linspace(0, 2 * np.pi, holes, endpoint=False):
                    q = (r - tire + hub) * .52
                    o.append(cyl(steel((.03, .03, .03), .2), .035, .012, (cx + dish * .72 - ww / 2, y + q * math.cos(a), z + q * math.sin(a)), 'x', 10))
                    o.append(lathe(mat, [(.036, 0), (.046, 0), (.046, -.012), (.036, -.012)], (cx + dish * .72 - ww / 2, y + q * math.cos(a), z + q * math.sin(a)), 'x', 10))
        else:
            o.append(cyl(mat, r - tire, ww * .3, (cx, y, z), 'x', 24))
    return o


def sprocket(mat, y, z, r, w, x, teeth=14, spokes=0):
    o = []
    for k in (-1, 1):
        cx = x + k * w * .32
        pts = []
        for i in range(teeth * 4):
            a = 2 * math.pi * i / (teeth * 4)
            rr = r * (1.06 if i % 4 in (1, 2) else .93)
            pts.append((rr * math.cos(a), rr * math.sin(a)))
        o.append(prism(mat, pts, .03, (cx, y, z), SIDE, .003))
    o.append(cyl(mat, r * .72, w * .6, (x, y, z), 'x', 20, bevel=.02))
    o.append(lathe(mat, [(0, -.07), (r * .22, -.07), (r * .32, -.04), (r * .5, -.02), (r * .8, 0), (r * .8, .03)], (x - w * .34, y, z), 'x', 20))
    o.append(bolts(mat, [(x - w * .34 - .012, y + r * .62 * math.cos(a), z + r * .62 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .014, .02, (-1, 0, 0)))
    if spokes:
        for a in np.linspace(0, 2 * np.pi, spokes, endpoint=False):
            o.append(rod(mat, (x - w * .36, y, z), (x - w * .36, y + r * .85 * math.cos(a), z + r * .85 * math.sin(a)), .03, 6))
    return o


# ---------------------------------------------------------------- greeble helpers
def handle(m, a, b, out, r=.009):
    a, b, out = map(np.array, (a, b, out))
    return tube(m, [a, a + out, b + out, b], r, 6)


def hatch(m, r, loc, t=.03, n=24, dome=.02):
    o = [lathe(m, [(0, t + dome), (r * .5, t + dome * .85), (r * .93, t), (r, t * .7), (r, 0)], loc, 'z', n)]
    o.append(lathe(m, [(r * 1.08, 0), (r * 1.08, .012), (r * 1.0, .016)], loc, 'z', n))
    return o


def periscope(m, loc, rot=0):
    return [cyl(m, .06, .05, (loc[0], loc[1], loc[2] + .025), n=12, bevel=.006), box(m, (.09, .07, .09), (loc[0], loc[1], loc[2] + .085), (0, 0, rot), .012), box(steel((.02, .025, .03), 0, 0, .15), (.07, .02, .04), (loc[0], loc[1] + .03, loc[2] + .09), (0, 0, rot), .004)]


def lamp(m, loc, r=.075):
    return [lathe(m, [(0, -.1), (r * .5, -.09), (r * .92, -.03), (r, .02), (r, .035)], loc, 'y', 16), lathe(steel((.45, .45, .42), .1, .3, .15), [(0, .03), (r * .9, .028)], loc, 'y', 16), rod(m, loc, (loc[0], loc[1] - .03, loc[2] - .16), .014, 6)]


def cable(m, path, r=.014):
    P = np.array(path, float)
    # smooth with Catmull-Rom
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, 6, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    o = [tube(m, out, r, 7)]
    for e, q in ((out[0], out[1]), (out[-1], out[-2])):
        d = (np.array(e) - q)
        d = d / np.linalg.norm(d)
        o.append(tube(m, [e, e + d * .05 + np.array([.03, 0, 0]), e + d * .1, e + d * .05 - np.array([.03, 0, 0])], .011, 6, closed=True))
    return o


def weld_seam(m, a, b, r=.008):
    a, b = np.array(a, float), np.array(b, float)
    n = max(4, int(np.linalg.norm(b - a) / .03))
    rng = np.random.RandomState(int(abs(a.sum() * 991)) % 9999)
    pts = [a + (b - a) * i / n + rng.normal(0, .0007, 3) for i in range(n + 1)]
    return tube(m, pts, [r * (1 + .3 * (i % 2)) for i in range(n + 1)], 5)


def star(mat, loc, s, rot=(0, 0, 0)):
    p = [(s * (1 if i % 2 == 0 else .4) * math.sin(i * math.pi / 5), s * (1 if i % 2 == 0 else .4) * math.cos(i * math.pi / 5)) for i in range(10)]
    return prism(mat, p, .006, loc, rot, 0)


def cross(loc, s, rot, white, black):
    t = s * .30
    o = []
    bar = lambda m, l, w, z: [prism(m, [(-l, -w), (l, -w), (l, w), (-l, w)], .006 + z, loc, rot, 0), prism(m, [(-w, -l), (w, -l), (w, l), (-w, l)], .006 + z, loc, rot, 0)]
    return bar(white, s, t, 0) + bar(black, s, t * .62, .003)


def number(txt, mat, loc, size, rot):
    c = bpy.data.curves.new('n', 'FONT')
    c.body = txt
    c.size = size
    c.extrude = .003
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    o = bpy.data.objects.new('n', c)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    me.transform(Matrix.Translation(loc) @ rotm(rot))
    me.materials.clear()
    ob = bpy.data.objects.new('num', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def shovel(m, loc, rot):
    w = wood((.30, .19, .10))
    o = [cyl(w, .016, .75, (0, 0, 0), 'y', 8), prism(m, [(-.1, 0), (.1, 0), (.1, .2), (0, .28), (-.1, .2)], .008, (0, .37, 0), (0, 0, 0), .003)]
    return [xf(x, loc, rot) for x in o]


def spare_links(m, loc, rot, w, p, n, fn):
    o = []
    for i in range(n):
        for x in fn(w, p):
            o.append(xf(xf(x, (0, (i - (n - 1) / 2) * p, 0)), loc, rot))
    return o


def louvres(m, loc, w, l, n, tilt=35, frame_t=.03):
    x, y, z = loc
    o = [box(m, (w, frame_t, .03), (x, y + l / 2, z), bevel=.005), box(m, (w, frame_t, .03), (x, y - l / 2, z), bevel=.005), box(m, (frame_t, l, .03), (x - w / 2, y, z), bevel=.005), box(m, (frame_t, l, .03), (x + w / 2, y, z), bevel=.005)]
    o.append(box(steel((.02, .02, .02), .1), (w, l, .004), (x, y, z - .008), bevel=0))
    for i in range(n):
        o.append(box(m, (w - .03, l / n * .75, .008), (x, y + l * ((i + .5) / n - .5), z + .006), (tilt, 0, 0), .002))
    return o


def gun_barrel(m, prof, y0, z, bore):
    """prof [(r, y)] from mantlet outwards, with a dark bore."""
    L = prof[-1][1]
    p = prof + [(prof[-1][0] - .008, L + .008), (bore, L + .008), (bore, L - .22), (0, L - .22)]
    o = lathe(m, [(prof[0][0], prof[0][1])] + p[1:], (0, y0, z), 'y', 24)
    b = cyl(steel((.01, .01, .01), .1), bore * .98, .02, (0, y0 + L - .2, z), 'y', 14)
    return [o, b]


# ---------------------------------------------------------------- vehicles
def t34(m):
    H, T, Gn, W = [], [], [], []
    st, dk = steel(), steel((.03, .03, .03), .3)
    # hull
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(1.5, 2.86, .98), (1.03, 1.74, 1.60), (1.03, -1.0, 1.60), (1.0, -2.2, 1.52), (1.5, -2.72, .98), (.95, 2.95, .92), (.95, -2.9, .92)]], .018, 2))
    H.append(hull(m, [(s * .93, y, z) for s in (-1, 1) for y, z in [(2.93, .95), (2.35, .42), (-2.3, .42), (-2.9, .95)]], .02, 2))
    H.append(tube(m, [(-.95, 2.92, .95), (.95, 2.92, .95)], .045, 10))
    for s in (-1, 1):
        # fenders with curved ends
        H.append(loft(m, [[(s * .95, y, z), (s * 1.52, y, z), (s * 1.52, y, z - .02), (s * .95, y, z - .02)] for y, z in [(3.12, .72), (3.10, .84), (2.98, .95), (2.8, 1.0), (-2.6, 1.0), (-2.95, .97), (-3.1, .88), (-3.13, .76)]], name='fender'))
        H.append(weld_seam(m, (s * 1.03, 1.74, 1.60), (s * 1.5, 2.86, .985)))
        H.append(weld_seam(m, (s * 1.03, 1.72, 1.6), (s * 1.03, -1.0, 1.6)))
        # tow hooks
        H.append(tube(m, [(s * .62, 2.9, 1.0), (s * .62, 3.06, .98), (s * .62, 3.05, .88), (s * .62, 2.95, .86)], .022, 8))
        H.append(tube(m, [(s * .62, -2.86, 1.0), (s * .62, -3.0, .98), (s * .62, -2.99, .88), (s * .62, -2.9, .86)], .022, 8))
        # external fuel drums, side
        for y in ([-.95, -1.95] if s > 0 else [-1.95]):
            H.append(cyl(m, .165, .74, (s * 1.37, y, 1.29), 'y', 20, bevel=.018))
            for dy in (-.25, .25):
                H.append(lathe(st, [(.168, -.015), (.174, -.015), (.174, .015), (.168, .015)], (s * 1.37, y + dy, 1.29), 'y', 20))
        # grab rails
        for y in (.55, -.35):
            H.append(handle(m, (s * 1.2, y, 1.38), (s * 1.2, y - .55, 1.38), (s * .06, 0, .05), .011))
        H += lamp(m, (s * .98, 2.35, 1.42)) if s < 0 else []
        # exhausts
        H.append(cyl(st, .085, .3, (s * .42, -2.68, 1.24), n=16, rot=(-120, 0, 0)))
        H.append(cyl(dk, .068, .31, (s * .42, -2.69, 1.24), n=14, rot=(-120, 0, 0)))
        H.append(cyl(m, .14, .05, (s * .42, -2.56, 1.3), n=16, rot=(-130, 0, 0), bevel=.01))
        # side air intakes of the engine deck
        H += louvres(m, (s * .78, -1.35, 1.60), .3, 1.05, 11)
    # round engine access plate, rear
    H.append(cyl(m, .24, .03, (0, -2.52, 1.2), n=24, rot=(-138, 0, 0), bevel=.008))
    H.append(bolts(m, [(.21 * math.cos(a), -2.52 - .21 * math.sin(a) * .74 - .012, 1.2 + .21 * math.sin(a) * .68 + .012) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)], .012, .014, (0, -.67, .74)))
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.52, -.55, 1.59), (.52, -1.95, 1.54), (.4, -.65, 1.70), (.4, -1.85, 1.66)]], .02, 2))
    H += louvres(m, (0, -2.08, 1.55), .95, .22, 4)
    # driver hatch and bow machine gun (glacis tilted 60 deg from vertical)
    g = lambda x, d: (x, 1.74 + (2.86 - 1.74) * d, 1.60 + (.98 - 1.60) * d)
    rot = (-29, 0, 0)
    H.append(box(m, (.56, .62, .06), g(-.36, .40), rot, .03, 2))
    for dx in (-.14, .14):
        H.append(box(m, (.13, .12, .07), tuple(np.array(g(-.36 + dx, .28)) + (0, .025, .05)), rot, .02, 2))
    for dx in (-.2, .2):
        H.append(cyl(m, .03, .1, tuple(np.array(g(-.36 + dx, .10)) + (0, .015, .03)), 'x', 8))
    H.append(lathe(m, [(.0, .16), (.1, .14), (.17, .06), (.19, -.02)], g(.42, .38), 'z', 20))
    xf(H[-1], (0, 0, 0))
    H.append(lathe(m, [(0, .11), (.06, .1), (.095, .05), (.1, 0)], tuple(np.array(g(.42, .38)) + (0, .1, .07)), 'y', 16))
    H.append(rod(st, tuple(np.array(g(.42, .38)) + (0, .15, .08)), tuple(np.array(g(.42, .38)) + (0, .45, .09)), .016, 8))
    # spare track on glacis, logs and tools on side
    H += spare_links(m, tuple(np.array(g(.62, .82)) + (0, .02, .035)), (-29, 0, 90), .42, .17, 3, link_wide())
    lg = wood((.22, .14, .08), 1, .5)
    H.append(roughen(subdiv(cyl(lg, .085, 2.3, (-1.36, -.35, 1.09), 'y', 14), 2), .02, 3))
    for y in (.35, -.95):
        H.append(tube(st, [(-1.36 + .095 * math.cos(a), y, 1.09 + .095 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .008, 5, True, flat=.5))
    H.append(box(m, (.3, .85, .2), (1.33, 1.35, 1.11), bevel=.012))
    H.append(box(m, (.31, .02, .05), (1.33, 1.6, 1.2), bevel=.004))
    H += shovel(st, (1.30, .35, 1.03), (0, 0, 0))
    H += cable(st, [(-1.12, 2.35, 1.27), (-1.22, 1.2, 1.36), (-1.17, .2, 1.45), (-1.2, -.9, 1.4), (-1.12, -2.2, 1.42)])
    # turret, ring at y .5
    ty, tz = .5, 1.6
    P = [(s * x, y + ty, z + tz) for s in (-1, 1) for x, y, z in [(.40, 1.02, .03), (.80, .42, .03), (.84, -.25, .03), (.52, -1.02, .05), (.30, .78, .50), (.56, .22, .55), (.56, -.38, .55), (.36, -.80, .52)]]
    T.append(hull(m, P, .035, 3))
    T.append(cyl(m, .74, .06, (0, ty, tz + .01), n=36))
    T.append(hull(m, [(s * x, y + ty, z + tz) for s in (-1, 1) for x, y, z in [(.42, -.98, .06), (.30, -.84, .46), (.38, -1.05, .10), (.27, -.93, .42)]], .015, 2))
    T.append(bolts(m, [(s * .36, ty - 1.05, tz + .14 + .1 * i) for s in (-1, 1) for i in range(3)], .014, .015, (0, -1, .3)))
    # the big single hatch
    T.append(prism(m, [(-.5, -.38), (.5, -.38), (.52, .1), (.42, .3), (-.42, .3), (-.52, .1)], .05, (0, ty - .30, tz + .575), (0, 0, 0), .02, 2))
    T += [cyl(m, .1, .04, (0, ty - .32, tz + .61), n=16, bevel=.01), cyl(m, .035, .75, (0, ty + .02, tz + .585), 'x', 10)]
    T += periscope(m, (-.3, ty + .42, tz + .53)) + periscope(m, (.26, ty + .44, tz + .52))
    for s in (-1, 1):
        T.append(box(m, (.05, .2, .07), (s * .74, ty + .22, tz + .32), (0, s * 30, s * -14), .015))
        T.append(box(dk, (.02, .13, .015), (s * .775, ty + .23, tz + .325), (0, s * 30, s * -14), 0))
        T.append(cyl(m, .045, .05, (s * .73, ty - .25, tz + .28), 'x', 12, bevel=.008))
        T.append(handle(m, (s * .70, ty - .35, tz + .42), (s * .62, ty - .75, tz + .40), (s * .05, 0, .03), .011))
        T.append(weld_seam(m, (s * .40, ty + 1.01, tz + .06), (s * .30, ty + .77, tz + .48)))
    red, wh = paint((.36, .025, .015), .6, .2, .3), paint((.55, .54, .48), .7, .2, .3)
    for s in (-1, 1):
        nrm = Vector((s * .9, .06, .47)).normalized()
        q = nrm.to_track_quat('Z', 'Y').to_matrix()
        up = Matrix.Rotation(R(0), 3, 'Z')
        T.append(number('36', wh, (s * .715, ty - .02, tz + .30), .32, face_rot(nrm)))
    # mantlet and gun
    gy, gz = ty + .98, tz + .27
    T.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.27, gy - .12, gz - .2), (.27, gy - .16, gz + .22), (.22, gy + .10, gz - .19), (.2, gy + .06, gz + .17)]], .04, 3))
    Gn.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.13, gy, gz - .17), (.12, gy, gz + .11), (.10, gy + .62, gz - .13), (.09, gy + .60, gz + .07)]], .035, 3))
    Gn.append(rod(st, (.2, gy, gz + .02), (.2, gy + .22, gz + .02), .015, 8))
    Gn += gun_barrel(m, [(.075, .3), (.075, .72), (.062, .75), (.056, 1.4), (.05, 2.28)], gy, gz, .038)
    # wheels, left side (x<0)
    wz = .40 + .04
    ys = [1.86, .93, -.06, -1.0, -1.92]
    x = -1.22
    for y in ys:
        W.append((y, wz, .40, wheel_disc(m, y, wz, .40, .36, x, .075, 10, 6, .05)))
    W.append((2.50, .72, .25, wheel_disc(m, 2.50, .72, .25, .34, x, .03, 8, 5, .04, rub=False)))
    W.append((-2.52, .70, .315, wheel_disc(m, -2.52, .70, .315, .34, x, .03, 8, 6, .05, rub=False)))
    circ = [(y, wz, .40) for y in ys] + [(2.50, .72, .25), (-2.52, .70, .315)]
    meta = dict(track=dict(x=1.22, width=.5, circles=circ, pitch=.172, sag=(2.3, -2.3, ys, .035), horn=.09, split=False), ring=(0, ty, tz), trunnion=(0, gy - .1, gz), muzzle=(0, gy + 2.30, gz),
                exhaust=[(-.42, -2.8, 1.32), (.42, -2.8, 1.32)], mg=(.42, 2.6, 1.5), fire=(0, -1.4, 1.65), hits=[(0, 2.4, 1.3), (1.3, 0, 1.3), (-1.3, 0, 1.3), (0, -2.6, 1.2)], hatch=(0, ty - .3, tz + .6))
    return H, T, Gn, W, meta


def face_rot(n):
    """Rotation for a decal whose face normal is n and whose up is as vertical as possible."""
    n = Vector(n).normalized()
    up = Vector((0, 0, 1))
    r = up.cross(n).normalized()
    u = n.cross(r)
    return Matrix((r, u, n)).transposed()


def kv1(m):
    H, T, Gn, W = [], [], [], []
    st, dk = steel(), steel((.03, .03, .03), .3)
    # stepped nose + box hull
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.92, 3.25, .98), (.92, 2.75, .48), (.92, -2.7, .48), (.92, -3.3, .95), (.92, -3.2, 1.2), (.92, 2.55, 1.22)]], .02, 2))
    H.append(hull(m, [(s * .98, y, z) for s in (-1, 1) for y, z in [(2.62, 1.16), (2.35, 1.62), (-2.45, 1.62), (-3.15, 1.35), (-3.25, 1.1), (2.75, 1.10)]], .02, 2))
    H.append(hull(m, [(s * .98, y, z) for s in (-1, 1) for y, z in [(-2.4, 1.0), (-2.4, 1.62), (-3.0, 1.55), (-3.34, 1.3), (-3.3, 1.0)]], .12, 4))
    for s in (-1, 1):
        H.append(box(m, (.74, 6.75, .015), (s * 1.3, 0, 1.28), bevel=.003))
        H.append(box(m, (.02, 6.75, .06), (s * 1.665, 0, 1.26), bevel=.004))
        for y in (3.0, 1.9, .6, -.7, -2.0, -3.05):
            H.append(prism(m, [(0, 0), (.60, 0), (0, .15)], .014, (s * .985, y, 1.29), Matrix(((s, 0, 0), (0, 0, 1), (0, 1, 0))), .002))
        for y in (3.45, -3.45):
            H.append(grid(m, 2, 6, lambda u, v, y=y, s=s: (s * (.95 + .72 * u), y - math.copysign(.09, y) + math.copysign(.2 * math.sin(v * 1.3), y), 1.28 - .26 * v * v), thick=.012))
        H.append(box(m, (.42, .95, .26), (s * 1.34, 1.25 if s > 0 else -1.35, 1.43), bevel=.015, seg=2))
        H.append(box(m, (.44, .03, .06), (s * 1.34, .95 if s > 0 else -1.65, 1.50), bevel=.004))
        H.append(cyl(m, .17, .85, (s * 1.38, -.15 if s > 0 else .1, 1.46), 'y', 18, bevel=.018))
        H.append(bolts(m, [(s * .985, 2.2 - i * .42, 1.52) for i in range(11)], .016, .014, (s, 0, 0)))
        H.append(tube(m, [(s * .55, 3.02, 1.02), (s * .55, 3.36, 1.0), (s * .55, 3.35, .86), (s * .55, 3.12, .84)], .03, 8))
        H += louvres(m, (s * .5, -1.9, 1.63), .7, .75, 8)
        H.append(cyl(st, .075, .35, (s * .35, -1.35, 1.70), n=14, rot=(-65, 0, 0)))
        H.append(cyl(dk, .06, .36, (s * .35, -1.36, 1.70), n=12, rot=(-65, 0, 0)))
    H.append(box(m, (.36, .05, .16), (0, 2.56, 1.42), (-30, 0, 0), .02, 2))
    H.append(box(dk, (.2, .02, .02), (0, 2.60, 1.43), (-30, 0, 0), .0))
    H.append(lathe(m, [(0, .12), (.07, .1), (.11, .04), (.12, -.05)], (.55, 2.52, 1.42), 'y', 16))
    H.append(rod(st, (.55, 2.6, 1.42), (.55, 2.92, 1.43), .016, 8))
    H += lamp(m, (-.55, 2.75, 1.45))
    H += hatch(m, .28, (-.45, 1.75, 1.62)) + periscope(m, (.35, 1.95, 1.62))
    H += hatch(m, .42, (0, -.95, 1.62), dome=.05)
    H.append(bolts(m, [(.46 * math.cos(a), -.95 + .46 * math.sin(a), 1.635) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .014, .014))
    H += spare_links(m, (0, 2.95, 1.13), (-10, 0, 90), .6, .16, 4, link_wide())
    H += cable(st, [(1.05, 2.4, 1.33), (1.1, 1.8, 1.31), (1.04, .3, 1.32), (1.08, -.9, 1.32), (1.05, -2.6, 1.33)])
    H += shovel(st, (-1.2, 2.2, 1.31), (0, 0, 0))
    ty, tz = .35, 1.62
    prof = [(.42, 1.32), (.80, .95), (.90, .2), (.90, -.75), (.72, -1.25), (.35, -1.42)]
    P = []
    for s in (-1, 1):
        for x, y in prof:
            P += [(s * x, y + ty, tz + .05), (s * (x - .14), y * .93 + ty, tz + .74)]
    T.append(hull(m, P, .06, 3))
    T.append(cyl(m, .82, .07, (0, ty, tz + .01), n=36))
    T += hatch(m, .30, (.22, ty - .25, tz + .74), dome=.03)
    T += periscope(m, (-.42, ty + .55, tz + .74)) + periscope(m, (.45, ty + .55, tz + .74)) + periscope(m, (-.45, ty - .85, tz + .74), 180) + periscope(m, (.45, ty - .85, tz + .74), 180)
    T.append(cyl(m, .11, .1, (-.25, ty - .1, tz + .78), n=16, bevel=.015))
    T.append(lathe(m, [(0, .1), (.08, .09), (.13, .03), (.14, -.05)], (.0, ty - 1.38, tz + .4), 'y', 16))
    xf(T[-1], (0, 0, 0))
    T.append(rod(st, (0, ty - 1.4, tz + .4), (0, ty - 1.72, tz + .4), .016, 8))
    for s in (-1, 1):
        T.append(box(m, (.05, .2, .08), (s * .86, ty + .35, tz + .42), (0, s * 12, 0), .015))
        T.append(box(dk, (.02, .13, .015), (s * .885, ty + .35, tz + .425), (0, s * 12, 0), 0))
        T.append(cyl(m, .045, .06, (s * .855, ty + .1, tz + .35), 'x', 12, bevel=.008))
        T.append(handle(m, (s * .82, ty - .35, tz + .6), (s * .82, ty - .8, tz + .6), (s * .07, 0, .02), .012))
        T.append(tube(m, [(s * .74, ty + .6, tz + .76), (s * .74, ty + .6, tz + .83), (s * .74, ty + .3, tz + .83), (s * .74, ty + .3, tz + .76)], .012, 6))
    wh = paint((.55, .54, .48), .7, .2, .3)
    for s in (-1, 1):
        T.append(number('112', wh, (s * .868, ty - .28, tz + .33), .34, face_rot((s, 0, .2))))
    gy, gz = ty + 1.28, tz + .36
    T.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.46, gy - .15, gz - .26), (.42, gy - .2, gz + .3), (.40, gy + .1, gz - .22), (.36, gy + .06, gz + .22)]], .07, 4))
    Gn.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.16, gy, gz - .2), (.15, gy, gz + .14), (.12, gy + .7, gz - .16), (.11, gy + .68, gz + .09)]], .04, 3))
    Gn.append(rod(st, (.26, gy, gz), (.26, gy + .25, gz), .015, 8))
    Gn += gun_barrel(m, [(.08, .3), (.08, .8), (.064, .83), (.057, 1.5), (.05, 2.35)], gy, gz, .038)
    x = -1.3
    wz = .30 + .04
    ys = [2.05, 1.25, .45, -.40, -1.22, -2.05]
    for y in ys:
        W.append((y, wz, .30, wheel_disc(m, y, wz, .30, .50, x, .05, 8, 6, .05, rub=False)))
    for y in (1.35, .0, -1.35):
        W.append((y, 1.06, .11, wheel_disc(m, y, 1.06, .11, .3, x, .02, 6, 0, .01, hub=.05)))
    W.append((2.82, .80, .30, wheel_disc(m, 2.82, .80, .30, .44, x, .04, 10, 6, .05, rub=False)))
    W.append((-2.86, .78, .33, sprocket(m, -2.86, .78, .33, .5, x, 16)))
    circ = [(y, wz, .30) for y in ys] + [(1.35, 1.06, .11), (0, 1.06, .11), (-1.35, 1.06, .11), (2.82, .80, .30), (-2.86, .78, .33)]
    meta = dict(track=dict(x=1.3, width=.7, circles=circ, pitch=.16, sag=(2.6, -2.6, [1.35, 0, -1.35], .05), horn=.08, split=False), ring=(0, ty, tz), trunnion=(0, gy - .1, gz), muzzle=(0, gy + 2.37, gz),
                exhaust=[(-.35, -1.5, 1.85), (.35, -1.5, 1.85)], mg=(.55, 2.9, 1.43), fire=(0, -1.6, 1.7), hits=[(0, 2.7, 1.4), (1.0, 0, 1.4), (-1.0, 0, 1.4), (0, -3.2, 1.3)], hatch=(.22, ty - .25, tz + .8))
    return H, T, Gn, W, meta


def german_cupola(m, x, y, z, r=.33, h=.28):
    o = [lathe(m, [(r * 1.08, 0), (r * 1.08, .03), (r, .04), (r, h - .03), (r * .94, h), (0, h)], (x, y, z), 'z', 28)]
    for i in range(5):
        a = math.pi / 2 + (i - 2) * 1.15
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        o.append(box(m, (.2, .05, .11), (px, py, z + h * .55), (0, 0, math.degrees(a) - 90), .018, 2))
        o.append(box(steel((.015, .02, .02), 0, 0, .12), (.13, .02, .025), (x + (r + .022) * math.cos(a), y + (r + .022) * math.sin(a), z + h * .55), (0, 0, math.degrees(a) - 90), 0))
    for s in (-1, 1):
        o.append(prism(m, [(r * .9 * math.cos(a), r * .9 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 12)], .025, (x, y, z + h + .013), (0, 0, 0 if s > 0 else 180), .008))
    return o


def pz3(m):
    H, T, Gn, W = [], [], [], []
    st, dk = steel(), steel((.03, .03, .03), .3)
    # lower hull, glacis, superstructure
    H.append(hull(m, [(s * .98, y, z) for s in (-1, 1) for y, z in [(2.72, .82), (2.35, .42), (-2.4, .42), (-2.72, .72), (-2.6, 1.05), (1.45, 1.12), (2.45, 1.02)]], .015, 2))
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(1.28, 1.42, 1.02), (1.25, 1.36, 1.50), (1.25, -.95, 1.50), (1.28, -1.0, 1.02)]], .015, 2))
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(1.1, -.93, 1.02), (1.05, -.93, 1.47), (1.02, -2.35, 1.40), (1.08, -2.72, 1.08)]], .015, 2))
    H.append(box(m, (2.42, .02, .30), (0, 1.56, 1.33), (4, 0, 0), .004))  # spaced armour
    H.append(bolts(m, [(x, 1.575, z) for x in np.linspace(-1.15, 1.15, 10) for z in (1.21, 1.45)], .013, .012, (0, 1, 0)))
    H.append(box(m, (.42, .1, .12), (-.62, 1.60, 1.38), bevel=.02, seg=2))
    H.append(box(dk, (.26, .02, .02), (-.62, 1.655, 1.37), bevel=0))
    H.append(lathe(m, [(0, .13), (.07, .12), (.13, .06), (.15, 0)], (.62, 1.56, 1.36), 'y', 18))
    H.append(rod(st, (.62, 1.66, 1.36), (.62, 1.98, 1.36), .018, 8))
    for s in (-1, 1):
        H.append(box(m, (.36, 5.35, .015), (s * 1.27, -.02, 1.03), bevel=.003))
        H.append(box(m, (.02, 5.35, .05), (s * 1.455, -.02, 1.015), bevel=.003))
        for y, d in ((2.72, 1), (-2.72, -1)):
            H.append(grid(m, 2, 6, lambda u, v, y=y, d=d, s=s: (s * (1.09 + .37 * u), y + d * .22 * math.sin(v * 1.3), 1.03 - .22 * v * v), thick=.012))
        H += [box(m, (.42, .36, .035), (s * .52, 1.95, 1.095), (-5, 0, 0), .012, 2)]
        H += lamp(m, (s * .82, 2.35, 1.2), .07)
        H.append(tube(m, [(s * .6, 2.6, .95), (s * .6, 2.85, .93), (s * .6, 2.84, .8), (s * .6, 2.68, .8)], .022, 8))
        H.append(box(m, (.05, .24, .09), (s * 1.285, .95, 1.36), bevel=.015, seg=2))
        H += louvres(m, (s * 1.07, -1.55, 1.30), .06, .9, 8)
        H += hatch(m, .19, (s * .5, -1.35, 1.44)) + hatch(m, .19, (s * .5, -1.95, 1.42))
        H.append(box(m, (.5, .5, .02), (s * .5, -1.35, 1.44), bevel=.004))
        H.append(cyl(st, .075, .5, (s * .5, -2.72, 1.0), 'x', 14, bevel=.01))
        H.append(cyl(dk, .035, .1, (s * .78, -2.78, .99), 'y', 10))
    H.append(box(m, (.7, .42, .2), (0, -2.55, 1.28), bevel=.015))
    for i in range(5):
        H.append(cyl(m, .045, .16, (-.28 + i * .14, -2.55, 1.45), n=10))
    H += spare_links(m, (0, 2.22, 1.10), (-6, 0, 90), .36, .12, 7, link_wide(False))
    H += shovel(st, (-1.3, .3, 1.06), (0, 0, 0))
    H.append(box(wood(), (.16, .3, .15), (1.33, -.35, 1.12), bevel=.01))
    H.append(cyl(st, .02, .8, (1.35, .45, 1.07), 'y', 8))
    H.append(box(m, (.22, .5, .2), (-1.33, -1.9, 1.14), bevel=.015))
    H += cable(st, [(1.15, -1.0, 1.06), (1.2, -1.7, 1.08), (1.1, -2.5, 1.06), (.3, -2.62, 1.4), (-.9, -2.5, 1.4)])
    ty, tz = .28, 1.50
    pr = [(.55, 1.0), (.90, .35), (.92, -.35), (.62, -.92)]
    P = []
    for s in (-1, 1):
        for x, y in pr:
            P += [(s * x, y + ty, tz + .03), (s * (x - .16), y * .9 + ty, tz + .50 - (.05 if y > .9 else 0))]
    T.append(hull(m, P, .015, 2))
    T.append(cyl(m, .78, .05, (0, ty, tz + .01), n=36))
    T += german_cupola(m, 0, ty - .55, tz + .47, .31, .27)
    for s in (-1, 1):
        T.append(box(m, (.035, .46, .30), (s * .865, ty + .18, tz + .27), (0, s * -19, s * 3), .012, 2))
        for dy in (-.18, .16):
            T.append(cyl(m, .02, .1, (s * .90, ty + .2 + dy, tz + .39), 'y', 8))
        T.append(box(m, (.05, .16, .07), (s * .80, ty - .38, tz + .29), (0, s * -19, s * -8), .012))
        for i in range(3):
            T.append(cyl(st, .045, .22, (s * .82, ty + .80 - i * .0, tz + .20 + i * .1), n=12, rot=(-55, 0, s * -32)))
    # stowage bin
    T.append(loft(m, [[(math.sin(a) * (.62 + d), ty - .3 - math.cos(a) * (.78 + d), z) for a in np.linspace(-1.15, 1.15, 12)] + [(math.sin(a) * (.55), ty - .3 - math.cos(a) * .62, z) for a in np.linspace(1.15, -1.15, 12)] for z, d in ((tz + .06, .0), (tz + .40, .0))], smooth=30))
    T.append(box(m, (.9, .3, .02), (0, ty - .98, tz + .41), bevel=.006))
    T.append(box(m, (.18, .22, .03), (.3, ty + .35, tz + .49), bevel=.01))
    wh, bk = paint((.55, .54, .50), .6, .15, .3), paint((.02, .02, .02), .4, .15, .3)
    for s in (-1, 1):
        H += cross((s * 1.272, .15, 1.27), .16, face_rot((s, 0, .06)), wh, bk)
        T.append(number('421', paint((.5, .06, .04), .5, .1, .3), (s * .845, ty - .12, tz + .26), .22, face_rot((s, -.02, .34))) if False else None)
    T = [t for t in T if t]
    T.append(number('421', wh, (0, ty - 1.088, tz + .23), .24, face_rot((0, -1, 0))))
    gy, gz = ty + .98, tz + .24
    T.append(box(m, (1.02, .22, .40), (0, gy - .02, gz), bevel=.03, seg=2))
    Gn.append(box(m, (.95, .02, .36), (0, gy + .19, gz), (0, 0, 0), .006))  # spaced mantlet plate
    Gn.append(box(m, (.36, .2, .28), (0, gy + .1, gz), bevel=.04, seg=2))
    Gn.append(bolts(m, [(x, gy + .205, gz + z) for x in (-.42, -.25, .25, .42) for z in (-.14, .14)], .012, .012, (0, 1, 0)))
    Gn.append(rod(st, (.3, gy, gz), (.3, gy + .42, gz), .016, 8))
    Gn += gun_barrel(m, [(.09, .1), (.09, .36), (.07, .40), (.06, .9), (.045, .95), (.036, 2.42)], gy, gz, .025)
    x = -1.27
    wz = .26 + .035
    ys = [1.62, 1.0, .38, -.24, -.86, -1.5]
    for y in ys:
        W.append((y, wz, .26, wheel_disc(m, y, wz, .26, .24, x, .055, 8, 0, .04, hub=.09)))
    for y in (1.35, .05, -1.25):
        W.append((y, .84, .13, wheel_disc(m, y, .84, .13, .18, x, .035, 6, 0, .01, hub=.05)))
    W.append((2.30, .68, .28, sprocket(m, 2.30, .68, .28, .34, x, 21)))
    W.append((-2.25, .60, .30, wheel_disc(m, -2.25, .60, .30, .2, x, .04, 8, 8, .04, rub=False)))
    circ = [(y, wz, .26) for y in ys] + [(1.35, .84, .13), (.05, .84, .13), (-1.25, .84, .13), (2.30, .68, .28), (-2.25, .60, .30)]
    meta = dict(track=dict(x=1.27, width=.38, circles=circ, pitch=.12, sag=(2.0, -2.0, [1.35, .05, -1.25], .04), horn=.07, split=False), ring=(0, ty, tz), trunnion=(0, gy - .1, gz), muzzle=(0, gy + 2.44, gz),
                exhaust=[(-.78, -2.85, .99), (.78, -2.85, .99)], mg=(.62, 2.0, 1.36), fire=(0, -1.6, 1.5), hits=[(0, 2.3, 1.1), (1.28, 0, 1.3), (-1.28, 0, 1.3), (0, -2.7, 1.1)], hatch=(0, ty - .55, tz + .78))
    return H, T, Gn, W, meta


def tiger(m):
    H, T, Gn, W = [], [], [], []
    st, dk = steel(), steel((.03, .03, .03), .3)
    H.append(hull(m, [(s * .95, y, z) for s in (-1, 1) for y, z in [(3.0, .95), (2.65, .47), (-2.75, .47), (-3.1, .85), (-3.12, 1.2), (3.02, 1.12)]], .02, 2))
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(1.75, 2.18, 1.14), (1.75, 2.12, 1.78), (1.75, -2.95, 1.78), (1.75, -3.10, 1.14)]], .02, 2))
    H.append(hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in [(.93, 2.1, 1.35), (.93, 3.02, 1.14), (.93, 2.1, 1.1), (.93, 3.0, 1.05)]], .015, 2))
    H.append(box(m, (3.0, .05, .3), (0, 2.18, 1.58), (6, 0, 0), .015))
    H.append(box(m, (.52, .11, .17), (-.7, 2.22, 1.56), bevel=.025, seg=2))
    H.append(box(dk, (.3, .02, .022), (-.7, 2.28, 1.56), bevel=0))
    H.append(lathe(m, [(0, .16), (.08, .15), (.16, .07), (.18, 0)], (.7, 2.19, 1.56), 'y', 20))
    H.append(rod(st, (.7, 2.3, 1.56), (.7, 2.62, 1.56), .018, 8))
    for s in (-1, 1):
        # side skirts sections and front mud flaps
        for i, y in enumerate(np.linspace(1.55, -2.45, 5)):
            H.append(box(m, (.02, .92, .12), (s * 1.76, y, 1.10), (0, 0, 0), .006))
            H.append(bolts(m, [(s * 1.772, y + d, 1.13) for d in (-.35, 0, .35)], .012, .01, (s, 0, 0)))
        H.append(box(m, (.78, 1.05, .025), (s * 1.36, 2.68, 1.13), (-3, 0, 0), .008))
        H.append(box(m, (.78, .3, .02), (s * 1.36, 3.28, 1.04), (-34, 0, 0), .008))
        H.append(box(m, (.78, .32, .02), (s * 1.36, -3.2, 1.0), (62, 0, 0), .008))
        H += hatch(m, .27, (s * .95, 1.55, 1.79)) + [tube(m, [(s * .95 + .2 * math.cos(a), 1.55 + .2 * math.sin(a) + .03, 1.83) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)], .01, 5, True)]
        H += lamp(m, (s * 1.15, 2.05, 1.93), .075)
        H.append(tube(m, [(s * .8, 2.95, 1.0), (s * .8, 3.2, .98), (s * .8, 3.19, .82), (s * .8, 3.02, .8)], .03, 8))
        # engine deck grilles
        H += louvres(m, (s * 1.12, -1.55, 1.80), .85, .62, 7) + louvres(m, (s * 1.12, -2.45, 1.80), .85, .5, 6)
        # exhaust shrouds + Feifel filters
        H.append(cyl(st, .11, .62, (s * .52, -3.22, 1.42), n=16, bevel=.02))
        H.append(cyl(dk, .07, .1, (s * .52, -3.22, 1.76), n=12))
        H.append(loft(m, [[(s * .52 + .2 * math.cos(a), -3.14 + .22 * math.sin(a), z) for a in np.linspace(math.pi, 2 * math.pi, 10)] for z in (1.12, 1.62)], closed=False, caps=False))
        H.append(cyl(m, .13, .42, (s * 1.35, -3.22, 1.52), n=16, bevel=.03))
        H.append(tube(m, [(s * 1.35, -3.22, 1.72), (s * 1.3, -3.1, 1.88), (s * 1.0, -2.8, 1.88)], .055, 8))
        H += cable(st, [(s * 1.62, 2.0, 1.80), (s * 1.6, 1.0, 1.81), (s * 1.64, -.4, 1.81), (s * 1.58, -1.0, 1.81)])
        H.append(weld_seam(m, (s * 1.74, 2.11, 1.785), (s * 1.74, -2.94, 1.785)))
    H.append(box(m, (1.0, 1.1, .03), (0, -2.0, 1.80), bevel=.01))
    H += hatch(m, .2, (0, -2.0, 1.81))
    H += shovel(st, (.35, 2.55, 1.28), (-13, 0, 90))
    H.append(cyl(st, .02, 1.2, (1.52, .4, 1.81), 'y', 8))
    H.append(box(wood(), (.35, .32, .18), (-.0, -3.22, .98), bevel=.01))
    ty, tz = .15, 1.78
    # horseshoe turret
    ang = np.linspace(0, math.pi, 15)
    sh = [(.93, .92)] + [(.93 * math.cos(a), -.35 - 1.0 * math.sin(a)) for a in ang] + [(-.93, .92)]
    T.append(prism(m, sh, .80, (0, ty, tz + .43), (0, 0, 0), .025, 2, smooth=40))
    T.append(hull(m, [(s * x, ty + y, tz + z) for s in (-1, 1) for x, y, z in [(.93, .88, .06), (.93, .88, .80), (.86, 1.12, .12), (.86, 1.12, .72)]], .02, 2))
    T.append(cyl(m, .95, .06, (0, ty, tz + .01), n=40))
    T += german_cupola(m, -.48, ty - .45, tz + .83, .36, .30)
    T.append(box(m, (.5, .42, .04), (.45, ty - .05, tz + .85), bevel=.014, seg=2))
    T += [cyl(m, .13, .1, (0.05, ty + .55, tz + .87), n=18, bevel=.03), cyl(m, .09, .05, (.55, ty - .75, tz + .85), n=14, bevel=.01)]
    T.append(loft(m, [[(math.sin(a) * 1.0, ty - .42 - math.cos(a) * 1.28, z) for a in np.linspace(-.95, .95, 12)] + [(math.sin(a) * .9, ty - .35 - math.cos(a) * 1.0, z) for a in np.linspace(.95, -.95, 12)] for z in (tz + .14, tz + .62)], smooth=30))
    wh, bk = paint((.55, .54, .50), .6, .15, .3), paint((.02, .02, .02), .4, .15, .3)
    for s in (-1, 1):
        T.append(cyl(m, .06, .05, (s * .94, ty - .5, tz + .45), 'x', 12, bevel=.01))
        T.append(box(m, (.04, .22, .06), (s * .94, ty + .55, tz + .55), bevel=.014))
        for i in range(3):
            T.append(cyl(st, .05, .24, (s * 1.02, ty + .55 - i * .13, tz + .66), n=12, rot=(-50, 0, s * -25)))
        T += spare_links(m, (s * .965, ty - .02, tz + .38), Matrix(((0, 0, s), (0, 1, 0), (-s, 0, 0))), .5, .13, 4, link_wide()) if s < 0 else []
        T.append(number('131', wh, (s * .955, ty + .1 if s > 0 else ty - .47, tz + .36), .34, face_rot((s, 0, 0))) if s > 0 else number('131', wh, (s * .90, ty - .62, tz + .36), .30, face_rot((s, -.28, 0))))
        H += cross((s * 1.765, -.3, 1.47), .2, face_rot((s, 0, 0)), wh, bk)
    gy, gz = ty + 1.12, tz + .42
    Gn.append(box(m, (1.74, .20, .62), (0, gy + .10, gz), bevel=.04, seg=3))
    Gn.append(cyl(m, .25, .22, (0, gy + .28, gz), 'y', 24, bevel=.05))
    Gn.append(cyl(m, .06, .06, (-.5, gy + .21, gz + .06), 'y', 14, bevel=.01))
    Gn.append(rod(st, (.5, gy + .1, gz), (.5, gy + .42, gz), .018, 8))
    Gn += gun_barrel(m, [(.16, .3), (.155, .7), (.115, .76), (.095, 1.9), (.078, 2.0), (.066, 3.95)], gy, gz, .046)
    mb = gy + 3.93
    Gn.append(lathe(m, [(.075, 0), (.115, .02), (.12, .09), (.085, .11), (.085, .20), (.12, .22), (.125, .33), (.09, .36), (.05, .36)], (0, mb, gz), 'y', 20))
    for s in (-1, 1):
        Gn.append(box(dk, (.03, .075, .1), (s * .085, mb + .155, gz), bevel=.0))
    x = -1.36
    wz = .40 + .04
    ys = [1.92 - i * .53 for i in range(8)]
    for i, y in enumerate(ys):
        off = -.24 if i % 2 == 0 else -.05
        W.append((y, wz, .40, wheel_disc(m, y, wz, .40, .16, x + off, .06, 8, 0, .05, double=False, hub=.13) + (wheel_disc(m, y, wz, .40, .14, x + off + .3, .06, 8, 0, .02, double=False) if i % 2 == 0 else [])))
    W.append((2.68, .72, .36, sprocket(m, 2.68, .72, .36, .62, x, 20)))
    W.append((-2.62, .60, .30, wheel_disc(m, -2.62, .60, .30, .3, x, .03, 8, 8, .04, rub=False)))
    circ = [(y, wz, .40) for y in ys] + [(2.68, .72, .36), (-2.62, .60, .30)]
    meta = dict(track=dict(x=1.36, width=.72, circles=circ, pitch=.13, sag=(2.4, -2.4, ys[1:-1:2], .04), horn=.08, split=True), ring=(0, ty, tz), trunnion=(0, gy, gz), muzzle=(0, mb + .4, gz),
                exhaust=[(-.52, -3.22, 1.85), (.52, -3.22, 1.85)], mg=(.7, 2.65, 1.56), fire=(0, -2.0, 1.85), hits=[(0, 2.6, 1.4), (1.76, 0, 1.45), (-1.76, 0, 1.45), (0, -3.1, 1.3)], hatch=(-.48, ty - .45, tz + 1.15))
    return H, T, Gn, W, meta


TANKS = {
    'ussr_tank_04': (t34, GREEN, None, .85),
    'ussr_tank_06': (kv1, GREEN, None, .9),
    'ger_tank_03': (pz3, GREY, None, .8),
    'ger_tank_06': (tiger, (.24, .185, .085), [(.13, .125, .055)], .95),
}


def build(id_, fast=False):
    reset()
    fn, col, camo, mudz = TANKS[id_]
    m = paint(col, .55, .75, mudz, camo=camo)
    H, T, Gn, W, meta = fn(m)
    H, T, Gn = [[o for o in L if o] for L in (H, T, Gn)]
    if '--raw' in sys.argv:          # quick look without baking
        for o in list(W):
            for q in o[3]:
                mirror(q)
        from preview import shot
        for k, az in (('a', 145), ('b', 25)):
            shot(f'{ROOT}/build/raw_{id_}_{k}.png', (0, .5, 1.1), 12, az, 18, (640, 360), 35, 6, 3.5)
        print('RAW', id_, sum(tris(o) for o in everything()))
        return
    # wheels carry their index in a second UV layer
    wl = []
    wheels = []
    for i, (y, z, r, obs) in enumerate(W):
        o = join(obs, f'w{i}')
        a = o.data.attributes.new('wid', 'FLOAT', 'CORNER')
        a.data.foreach_set('value', [float(i)] * len(o.data.loops))
        wl.append(o)
        wheels.append((y, z, r))
    res = finish(dict(Hull=H, Turret=T, Gun=Gn, WheelsL=wl), id_, 1024 if fast else 2048, 6 if fast else 12)
    w = res['WheelsL']
    l2 = w.data.uv_layers.new(name='path')
    ids = np.zeros(len(w.data.loops), 'f4')
    w.data.attributes['wid'].data.foreach_get('value', ids)
    l2.data.foreach_set('uv', np.stack([ids, np.ones_like(ids)], 1).ravel().astype('f4'))
    for o in res.values():
        if 'wid' in o.data.attributes:
            o.data.attributes.remove(o.data.attributes['wid'])
    t = meta['track']
    tl, tab, L = track(id_ + '_track', -t['x'], t['width'], t['circles'], t.get('link') or link_wide(t['split'], horn=t['horn']), t['pitch'], t['sag'])
    tl.name = tl.data.name = 'TrackL'
    for a, b in ((w, 'WheelsR'), (tl, 'TrackR')):
        o = mirror(a)
        o.name = o.data.name = b
    objs = bpy.data.objects
    root = empty('Tank', (0, 0, 0))
    ring, tr = meta['ring'], meta['trunnion']
    origin(objs['Turret'], ring)
    origin(objs['Gun'], tr)
    for n in ('Hull', 'Turret', 'WheelsL', 'WheelsR', 'TrackL', 'TrackR'):
        parent_to(objs[n], root)
    parent_to(objs['Gun'], objs['Turret'])
    empty('Muzzle', meta['muzzle'], objs['Gun'])
    for i, p in enumerate(meta['exhaust']):
        empty(f'Exhaust{i}', p, objs['Hull'])
    empty('MG', meta['mg'], objs['Hull'])
    empty('Fire', meta['fire'], objs['Hull'])
    empty('Hatch', meta['hatch'], objs['Turret'])
    for i, p in enumerate(meta['hits']):
        empty(f'Hit{i}', p, objs['Hull'])
    d = f'{ROOT}/assets/models/tanks'
    export(f'{d}/{id_}.glb')
    # Godot axes: y -> -z
    json.dump(dict(track_length=round(float(L), 4), path=[[round(float(-a), 4), round(float(b), 4)] for a, b in tab], wheels=[[round(-y, 4), round(z, 4), round(r, 4)] for y, z, r in wheels], **({'muzzle2': [m2[0], m2[2], -m2[1]]} if (m2 := meta.get('muzzle2')) else {})), open(f'{d}/{id_}.json', 'w'))


if __name__ == '__main__':
    import sys as _s
    _s.modules['tanks'] = _s.modules['__main__']
    from park import PARK
    TANKS.update(PARK)
    fast = '--fast' in sys.argv
    for i in [a for a in sys.argv[1:] if not a.startswith('--')] or TANKS:
        build(i, fast)
        if '--shot' in sys.argv:
            from preview import shot
            shot(f'{ROOT}/build/{i}.png', (0, .3, 1.1), 11.5, 145, 22, (1100, 640) if fast else (1400, 800), 35, 16 if fast else 24, 3.5)
