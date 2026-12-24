"""Stalingrad: burnt-out houses, factory hall, rubble, street props, trees. python3 city.py house_a [--shot]"""
import json, sys
from kit import *
from mathutils import noise
from mathutils.geometry import delaunay_2d_cdt

FOOT = []  # solid rectangles in local model space: x0,y0,x1,y1,height


def nn(x, y=0., z=0.):
    return noise.noise(Vector((x, y, z)))


def inside(poly, p):
    x, y = p
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def plate(mat, outline, holes, t, M, name='wall'):
    """Extruded polygon with holes; M maps local (u,v,w) to world."""
    pts, edges = [], []
    for poly in [outline] + holes:
        b = len(pts)
        pts += [Vector(p) for p in poly]
        edges += [(b + i, b + (i + 1) % len(poly)) for i in range(len(poly))]
    v, e, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-4)
    tri = []
    for q in f:
        c = sum((v[i] for i in q), Vector((0, 0))) / len(q)
        if inside(outline, c) and not any(inside(h, c) for h in holes):
            tri.append(q)
    n = len(v)
    V = [M @ Vector((p.x, p.y, -t / 2)) for p in v] + [M @ Vector((p.x, p.y, t / 2)) for p in v]
    F = [tuple(reversed(q)) for q in tri] + [tuple(i + n for i in q) for q in tri]
    cnt = {}
    for q in tri:
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            cnt[(a, b)] = 1
    for a, b in cnt:
        if (b, a) not in cnt:
            F.append((a, b, b + n, a + n))
    ob = obj(name, V, F, mat, 25)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=R(1), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def wall(mat, a, b, H, t=.5, openings=(), z0=-.4, seed=0, step=.28):
    """Wall from a to b (plan). H(x,y) gives surviving height. openings: (u0,u1,v0,v1,arch)."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    L = (b - a).length
    d = (b - a) / L
    M = Matrix(((d.x, 0, d.y, a.x), (d.y, 0, -d.x, a.y), (0, 1, 0, 0), (0, 0, 0, 1)))
    n = max(2, int(L / step))
    us = [L * i / n for i in range(n + 1)]
    pr = []
    for i, u in enumerate(us):
        p = a + d * u
        h = H(p.x, p.y)
        full = h >= H.full - 1e-3
        if not full:
            h += nn(u * 1.3, seed * 9.1) * .8 + nn(u * 4.1, seed * 3.7) * .45
            h = round(h / .17) * .17
        pr.append(max(.15, min(h, H.full)))
    holes = []
    for u0, u1, v0, v1, arch in openings:
        k = [i for i, u in enumerate(us) if u0 - step <= u <= u1 + step]
        if not k:
            continue
        m = min(pr[i] for i in k)
        if m < v1 + .45:
            for i in k:
                if u0 - .02 <= us[i] <= u1 + .02:
                    pr[i] = min(pr[i], max(v0, .15))
        else:
            r = [(u0, v0), (u1, v0), (u1, v1)]
            if arch:
                c, w = (u0 + u1) / 2, (u1 - u0) / 2
                r += [(c + w * math.cos(q), v1 + w * .35 * math.sin(q)) for q in np.linspace(.3, math.pi - .3, 6)]
            r.append((u0, v1))
            rnd = nn(u0 * 3.3, v0 * 2.1, seed) if v0 > .5 else -1
            if rnd > .28:  # shell-damaged opening
                c, cv = (u0 + u1) / 2, (v0 + v1) / 2
                r = [(c + (u1 - u0) * (.62 + .22 * nn(q * 2.2, u0, 3)) * math.cos(q) * 1.15, cv + (v1 - v0) * (.60 + .2 * nn(q * 2.7, u0, 5)) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            holes.append(r)
    # stepped, brick-like top
    top = []
    for i in range(len(us)):
        top.append((us[i], pr[i]))
        if i < len(us) - 1 and abs(pr[i + 1] - pr[i]) > .05:
            top.append((us[i] + (us[i + 1] - us[i]) * .5, pr[i]))
            top.append((us[i] + (us[i + 1] - us[i]) * .5 + .004, pr[i + 1]))
    out = [(0, z0), (L, z0)] + top[::-1]
    cl = [out[0]]
    for p in out[1:]:
        if (abs(p[0] - cl[-1][0]) + abs(p[1] - cl[-1][1])) > 1e-3:
            cl.append(p)
    return plate(mat, cl, holes, t, M), pr, holes, M


def slab(mat, x0, y0, x1, y1, z, H, t=.24, c=.7, seed=0):
    nx, ny = max(2, int((x1 - x0) / c)), max(2, int((y1 - y0) / c))
    keep = lambda i, j: 0 <= i < nx and 0 <= j < ny and H(x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny) + nn(i * .7, j * .7, seed) * .9 > z + .4
    V, F, ix = [], [], {}

    def vid(i, j, k):
        if (i, j, k) not in ix:
            e = 0 if i in (0, nx) or j in (0, ny) else .30
            ix[(i, j, k)] = len(V)
            dx, dy = nn(i * 2.3, j * 1.7, seed + 9) * c * e * 2, nn(i * 1.9, j * 2.9, seed + 4) * c * e * 2
            V.append((x0 + i * (x1 - x0) / nx + dx, y0 + j * (y1 - y0) / ny + dy, z - k * t - .12 * abs(dx + dy)))
        return ix[(i, j, k)]
    for i in range(nx):
        for j in range(ny):
            if keep(i, j):
                F.append((vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0)))
                F.append((vid(i, j, 1), vid(i, j + 1, 1), vid(i + 1, j + 1, 1), vid(i + 1, j, 1)))
                for (di, dj), (p, q) in {(0, -1): ((i, j), (i + 1, j)), (1, 0): ((i + 1, j), (i + 1, j + 1)), (0, 1): ((i + 1, j + 1), (i, j + 1)), (-1, 0): ((i, j + 1), (i, j))}.items():
                    if not keep(i + di, j + dj):
                        F.append((vid(*p, 0), vid(*p, 1), vid(*q, 1), vid(*q, 0)))
    return obj('slab', V, F, mat, 25) if F else None


def bricks(mat, n, fn, seed=0, size=(.27, .13, .09), scale=(.6, 1.3), extra=None):
    """Loose rubble pieces as one mesh. fn(rng)->(x,y,z)."""
    rng = np.random.RandomState(seed)
    bm = bmesh.new()
    for _ in range(n):
        s = rng.uniform(*scale)
        k = np.array(size) * s * rng.uniform(.6, 1.2, 3)
        M = Matrix.Translation(fn(rng)) @ rotm(tuple(rng.uniform(-40, 40, 2)) + (rng.uniform(0, 360),)) @ Matrix.Diagonal((*k, 1))
        r = bmesh.ops.create_cube(bm, size=1, matrix=M)
        for v in r['verts']:
            v.co += Vector(rng.normal(0, .012 * s, 3))
    me = bpy.data.meshes.new('bricks')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('bricks', me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def heap(mat, cx, cy, rx_, ry_, h, seed=0, n=24, chunks=60, bm_=None, beams=4, conc=8):
    """Rubble heap: noisy mound + loose bricks + slabs + charred beams."""
    def hz(x, y):
        q = ((x - cx) / rx_) ** 2 + ((y - cy) / ry_) ** 2
        q += nn(x * .5, y * .5, seed) * .35
        return h * max(0, 1 - q) ** .8 * (1 + .35 * nn(x * .8, y * .8, seed + 3)) - .10 + .10 * nn(x * 2.4, y * 2.4, seed)
    o = [grid(mat, n, n, lambda u, v: (cx + (u - .5) * 2.3 * rx_, cy + (v - .5) * 2.3 * ry_, hz(cx + (u - .5) * 2.3 * rx_, cy + (v - .5) * 2.3 * ry_)), smooth=50)]

    def at(rng):
        a, r = rng.uniform(0, 6.283), rng.uniform(0, 1.15) ** .7
        x, y = cx + rx_ * r * math.cos(a), cy + ry_ * r * math.sin(a)
        return (x, y, max(hz(x, y), 0) + .03)
    o.append(bricks(bm_ or brick(), chunks, at, seed))
    if conc:
        o.append(bricks(concrete((.36, .345, .32), 0, .3), conc, at, seed + 1, (.9, .7, .2), (.6, 1.5)))
    rng = np.random.RandomState(seed + 5)
    for _ in range(beams):
        p = Vector(at(rng))
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(.0, .55))).normalized() * rng.uniform(1.2, 2.6)
        o.append(xf(box(wood((.12, .085, .055), 2, .3, 1, .9), (.16, .2, d.length), bevel=.01), p + d * .3, d.to_track_quat('Z', 'Y').to_matrix()))
    return o


class Dmg:
    """Surviving height over the plan: full, minus shell bites."""

    def __init__(s, full, bites, seed=0, wob=1.5):
        s.full, s.b, s.seed, s.wob = full, bites, seed, wob

    def __call__(s, x, y):
        h = s.full * 1.15
        for bx, by, r, lo in s.b:
            d = math.hypot(x - bx, y - by) / r
            h = min(h, lo + (s.full * 1.25 - lo) * max(0, d - .25) ** 1.4)
        h += nn(x * .22, y * .22, s.seed) * s.wob
        return max(.2, min(h, s.full))


def house(W, Dp, floors, fh, bites, seed, plaster, bay=3.1, win=(1.25, 1.75), col=(.33, .13, .075), pcol=(.44, .40, .33), arch0=False, soot=.5, inner=(.33, .66), door=0, cornice=True, foot=True):
    m = brick(col, plaster, soot, pcol)
    full = floors * fh + .9
    H = Dmg(full, bites, seed)
    o = []
    trim = concrete(tuple(min(1, q * 1.05) for q in pcol), 0, soot)
    fr_ = wood((.10, .075, .05), 2, .3, 1, .9)
    x0, x1, y0, y1 = -W / 2, W / 2, -Dp / 2, Dp / 2
    for si, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
        L = math.dist(a, b)
        nb = max(1, int(L / bay))
        op = []
        for f in range(floors):
            for i in range(nb):
                c = (i + .5) * L / nb
                w, h = win
                if f == 0 and si == 0 and i == nb // 2 + door:
                    op.append((c - .75, c + .75, .05, 2.6, True))
                    continue
                v0 = .9 + f * fh
                op.append((c - w / 2, c + w / 2, v0 + (.15 if f == 0 else 0), v0 + h, arch0 and f == 0))
        ob, pr, holes, M = wall(m, a, b, H, .5, op, seed=seed + si)
        o.append(ob)
        n = len(pr) - 1
        hh = lambda u: pr[min(n, max(0, int(u / L * n)))]
        # sills, window frames, floor bands
        for u0, u1, v0, v1, _ in op:
            if hh(u0) > v0 and hh(u1) > v0 and v0 > .5:
                o.append(xf(box(trim, (u1 - u0 + .3, .09, .16), bevel=.01), (0, 0, 0)))
                o[-1].data.transform(M @ Matrix.Translation(((u0 + u1) / 2, v0 - .05, .29)) @ rotm((90, 0, 0)) @ Matrix.Diagonal((1, 1, 1, 1)))
            if min(hh(u0), hh(u1), hh((u0 + u1) / 2)) > v1 + .5 and nn(u0, v0, seed + 2) > -.12:
                for bx, by, sx, sy in (((u0 + u1) / 2, (v0 + v1) / 2, .06, v1 - v0), ((u0 + u1) / 2, v0 + (v1 - v0) * .62, u1 - u0, .06), (u0 + .04, (v0 + v1) / 2, .08, v1 - v0), (u1 - .04, (v0 + v1) / 2, .08, v1 - v0)):
                    if nn(bx * 3, by * 3, seed) > -.3:
                        q = box(fr_, (sx, sy, .06), bevel=0)
                        q.data.transform(M @ Matrix.Translation((bx, by, .05)))
                        o.append(q)
        for v, pz in [(.55, .12)] + ([(full - .2, .30), (full - .45, .16)] if cornice else []) + [(fh * 1 + .55, .07)]:
            run = None
            for i in range(n + 2):
                ok = i <= n and pr[i] > v + .12
                if ok and run is None:
                    run = i
                if not ok and run is not None:
                    if i - 1 - run > 2:
                        ua, ub = L * run / n, L * (i - 1) / n
                        q = box(trim, (ub - ua, .24 if v > 1 else 1.1, pz * 2), bevel=.015)
                        q.data.transform(M @ Matrix.Translation(((ua + ub) / 2, v if v > 1 else .15, .25)))
                        o.append(q)
                    run = None
        # pilasters
        for i in range(nb + 1):
            u = min(L - .2, max(.2, i * L / nb))
            h = min(hh(u), hh(max(0, u - .3)), hh(min(L, u + .3)))
            if h > 1.5:
                q = box(m, (.42, h + .1, .24), bevel=.01)
                q.data.transform(M @ Matrix.Translation((u, (h - .1) / 2 - .05, .25)))
                o.append(q)
    # inner walls, floors, beams
    mi = brick(col, .85, .65, tuple(q * .9 for q in pcol))
    for k in inner:
        x = x0 + W * k
        op = [(Dp * .5 - .5, Dp * .5 + .5, .1 + f * fh + .5, 2.5 + f * fh + .4, False) for f in range(floors)]
        o.append(wall(mi, (x, y0 + .3), (x, y1 - .3), H, .3, op, seed=seed + 11)[0])
    o.append(wall(mi, (x0 + .3, .3), (x1 - .3, .3), H, .3, [(W * q - .5, W * q + .5, .5 + f * fh, 2.7 + f * fh, False) for f in range(floors) for q in (.15, .45, .8)], seed=seed + 17)[0])
    ch = wood((.10, .075, .05), 1, .2, 1, .95)
    for f in range(1, floors + 1):
        z = f * fh + .5
        s_ = slab(concrete((.30, .28, .25), 0, .6), x0 + .25, y0 + .25, x1 - .25, y1 - .25, z, H, seed=seed + f)
        o.append(s_)
        rng = np.random.RandomState(seed + f)
        for i in range(int(W / 1.6)):
            x = x0 + .8 + i * 1.6
            ys = [y for y in np.arange(y0 + .3, y1 - .2, .4) if H(x, y) > z + .2]
            if ys and len(ys) < (Dp - .6) / .4 - 1:
                ext = rng.uniform(.2, 1.6)
                ya, yb = min(ys) - (ext if min(ys) > y0 + .5 else 0), max(ys) + (ext if max(ys) < y1 - .6 else 0)
                o.append(box(ch if f < floors else ch, (.16, yb - ya, .22), (x, (ya + yb) / 2, z - .34 - (.12 if f % 2 else 0)), (rng.uniform(-3, 3), 0, rng.uniform(-3, 3)), .008))
    # rubble inside and spilling out through the bites
    mr = earth((.20, .15, .12), 0, .8)
    for i, (bx, by, r, lo) in enumerate(bites):
        o += heap(mr, max(x0 - 1, min(x1 + 1, bx)), max(y0 - 1.0, min(y1 + 1.0, by)), r * .62, r * .5, 1.1 + .3 * floors, seed + i, 20, 110, brick(col, 0, .2), 5, 10)
    o += heap(mr, 0, 0, W * .5, Dp * .5, .9, seed + 20, 16, 60, brick(col, 0, .2), 5, 6)
    if foot:
        FOOT.append((x0 - .3, y0 - .3, x1 + .3, y1 + .3, full))
    return o


def house_a():
    return house(26, 13, 4, 3.3, [(13, -5, 8.5, 1.2), (2, 8, 5.5, 4.5)], 3, .55, col=(.32, .13, .08))


def house_b():
    return house(20, 11, 3, 3.4, [(-9, 3, 7.5, .8), (9, -7, 5, 2.4)], 8, .85, pcol=(.50, .42, .27), col=(.30, .13, .08), arch0=True)


def house_c():
    return house(15, 12, 3, 3.3, [(6, 5, 11, .3)], 14, .35, soot=.7, inner=(.45,))


def house_d():
    """Burnt wooden house: only the brick stove and charred logs are left."""
    m = brick((.36, .15, .09), .35, .7, (.5, .47, .42))
    ch = wood((.07, .055, .042), 0, .2, 1, 1.)
    chy = wood((.07, .055, .042), 1, .2, 1, 1.)
    o = [box(m, (1.7, 2.1, 1.7), (0, .4, .85), bevel=.03), box(m, (1.2, 1.2, 1.4), (0, .7, 2.2), bevel=.02), box(m, (.75, .75, 3.4), (.1, .8, 4.2), (0, .8, 0), .02), box(m, (.9, .9, .25), (.12, .8, 5.7), bevel=.02), box(steel((.02, .02, .02), .3), (.6, .05, .5), (0, -.66, .9), bevel=.01)]
    rng = np.random.RandomState(4)
    for i in range(3):
        for sx in (-1, 1):
            if rng.uniform() < .85 - i * .25:
                o.append(cyl(chy, .13, 6.5 * rng.uniform(.5, 1), (sx * 3.6, rng.uniform(-1, 1), .12 + i * .23), 'y', 9))
            if rng.uniform() < .85 - i * .25:
                o.append(cyl(ch, .13, 7.6 * rng.uniform(.4, 1), (rng.uniform(-1.2, 1.2), sx * 3.2, .12 + i * .23), 'x', 9))
    for i in range(9):
        a = rng.uniform(0, 360)
        o.append(box(chy, (.16, rng.uniform(1.5, 4), .16), (rng.uniform(-3, 3), rng.uniform(-2.8, 2.8), rng.uniform(.15, .5)), (rng.uniform(-18, 18), 0, a), .01))
    o += heap(earth((.07, .06, .052), 0, .4), 0, 0, 4.4, 3.8, .35, 5, 22, 60, brick((.36, .15, .09)), 5, 0)
    FOOT.append((-1.4, -1.0, 1.4, 1.8, 5.5))
    return o


def factory():
    """Tractor works hall: open to troops, roof trusses bent and half gone."""
    W, Dp, h = 42, 18, 8.5
    m = brick((.30, .115, .07), .0, .65)
    o = []
    H = Dmg(h, [(21, 9, 9, 1.0), (-6, -10, 5.5, .8), (-22, 4, 5, .5)], 5, 1.2)
    G_ = Dmg(h + 2.5, [(21, 9, 9, 1.0), (-22, 4, 5, .5)], 5, 1.)
    x0, x1, y0, y1 = -W / 2, W / 2, -Dp / 2, Dp / 2
    nb = 9
    for yy, sg in ((y0, 0), (y1, 1)):
        op = []
        for i in range(nb):
            c = (i + .5) * W / nb
            if i in ((2, 6) if sg == 0 else (1, 5)):
                op.append((c - 2.0, c + 2.0, .0, 4.6, False))
            else:
                op.append((c - 1.5, c + 1.5, 1.7, 5.9, True))
        a, b = ((x0, yy), (x1, yy)) if sg == 0 else ((x1, yy), (x0, yy))
        ob, pr, holes, M = wall(m, a, b, H, .55, op, seed=21 + sg)
        o.append(ob)
        n = len(pr) - 1
        for i in range(nb + 1):
            u = min(W - .3, max(.3, i * W / nb))
            hh = min(pr[max(0, int(u / W * n) - 1)], pr[min(n, int(u / W * n) + 1)])
            q = box(m, (.7, hh + .3, .4), bevel=.015)
            q.data.transform(M @ Matrix.Translation((u, hh / 2 - .1, .25)))
            o.append(q)
        st = steel((.10, .07, .05), .8)
        for u0, u1, v0, v1, arch in op:
            if arch and min(pr[max(0, int(u0 / W * n))], pr[min(n, int(u1 / W * n))]) > v1 + .6:
                for k in range(1, 5):
                    if nn(u0, k * 2.3) > -.35:
                        q = box(st, (.05, v1 - v0, .05), bevel=0)
                        q.data.transform(M @ Matrix.Translation((u0 + (u1 - u0) * k / 5, (v0 + v1) / 2, 0)))
                        o.append(q)
                for k in range(1, 6):
                    if nn(u0 + 4, k * 1.9) > -.3:
                        q = box(st, (u1 - u0, .05, .05), bevel=0)
                        q.data.transform(M @ Matrix.Translation(((u0 + u1) / 2, v0 + (v1 - v0) * k / 6, 0)))
                        o.append(q)
        # footprint: solid pieces between gates
        segs, last = [], 0
        for u0, u1, v0, v1, _ in sorted(op):
            if v0 < .1:
                segs.append((last, u0))
                last = u1
        segs.append((last, W))
        for s0, s1 in segs:
            xa, xb = (x0 + s0, x0 + s1) if sg == 0 else (x1 - s1, x1 - s0)
            FOOT.append((xa, yy - .5, xb, yy + .5, h))
    for xx, sg in ((x0, 1), (x1, 0)):
        a, b = ((xx, y1), (xx, y0)) if sg else ((xx, y0), (xx, y1))
        ob, *_ = wall(m, a, b, G_, .55, [(Dp / 2 - 2.6, Dp / 2 + 2.6, 0, 5.2, False), (2, 4, 2, 5.5, True), (Dp - 4, Dp - 2, 2, 5.5, True)], seed=31 + sg)
        o.append(ob)
        FOOT.extend([(xx - .5, y0, xx + .5, -2.6, h), (xx - .5, 2.6, xx + .5, y1, h)])
    st = steel((.13, .075, .05), .95)
    rng = np.random.RandomState(7)
    for i in range(1, nb):
        x = x0 + i * W / nb
        gone = H(x, y1) < h - 1.2
        for yy in (y0 + .8, y1 - .8, 0):
            if not (gone and yy > 0) and not (yy == 0 and i % 2):
                o += [box(st, (.08, .3, h), (x, yy, h / 2), bevel=0), box(st, (.28, .06, h), (x, yy - .13, h / 2), bevel=0), box(st, (.28, .06, h), (x, yy + .13, h / 2), bevel=0)]
                if yy == 0:
                    FOOT.append((x - .3, -.3, x + .3, .3, h))
        tilt = rng.uniform(-3, 3)
        q = []
        ys = np.linspace(y0 + .5, y1 - .5 if not gone else 1.5, 9 if not gone else 6)
        topz = lambda y: h + 2.4 * (1 - abs(y) / (Dp / 2))
        drop = (lambda y: 0) if not gone else (lambda y: -.35 * max(0, y + 2) ** 1.6 * .5)
        for ya, yb in zip(ys[:-1], ys[1:]):
            q.append(rod(st, (x, ya, h + drop(ya)), (x, yb, h + drop(yb)), .06, 6))
            q.append(rod(st, (x, ya, topz(ya) + drop(ya)), (x, yb, topz(yb) + drop(yb)), .06, 6))
            q.append(rod(st, (x, ya, h + drop(ya)), (x, yb, topz(yb) + drop(yb)), .035, 5))
            q.append(rod(st, (x, yb, h + drop(yb)), (x, yb, topz(yb) + drop(yb)), .035, 5))
        o += q
    # purlins and surviving corrugated roofing
    rf = steel((.14, .10, .08), .9)
    for i in range(nb):
        xa, xb = x0 + i * W / nb, x0 + (i + 1) * W / nb
        for j, y in enumerate(np.linspace(y0 + .5, y1 - .5, 9)):
            if H(xa, y) > h - .3 and H(xb, y) > h - .3 and rng.uniform() < .8:
                o.append(rod(st, (xa, y, h + 2.45 * (1 - abs(y) / (Dp / 2))), (xb, y, h + 2.45 * (1 - abs(y) / (Dp / 2))), .05, 5))
            if j < 8 and H((xa + xb) / 2, y) > h - .2 and rng.uniform() < .36:
                y2 = y0 + .5 + (j + 1) * (Dp - 1) / 8
                za, zb = h + 2.55 * (1 - abs(y) / (Dp / 2)), h + 2.55 * (1 - abs(y2) / (Dp / 2))
                o.append(grid(rf, 25, 2, lambda u, v: (xa + (xb - xa) * (.03 + .94 * u), y + (y2 - y) * v, za + (zb - za) * v + .05 * math.sin(u * 75) - .25 * u * v * (i % 2)), thick=.02, smooth=80))
    # machines, crane
    for k, x in enumerate((-15, -9.5, 8, 13.5)):
        gm = paint((.10, .13, .10), .8, .6, .3, rust=.9)
        yb = -3.6 if k % 2 else 4.2
        o += [box(gm, (2.6, 1.0, 1.0), (x, yb, .5), bevel=.05, seg=2), box(gm, (.9, .9, 1.1), (x - .8, yb, 1.5), bevel=.08, seg=2), cyl(gm, .28, .5, (x + .2, yb, 1.35), 'x', 16), box(gm, (.5, .7, .4), (x + .9, yb, 1.2), bevel=.04)]
        FOOT.append((x - 1.4, yb - .6, x + 1.4, yb + .6, 1.5))
    mr = earth((.17, .13, .11), 0, .8)
    o += heap(mr, 17.5, 8, 5.5, 4, 1.9, 1, 22, 160, m, 8, 14) + heap(mr, -6, -9.5, 4, 3, 1.3, 2, 18, 110, m, 5, 8) + heap(mr, -20, 5, 3.5, 3.5, 1.3, 3, 18, 90, m, 4, 6)
    FOOT.append((14, 5, 21, 11, 1.5))
    return o


def chimney():
    m = brick((.32, .125, .075), 0, .5)
    rings = []
    N = 22
    for i in range(34):
        z = i * .8
        r = 1.55 - .70 * i / 33
        rings.append([(r * math.cos(a), r * math.sin(a), z - .4 + (max(0, i - 31) * .5 * nn(math.cos(a) * 2, math.sin(a) * 2, 4) if i > 30 else 0)) for a in np.linspace(0, 2 * np.pi, N, endpoint=False)])
    o = [loft(m, rings, caps=False, smooth=60)]
    o.append(loft(steel((.02, .02, .02), .1), [[(p[0] * .8, p[1] * .8, p[2]) for p in r] for r in rings[-6:]][::-1], caps=False))
    top = rings[-1]
    o.append(loft(m, [top, [(p[0] * .8, p[1] * .8, p[2]) for p in top]], caps=False))
    for z in (5, 10, 15, 20, 25):
        r = 1.56 - .70 * z / 26.4
        o.append(lathe(steel((.12, .08, .06), .9), [(r, z), (r + .03, z), (r + .03, z + .12), (r, z + .12)], n=22))
    o.append(box(m, (3.6, 3.6, 1.2), (0, 0, .4), bevel=.04))
    for i in range(60):
        z = 1.2 + i * .42
        r = 1.55 - .70 * z / 26.4
        o.append(tube(steel((.12, .08, .06), .9), [(-.2, -r, z), (-.2, -r - .16, z), (.2, -r - .16, z), (.2, -r, z)], .014, 4))
    FOOT.append((-1.9, -1.9, 1.9, 1.9, 26))
    return o


def rubble(seed, r, h, n):
    def f():
        FOOT.append((-r * .62, -r * .5, r * .62, r * .5, h))
        return heap(earth((.19, .145, .115), 0, .9), 0, 0, r, r * .8, h, seed, 26, n, brick(), 6, 12)
    return f


def fountain():
    """Round basin of the square fountain, chipped, statues gone."""
    c = concrete((.46, .44, .40), 0, .4)
    o = [lathe(c, [(3.0, -.3), (3.0, .10), (2.75, .12), (2.75, .62), (2.85, .66), (2.85, .76), (2.45, .76), (2.45, .15), (0, .12)], n=40)]
    o += [lathe(c, [(.9, .1), (.85, .5), (.55, .62), (.5, 1.1), (.75, 1.25), (.7, 1.35), (0, 1.4)], n=22)]
    for i in range(7):
        a = i * 2 * math.pi / 7 + .2
        p = Vector((1.75 * math.cos(a), 1.75 * math.sin(a), .1))
        hh = [1.0, .5, 1.05, .25, .9, .6, 1.0][i]
        o += [cyl(c, .13, hh, p + Vector((0, 0, hh / 2)), n=8, r2=.09), cyl(c, .24, .22, p + Vector((0, 0, .1)), n=10)]
        if hh > .8:
            o.append(roughen(lathe(c, [(0, -.12), (.10, -.06), (.12, 0), (.09, .09), (0, .13)], p + Vector((0, 0, hh + .38)), n=10), .02, 5, i))
            o.append(cyl(c, .12, .5, p + Vector((0, 0, hh + .1)), n=8, r2=.15))
    o += heap(earth((.19, .15, .12), 0, .8), 2.4, 1.6, 1.4, 1.1, .5, 3, 14, 50, None, 1, 4)
    FOOT.append((-2.7, -2.7, 2.7, 2.7, 1))
    return o


# ---------------------------------------------------------------- props
def hedgehog():
    s = steel((.14, .09, .065), .85, .3)
    o = []
    for d in ((1, 0, .8), (-.5, .87, .8), (-.5, -.87, .8)):
        d = Vector(d).normalized()
        q = d.to_track_quat('Z', 'Y').to_matrix()
        for x, y, w, h in ((0, 0, .015, .16), (0, .08, .12, .018), (0, -.08, .12, .018)):
            o.append(xf(box(s, (w, h, 1.9), (x, y, 0), bevel=0), (0, 0, .62), q))
    o += [box(s, (.3, .3, .02), (0, 0, .7), (20, 10, 30), 0), bolts(s, [(.1, .1, .73), (-.1, .1, .73), (.1, -.1, .73), (-.1, -.1, .73)], .02, .02)]
    FOOT.append((-.6, -.6, .6, .6, 1))
    return o


SB = lambda k=1.: cloth((.27 * k, .225 * k, .145 * k), .3, .55, .5)


def sandbag(p, yaw, seed=0, s=1.):
    rng = np.random.RandomState(seed)
    r = [(0, -.29), (.075, -.27), (.13, -.2), (.145, -.08), (.15, .05), (.14, .18), (.09, .27), (0, .29)]
    b = lathe(SB(float(rng.choice([.85, 1., 1.12]))), r, axis='x', n=10, smooth=80)
    xf(b, (0, 0, 0), (0, 0, 0), (s, s * 1.15, s * .62))
    roughen(b, .025, 5, seed)
    return xf(b, p, (rng.uniform(-4, 4), rng.uniform(-3, 3), yaw + rng.uniform(-6, 6)))


def bagwall(path, rows=4, seed=0, closed=False, thick=1):
    """Rows of sandbags along a polyline [(x,y)]."""
    P = np.array(list(path) + ([path[0]] if closed else []), float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    o = []
    k = seed * 100
    for r in range(rows):
        for t in range(thick):
            for u in np.arange(.27 + (.27 if r % 2 else 0), s[-1] - (.1 if not closed else -.1), .54):
                p = np.array([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])])
                q = np.array([np.interp(min(u + .1, s[-1]), s, P[:, 0]), np.interp(min(u + .1, s[-1]), s, P[:, 1])])
                p0 = np.array([np.interp(max(u - .1, 0), s, P[:, 0]), np.interp(max(u - .1, 0), s, P[:, 1])])
                d = q - p0
                d = d / np.linalg.norm(d)
                nrm = np.array([-d[1], d[0]])
                pp = p + nrm * (t - (thick - 1) / 2) * .32
                k += 1
                o.append(sandbag((pp[0], pp[1], .075 + r * .155), math.degrees(math.atan2(d[1], d[0])), k))
    return o


def sandbags():
    FOOT.append((-1.7, -.35, 1.7, .5, .7))
    return bagwall([(-1.7, .35), (-1.2, .0), (0, -.08), (1.2, .0), (1.7, .35)], 4, 1)


def crate(p, size=(.95, .5, .36), yaw=0, col=(.10, .115, .05), z=0):
    w = wood(col, 0, .2)
    x, y, h = size
    o = [box(w, (x, y, h), (0, 0, h / 2), bevel=.008)]
    for sx in (-1, 1):
        o.append(box(w, (.07, y + .03, h + .02), (sx * x * .36, 0, h / 2), bevel=.005))
    for k in (.33, .66):
        for s in (-1, 1):
            o.append(box(steel((.02, .018, .015), .1), (x, .004, .008), (0, s * (y / 2 + .001), h * k), bevel=0))
    o.append(tube(cloth((.25, .2, .12), .1, .2), [(x / 2 + .01, -.12, h * .55), (x / 2 + .05, 0, h * .45), (x / 2 + .01, .12, h * .55)], .012, 5))
    return [xf(q, p, (0, 0, yaw)) for q in o]


def barrel(p, col=(.08, .10, .05), lying=None):
    m = paint(col, .8, .6, .1, rust=.8)
    o = [lathe(m, [(0, .03), (.27, .03), (.27, 0), (.29, 0), (.29, .02), (.285, .28), (.302, .295), (.285, .31), (.285, .58), (.302, .595), (.285, .61), (.29, .86), (.29, .88), (.27, .88), (.27, .85), (0, .85)], n=20), cyl(m, .035, .03, (.17, 0, .865), n=8)]
    if lying is not None:
        o = [xf(q, (0, 0, .29), (90, 0, lying)) for q in o]
    return [xf(q, p) for q in o]


def crates():
    FOOT.append((-.9, -.7, 1., .8, .9))
    return crate((0, 0, 0)) + crate((.05, .02, .37), yaw=7) + crate((-.1, .62, 0), yaw=-4) + crate((.75, -.4, 0), (.6, .4, .3), 40, (.24, .17, .09))


def barrels():
    FOOT.append((-.7, -.6, .8, .6, .9))
    return barrel((0, 0, 0)) + barrel((-.6, .15, 0), (.11, .055, .03)) + barrel((.45, .5, 0), (.05, .055, .06), 25)


def wire():
    """Barbed wire entanglement, 4 m."""
    w, s = wood((.16, .12, .085), 2, .5), steel((.12, .09, .075), .7)
    o = []
    for i in range(4):
        for y in (-.55, .55):
            x = -1.8 + i * 1.2
            o.append(rod(w, (x, y, -.3), (x + .05 * nn(i, y), y, 1.05), .045, 7))
    rng = np.random.RandomState(2)
    for i in range(3):
        for y in (-.55, .55):
            for za, zb in ((.35, .95), (.95, .35), (.65, .62)):
                xa = -1.8 + i * 1.2
                o.append(tube(s, [(xa + 1.2 * t, y + rng.normal(0, .02), za + (zb - za) * t - .08 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 5)], .008, 3))
        o.append(tube(s, [(-1.8 + i * 1.2, -.55, .9), (-1.2 + i * 1.2, 0, .5), (-.6 + i * 1.2, .55, .9)], .008, 3))
    # concertina loops
    P = [(-2 + 4 * t / 90, .33 * math.cos(t * .9), .38 + .33 * math.sin(t * .9)) for t in range(91)]
    o.append(tube(s, P, .009, 3))
    FOOT.append((-2, -.6, 2, .6, .3))
    return o


def pole():
    w = wood((.18, .135, .09), 2, .5)
    o = [xf(cyl(w, .13, 8, (0, 0, 3.8), n=10, r2=.09), (0, 0, 0), (0, 5, 0)), xf(box(w, (1.7, .1, .12), (0, .1, 7.3), bevel=.01), (0, 0, 0), (0, 9, 0))]
    for x in (-.7, -.3, .3, .7):
        o.append(xf(lathe(concrete((.6, .6, .56), 0, .2), [(0, 0), (.04, 0), (.05, .05), (.03, .08), (.045, .12), (0, .14)], (x, .1, 7.38), n=8), (0, 0, 0), (0, 9, 0)))
    s = steel((.03, .03, .03), .3)
    o.append(tube(s, [(1.8, .1, 7.2), (2.4, .4, 4), (2.7, .8, 1.2), (3.4, 1.5, .05), (4.8, 1.9, .04)], .012, 4))
    FOOT.append((-.2, -.2, .2, .2, 5))
    return o


def lamp_post():
    s = paint((.05, .06, .05), .8, .4, .2, rust=.9)
    o = [lathe(s, [(.22, 0), (.22, .25), (.14, .35), (.11, 1.1), (.13, 1.15), (.08, 1.25), (.055, 4.0), (0, 4.0)], n=12)]
    o.append(tube(s, [(0, 0, 3.9), (.1, 0, 4.5), (.6, .05, 4.75), (1.0, .1, 4.4)], .035, 7))
    o.append(xf(lathe(s, [(0, .1), (.08, .08), (.24, -.05), (.22, -.06), (0, .02)], n=12), (1.02, .1, 4.32), (0, 25, 0)))
    FOOT.append((-.25, -.25, .25, .25, 4))
    return o


def tram():
    """Burnt-out tram car, a barricade in the street."""
    m = paint((.30, .055, .03), 1., .6, .6, rust=1.)
    cr = paint((.42, .36, .22), 1., .5, .3, rust=1.)
    L, W = 8.6, 2.1
    o = []
    for sy in (-1, 1):
        M = Matrix(((1, 0, 0, -L / 2), (0, 0, sy, sy * W / 2), (0, 1, 0, 0), (0, 0, 0, 1)))
        hl = [[(u, 1.55), (u + .85, 1.55), (u + .85, 2.45), (u, 2.45)] for u in np.arange(1.2, 7.2, 1.05)]
        o.append(plate(m, [(0, .6), (L, .6), (L, 1.48), (0, 1.48)], [], .06, M))
        o.append(plate(cr, [(0, 1.48), (L, 1.48), (L, 2.7), (0, 2.7)], [h for h in hl], .06, M))
        for z in (.75, 1.45, 2.68):
            o.append(box(cr, (L, .03, .05), (0, sy * (W / 2 + .035), z), bevel=.005))
    for sx in (-1, 1):
        M = Matrix(((0, 0, sx, sx * L / 2), (1, 0, 0, -W / 2), (0, 1, 0, 0), (0, 0, 0, 1)))
        o.append(plate(m, [(0, .6), (W, .6), (W, 2.7), (0, 2.7)], [[(.2, 1.5), (1.9, 1.5), (1.9, 2.4), (.2, 2.4)]], .06, M))
        o += lampish(m, (sx * (L / 2 + .06), 0, 1.15), sx)
    # sagging, burnt-through roof
    o.append(grid(steel((.11, .07, .05), 1.), 22, 9, lambda u, v: ((u - .5) * (L + .3), (v - .5) * (W + .15), 2.72 + .28 * math.cos((v - .5) * math.pi) - .55 * math.exp(-((u - .62) * 7) ** 2) * math.cos((v - .5) * math.pi) + .04 * nn(u * 9, v * 5)), thick=.03))
    o.append(box(steel((.05, .045, .04), .8), (L, W - .1, .12), (0, 0, .62), bevel=0))
    s = steel((.10, .08, .07), .9)
    for x in (-1.4, 1.4):
        for y in (-.75, .75):
            o += [cyl(s, .38, .1, (x, y, .38), 'y', 18, bevel=.01)]
        o.append(box(s, (.2, 1.5, .2), (x, 0, .4), bevel=0))
    for x in np.arange(-3, 3.2, 1.05):
        for y in (-.6, .6):
            o.append(box(s, (.45, .5, .04), (x, y, 1.05), (nn(x, y) * 20, 5, 0), .005))
    o.append(rod(s, (.5, 0, 2.95), (2.6, .3, 3.9), .03, 6))
    FOOT.append((-4.4, -1.15, 4.4, 1.15, 2.7))
    return [xf(q, (0, 0, -.05), (3.5, 0, 0)) for q in o]


def lampish(m, p, sx):
    return [xf(lathe(steel((.4, .4, .37), .3, .3, .2), [(0, .02), (.13, .02), (.16, 0), (.16, -.05)], n=14), p, (0, 90 * sx, 0))]


def truck():
    """Wrecked GAZ-type truck."""
    m = paint((.09, .105, .05), 1., .7, .5, rust=1.)
    w = wood((.12, .09, .055), 1, .3, 1, .8)
    s = steel((.07, .055, .045), .9)
    o = [box(s, (.12, 5.2, .16), (sx * .4, 0, .62), bevel=.01) for sx in (-1, 1)]
    o += [box(w, (2.0, 2.9, .06), (0, -1.15, .95), bevel=0)]
    for z in (1.12, 1.32, 1.52):
        o += [box(w, (.04, 2.9, .16), (-1.0, -1.15, z), bevel=.005), box(w, (2.0, .04, .16), (0, -2.58, z), bevel=.005)]
        if z < 1.4:
            o.append(box(w, (.04, 1.6, .16), (1.0, -.5, z), (0, 8, 3), .005))
    # cab + bonnet
    for sy, op in ((1.35, [(.25, 1.45), (1.35, 1.45), (1.35, 1.95), (.25, 1.95)]), (.32, [(.4, 1.5), (1.2, 1.5), (1.2, 1.85), (.4, 1.85)])):
        o.append(plate(m, [(0, .75), (1.6, .75), (1.6, 2.1), (0, 2.1)], [op], .04, Matrix(((1, 0, 0, -.8), (0, 0, 1, sy), (0, 1, 0, 0), (0, 0, 0, 1)))))
    for sx in (-1, 1):
        o.append(plate(m, [(.32, .75), (1.35, .75), (1.35, 2.1), (.32, 2.1)], [[(.5, 1.45), (1.2, 1.45), (1.2, 1.95), (.5, 1.95)]], .04, Matrix(((0, 0, 1, sx * .8), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))))
        o.append(grid(m, 3, 10, lambda u, v: (sx * (.62 + .36 * u), 2.0 + .62 * math.cos(math.pi * v), .62 + .45 * math.sin(math.pi * v)), thick=.03))
        for y in (2.0, -1.55):
            if (sx, y) != (1, 2.0):
                o += [lathe(rubber(), [(.24, -.1), (.36, -.11), (.42, -.07), (.42, .07), (.36, .11), (.24, .1)], (sx * .82, y, .42), 'x', 20), cyl(m, .25, .06, (sx * .85, y, .42), 'x', 14)]
            else:
                o.append(cyl(s, .16, .12, (sx * .8, y, .35), 'x', 12))
        o.append(xf(lathe(s, [(0, .0), (.12, .02), (.13, .08), (0, .16)], n=12), (sx * .5, 2.62, 1.1), (90, 0, 0)))
    o.append(hull(m, [(sx * x, y, z) for sx in (-1, 1) for x, y, z in [(.42, 1.36, 1.45), (.36, 2.5, 1.30), (.42, 1.36, .75), (.36, 2.5, .72)]], .05, 2))
    o.append(box(s, (.6, .04, .6), (0, 2.52, 1.0), bevel=.02))
    o.append(box(m, (1.65, 1.15, .05), (0, .83, 2.12), bevel=.02))
    o.append(box(s, (1.7, .08, .14), (0, 2.75, .55), bevel=.02))
    FOOT.append((-1.05, -2.7, 1.05, 2.8, 2))
    return [xf(q, (0, 0, -.06), (0, -3, 0)) for q in o]


# ---------------------------------------------------------------- trees
def limb(rng, p, d, L, r, depth, out, tips, up=.1, split=3, bend=.25):
    n = 5
    pts, rr = [Vector(p)], [r]
    d = Vector(d).normalized()
    for i in range(n):
        d = (d + Vector(rng.normal(0, bend, 3)) * .5 + Vector((0, 0, up))).normalized()
        pts.append(pts[-1] + d * L / n)
        rr.append(r * (1 - .62 * (i + 1) / n))
    out.append((pts, rr, max(4, 9 - (3 - depth) * 2)))
    if depth == 0:
        tips.append((pts[-1], d))
        tips.append((pts[3], d))
        return
    for i in range(split):
        k = rng.randint(2, n + 1)
        a = rng.uniform(0, 2 * math.pi)
        side = d.orthogonal().normalized()
        side.rotate(Matrix.Rotation(a, 3, d))
        limb(rng, pts[k], d * .7 + side * rng.uniform(.6, 1.1), L * rng.uniform(.5, .72), rr[k] * .75, depth - 1, out, tips, up, split, bend)


def leaf_tex():
    """Autumn birch spray, drawn procedurally with alpha."""
    from PIL import Image, ImageDraw, ImageFilter
    p = f'{ROOT}/build/bake/birch_leaf.png'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    S = 1024
    im = Image.new('RGBA', (S, S), (96, 84, 34, 0))
    dr = ImageDraw.Draw(im)
    rng = np.random.RandomState(1)

    def twig(x, y, a, L, w):
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        dr.line((x, y, x2, y2), fill=(58, 42, 30, 255), width=w)
        for i in range(int(L / 24)):
            t = (i + rng.uniform()) * 24 / L
            q = a + rng.choice([-1, 1]) * rng.uniform(.5, 1.3)
            px, py = x + (x2 - x) * t, y + (y2 - y) * t
            s = rng.uniform(30, 52)
            c = [(150, 118, 34), (171, 134, 40), (120, 108, 42), (98, 98, 40), (140, 88, 30)][rng.randint(5)]
            pts = []
            for u in np.linspace(0, 2 * math.pi, 14):
                rr = s * .5
                lx, ly = rr * (1 + math.cos(u)) + 5, rr * .66 * math.sin(u) * (1.15 - .45 * (1 + math.cos(u)) / 2) + rng.uniform(-1.5, 1.5)
                pts.append((px + lx * math.cos(q) - ly * math.sin(q), py + lx * math.sin(q) + ly * math.cos(q)))
            k = rng.uniform(.7, 1.15)
            dr.polygon(pts, fill=tuple(int(min(255, v * k)) for v in c) + (255,))
            dr.line((px, py, px + s * math.cos(q), py + s * math.sin(q)), fill=(90, 70, 30, 255), width=2)
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * .22
        twig(S / 2 + (i - 4) * 14, S * .98, a, S * rng.uniform(.6, .9), 6)
        for k in range(3):
            t = rng.uniform(.3, .8)
            twig(S / 2 + (i - 4) * 14 + math.cos(a) * S * .75 * t, S * .98 + math.sin(a) * S * .75 * t, a + rng.uniform(-.8, .8), S * .25, 3)
    im.save(p)
    return p


def leaf_mat():
    m = bpy.data.materials.new('leaves')
    m.use_nodes = True
    t = m.node_tree
    n = t.nodes.new('ShaderNodeTexImage')
    n.image = bpy.data.images.load(leaf_tex())
    b = t.nodes['Principled BSDF']
    t.links.new(n.outputs[0], b.inputs['Base Color'])
    t.links.new(n.outputs[1], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .75
    m.surface_render_method = 'DITHERED'
    return m


def tree(kind, seed):
    rng = np.random.RandomState(seed)
    out, tips = [], []
    if kind == 'birch':
        mt, H_, r = birch(), rng.uniform(9.5, 12), .15
        pts, rr = [Vector((0, 0, -.4))], [r * 1.25]
        d = Vector((rng.normal(0, .06), rng.normal(0, .06), 1))
        for i in range(12):
            d = (d + Vector((rng.normal(0, .05), rng.normal(0, .05), .1))).normalized()
            pts.append(pts[-1] + d * H_ / 12)
            rr.append(r * (1 - .9 * (i + 1) / 12) + .01)
        out.append((pts, rr, 10))
        for i in range(4, 12):
            for _ in range(3):
                a = rng.uniform(0, 6.28)
                limb(rng, pts[i], (math.cos(a), math.sin(a), .75), H_ * .24 * (1.15 - i / 16), rr[i] * .5, 1, out, tips, -.06, 2, .22)
    else:
        mt, H_, r = wood((.06, .05, .042), 2, .25, 1, 1.), rng.uniform(4.5, 6.5), .24
        pts, rr = [Vector((0, 0, -.4))], [r * 1.35]
        d = Vector((rng.normal(0, .12), rng.normal(0, .12), 1))
        for i in range(8):
            d = (d + Vector((rng.normal(0, .1), rng.normal(0, .1), .1))).normalized()
            pts.append(pts[-1] + d * H_ / 8)
            rr.append(r * (1 - .55 * (i + 1) / 8))
        out.append((pts, rr, 10))
        for i in range(3, 8):
            for _ in range(2):
                a = rng.uniform(0, 6.28)
                limb(rng, pts[i], (math.cos(a), math.sin(a), .7), H_ * rng.uniform(.18, .34), rr[i] * .55, 1, out, [], .02, 2, .35)
        for i in range(7):  # splintered top
            a = i * .9
            out.append(([pts[-1] - Vector((0, 0, .1)), pts[-1] + Vector((.1 * math.cos(a), .1 * math.sin(a), rng.uniform(.2, .7)))], [.06, .004], 4))
    o = [tube(mt, p, r_, n) for p, r_, n in out]
    FOOT.append((-.2, -.2, .2, .2, .3))
    lv = None
    if tips:
        V, F, UV, N = [], [], [], []
        c = Vector((0, 0, H_ * .62))
        for p, d in tips:
            for _ in range(3):
                if rng.uniform() < .30:
                    continue
                s = rng.uniform(.9, 1.5)
                h_ = Vector((rng.normal(), rng.normal(), rng.uniform(-.9, .3))).normalized()
                w = h_.orthogonal().normalized()
                w.rotate(Matrix.Rotation(rng.uniform(0, 3.14), 3, h_))
                b = len(V)
                V += [p - w * s / 2, p + w * s / 2, p + w * s / 2 + h_ * s, p - w * s / 2 + h_ * s]
                F.append((b, b + 1, b + 2, b + 3))
                UV += [(0, 0), (1, 0), (1, 1), (0, 1)]
                q = (p - c).normalized()
                N += [q] * 4
        lv = obj('Leaves', V, F, leaf_mat(), 180, UV)
        lv.data.uv_layers[0].name = 'UVMap'
        lv.data.normals_split_custom_set([tuple(q) for q in N])
    return o, lv


ALL = dict(house_a=(house_a, 2048), house_b=(house_b, 2048), house_c=(house_c, 2048), house_d=(house_d, 1024), factory=(factory, 2048), chimney=(chimney, 1024), rubble_a=(rubble(1, 4.5, 1.6, 170), 1024),
           rubble_b=(rubble(6, 3.0, 1.0, 110), 512), fountain=(fountain, 1024), hedgehog=(hedgehog, 512), sandbags=(sandbags, 512), crates=(crates, 512), barrels=(barrels, 512), wire=(wire, 256), pole=(pole, 256), lamp_post=(lamp_post, 256), tram=(tram, 1024), truck=(truck, 1024))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')] or list(ALL) + ['birch_1', 'birch_2', 'birch_3', 'snag_1', 'snag_2']
    for k in a:
        reset()
        FOOT.clear()
        lv = None
        if k in ALL:
            fn, res = ALL[k]
            obs = fn()
        else:
            kind, sd = k.split('_')
            obs, lv = tree(kind, int(sd) * 7)
            res = 512
        o = finish({k: obs}, k, res, 4 if res > 1024 else 10, angle=60)[k]
        objs = [o]
        if lv:
            objs.append(lv)
        export(f'{ROOT}/assets/models/env/{k}.glb', objs)
        # Godot local space: x, z=-y
        json.dump([[round(x0, 2), round(-y1, 2), round(x1, 2), round(-y0, 2), h] for x0, y0, x1, y1, h in FOOT], open(f'{ROOT}/assets/models/env/{k}.json', 'w'))
        if '--shot' in sys.argv:
            from preview import shot
            obj('g', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], earth())
            b = max(max(o.dimensions), 2)
            shot(f'{ROOT}/build/{k}.png', (0, 0, o.dimensions.z * .35), b * 1.75, 35, 28, (1100, 700), 38, 16, 3.5)


if __name__ == '__main__':
    main()
