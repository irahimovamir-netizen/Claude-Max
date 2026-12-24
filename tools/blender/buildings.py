"""Military buildings of both armies. Each GLB holds the intact model; JSON holds footprint and anchor points.

python3 buildings.py ussr_bld_08 [--shot]
"""
import json, sys
from kit import *
from city import FOOT, crate, barrel, bagwall, sandbag, heap, plate, brick, nn, bricks, tube

ANCH = {}


def log(m, a, b, r, seed=0):
    a, b = Vector(a), Vector(b)
    n = 7
    P = [a + (b - a) * i / (n - 1) + Vector((nn(seed, i) * .03, nn(i, seed) * .03, nn(seed + 3, i) * .03)) for i in range(n)]
    return tube(m, P, [r * (1 + .10 * nn(i * .8, seed, 2)) for i in range(n)], 9)


LG = lambda ax: wood((.17, .115, .068), ax, .55, 1, .35)
ERD = lambda: earth((.155, .115, .078), .75, .4)
ERB = lambda: earth((.155, .115, .078), 0, .5)


def berm(m, cx, cy, rx_, ry_, h, flat=.55, seed=0, n=30, cut=None, z0=-.12, nz_=.12):
    """Earth mound with flat top; cut(x,y)->True removes height (entrances)."""
    def f(u, v):
        x, y = cx + (u - .5) * 2.1 * rx_, cy + (v - .5) * 2.1 * ry_
        q = (abs((x - cx) / rx_) ** 2.6 + abs((y - cy) / ry_) ** 2.6) ** (1 / 2.6)
        k = min(1, max(0, (1 - q) / (1 - flat)))
        z = h * k * k * (3 - 2 * k) + nz_ * nn(x * 1.3, y * 1.3, seed) * min(1, k * 3) + .05 * nn(x * 4, y * 4, seed)
        if cut:
            z *= cut(x, y)
        return (x, y, z + z0)
    return grid(m, n, n, f, smooth=70)


def ring_berm(m, r0, r1, h, seed=0, gap=None, n=56, k=9):
    """Circular parapet around a gun pit; gap=(angle centre deg, half width deg)."""
    def f(u, v):
        a = -u * 2 * math.pi              # clockwise, so that the faces look up
        r = r0 - .25 + (r1 - r0 + .5) * v
        z = h * math.sin(math.pi * min(1, max(0, v))) ** .7 * (1 + .25 * nn(math.cos(a) * 2, math.sin(a) * 2, seed))
        if gap:
            d = abs((math.degrees(a) - gap[0] + 180) % 360 - 180)
            z *= min(1, max(0, (d - gap[1]) / 14))
        r += .15 * nn(math.cos(a) * 3, math.sin(a) * 3, seed + 2)
        return (r * math.cos(a), r * math.sin(a), z - .06)
    return grid(m, n + 1, k, f, smooth=70)


def net(cx, cy, w, d, z, poles, seed=0, col=(.075, .085, .035)):
    """Camouflage net with holes and rag strips, sagging between poles."""
    rng = np.random.RandomState(seed)
    n = 30
    def zz(x, y):
        s = 0
        t = 0
        for px, py, pz in poles:
            k = 1 / (.25 + math.hypot(x - px, y - py)) ** 2.2
            s += pz * k
            t += k
        return s / t - .35 * (1 - min(1, t * .5)) + .06 * nn(x * 2, y * 2, seed)
    V = [(cx + (i / n - .5) * w, cy + (j / n - .5) * d, 0) for j in range(n + 1) for i in range(n + 1)]
    V = [(x + rng.normal(0, .03), y + rng.normal(0, .03), zz(x, y)) for x, y, _ in V]
    F = []
    for j in range(n):
        for i in range(n):
            if rng.uniform() < .74:
                a = j * (n + 1) + i
                q = [a, a + 1, a + n + 2, a + n + 1]
                if rng.uniform() < .35:
                    q.pop(rng.randint(4))
                F.append(q)
    m = [cloth(tuple(c * k for c in col), .35, .4, .5) for k in (1, 1.7, .6)]
    o = []
    for k in range(3):
        o.append(obj('net', V, [f for i, f in enumerate(F) if (i * 7 + i // 5) % 3 == k], m[k], 60))
        weld_unused(o[-1])
        solid(o[-1], .012)
    w_ = wood((.2, .14, .09), 2, .4)
    for px, py, pz in poles:
        if pz > .3:
            o.append(rod(w_, (px, py, -.1), (px, py, pz + .05), .035, 7))
    return o


def weld_unused(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


def planks(w, d, z, ax='x', col=(.2, .145, .09), t=.05, pw=.2, seed=0, slope=0):
    """Rough board deck."""
    rng = np.random.RandomState(seed)
    o = []
    n = int((d if ax == 'x' else w) / pw)
    m = [wood(tuple(c * k for c in col), 0 if ax == 'x' else 1, .6) for k in (.8, 1, 1.2)]
    for i in range(n):
        p = (i + .5) * pw - n * pw / 2
        L = (w if ax == 'x' else d) * rng.uniform(.95, 1.03)
        if ax == 'x':
            o.append(box(m[i % 3], (L, pw * .94, t), (rng.normal(0, .03), p, z + rng.normal(0, .008) + p * slope), (math.degrees(math.atan(slope)), rng.normal(0, .5), rng.normal(0, .4)), 0))
        else:
            o.append(box(m[i % 3], (pw * .94, L, t), (p, rng.normal(0, .03), z + rng.normal(0, .008) + p * slope), (rng.normal(0, .5), -math.degrees(math.atan(slope)), rng.normal(0, .4)), 0))
    return o


def antenna(h, p=(0, 0, 0), guy=2.2):
    s = steel((.10, .11, .09), .3)
    o = [cyl(s, .035, h, (p[0], p[1], p[2] + h / 2), n=8, r2=.018)]
    for i in range(3):
        a = i * 2.094 + .4
        o.append(rod(steel((.05, .05, .05), .2), (p[0], p[1], p[2] + h * .8), (p[0] + guy * math.cos(a), p[1] + guy * math.sin(a), .0), .008, 4))
    for i in range(4):
        a = i * math.pi / 2
        o.append(rod(s, (p[0], p[1], p[2] + h * .97), (p[0] + .5 * math.cos(a), p[1] + .5 * math.sin(a), p[2] + h * .97 + .1), .008, 4))
    return o


def ussr_hq():
    """Command dugout: thick log roof under turf, steps down, stove pipe, net."""
    o = []
    cut = lambda x, y: 1 - .97 * max(0, min(1, (1.05 - abs(x)) / .25)) * max(0, min(1, (y - 1.4) / .5))
    o.append(berm(ERD(), 0, 0, 5.4, 4.6, 1.75, .52, 1, 40, cut))
    m = LG(1)
    for i in range(8):  # retaining logs around the entrance
        for sx in (-1, 1):
            o.append(log(m, (sx * 1.12, 1.6, .1 + i * .21), (sx * (1.15 + .02 * i), 4.1 - i * .27, .1 + i * .21), .105, i + sx * 9))
    mx = LG(0)
    for i in range(9):  # visible ends of the roof logs above the door
        o.append(log(LG(1), (-1.35 + i * .34, .6, 1.78 + .03 * nn(i, 2)), (-1.35 + i * .34, 2.05, 1.76), .15, i + 40))
    for i in range(7):
        o.append(log(mx, (-1.7, 1.75 - i * .001, .1 + i * .2), (-.5, 1.75, .1 + i * .2), .10, i + 60))
        o.append(log(mx, (.5, 1.75, .1 + i * .2), (1.7, 1.75, .1 + i * .2), .10, i + 70))
    o.append(log(mx, (-1.75, 1.95, 1.55), (1.75, 1.95, 1.55), .15, 81))
    o += [box(steel((.012, .012, .012), 0), (1.0, .05, 1.5), (0, 1.68, .75), bevel=0)]
    dm = wood((.17, .12, .075), 2, .5)
    o += [xf(box(dm, (.24, .05, 1.42), (-.36 + i * .25, 0, .73), bevel=.01), (.72, 2.2, 0), (0, 0, 72)) for i in range(4)]
    for i in range(3):
        o.append(box(LG(0), (1.9, .32, .12), (0, 3.6 - i * .4, .14 - i * .06), bevel=.02))
    o += bagwall([(-2.6, 2.6), (-1.4, 3.2), (-1.25, 4.4)], 4, 3) + bagwall([(2.6, 2.6), (1.4, 3.2), (1.25, 4.4)], 4, 4)
    s = steel((.09, .06, .045), .9)
    o += [cyl(s, .08, 1.0, (-2.2, -.6, 2.0), n=12), lathe(s, [(.15, 0), (.13, .05), (0, .1)], (-2.2, -.6, 2.5), n=12)]
    o += antenna(6.5, (2.6, -1.2, 1.4), 3.4)
    o += net(-.6, -.9, 8.6, 5.6, 2, [(-4.2, -3.2, 1.3), (3.2, -3.3, 1.2), (-4.3, 1.3, 1.5), (3.2, 1.5, 1.9), (-.4, -.8, 2.5)], 5)
    o += crate((3.4, 3.2, 0), yaw=25) + crate((3.5, 3.1, .37), (.6, .4, .3), 50) + barrel((-3.6, 3.3, 0))
    fl = paint((.42, .015, .01), .2, .1, .1)
    o += [cyl(wood((.25, .18, .12), 2, .4), .035, 5.2, (4.3, 1.6, 2.5), n=8), grid(fl, 12, 7, lambda u, v: (4.3 + .03 + 1.45 * u, 1.6 + .14 * math.sin(u * 7) * u, 4.1 + .95 * v - .15 * u), thick=.012)]
    FOOT.append((-4.4, -3.8, 4.4, 3.2, 1.9))
    ANCH.update(smoke=(-2.2, -.6, 2.6), exit=(0, 6.5, 0), gun=(0, 0, 2))
    return o


def ger_hq():
    """Squat concrete bunker with shutter-board marks, steel door, vents, net."""
    c = concrete((.35, .345, .325), .8, .35)
    o = [hull(c, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in [(4.4, -3.2, -.3), (4.4, 3.0, -.3), (4.2, -3.05, 2.35), (4.2, 2.85, 2.35)]], .10, 3)]
    o.append(hull(c, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in [(4.75, -3.5, 2.25), (4.75, 3.35, 2.25), (4.6, -3.35, 2.75), (4.6, 3.2, 2.75)]], .12, 3))
    dk = steel((.012, .012, .012), 0)
    st = paint((.10, .11, .10), .9, .5, .4, rust=.8)
    # stepped doorway
    for k in range(3):
        o.append(box(c, (1.9 - k * .25, .12, 2.15 - k * .1), (-1.6, 3.02 + .10 * (2 - k), 1.0 - k * .03), bevel=.03) if k == 0 else box(dk, (1.35, .05, 1.85), (-1.6, 3.26, .92), bevel=0))
    o += [box(st, (1.15, .08, 1.8), (-1.5, 3.32, .95), (0, 0, 0), .02), cyl(st, .10, .04, (-1.2, 3.38, 1.0), 'y', 12)]
    for z in (.4, .95, 1.5):
        o.append(box(st, (1.1, .04, .06), (-1.5, 3.38, z), bevel=.008))
    o.append(bolts(st, [(-1.5 + sx * .5, 3.37, z) for sx in (-1, 1) for z in np.linspace(.2, 1.7, 7)], .018, .02, (0, 1, 0)))
    for x in (1.2, 3.0):
        for k in range(3):
            o.append(box(c, (1.2 - k * .22, .12, .52 - k * .11), (x, 2.98 + .06 * (2 - k), 1.45), bevel=.02) if k < 2 else box(dk, (.75, .30, .16), (x, 3.0, 1.45), bevel=0))
    for x, y in ((3.0, -1.8), (-3.2, -1.2), (1.0, -2.2)):
        o += [cyl(st, .11, .7, (x, y, 3.0), n=14), lathe(st, [(.22, 0), (.20, .08), (0, .14)], (x, y, 3.32), n=14)]
    o += [berm(ERD(), -5.0, 0, 2.2, 4.4, 1.6, .2, 2, 22), berm(ERD(), 5.0, -.5, 2.2, 4.2, 1.7, .2, 3, 22), berm(ERD(), 0, -4.0, 5.8, 1.9, 1.7, .2, 4, 24)]
    o += bagwall([(-3.4, 4.0), (-3.3, 5.2), (-2.6, 5.7)], 5, 7) + bagwall([(.2, 4.0), (.1, 5.2), (-.6, 5.7)], 5, 8)
    o += antenna(7.5, (3.4, .8, 2.7), 3.2)
    o += net(-.4, -.4, 9.8, 7.0, 3, [(-4.7, -3.3, 2.75), (4.7, -3.3, 2.75), (-4.7, 3.0, 2.8), (4.2, 3.0, 2.8), (0, 0, 3.5), (-6.2, 0, 1.8)], 6, (.085, .085, .045))
    o += crate((2.6, 4.2, 0), yaw=10, col=(.13, .125, .085)) + barrel((3.7, 4.1, 0), (.06, .065, .065)) + barrel((4.2, 4.6, 0), (.06, .065, .065))
    fl = paint((.30, .30, .28), .2, .1, .1)
    FOOT.append((-5.0, -4.0, 5.0, 3.5, 2.8))
    ANCH.update(smoke=(3.0, -1.8, 3.4), exit=(-1.5, 7.5, 0), gun=(0, 3, 2))
    return o


def tripod_crane(h=4.0):
    w, s = LG(2), steel((.10, .085, .075), .8)
    o = [log(w, (1.6 * math.cos(a), 1.6 * math.sin(a), 0), (.05 * math.cos(a), .05 * math.sin(a), h), .075, i) for i, a in enumerate((.5, 2.6, 4.7))]
    o.append(cyl(s, .12, .1, (0, 0, h - .3), 'x', 14))
    for i in range(18):
        o.append(tube(s, [(.02 * (i % 2), .0 + .03 * math.cos(t) * ((i + 1) % 2), h - .45 - i * .08 + .05 * math.sin(t)) if i % 2 else (.03 * math.cos(t), 0, h - .45 - i * .08 + .05 * math.sin(t)) for t in np.linspace(0, 6.28, 7, endpoint=False)], .009, 4, True))
    return o


def engine(p):
    m, s = paint((.12, .13, .12), .9, .3, -1, rust=.6), steel()
    o = [box(m, (.55, 1.1, .5), (0, 0, .65), bevel=.04, seg=2)]
    for sx in (-1, 1):
        o.append(box(m, (.22, 1.05, .35), (sx * .28, 0, 1.0), (0, sx * 28, 0), .03, 2))
        for i in range(6):
            o.append(cyl(s, .035, .14, (sx * .42, -.42 + i * .17, 1.05), 'x', 8))
    o += [cyl(s, .22, .08, (0, .62, .7), 'y', 18), box(LG(0), (.9, .12, .12), (0, .35, .34), bevel=.01), box(LG(0), (.9, .12, .12), (0, -.35, .34), bevel=.01)]
    for x, y in ((-.4, .35), (.4, .35), (-.4, -.35), (.4, -.35)):
        o.append(box(LG(2), (.1, .1, .32), (x, y, .16), bevel=.01))
    return [xf(q, p) for q in o]


def ussr_shop():
    """Open board shed on posts, tripod hoist, road wheels and links lying around."""
    w = LG(2)
    o = []
    for x in (-4.4, -1.5, 1.5, 4.4):
        for y, h in ((-3.0, 2.9), (2.6, 3.9)):
            o.append(log(w, (x, y, -.3), (x, y, h), .12, x + y))
        o.append(log(LG(1), (x, -3.5, 2.75), (x, 3.3, 4.12), .10, x + 5))
    for y, z in ((-3.0, 2.95), (2.6, 3.98)):
        o.append(log(LG(0), (-5, y, z), (5, y, z), .10, y))
    o += [xf(q, (0, -.1, 3.55), (0, 0, 0)) for q in planks(10.4, 7.2, 0, 'x', (.17, .13, .085), .04, .22, 3, 1.37 / 6.8 * 1.0)]
    # back and side walls
    for i in range(12):
        o.append(box(wood((.17, .13, .085), 0, .6), (9.0, .035, .20), (0, -3.1, .15 + i * .215), (0, .3 * nn(i, 3), 0), 0))
        if i < 9:
            o.append(box(wood((.17, .13, .085), 1, .6), (.035, 3.2, .20), (-4.5, -1.5, .15 + i * .215), (.4 * nn(i, 5), 0, 0), 0))
    # bench and tools
    o += [box(LG(0), (3.0, .7, .08), (2.4, -2.5, .9), bevel=.01)] + [box(LG(2), (.1, .1, .9), (x, y, .45), bevel=.01) for x in (1.1, 3.7) for y in (-2.75, -2.25)]
    s = steel()
    o += [box(s, (.2, .3, .2), (1.5, -2.45, 1.05), bevel=.03), rod(s, (2, -2.4, .96), (2.5, -2.6, .96), .02, 6), box(s, (.5, .2, .18), (3.2, -2.5, 1.03), bevel=.02)]
    o += engine((2.6, .9, 0))
    o += [xf(q, (-1.6, 3.9, 0)) for q in tripod_crane(4.3)]
    from tanks import wheel_disc, link_wide
    m = paint((.082, .098, .042), .8, .7, .1)
    for i in range(3):
        o += [xf(q, (-3.4 + i * .05, -1.2, .10 + i * .21), (0, 90, 0)) for q in wheel_disc(m, 0, 0, .41, .2, 0, .07, 8, 6, .04, False)]
    o += [xf(q, (-4.75, 1.2, .43), (0, 12, 0)) for q in wheel_disc(m, 0, 0, .41, .2, 0, .07, 8, 6, .04, False)]
    for i in range(9):
        o += [xf(q, (-1.6 + .02 * nn(i, 1), 2.2 + i * .17, .04), (0, 0, 3 * nn(i, 2))) for q in link_wide()(.5, .17)]
    o += barrel((4.9, 2.3, 0)) + barrel((5.2, 1.6, 0), (.11, .055, .03)) + crate((-3.0, 1.0, 0), yaw=12) + crate((4.6, -1.3, 0), yaw=80)
    o.append(berm(ERB(), 0, .2, 6.5, 5.5, .10, .8, 8, 26, z0=-.06, nz_=.05))
    FOOT.extend([(-4.7, -3.3, 4.7, -2.0, 3), (-4.7, -2, -3, .3, 2), (1.9, .2, 3.3, 1.7, 1)])
    ANCH.update(smoke=None, exit=(0, 7.5, 0))
    return o


def ger_shop():
    """Brick workshop with big gates and a gantry crane."""
    m = brick((.34, .15, .085), .0, .45)
    W, Dp, h = 9.6, 7.0, 4.0
    from city import wall, Dmg
    H = Dmg(h, [], 0, 0)
    HG = lambda x, y: h + 1.7 * (1 - abs(x) / (W / 2)) + .4
    HG.full = 99
    o = []
    o.append(plate(m, [(0, -.3), (W, -.3), (W, h + .3), (W / 2, h + 2.0), (0, h + .3)], [[(W / 2 - 1.95, .02), (W / 2 + 1.95, .02), (W / 2 + 1.95, 3.5), (W / 2 - 1.95, 3.5)]], .4, Matrix(((1, 0, 0, -W / 2), (0, 0, 1, Dp / 2), (0, 1, 0, 0), (0, 0, 0, 1)))))
    o.append(plate(m, [(0, -.3), (W, -.3), (W, h + .3), (W / 2, h + 2.0), (0, h + .3)], [[(W / 2 - .7, 4.2), (W / 2 + .7, 4.2), (W / 2 + .7, 5.0), (W / 2 - .7, 5.0)]], .4, Matrix(((1, 0, 0, -W / 2), (0, 0, 1, -Dp / 2), (0, 1, 0, 0), (0, 0, 0, 1)))))
    win = [[(u, 1.3), (u + 1.3, 1.3), (u + 1.3, 2.9), (u, 2.9)] for u in (.9, 2.9, 4.9)]
    st, tr = steel((.09, .07, .055), .8), concrete((.4, .38, .35), 0, .3)
    for sx in (-1, 1):
        o.append(plate(m, [(0, -.3), (Dp, -.3), (Dp, h), (0, h)], win, .4, Matrix(((0, 0, 1, sx * W / 2), (1, 0, 0, -Dp / 2), (0, 1, 0, 0), (0, 0, 0, 1)))))
        for u in (.9, 2.9, 4.9):
            o.append(box(steel((.03, .035, .04), .2, .3, .25), (.02, 1.3, 1.6), (sx * W / 2, -Dp / 2 + u + .65, 2.1), bevel=0))
            o += [box(st, (.05, .04, 1.6), (sx * W / 2, -Dp / 2 + u + .65 + d, 2.1), bevel=0) for d in (-.32, 0, .32)] + [box(st, (.05, 1.3, .04), (sx * W / 2, -Dp / 2 + u + .65, 2.1 + d), bevel=0) for d in (-.4, 0, .4)]
            o.append(box(tr, (.55, 1.6, .12), (sx * W / 2, -Dp / 2 + u + .65, 1.24), bevel=.015))
        # roof
        rf = steel((.13, .085, .065), .9)
        o.append(grid(rf, 2, 44, lambda u, v: (sx * (W / 2 + .35) * u, (v - .5) * (Dp + .7), h + 2.12 - 2.0 * u + .035 * math.sin(v * 150)), thick=.03, smooth=80))
        o.append(box(paint((.09, .10, .09), .9, .5, .5, rust=.7), (1.95, .07, 3.4), (sx * 2.95, Dp / 2 + .28, 1.72), (0, 0, 0), .015))
        for z in (.4, 1.7, 3.0):
            o.append(box(st, (1.9, .05, .1), (sx * 2.95, Dp / 2 + .34, z), bevel=.01))
    o.append(box(st, (8.6, .08, .12), (0, Dp / 2 + .28, 3.55), bevel=.01))
    o.append(box(steel((.012, .012, .012), .1), (3.9, .05, 3.5), (0, Dp / 2 - .6, 1.75), bevel=0))
    o.append(box(tr, (4.4, .5, .35), (0, Dp / 2 + .02, 3.68), bevel=.02))
    o += [box(m, (.8, .8, 2.0), (2.6, -1.6, 6.0), bevel=.02), box(tr, (.95, .95, .12), (2.6, -1.6, 7.0), bevel=.02)]
    # gantry crane lifting an engine
    y = Dp / 2 + 3.2
    gp = paint((.24, .185, .085), .9, .5, .3, rust=.8)
    for sx in (-1, 1):
        o += [rod(gp, (sx * 2.6, y - 1.1, 0), (sx * 2.6, y, 4.2), .07, 8), rod(gp, (sx * 2.6, y + 1.1, 0), (sx * 2.6, y, 4.2), .07, 8), rod(gp, (sx * 2.6, y - .75, 1.4), (sx * 2.6, y + .75, 1.4), .05, 8)]
        o += [cyl(st, .14, .08, (sx * 2.6, y + d, .14), 'x', 14) for d in (-1.15, 1.15)]
    o += [box(gp, (5.8, .10, .34), (0, y, 4.3), bevel=0), box(gp, (5.8, .26, .04), (0, y, 4.47), bevel=0), box(gp, (5.8, .26, .04), (0, y, 4.13), bevel=0), box(st, (.4, .4, .4), (.3, y, 4.0), bevel=.03), rod(st, (.3, y, 3.8), (.3, y, 2.0), .015, 5)]
    o += [xf(q, (.3, y, .65)) for q in engine((0, 0, 0))[:14]]
    o += barrel((-4.4, 4.7, 0), (.06, .065, .065)) + barrel((-3.8, 5.0, 0), (.24, .185, .085)) + crate((4.4, 5.0, 0), yaw=15, col=(.13, .125, .085)) + crate((4.3, 5.1, .37), yaw=-5, col=(.13, .125, .085))
    FOOT.append((-5.0, -3.7, 5.0, 3.8, 5))
    ANCH.update(smoke=(2.6, -1.6, 7.1), exit=(0, 10, 0))
    return o


def ussr_ammo():
    """Log cellar in an earth rampart, green crates."""
    o = []
    cut = lambda x, y: 1 - .98 * max(0, min(1, (1.2 - abs(x)) / .25)) * max(0, min(1, (y - .3) / .4))
    o.append(berm(ERD(), 0, 0, 4.0, 3.4, 1.7, .45, 11, 36, cut))
    m = LG(1)
    for i in range(8):
        for sx in (-1, 1):
            o.append(log(m, (sx * 1.25, .4, .1 + i * .2), (sx * 1.27, 3.0 - i * .25, .1 + i * .2), .10, i + sx * 7))
    for i in range(8):
        o.append(log(LG(1), (-1.3 + i * .37, -.3, 1.75), (-1.3 + i * .37, .95, 1.72), .13, i + 20))
    o.append(log(LG(0), (-1.6, .75, 1.52), (1.6, .75, 1.52), .12, 30))
    o.append(box(steel((.012, .012, .012), 0), (2.4, .05, 1.6), (0, .35, .75), bevel=0))
    for x, y, z, a in ((-.75, 1.2, 0, 3), (.45, 1.1, 0, -4), (-.7, 1.2, .37, -2), (.4, 1.15, .37, 6), (-.2, 1.3, .74, 2), (2.3, 3.4, 0, 30), (2.4, 3.5, .37, 22), (-2.5, 3.4, 0, -20), (-3.4, 3.0, 0, 70)):
        o += crate((x, y, z), yaw=a)
    # open crate with shells
    br, st = steel((.42, .27, .09), .05, 0, .3), steel((.08, .09, .06), .2)
    for i in range(5):
        o += [cyl(br, .045, .5, (-2.72 + i * .11, 3.38, .43), 'y', 10), cyl(st, .043, .2, (-2.72 + i * .11, 3.73, .43), 'y', 10, r2=.01)]
    from tanks import shovel
    o += shovel(steel(), (1.7, 2.4, .7), (70, 0, 20))
    o += [cyl(paint((.4, .03, .02), .5, .3, .2), .12, .3, (-1.7, 2.3, .5), n=12, r2=.08), box(LG(0), (.9, .9, .4), (3.4, 2.5, .15), bevel=.02), berm(earth((.35, .27, .16), 0, 0), 3.4, 2.5, .42, .42, .28, .1, 3, 10, z0=.3)]
    FOOT.append((-3.3, -2.8, 3.3, 1.6, 1.8))
    ANCH.update(smoke=None, exit=(0, 5, 0))
    return o


def ger_ammo():
    """Concrete cellar in an embankment with steel gates."""
    c = concrete((.35, .345, .325), .8, .35)
    st = paint((.10, .11, .10), .9, .5, .4, rust=.8)
    o = [berm(ERD(), 0, -.6, 4.2, 3.2, 2.0, .45, 12, 34, lambda x, y: 1 - .98 * max(0, min(1, (1.9 - abs(x)) / .25)) * max(0, min(1, (y - .6) / .4)))]
    o.append(hull(c, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in [(2.1, .5, -.2), (2.1, 1.3, -.2), (2.0, .5, 2.25), (2.0, 1.25, 2.25)]], .06, 2))
    o.append(box(c, (4.5, 1.2, .28), (0, 1.1, 2.3), bevel=.05, seg=2))
    for sx in (-1, 1):
        o.append(hull(c, [(sx * 2.0, 1.2, -.2), (sx * 2.35, 1.2, -.2), (sx * 2.4, 3.1, -.2), (sx * 2.7, 3.0, -.2), (sx * 2.0, 1.2, 2.0), (sx * 2.35, 1.2, 2.0), (sx * 2.4, 3.1, .6), (sx * 2.7, 3.0, .6)], .04, 2))
        o.append(box(st, (1.12, .07, 1.85), (sx * .6, 1.33, .95), bevel=.015))
        for z in (.3, .95, 1.6):
            o.append(box(st, (1.05, .05, .08), (sx * .6, 1.38, z), bevel=.01))
        o.append(bolts(st, [(sx * .6 + d, 1.38, z) for d in (-.5, .5) for z in np.linspace(.15, 1.75, 6)], .018, .02, (0, 1, 0)))
        o.append(tube(st, [(sx * .16, 1.4, .8), (sx * .16, 1.48, .8), (sx * .16, 1.48, 1.1), (sx * .16, 1.4, 1.1)], .015, 6))
    k = (.13, .125, .085)
    for x, y, z, a in ((3.4, 2.2, 0, 80), (3.4, 2.2, .37, 86), (3.5, 1.2, 0, 92), (-3.3, 2.6, 0, 10), (-3.2, 2.6, .37, 3)):
        o += crate((x, y, z), yaw=a, col=k)
    wk = wood((.30, .21, .11), 2, .3)
    for i in range(6):  # wicker shell baskets
        x, y = -2.6 - .30 * (i % 3), 3.5 + .32 * (i // 3)
        o += [lathe(wk, [(0, 0), (.13, 0), (.14, .1), (.13, .2), (.14, .3), (.13, .4), (.14, .5), (.13, .7), (.05, .82), (0, .84)], (x, y, 0), n=10)]
    FOOT.append((-3.6, -3.0, 3.6, 1.7, 2.3))
    ANCH.update(smoke=None, exit=(0, 5.5, 0))
    return o


def ussr_fuel():
    """Drums in a banked pit, hand pump, net canopy."""
    o = [ring_berm(ERD(), 2.4, 4.2, 1.0, 3, (90, 24))]
    rng = np.random.RandomState(3)
    for i in range(4):
        for j in range(3):
            if (i, j) != (3, 2):
                o += barrel((-1.4 + i * .66 + rng.normal(0, .03), -1.3 + j * .66 + rng.normal(0, .03), 0), [(.08, .10, .05), (.11, .055, .03), (.09, .09, .08)][rng.randint(3)])
    for i in range(3):
        o += barrel((-1.0 + i * .7, -1.0, .89))
    o += barrel((1.6, .6, 0), lying=70)
    s = paint((.3, .04, .025), .8, .3, .1)
    o += [cyl(steel(), .035, 1.0, (.9, .9, .5), n=8), cyl(s, .09, .3, (.9, .9, 1.05), n=12), rod(steel(), (.9, .9, 1.15), (1.35, .9, 1.35), .015, 6), tube(rubber(), [(.9, .98, 1.0), (.8, 1.4, .8), (.6, 1.8, .1), (.0, 2.2, .04), (-.6, 1.9, .04)], .025, 7)]
    o += net(0, -.3, 6.6, 5.6, 2.4, [(-2.9, -2.6, 2.0), (2.9, -2.6, 2.1), (-2.9, 2.0, 2.5), (2.9, 2.0, 2.4), (0, -.2, 3.0)], 9)
    FOOT.append((-3.2, -3.4, 3.2, 1.6, 1.4))
    ANCH.update(smoke=None, exit=(0, 5, 0))
    return o


def jerry(p, yaw=0, col=(.07, .08, .075)):
    m = paint(col, .8, .5, .05, rust=.6)
    o = [box(m, (.165, .34, .42), (0, 0, .21), bevel=.03, seg=2), box(m, (.03, .28, .3), (.075, 0, .21), (0, 0, 0), .01)]
    for d in (-.05, 0, .05):
        o.append(tube(m, [(d, -.1, .42), (d, -.1, .47), (d, .06, .47), (d, .06, .42)], .012, 5))
    o.append(cyl(m, .035, .06, (0, .13, .44), n=8))
    return [xf(q, p, (0, 0, yaw)) for q in o]


def ger_fuel():
    """Jerrycans and drums under a net behind a low brick wall."""
    m = brick((.32, .14, .08), .2, .4)
    from city import wall, Dmg
    H = Dmg(1.5, [(3.4, -2.6, 2.0, .4)], 4, .4)
    o = [wall(m, (-3.4, -2.6), (3.4, -2.6), H, .3, seed=1)[0], wall(m, (3.4, -2.6), (3.4, 1.6), H, .3, seed=2)[0], wall(m, (-3.4, 1.8), (-3.4, -2.6), H, .3, seed=3)[0]]
    rng = np.random.RandomState(8)
    for i in range(4):
        for j in range(2):
            o += barrel((-2.6 + i * .66, -1.9 + j * .66, 0), [(.06, .065, .065), (.24, .185, .085)][rng.randint(2)])
    o += barrel((-1.9, -1.6, .89), (.06, .065, .065)) + barrel((-1.2, -1.6, .89), (.24, .185, .085))
    for r in range(4):
        for i in range(8):
            o += jerry((.6 + i * .24, -1.9 + r * .42, 0), rng.uniform(-3, 3), [(.07, .08, .075), (.24, .185, .085), (.10, .11, .06)][rng.randint(3)])
    for i in range(6):
        o += jerry((.75 + i * .24, -1.7, .47), rng.uniform(-4, 4))
    o += jerry((-.3, 1.2, 0), 30) + jerry((.2, 1.5, 0), -60)
    o += net(0, -.4, 7.4, 5.4, 2.4, [(-3.3, -2.8, 2.1), (3.3, -2.8, 2.1), (-3.3, 1.9, 2.4), (3.3, 1.9, 2.3), (0, -.3, 2.9)], 4, (.085, .085, .045))
    o += [cyl(paint((.4, .03, .02), .4, .3, .1), .08, .45, (2.6, 1.2, .25), n=12, bevel=.03)]
    FOOT.append((-3.6, -2.8, 3.6, .3, 1.5))
    ANCH.update(smoke=None, exit=(0, 5, 0))
    return o


def ussr_bunker():
    """DZOT: log frame under earth, narrow embrasure, communication trench."""
    o = [berm(ERD(), 0, -.5, 4.0, 3.7, 1.8, .42, 13, 40, lambda x, y: 1 - .98 * max(0, min(1, (1.75 - abs(x)) / .4)) * max(0, min(1, (y - .9) / .5)))]
    mx, my = LG(0), LG(1)
    for i in range(8):
        z = .08 + i * .2
        if i in (4, 5):
            o.append(log(mx, (-2.0, 1.55, z), (-.75, 1.55, z), .11, i))
            o.append(log(mx, (.75, 1.55, z), (2.0, 1.55, z), .11, i + 9))
        else:
            o.append(log(mx, (-2.15 + .1 * nn(i, 1), 1.55, z), (2.15 + .1 * nn(i, 2), 1.55, z), .115, i + 20))
        for sx in (-1, 1):
            o.append(log(my, (sx * 1.8, 1.85, z + .1), (sx * 1.8, -.2, z + .1), .105, i + 40 + sx))
    for i in range(11):
        o.append(log(my, (-2.0 + i * .4, -.8, 1.80 + .02 * nn(i, 4)), (-2.0 + i * .4, 2.15, 1.76), .14, i + 60))
    for i in range(3):
        o.append(log(mx, (-2.35, .9 - i * .7, 2.02), (2.35, .9 - i * .7, 2.02), .12, i + 80))
    o.append(berm(ERD(), 0, -.2, 2.7, 2.0, .42, .5, 21, 22, z0=1.95))
    o.append(box(steel((.01, .01, .01), 0), (1.6, .1, .42), (0, 1.35, .98), bevel=0))
    st = paint((.10, .115, .055), .9, .4, .4, rust=.7)
    o += [cyl(steel((.05, .05, .055), .2), .05, .75, (0, 1.75, .98), 'y', 12), cyl(st, .028, .2, (0, 2.2, .98), 'y', 10), box(st, (.55, .03, .4), (0, 1.62, 1.0), bevel=.01)]
    o += bagwall([(-1.5, 2.2), (-.8, 2.45), (0, 2.5), (.8, 2.45), (1.5, 2.2)], 4, 11)
    o += [log(mx, (-3.0, -2.9 - .001 * i, .1 + i * .2), (-1.0, -3.0, .1 + i * .2), .1, i + 90) for i in range(4)] + crate((2.7, -3.4, 0), yaw=15)
    FOOT.append((-3.0, -3.1, 3.0, 2.4, 2.1))
    ANCH.update(smoke=None, gun=(0, 2.35, .98), exit=(0, -5, 0))
    return o


def ger_bunker():
    """Pillbox: thick rounded concrete, stepped embrasure, dug into a slope."""
    c = concrete((.36, .35, .33), .75, .4)
    n = 28
    def ring(r, z, front=1.0):
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            e = 2.9
            k = (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (-1 / e)
            out.append((r * 1.12 * k * math.cos(a), r * k * math.sin(a), z))
        return out
    o = [loft(c, [ring(2.75, -.3), ring(2.70, .3), ring(2.62, 1.15)], caps=False, smooth=60), loft(c, [ring(2.62, 1.75), ring(2.58, 2.0), ring(2.40, 2.28), ring(1.9, 2.48), ring(.9, 2.56)], smooth=60)]
    # band with embrasure left open at the front (+Y)
    R0 = ring(2.62, 1.15)
    R1 = ring(2.62, 1.75)
    idx = [i for i in range(n) if not (R0[i][1] > 2.0 and abs(R0[i][0]) < 1.2)]
    st_ = idx.index(max(idx[:n // 2]))
    seq = [i for i in range(n)]
    V, F = [], []
    for i in seq:
        V += [R0[i], R1[i]]
    for i in seq:
        k = (i + 1) % n
        if not (R0[i][1] > 2.3 and R0[k][1] > 2.3 and abs(R0[i][0] + R0[k][0]) < 2.2):
            F.append((i * 2, k * 2, k * 2 + 1, i * 2 + 1))
    o.append(obj('band', V, F, c, 60))
    for k in range(4):  # stepped throat
        w, h = 1.35 - k * .24, .60 - k * .10
        y = 2.60 - k * .2
        o += [box(c, (.9, .22, .62), (sx * (w + .45), y, 1.45), bevel=.012) for sx in (-1, 1)] + [box(c, (2.9, .22, .4), (0, y, 1.45 + h / 2 + .2), bevel=.012), box(c, (2.9, .22, .4), (0, y, 1.45 - h / 2 - .2), bevel=.012)]
    o.append(box(steel((.01, .01, .01), 0), (1.9, .05, .6), (0, 1.9, 1.45), bevel=0))
    o += [cyl(steel((.05, .05, .055), .2), .03, .9, (0, 2.45, 1.45), 'y', 12), lathe(steel((.05, .05, .055), .2), [(.03, 0), (.045, .06), (.03, .08)], (0, 2.9, 1.45), 'y', 12)]
    # shell scars
    sc = concrete((.5, .48, .45), 0, .1)
    for a, z, r in ((60, .8, .28), (128, 1.95, .22), (35, 1.75, .2), (100, .5, .3)):
        p = Vector((math.cos(R(a)) * 2.72 * 1.05, math.sin(R(a)) * 2.72, z))
        o.append(roughen(lathe(sc, [(0, .02), (r * .5, .015), (r, .035), (r * 1.1, 0)], p, n=11).__class__ and xf(lathe(sc, [(0, .02), (r * .5, .012), (r * .85, .05), (r * 1.15, -.02)], n=11), p, Vector((math.cos(R(a)), math.sin(R(a)), .15)).to_track_quat('Z', 'Y').to_matrix()), .03, 6, a))
    for o_ in [x for x in o if x.name.startswith('lathe') and False]:
        pass
    o.append(berm(ERD(), 0, -1.6, 5.0, 3.6, 2.15, .3, 14, 36, lambda x, y: 1 - .9 * max(0, min(1, (y + .3) / 1.6)) * max(0, min(1, (3.4 - abs(x)) / 1.0))))
    st = steel((.08, .07, .06), .9)
    o += [cyl(st, .09, .5, (1.2, -.7, 2.75), n=12), lathe(st, [(.17, 0), (.15, .06), (0, .1)], (1.2, -.7, 3.0), n=12)]
    for sx in (-1, 1):
        o.append(tube(st, [(sx * 1.5, .9, 2.42), (sx * 1.5, .9, 2.62), (sx * 1.5, 1.2, 2.62), (sx * 1.5, 1.2, 2.38)], .02, 6))
    o += bagwall([(-2.9, 2.3), (-2.3, 3.1), (-1.5, 3.35)], 3, 15) + bagwall([(2.9, 2.3), (2.3, 3.1), (1.5, 3.35)], 3, 16)
    FOOT.append((-3.4, -3.6, 3.4, 2.9, 2.5))
    ANCH.update(smoke=None, gun=(0, 3.0, 1.45), exit=(0, -6, 0))
    return o


ALL = dict(ussr_bld_01=ussr_hq, ussr_bld_03=ussr_shop, ussr_bld_04=ussr_ammo, ussr_bld_05=ussr_fuel, ussr_bld_08=ussr_bunker,
           ger_bld_01=ger_hq, ger_bld_03=ger_shop, ger_bld_04=ger_ammo, ger_bld_05=ger_fuel, ger_bld_08=ger_bunker)


def main():
    from bases import ALL2, GUN
    ALL.update(ALL2)
    for k in [a for a in sys.argv[1:] if not a.startswith('--')] or ALL:
        reset()
        for d in (FOOT, ANCH, GUN):
            d.clear()
        body = ALL[k]()
        if '--raw' not in sys.argv:
            parts = {k: body}
            if GUN:
                parts |= dict(Gun=GUN['turn'], Barrel=GUN['bar'])
            res = finish(parts, k, 2048, 4, angle=60)
            o = res[k]
            if GUN:
                for n in ('Gun', 'Barrel'):
                    origin(res[n], GUN['pivot'])
                parent_to(res['Barrel'], res['Gun'])
                empty('Muzzle', GUN['muzzle'], res['Barrel'])
            export(f'{ROOT}/assets/models/buildings/{k}.glb')
            g = lambda p: [round(p[0], 2), round(p[2], 2), round(-p[1], 2)] if p else None
            json.dump(dict(foot=[[round(x0, 2), round(-y1, 2), round(x1, 2), round(-y0, 2), h] for x0, y0, x1, y1, h in FOOT], height=round(o.dimensions.z, 2), **{a: g(p) for a, p in ANCH.items()}),
                      open(f'{ROOT}/assets/models/buildings/{k}.json', 'w'))
        print('TRIS', k, sum(tris(o) for o in everything()))
        if '--shot' in sys.argv:
            from preview import shot
            obj('g', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], earth())
            shot(f'{ROOT}/build/{k}.png', (0, 0, 1), 17, 145, 28, (640, 427), 42, 5 if '--raw' in sys.argv else 12, 3.5)


if __name__ == '__main__':
    sys.modules['buildings'] = sys.modules['__main__']
    main()
