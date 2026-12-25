"""Second set of buildings: the US base and types 02, 06, 07, 09, 10 of the USSR and Germany.

Guns stand on a separate node 'Gun' (turns) with a child 'Barrel' (recoil), origin at the pivot.
"""
from kit import *
from city import FOOT, crate, barrel, bagwall, sandbag, plate, nn, tube
from buildings import (ANCH, log, LG, ERD, ERB, berm, ring_berm, net, planks, antenna, tripod_crane, engine, jerry, ussr_hq)

OL = (.080, .088, .040)          # US olive
OLT = (.125, .120, .060)         # faded canvas
SOVG = (.082, .098, .042)
SAND = (.24, .185, .085)
GREY = (.095, .100, .092)
MXZ = lambda x, y: Matrix(((1, 0, 0, x), (0, 0, 1, y), (0, 1, 0, 0), (0, 0, 0, 1)))        # u -> x, v -> z
MYZ = lambda x, y: Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, 0), (0, 0, 0, 1)))        # u -> y, v -> z
DARK = lambda: steel((.010, .010, .010), 0)
MUD = lambda: berm(ERB(), 0, .2, 6.5, 5.5, .10, .8, 8, 26, z0=-.06, nz_=.05)
RED = lambda: paint((.45, .012, .010), .3, .15, -9, rust=0)
WHT = lambda: paint((.66, .64, .58), .3, .3, -9, rust=0)
GUN = {}


def cross_sign(p, n, r, square=False, up=None):
    """Red cross on a white disc or sheet, lying on normal n."""
    q = Vector(n).normalized().to_track_quat('Z', 'Y').to_matrix()
    o = [box(WHT(), (r * 2.3, r * 2.3, .012), bevel=0) if square else cyl(WHT(), r * 1.15, .012, n=36)]
    a = r * .27
    b = r * .8
    o.append(prism(RED(), [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)], .012, (0, 0, .008), bevel=0))
    return [xf(x, p, q) for x in o]


def tent(c, w, d, h, wall=1.5, col=OLT, seed=0, yaw=0, door=True, ropes=True, back=True):
    """Ridge tent, ridge along Y, door at +Y. Returns pieces."""
    m, dk = cloth(col, .3, .45, .45, .7), cloth(tuple(k * .5 for k in col), .2, .3)
    o = []
    sag = lambda v: .10 * math.sin(v * math.pi * 3) ** 2

    def roof(u, v):
        x = (u - .5) * 2
        k = abs(x)
        z = h - (h - wall) * k ** .92 - .12 * math.sin(math.pi * k) - sag(v) * (1 - k * .5) + .015 * nn(x * 5, v * 9, seed)
        return (x * w / 2 * 1.02, (v - .5) * d * 1.02, z)
    o.append(grid(m, 25, 33, roof, thick=.03, smooth=70))
    for sx in (-1, 1):
        o.append(grid(m, 33, 7, lambda u, v: (sx * (w / 2 + .10 * math.sin(math.pi * v) * abs(math.sin(u * math.pi * 6)) + .10 * (1 - v)), (u - .5) * d, wall * v + .02), thick=.02, smooth=70))
        for i in range(7):
            y = (i / 6 - .5) * d
            o.append(rod(wood((.2, .15, .09), 2, .4), (sx * w / 2, y, 0), (sx * w / 2, y, wall + .05), .025, 6))
            if ropes:
                o += [rod(cloth((.35, .3, .2), .1, .2), (sx * w / 2, y, wall), (sx * (w / 2 + 1.0), y, .05), .009, 4), rod(wood((.2, .15, .09), 2, .4), (sx * (w / 2 + 1.05), y, -.1), (sx * (w / 2 + .98), y, .22), .022, 5)]
    for sy, dr in ((1, door), (-1, False)):
        if sy < 0 and not back:
            continue
        ol = [(-w / 2, 0), (w / 2, 0), (w / 2, wall), (w * .25, wall + (h - wall) * .46), (0, h - .06), (-w * .25, wall + (h - wall) * .46), (-w / 2, wall)]
        hole = [[(-.62, .02), (.62, .02), (.34, min(2.05, h - .5)), (-.34, min(2.05, h - .5))]] if dr else []
        o.append(roughen(plate(m, ol, hole, .03, MXZ(0, sy * d / 2)), .02, 1.5, seed))
        if dr:
            o.append(box(DARK(), (1.5, .04, 2.1), (0, sy * (d / 2 - .35), 1.05), bevel=0))
            for sx in (-1, 1):       # flaps tied back
                o.append(grid(m, 6, 9, lambda u, v: (sx * (.62 - .30 * v + .42 * u), sy * (d / 2 + .10 + .16 * math.sin(u * 5 + v * 2)), .05 + 1.95 * v), thick=.02))
    return [xf(q, c, (0, 0, yaw)) for q in o]


def corrugated(m, w, d, r, flat=False):
    """Half-round corrugated shell (Quonset), ridge along Y."""
    return grid(m, 41, 97, lambda u, v: ((r + .030 * math.sin(v * d * 22)) * math.cos(math.pi * u) * w / (2 * r), (v - .5) * d, (r + .030 * math.sin(v * d * 22)) * math.sin(math.pi * u)), thick=.03, smooth=80)


def wheel_(y, z, x, r=.40, w=.20, col=OL, sp=False):
    m = paint(col, .7, .6, .3)
    o = [lathe(rubber(), [(r * .62, -w * .45), (r * .88, -w * .5), (r, -w * .32), (r, w * .32), (r * .88, w * .5), (r * .62, w * .45)], (x, y, z), 'x', 24)]
    if sp:
        o += [cyl(m, .09, w * 1.3, (x, y, z), 'x', 14)] + [rod(m, (x, y, z), (x, y + r * .64 * math.cos(a), z + r * .64 * math.sin(a)), .035, 6) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    else:
        s = 1 if x > 0 else -1
        o += [lathe(m, [(0, s * w * .10), (r * .2, s * w * .12), (r * .28, s * w * .32), (r * .58, s * w * .15), (r * .64, s * w * .42)], (x, y, z), 'x', 20)]
        o.append(bolts(m, [(x + s * w * .34, y + r * .22 * math.cos(a), z + r * .22 * math.sin(a)) for a in np.linspace(0, 6.28, 5, endpoint=False)], .016, .02, (s, 0, 0)))
    return o


def jeep(p, yaw=0, cross=False):
    """Quarter-ton 4x4 seen from every side; about 3.3 m long, forward +Y."""
    m, dk, c = paint(OL, .8, .55, .4), steel((.04, .04, .04), .2), cloth(OLT, .2, .4)
    o = []
    for sx in (-1, 1):
        for y in (-.95, 1.05):
            o += wheel_(y, .37, sx * .62, .37, .17)
        o.append(plate(m, [(-1.55, .48), (1.45, .48), (1.45, .62), (.75, .62), (.62, .95), (.35, .95), (.18, .60), (-.42, .60), (-.55, .98), (-1.55, .98)], [], .03, MYZ(sx * .60, 0)))
        o.append(box(m, (.24, .95, .03), (sx * .70, 1.10, .82), bevel=.008))
        o.append(box(m, (.24, .03, .34), (sx * .70, .64, .67), (18, 0, 0), .008))
        o.append(cyl(steel((.5, .5, .45), 0, .1, .15), .085, .05, (sx * .26, 1.615, .76), 'y', 16))
        o.append(box(m, (.03, .52, .42), (sx * .60, -1.02, .78), bevel=.004))
        o += [box(c, (.44, .42, .12), (sx * .29, -.18, .62), bevel=.04, seg=2), box(c, (.44, .10, .44), (sx * .29, -.42, .88), (-10, 0, 0), .04, 2)]
        o.append(rod(m, (sx * .56, .55, .98), (sx * .56, .42, 1.44), .016, 6))
    o += [hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.46, .58, .98), (.40, 1.58, .92), (.46, .58, .60), (.40, 1.58, .55))], .03, 2), box(m, (1.18, 3.0, .05), (0, -.05, .48), bevel=.01), box(m, (1.20, .03, .50), (0, -1.55, .74), bevel=.01), box(m, (1.46, .06, .14), (0, 1.74, .50), bevel=.02), box(c, (1.1, .40, .12), (0, -1.0, .72), bevel=.04, seg=2)]
    o += [box(m, (.05, .03, .30), (x, 1.62, .72), bevel=0) for x in np.linspace(-.17, .17, 7)]
    o += [rod(m, (-.56, .42, 1.44), (.56, .42, 1.44), .016, 6), rod(m, (-.56, .55, .98), (.56, .55, .98), .016, 6), box(steel((.10, .13, .14), 0, .2, .08), (1.08, .008, .40), (0, .485, 1.20), (16, 0, 0), 0)]
    o += [xf(tube(dk, [(.17 * math.cos(a), .17 * math.sin(a), 0) for a in np.linspace(0, 6.28, 16, endpoint=False)], .013, 6, True), (-.30, .20, 1.00), (55, 0, 0)), rod(dk, (-.30, .22, 1.0), (-.30, .55, .75), .014, 6)]
    o += [xf(q, (0, -1.72, .80), (0, 0, 90)) for q in wheel_(0, 0, 0.001, .34, .15)] + [xf(q, (.48, -1.66, .62), (0, 0, 0)) for q in jerry((0, 0, 0), 90, OL)]
    o += star(m, (0, 1.10, .99), (0, .05, 1), .20) if not cross else cross_sign((0, 1.10, .985), (0, -.05, 1), .22)
    if cross:       # litter frame above the seats
        s = steel((.07, .075, .045), .2)
        o += [tube(s, [(sx * .55, -1.4, .98), (sx * .55, -1.4, 1.55), (sx * .55, .5, 1.55), (sx * .55, .42, 1.2)], .014, 6) for sx in (-1, 1)]
        o += stretcher((-.28, -.45, 1.60), 0) + stretcher((.30, -.45, 1.60), 0)
        for sx in (-1, 1):
            o += cross_sign((sx * .628, -1.05, .80), (sx, 0, 0), .15)
    return [xf(q, p, (0, 0, yaw)) for q in o]


def star(m, p, n, r):
    q = Vector(n).normalized().to_track_quat('Z', 'Y').to_matrix()
    s = prism(WHT(), [(r * (1 if i % 2 == 0 else .382) * math.sin(i * math.pi / 5), r * (1 if i % 2 == 0 else .382) * math.cos(i * math.pi / 5)) for i in range(10)], .008, bevel=0)
    return [xf(s, p, q)]


def stretcher(p, yaw=0, legs=True, blood=False):
    c, w = cloth((.26, .235, .15), .25, .4), wood((.22, .15, .09), 1, .2)
    o = [grid(c, 6, 12, lambda u, v: ((u - .5) * .50, (v - .5) * 1.75, .16 - .05 * math.sin(math.pi * u)), thick=.012)]
    for sx in (-1, 1):
        o.append(rod(w, (sx * .27, -1.10, .16), (sx * .27, 1.10, .16), .02, 8))
        for y in (-.7, .7):
            o.append(box(steel(), (.03, .05, .15), (sx * .27, y, .075), bevel=.004))
    o.append(box(cloth((.12, .11, .07), .3, .3), (.42, .55, .06), (0, .55, .19), bevel=.02, seg=2))
    return [xf(q, p, (0, 0, yaw)) for q in o]


def truck(col, body='box', wood_=None, p=(0, 0, 0), yaw=0):
    """2.5 ton lorry, forward +Y, 6.2 m. body: 'box' signals van, 'flat' bare chassis."""
    m, dk = paint(col, .8, .55, .4), steel((.04, .04, .04), .3)
    o = [box(dk, (.10, 6.0, .16), (sx * .40, 0, .78), bevel=.01) for sx in (-1, 1)]
    for sx in (-1, 1):
        o += wheel_(2.15, .45, sx * .85, .45, .22, col)
        for y in (-1.0, -2.05):
            o += wheel_(y, .45, sx * .80, .45, .34, col)
        o.append(grid(m, 3, 12, lambda u, v: (sx * (.66 + .40 * u), 2.15 + .62 * math.cos(math.pi * v), .66 + .42 * math.sin(math.pi * v)), thick=.03))
        o.append(box(m, (.34, .95, .04), (sx * .88, 1.08, .62), bevel=.01))
        o.append(xf(lathe(steel((.4, .4, .36), 0, .2, .2), [(0, .0), (.10, .02), (.12, .10), (.03, .20)], n=14), (sx * .55, 2.95, 1.16), (90, 0, 0)))
        o.append(plate(m, [(.32, .72), (1.45, .72), (1.45, 1.42), (1.25, 2.05), (.32, 2.05)], [[(.50, 1.38), (1.30, 1.38), (1.15, 1.92), (.50, 1.92)]], .04, MYZ(sx * .84, 0)))
        o.append(box(steel((.05, .07, .08), 0, .3, .08), (.008, .75, .52), (sx * .82, .86, 1.65), bevel=0))
    o += [hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.52, 1.42, 1.44), (.42, 2.92, 1.34), (.52, 1.42, .80), (.42, 2.92, .78))], .05, 2), box(m, (.70, .05, .62), (0, 2.94, 1.05), bevel=.02), box(dk, (1.9, .10, .18), (0, 3.18, .66), bevel=.02), box(m, (1.76, 1.30, .06), (0, .92, 2.08), bevel=.03, seg=2)]
    o += [box(dk, (.04, .03, .56), (x, 2.98, 1.05), bevel=0) for x in np.linspace(-.27, .27, 8)]
    o += [plate(m, [(-.84, .72), (.84, .72), (.84, 2.05), (-.84, 2.05)], [[(-.70, 1.42), (-.05, 1.42), (-.05, 1.92), (-.70, 1.92)], [(.05, 1.42), (.70, 1.42), (.70, 1.92), (.05, 1.92)]], .04, MXZ(0, 1.45)), box(steel((.05, .07, .08), 0, .3, .08), (1.5, .008, .5), (0, 1.43, 1.67), bevel=0), box(m, (1.68, .04, 1.3), (0, .30, 1.4), bevel=0)]
    if body == 'box':
        w = wood_ or m
        o += [box(w, (2.05, 3.25, 1.75), (0, -1.45, 1.92), bevel=.05, seg=2), box(w, (1.70, 3.1, .22), (0, -1.45, 2.88), bevel=.08, seg=2), box(dk, (2.0, 3.2, .10), (0, -1.45, .98), bevel=0)]
        gl = steel((.05, .07, .08), 0, .3, .08)
        for sx in (-1, 1):
            for y in (-2.3, -1.45, -.6):
                o += [box(w, (.05, .62, .52), (sx * 1.03, y, 2.22), bevel=.015), box(gl, (.012, .48, .38), (sx * 1.058, y, 2.22), bevel=0)]
            for z in (1.12, 1.78):
                o.append(box(w, (.03, 3.2, .06), (sx * 1.03, -1.45, z), bevel=.006))
            for y in (-3.0, -1.88, -1.02, .10):
                o.append(box(w, (.03, .06, 1.7), (sx * 1.03, y, 1.92), bevel=.006))
        o += [box(w, (.75, .05, 1.5), (0, -3.09, 1.85), bevel=.015), cyl(dk, .02, .12, (.25, -3.14, 1.85), n=8), box(dk, (.7, .3, .04), (0, -3.3, .75), bevel=0), rod(dk, (-.3, -3.4, .75), (-.3, -3.15, 1.1), .02, 5), rod(dk, (.3, -3.4, .75), (.3, -3.15, 1.1), .02, 5)]
    return [xf(q, p, (0, 0, yaw)) for q in o]


def spool(p, yaw=0, col=(.03, .03, .03), r=.34, w=.42, stand=True):
    k, wd = steel(col, .1), wood((.24, .17, .10), 1, .3)
    o = [lathe(wd, [(0, -w / 2), (r, -w / 2), (r, -w / 2 + .04), (r * .4, -w / 2 + .04), (r * .4, w / 2 - .04), (r, w / 2 - .04), (r, w / 2), (0, w / 2)], (0, 0, r + .06), 'x', 24)]
    for i in range(7):
        o.append(lathe(cloth((.05, .045, .04), .2, .2), [(r * .4, -.028), (r * .74, -.02), (r * .78, 0), (r * .74, .02), (r * .4, .028)], (-w / 2 + .075 + i * .045, 0, r + .06), 'x', 18))
    if stand:
        for sx in (-1, 1):
            o += [rod(k, (sx * (w / 2 + .05), -.32, 0), (sx * (w / 2 + .05), 0, r + .06), .018, 6), rod(k, (sx * (w / 2 + .05), .32, 0), (sx * (w / 2 + .05), 0, r + .06), .018, 6)]
        o.append(rod(k, (-w / 2 - .08, 0, r + .06), (w / 2 + .08, 0, r + .06), .015, 6))
    return [xf(q, p, (0, 0, yaw)) for q in o]


def wire_(pts, r=.012):
    return tube(cloth((.03, .028, .025), .1, .2), [(x + .06 * nn(i, x), y + .06 * nn(y, i), z) for i, (x, y, z) in enumerate(pts)], r, 4)


def shells(m, tip, n, p, L=.75, r=.045, gap=.12, yaw=0, lying=True):
    o = []
    for i in range(n):
        q = lathe(m, [(0, 0), (r * 1.12, 0), (r * 1.12, .02), (r, .03), (r, L * .62), (r * .86, L * .66)], n=12)
        t = lathe(tip, [(r * .86, L * .66), (r * .86, L * .78), (r * .6, L * .90), (0, L)], n=12)
        for x in (q, t):
            xf(x, (i * gap, 0, r if lying else 0), (-90, 0, 0) if lying else (0, 0, 0))
            o.append(xf(x, p, (0, 0, yaw)))
    return o


def leaves(cx, cy, w, d, z, n=26, seed=0):
    """Cut branches stuck into a parapet."""
    rng = np.random.RandomState(seed)
    o = []
    tw = wood((.12, .08, .05), 2, .2)
    ms = [cloth(c, .3, .1) for c in ((.09, .11, .035), (.15, .135, .04), (.06, .085, .03))]
    for i in range(n):
        x, y = cx + rng.uniform(-.5, .5) * w, cy + rng.uniform(-.5, .5) * d
        a = Vector((x, y, z))
        dr = Vector((rng.normal(0, .5), rng.normal(.3, .4), 1)).normalized()
        L = rng.uniform(.5, .95)
        o.append(rod(tw, a, a + dr * L, .012, 4, .004))
        for k in range(9):
            b = a + dr * L * (.25 + .75 * k / 9)
            e = Vector(rng.normal(0, 1, 3)).normalized()
            u = e.cross(dr).normalized() * .035
            e = (e + dr * .4).normalized() * rng.uniform(.09, .17)
            o.append(obj('leaf', [b, b + e * .5 + u, b + e, b + e * .5 - u], [(0, 1, 2, 3), (3, 2, 1, 0)], ms[(i + k) % 3], 60))
    return o


def pit(r0=2.3, r1=3.7, h=.85, seed=1, gap=(-90, 20)):
    return [ring_berm(ERD(), r0, r1, h, seed, gap), berm(ERB(), 0, 0, r0 + .8, r0 + .8, .06, .8, seed + 3, 18, z0=-.03, nz_=.03)]


# ---------------------------------------------------------------- guns: return (base, turning, barrel, pivot, muzzle)
def wheels_gun(m, x, r, w, z=None, solid_=True, spokes=False):
    return [q for sx in (-1, 1) for q in wheel_(0, z or r, sx * x, r, w, SOVG, spokes)]


def trails(m, y0, z0, L, spread, col=None):
    o = []
    for sx in (-1, 1):
        a, b = Vector((sx * .24, y0, z0)), Vector((sx * spread, y0 - L, .20))
        o += [rod(m, a, b, .075, 10, .06), hull(m, [b + Vector(q) for q in ((-.10, -.05, .1), (.10, -.05, .1), (-.24, -.12, -.16), (.24, -.12, -.16), (-.2, -.22, -.12), (.2, -.22, -.12))], .01), cyl(m, .02, .5, b + Vector((0, .3, .14)), 'x', 8), lathe(m, [(.085, -.03), (.095, 0), (.085, .03)], a.lerp(b, .5), n=12)]
    return o


def zis3():
    m, dk, br = paint(SOVG, .8, .5, .15), steel((.05, .05, .05), .2), steel()
    P = (0, .05, 1.02)
    base = [xf(q, (0, 0, 0)) for q in wheels_gun(m, .72, .43, .20)] + [cyl(m, .06, 1.3, (0, 0, .46), 'x', 12), box(m, (.46, .34, .30), (0, -.06, .56), bevel=.04, seg=2)] + trails(m, -.12, .50, 2.6, 1.15)
    # shield: three flat plates with a wavy top
    top = [(.80, .42), (.80, 1.42), (.62, 1.62), (.44, 1.50), (.30, 1.62), (.14, 1.60)]
    ol = top + [(-x, y) for x, y in reversed(top)]
    turn = [plate(m, ol, [[(-.14, .82), (.14, .82), (.14, 1.28), (-.14, 1.28)], [(-.40, 1.14), (-.26, 1.14), (-.26, 1.28), (-.40, 1.28)]], .012, Matrix(((1, 0, 0, 0), (0, -.18, 1, .42), (0, 1, 0, 0), (0, 0, 0, 1)))), box(m, (.30, .60, .34), (0, -.05, .86), bevel=.04, seg=2)]
    turn += [box(m, (1.5, .012, .36), (0, .42, .30), (8, 0, 0), .003)] + [box(m, (.04, .30, .04), (sx * .5, .22, .9), (0, 0, 0), .006) for sx in (-1, 1)] + [cyl(dk, .09, .03, (-.30, -.25, .98), 'x', 14), rod(dk, (-.30, -.25, .98), (-.42, -.25, 1.05), .012, 6)]
    bar = [xf(q, (0, 0, 0)) for q in (box(m, (.24, .36, .28), (0, -.55, 1.02), bevel=.03, seg=2), cyl(m, .075, .8, (0, -.05, 1.02), 'y', 18, r2=.068), cyl(m, .058, 2.25, (0, 1.35, 1.02), 'y', 18, r2=.046), box(m, (.17, 1.55, .10), (0, .15, .90), bevel=.03, seg=2), cyl(m, .040, 1.3, (0, .15, 1.13), 'y', 12))]
    bar += [lathe(m, [(.046, -.05), (.085, .0), (.090, .06), (.062, .09), (.062, .16), (.095, .19), (.098, .30), (.06, .33), (.038, .33)], (0, 2.48, 1.02), 'y', 20)] + [box(dk, (.19, .05, .10), (0, 2.60, 1.02), bevel=0)]
    return base, turn, bar, P, (0, 2.85, 1.02)


def pak40():
    m, dk = paint(SAND, .8, .5, .15, camo=[(.075, .09, .04)]), steel((.05, .05, .05), .2)
    P = (0, .05, .98)
    base = wheels_gun(m, .70, .42, .19, spokes=True) + [cyl(m, .06, 1.25, (0, 0, .44), 'x', 12), box(m, (.46, .34, .30), (0, -.06, .54), bevel=.04, seg=2)] + trails(m, -.12, .48, 2.5, 1.15)
    ol = [(-.92, .55), (-.60, .36), (.60, .36), (.92, .55), (.92, 1.12), (.62, 1.30), (-.62, 1.30), (-.92, 1.12)]
    turn = []
    for dy, k in ((.44, 1.), (.37, .985)):       # double shield, wings bent back
        turn.append(plate(m, [(x * k, y) for x, y in ol if abs(x) < .7], [[(-.15, .72), (.15, .72), (.15, 1.24), (-.15, 1.24)]], .010, Matrix(((1, 0, 0, 0), (0, -.25, 1, dy + .22), (0, 1, 0, 0), (0, 0, 0, 1)))))
        for sx in (-1, 1):
            turn.append(hull(m, [(sx * .60 * k, dy + .13, .36), (sx * .62 * k, dy - .105, 1.30), (sx * .98 * k, dy - .16, .52), (sx * .98 * k, dy - .32, 1.12)] + [(sx * .60 * k, dy + .12, .36), (sx * .62 * k, dy - .115, 1.30), (sx * .98 * k, dy - .17, .52), (sx * .98 * k, dy - .33, 1.12)], 0))
    turn += [bolts(m, [(x, .565 - .25 * (z - .3) + .02, z) for x in (-.5, .5) for z in (.5, .7, .9, 1.1)], .016, .02, (0, 1, .25)), box(m, (.30, .60, .32), (0, -.05, .82), bevel=.04, seg=2), cyl(dk, .09, .03, (-.30, -.25, .95), 'x', 14)]
    bar = [box(m, (.24, .40, .27), (0, -.60, .98), bevel=.03, seg=2), cyl(m, .078, .8, (0, -.05, .98), 'y', 18, r2=.070), cyl(m, .060, 2.2, (0, 1.4, .98), 'y', 18, r2=.050), box(m, (.18, 1.5, .11), (0, .12, .86), bevel=.03, seg=2)]
    bar += [lathe(m, [(.05, -.06), (.095, .0), (.10, .10), (.062, .14), (.062, .24), (.105, .27), (.11, .40), (.07, .44), (.04, .44)], (0, 2.5, .98), 'y', 20)] + [box(dk, (.20, .06, .11), (0, 2.68, .98), bevel=0)]
    return base, turn, bar, P, (0, 2.98, .98)


def m2a1():
    m, dk = paint(OL, .8, .5, .15), steel((.05, .05, .05), .2)
    P = (0, .0, 1.18)
    base = wheels_gun(m, .92, .50, .26) + [cyl(m, .08, 1.6, (0, 0, .52), 'x', 12), box(m, (.60, .42, .40), (0, -.06, .66), bevel=.05, seg=2)] + trails(m, -.15, .56, 3.1, 1.5)
    turn = [box(m, (.42, .75, .42), (0, -.05, 1.0), bevel=.05, seg=2)]
    for sx in (-1, 1):
        turn += [plate(m, [(sx * .22, .62), (sx * .98, .50), (sx * 1.02, 1.20), (sx * .78, 1.52), (sx * .22, 1.52)], [], .012, Matrix(((1, 0, 0, 0), (0, -.22, 1, .58), (0, 1, 0, 0), (0, 0, 0, 1)))), box(m, (.05, .4, .05), (sx * .55, .22, 1.05), bevel=.008), cyl(dk, .11, .03, (sx * .36, -.30, 1.15), 'x', 14)]
        turn.append(plate(m, [(sx * .24, 1.53), (sx * .76, 1.53), (sx * .70, 1.72), (sx * .24, 1.72)], [], .012, Matrix(((1, 0, 0, 0), (0, -.5, 1, 1.0), (0, 1, 0, 0), (0, 0, 0, 1)))))
    bar = [box(m, (.32, .42, .34), (0, -.62, 1.24), bevel=.04, seg=2), cyl(m, .105, .9, (0, .05, 1.24), 'y', 20, r2=.095), cyl(m, .088, 1.35, (0, 1.15, 1.24), 'y', 20, r2=.080), lathe(m, [(.08, -.02), (.094, 0), (.094, .10), (.055, .10)], (0, 1.80, 1.24), 'y', 20), hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.13, -.75, 1.10), (.13, -.75, .94), (.10, 1.25, 1.12), (.10, 1.25, .98))], .03, 2), cyl(m, .07, 1.55, (0, .35, 1.42), 'y', 16, bevel=.01)]
    return base, turn, bar, P, (0, 1.92, 1.24)


def aa40(m, z, n=1, L=2.25, r=.045, clip=True, flash=True, cradle=True):
    """Light automatic gun: receiver, long thin barrel with a flash cone, sights, seats, hand wheels."""
    dk, br, tip = steel((.05, .05, .05), .2), steel((.42, .27, .09), .05, 0, .3), steel((.07, .08, .06), .2)
    c = cloth((.16, .12, .07), .2, .3)
    turn, bar = [], []
    for sx in (-1, 1):
        turn += [plate(m, [(-.50, .52), (.42, .52), (.22, z + .10), (-.20, z + .10)], [[(-.24, .66), (.20, .66), (.08, z - .16), (-.10, z - .16)]], .035, MYZ(sx * .30, 0))]
        turn += [cyl(m, .13, .05, (sx * .33, .0, z), 'x', 18), box(c, (.32, .30, .07), (sx * .78, -.45, .78), bevel=.03, seg=2), box(c, (.32, .06, .26), (sx * .78, -.62, .92), bevel=.03, seg=2), rod(m, (sx * .78, -.45, .74), (sx * .40, -.30, .56), .025, 8), rod(m, (sx * .78, -.1, .55), (sx * .55, -.2, .5), .02, 6), box(m, (.20, .25, .02), (sx * .78, .05, .50), (15, 0, 0), .004)]
        turn += [tube(dk, [(sx * .62, .10 + .13 * math.cos(a), 1.12 + .13 * math.sin(a)) for a in np.linspace(0, 6.28, 16, endpoint=False)], .011, 5, True), rod(dk, (sx * .62, .10, 1.12), (sx * .34, .10, 1.08), .016, 6), rod(dk, (sx * .62, -.03, 1.12), (sx * .62, .23, 1.12), .008, 5)]
        turn += [rod(m, (sx * .30, -.05, z + .05), (sx * .40, .05, z + .40), .014, 6), tube(dk, [(sx * .40 + .10 * math.cos(a), .10, z + .44 + .10 * math.sin(a)) for a in np.linspace(0, 6.28, 14, endpoint=False)], .006, 4, True), rod(dk, (sx * .40 - .1, .10, z + .44), (sx * .40 + .1, .10, z + .44), .004, 4), rod(dk, (sx * .40, .10, z + .34), (sx * .40, .10, z + .54), .004, 4)]
    turn += [cyl(m, .52, .10, (0, 0, .50), n=28, bevel=.01), cyl(m, .30, .22, (0, 0, .36), n=20)]
    bar += [box(m, (.20, .95, .24), (0, -.32, z), bevel=.02, seg=2), box(m, (.16, .55, .16), (0, .30, z - .02), bevel=.02, seg=2), cyl(m, r * 1.45, .75, (0, .85, z), 'y', 16, r2=r * 1.2), cyl(m, r, L, (0, 1.1 + L / 2, z), 'y', 16, r2=r * .8), cyl(m, .035, .8, (0, .45, z - .15), 'y', 12)]
    if flash:
        bar.append(lathe(m, [(r * .8, -.02), (r * 1.0, .0), (r * 1.9, .22), (r * 1.75, .22), (r * .7, .02)], (0, 1.1 + L, z), 'y', 18))
    if clip:       # feed with a clip of rounds
        bar += [box(m, (.18, .24, .22), (0, -.22, z + .22), bevel=.01)] + shells(br, tip, 4, (0, -.42, z + .30), .48, .024, 0) [:0]
        for i in range(4):
            bar += [xf(q, (0, 0, .07 * i)) for q in shells(br, tip, 1, (0, -.42, z + .28), .50, .026)]
    return turn, bar, (0, 1.1 + L + .22, z)


def aa_base(m, wheels=True, r=.36, L=1.9, arms=True):
    """Four-wheeled platform on jacks."""
    o = [box(m, (.42, L * 2, .16), (0, 0, .30), bevel=.03, seg=2)]
    for sx in (-1, 1):
        if arms:
            o += [box(m, (1.3, .20, .12), (sx * .75, .0, .28), bevel=.02, seg=2), cyl(m, .03, .40, (sx * 1.35, 0, .28), n=10), cyl(m, .15, .03, (sx * 1.35, 0, .06), n=18)]
        for y in (-L, L):
            if wheels:
                o += wheel_(y, r + .02, sx * .62, r, .16)
                o.append(cyl(m, .035, .7, (sx * .3, y, r), 'x', 10))
    for y in (-L * .72, L * .72):
        o += [cyl(m, .03, .40, (0, y + .14, .28), n=10), cyl(m, .15, .03, (0, y + .14, .06), n=18)]
    return o


def k61():
    m = paint(SOVG, .8, .5, .15)
    t, b, mz = aa40(m, 1.32, L=1.75, r=.044)
    return aa_base(m), t, b, (0, 0, 1.32), mz


def bofors():
    m = paint(OL, .8, .5, .15)
    t, b, mz = aa40(m, 1.36, L=1.75, r=.050)
    dk = steel((.05, .05, .05), .2)
    b += [lathe(dk, [(.062, 0), (.078, .015), (.062, .03)], (0, 1.12 + i * .045, 1.36), 'y', 12) for i in range(9)]       # recuperator spring
    return aa_base(m), t, b, (0, 0, 1.36), mz


def flak88():
    m, dk = paint(SAND, .8, .5, .15, camo=[(.075, .09, .04), (.12, .055, .03)]), steel((.05, .05, .05), .2)
    z = 1.62
    base = [box(m, (.44, 5.4, .26), (0, 0, .30), bevel=.04, seg=2), box(m, (4.6, .36, .22), (0, 0, .30), bevel=.04, seg=2), lathe(m, [(.62, .0), (.60, .15), (.40, .55), (.36, .85), (0, .85)], (0, 0, .30), n=28)]
    for x, y in ((0, 2.6), (0, -2.6), (2.2, 0), (-2.2, 0)):
        base += [cyl(m, .045, .5, (x, y, .34), n=10), cyl(m, .24, .05, (x, y, .05), n=22, bevel=.008), box(m, (.06, .06, .5), (x + .3 * (y != 0), y + .3 * (x != 0), .2), bevel=.006)]
    turn = [cyl(m, .46, .14, (0, 0, 1.10), n=26, bevel=.01)]
    for sx in (-1, 1):
        turn += [plate(m, [(-.62, 1.10), (.40, 1.10), (.18, z + .16), (-.24, z + .16)], [], .05, MYZ(sx * .28, 0)), cyl(m, .16, .07, (sx * .31, 0, z), 'x', 18), box(cloth((.16, .12, .07), .2, .3), (.30, .28, .06), (sx * .74, -.62, .98), bevel=.03, seg=2), rod(m, (sx * .74, -.62, .95), (sx * .3, -.3, 1.05), .025, 8), tube(dk, [(sx * .56, -.12 + .17 * math.cos(a), 1.36 + .17 * math.sin(a)) for a in np.linspace(0, 6.28, 18, endpoint=False)], .012, 5, True), rod(dk, (sx * .56, -.12, 1.36), (sx * .3, -.12, 1.36), .02, 6), cyl(m, .06, .95, (sx * .16, .36, z - .32), n=12, rot=(-52, 0, 0))]
        # big shield
        turn.append(plate(m, [(sx * .16, .80), (sx * .95, .92), (sx * 1.02, 1.85), (sx * .80, 2.18), (sx * .16, 2.18)], [], .014, Matrix(((1, 0, 0, 0), (0, -.20, 1, .98), (0, 1, 0, 0), (0, 0, 0, 1)))))
    bar = [box(m, (.36, .62, .38), (0, -.92, z), bevel=.04, seg=2), cyl(m, .135, 1.05, (0, -.10, z), 'y', 22, r2=.12), cyl(m, .098, 1.75, (0, 1.25, z), 'y', 22, r2=.085), lathe(m, [(.085, 0), (.098, .01), (.098, .10), (.08, .11)], (0, 2.08, z), 'y', 20), cyl(m, .080, 1.85, (0, 3.05, z), 'y', 20, r2=.062), lathe(m, [(.062, -.05), (.076, .0), (.076, .08), (.045, .08)], (0, 3.98, z), 'y', 18), cyl(m, .075, 1.75, (0, .35, z + .24), 'y', 16, bevel=.01), box(m, (.24, 1.9, .14), (0, .25, z - .20), bevel=.03, seg=2)]
    return base, turn, bar, (0, 0, z), (0, 4.10, z)


def place_gun(g, dy=0.):
    base, turn, bar, p, mz = g
    for q in turn + bar + base:
        xf(q, (0, dy, 0))
    GUN.update(turn=turn, bar=bar, pivot=(p[0], p[1] + dy, p[2]), muzzle=(mz[0], mz[1] + dy, mz[2]))
    ANCH.update(gun=(mz[0], mz[1] + dy, mz[2]), smoke=None, exit=(0, -6, 0))
    return base


# ================================================================ USSR
def ussr_barracks():
    """Long half-dugout with a plank roof, stove pipe, wood pile."""
    o = [berm(ERD(), 0, 0, 6.6, 4.0, .85, .30, 31, 44, lambda x, y: 1 - .97 * max(0, min(1, (1.0 - abs(x)) / .25)) * max(0, min(1, (y - 1.2) / .5)))]
    # gable roof of rough boards with turf at the eaves
    W, D, h0, h1 = 10.6, 5.4, .72, 2.45
    col = (.17, .13, .085)
    for sy in (-1, 1):
        sl = math.degrees(math.atan2(h1 - h0, D / 2))
        L = math.hypot(D / 2, h1 - h0) + .35
        for i in range(48):
            x = -W / 2 + (i + .5) * W / 48
            o.append(box(wood(tuple(c * (.8 + .2 * (i % 3)) for c in col), 1, .6), (W / 48 * .95, L, .035), (x, sy * (D / 4 + .10), (h0 + h1) / 2 - .04 + .02 * (i % 2)), (sy * -sl, 0, .4 * nn(i, sy)), 0))
        for k in (.25, .8):
            o.append(log(LG(0), (-W / 2 - .1, sy * D / 2 * k, h1 - (h1 - h0) * k + .10), (W / 2 + .1, sy * D / 2 * k, h1 - (h1 - h0) * k + .10), .045, k * 9))
    o += [box(wood(col, 0, .6), (W + .1, .26, .05), (0, sy * .10, h1 + .05), (sy * -20, 0, 0), .006) for sy in (-1, 1)]
    for sx in (-1, 1):       # log ends
        for i in range(9):
            z = .1 + i * .24
            y = min(D / 2 - .1, (h1 - z) / (h1 - h0) * D / 2 - .05)
            if y > .15:
                o.append(log(LG(1), (sx * (W / 2 - .15), -y, z), (sx * (W / 2 - .15), y, z), .115, i + sx * 30))
        o.append(box(steel((.05, .06, .065), 0, .3, .1), (.05, .6, .42), (sx * (W / 2 - .02), 0, 1.45), bevel=0))
        o += [box(wood((.3, .25, .17), 1, .3), (.08, .72, .05), (sx * (W / 2), 0, 1.45 + d), bevel=0) for d in (-.23, .23)] + [box(wood((.3, .25, .17), 2, .3), (.08, .05, .46), (sx * (W / 2), d, 1.45), bevel=0) for d in (-.33, 0, .33)]
    # dormer porch with steps down
    for sx in (-1, 1):
        for i in range(8):
            o.append(log(LG(1), (sx * 1.0, 1.4, .06 + i * .21), (sx * 1.0, 3.7 - i * .12, .06 + i * .21), .10, i + sx * 50))
    o += [box(wood(col, 1, .6), (1.32, 2.7, .05), (sx * .60, 2.35, 1.98), (0, sx * 24, 0), 0) for sx in (-1, 1)] + [box(DARK(), (1.75, .05, 1.7), (0, 2.6, .85), bevel=0)]
    dm = wood((.20, .14, .085), 2, .5)
    o += [xf(box(dm, (.21, .05, 1.55), (-.40 + i * .22, 0, .78), bevel=.008), (.42, 2.95, 0), (0, 0, 62)) for i in range(4)]
    s = steel((.09, .06, .045), .9)
    for x, y in ((-2.8, -.9), (3.2, .9)):
        o += [cyl(s, .09, 1.5, (x, y, 2.4), n=12), lathe(s, [(.17, 0), (.15, .05), (0, .12)], (x, y, 3.17), n=12)]
    rng = np.random.RandomState(6)       # wood pile
    for r in range(5):
        for i in range(9 - r % 2):
            o.append(cyl(LG(1), rng.uniform(.075, .10), .75, (3.0 + i * .19 + (r % 2) * .09, 4.2 + rng.normal(0, .02), .09 + r * .165), 'y', 8))
    o += [cyl(LG(2), .22, .42, (2.3, 4.6, .2), n=12), rod(wood((.3, .2, .12), 2), (2.25, 4.6, .42), (2.75, 4.75, .85), .017, 6), box(steel(), (.03, .16, .09), (2.26, 4.6, .45), bevel=.004)]
    o += bagwall([(-1.4, 3.4), (-1.6, 4.4)], 3, 21) + crate((-3.4, 4.3, 0), yaw=8) + barrel((-4.4, 4.2, 0))
    FOOT.append((-5.6, -3.0, 5.6, 2.9, 2.2))
    ANCH.update(smoke=(-2.8, -.9, 3.2), exit=(0, 6.4, 0))
    return o


def izba(p, yaw=0):
    """Village log house with carved window frames and a thatched roof."""
    o = []
    W, D, h = 5.2, 4.6, 2.35
    for i in range(12):
        z = .1 + i * .195
        for sy in (-1, 1):
            o.append(log(LG(0), (-W / 2 - .22, sy * D / 2, z), (W / 2 + .22, sy * D / 2, z), .108, i + sy * 7))
        for sx in (-1, 1):
            o.append(log(LG(1), (sx * W / 2, -D / 2 - .22, z + .09), (sx * W / 2, D / 2 + .22, z + .09), .108, i + sx * 13))
    th = cloth((.20, .155, .080), .6, .3, 1.2)
    for sx in (-1, 1):
        o.append(grid(th, 12, 40, lambda u, v: (sx * u * (W / 2 + .55), (v - .5) * (D + 1.1), h + 1.95 - 2.05 * u + .05 * nn(u * 4, v * 14, sx) + .015 * math.sin(v * 160)), thick=.16, smooth=60))
    for sy in (-1, 1):
        o.append(plate(wood((.18, .135, .085), 2, .6), [(-W / 2, h), (W / 2, h), (0, h + 1.85)], [], .06, MXZ(0, sy * (D / 2 + .02))))
        o.append(box(wood((.30, .25, .16), 0, .4), (.10, .10, .10), (0, sy * D / 2, h), bevel=.01))
    gl, fr = steel((.05, .06, .065), 0, .3, .1), paint((.20, .30, .34), .9, .3, .2, rust=0)
    for x in (-1.45, .15):
        o += [box(gl, (.62, .05, .80), (x, D / 2 + .10, 1.35), bevel=0)] + [box(fr, s, (x + dx, D / 2 + .13, 1.35 + dz), bevel=.006) for s, dx, dz in (((.09, .05, 1.0), -.36, 0), ((.09, .05, 1.0), .36, 0), ((.86, .06, .10), 0, -.46), ((.90, .07, .16), 0, .50), ((.62, .03, .03), 0, .10), ((.03, .03, .8), 0, 0))]
        o += [box(fr, (.34, .03, .92), (x + sx * .62, D / 2 + .13, 1.35), (0, 0, 0), .006) for sx in (-1, 1)]
    o += [box(wood((.17, .12, .075), 2, .5), (.85, .06, 1.75), (1.75, D / 2 + .11, 1.0), bevel=.01), box(LG(0), (1.3, .7, .14), (1.75, D / 2 + .5, .12), bevel=.01)]
    br = brick((.34, .17, .10), .3, .3)
    o += [box(br, (.55, .55, 1.5), (-.7, -.6, h + 1.9), bevel=.02), box(br, (.66, .66, .12), (-.7, -.6, h + 2.6), bevel=.01)]
    return [xf(q, p, (0, 0, yaw)) for q in o]


def ussr_hospital():
    """Village house and a large tent with red crosses, stretchers."""
    o = [MUD()] + izba((-3.1, -.6, 0)) + tent((2.9, -.2, 0), 4.6, 5.8, 3.1, 1.45, (.20, .185, .105), 2)
    a = math.atan2(3.1 - 1.45, 2.3)
    for sx in (-1, 1):
        o += cross_sign((2.9 + sx * 1.25, -.2, 2.30 + .02), (sx * math.sin(a), 0, math.cos(a)), .72)
    o += cross_sign((2.9, 2.74, 2.52), (0, 1, 0), .26)
    fl = WHT()
    o += [cyl(wood((.25, .18, .12), 2, .4), .035, 4.4, (-.15, 2.9, 2.1), n=8), grid(fl, 12, 7, lambda u, v: (-.12 + 1.3 * u, 2.9 + .12 * math.sin(u * 7) * u, 3.25 + .85 * v - .12 * u), thick=.012)]
    o += [q for sg in (-1, 1) for q in cross_sign((.52, 2.9 - .015 + sg * .03, 3.62), (0, sg, 0), .28)[1:]]
    o += stretcher((1.3, 4.0, 0), 80) + stretcher((3.6, 4.2, 0), 100) + stretcher((-4.6, 2.9, 0), 85) + crate((4.9, 3.3, 0), yaw=20) + crate((4.9, 3.3, .37), (.5, .4, .3), 0, (.5, .48, .4)) + barrel((-.9, 2.6, 0))
    FOOT.extend([(-5.9, -3.1, -.4, 2.0, 3), (.6, -3.1, 5.2, 2.7, 2.6)])
    ANCH.update(smoke=(-3.8, -1.2, 5.0), exit=(0, 6.6, 0))
    return o


def ussr_comms():
    """Signals lorry with a plywood body, tall guyed mast, field wires."""
    ply = wood((.21, .19, .095), 0, .25)
    o = [MUD()] + truck(SOVG, 'box', ply, (-1.2, -.1, 0), 90)
    o += antenna(11.5, (3.6, -1.4, 0), 3.4)
    s = steel((.10, .11, .09), .3)
    for i in range(3):
        a = i * 2.094 + .4
        o.append(rod(s, (3.6, -1.4, 5.5), (3.6 + 2.6 * math.cos(a), -1.4 + 2.6 * math.sin(a), 0), .008, 4))
        o.append(rod(LG(2), (3.6 + 3.4 * math.cos(a), -1.4 + 3.4 * math.sin(a), -.15), (3.6 + 3.45 * math.cos(a), -1.4 + 3.45 * math.sin(a), .35), .03, 6))
    # poles with field telephone lines
    for i, (x, y) in enumerate(((-5.2, 2.8), (.4, 3.4), (5.0, 2.6))):
        o += [log(LG(2), (x, y, -.3), (x + .05, y, 3.4), .06, i), box(LG(0), (.7, .06, .07), (x, y, 3.15), bevel=.006)] + [lathe(paint((.5, .5, .45), .1, .2, -9), [(0, 0), (.03, 0), (.035, .06), (.02, .1), (0, .1)], (x + d, y, 3.18), n=8) for d in (-.28, 0, .28)]
    for d in (-.28, 0, .28):
        for (x0, y0), (x1, y1) in (((-5.2, 2.8), (.4, 3.4)), ((.4, 3.4), (5.0, 2.6))):
            o.append(tube(steel((.03, .03, .03), .1), [(x0 + (x1 - x0) * t + d, y0 + (y1 - y0) * t, 3.27 - .45 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)], .008, 4))
    o += [wire_([(.4, 3.4, 3.2), (.5, 3.2, 1.5), (.4, 2.4, .1), (.2, 1.5, .05), (0, 1.1, 1.0)]), wire_([(3.6, -1.4, 1.0), (2.8, -.8, .1), (2.4, -.4, .1), (1.9, -.2, 1.2)])]
    o += spool((1.6, 2.4, 0), 25) + spool((-3.4, 2.7, 0), -15, r=.28, w=.34)
    o += [box(LG(0), (1.3, .6, .05), (-1.0, 2.4, .72), bevel=.006)] + [box(LG(2), (.07, .07, .7), (-1.0 + x, 2.4 + y, .35), bevel=.005) for x in (-.55, .55) for y in (-.22, .22)]
    o += [box(paint((.09, .10, .05), .7, .2, -9), (.42, .28, .30), (-1.25, 2.42, .90), bevel=.01), box(leather((.05, .03, .02)), (.26, .2, .16), (-.75, 2.4, .83), bevel=.01), tube(steel((.02, .02, .02)), [(-.84, 2.4, .94), (-.75, 2.4, .97), (-.66, 2.4, .94)], .018, 6)]
    o += crate((3.0, 2.0, 0), yaw=30) + barrel((-4.4, -1.8, 0)) + net(-1.4, -.2, 7.4, 4.6, 3, [(-5.0, -2.4, 2.4), (2.2, -2.4, 2.5), (-5.0, 2.0, 2.7), (2.2, 1.9, 2.8), (-1.2, -.1, 3.5)], 15)
    FOOT.extend([(-4.5, -1.3, 2.3, 1.2, 2.8), (3.2, -1.8, 4.0, -1.0, 3)])
    ANCH.update(smoke=None, exit=(0, 6.4, 0))
    return o


def ussr_aa():
    o = pit(2.5, 3.9, .95, 41) + place_gun(k61())
    br, tip = steel((.42, .27, .09), .05, 0, .3), steel((.08, .09, .06), .2)
    for x, y, a in ((2.0, 1.2, 60), (-2.1, 1.0, 110), (1.9, -1.4, -30)):
        o += crate((x, y, 0), yaw=a)
    o += crate((2.05, 1.2, .37), yaw=66) + shells(br, tip, 5, (-2.3, 1.0, .37), .50, .028, .07, 20) + [log(LG(0), (-1.0, -3.0 - .5 * i, .02), (1.0, -3.0 - .5 * i, .02), .08, i) for i in range(3)]
    o += leaves(0, 3.1, 4.5, .7, .75, 16, 3) + leaves(3.0, .3, .7, 3.0, .75, 8, 4) + leaves(-3.0, .3, .7, 3.0, .75, 8, 5)
    FOOT.append((-2.6, -2.4, 2.6, 2.6, 1.0))
    return o


def ussr_gun():
    """76 mm divisional gun behind an earth parapet, cut branches."""
    o = [ring_berm(ERD(), 2.6, 4.2, .82, 51, (-90, 62)), berm(ERB(), 0, -.8, 3.2, 3.4, .06, .8, 4, 18, z0=-.03, nz_=.03)] + place_gun(zis3(), .4)
    br, tip = steel((.42, .27, .09), .05, 0, .3), steel((.08, .09, .06), .2)
    o += crate((2.2, -1.6, 0), (1.05, .55, .36), 80) + crate((2.25, -1.6, .37), (1.05, .55, .36), 86) + crate((-2.2, -2.0, 0), (1.05, .55, .36), 100) + shells(br, tip, 4, (-2.42, -1.8, .37), .82, .045, .12, 10)
    for i in range(6):
        o += [xf(q, (0, 0, 0)) for q in [cyl(br, .046, .56, (1.4 + .16 * nn(i, 3), -2.9 + i * .17, .05), 'x', 10, rot=(0, 90, 40 * nn(i, 7)))]]
    o += leaves(0, 3.5, 5.0, .7, .62, 22, 6) + leaves(3.0, 1.2, .8, 2.4, .6, 8, 7) + leaves(-3.0, 1.2, .8, 2.4, .6, 8, 8)
    from tanks import shovel
    o += shovel(steel(), (-1.9, -.2, .7), (75, 0, 160))
    FOOT.append((-2.6, -2.2, 2.6, 2.6, 1.2))
    return o


# ================================================================ Germany
def ger_barracks():
    """Timber hut on brick piers, gable roof, shutters."""
    W, D, z0, h = 10.8, 5.0, .55, 2.5
    b, w, rf = brick((.32, .14, .08), .2, .4), wood((.115, .105, .075), 2, .45), steel((.055, .055, .052), .3, .2, .8)
    o = [MUD()] + [box(b, (.45, .45, z0 + .2), (x, y, z0 / 2 - .1), bevel=.01) for x in np.linspace(-W / 2 + .3, W / 2 - .3, 6) for y in (-D / 2 + .25, 0, D / 2 - .25)]
    o.append(box(LG(0), (W, D, .16), (0, 0, z0 + .05), bevel=.01))
    wins = [-4.2, -2.6, 2.6, 4.2]
    hol = [[(x - .42, z0 + 1.0), (x + .42, z0 + 1.0), (x + .42, z0 + 1.95), (x - .42, z0 + 1.95)] for x in wins]
    dr = [[(-.52, z0 + .12), (.52, z0 + .12), (.52, z0 + 2.12), (-.52, z0 + 2.12)]]
    gl, fr = steel((.05, .06, .065), 0, .3, .1), paint((.42, .40, .34), .9, .3, .2, rust=0)
    for sy in (-1, 1):
        o.append(plate(w, [(-W / 2, z0), (W / 2, z0), (W / 2, z0 + h), (-W / 2, z0 + h)], hol + (dr if sy > 0 else [[(x - .42, z0 + 1.0), (x + .42, z0 + 1.0), (x + .42, z0 + 1.95), (x - .42, z0 + 1.95)] for x in (-.9, .9)]), .08, MXZ(0, sy * D / 2)))
        for i in range(37):
            x = -W / 2 + i * W / 36
            if all(abs(x - q) > .5 for q in wins) and (abs(x) > .6 or sy < 0) and (sy > 0 or abs(abs(x) - .9) > .5):
                o.append(box(w, (.05, .03, h), (x, sy * (D / 2 + .05), z0 + h / 2), bevel=0))
        for x in wins + ([-.9, .9] if sy < 0 else []):
            o.append(box(gl, (.84, .02, .95), (x, sy * D / 2, z0 + 1.475), bevel=0))
            o += [box(fr, s, (x + dx, sy * (D / 2 + .06), z0 + 1.475 + dz), bevel=.004) for s, dx, dz in (((.07, .04, 1.05), -.44, 0), ((.07, .04, 1.05), .44, 0), ((.95, .04, .07), 0, -.5), ((.95, .04, .07), 0, .5), ((.04, .03, .95), 0, 0), ((.84, .03, .035), 0, .12))]
            sh = paint((.10, .125, .09), .9, .4, .3, rust=0)
            for k in (-1, 1):
                o.append(xf(box(sh, (.42, .035, .98), (k * .21, 0, 0), bevel=.006), (x + k * .48, sy * (D / 2 + .075), z0 + 1.475), (0, 0, sy * k * (6 + 8 * nn(x, k)))))
    for sx in (-1, 1):
        o.append(plate(w, [(-D / 2, z0), (D / 2, z0), (D / 2, z0 + h), (0, z0 + h + 1.45), (-D / 2, z0 + h)], [[(-.4, z0 + 1.0), (.4, z0 + 1.0), (.4, z0 + 1.95), (-.4, z0 + 1.95)]], .08, MYZ(sx * W / 2, 0)))
        o += [box(gl, (.02, .8, .95), (sx * W / 2, 0, z0 + 1.475), bevel=0), box(fr, (.04, .04, .95), (sx * (W / 2 + .05), 0, z0 + 1.475), bevel=0)]
        for i in range(17):
            y = -D / 2 + i * D / 16
            if abs(y) > .46:
                hh = h + 1.45 * (1 - abs(y) / (D / 2))
                o.append(box(w, (.03, .05, hh - .05), (sx * (W / 2 + .05), y, z0 + hh / 2), bevel=0))
    for sy in (-1, 1):
        o.append(grid(rf, 60, 7, lambda u, v: ((u - .5) * (W + .8), sy * v * (D / 2 + .45), z0 + h + 1.55 - 1.72 * v + .02 * nn(u * 9, v * 3, sy) + (.014 if int(u * 60) % 6 == 0 else 0)), thick=.05, smooth=30))
    o += [box(rf, (W + .85, .3, .04), (0, 0, z0 + h + 1.58), bevel=.01)]
    o += [box(DARK(), (1.0, .05, 2.0), (0, D / 2 - .25, z0 + 1.1), bevel=0), xf(box(w, (.98, .05, 1.98), (-.49, 0, 0), bevel=.01), (.50, D / 2 + .06, z0 + 1.12), (0, 0, 68))] + [box(LG(0), (1.5, .34, .12), (0, D / 2 + .95 - i * .32, .12 + i * .19), bevel=.01) for i in range(3)]
    st = steel((.09, .07, .055), .8)
    for x in (-3.4, 3.4):
        o += [cyl(st, .10, 1.4, (x, -1.0, z0 + h + 1.5), n=12), lathe(st, [(.18, 0), (.16, .05), (0, .13)], (x, -1.0, z0 + h + 2.22), n=12)]
    o += crate((3.3, 3.5, 0), yaw=12, col=(.13, .125, .085)) + jerry((4.3, 3.4, 0), 20) + jerry((4.55, 3.5, 0), 10) + bagwall([(-1.7, 3.0), (-1.9, 4.4)], 3, 31) + [box(LG(0), (2.0, .3, .05), (-3.8, 3.3, .45), bevel=.008)] + [box(LG(2), (.08, .26, .45), (-3.8 + d, 3.3, .22), bevel=.005) for d in (-.8, .8)]
    FOOT.append((-5.5, -2.7, 5.5, 2.8, 3.6))
    ANCH.update(smoke=(-3.4, -1.0, z0 + h + 2.35), exit=(0, 6.2, 0))
    return o


def ger_hospital():
    """Stone farmhouse with a red cross sheet on the roof."""
    sm = concrete((.40, .37, .31), .6, .35)
    sb = brick((.30, .27, .22), .4, .35)
    W, D, h = 8.6, 5.6, 3.1
    o = [MUD()]
    wins = (-3.0, -1.35, 1.6, 3.2)
    H = lambda xs: [[(x - .42, 1.05), (x + .42, 1.05), (x + .42, 2.25), (x - .42, 2.25)] for x in xs]
    gl, fr, sh = steel((.05, .06, .065), 0, .3, .1), paint((.45, .42, .36), .9, .3, .2, rust=0), paint((.09, .13, .10), .9, .4, .3, rust=0)
    for sy in (-1, 1):
        o.append(plate(sb, [(-W / 2, -.3), (W / 2, -.3), (W / 2, h), (-W / 2, h)], H(wins) + ([[(-.35, .02), (.75, .02), (.75, 2.15), (-.35, 2.15)]] if sy > 0 else []), .35, MXZ(0, sy * D / 2)))
        for x in wins:
            o += [box(gl, (.84, .03, 1.2), (x, sy * D / 2, 1.65), bevel=0), box(sm, (1.1, .45, .12), (x, sy * D / 2, .99), bevel=.015), box(sm, (1.15, .42, .20), (x, sy * D / 2, 2.35), bevel=.015), box(fr, (.05, .06, 1.2), (x, sy * (D / 2 + .03), 1.65), bevel=0), box(fr, (.84, .06, .05), (x, sy * (D / 2 + .03), 1.85), bevel=0)]
            for k in (-1, 1):
                o.append(box(sh, (.42, .05, 1.24), (x + k * .68, sy * (D / 2 + .21), 1.65), bevel=.008))
                o += [box(sh, (.36, .06, .025), (x + k * .68, sy * (D / 2 + .22), 1.15 + j * .125), bevel=0) for j in range(9)]
        for x in (-W / 2, W / 2):
            o += [box(sm, (.50, .50, .34), (x * .985, sy * D / 2 * .985, .12 + j * .36), (0, 0, 0), .02) for j in range(9)]
    for sx in (-1, 1):
        o.append(plate(sb, [(-D / 2, -.3), (D / 2, -.3), (D / 2, h), (0, h + 2.4), (-D / 2, h)], [[(-.4, 3.1), (.4, 3.1), (.4, 4.0), (-.4, 4.0)]], .35, MYZ(sx * W / 2, 0)))
        o.append(box(gl, (.03, .8, .9), (sx * W / 2, 0, 3.55), bevel=0))
    tl = brick((.30, .105, .055), .3, .2)
    sl = math.atan2(2.4, D / 2)
    for sy in (-1, 1):
        o.append(grid(tl, 70, 25, lambda u, v: ((u - .5) * (W + .7), sy * v * (D / 2 + .42), h + 2.55 - 2.75 * v + .03 * abs(math.sin(u * 105)) + .035 * ((v * 24) % 1)), thick=.06, smooth=20))
    o += [cyl(tl, .13, W + .7, (0, 0, h + 2.56), 'x', 10)]
    # white sheet with the cross on the front slope
    o += cross_sign((-.8, 1.52, h + 2.55 - 2.75 * 1.52 / (D / 2 + .42) + .13), (0, math.sin(sl), math.cos(sl)), 1.10, True)
    o += [box(brick((.32, .14, .08), .2, .3), (.75, .6, 1.8), (2.9, -.9, h + 2.4), bevel=.02), box(sm, (.9, .75, .12), (2.9, -.9, h + 3.3), bevel=.02)]
    o += [box(DARK(), (1.05, .05, 2.1), (.2, D / 2 - .1, 1.07), bevel=0), xf(box(wood((.14, .10, .06), 2, .4), (1.05, .07, 2.08), (-.52, 0, 0), bevel=.01), (.74, D / 2 + .1, 1.08), (0, 0, 70))] + [box(sm, (1.8 - i * .2, .4, .16), (.2, D / 2 + .85 - i * .32, .05 + i * .10), bevel=.02) for i in range(3)]
    o += cross_sign((1.05, D / 2 + .22, 2.55), (0, 1, 0), .22)
    o += stretcher((-2.4, 4.1, 0), 82) + stretcher((2.3, 4.2, 0), 98) + crate((3.9, 3.7, 0), yaw=8, col=(.13, .125, .085)) + crate((3.9, 3.7, .37), (.5, .4, .3), 10, (.5, .48, .4)) + barrel((-4.2, 3.7, 0), (.06, .065, .065)) + bagwall([(-1.0, 3.3), (-1.3, 4.3)], 4, 33)
    FOOT.append((-4.6, -3.0, 4.6, 3.1, 4))
    ANCH.update(smoke=(2.9, -.9, h + 3.5), exit=(0, 6.6, 0))
    return o


def lattice(m, p, h, w0=.9, w1=.28, n=11):
    o = []
    x0, y0, z0 = p
    q = lambda z: w0 + (w1 - w0) * z / h
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(rod(m, (x0 + sx * w0 / 2, y0 + sy * w0 / 2, z0), (x0 + sx * w1 / 2, y0 + sy * w1 / 2, z0 + h), .032, 6))
    for i in range(n):
        a, b = i * h / n, (i + 1) * h / n
        A, B = q(a) / 2, q(b) / 2
        for k in range(4):
            c0, c1 = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k], ((1, -1), (1, 1), (-1, 1), (-1, -1))[k]
            o.append(rod(m, (x0 + c0[0] * A, y0 + c0[1] * A, z0 + a), (x0 + c1[0] * B, y0 + c1[1] * B, z0 + b), .015, 4))
            o.append(rod(m, (x0 + c0[0] * B, y0 + c0[1] * B, z0 + b), (x0 + c1[0] * B, y0 + c1[1] * B, z0 + b), .015, 4))
    return o


def ger_comms():
    """Concrete booth, lattice mast, cable drums."""
    c, st = concrete((.36, .35, .33), .8, .35), paint((.10, .11, .10), .9, .5, .4, rust=.8)
    o = [MUD(), hull(c, [(sx * x - 1.4, y, z) for sx in (-1, 1) for x, y, z in ((2.3, -2.0, -.3), (2.3, 1.9, -.3), (2.2, -1.9, 2.5), (2.2, 1.8, 2.5))], .08, 3), hull(c, [(sx * x - 1.4, y, z) for sx in (-1, 1) for x, y, z in ((2.55, -2.25, 2.42), (2.55, 2.15, 2.42), (2.5, -2.2, 2.75), (2.5, 2.1, 2.75))], .06, 3)]
    o += [box(DARK(), (1.15, .05, 1.95), (-2.1, 1.86, .98), bevel=0), box(st, (1.0, .08, 1.85), (-2.1, 1.92, .95), bevel=.02)] + [box(st, (.95, .05, .07), (-2.1, 1.97, z), bevel=.008) for z in (.4, 1.0, 1.55)]
    for x in (-.4,):
        o += [box(c, (1.3, .12, .62), (x, 1.90, 1.55), bevel=.03), box(DARK(), (.95, .06, .26), (x, 1.96, 1.55), bevel=0), box(st, (1.05, .05, .34), (x, 2.12, 1.86), (50, 0, 0), .008)]
    m = steel((.13, .115, .10), .8)
    o += lattice(m, (2.7, -.6, 0), 10.5) + [box(c, (1.5, 1.5, .4), (2.7, -.6, .05), bevel=.05)]
    for z, L in ((10.3, 1.6), (9.5, 1.1), (8.7, 1.4)):
        o += [rod(m, (2.7 - L, -.6, z), (2.7 + L, -.6, z), .016, 5), rod(m, (2.7, -.6 - L * .7, z + .2), (2.7, -.6 + L * .7, z + .2), .016, 5)]
        o += [rod(m, (2.7 + sx * L, -.6, z - .3), (2.7 + sx * L, -.6, z + .3), .012, 4) for sx in (-1, 1)]
    o += [cyl(m, .02, 2.2, (2.7, -.6, 11.5), n=6)]
    o.append(tube(steel((.03, .03, .03), .1), [(2.5, -.6, 8.6), (1.9, -.55, 6.2), (1.3, -.5, 4.2), (.8, -.4, 2.8)], .012, 5))
    o += spool((2.6, 2.6, 0), 15, r=.55, w=.6, stand=False) + spool((1.2, 3.3, 0), -30, r=.40, w=.5) + spool((3.8, 2.0, 0), 70, r=.55, w=.6, stand=False)
    o += [wire_([(1.2, 3.3, .1), (.6, 3.0, .04), (0, 2.6, .04), (-.6, 2.4, .04), (-1.2, 2.1, .3)], .014), wire_([(2.6, 2.6, .1), (2.4, 1.6, .04), (2.6, .6, .04), (2.7, .0, .3)], .014)]
    o += bagwall([(-4.2, 2.3), (-3.6, 3.4), (-2.9, 3.7)], 5, 35) + crate((-1.0, 3.4, 0), yaw=-10, col=(.13, .125, .085))
    o += [berm(ERD(), -4.5, -.4, 1.3, 2.9, 1.4, .2, 36, 20), berm(ERD(), -1.3, -2.9, 3.6, 1.3, 1.4, .2, 37, 22)]
    o += net(-1.4, 0, 6.6, 5.6, 3, [(-4.6, -2.5, 2.4), (1.5, -2.5, 2.5), (-4.6, 2.6, 2.6), (1.4, 2.7, 2.6), (-1.4, 0, 3.0)], 17, (.085, .085, .045))
    FOOT.extend([(-4.2, -2.6, 1.3, 2.1, 2.7), (2.0, -1.3, 3.4, .1, 3)])
    ANCH.update(smoke=None, exit=(0, 6.4, 0))
    return o


def ger_aa():
    """88 mm gun on its cross mount in a round pit with shell niches."""
    o = pit(3.0, 4.5, 1.05, 61) + place_gun(flak88())
    br, tip = steel((.42, .27, .09), .05, 0, .3), steel((.05, .055, .05), .2)
    for a in (35, 145, -20):
        x, y = 3.0 * math.cos(R(a)), 3.0 * math.sin(R(a))
        n = [box(LG(0), (1.3, .5, .05), (0, 0, z), bevel=.006) for z in (.03, .85)] + [box(LG(2), (.07, .5, .85), (d, 0, .43), bevel=.006) for d in (-.65, 0, .65)] + [box(LG(0), (1.3, .05, .85), (0, -.25, .43), bevel=0)]
        for r in range(3):
            n += [q for i in range(8) for q in ([cyl(br, .055, .10, (-.56 + i * .155 + .05 * (i > 3), .27, .14 + r * .22), 'y', 12), cyl(tip, .02, .02, (-.56 + i * .155 + .05 * (i > 3), .325, .14 + r * .22), 'y', 8)])]
        o += [xf(q, (x, y, 0), (0, 0, a + 90)) for q in n]
    o += shells(br, tip, 3, (-1.6, -2.4, .02), .95, .055, .16, 25) + crate((1.7, -2.2, 0), (1.1, .5, .36), 20, (.13, .125, .085)) + [log(LG(0), (-1.0, -3.6 - .5 * i, .02), (1.0, -3.6 - .5 * i, .02), .08, i) for i in range(3)]
    FOOT.append((-3.0, -2.8, 3.0, 3.0, 1.3))
    return o


def ger_gun():
    o = [ring_berm(ERD(), 2.6, 4.2, .74, 71, (-90, 62)), berm(ERB(), 0, -.8, 3.2, 3.4, .06, .8, 14, 18, z0=-.03, nz_=.03)] + place_gun(pak40(), .4)
    br, tip = steel((.42, .27, .09), .05, 0, .3), steel((.04, .04, .04), .2)
    k = (.13, .125, .085)
    o += crate((2.2, -1.7, 0), (1.05, .5, .36), 82, k) + crate((2.2, -1.7, .37), (1.05, .5, .36), 78, k) + crate((-2.2, -2.1, 0), (1.05, .5, .36), 98, k) + shells(br, tip, 4, (-2.42, -1.9, .37), .95, .045, .12, 8)
    o += bagwall([(-2.6, 2.6), (-1.5, 3.2), (-.7, 3.4)], 3, 37) + bagwall([(2.6, 2.6), (1.5, 3.2), (.7, 3.4)], 3, 38)
    o += net(0, -2.3, 6.6, 3.0, 2.4, [(-2.9, -3.5, 2.0), (2.9, -3.5, 2.0), (-2.9, -1.1, 2.5), (2.9, -1.1, 2.5), (0, -2.3, 2.7)], 18, (.085, .085, .045))
    o += leaves(-2.6, 2.6, 1.6, .8, .55, 9, 11) + leaves(2.6, 2.6, 1.6, .8, .55, 9, 12)
    FOOT.append((-2.6, -2.2, 2.6, 2.6, 1.2))
    return o


# ================================================================ USA
def usa_hq():
    """Large command tent behind sandbag walls, flagpole, jeep."""
    o = [MUD()] + tent((-1.3, -.6, 0), 5.6, 6.6, 3.4, 1.65, OLT, 4)
    o += bagwall([(-4.5, -3.8), (-4.55, 2.4), (-2.3, 2.95)], 6, 41) + bagwall([(1.9, -3.8), (1.95, 2.4), (-.3, 2.95)], 6, 42)
    p, w = cyl(paint((.5, .5, .45), .5, .3, -9), .045, 7.4, (3.4, 2.7, 3.7), n=10), WHT()
    o += [p, lathe(steel((.4, .32, .1), 0, 0, .25), [(0, 0), (.08, .06), (0, .16)], (3.4, 2.7, 7.4), n=12)]
    # plain signal flag: olive with the white star used on vehicles
    f = cloth((.05, .06, .085), .1, .1)
    fl = lambda u, v: (3.45 + 1.7 * u, 2.7 + .15 * math.sin(u * 7) * u, 6.05 + 1.05 * v - .14 * u)
    o.append(grid(f, 14, 8, fl, thick=.012))
    r = .34
    pts = [(.5 + r / 1.7 * (1 if i % 2 == 0 else .382) * math.sin(i * math.pi / 5), .5 + r / 1.05 * (1 if i % 2 == 0 else .382) * math.cos(i * math.pi / 5)) for i in range(10)]
    for sg in (-1, 1):
        V = [Vector(fl(*q)) + Vector((0, sg * .016, 0)) for q in pts + [(.5, .5)]]
        o.append(obj('st', V, [(i, (i + 1) % 10, 10)[::sg] for i in range(10)], w, 60))
    o += jeep((4.1, -1.2, 0), 8)
    # map table with a field telephone
    o += [box(LG(0), (1.5, .8, .05), (1.2, 4.0, .76), bevel=.006), box(cloth((.42, .40, .30), .3, .1), (1.0, .6, .006), (1.05, 4.0, .79), (0, 0, 4), 0)] + [box(LG(2), (.06, .06, .75), (1.2 + x, 4.0 + y, .37), bevel=.004) for x in (-.68, .68) for y in (-.33, .33)]
    o += [box(leather((.07, .045, .025)), (.28, .16, .20), (1.72, 4.05, .88), bevel=.015), tube(steel((.02, .02, .02)), [(1.6, 4.05, 1.0), (1.72, 4.05, 1.03), (1.84, 4.05, 1.0)], .02, 6), wire_([(1.8, 4.1, .8), (2.1, 4.2, .1), (1.5, 3.2, .04), (.2, 2.9, .04), (-.8, 2.5, .05)])]
    o += antenna(6.0, (-3.9, -3.3, 0), 2.0) + crate((-3.4, 3.8, 0), yaw=10, col=(.24, .17, .09)) + crate((-3.3, 3.8, .37), yaw=-6, col=OL) + barrel((-4.3, 3.6, 0), OL)
    o += net(-1.3, -.8, 7.6, 7.2, 3, [(-4.8, -4.0, 2.7), (2.2, -4.0, 2.7), (-4.8, 2.2, 2.8), (2.2, 2.2, 2.8), (-1.3, -.8, 4.0)], 19)
    FOOT.extend([(-4.8, -4.0, 2.3, 3.0, 2.8), (3.2, -2.9, 5.0, .7, 1.2)])
    ANCH.update(smoke=None, exit=(0, 6.8, 0), gun=(0, 0, 2))
    return o


def usa_barracks():
    """Quonset hut: half-round corrugated shell, timber end with a door, duckboards."""
    m = steel((.16, .165, .15), .45, .35, .5)
    r, D = 2.6, 8.6
    o = [MUD(), corrugated(m, 5.2, D, r), box(LG(0), (5.5, D + .3, .14), (0, 0, .05), bevel=.02)]
    w, dk = wood((.12, .125, .065), 2, .3), DARK()
    arc = [(r * .985 * math.cos(a), r * .985 * math.sin(a)) for a in np.linspace(0, math.pi, 26)]
    gl, fr = steel((.05, .06, .065), 0, .3, .1), paint((.40, .38, .31), .9, .3, .2, rust=0)
    for sy in (-1, 1):
        hol = [[(x - .36, 1.05), (x + .36, 1.05), (x + .36, 1.80), (x - .36, 1.80)] for x in (-1.45, 1.45)] + ([[(-.5, .08), (.5, .08), (.5, 2.0), (-.5, 2.0)]] if sy > 0 else [])
        o.append(plate(w, arc, hol, .07, MXZ(0, sy * (D / 2 - .18))))
        for i in range(21):
            x = -2.4 + i * .24
            if abs(abs(x) - 1.45) > .42 and (abs(x) > .6 or sy < 0):
                o.append(box(w, (.045, .03, math.sqrt(r * r * .95 - x * x) - .05), (x, sy * (D / 2 - .13), math.sqrt(r * r * .95 - x * x) / 2), bevel=0))
        for x in (-1.45, 1.45):
            o += [box(gl, (.72, .02, .75), (x, sy * (D / 2 - .18), 1.42), bevel=0)] + [box(fr, s, (x + dx, sy * (D / 2 - .12), 1.42 + dz), bevel=.004) for s, dx, dz in (((.06, .04, .86), -.38, 0), ((.06, .04, .86), .38, 0), ((.82, .04, .06), 0, -.4), ((.82, .04, .06), 0, .4), ((.03, .03, .75), 0, 0), ((.72, .03, .03), 0, 0))]
    o += [box(dk, (1.0, .04, 1.95), (0, D / 2 - .35, 1.0), bevel=0), xf(box(fr, (.98, .05, 1.9), (-.49, 0, 0), bevel=.01), (.5, D / 2 - .10, 1.04), (0, 0, 64)), box(w, (1.5, .8, .06), (0, D / 2 + .15, 2.12), (-12, 0, 0), .006)]
    for sx in (-1, 1):       # side windows as small dormers
        for y in (-2.2, 1.2):
            o += [box(m, (.75, 1.1, .9), (sx * 2.15, y, 1.55), bevel=.02), box(gl, (.02, .9, .65), (sx * 2.54, y, 1.52), bevel=0), box(fr, (.03, .04, .7), (sx * 2.55, y, 1.52), bevel=0), box(m, (.95, 1.2, .05), (sx * 2.2, y, 2.02), (0, sx * 10, 0), .006)]
    st = steel((.09, .07, .055), .8)
    for y in (-2.8, 2.6):
        o += [cyl(st, .09, 1.1, (.7, y, 2.95), n=12), lathe(st, [(.17, 0), (.15, .05), (0, .13)], (.7, y, 3.45), n=12)]
    for i in range(11):       # duckboards
        o.append(box(LG(0), (1.1, .16, .035), (0, D / 2 + .55 + i * .20, .11), (0, 0, 1.5 * nn(i, 2)), 0))
    o += [box(LG(1), (.08, 2.3, .07), (sx * .4, D / 2 + 1.6, .05), bevel=0) for sx in (-1, 1)]
    o += bagwall([(-3.2, 4.4), (-3.2, 1.8)], 4, 45) + bagwall([(3.2, 4.4), (3.2, 1.8)], 4, 46) + barrel((-2.0, 5.0, 0), OL) + crate((2.1, 5.0, 0), yaw=8, col=(.24, .17, .09)) + [cyl(steel((.3, .3, .28), .2), .16, .32, (1.4, 4.7, .16), n=14)]
    FOOT.append((-3.3, -4.5, 3.3, 4.6, 2.6))
    ANCH.update(smoke=(.7, -2.8, 3.55), exit=(0, 7.6, 0))
    return o


def usa_shop():
    """High canvas hangar, wrecker crane, engine on a stand, oil drums."""
    o = [MUD()] + tent((-1.6, -.8, 0), 6.6, 6.8, 4.9, 2.9, OLT, 6, yaw=180, door=False, back=False)
    # open front: swap the closed gable for a dark interior and rolled canvas
    o += [box(DARK(), (6.3, .05, 2.75), (-1.6, -2.2, 1.375), bevel=0), roughen(cyl(cloth(OLT, .3, .4), .16, 6.0, (-1.6, 2.66, 3.0), 'x', 12, bevel=.04), .03, 5)]
    od, st, dk = paint(OL, .8, .55, .3), steel((.12, .11, .10), .5), DARK()
    o += truck(OL, 'flat', None, (4.2, -.8, 0), 0)
    c = Vector((4.2, -2.2, 0))
    o += [box(od, (1.9, 3.0, .12), (4.2, -2.3, 1.02), bevel=.01), box(od, (1.1, .9, .8), (4.2, -1.4, 1.5), bevel=.03, seg=2), cyl(st, .16, .8, (4.2, -1.4, 2.0), 'x', 16), cyl(od, .16, .5, (4.2, -2.2, 1.3), n=16)]
    tipb = Vector((4.2, -4.9, 4.3))
    for sx in (-1, 1):
        o += [rod(od, c + Vector((sx * .38, .1, 1.4)), tipb + Vector((sx * .10, 0, 0)), .055, 8), rod(st, Vector((4.2 + sx * .3, -1.2, 2.5)), tipb, .012, 5), rod(od, (4.2 + sx * .4, -1.5, 1.1), (4.2 + sx * .3, -1.2, 2.5), .045, 8)]
    for i in range(1, 6):
        q = c.lerp(tipb, i / 6)
        k = .38 - .28 * i / 6
        o.append(rod(od, (4.2 - k, q.y + .1 * (1 - i / 6), 1.4 + 2.9 * i / 6), (4.2 + k, q.y + .1 * (1 - i / 6), 1.4 + 2.9 * i / 6), .025, 6))
    o += [cyl(st, .16, .08, tuple(tipb), 'x', 16), rod(st, tipb, tipb - Vector((0, 0, 1.9)), .013, 5), box(st, (.14, .14, .24), tuple(tipb - Vector((0, 0, 2.0))), bevel=.03)]
    o += engine((-.1, 4.0, 0)) + engine((-1.8, .9, 0))
    from tanks import wheel_disc
    for i in range(3):
        o += [xf(q, (-3.6 + .05 * i, 4.0, .10 + i * .20), (0, 90, 0)) for q in wheel_disc(od, 0, 0, .33, .2, 0, .06, 8, 0, .04, False)]
    o += barrel((-4.9, 3.4, 0), OL) + barrel((-5.1, 2.7, 0), (.30, .04, .02)) + barrel((-4.7, 4.1, 0), (.05, .055, .06)) + barrel((1.6, 4.4, 0), OL, 30) + crate((-2.5, 4.6, 0), yaw=-8, col=(.24, .17, .09)) + jerry((1.2, 3.0, 0), 40, OL) + jerry((1.5, 3.1, 0), 60, OL)
    o += [box(LG(0), (2.4, .7, .07), (-3.4, 1.9, .88), bevel=.008)] + [box(LG(2), (.09, .09, .86), (x, 1.9 + y, .43), bevel=.006) for x in (-4.45, -2.35) for y in (-.27, .27)] + [box(st, (.2, .3, .2), (-4.0, 1.9, 1.02), bevel=.03), box(od, (.5, .25, .22), (-3.0, 1.9, 1.03), bevel=.02)]
    FOOT.extend([(-5.0, -4.3, 1.8, 2.2, 4), (3.2, -4.2, 5.2, 2.4, 2)])
    ANCH.update(smoke=None, exit=(0, 8.6, 0))
    return o


def usa_ammo():
    """Neat stacks of crates under tarpaulins between earth banks."""
    o = [berm(ERD(), x, -.2, 1.0, 3.6, 1.35, .15, 81 + i, 24) for i, x in enumerate((-4.2, 0, 4.2))]
    o.append(berm(ERD(), 0, -3.7, 5.2, 1.0, 1.35, .15, 85, 26))
    tp = cloth(OLT, .3, .4, .4)
    rng = np.random.RandomState(12)
    for x in (-2.1, 2.1):
        o += [box(LG(0), (2.3, .12, .10), (x, y, .05), bevel=.01) for y in (-2.0, -.9, .2, 1.3)]
        for z in range(4):
            for j in range(5):
                for i in range(2):
                    if z < 3 or (j < 4 and not (x > 0 and j == 3)):
                        o += [q for q in crate((x - .52 + i * 1.04, -1.9 + j * .72 + rng.normal(0, .015), .10 + z * .37), (1.0, .62, .36), rng.normal(0, .8), [(.24, .17, .09), OL][int(rng.uniform() < .35)])[:1 if z < 2 and j < 4 else 3]]
        o.append(grid(tp, 22, 20, lambda u, v: (x + (u - .5) * 2.75, -2.35 + 2.7 * v, 1.66 + .05 * nn(u * 7, v * 7, x) - 1.05 * max(0, abs(u - .5) * 2 - .80) / .20 * (.7 + .3 * math.sin(v * 15) ** 2)), thick=.02))
        for y in (-1.6, -.4):
            o.append(tube(cloth((.35, .3, .2), .1, .2), [(x + d, y, 1.71 - 1.0 * max(0, abs(d) - 1.1) / .28) for d in np.linspace(-1.38, 1.38, 15)], .012, 5))
    br, tip = steel((.42, .27, .09), .05, 0, .3), paint(OL, .4, .1, -9)
    o += crate((-1.0, 3.4, 0), yaw=20, col=(.24, .17, .09)) + shells(br, tip, 6, (1.0, 3.2, 0), .8, .052, .13, 15) + shells(br, tip, 5, (1.05, 3.2, .10), .8, .052, .13, 15)
    o += [box(paint((.42, .30, .03), .3, .2, -9), (.6, .03, .35), (3.3, 2.9, 1.0), bevel=.004), rod(LG(2), (3.3, 2.88, 0), (3.3, 2.88, 1.15), .03, 6), cyl(paint((.4, .03, .02), .5, .3, .2), .12, .3, (3.0, 3.2, .15), n=12, r2=.10)]
    FOOT.append((-4.4, -4.0, 4.4, 2.0, 1.8))
    ANCH.update(smoke=None, exit=(0, 5.6, 0))
    return o


def usa_fuel():
    """Rows of jerrycans and drums, pump with hoses, fire extinguishers."""
    o = [MUD()] + bagwall([(-4.0, 1.4), (-4.0, -3.2), (4.0, -3.2), (4.0, 1.4)], 4, 47)
    rng = np.random.RandomState(9)
    for r in range(5):
        for i in range(12):
            o += jerry((-3.5 + i * .23, -2.5 + r * .46, .05), rng.uniform(-2, 2), (OL, (.10, .105, .05))[rng.randint(2)])
    for r in range(4):
        for i in range(11):
            o += jerry((-3.4 + i * .23, -2.4 + r * .46, .53), rng.uniform(-3, 3), OL)
    o += [box(LG(0), (2.9, 2.5, .05), (-2.2, -1.5, .02), bevel=0)]
    for i in range(4):
        for j in range(4):
            o += barrel((.6 + i * .68, -2.6 + j * .68, 0), [OL, OL, (.30, .04, .02), (.05, .055, .06)][rng.randint(4)])
    for i in range(3):
        for j in range(3):
            o += barrel((.9 + i * .68, -2.3 + j * .68, .89), OL)
    od, rb = paint(OL, .8, .4, .2), rubber()
    o += [box(od, (.7, 1.0, .5), (-.4, 1.6, .55), bevel=.04, seg=2), cyl(od, .17, .5, (-.4, 1.6, .95), 'y', 16, bevel=.02), cyl(steel(), .05, .4, (-.6, 1.3, 1.0), n=8)] + [q for sx in (-1, 1) for q in wheel_(1.6, .28, -.4 + sx * .48, .28, .12)]
    for k, P in enumerate((((-.1, 1.9, .5), (.6, 2.4, .1), (1.6, 2.6, .05), (2.3, 2.2, .05), (2.6, 1.4, .05), (2.2, .6, .4), (2.0, .2, .95)), ((-.7, 1.9, .5), (-1.4, 2.6, .08), (-2.4, 2.8, .05), (-3.0, 2.3, .05), (-2.6, 1.8, .05), (-2.0, 2.1, .05)))):
        pts = np.array(P)
        t = np.linspace(0, len(P) - 1, 34)
        o.append(tube(rb, np.stack([np.interp(t, range(len(P)), pts[:, j]) for j in range(3)], 1), .032, 8))
    o += [lathe(steel((.4, .32, .13), 0), [(.02, 0), (.035, .02), (.03, .2), (.015, .3)], (-1.9, 2.1, .1), 'x', 10)]
    red = paint((.45, .02, .012), .4, .2, -9)
    for x in (3.0, 3.3):
        o += [cyl(red, .085, .5, (x, 2.0, .27), n=14, bevel=.03), tube(steel((.02, .02, .02)), [(x, 2.0, .54), (x + .10, 2.0, .52), (x + .12, 2.02, .25)], .012, 5)]
    o += [box(LG(0), (.9, .1, .9), (3.15, 2.2, .75), bevel=.01), box(red, (.8, .02, .3), (3.15, 2.14, .95), bevel=0)]
    o += net(0, -1.0, 8.6, 5.4, 2.4, [(-4.1, -3.3, 2.5), (4.1, -3.3, 2.5), (-4.1, 1.3, 2.7), (4.1, 1.3, 2.7), (0, -1, 3.2)], 22)
    FOOT.append((-4.2, -3.4, 4.2, .8, 1.6))
    ANCH.update(smoke=None, exit=(0, 5.8, 0))
    return o


def usa_hospital():
    """Joined ward tents with big red crosses, ambulance jeep."""
    cv = (.185, .17, .095)
    o = [MUD()] + tent((-3.0, -.6, 0), 4.0, 6.4, 2.9, 1.5, cv, 7, ropes=False) + tent((1.4, -.6, 0), 4.0, 6.4, 2.9, 1.5, cv, 8, ropes=False)
    o += [xf(q, (-.8, -1.4, 0), (0, 0, 90)) for q in tent((0, 0, 0), 2.6, 1.2, 2.3, 1.45, cv, 9, door=False, ropes=False)]
    a = math.atan2(1.4, 2.0)
    for x in (-3.0, 1.4):
        for sx in (-1, 1):
            o += cross_sign((x + sx * 1.05, .4, 2.17), (sx * math.sin(a), 0, math.cos(a)), .80, True)
        o += cross_sign((x, 2.66, 2.38), (0, 1, 0), .22)
    o += jeep((4.8, 1.0, 0), 12, True) + stretcher((-1.0, 3.9, 0), 84) + stretcher((-3.6, 4.2, 0), 95) + stretcher((1.7, 4.4, 0), 88)
    o += crate((-5.4, 3.0, 0), yaw=10, col=(.24, .17, .09)) + crate((-5.4, 3.0, .37), (.5, .4, .3), 20, (.5, .48, .4)) + [box(LG(0), (.12, .9, .04), (.0 + i * .13, 3.2, .06), bevel=0) for i in range(9)]
    o += [cyl(steel((.5, .5, .46), 0, .1, .2), .02, 1.8, (.3, 3.0, .9), n=8), lathe(steel((.35, .4, .4), 0, 0, .1), [(0, 0), (.05, .01), (.055, .16), (.02, .2), (0, .2)], (.38, 3.0, 1.55), n=12)]
    FOOT.extend([(-5.1, -3.9, 3.5, 2.7, 2.6), (3.9, -.7, 5.7, 2.8, 1.5)])
    ANCH.update(smoke=None, exit=(0, 6.8, 0))
    return o


def usa_comms():
    """Radio van, generator trailer, two masts."""
    o = [MUD()] + truck(OL, 'box', None, (-1.4, -.4, 0), 78)
    od, dk = paint(OL, .8, .5, .2), steel((.05, .05, .05), .2)
    g = [q for sx in (-1, 1) for q in wheel_(0, .40, sx * .72, .40, .18)] + [box(dk, (1.2, 2.0, .10), (0, 0, .56), bevel=.01), box(od, (1.05, 1.6, .85), (0, 0, 1.05), bevel=.05, seg=2), cyl(od, .16, .7, (.0, .1, 1.56), 'y', 14, bevel=.02), cyl(dk, .04, .5, (-.35, -.5, 1.7), n=10), rod(dk, (-.4, .95, .54), (0, 1.9, .5), .035, 8), rod(dk, (.4, .95, .54), (0, 1.9, .5), .035, 8), cyl(dk, .03, .5, (0, 1.8, .25), n=8)]
    g += [box(dk, (.012, .5, .035), (sx * .53, -.3 + .0, .8 + i * .08), bevel=0) for sx in (-1, 1) for i in range(7)]
    o += [xf(q, (3.2, 1.6, 0), (0, 0, 15)) for q in g]
    o += antenna(10.5, (3.9, -2.0, 0), 2.6) + antenna(8.5, (-4.9, -2.2, 0), 2.4)
    s = steel((.10, .11, .09), .3)
    o += [tube(s, [(-4.9 + 8.8 * t, -2.2 + .2 * t, 8.3 + 1.6 * t - 1.0 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 20)], .009, 4)]
    o += [wire_([(2.6, 1.2, .7), (2.1, .8, .05), (1.8, .6, .05), (1.6, .3, .9)], .018), wire_([(3.9, -2.0, .5), (3.2, -1.4, .05), (2.4, -.9, .05), (1.9, -.5, 1.0)])]
    o += spool((.9, 3.1, 0), 20, r=.32) + spool((-3.6, 2.9, 0), -25, r=.32) + crate((-1.6, 3.2, 0), yaw=5, col=(.24, .17, .09)) + [box(od, (.55, .4, .42), (-1.6, 3.2, .58), bevel=.02)] + jerry((4.5, 2.4, 0), 10, OL) + jerry((4.8, 2.4, 0), 5, OL)
    o += bagwall([(-5.0, 1.0), (-4.7, 2.3), (-4.2, 2.9)], 4, 48) + net(-1.4, -.4, 7.8, 5.2, 3, [(-5.3, -2.8, 2.6), (2.3, -2.8, 2.6), (-5.3, 2.0, 2.8), (2.3, 2.0, 2.8), (-1.4, -.4, 3.6)], 24)
    FOOT.extend([(-4.8, -1.9, 2.1, 1.1, 2.8), (2.3, .6, 4.1, 2.8, 1.5)])
    ANCH.update(smoke=None, exit=(0, 6.4, 0))
    return o


def usa_bunker():
    """Horseshoe of sandbags under a log roof with a wide firing slot."""
    P = [(-1.9, -2.2), (-2.6, -1.2), (-2.75, .2), (-2.2, 1.5), (-1.1, 2.25), (0, 2.45), (1.1, 2.25), (2.2, 1.5), (2.75, .2), (2.6, -1.2), (1.9, -2.2)]
    o = bagwall(P, 6, 51, thick=2)
    # upper rows leave the slot open at the front
    for q in bagwall(P[:4], 4, 52, thick=2) + bagwall(P[7:], 4, 53, thick=2):
        o.append(xf(q, (0, 0, .93)))
    o += [box(LG(2), (.24, .24, .75), (sx * .85, 2.25, 1.28), bevel=.02) for sx in (-1, 1)]
    for y, L in ((2.3, 2.6), (.2, 3.2), (-1.8, 2.8)):
        o.append(log(LG(0), (-L, y, 1.72), (L, y, 1.72), .13, y))
    for i in range(15):
        x = -2.65 + i * .38
        k = 2.75 * math.sqrt(max(.2, 1 - (x / 3.4) ** 2))
        o.append(log(LG(1), (x, -2.6 + .1 * nn(i, 2), 1.96), (x, k, 1.96), .165, i + 60))
    o.append(berm(ERD(), 0, -.1, 2.7, 2.35, .30, .7, 87, 22, z0=2.05))
    o += [xf(q, (0, 0, 2.16)) for q in bagwall([(-2.3, 1.3), (-1.2, 2.2), (0, 2.4), (1.2, 2.2), (2.3, 1.3), (2.5, -.4), (2.0, -2.0)], 2, 54)]
    o.append(box(DARK(), (4.2, 3.0, .04), (0, .1, 1.0), bevel=0))
    gm = steel((.05, .05, .055), .2)
    o += [cyl(gm, .032, .75, (0, 2.45, 1.32), 'y', 12), box(gm, (.09, .4, .14), (0, 1.9, 1.32), bevel=.01), cyl(gm, .016, .15, (0, 2.88, 1.32), 'y', 10)]
    o += crate((3.0, -2.4, 0), yaw=20, col=(.24, .17, .09)) + crate((-2.9, -2.6, 0), yaw=-10, col=OL) + bagwall([(-.6, -2.9), (.6, -2.9)], 5, 55)
    FOOT.append((-2.9, -2.6, 2.9, 2.6, 2.3))
    ANCH.update(smoke=None, gun=(0, 2.95, 1.32), exit=(0, -5.4, 0))
    return o


def usa_aa():
    ring = [(3.0 * math.cos(a), 3.0 * math.sin(a)) for a in np.linspace(R(-68), R(248), 22)]
    o = bagwall(ring, 6, 56, thick=2) + [berm(ERB(), 0, 0, 3.3, 3.3, .06, .8, 5, 18, z0=-.03, nz_=.03)] + place_gun(bofors())
    br, tip = steel((.42, .27, .09), .05, 0, .3), paint((.35, .03, .02), .3, .1, -9)
    for a in (30, 150):
        x, y = 2.25 * math.cos(R(a)), 2.25 * math.sin(R(a))
        o += crate((x, y, 0), (.9, .4, .5), a + 90, OL) + [xf(q, (x, y, .5), (0, 0, a + 90)) for k in range(3) for i in range(4) for q in shells(br, tip, 1, (-.36 + k * .28 + i * .055, -.2, .0), .44, .024)]
    o += crate((1.7, -2.0, 0), yaw=30, col=(.24, .17, .09)) + crate((-1.8, -2.0, 0), yaw=-20, col=(.24, .17, .09)) + bagwall([(-1.2, -4.0), (1.2, -4.0)], 5, 57)
    FOOT.append((-2.9, -2.6, 2.9, 2.9, 1.1))
    return o


def usa_gun():
    """105 mm howitzer in a shallow pit under a net on poles."""
    o = [ring_berm(ERD(), 3.0, 4.4, .70, 91, (-90, 62)), berm(ERB(), 0, -.8, 3.4, 3.6, .06, .8, 24, 18, z0=-.03, nz_=.03)] + place_gun(m2a1(), .3)
    br, tip = steel((.42, .27, .09), .05, 0, .3), paint(OL, .4, .1, -9)
    o += bagwall([(-2.9, 2.2), (-1.8, 3.2), (-.8, 3.6)], 4, 58) + bagwall([(2.9, 2.2), (1.8, 3.2), (.8, 3.6)], 4, 59)
    o += crate((2.5, -1.8, 0), (1.05, .5, .36), 85, (.24, .17, .09)) + crate((2.5, -1.8, .37), (1.05, .5, .36), 80, (.24, .17, .09)) + shells(br, tip, 6, (-2.9, -2.2, .02), .78, .053, .14, 5) + shells(br, tip, 5, (-2.83, -2.2, .12), .78, .053, .14, 5)
    kt = steel((.16, .13, .08), .1)
    o += [cyl(kt, .055, .8, (2.6, -.6 + i * .13, .06), 'x', 10) for i in range(5)]
    o += net(0, -2.7, 7.2, 3.2, 3, [(-3.2, -4.0, 2.3), (3.2, -4.0, 2.3), (-3.2, -1.4, 2.8), (3.2, -1.4, 2.8), (0, -2.7, 3.1)], 26)
    FOOT.append((-3.0, -2.3, 3.0, 2.8, 1.2))
    return o


def plane():
    """Light high-wing recon aeroplane, no markings. Origin at the belly, forward +Y."""
    m, c, dk, gl = paint((.11, .12, .075), .8, .3, .1), cloth((.13, .135, .085), .2, .3), steel((.05, .05, .05), .2), steel((.10, .13, .15), 0, .2, .08)
    sec = lambda y, w, h, z: [(sx * w / 2 * a, y, z + h * b) for sx in (-1, 1) for a, b in ((1, .15), (1, .75), (.6, 1), (.6, 0))]
    o = [hull(m, sec(2.6, .75, .75, .15) + sec(1.6, .95, 1.0, .05), .05, 2), hull(m, sec(1.6, .95, 1.0, .05) + sec(-.7, .95, 1.5, .05), .04, 2), hull(c, sec(-.7, .9, 1.3, .1) + sec(-4.6, .16, .36, .62), .03, 2)]
    o += [hull(gl, [(sx * .49, y, z) for sx in (-1, 1) for y, z in ((1.35, 1.0), (.9, 1.5), (-1.3, 1.45), (-1.0, .95))], .02)]
    wing = lambda s, y0, ch, L, z, t: hull(c, [(s * x, y0 + dy * k, z + dz) for x, k in ((.0, 1), (L * .86, 1), (L, .55)) for dy, dz in ((ch * .5, 0), (ch * .25, t), (-ch * .15, t * .8), (-ch * .5, 0), (0, -t * .3))], .01)
    for s in (-1, 1):
        o += [wing(s, .35, 1.7, 5.6, 1.62, .18), wing(s, -4.3, .85, 1.55, .86, .05)]
        o += [rod(m, (s * .45, .7, .15), (s * 2.7, .75, 1.60), .035, 8), rod(m, (s * .45, -.1, .15), (s * 2.7, -.1, 1.60), .03, 8), rod(m, (s * .4, .9, .25), (s * .95, 1.15, -.55), .045, 8), rod(m, (s * .4, .1, .2), (s * .95, 1.05, -.55), .03, 6)]
        o.append(lathe(rubber(), [(.05, -.08), (.24, -.09), (.29, 0), (.24, .09), (.05, .08)], (s * 1.05, 1.15, -.55), 'x', 20))
        o += [cyl(dk, .045, .3, (s * .42, 2.2, .35), 'x', 8)]
    o += [hull(c, [(d, y, z) for d in (-.03, .03) for y, z in ((-3.7, .95), (-4.2, 1.95), (-4.75, 1.95), (-4.85, .75))], .01), lathe(m, [(0, .25), (.14, .15), (.20, 0)], (0, 2.62, .55), 'y', 16)]
    P = [box(dk, (.14, .03, 2.1), (0, 2.80, .55), (0, 0, 0), .01)]
    GUN.update(turn=P, bar=[box(dk, (.05, .02, .05), (0, 2.80, .55), bevel=0)], pivot=(0, 2.80, .55), muzzle=(0, 2.9, .55))
    return o


def warplane(twin=False):
    """Ground attack aeroplane, invented, no markings: low wing, one engine; twin=True: two engines and a glass nose."""
    m = paint((.075, .085, .055), .8, .35, .1) if not twin else paint((.105, .108, .062), .8, .35, .1)
    un, dk, gl = paint((.21, .235, .25), .5, .3, .1), steel((.05, .05, .05), .2), steel((.10, .14, .17), 0, .2, .08)
    L = 1.25 if twin else 1.0
    ring = lambda y, w, h, z, n=14: [(w / 2 * math.cos(a) * (1.06 if abs(math.cos(a)) > .7 else 1), y, z + h / 2 * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
    st = [(4.3, .62, .62, 1.0), (4.0, 1.12, 1.14, 1.0), (2.2, 1.24, 1.36, 1.0), (.2, 1.18, 1.5, 1.02), (-1.6, .98, 1.22, 1.06), (-4.2, .46, .62, 1.18), (-5.2, .14, .30, 1.26)]
    st = [(y * L, w * (1.15 if twin else 1), h * (1.15 if twin else 1), z) for y, w, h, z in st]
    o = [hull(gl if twin and i == 0 else m, ring(*a) + ring(*b), .012, 1) for i, (a, b) in enumerate(zip(st, st[1:]))]
    # canopy with frames
    cy = 1.1 if twin else .9
    o.append(hull(gl, [(sx * w, y, z) for sx in (-1, 1) for w, y, z in ((.42, cy + 1.0, 1.60), (.30, cy + .35, 2.08), (.30, cy - 1.0, 2.10), (.40, cy - 1.9, 1.66))], .04, 2))
    for y in (cy + .33, cy - .3, cy - 1.0):
        o.append(box(m, (.66, .05, .06), (0, y, 2.09), bevel=0))
        o += [rod(m, (sx * .31, y, 2.09), (sx * .47, y, 1.62), .025, 6) for sx in (-1, 1)]

    def wing(s, x0, x1, y0, y1, c0, c1, z0, z1, t0, t1, mt=m):
        q = []
        for x, y, c, z, t in ((x0, y0, c0, z0, t0), (x1, y1, c1, z1, t1)):
            q += [(s * x, y + c * .5, z), (s * x, y + c * .34, z + t * .55), (s * x, y + c * .1, z + t * .6), (s * x, y - c * .5, z), (s * x, y + c * .3, z - t * .45), (s * x, y - c * .1, z - t * .35)]
        return hull(mt, q, .01)
    W = 1.35 if twin else 1.0
    P, B = [], []
    for s in (-1, 1):
        o += [wing(s, .3, 2.4 * W, .75, .75, 2.7, 2.6, .62, .62, .44, .40), wing(s, 2.4 * W, 6.2 * W, .75, .35, 2.6, 1.25, .62, 1.12, .40, .16), wing(s, 6.2 * W, 6.7 * W, .35, .15, 1.25, .5, 1.12, 1.17, .16, .05)]
        o += [wing(s, .1, 2.35 * W, -4.6 * L, -4.75 * L, 1.35, .75, 1.32, 1.36, .14, .06)]
        # flap and aileron lines, guns, bombs
        o += [box(dk, (3.4 * W, .035, .02), (s * 2.6 * W, -.28, .86), (0, -s * .06, 0), bevel=0)]
        o += [cyl(dk, .045, .9, (s * 2.1 * W, 2.3, .62), 'y', 8), cyl(dk, .035, .6, (s * 2.35 * W, 2.2, .62), 'y', 8)]
        for x in (1.0, 1.7):
            o.append(lathe(dk, [(0, -.75), (.10, -.62), (.17, -.25), (.17, .25), (.10, .52), (0, .62)], (s * x, .8, .16), 'y', 12))
            o.append(box(un, (.05, .7, .24), (s * x, .75, .40), bevel=0))
        if twin:
            nx = s * 2.75
            o += [hull(m, [(nx + p[0], p[1], p[2]) for p in ring(3.35, .95, .95, .72) + ring(1.6, 1.06, 1.1, .72)], .02, 1), hull(m, [(nx + p[0], p[1], p[2]) for p in ring(1.6, 1.06, 1.1, .72) + ring(-1.6, .26, .34, .70)], .02, 1)]
            o += [lathe(dk, [(0, .5), (.16, .32), (.22, 0)], (nx, 3.35, .72), 'y', 14)]
            o += [box(dk, (.17, .03, 2.7), (nx, 3.62, .72), (0, a, 0), .01) for a in (.4, .4 + math.pi / 2)]
    fy = -4.75 * L
    o.append(hull(m, [(d, y, z) for d in (-.05, .05) for y, z in ((fy + 1.35, 1.35), (fy + .45, 2.75), (fy - .25, 2.75), (fy - .45, 1.3))], .015))
    if twin:
        P = [box(dk, (.1, .1, .1), (0, 4.0, 1.0), bevel=0)]
    else:
        o += [lathe(dk, [(0, .55), (.18, .34), (.28, 0)], (0, 4.3, 1.0), 'y', 16)]
        o += [cyl(dk, .05, .35, (sx * .62, 3.2 - k * .32, 1.18), 'x', 8) for sx in (-1, 1) for k in range(4)]
        P = [box(dk, (.2, .03, 3.1), (0, 4.62, 1.0), (0, a, 0), .01) for a in (.3, .3 + math.pi / 2)]
    B = [box(dk, (.05, .02, .05), (0, 4.62 if not twin else 4.0, 1.0), bevel=0)]
    GUN.update(turn=P, bar=B, pivot=(0, 4.62 if not twin else 4.0, 1.0), muzzle=(0, 4.7, 1.0))
    return o


ALL2 = dict(plane=plane, attacker=lambda: warplane(), bomber=lambda: warplane(True), ussr_bld_02=ussr_barracks, ussr_bld_06=ussr_hospital, ussr_bld_07=ussr_comms, ussr_bld_09=ussr_aa, ussr_bld_10=ussr_gun,
            ger_bld_02=ger_barracks, ger_bld_06=ger_hospital, ger_bld_07=ger_comms, ger_bld_09=ger_aa, ger_bld_10=ger_gun,
            usa_bld_01=usa_hq, usa_bld_02=usa_barracks, usa_bld_03=usa_shop, usa_bld_04=usa_ammo, usa_bld_05=usa_fuel, usa_bld_06=usa_hospital, usa_bld_07=usa_comms, usa_bld_08=usa_bunker, usa_bld_09=usa_aa, usa_bld_10=usa_gun)
