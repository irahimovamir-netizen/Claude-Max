"""Buildings, trees and props of the other nine maps. python3 places.py izba [--shot]
x right, y forward, z up, metres; Godot turns y into -z."""
import json, sys
from city import *
import city



def tube(mat, path, r, n=8, name='tube'):
    """Like kit.tube, but the frame is carried along the path, so an upright trunk never twists."""
    P = [Vector(p) for p in path]
    rings, s = [], None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = t.orthogonal().normalized() if s is None else (s - t * s.dot(t)).normalized()
        u = s.cross(t)
        rr = r[i] if isinstance(r, (list, tuple, np.ndarray)) else r
        rings.append([p + (s * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n)) * rr for k in range(n)])
    return loft(mat, rings, smooth=70, name=name)



def quad(mat, pts, thick=.12, name='quad'):
    ob = obj(name, pts, [tuple(range(len(pts)))], mat, 30)
    solid(ob, thick)
    return ob


def gable(mat, W, Dp, z, h, over=.45, t=.14, wave=.0, seed=0, hole=None):
    """Pitched roof along x: two slopes, slightly sagging; hole=(cx,cy,r) burnt through."""
    o = []
    for s in (-1, 1):
        def f(u, v, s=s):
            x = (u - .5) * (W + over * 2)
            y = s * (v * (Dp / 2 + over))
            sag = -.10 * math.sin(math.pi * u) * (1 - v) + wave * nn(x * .5, y * .7, seed)
            return (x, y, z + h * (1 - v * (Dp / 2 + over) / (Dp / 2)) + sag)
        g = grid(mat, 18, 9, f, thick=t)
        if hole:
            bm = bmesh.new()
            bm.from_mesh(g.data)
            bad = [q for q in bm.faces if math.hypot(q.calc_center_median().x - hole[0], q.calc_center_median().y - hole[1]) < hole[2] * (1 + .5 * nn(q.calc_center_median().x, q.calc_center_median().y, seed))]
            bmesh.ops.delete(bm, geom=bad, context='FACES')
            bm.to_mesh(g.data)
            bm.free()
        o.append(g)
    return o


def window(o, fr, gl, p, w, h, axis, sh=None):
    """Frame, dark glass, optional shutters. axis: outward normal."""
    ax = Vector(axis)
    side = Vector((-ax.y, ax.x, 0))
    R_ = Matrix((side, ax, Vector((0, 0, 1)))).transposed()
    loc = lambda a, b, c: Vector(p) + side * a + ax * b + Vector((0, 0, c))
    b_ = lambda m, s, q, bv=.008: o.append(box(m, s, q, R_, bv))
    b_(gl, (w, .04, h), loc(0, .0, 0), 0)
    for sx in (-1, 1):
        b_(fr, (.10, .12, h + .16), loc(sx * w / 2, .04, 0))
    for sz in (-1, 1):
        b_(fr, (w + .2, .14, .11), loc(0, .04, sz * h / 2))
    b_(fr, (.05, .08, h), loc(0, .03, 0), 0)
    b_(fr, (w, .08, .05), loc(0, .03, h * .15), 0)
    if sh:
        for sx in (-1, 1):
            b_(sh, (w * .5, .05, h), loc(sx * w * .78, .08, 0))


GLASS = lambda: steel((.018, .022, .026), .05, 0, .2)


def izba():
    """Log house with a pitched roof, carved window frames and a brick chimney."""
    lg = wood((.17, .115, .07), 0, .45, 1.)
    lgy = wood((.17, .115, .07), 1, .45, 1.)
    rf = wood((.13, .10, .075), 1, .6, 1.)
    fr = wood((.42, .45, .44), 2, .25)
    sh = wood((.12, .22, .26), 2, .3)
    W, Dp, H = 8.4, 6.4, 2.9
    o = []
    n = 11
    for i in range(n):
        z = .25 + i * .265
        j = .02 * nn(i, 3)
        for s in (-1, 1):
            o.append(cyl(lg, .145, W + .7, (j, s * Dp / 2, z), 'x', 10))
            o.append(cyl(lgy, .145, Dp + .7, (s * W / 2, j, z + .13), 'y', 10))
    o.append(box(lg, (W - .1, Dp - .1, H), (0, 0, H / 2 + .1), bevel=0))
    for s in (-1, 1):
        o.append(prism(rf, [(-Dp / 2 - .1, 0), (Dp / 2 + .1, 0), (0, 2.5)], .1, (s * (W / 2 + .02), 0, H + .1), Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))))
        window(o, fr, GLASS(), (s * (W / 2 + .1), 0, H + .85), .5, .6, (s, 0, 0))
    o += gable(rf, W, Dp, H + .12, 2.55, .6, .1, .10, 3)
    for y in np.arange(.4, 3.6, .55):
        for s in (-1, 1):
            zz = H + .12 + 2.55 * (1 - y / 3.2) + .12
            o.append(rod(rf, (-W / 2 - .6, s * y, zz), (W / 2 + .6, s * y, zz - .02), .045, 6))
    g = GLASS()
    for x in (-2.6, 0, 2.6):
        window(o, fr, g, (x, -Dp / 2 - .16, 1.65), .85, 1.05, (0, -1, 0), sh)
    for s in (-1, 1):
        window(o, fr, g, (s * (W / 2 + .16), -1.2, 1.65), .8, 1.0, (s, 0, 0), sh)
    # porch
    o += [box(rf, (2.2, 1.5, .3), (2.3, Dp / 2 + .8, .2)), box(wood((.14, .09, .055), 2, .3), (1.0, .1, 2.0), (2.3, Dp / 2 + .17, 1.35)), box(rf, (2.6, 1.9, .1), (2.3, Dp / 2 + .95, 2.75), (-14, 0, 0))]
    for s in (-1, 1):
        o.append(box(fr, (.12, .12, 2.3), (2.3 + s * 1.05, Dp / 2 + 1.5, 1.45)))
    o += [box(brick((.36, .15, .09), .2, .5), (.8, .8, 1.9), (-1.2, .6, H + 2.6), bevel=.02), box(brick((.36, .15, .09), .2, .7), (.95, .95, .2), (-1.2, .6, H + 3.5), bevel=.02)]
    FOOT.append((-W / 2 - .3, -Dp / 2 - .3, W / 2 + .3, Dp / 2 + .3, 4.5))
    return o


def cottage(W=11, Dp=8.5, fl=2, col=(.40, .37, .32), roof=(.17, .07, .045), stone=.6, seed=1, hole=True):
    """West European stone house: plastered walls, gable roof with tiles, shutters."""
    m = concrete(col, 0, .25, .5)
    st = brick((.36, .33, .29), 1 - stone, .25, col)
    rf = brick(roof, 0, .3)
    fr, sh = wood((.45, .44, .40), 2, .2), wood([(.10, .18, .12), (.20, .08, .06), (.10, .14, .20)][seed % 3], 2, .3)
    H = fl * 2.9 + .4
    o = [box(st, (W, Dp, H), (0, 0, H / 2 - .1), bevel=.03), box(m, (W + .14, Dp + .14, .7), (0, 0, .2), bevel=.02), box(m, (W + .16, Dp + .16, .18), (0, 0, H - .2), bevel=.02)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(int(H / .5)):
                o.append(box(m, (.55 if k % 2 else .35, .35 if k % 2 else .55, .4), (sx * (W / 2 - .12), sy * (Dp / 2 - .12), .3 + k * .5), bevel=.015))
        o.append(prism(st, [(-Dp / 2, 0), (Dp / 2, 0), (0, Dp * .42)], .3, (sx * (W / 2 - .15), 0, H - .12), Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))))
    o += gable(rf, W, Dp, H - .05, Dp * .42, .45, .14, .08, seed, (W * .22, -Dp * .25, 1.9) if hole else None)
    if hole:
        ch = wood((.09, .065, .045), 1, .3, 1, .8)
        for k in range(5):
            x = W * .22 - 1.6 + k * .8
            o.append(rod(ch, (x, -Dp / 2 - .2, H + .1), (x + .1 * nn(k, 1), 0, H + Dp * .42 - .1), .08, 5))
    g = GLASS()
    nb = int(W / 2.8)
    for f in range(fl):
        z = 1.6 + f * 2.9
        for i in range(nb):
            x = (i + .5) * W / nb - W / 2
            for s in (-1, 1):
                if f == 0 and i == nb // 2 and s == -1:
                    o += [box(sh, (1.1, .12, 2.2), (x, s * Dp / 2, 1.1)), box(m, (1.5, .3, .2), (x, s * (Dp / 2 + .05), 2.35)), box(m, (1.7, .8, .22), (x, s * (Dp / 2 + .4), .05))]
                    continue
                window(o, fr, g, (x, s * (Dp / 2 + .02), z), .95, 1.35, (0, s, 0), sh)
        for s in (-1, 1):
            window(o, fr, g, (s * (W / 2 + .02), 0, z), .95, 1.35, (s, 0, 0), sh)
    for s in (-1, 1):
        o += [box(brick((.32, .13, .08), .1, .6), (.9, .7, 1.9), (s * (W / 2 - .7), .5, H + Dp * .40), bevel=.02), cyl(brick((.32, .13, .08)), .14, .4, (s * (W / 2 - .7), .5, H + Dp * .40 + 1.1), n=10)]
    FOOT.append((-W / 2 - .2, -Dp / 2 - .2, W / 2 + .2, Dp / 2 + .2, H))
    return o


def church():
    """Village church: nave, square tower, spire with a hole in the roof."""
    col = (.40, .385, .35)
    st = brick((.38, .355, .31), .15, .3, col)
    m = concrete(col, 0, .3)
    sl = steel((.075, .08, .09), .15, 0, .6)
    g = GLASS()
    o = [box(st, (8.4, 16, 7), (0, 2.5, 3.4), bevel=.04), box(st, (5.2, 5.2, 14), (0, -7.5, 6.9), bevel=.05), box(m, (8.7, 16.3, .5), (0, 2.5, .2), bevel=.03), box(m, (5.6, 5.6, .35), (0, -7.5, 9.6), bevel=.03), box(m, (5.7, 5.7, .4), (0, -7.5, 13.9), bevel=.03)]
    roof = gable(sl, 16, 8.4, 6.9, 4.6, .3, .12, .05, 4, (2.5, 2.0, 2.4))
    for q in roof:
        xf(q, (0, 2.5, 0), (0, 0, 90))
    o += roof
    o.append(prism(st, [(-4.2, 0), (4.2, 0), (0, 4.6)], .4, (0, 10.3, 6.85), Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))))
    # spire
    V = [(sx * 2.75, sy * 2.75 - 7.5, 14.1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * 1.4, sy * 1.4 - 7.5, 17) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(0, -7.5, 23.5)]
    o.append(obj('spire', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], sl, 20))
    o.append(rod(sl, (0, -7.5, 23.3), (0, -7.5, 24.4), .05))
    arch = lambda x, y, z, w, h, r: prism(g, [(-w / 2, 0), (w / 2, 0), (w / 2, h * .62), (w * .3, h * .86), (0, h), (-w * .3, h * .86), (-w / 2, h * .62)], .1, (x, y, z), r)
    side = lambda s: Matrix(((0, 0, s), (s, 0, 0), (0, 1, 0)))
    front = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    for s in (-1, 1):
        for y in (-2.6, .8, 4.2, 7.6):
            o.append(arch(s * 4.2, y, 2.0, 1.2, 3.6, side(s)))
            o.append(hull(m, [(s * 4.1, y + 1.7 + a, z) for a in (-.35, .35) for z in (0, 6.2)] + [(s * 5.0, y + 1.7 + a, 0) for a in (-.35, .35)] + [(s * 4.8, y + 1.7 + a, 3.8) for a in (-.35, .35)], .02))
        o.append(arch(s * 2.6, -7.5, 10.4, 1.3, 2.6, side(s)))
    o += [arch(0, -10.1, 10.4, 1.3, 2.6, front), arch(0, -10.1, .1, 1.9, 3.6, front), arch(0, -10.1, 5.6, 1.1, 2.2, front)]
    o += heap(earth((.24, .22, .19), 0, .9), 5.2, 5.0, 2.6, 2.4, 1.1, 6, 18, 70, brick((.38, .355, .31)), 5, 8)
    FOOT.extend([(-4.4, -5.6, 4.4, 10.7, 8), (-2.8, -10.3, 2.8, -4.8, 14)])
    return o


def fort():
    """Brick casemate range of the fortress with an arched gate through it."""
    m = brick((.36, .135, .075), .05, .55)
    c = concrete((.40, .37, .32), 0, .5)
    L, Dp, H = 30, 9, 8.2
    o = []
    x0, y0 = -L / 2, -Dp / 2
    Hf = Dmg(H, [(12, -3, 5.5, 3.6), (-13, 4, 4.5, 4.6)], 7)
    for si, (a, b) in enumerate((((x0, y0), (x0 + L, y0)), ((x0 + L, y0), (x0 + L, y0 + Dp)), ((x0 + L, y0 + Dp), (x0, y0 + Dp)), ((x0, y0 + Dp), (x0, y0)))):
        ln = math.dist(a, b)
        op = []
        if si in (0, 2):
            for i in range(9):
                u = (i + .5) * ln / 9
                if i == 4:
                    op.append((u - 2.6, u + 2.6, -.3, 4.6, True))
                else:
                    op += [(u - .6, u + .6, 1.1, 2.9, True), (u - .5, u + .5, 5.0, 6.5, True)]
        ob, pr, holes, M = wall(m, a, b, Hf, .8, op, seed=40 + si)
        o.append(ob)
        if si in (0, 2):
            for v in (4.2, 7.7):
                for u0, u1 in ((.2, ln * .40), (ln * .60, ln * .78)):
                    q = box(c, (u1 - u0, .25, .5), bevel=.02)
                    q.data.transform(M @ Matrix.Translation(((u0 + u1) / 2, v, .4)))
                    o.append(q)
            for i in range(10):
                u = min(ln - .4, max(.4, i * ln / 9))
                if abs(u - ln / 2) > 2.2 and Hf(-L / 2 + u if si == 0 else L / 2 - u, y0 if si == 0 else -y0) > 7:
                    q = box(m, (.7, 7.4, .5), bevel=.02)
                    q.data.transform(M @ Matrix.Translation((u, 3.6, .5)))
                    o.append(q)
    for s in (-1, 1):
        o.append(wall(m, (s * 2.9, y0 + .4), (s * 2.9, -y0 - .4), Hf, .6, (), seed=60)[0])
        # round towers of the gate
        o.append(lathe(m, [(1.5, -.3), (1.5, 8.4), (1.75, 8.6), (1.75, 9.2), (1.3, 9.2), (1.3, 8.7), (0, 8.7)], (s * 4.2, y0 - .4, 0), n=18))
        for k in range(8):
            a = k * math.pi / 4
            o.append(box(m, (.5, .35, .5), (s * 4.2 + 1.55 * math.cos(a), y0 - .4 + 1.55 * math.sin(a), 9.4), (0, 0, math.degrees(a) + 90)))
    o.append(slab(concrete((.28, .25, .22), 0, .6), x0 + .5, y0 + .5, x0 + L - .5, y0 + Dp - .5, 4.7, Hf, seed=9))
    for bx, by, r in ((12, -4.4, 3.4), (-13, 4.6, 3)):
        o += heap(earth((.22, .13, .10), 0, .8), bx, by, r, r * .8, 1.9, 5 + int(r), 20, 110, m, 4, 8)
    FOOT.extend([(-15.3, -4.9, -2.6, 4.9, 8), (2.6, -4.9, 15.3, 4.9, 8), (-5.8, -6.4, -2.6, -4, 8), (2.6, -6.4, 5.8, -4, 8)])
    return o


def hall():
    """Large public building with a row of columns, burnt out. No signs or inscriptions."""
    c = concrete((.40, .375, .33), 0, .75)
    m = brick((.30, .16, .11), .9, .7, (.40, .37, .32))
    W, Dp, H = 38, 17, 13
    Hf = Dmg(H, [(16, 6, 8, 3.5), (-17, -4, 6, 6)], 21)
    o = []
    for si, (a, b) in enumerate((((-W / 2, -Dp / 2), (W / 2, -Dp / 2)), ((W / 2, -Dp / 2), (W / 2, Dp / 2)), ((W / 2, Dp / 2), (-W / 2, Dp / 2)), ((-W / 2, Dp / 2), (-W / 2, -Dp / 2)))):
        ln = math.dist(a, b)
        nb = int(ln / 3.8)
        op = []
        for i in range(nb):
            u = (i + .5) * ln / nb
            mid = si == 0 and abs(u - ln / 2) < 1.5
            op += [(u - .8, u + .8, .1 if mid else 1.6, 4.4, True), (u - .7, u + .7, 6.0, 8.6, False), (u - .6, u + .6, 9.8, 11.2, False)]
        ob, pr, holes, M = wall(m, a, b, Hf, .8, op, seed=80 + si, step=.4)
        o.append(ob)
        for v, pz in ((.5, .5), (5.2, .35), (12.4, .7)):
            for k in range(int(ln / 3)):
                u = (k + .5) * ln / int(ln / 3)
                pt = Vector(a).lerp(Vector(b), u / ln)
                if Hf(pt.x, pt.y) > v + .5:
                    q = box(c, (ln / int(ln / 3), .5, pz * 2), bevel=.02)
                    q.data.transform(M @ Matrix.Translation((u, v, .3)))
                    o.append(q)
    for i in range(8):
        x = -10.5 + i * 3
        full = 1 if i not in (6,) else .35
        y = -Dp / 2 - 3.2
        o.append(roughen(lathe(c, [(.75, .9), (.75, 1.2), (.62, 1.35), (.60, 1.4), (.56, 1.4 + 5 * full), (.50, 1.4 + 9.2 * full), (.0, 1.4 + 9.25 * full)], (x, y, 0), n=18), .025, 2, i))
        if full == 1:
            o.append(box(c, (1.5, 1.5, .45), (x, y, 10.8), bevel=.03))
    o += [box(c, (19.5, 1.7, 1.5), (-1.5, -Dp / 2 - 3.2, 11.75), bevel=.04), box(c, (19.5, 3.4, .4), (-1.5, -Dp / 2 - 1.6, 12.2), bevel=.03)]
    o.append(prism(c, [(-10.2, 0), (9.6, 0), (4, 1.9), (0, 3.4)], 1.4, (-1.3, -Dp / 2 - 3.2, 12.5), Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))))
    for k in range(5):
        o.append(box(c, (25 + k * 1.0, .45, .18), (0, -Dp / 2 - 4.4 - k * .42, .82 - k * .18), bevel=.01))
    o.append(box(c, (25, 4.6, .9), (0, -Dp / 2 - 2.1, .43), bevel=.02))
    for x in (-9, 0, 9):
        o.append(wall(m, (x, -Dp / 2 + .5), (x, Dp / 2 - .5), Hf, .5, [(7, 9, .5, 3.2, False)], seed=90, step=.5)[0])
    for z in (5.0, 9.2):
        o.append(slab(concrete((.28, .26, .23), 0, .7), -W / 2 + .5, -Dp / 2 + .5, W / 2 - .5, Dp / 2 - .5, z, Hf, c=.9, seed=int(z)))
    for bx, by, r in ((17, 8, 5), (-18, -6, 4)):
        o += heap(earth((.21, .19, .165), 0, .8), bx, by, r, r * .8, 2.2, 7, 22, 120, m, 6, 14)
    FOOT.extend([(-W / 2 - .4, -Dp / 2 - .4, W / 2 + .4, Dp / 2 + .4, 13), (-12.5, -Dp / 2 - 4.4, 12.5, -Dp / 2, 3)])
    return o


def adobe():
    """Flat-roofed desert house of mud brick with a small walled yard."""
    m = concrete((.47, .36, .235), 0, .05, .4)
    w = wood((.20, .14, .09), 1, .5)
    g = steel((.02, .018, .015), 0, 0, .9)
    o = []
    for (x, y, sx, sy, h) in ((0, 0, 7, 5.5, 3.3), (4.6, .6, 3.4, 4, 2.7)):
        b = box(m, (sx, sy, h), (x, y, h / 2 - .1), bevel=.12, seg=2)
        o.append(roughen(b, .05, 1.5, int(x)))
        for s in (-1, 1):
            o += [box(m, (sx, .3, .5), (x, y + s * (sy / 2 - .15), h + .05), bevel=.08), box(m, (.3, sy, .5), (x + s * (sx / 2 - .15), y, h + .05), bevel=.08)]
        for k in range(int(sx / .8)):
            o.append(cyl(w, .07, sy + .9, (x - sx / 2 + .6 + k * .8, y, h - .35), 'y', 7))
    o += [box(w, (1.1, .12, 2.0), (-1.2, -2.75, 1.0)), box(g, (.6, .1, .7), (1.2, -2.76, 1.9)), box(g, (.6, .1, .7), (4.8, -1.42, 1.6)), box(g, (.1, .6, .7), (-3.52, .6, 1.9))]
    for a, b in (((-3.4, -2.8), (-3.4, -7.5)), ((-3.4, -7.5), (2.2, -7.5)), ((5, -7.5), (6.2, -7.5)), ((6.2, -7.5), (6.2, -1.5))):
        L = math.dist(a, b)
        o.append(roughen(box(m, (L + .3, .35, 1.3), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .55), (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), .1, 2), .05, 1, 3))
    FOOT.extend([(-3.7, -2.9, 6.5, 2.9, 3), (-3.6, -7.7, -3.2, -2.8, 1.2), (-3.4, -7.7, 2.2, -7.3, 1.2), (5, -7.7, 6.4, -7.3, 1.2), (6.0, -7.5, 6.4, -1.5, 1.2)])
    return o


def well():
    m = brick((.42, .35, .26), .1, .1, (.45, .38, .28))
    w = wood((.20, .14, .09), 2, .5)
    o = [lathe(m, [(1.15, -.2), (1.15, .85), (1.25, .9), (1.25, 1.0), (.85, 1.0), (.85, .2), (0, .2)], n=22)]
    for s in (-1, 1):
        o.append(box(w, (.14, .14, 2.3), (s * 1.0, 0, 1.6)))
    o += [cyl(w, .1, 2.2, (0, 0, 2.5), 'x', 9), tube(cloth((.3, .24, .15)), [(0, 0, 2.5), (.02, .02, 1.7), (0, 0, 1.2)], .02, 5), lathe(w, [(.0, 0), (.16, 0), (.2, .3), (.17, .3), (.14, .04), (0, .04)], (0, 0, .95), n=12)]
    FOOT.append((-1.2, -1.2, 1.2, 1.2, 1))
    return o


def rock(seed, s):
    def f():
        m = concrete((.33, .27, .20), 0, .05, .7)
        o = []
        rng = np.random.RandomState(seed)
        for i in range(5):
            a = rng.uniform(0, 6.3)
            r = s * (1 if i == 0 else rng.uniform(.3, .6))
            p = Vector((math.cos(a), math.sin(a), 0)) * (0 if i == 0 else s * rng.uniform(.7, 1.1))
            pts = [p + Vector(rng.normal(size=3)).normalized() * r * rng.uniform(.75, 1.05) for _ in range(26)]
            b = hull(m, [(q.x, q.y, max(-.3, q.z * .75 + r * .25)) for q in pts], .05, 1)
            o.append(roughen(b, .06 * s, 1.4, i))
        FOOT.append((-s * .95, -s * .95, s * .95, s * .95, s))
        return o
    return f


def pillbox():
    """Casemate of the coastal wall."""
    c = concrete((.40, .385, .35), .8, .35, .8)
    d = steel((.01, .01, .01), 0, 0, .9)
    o = [hull(c, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((4.2, -3.2, -.4), (4.2, 3.4, -.4), (3.9, -3.0, 2.9), (3.9, 3.2, 2.9))], .12, 2), box(c, (9, 7.6, .7), (0, .1, 3.1), bevel=.1, seg=2), box(d, (3.6, .5, .8), (0, 3.3, 1.7), bevel=0), box(c, (4.4, .5, .25), (0, 3.55, 1.2), bevel=.03), box(c, (4.6, .9, .3), (0, 3.4, 2.3), bevel=.03),
         box(d, (1.0, .3, 1.8), (-2, -3.15, .9), bevel=0), cyl(c, .35, .5, (2.2, -1, 3.6), n=14)]
    e = earth((.30, .25, .17), .3, .4)
    for s in (-1, 1):
        o.append(grid(e, 14, 14, lambda u, v, s=s: (s * (4.0 + 3.6 * u), -3.6 + 7.2 * v, 2.9 * (1 - u) ** 1.5 * (1 - .3 * abs(2 * v - 1)) - .3 + .15 * nn(u * 4, v * 4, s))))
    FOOT.append((-4.8, -3.6, 4.8, 3.8, 3.2))
    return o


def boat():
    """Flat-bottomed landing craft of plywood and steel, ramp down."""
    m = paint((.17, .19, .19), .9, .6, .5, rust=.6)
    s = steel((.10, .11, .11), .7)
    w = wood((.16, .13, .09), 1, .5)
    L, W = 11, 3.2
    o = [hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((1.2, -L / 2, -.2), (1.4, L / 2 - 1.2, -.1), (1.6, -L / 2, .7), (1.6, L / 2 - .3, .5))], .05), box(w, (2.6, 7.8, .08), (0, .9, .72), bevel=0)]
    for sx in (-1, 1):
        o += [box(m, (.12, L - .4, 1.5), (sx * 1.55, 0, 1.35), bevel=.02), box(s, (.22, L - .3, .12), (sx * 1.58, 0, 2.12), bevel=.02)]
        for y in np.arange(-4.8, 5, 1.2):
            o.append(box(s, (.08, .1, 1.4), (sx * 1.65, y, 1.35), bevel=.005))
    o += [box(m, (3.1, 2.6, 1.6), (0, -4.0, 1.3), bevel=.04), box(m, (1.1, 1.0, .9), (.8, -3.6, 2.4), bevel=.03), box(m, (3.2, .12, 1.5), (0, -L / 2 + .1, 1.35)), box(m, (2.7, 2.5, .12), (0, L / 2 + .8, .35), (-22, 0, 0), .02)]
    for k in range(6):
        o.append(box(s, (2.5, .06, .05), (0, L / 2 - .1 + k * .38, .72 - k * .15), (-22, 0, 0), 0))
    FOOT.append((-1.8, -5.6, 1.8, 5.8, 2))
    return [xf(q, (0, 0, -.1), (0, 2, 0)) for q in o]


def ship():
    """Grey steamer far out at sea: only a silhouette in the haze."""
    m = paint((.13, .14, .145), .8, .1, .1, rust=.8)
    d = steel((.05, .05, .05), .5)
    rows = []
    for t in np.linspace(0, 1, 13):
        y = -38 + 76 * t
        w = 5.6 * (1 - abs(2 * t - 1) ** 3.2) + .15
        z = 5 + 2.2 * (2 * t - 1) ** 2
        rows.append([(-w * .7, y, -3), (-w, y, 1), (-w, y, z), (w, y, z), (w, y, 1), (w * .7, y, -3)])
    o = [loft(m, rows), box(m, (8, 18, 3), (0, -6, 7), bevel=.05), box(m, (7, 9, 2.6), (0, -3, 9.8), bevel=.05), box(m, (9, 3, 2.2), (0, 0, 12.2), bevel=.05), cyl(d, 1.5, 7, (0, -9, 13), n=20, rot=(6, 0, 0))]
    for y in (22, -26):
        o += [rod(d, (0, y, 5), (0, y, 21), .22, 8), rod(d, (0, y, 8), (3, y + 8, 14), .12, 6), rod(d, (0, y, 8), (-3, y - 8, 14), .12, 6), box(m, (5, 6, 1), (0, y + 5, 6.4))]
    return o


def pier():
    """Wooden mole on piles, 16 m."""
    w = wood((.17, .135, .10), 0, .7)
    p = wood((.12, .095, .07), 2, .6)
    o = [box(w, (3.6, .28, .09), (0, -8 + .15 + i * .32, 1.55 + .02 * nn(i, 2)), (0, 0, nn(i, 4) * 3), .008) for i in range(50) if i not in (17, 18, 33)]
    for y in np.arange(-7.5, 8, 3):
        for s in (-1, 1):
            o.append(cyl(p, .17, 6, (s * 1.6, y, -.9), n=9))
        o += [box(p, (3.6, .22, .25), (0, y, 1.36)), rod(p, (-1.6, y, -.2), (1.6, y, 1.2), .07, 6)]
    for s in (-1, 1):
        o.append(box(p, (.2, 16, .2), (s * 1.5, 0, 1.42)))
    return o


def bridge():
    """Side walls and arches of a stone bridge over a 9 m wide earth dam (units drive on the ground between them)."""
    st = brick((.36, .33, .28), .1, .35, (.40, .37, .32))
    c = concrete((.38, .36, .32), 0, .4)
    d = steel((.008, .009, .01), 0, 0, .7)
    o = []
    L = 20
    for s in (-1, 1):
        o.append(box(st, (L, .6, 5), (0, s * 4.7, -1.9), bevel=.03))
        o.append(box(c, (L + .2, .8, .18), (0, s * 4.7, .95), bevel=.03))
        o.append(box(c, (L, .75, .2), (0, s * 4.72, -.15), bevel=.02))
        for x in (-5.5, 0, 5.5):
            a = np.linspace(0, math.pi, 13)
            o.append(prism(d, [(2.0 * math.cos(q), 1.6 * math.sin(q)) for q in a] + [(-2.0, -2.2), (2.0, -2.2)], .2, (x, s * 4.96, -2.4), Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0)))))
            for q in a[::2]:
                o.append(box(c, (.35, .25, .5), (x + 2.15 * math.cos(q), s * 5.02, -2.4 + 1.75 * math.sin(q)), (0, 90 - math.degrees(q), 0), .02))
        for x in (-2.75, 2.75):
            o.append(box(st, (1.0, .9, 4), (x, s * 5.2, -2.6), bevel=.04))
    for s in (-1, 1):
        FOOT.append((-L / 2, s * 4.7 - .4, L / 2, s * 4.7 + .4, 1))
    return o


def gat():
    """Corduroy road of logs through the swamp, 8 m."""
    w = wood((.16, .12, .08), 0, .6)
    rng = np.random.RandomState(3)
    o = [cyl(w, rng.uniform(.10, .15), rng.uniform(5.2, 6.4), (rng.uniform(-.2, .2), -4 + .14 + i * .27, .02 + rng.uniform(-.03, .03)), n=9, rot=(0, 90, rng.uniform(-3, 3))) for i in range(30)]
    wy = wood((.13, .10, .07), 1, .6)
    for s in (-1, 1):
        o.append(cyl(wy, .13, 8.4, (s * 2.7, 0, .15), 'y', 9))
    return o


def rail():
    """Railway track, 12 m along y."""
    s, w = steel((.13, .10, .08), .8), wood((.12, .09, .065), 0, .5)
    e = earth((.24, .215, .19), 0, 1.)
    o = [grid(e, 9, 14, lambda u, v: ((u - .5) * 5, (v - .5) * 12, .26 * (1 - abs(2 * u - 1) ** 3) + .05 * nn(u * 9, v * 14) - .06))]
    for i in range(18):
        o.append(box(w, (2.6, .24, .16), (0, -5.7 + i * .67, .26), (0, 0, nn(i, 1) * 3), .01))
    for x in (-.76, .76):
        o += [box(s, (.07, 12, .04), (x, 0, .50), bevel=0), box(s, (.02, 12, .13), (x, 0, .42), bevel=0), box(s, (.14, 12, .025), (x, 0, .35), bevel=0)]
    return o


def wagon():
    """Burnt boxcar on the rails."""
    w = wood((.17, .06, .04), 2, .4, 1, .55)
    s = steel((.09, .07, .06), .9)
    o = [box(s, (2.6, 7.2, .25), (0, 0, 1.15))]
    for x in (-1.3, 1.3):
        for i in range(30):
            y = -3.5 + i * .24
            if not (x > 0 and abs(y) < .9) and nn(i, x, 5) > -.33:
                o.append(box(w, (.05, .22, 2.3 * (1 if nn(i, x) > -.25 else .5)), (x, y, 1.25 + 1.15 * (1 if nn(i, x) > -.25 else .5)), bevel=0))
        for y in (-3.6, -1, 1, 3.6):
            o.append(box(s, (.08, .1, 2.4), (x * 1.03, y, 2.4)))
    for y in (-3.6, 3.6):
        for i in range(11):
            o.append(box(w, (.22, .05, 2.4), (-1.2 + i * .24, y, 2.4), bevel=0))
    o.append(grid(s, 9, 18, lambda u, v: ((u - .5) * 2.8, (v - .5) * 7.5, 3.6 + .45 * math.cos((u - .5) * math.pi) - .5 * math.exp(-((v - .7) * 6) ** 2)), thick=.04))
    for y in (-2.2, 2.2):
        for x in (-.76, .76):
            o.append(cyl(s, .47, .12, (x, y, .95 - .02), 'x', 22, bevel=.02))
        o.append(cyl(s, .07, 1.8, (0, y, .95), 'x', 10))
    FOOT.append((-1.4, -3.8, 1.4, 3.8, 3.5))
    return o


def haystack():
    h = cloth((.36, .27, .11), .5, .15, .9)
    o = [roughen(lathe(h, [(0, 3.1), (.7, 2.7), (1.5, 1.8), (1.9, .9), (1.75, .1), (1.6, -.2)], n=26, smooth=80), .22, 2.2, 3)]
    rng = np.random.RandomState(1)
    for i in range(140):
        a, z = rng.uniform(0, 6.28), rng.uniform(.1, 2.6)
        r = np.interp(z, [.1, .9, 1.8, 2.7], [1.75, 1.95, 1.55, .75])
        p = Vector((r * math.cos(a), r * math.sin(a), z))
        o.append(rod(h, p, p + Vector((math.cos(a) * .3, math.sin(a) * .3, rng.uniform(-.35, .1))), .012, 3))
    o.append(cyl(wood((.16, .12, .08), 2, .4), .05, 1.0, (0, 0, 3.3), n=7))
    FOOT.append((-1.5, -1.5, 1.5, 1.5, 2.4))
    return o


def fence():
    """Wattle and board fence, 6 m."""
    w = wood((.17, .13, .09), 2, .65)
    o = [box(w, (.16, .03, 1.15 + .15 * nn(i, 7)), (-2.9 + i * .2, 0, .6), (0, nn(i, 3) * 6, 0), .004) for i in range(30) if nn(i, 9, 2) > -.3]
    for x in (-3, -1, 1, 3):
        o.append(cyl(w, .07, 1.7, (x, .08, .5), n=7))
    for z in (.35, .95):
        o.append(box(wood((.17, .13, .09), 0, .65), (6.1, .05, .09), (0, .05, z)))
    FOOT.append((-3, -.15, 3, .2, 1.1))
    return o


# ---------------------------------------------------------------- trees
def leaves(name, S, draw, base):
    from PIL import Image, ImageDraw
    p = f'{ROOT}/build/bake/{name}.png'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im = Image.new('RGBA', (S, S), base + (0,))
    draw(ImageDraw.Draw(im), np.random.RandomState(4), S)
    im.save(p)
    return p


def shade(c, k):
    return tuple(int(min(255, v * k)) for v in c) + (255,)


def d_leafy(cols, size, twigs=9):
    def f(dr, r, S):
        for i in range(twigs):
            a = -math.pi / 2 + (i - twigs // 2) * .24
            L = S * r.uniform(.6, .9)
            x, y = S / 2 + (i - twigs // 2) * 12, S * .98
            dr.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=(52, 40, 28, 255), width=6)
            for k in range(int(L / size * 3.2)):
                t = r.uniform(.12, 1)
                px, py, q, s = x + L * t * math.cos(a) + r.normal(0, 26), y + L * t * math.sin(a) + r.normal(0, 26), r.uniform(0, 6.28), size * r.uniform(.7, 1.2)
                pts = [(px + s * (.5 + .5 * math.cos(u)) * math.cos(q) - s * .3 * math.sin(u) * math.sin(q), py + s * (.5 + .5 * math.cos(u)) * math.sin(q) + s * .3 * math.sin(u) * math.cos(q)) for u in np.linspace(0, 6.28, 11)]
                dr.polygon(pts, fill=shade(cols[r.randint(len(cols))], r.uniform(.6, 1.2)))
    return f


def d_needles(cols, L_, droop):
    """A flat conifer branch: stem and side twigs full of needles."""
    def f(dr, r, S):
        for i in range(17):
            t = i / 17
            for s in (-1, 1):
                x, y = S / 2, S * (.98 - .9 * t)
                a = -math.pi / 2 + s * (1.05 - .3 * t) + (droop if s > 0 else -droop) * .0
                L = S * .46 * (1 - t * .8) * r.uniform(.85, 1.1)
                for k in range(int(L / 7)):
                    u = k * 7 / L
                    px, py = x + L * u * math.cos(a), y + L * u * math.sin(a) + droop * S * .16 * u * u
                    for z in (-1, 1):
                        q = a + z * r.uniform(.5, 1.0)
                        n = L_ * r.uniform(.7, 1.2)
                        dr.line((px, py, px + n * math.cos(q), py + n * math.sin(q)), fill=shade(cols[r.randint(len(cols))], r.uniform(.6, 1.25)), width=4)
                dr.line((x, y, x + L * math.cos(a), y + L * math.sin(a) + droop * S * .12), fill=(58, 42, 28, 255), width=5)
        dr.line((S / 2, S * .99, S / 2, S * .06), fill=(62, 44, 30, 255), width=11)
    return f


def d_tufts(cols):
    """Pine: short twigs that end in round brushes of long needles."""
    def f(dr, r, S):
        tips = []
        for i in range(13):
            a = -math.pi / 2 + r.uniform(-1.15, 1.15)
            L = S * r.uniform(.25, .80)
            x, y = S / 2 + L * .92 * math.cos(a), S * .97 + L * math.sin(a)
            dr.line((S / 2, S * .97, x, y), fill=(74, 50, 32, 255), width=7)
            tips.append((x, y, a))
            tips.append((S / 2 + (x - S / 2) * .6 + r.normal(0, 40), S * .97 + (y - S * .97) * .6, a))
        for x, y, a in tips:
            for k in range(75):
                q = a + r.normal(0, .95)
                n = S * r.uniform(.07, .145)
                x0, y0 = x - math.cos(a) * r.uniform(0, 60), y - math.sin(a) * r.uniform(0, 60)
                dr.line((x0, y0, x0 + n * math.cos(q), y0 + n * math.sin(q)), fill=shade(cols[r.randint(len(cols))], r.uniform(.55, 1.3)), width=5)
    return f


def d_palm(dr, r, S):
    dr.line((S / 2, S * .99, S / 2, S * .03), fill=(104, 98, 52, 255), width=12)
    for i in range(64):
        t = i / 64
        for s in (-1, 1):
            a = -math.pi / 2 + s * (1.0 - .5 * t)
            L = S * .44 * math.sin(math.pi * min(1, .18 + t * .85)) ** .7
            x, y = S / 2, S * (.97 - .92 * t)
            x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
            c = shade([(92, 104, 46), (110, 112, 54), (74, 92, 40)][r.randint(3)], r.uniform(.7, 1.15))
            dr.polygon([(x, y - 6), (x2, y2), (x, y + 6)], fill=c)


def d_willow(dr, r, S):
    """Hanging shoots of different length: the lower edge is ragged and the upper one round."""
    for i in range(20):
        u = i / 19
        x = S * (.10 + .80 * u) + r.normal(0, 14)
        y0 = S * .30 * abs(2 * u - 1) ** 2
        end = S * r.uniform(.45, .99) * (1 - .25 * abs(2 * u - 1))
        sway = r.uniform(-.10, .10)
        y = y0
        while y < end:
            xx = x + sway * (y - y0)
            t = (y - y0) / max(1, end - y0)
            for _ in range(2):
                q, n = math.pi / 2 + r.normal(0, .55), S * r.uniform(.045, .07) * (1 - .35 * t)
                dr.polygon([(xx - 5, y), (xx + n * .5 * math.cos(q) - 7, y + n * .5 * math.sin(q)), (xx + n * math.cos(q), y + n * math.sin(q)), (xx + n * .5 * math.cos(q) + 7, y + n * .5 * math.sin(q))], fill=shade([(74, 86, 44), (62, 78, 40), (92, 98, 54)][r.randint(3)], r.uniform(.6, 1.2)))
            y += S * .021
        dr.line((x, y0, x + sway * (end - y0), end), fill=(70, 62, 36, 255), width=4)


def card_mat(p):
    m = bpy.data.materials.new('leaves')
    m.use_nodes = True
    t = m.node_tree
    n = t.nodes.new('ShaderNodeTexImage')
    n.image = bpy.data.images.load(p)
    b = t.nodes['Principled BSDF']
    t.links.new(n.outputs[0], b.inputs['Base Color'])
    t.links.new(n.outputs[1], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .8
    m.surface_render_method = 'DITHERED'
    return m


class Cards:
    def __init__(s, c):
        s.V, s.F, s.UV, s.N, s.c = [], [], [], [], Vector(c)

    def add(s, p, d, w, L, side=None):
        """Card from p along d; side: width direction."""
        d = Vector(d).normalized()
        q = Vector(side).normalized() if side is not None else d.orthogonal().normalized()
        b = len(s.V)
        p = Vector(p)
        s.V += [p - q * w / 2, p + q * w / 2, p + q * w / 2 + d * L, p - q * w / 2 + d * L]
        s.F.append((b, b + 1, b + 2, b + 3))
        s.UV += [(0, 0), (1, 0), (1, 1), (0, 1)]
        s.N += [((v - s.c).normalized() + Vector((0, 0, .35))).normalized() for v in s.V[-4:]]

    def done(s, tex):
        o = obj('Leaves', s.V, s.F, card_mat(tex), 180, s.UV)
        o.data.uv_layers[0].name = 'UVMap'
        o.data.normals_split_custom_set([tuple(q) for q in s.N])
        return o


def trunk(mt, H, r, rng, lean=.04, n=12, top=.08):
    pts, rr = [Vector((0, 0, -.4))], [r * 1.35]
    d = Vector((rng.normal(0, lean), rng.normal(0, lean), 1))
    for i in range(n):
        d = (d + Vector((rng.normal(0, lean), rng.normal(0, lean), .12))).normalized()
        pts.append(pts[-1] + d * H / n)
        rr.append(r * (1 - (1 - top) * (i + 1) / n))
    return pts, rr


def plant(kind, seed):
    rng = np.random.RandomState(seed)
    out = []
    FOOT.append((-.25, -.25, .25, .25, .3))
    if kind == 'spruce':
        H, mt = rng.uniform(11, 14), bark()
        pts, rr = trunk(mt, H, .2, rng, .015)
        C = Cards((0, 0, H * .35))
        for i in range(17):
            t = i / 17
            z = 1.0 + (H - 1.3) * t
            R_ = (H * .235) * (1 - t) ** .85 + .35
            for k in range(7 if t < .7 else 5):
                a = k * 2 * math.pi / (7 if t < .7 else 5) + i * .9 + rng.uniform(-.2, .2)
                C.add((0, 0, z), (math.cos(a), math.sin(a), -.32 + .3 * t), R_ * .95, R_ * rng.uniform(.9, 1.1), (-math.sin(a), math.cos(a), rng.uniform(-.25, .25)))
        for a in (0, 1.57):
            C.add((0, 0, H - 1.4), (0, 0, 1), .9, 1.8, (math.cos(a), math.sin(a), 0))
        lv = C.done(leaves('spruce', 1024, d_needles([(38, 58, 34), (48, 70, 40), (30, 48, 32)], 30, .15), (40, 58, 34)))
        out.append((pts, rr, 9))
    elif kind == 'pine':
        H, mt = rng.uniform(13, 16), wood((.30, .15, .075), 2, .25)
        pts, rr = trunk(mt, H, .2, rng, .025)
        C = Cards((0, 0, H * .7))
        out.append((pts, rr, 9))
        for i in range(7, 13):
            for k in range(4):
                a = rng.uniform(0, 6.28)
                L = H * .16 * (1.35 - (i - 7) / 7)
                e = pts[i] + Vector((math.cos(a), math.sin(a), rng.uniform(.0, .45))) * L
                out.append(([pts[i], (pts[i] + e) / 2 + Vector((0, 0, .15)), e], [rr[i] * .4, .03, .015], 5))
                for j in range(6):
                    d = Vector(rng.normal(size=3)) * .55 + Vector((math.cos(a), math.sin(a), .75))
                    C.add(e - Vector((math.cos(a), math.sin(a), -.1)) * rng.uniform(.1, 1.3), d, 1.35, 1.35, Vector(rng.normal(size=3)).cross(d))
        lv = C.done(leaves('pine', 1024, d_tufts([(56, 76, 44), (70, 88, 50), (46, 64, 42)]), (56, 74, 44)))
    elif kind == 'palm':
        H, mt = rng.uniform(7.5, 9.5), wood((.24, .175, .11), 0, .4)
        pts, rr = trunk(mt, H, .22, rng, .05, 14, .75)
        out.append((pts, [r * (1.12 if i % 2 else .92) for i, r in enumerate(rr)], 10))
        C = Cards((0, 0, H - 1))
        for i in range(20):
            a = i * 2.4
            up = .75 - i * .075
            d = Vector((math.cos(a), math.sin(a), up))
            p = pts[-1]
            q = Vector((-math.sin(a), math.cos(a), 0))
            L = rng.uniform(2.9, 3.6)
            # a leaf bends: three cards one after another
            for j in range(3):
                b = len(C.V)
                e = p + d.normalized() * L / 3
                C.V += [p - q * .62, p + q * .62, e + q * .62, e - q * .62]
                C.F.append((b, b + 1, b + 2, b + 3))
                C.UV += [(0, j / 3), (1, j / 3), (1, (j + 1) / 3), (0, (j + 1) / 3)]
                C.N += [Vector((d.x * .4, d.y * .4, .9)).normalized()] * 4
                p, d = e, d + Vector((0, 0, -.55))
        lv = C.done(leaves('palm', 1024, d_palm, (92, 104, 46)))
    elif kind == 'willow':
        H, mt = rng.uniform(6.5, 8), bark()
        pts, rr = trunk(mt, H * .62, .3, rng, .09, 7, .5)
        out.append((pts, rr, 10))
        C, tips = Cards((0, 0, H * .7)), []
        for i in range(4, 8):
            for _ in range(3):
                a = rng.uniform(0, 6.28)
                limb(rng, pts[i], (math.cos(a), math.sin(a), .8), H * .34, rr[i] * .5, 1, out, tips, .0, 2, .25)
        for p, d in tips:
            for _ in range(3):
                a = rng.uniform(0, 3.14)
                C.add(p + Vector((rng.normal(0, .5), rng.normal(0, .5), .35)), (rng.normal(0, .16), rng.normal(0, .16), -1), 1.25, rng.uniform(1.8, 3.2), (math.cos(a), math.sin(a), 0))
        # cards hang down, so the picture starts at the branch
        C.UV = [(u, 1 - v) for u, v in C.UV]
        lv = C.done(leaves('willow', 1024, d_willow, (98, 112, 58)))
    else:
        H = dict(oak=8.5, apple=4.2, poplar=14)[kind] * rng.uniform(.9, 1.1)
        mt = bark()
        pts, rr = trunk(mt, H * (.9 if kind == 'poplar' else .55), dict(oak=.38, apple=.17, poplar=.24)[kind], rng, .02 if kind == 'poplar' else .08, 9, .15 if kind == 'poplar' else .5)
        out.append((pts, rr, 10))
        C, tips = Cards((0, 0, H * .62)), []
        for i in range(2 if kind == 'poplar' else 4, 10):
            for _ in range(3):
                a = rng.uniform(0, 6.28)
                limb(rng, pts[i], (math.cos(a), math.sin(a), 2.2 if kind == 'poplar' else .6), H * (.13 if kind == 'poplar' else .28), rr[i] * .5, 1, out, tips, .08, 2, .28)
        for p, d in tips:
            for _ in range(2):
                h_ = Vector((rng.normal(), rng.normal(), rng.uniform(-.4, 1))).normalized()
                w = rng.uniform(1.0, 1.7) * dict(oak=1.25, apple=.8, poplar=.85)[kind]
                C.add(p, h_, w, w, Vector(rng.normal(size=3)).cross(h_))
        cols = dict(oak=[(70, 90, 40), (86, 100, 44), (58, 76, 36)], apple=[(92, 112, 52), (76, 98, 46), (150, 60, 40)], poplar=[(84, 104, 48), (70, 90, 42), (100, 116, 56)])[kind]
        lv = C.done(leaves(kind, 1024, d_leafy(cols, 60 if kind == 'oak' else 48), cols[0]))
    return [tube(mt, p, r_, n) for p, r_, n in out], lv


NEW = dict(izba=(izba, 2048), cottage_a=(lambda: cottage(), 2048), cottage_b=(lambda: cottage(9, 7.5, 1, (.55, .50, .42), (.10, .10, .11), .25, 5, False), 2048), church=(church, 2048), fort=(fort, 2048), hall=(hall, 2048), adobe=(adobe, 1024), well=(well, 512), rock_a=(rock(2, 2.2), 1024), rock_b=(rock(5, 1.1), 512),
           pillbox=(pillbox, 1024), boat=(boat, 1024), ship=(ship, 512), pier=(pier, 512), bridge=(bridge, 1024), gat=(gat, 512), rail=(rail, 512), wagon=(wagon, 1024), haystack=(haystack, 512), fence=(fence, 256))
TREES = ['spruce_1', 'spruce_2', 'pine_1', 'pine_2', 'palm_1', 'palm_2', 'willow_1', 'willow_2', 'oak_1', 'oak_2', 'apple_1', 'apple_2', 'poplar_1', 'poplar_2']


def main():
    for k in [x for x in sys.argv[1:] if not x.startswith('--')] or list(NEW) + TREES:
        reset()
        FOOT.clear()
        lv, res = None, 512
        if k in NEW:
            fn, res = NEW[k]
            obs = fn()
        else:
            kind, sd = k.split('_')
            obs, lv = plant(kind, int(sd) * 7 + 3)
        o = finish({k: obs}, k, res, 4 if res > 1024 else 10, angle=60)[k]
        export(f'{ROOT}/assets/models/env/{k}.glb', [o] + ([lv] if lv else []), fmt='AUTO' if lv else 'JPEG')
        json.dump([[round(x0, 2), round(-y1, 2), round(x1, 2), round(-y0, 2), h] for x0, y0, x1, y1, h in FOOT], open(f'{ROOT}/assets/models/env/{k}.json', 'w'))
        if '--shot' in sys.argv:
            from preview import shot
            obj('g', [(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], earth())
            b = max(max(o.dimensions), 2)
            shot(f'{ROOT}/build/{k}.png', (0, 0, o.dimensions.z * .4), b * 1.75, 35, 24, (900, 620), 38, 16, 3.5)


if __name__ == '__main__':
    main()
