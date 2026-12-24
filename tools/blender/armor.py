"""Shared parts for the big vehicle park: cast turrets, casemates, running gear families, guns, stowage."""
from tanks import *

OLIVE = (.072, .070, .031)
YELLOW = (.24, .185, .085)
CAMO3 = [(.10, .115, .045), (.12, .055, .032)]
CAMO2 = [(.13, .125, .055)]


class V:
    """One vehicle in the making. H hull, T turret, G gun, W wheels of the left side."""

    def __init__(s, m):
        s.m, s.st, s.dk = m, steel(), steel((.03, .03, .03), .3)
        s.wh, s.bk = paint((.55, .54, .49), .65, .15, .3), paint((.02, .02, .02), .4, .15, .3)
        s.red = paint((.36, .025, .015), .6, .2, .3)
        s.gl = steel((.015, .02, .025), 0, 0, .12)
        s.H, s.T, s.G, s.W = [], [], [], []
        s.meta = dict(exhaust=[], mg=(0, 2, 1.3))

    def h(s, *o):
        for x in o:
            s.H += x if isinstance(x, list) else [x]

    def t(s, *o):
        for x in o:
            s.T += x if isinstance(x, list) else [x]

    def g(s, *o):
        for x in o:
            s.G += x if isinstance(x, list) else [x]

    def done(s):
        return s.H, s.T, s.G, s.W, s.meta


def drop(obs):
    for o in obs:
        bpy.data.objects.remove(o)


def sym(m, pts, bevel=.02, seg=2):
    """Convex plate body, mirrored left-right."""
    return hull(m, [(s * x, y, z) for s in (-1, 1) for x, y, z in pts], bevel, seg)


def outline(half, n=44):
    """Smooth closed plan curve through half points (x,y) listed from the nose to the tail."""
    P = [(x, y) for x, y in half] + [(-x, y) for x, y in half[::-1] if abs(x) > 1e-4]
    if abs(half[0][0]) < 1e-4:
        pass
    P = np.array(P, float)
    k = len(P)
    out = []
    for i in range(k):
        p0, p1, p2, p3 = P[(i - 1) % k], P[i], P[(i + 1) % k], P[(i + 2) % k]
        for t in np.linspace(0, 1, max(2, n // k + 1), endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)


def cast(m, half, levels, ty, tz, n=44, rough=.006):
    """Cast turret: plan curve lofted over (z, scale x, scale y, shift y)."""
    o = outline(half, n)
    ob = loft(m, [[(x * a, y * b + d + ty, z + tz) for x, y in o] for z, a, b, d in levels], smooth=50)
    return roughen(ob, rough, 5, 2) if rough else ob


def plate_turret(m, half, h, ty, tz, inset=.12, front=0., bevel=.018, back=.95):
    """Welded turret from flat plates; half plan points (x,y)."""
    P = []
    for x, y in half:
        P += [(x, y + ty, tz + .03), (max(.05, x - inset), y * back + ty, tz + h - (front if y > half[len(half) // 2][1] else 0))]
    return sym(m, P, bevel, 2)


def fender(m, x0, x1, y0, y1, z, dz=.22, t=.014):
    o = []
    for s in (-1, 1):
        o.append(box(m, (x1 - x0, y0 - y1, t), (s * (x0 + x1) / 2, (y0 + y1) / 2, z), bevel=.003))
        o.append(box(m, (.016, y0 - y1, .045), (s * x1, (y0 + y1) / 2, z - .02), bevel=.003))
        for y, d in ((y0, 1), (y1, -1)):
            o.append(grid(m, 2, 6, lambda u, v, y=y, d=d, s=s: (s * (x0 + (x1 - x0) * u), y + d * dz * math.sin(v * 1.35), z - dz * v * v), thick=.012))
    return o


def hooks(m, x, y0, y1, z):
    o = []
    for s in (-1, 1):
        for y, d in ((y0, 1), (y1, -1)):
            o.append(tube(m, [(s * x, y, z + .08), (s * x, y + d * .17, z + .06), (s * x, y + d * .16, z - .05), (s * x, y + d * .04, z - .07)], .022, 7))
    return o


def bow_mg(v, p, r=.11, L=.3, tilt=0):
    x, y, z = p
    v.h(lathe(v.m, [(0, r * .95), (r * .5, r * .85), (r * .9, r * .35), (r * 1.05, -.04)], (x, y, z), 'y', 18), rod(v.st, (x, y + r * .5, z), (x, y + r + L, z + tilt), .016, 8))
    v.meta['mg'] = (x, y + r + L, z)


def visor(v, p, w=.4, h=.13, rot=(0, 0, 0)):
    x, y, z = p
    return [box(v.m, (w, .08, h), p, rot, .02, 2), box(v.dk, (w * .6, .02, .018), (x, y + .045, z), rot, 0)]


def barrel(v, gy, gz, prof, bore, brake=None):
    """prof [(r,y)] from the trunnion outwards. Returns the y of the muzzle."""
    v.g(gun_barrel(v.m, prof, gy, gz, bore))
    e, r = gy + prof[-1][1], prof[-1][0]
    m = v.m
    if brake == 'double':
        v.g(lathe(m, [(r * 1.05, -.02), (r * 1.65, .0), (r * 1.72, .07), (r * 1.2, .09), (r * 1.2, .17), (r * 1.75, .19), (r * 1.8, .29), (r * 1.25, .32), (bore, .32)], (0, e, gz), 'y', 20))
        for s in (-1, 1):
            v.g(box(v.dk, (.03, .07, r * 1.5), (s * r * 1.2, e + .13, gz), bevel=0))
        e += .34
    elif brake == 'us':
        v.g(lathe(m, [(r, -.02), (r * 1.5, .02), (r * 1.6, .1), (r * 1.6, .3), (r * 1.4, .36), (bore, .36)], (0, e, gz), 'y', 18))
        for s in (-1, 1):
            for d in (.11, .23):
                v.g(box(v.dk, (.03, .07, r * 1.7), (s * r * 1.52, e + d, gz), bevel=0))
        e += .37
    elif brake == 'multi':
        for i in range(6):
            v.g(lathe(m, [(r, 0), (r * 1.38, .01), (r * 1.38, .055), (r, .065)], (0, e + i * .1, gz), 'y', 20))
        v.g(cyl(v.dk, r * 1.02, .58, (0, e + .29, gz), 'y', 18))
        v.g(lathe(m, [(r, .58), (r * 1.4, .59), (r * 1.4, .68), (bore, .68)], (0, e, gz), 'y', 20))
        e += .69
    return e


def set_ring(v, ring, trun, muz):
    v.meta.update(ring=ring, trunnion=trun, muzzle=(trun[0], muz, trun[2]))


def spots(v, L, W, z, deck):
    """Fire, hit and hatch points from the overall box."""
    v.meta.setdefault('fire', (0, -L * .28, deck))
    v.meta['hits'] = [(0, L * .40, z), (W * .5, 0, z), (-W * .5, 0, z), (0, -L * .47, z)]


def spoked(m, y, z, r, w, x, n=5, tire=.055, rub=True):
    """Rubber tyred wheel with open spokes (Vickers, Sherman)."""
    o = [lathe(rubber() if rub else m, [(r - tire, -w / 2), (r, -w / 2 + .012), (r, w / 2 - .012), (r - tire, w / 2)], (x, y, z), 'x', 24),
         lathe(m, [(r - tire - .035, -w * .42), (r - tire, -w * .46), (r - tire, w * .46), (r - tire - .035, w * .42), (r - tire - .035, -w * .42)], (x, y, z), 'x', 24),
         lathe(m, [(0, -w / 2 - .035), (.04, -w / 2 - .035), (.075, -w / 2 - .01), (.085, w / 2)], (x, y, z), 'x', 14)]
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        o.append(hull(m, [(x + dx, y + q * c + e * k * -s, z + q * s + e * k * c) for q, e in ((.06, .05), (r - tire - .01, .032)) for k in (-1, 1) for dx in (-w * .36, -w * .12)], 0))
    return o


def gear(v, x, w, tw, roads, sprk, idl, rollers=(), wheel='disc', pitch=.13, split=False, horn=.07, sag=.035, gap=.035, teeth=16, tire=.06, holes=0, link=None, hub=.1, iw=None, idler_holes=6, rub=True):
    """roads [(y,r)], sprk/idl (y,z,r), rollers [(y,z,r)]. x is the track centre (positive)."""
    m = v.m
    circ = []
    for i, q in enumerate(roads):
        y, r = q[0], q[1]
        z = r + gap if len(q) < 3 else q[2]
        if wheel == 'disc':
            o = wheel_disc(m, y, z, r, w, -x, tire, 8, holes, .045, hub=hub, rub=rub)
        elif wheel == 'spoke':
            o = spoked(m, y, z, r, w, -x, 5, tire)
        elif wheel == 'inter':       # overlapping big discs, outer and inner row
            off = -.21 if i % 2 == 0 else .02
            o = wheel_disc(m, y, z, r, .15, -x + off, tire, 12, 0, .05, double=False, hub=.14) + (wheel_disc(m, y, z, r, .13, -x + off + .3, tire, 8, 0, .02, double=False) if i % 2 == 0 else [])
        else:
            o = wheel(m, y, z, r, w, -x)
        v.W.append((y, z, r, o))
        circ.append((y, z, r))
    for y, z, r in rollers:
        v.W.append((y, z, r, wheel_disc(m, y, z, r, w * .75, -x, min(.03, r * .25), 6, 0, .01, hub=r * .4, rub=rub)))
        circ.append((y, z, r))
    y, z, r = sprk
    v.W.append((y, z, r, sprocket(m, y, z, r, tw * .85, -x, teeth)))
    circ.append(sprk)
    y, z, r = idl
    v.W.append((y, z, r, wheel_disc(m, y, z, r, iw or w * .8, -x, .035, 8, idler_holes, .04, rub=False, hub=min(.1, r * .35))))
    circ.append(idl)
    top = sorted([q[0] for q in rollers]) or [q[0] for q in roads[1:-1]]
    e = sorted([sprk[0], idl[0]])
    v.meta['track'] = dict(x=x, width=tw, circles=circ, pitch=pitch, sag=(e[1] - sprk[2], e[0] + idl[2], list(top), sag), horn=horn, split=split, link=link)


def link_us(chevron=True):
    """Rubber block track with end connectors."""
    def f(w, p):
        m, rb = steel((.13, .12, .11), .5, .75, .5), rubber()
        o = [box(rb, (w * .86, p * .74, .04), (0, 0, .008), bevel=0)]
        for s in (-1, 1):
            o.append(box(m, (w * .07, p * .98, .05), (s * w * .465, p * .02, 0), bevel=0))
            if chevron:
                o.append(box(rb, (w * .42, p * .17, .025), (s * w * .2, 0, .035), (0, 0, s * 22), 0))
        o.append(cyl(m, .013, w * .95, (0, p * .46, 0), 'x', 5))
        o.append(box(m, (.035, p * .5, .07), (0, 0, -.045), bevel=0))
        return o
    return f


def vvss(v, x, ys, r, dy, zr, w=.22, scale=1., roller=True):
    """Volute spring bogies: bracket, two arms, springs and the return roller behind."""
    m, roads, rolls = v.m, [], []
    for y in ys:
        roads += [(y + dy, r), (y - dy, r)]
        for s in (-1, 1):
            X = s * (x + w * .1)
            k = scale
            v.h(sym_box(m, (X, y, .60 * k), (.17, .30 * k, .34 * k), .03), box(m, (.24, .16 * k, .12 * k), (X, y, .80 * k), bevel=.03, seg=2),
                prism(m, [(-.12 * k, 0), (.12 * k, 0), (.09 * k, .30 * k), (-.09 * k, .30 * k)], .22, (X, y, .42 * k), SIDE, .02))
            for d in (-1, 1):
                v.h(hull(m, [(X + e, y + d * a, b) for e in (-.055, .055) for a, b in ((.05 * k, .40 * k), (.05 * k, .54 * k), (dy + .05, r - .02), (dy + .03, r + .14 * k), (dy - .06, r + .02))], .015, 2),
                    cyl(m, .075 * k, .05, (X + s * .07, y + d * dy, r + .035), 'x', 12, bevel=.012),
                    cyl(v.st, .055 * k, .2 * k, (X, y + d * .075 * k, .56 * k), 'z', 10))
            v.h(bolts(m, [(X + s * .087, y + a * k, (.60 + b) * k) for a in (-.1, .1) for b in (-.12, 0, .12)], .013, .014, (s, 0, 0)))
            if roller:
                v.h(hull(m, [(X + e, y + a * k, b * k) for e in (-.04, .04) for a, b in ((-.05, .78), (-.05, .9), (-.32, .90), (-.32, .80))], .012, 1))
        if roller:
            rolls.append((y - .28 * scale, zr, .12 * scale))
    return roads, rolls


def sym_box(m, c, s, b):
    return box(m, s, c, bevel=b, seg=2)


def hvss(v, x, ys, r, dy, w):
    m, roads = v.m, []
    for y in ys:
        roads += [(y + dy, r), (y - dy, r)]
        for s in (-1, 1):
            X = s * x
            v.h(box(m, (.24, .34, .30), (X, y, .56), bevel=.04, seg=2), cyl(v.st, .075, .62, (X, y, .78), 'y', 14, bevel=.01), cyl(m, .055, .74, (X, y, .88), 'y', 12, bevel=.01))
            for i in range(7):
                v.h(lathe(v.st, [(.075, -.012), (.095, 0), (.075, .012)], (X, y - .24 + i * .08, .78), 'y', 12))
            for d in (-1, 1):
                v.h(hull(m, [(X + e, y + d * a, b) for e in (-.06, .06) for a, b in ((.08, .42), (.08, .56), (dy + .04, r), (dy + .02, r + .18), (dy - .1, .84), (dy - .14, .5))], .02, 2), cyl(m, .08, .3, (X, y + d * dy, r + .035), 'x', 12, bevel=.012))
    return roads


def cal50(m_, st, loc, yaw=0, r=1.):
    """Browning M2 on a pintle."""
    x, y, z = loc
    o = [cyl(st, .03, .28, (0, 0, .14), n=10), box(st, (.09, .40, .11), (0, 0, .34), bevel=.015, seg=2), tube(st, [(0, .2, .355), (0, .95, .355)], .021, 8), tube(st, [(0, .2, .355), (0, .52, .355)], .034, 8),
         box(st, (.03, .02, .12), (0, -.24, .34), bevel=.005), box(m_, (.13, .24, .19), (-.14, .06, .33), bevel=.01), box(st, (.02, .02, .05), (0, .9, .38), bevel=0)]
    for s in (-1, 1):
        o.append(tube(st, [(s * .02, -.21, .36), (s * .05, -.3, .37), (s * .05, -.3, .29)], .011, 5))
    return [xf(q, loc, (0, 0, yaw)) for q in o]


def split_hatch(m, r, loc, h=.06):
    x, y, z = loc
    o = [lathe(m, [(r * 1.12, 0), (r * 1.12, h), (r * 1.0, h + .012), (0, h + .012)], loc, 'z', 26)]
    for s in (0, 180):
        o.append(prism(m, [(r * .95 * math.cos(a), r * .95 * math.sin(a) + .008) for a in np.linspace(.03, math.pi - .03, 12)], .03, (x, y, z + h + .024), (0, 0, s), .008))
    return o


def vision_cupola(m, x, y, z, r=.36, h=.24):
    """US and Soviet cupola with a ring of vision blocks."""
    o = [lathe(m, [(r * 1.2, 0), (r * 1.18, h * .55), (r * 1.0, h), (r * .92, h + .015), (0, h + .015)], (x, y, z), 'z', 28)]
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) + .3:
        o.append(box(m, (.2, .06, .1), (x + r * 1.13 * math.cos(a), y + r * 1.13 * math.sin(a), z + h * .5), (0, 0, math.degrees(a) - 90), .015, 2))
        o.append(box(steel((.015, .02, .025), 0, 0, .12), (.15, .02, .045), (x + (r * 1.13 + .028) * math.cos(a), y + (r * 1.13 + .028) * math.sin(a), z + h * .5), (0, 0, math.degrees(a) - 90), 0))
    return o + hatch(m, r * .8, (x, y, z + h + .01), dome=.02)


def crates_deck(v, items):
    """Stowage: ('box'|'roll'|'can', loc, size, yaw)."""
    canvas = cloth((.13, .115, .065), .3, .5)
    for k, loc, s, a in items:
        if k == 'box':
            v.h(box(wood((.2, .17, .09)), s, loc, (0, 0, a), .01), box(v.st, (s[0] * 1.01, .03, s[2] * 1.01), loc, (0, 0, a), .002))
        elif k == 'roll':
            v.h(roughen(subdiv(cyl(canvas, s[1], s[0], loc, 'x', 14, bevel=.02), 1), .018, 6), *[xf(tube(leather(), [(0, (s[1] + .006) * math.cos(b), (s[1] + .006) * math.sin(b)) for b in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .01, 5, True), (loc[0] + q * s[0], loc[1], loc[2])) for q in (-.28, .28)])
        elif k == 'can':
            v.h(box(v.m, (.17, .34, .46), loc, (0, 0, a), .025, 2), tube(v.m, [(loc[0], loc[1] - .08, loc[2] + .23), (loc[0], loc[1] - .08, loc[2] + .27), (loc[0], loc[1] + .08, loc[2] + .27), (loc[0], loc[1] + .08, loc[2] + .23)], .011, 5))


def skirts(v, x, ys, z0, z1, rot=0):
    """Thin side plates hung on a rail."""
    for s in (-1, 1):
        for a, b in zip(ys[:-1], ys[1:]):
            c = .06
            v.h(prism(v.m, [(a - .01, z0 + c), (a - c, z0), (b + c, z0), (b + .01, z0 + c), (b + .01, z1), (a - .01, z1)], .012, (s * x, 0, 0), SIDE, .002),
                box(v.m, (.03, .05, .16), (s * (x + .012), (a + b) / 2, z1 - .09), bevel=.004))
        v.h(box(v.st, (.03, abs(ys[0] - ys[-1]), .03), (s * (x - .03), (ys[0] + ys[-1]) / 2, z1 - .03), bevel=.003))


def balkan(v, x, y, z, s=.17, n=(1, 0, .06), where='H'):
    for k in (-1, 1):
        q = cross((k * x, y, z), s, face_rot((k * n[0], n[1], n[2])), v.wh, v.bk)
        v.h(q) if where == 'H' else v.t(q)


def smoke_tubes(v, x, y, z, rot=(-55, 0, -30)):
    for s in (-1, 1):
        for i in range(3):
            v.t(cyl(v.st, .045, .22, (s * x, y, z + i * .1), n=12, rot=(rot[0], 0, s * rot[2])))
