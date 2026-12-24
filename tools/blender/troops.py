"""Second set of soldiers: the US army and roles 04, 06-10 of the USSR and Germany. Built with soldiers.Man.

python3 soldiers.py usa_inf_01 [--raw] [--shot]
"""
from soldiers import *
from soldiers import Man, W0, warp

M41 = (.27, .225, .135)      # sand field jacket
WOOL = (.125, .105, .060)    # brown wool trousers
M42 = (.235, .20, .115)
M43 = (.115, .118, .062)     # dark olive
WEB = (.235, .21, .125)
ODH = (.070, .078, .036)     # helmet olive
RUSSET = (.10, .048, .022)
NAVY = (.030, .038, .052)
PBLACK = (.020, .020, .021)
WHITE = (.62, .60, .55)
web = lambda: cloth(WEB, .2, .4)
bk = lambda: leather((.030, .024, .02))
br_ = lambda: leather((.12, .07, .04))
HC = J0['head____head'] + np.array([0, .006, .115])


def redcross(p, n, r=.045, disc=True, white=True, sq=False):
    """Red cross on white, lying on a surface with normal n."""
    q = Vector(n).normalized().to_track_quat('Z', 'Y').to_matrix()
    o = []
    wm, rm = cloth(WHITE, .1, .25), cloth((.42, .012, .010), .1, .2)
    if white:
        o.append(box(wm, (r * 2.3, r * 2.3, .003), bevel=0) if sq else cyl(wm, r * 1.25, .003, n=22))
    a = r * .30
    b = r * .86
    o.append(prism(rm, [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)], .003, (0, 0, .002), bevel=0))
    for x in o:
        xf(x, tuple(p), q)
    return o


def on_belt(s, obs, deg, dz=0., rot=0):
    p, n = s.at(deg)
    for o in obs:
        xf(o, tuple(p + [0, 0, dz]), (0, rot, deg - 90))
    s.parts += rigid(obs, at=p)


def armband(s, side='L', mat=None, cross=True):
    a, b = J0[f'upperarm01.{side}____head'], J0[f'lowerarm01.{side}____head']
    d = (b - a) / np.linalg.norm(b - a)
    V, F = s.cl
    F = [f for f in F if np.linalg.norm(V[f].mean(0) - (a + b) / 2) < .13 and V[f].mean(0)[0] * (1 if side == 'R' else -1) > .16]
    rings = [slice_ring(V, F, a + d * (.40 + k) * np.linalg.norm(b - a), d, (0, 1, 0), 22, .007) for k in (0, .16, .32)]
    s.parts += near([loft(mat or cloth(WHITE, .1, .3), rings, caps=False, smooth=70)])
    if cross:
        c = rings[1].mean(0)
        for sg in (0, 180):
            i = int(np.argmax(rings[1][:, 1] * (1 if sg else -1)))
            out = int(np.argmax((rings[1] - c)[:, 0] * (1 if side == 'R' else -1) + .4 * rings[1][:, 1]))
            p = rings[1][out if sg else i]
            n = p - c
            n -= d * (n @ d)
            s.parts += near(redcross(p + n / np.linalg.norm(n) * .002, n, .036, white=False))


def rolled(s, k=.30):
    """Sleeves rolled up over the forearm."""
    for o in s.parts:
        if o.name.startswith('cloth'):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            kill = []
            for S, sx in (('L', -1), ('R', 1)):
                a, b = J0[f'lowerarm01.{S}____head'], J0[f'wrist.{S}____head']
                L = np.linalg.norm(b - a)
                d = (b - a) / L
                for f in bm.faces:
                    c = np.array(f.calc_center_median()) - a
                    if c @ d > k * L and np.linalg.norm(c - d * (c @ d)) < .11 and c @ d < L * 1.3:
                        kill.append(f)
            bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES')
            bm.to_mesh(o.data)
            bm.free()
    m = cloth_mat([q * .9 for q in s.k['top']])
    for S in 'LR':
        a, b = J0[f'lowerarm01.{S}____head'], J0[f'wrist.{S}____head']
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        V, F = s.cl
        F = [f for f in F if np.linalg.norm(V[f].mean(0) - a - d * k * L) < .10]
        r0 = slice_ring(V, F, a + d * k * L, d, (0, 1, 0), 20, .004)
        c = r0.mean(0)
        g = lambda t, q: c + d * t + (r0 - c) * q
        s.parts += near([loft(m, [g(.012, .80), g(.016, 1.0), g(.010, 1.13), g(-.02, 1.16), g(-.05, 1.12), g(-.055, .98)], caps=False, smooth=70)])


def panel(s, mat, x, z0, z1, front=True, off=.028, curve=0.):
    """Cloth panel over the chest or the back."""
    rows = []
    for z in np.linspace(z0, z1, 11):
        r = slice_ring(*s.torso, (0, 0, z), (0, 0, 1), (0, 1, 0), 60, off)
        r = r[(r[:, 1] > r[:, 1].mean()) if front else (r[:, 1] < r[:, 1].mean())]
        r = r[np.argsort(r[:, 0])]
        rows.append((r[:, 0], r[:, 1]))

    def fn(u, v):
        i = min(9, int(v * 10))
        f = v * 10 - i
        X = (u - .5) * 2 * x * (1 - curve * v)
        y = np.interp(X, *rows[i]) * (1 - f) + np.interp(X, *rows[i + 1]) * f
        return (X, y, z0 + (z1 - z0) * v)
    s.parts += near([grid(mat, 13, 11, fn, thick=.004)], torso=True)
    return fn


def long_skirt(s, col, z1=.50, z0=1.02):
    r0 = slice_ring(*s.tr, (0, 0, .93), (0, 0, 1), (0, 1, 0), 48, .012)
    rw = slice_ring(*s.tr, (0, 0, z0), (0, 0, 1), (0, 1, 0), 48, .010)
    c = r0.mean(0)
    rings = [rw, r0]
    a = np.arange(48) / 48 * 2 * np.pi
    for i, z in enumerate(np.linspace(.86, z1, 7)):
        t = (i + 1) / 7
        q = c + (r0 - c) * (1.02 + .10 * t) * (1 + .035 * t * np.sin(a * 8 + 1) + .02 * t * np.sin(a * 5))[:, None]
        q[:, 2] = z
        rings.append(q)
    rings.append(rings[-1] * [.96, .96, 1] + [0, 0, .006])
    o = loft(cloth_mat(col, mud=.5), rings, caps=False, smooth=80)
    V = np.array([v.co for v in o.data.vertices])
    t = np.clip((.95 - V[:, 2]) / .35, 0, 1) * .85
    R_ = 1 / (1 + np.exp(-V[:, 0] * 22))
    W = np.zeros((len(V), len(BN)))
    W[:, BN.index('hips')] = 1 - t
    W[:, BN.index('thigh.R')] = t * R_
    W[:, BN.index('thigh.L')] = t * (1 - R_)
    add_weights(o, W)
    # take the trousers away under it
    for q in list(s.parts):
        if q.name.startswith('cloth') and max(v.co.z for v in q.data.vertices) < 1.2 and min(v.co.z for v in q.data.vertices) < .4:
            s.parts.remove(q)
            bpy.data.objects.remove(q)
    s.parts.append(o)


def stockings(s, col=(.20, .15, .10)):
    V, F = B0[:13380], mh.BA['faceVerts'].reshape(-1, 4)
    F = F[(F < 13380).all(1)]
    for S, sx in (('L', -1), ('R', 1)):
        Fl = F[(V[F][:, :, 0] * sx > .03).all(1) & (V[F][:, :, 2] < .75).all(1)]
        rings = [slice_ring(V, Fl, (sx * .11, 0, z), (0, 0, 1), (0, 1, 0), 16, .005) for z in np.linspace(.42, .59, 6)]
        s.parts += near([loft(cloth_mat(col, mud=.3), rings, caps=False, smooth=80)])


def hood(s, mat, up=True, big=1.0, drop=.0):
    """Hood around the head, open at the face; or lying on the back."""
    c = HC
    if up:
        rows = []
        for z, rx, ry, dy in ((.150, .030, .040, -.02), (.140, .075, .095, -.015), (.105, .110, .138, -.008), (.055, .127, .158, -.006), (.0, .130, .162, -.012), (-.06, .124, .150, -.018), (-.11, .112, .128, -.020), (-.16, .118, .120, -.018), (-.20, .150, .135, -.018), (-.235, .185, .150, -.02)):
            z, k = z * big + (.012 if big > 1 else 0), big
            op = 0 if z > .115 * big else 50 if z > -.13 else 30         # half angle of the face opening
            rows.append([(c[0] + rx * k * math.cos(a) * (1 + .02 * math.sin(a * 7 + z * 30)), c[1] + dy + ry * k * math.sin(a) * (1 + .02 * math.sin(a * 5 + z * 40)), c[2] + z - .010 * (math.sin(a) < 0)) for a in np.linspace(R(90 + op), R(450 - op), 30)])
        o = loft(mat, rows, closed=False, caps=False, smooth=80)
        solid(o, .008)
        W = np.zeros((len(o.data.vertices), len(BN)))
        z = np.array([v.co.z for v in o.data.vertices])
        t = np.clip((z - (c[2] - .20)) / .10, 0, 1)
        W[:, BN.index('head')] = t
        W[:, BN.index('chest')] = 1 - t
        add_weights(o, W)
        s.parts.append(o)
    else:
        rows = [[(rx * math.cos(a), -.085 + dy + ry * math.sin(a), z) for a in np.linspace(R(150), R(390), 16)] for z, rx, ry, dy in ((1.53, .095, .085, .03), (1.555, .125, .125, .01), (1.53, .135, .14, -.005), (1.48, .13, .125, -.01), (1.42, .10, .085, -.02), (1.38, .05, .05, -.03))]
        o = loft(mat, rows, closed=False, caps=False, smooth=80)
        solid(o, .008)
        s.parts += near([o], torso=True)


def scarf(s, mat, z=1.525):
    obs = []
    for i in range(3):
        P = [(.088 * math.cos(a) * (1 + .06 * math.sin(a * 3 + i)), .000 + .092 * math.sin(a), z + i * .018 + .022 * math.sin(a + 3.6)) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
        obs.append(tube(mat, P, [.017 + .003 * math.sin(k * 1.7 + i) for k in range(20)], 7, True))
    obs.append(hull(mat, [(sx * .03 + .02, .105 + dy, zz) for sx in (-1, 1) for dy, zz in ((0, 1.50), (.03, 1.49), (.055, 1.38), (.035, 1.36))], .008))
    s.parts += near(obs, torso=True)


def visor_cap(s, crown, band, piping=None):
    c = HC + [0, -.004, .012]
    m, b, v = cloth_mat(crown, mud=.15), cloth(band, .1, .2), leather((.012, .011, .010))
    A = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    ring = lambda z, rx, ry, f=0., w=0.: [(rx * math.cos(a), ry * math.sin(a), z + f * max(0, math.sin(a)) + w * math.sin(a * 5)) for a in A]
    o = [loft(b, [ring(-.018, .101, .124), ring(.030, .102, .125)], caps=False, smooth=70),
         loft(m, [ring(.028, .101, .124), ring(.050, .118, .142, .012), ring(.072, .134, .158, .028, .002), ring(.082, .130, .154, .030, .002), ring(.086, .110, .130, .026, .002), ring(.082, .05, .06, .012), ring(.080, .004, .004)], caps=False, smooth=60)]
    pm = cloth(piping or band, .05, .1)
    o += [tube(pm, ring(.072, .1355, .1595, .028, .002), .0028, 5, True), tube(pm, ring(.030, .1035, .1265), .002, 5, True)]
    o.append(grid(v, 15, 6, lambda u, w: ((.100 + .004 * w) * math.sin((u - .5) * 2.35), .123 * math.cos((u - .5) * 2.35) + .055 * w * math.cos((u - .5) * 3.0) ** .7, -.016 - .034 * w * math.cos((u - .5) * 2.6)), thick=.004))
    o.append(tube(v, [(.104 * math.sin(a), .127 * math.cos(a), -.004) for a in np.linspace(-1.35, 1.35, 13)], .0045, 5, flat=.6))
    for sx in (-1, 1):
        o.append(cyl(steel((.45, .36, .14), 0, 0, .3), .006, .006, (sx * .1015, .028, -.004), 'x', 10))
    for x in o:
        xf(x, tuple(c), (-3, 2, 0))
    s.parts += rigid(o, 'head')


def goggles(s, z=.05, y=.0, r=.030, w=.128):
    c = HC
    f, g, st = leather((.05, .035, .022)), steel((.03, .035, .035), 0, 0, .08), web()
    o = []
    for sx in (-1, 1):
        o += [lathe(f, [(r * .8, -.012), (r * 1.15, -.012), (r * 1.1, .014), (r * .85, .014)], (sx * .036, 0, 0), 'y', 18, scale=(1.1, 1, .85)), cyl(g, r * .92, .004, (sx * .036, .010, 0), 'y', 18)]
    o.append(box(f, (.03, .012, .014), bevel=.003))
    for x in o:
        xf(x, tuple(c + [0, .143 + y, z]), (22, 0, 0))
    a = np.linspace(R(118), R(422), 22)
    o.append(tube(st, [(c[0] + w * math.cos(t), c[1] + (.150 + y * .5) * math.sin(t), c[2] + z - .012 * math.sin(t) * -1 - .01) for t in a], .009, 5, flat=.35))
    s.parts += rigid(o, 'head')


def binocs(s, z=1.27, col=BLACKL):
    from arsenal import binoculars
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    y = V[(abs(V[:, 0]) < .05) & (abs(V[:, 2] - z) < .04), 1].max()
    o, _ = binoculars()
    for x in o:
        xf(x, (0, y + .035, z - .05), (90, 0, 0))
    s.parts += rigid(o, 'chest')
    for sx in (-1, 1):
        s.strap([(sx * .03, y, z), (sx * .055, .13, 1.40), (sx * .07, .05, 1.52), (sx * .05, -.05, 1.55)], .010, col, .016)


def side_bag(s, mat, deg, size, dz=-.14, strap=None, cross=False, other=None):
    s.pouch(mat, deg, size, dz, .016)
    if strap:
        sx = 1 if math.cos(R(deg)) > 0 else -1
        s.strap([(sx * .15, .05, 1.06), (sx * .06, .14, 1.28), (-sx * .06, .10, 1.46), (-sx * .09, .0, 1.53), (-sx * .05, -.12, 1.42), (sx * .06, -.13, 1.2), (sx * .15, -.04, 1.06)], .032, mat=strap if strap is not True else None)
    if cross:
        p, n = s.at(deg)
        s.parts += rigid(redcross(p + n * (size[1] * 1.12 + .004) + [0, 0, dz - .02], n, .048), at=p - n * .03)


def holster(s, deg, mat):
    p, n = s.at(deg)
    o = [hull(mat, [(x, y, z) for y in (.004, .04) for x, z in ((-.045, .03), (.045, .03), (-.045, -.05), (.03, -.13), (-.02, -.15))], .012, 2), box(mat, (.095, .05, .06), (0, .024, .02), bevel=.014, seg=2), cyl(steel((.4, .32, .13), 0), .006, .01, (0, .052, -.01), 'y', 8)]
    for x in o:
        xf(x, tuple(p + [0, 0, -.04]), (0, 0, deg - 90))
    s.parts += rigid(o, at=p)


def tooth_shells(m, tail, n, r, L, pos, rot):
    o = []
    for x, y, z in pos:
        o.append(xf(lathe(m, [(0, 0), (r * .4, 0), (r * .4, L * .28), (r, L * .45), (r, L * .7), (r * .45, L * .96), (0, L)], n=12), (x, y, z), rot))
        for a in (0, 90):
            o.append(xf(box(tail, (r * 1.7, .003, L * .16), bevel=0), (x, y, z + L * .10), (rot[0], rot[1], a)))
    return o


# ------------------------------------------------------------------ USSR
def ussr_inf_04():
    camo = [(.030, .028, .018), (.050, .060, .026)]
    k = dict(camo=camo, mud=.5, strength=1.3)
    col = (.20, .19, .085)
    s = Man(dict(top=col, topk=k))
    s.clothes(1, col, col, None).skirt(col, z1=.76, flare=.035, **k)
    s.shoes()
    s.legs('boot', BLACKL)
    s.hands('skin_young_caucasian_female.jpg')
    s.belt(1.03, off=.016)
    hood(s, cloth_mat(col, **k))
    side_bag(s, canvas(), 320, (.20, .075, .19), strap=canvas())
    s.pouch(br_(), 62, (.125, .045, .075))
    s.pouch(br_(), 118, (.125, .045, .075))
    # strips of cloth and grass on the shoulders
    rng = np.random.RandomState(4)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    V = V[V[:, 2] > 1.33]
    for i in range(36):
        p = V[rng.randint(len(V))]
        n = p - [0, 0, p[2]]
        n = n / np.linalg.norm(n) + [0, 0, .5]
        a = Vector(p + n * .012)
        d = Vector(n * .3 + rng.normal(0, .5, 3) + [0, 0, -.7]).normalized() * rng.uniform(.05, .10)
        s.parts += rigid([hull(cloth(tuple(np.array(((.13, .12, .045), (.06, .07, .03), (.2, .17, .08))[i % 3]))), [a + Vector((.012, 0, 0)), a - Vector((.012, 0, 0)), a + d + Vector((.004, .004, 0)), a + Vector((0, .006, .004))], 0)], at=p)
    return s


def ussr_inf_06():
    s = Man(dict(top=KHAKI))
    s.clothes(1, KHAKI, KHAKI2, None).skirt(KHAKI)
    s.shoes()
    s.legs('boot', BLACKL)
    rolled(s, .30)
    s.hands(gloves=None, up=.42)
    s.hands(gloves=(.10, .062, .035), up=.86)
    s.belt(1.02, off=.014)
    s.helmet('ssh40', HGREEN)
    # shell tray on the back
    w, st, sh = wood((.17, .16, .08), 0, .3), paint((.085, .10, .045), .6, .2, -9), paint((.07, .085, .04), .5, .1, -9)
    o = [box(w, (.30, .03, .42), (0, -.175, 1.27), bevel=.005)] + [box(st, (.32, .20, .02), (0, -.26, z), bevel=.004) for z in (1.08, 1.34)] + [box(w, (.018, .20, .40), (sx * .155, -.26, 1.27), bevel=.004) for sx in (-1, 1)]
    o += tooth_shells(sh, st, 6, .040, .33, [(x, y, 1.10) for x in (-.095, 0, .095) for y in (-.225, -.315)], (0, 0, 0))
    s.back(o)
    for sx in (-1, 1):
        s.strap([(sx * .10, .13, 1.10), (sx * .11, .14, 1.3), (sx * .10, .0, 1.53), (sx * .09, -.13, 1.40)], .036)
    s.pouch(br_(), 118, (.125, .045, .075))
    flask(s, 325, KHAKI2)
    s.pouch(canvas(), 215, (.20, .08, .20), -.12)
    return s


def ussr_inf_07():
    s = ussr_common(Man(dict(top=(.155, .13, .078), topk=dict(quilt=True))), tel=True, boots=True)
    # recoil pad on the right shoulder
    pad = cloth_mat((.10, .085, .05), quilt=True)
    fn = lambda u, v: (.075 + .115 * u, .155 - .19 * v ** 1.6 - .05 * (u - .35) ** 2 * 3, 1.33 + .225 * math.sin(v * 1.75) - .055 * u ** 2)
    s.parts += near([grid(pad, 8, 10, fn, thick=.022)], torso=True)
    s.strap([(.10, .15, 1.38), (.0, .15, 1.30), (-.14, .06, 1.20), (-.13, -.06, 1.2), (0, -.13, 1.3), (.10, -.12, 1.42)], .03)
    for d in (52, 128):
        s.pouch(canvas(), d, (.15, .075, .19), -.08)
    side_bag(s, canvas(), 335, (.26, .10, .22), strap=canvas())
    # RPG-40 anti-tank grenade
    g, st = paint((.075, .095, .04), .6, .2, -9), steel()
    p, n = s.at(205)
    s.parts += rigid([cyl(g, .044, .12, tuple(p + n * .05 + [0, 0, -.13]), n=16, bevel=.005), cyl(st, .016, .14, tuple(p + n * .05 + [0, 0, .0]), n=10), box(st, (.012, .012, .14), p + n * .072 + [0, 0, .0], bevel=.002)], at=p)
    entrench(s, 262)
    return s


def ussr_inf_08():
    s = Man(dict(top=KHAKI))
    s.clothes(1, KHAKI, KHAKI2, None)
    long_skirt(s, (.115, .100, .062))
    s.skirt(KHAKI, z1=.86, flare=.02) if False else None
    stockings(s)
    s.shoes()
    s.legs('boot', BLACKL, .45)
    s.hands('skin_young_caucasian_female.jpg')
    s.belt(1.03, off=.014)
    s.pilotka(KHAKI2)
    side_bag(s, canvas(), 350, (.27, .11, .22), -.13, strap=canvas(), cross=True)
    armband(s, 'L')
    s.pouch(canvas(), 205, (.15, .07, .15), -.08)
    flask(s, 235, KHAKI2)
    return s


def ussr_inf_09():
    s = Man(dict(top=(.165, .142, .082)))
    s.clothes(1, s.k['top'], (.060, .062, .066), None).skirt(s.k['top'])
    s.shoes()
    s.legs('boot', (.014, .012, .011))
    s.hands()
    s.belt(1.03, .055, (.14, .075, .038), off=.014)
    s.strap([(-.14, .06, 1.05), (-.03, .14, 1.27), (.085, .10, 1.46), (.10, 0, 1.53), (.05, -.12, 1.40), (-.08, -.13, 1.2), (-.14, -.06, 1.05)], .028, (.14, .075, .038))
    # shoulder boards
    for sx in (-1, 1):
        s.parts += near([hull(cloth(KHAKI2, .1, .1), [(sx * x, y, z) for y in (-.022, .022) for x, z in ((.085, 1.548), (.085, 1.538), (.185, 1.512), (.185, 1.502))], .003, 1)], torso=True)
    visor_cap(s, (.150, .128, .072), (.30, .025, .016), (.30, .025, .016))
    binocs(s)
    side_bag(s, leather((.15, .085, .045)), 185, (.22, .035, .28), -.17, strap=leather((.14, .075, .038)))
    holster(s, 25, leather((.13, .07, .036)))
    return s


def ussr_inf_10():
    camo = [(.018, .021, .027)]
    s = Man(dict(top=NAVY, topk=dict(mud=.35, camo=camo)))
    s.clothes(1, NAVY, NAVY, None)
    s.shoes()
    s.legs('boot', BLACKL)
    s.hands()
    s.belt(1.03, .05, (.11, .06, .03), off=.012)
    s.strap([(.14, .03, 1.05), (.06, .14, 1.25), (-.06, .12, 1.46), (-.09, 0, 1.53), (-.05, -.12, 1.4), (.08, -.13, 1.2), (.15, -.03, 1.05)], .026, (.11, .06, .03))
    holster(s, 160, leather((.10, .055, .03)))
    # ribbed helmet
    m = leather((.022, .020, .019))
    c = HC + [0, -.004, -.004]
    q = lambda a, t, k=1.: (.108 * k * math.sin(t) * math.cos(a), .128 * k * math.sin(t) * math.sin(a), .118 * k * math.cos(t))
    o = [loft(m, [[q(a, t) for a in np.linspace(0, 2 * np.pi, 32, endpoint=False)] for t in np.linspace(.03, 1.62, 9)], caps=False, smooth=80)]
    for x in (-.075, -.040, 0, .040, .075):       # pads run front to back
        P = []
        for b in np.linspace(R(12), R(168), 13):
            k = math.sqrt(max(.05, 1 - (x / .118) ** 2))
            P.append((x * 1.02, .134 * k * math.cos(b), .128 * k * math.sin(b)))
        o.append(tube(m, P, .0155, 8))
    o.append(tube(m, [(.112 * math.cos(a), .131 * math.sin(a), .004 + .006 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)], .015, 8, True))
    for sx in (-1, 1):
        o += [hull(m, [(sx * x, y, z) for x in (.082, .112) for y, z in ((-.05, .0), (.045, .0), (.038, -.075), (-.035, -.075), (.0, -.105))], .014, 2), cyl(m, .034, .03, (sx * .115, .002, -.040), 'x', 18, bevel=.008)]
    o.append(loft(m, [[(.106 * math.cos(a), .126 * math.sin(a) , z) for a in np.linspace(R(195), R(345), 14)] for z in (.0, -.04, -.085)], closed=False, caps=False, smooth=70))
    for x in o:
        xf(x, tuple(c), (-5, 0, 0))
    ch = J0['jaw____tail'] + np.array([0, .003, -.012])
    o.append(tube(m, [c + [-.10, .015, -.09], ch + [-.045, -.015, .004], ch, ch + [.045, -.015, .004], c + [.10, .015, -.09]], .007, 5, flat=.5))
    s.parts += rigid(o, 'head')
    goggles(s, .052, .012, w=.114)
    return s


# ------------------------------------------------------------------ USA
def us(s, suit=5, bottom=WOOL, legs='gaiter', gloves=None, net=None, shoe=RUSSET, helmet=True, belt=True):
    s.k['tuck'] = .385 if legs == 'gaiter' else legs + .015
    s.clothes(suit, s.k['top'], bottom, None)
    s.shoes(col=shoe)
    if legs == 'gaiter':
        s.legs('gaiter', (.215, .19, .115), .37)
    else:
        s.legs('boot', shoe, legs)
    s.hands('skin_young_caucasian_male2.jpg', gloves)
    s.belt(1.045, .055, WEB, off=.012) if belt else s.belt(1.045, .04, RUSSET, off=.010)
    if helmet:
        s.helmet('m1', ODH, net)
    return s


def us_suspenders(s):
    for sx in (-1, 1):
        s.strap([(sx * .10, .14, 1.06), (sx * .10, .13, 1.3), (sx * .095, .0, 1.53), (sx * .06, -.13, 1.36), (sx * .07, -.13, 1.06)], .032, mat=web())


def us_flask(s, deg):
    p, n = s.at(deg)
    o = [box(web(), (.135, .075, .15), (0, .04, -.10), bevel=.03, seg=3), cyl(steel((.02, .02, .02)), .016, .03, (0, .04, -.01), n=10), box(web(), (.14, .078, .012), (0, .04, -.075), bevel=.004)]
    for x in o:
        xf(x, tuple(p), (0, 0, deg - 90))
    s.parts += rigid(o, at=p)


def us_shovel(s, deg=262):
    p, n = s.at(deg)
    o = [box(web(), (.17, .03, .20), (0, .02, -.12), bevel=.012, seg=2), cyl(wood((.25, .17, .09), 2), .014, .36, (0, .02, -.34), n=8), box(wood((.25, .17, .09), 0), (.11, .026, .03), (0, .02, -.52), bevel=.01)]
    for x in o:
        xf(x, tuple(p), (0, 0, deg - 90))
    s.parts += rigid(o, at=p)


def cart_belt(s):
    for d in (28, 45, 62, 79, 101, 118, 135, 152):
        s.pouch(web(), d, (.062, .032, .085), -.01, .008)


def mk2s(s, spots):
    from arsenal import mk2
    for x, z in spots:
        V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
        y = V[(abs(V[:, 0] - x) < .03) & (abs(V[:, 2] - z) < .03), 1].max()
        o, _ = mk2()
        for q in o:
            xf(q, (x, y + .045, z - .03), (90, 0, 0))
        s.parts += rigid(o, 'chest')


def usa_inf_01():
    s = us(Man(dict(top=M41)), net=(.13, .12, .06))
    cart_belt(s)
    us_suspenders(s)
    us_flask(s, 215)
    us_shovel(s)
    s.pouch(web(), 330, (.20, .07, .20), -.12)
    s.back([box(web(), (.24, .10, .26), (0, -.20, 1.34), bevel=.03, seg=3), cyl(cloth((.12, .11, .065), .3), .055, .30, (0, -.20, 1.17), 'x', 14, bevel=.02)])
    return s


def usa_inf_02():
    s = us(Man(dict(top=M42)), bottom=M42, legs=.33, shoe=(.12, .052, .022))
    # big slanted chest pockets and thigh pockets of the jump suit
    m = cloth_mat(M42)
    for sx in (-1, 1):
        V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
        y = V[(abs(V[:, 0] - sx * .08) < .03) & (abs(V[:, 2] - 1.36) < .04), 1].max()
        s.parts += rigid([box(m, (.125, .032, .15), (sx * .085, y + .006, 1.36), (6, sx * 12, sx * -12), .014, 2), box(m, (.13, .036, .05), (sx * .095, y + .010, 1.415), (6, sx * 12, sx * -12), .012, 2)], 'chest')
        t = J0[f'upperleg01.{"R" if sx > 0 else "L"}____head']
        o = [box(m, (.05, .17, .21), (t[0] + sx * .085, .01, .70), (0, sx * -3, 0), .018, 2), box(m, (.056, .176, .05), (t[0] + sx * .087, .01, .79), (0, sx * -3, 0), .014, 2)]
        s.parts += rigid(o, 'thigh.R' if sx > 0 else 'thigh.L')
    for d in (48, 62, 76):
        s.pouch(web(), d, (.05, .035, .21), -.10, .008)
    s.pouch(web(), 122, (.12, .05, .10), -.02)
    us_suspenders(s)
    mk2s(s, ((.115, 1.22), (-.115, 1.22)))
    holster(s, 10, br_())
    us_flask(s, 215)
    s.back([box(web(), (.25, .11, .30), (0, -.20, 1.31), bevel=.03, seg=3), tube(cloth((.35, .31, .2)), [(.06 * math.cos(a) + .0, -.27, 1.33 + .09 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .012, 6, True)])
    # chin cup
    ch = J0['jaw____tail'] + np.array([0, .006, -.010])
    s.parts += rigid([hull(br_(), [tuple(ch + np.array(q)) for q in ((-.035, -.015, .012), (.035, -.015, .012), (-.03, -.02, -.012), (.03, -.02, -.012), (0, .008, .008), (0, .004, -.014))], .006)], 'head')
    return s


def usa_inf_03():
    s = us(Man(dict(top=M43)), bottom=(.12, .115, .062), legs=.33)
    # cloth belt of .30 cartridges across the chest
    brass, lk = steel((.42, .27, .09), .05, .1, .3), cloth((.30, .27, .18), .1, .2)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    t = cKDTree(V)
    obs = []
    for sg in (1, -1):
        way = np.array([(sg * .15, .05, 1.08), (sg * .08, .15, 1.24), (-sg * .04, .15, 1.40), (-sg * .095, .02, 1.54), (-sg * .05, -.12, 1.42), (sg * .06, -.13, 1.22), (sg * .15, -.05, 1.08)])
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
        u = np.arange(0, s_[-1], .021)
        q = np.stack([np.interp(u, s_, way[:, k]) for k in range(3)], 1)
        for i in range(1, len(q) - 1):
            b = V[t.query(q[i], 4)[1]].mean(0)
            n = q[i] - [0, .01, q[i][2]]
            n[2] = .5 if q[i][2] > 1.47 else 0
            n /= np.linalg.norm(n)
            p = b + n * (.020 if sg > 0 else .034)
            tan = q[i + 1] - q[i - 1]
            sd = np.cross(tan, n)
            sd /= np.linalg.norm(sd)
            obs += [rod(brass, p - sd * .034, p + sd * .018, .0062, 5), rod(brass, p + sd * .018, p + sd * .042, .0045, 4, .001)]
    s.parts += near([join(obs, 'belts')], torso=True)
    s.hands(gloves=(.30, .27, .20), up=.93)
    holster(s, 20, br_())
    us_flask(s, 215)
    p, n = s.at(320)
    od = paint((.085, .095, .045), .7, .2, -9)
    s.parts += rigid([xf(q, tuple(p), (0, 0, 230)) for q in (box(od, (.10, .24, .17), (0, .06, -.14), (0, 0, 90), bevel=.008), box(od, (.105, .245, .02), (0, .06, -.055), (0, 0, 90), bevel=.004))], at=p)
    return s


def usa_inf_04():
    s = Man(dict(top=(.120, .120, .064), leaves=True))
    us(s, bottom=(.12, .115, .062), net=(.075, .095, .035))
    scarf(s, cloth((.12, .13, .075), .3, .2))
    for d in (45, 62, 118, 135):
        s.pouch(web(), d, (.062, .032, .085), -.01, .008)
    side_bag(s, web(), 330, (.24, .09, .23), strap=web())
    us_flask(s, 215)
    us_shovel(s)
    binocs(s, 1.26)
    return s


def usa_inf_05():
    s = us(Man(dict(top=(.16, .145, .078))), bottom=(.13, .115, .064), net=(.10, .10, .05))
    # assault vest
    m = cloth((.17, .15, .085), .2, .4)
    for f in (True, False):
        panel(s, m, .135, 1.04, 1.42, f, .016, .25)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    for sx in (-1, 1):
        for z, h in ((1.14, .12), (1.30, .12)):
            y = V[(abs(V[:, 0] - sx * .085) < .03) & (abs(V[:, 2] - z) < .04), 1].max()
            s.parts += rigid([box(m, (.10, .045, h), (sx * .085, y + .035, z), bevel=.012, seg=2), box(m, (.105, .05, .04), (sx * .085, y + .035, z + h * .33), bevel=.01, seg=2)], 'chest' if z > 1.2 else 'spine')
    side_bag(s, web(), 340, (.28, .12, .25), -.14, strap=web())
    # demolition blocks looking out of the satchel, a coil of cord, wire cutters
    p, n = s.at(340)
    tn, wh = paint((.25, .22, .06), .1, .1, -9), cloth((.45, .40, .28), .1, .2)
    s.parts += rigid([box(tn, (.05, .035, .10), p + n * .06 + np.array([-n[1], n[0], 0]) * k + [0, 0, .01], (0, 0, 340 - 90), .004) for k in (-.07, 0, .07)], at=p)
    s.back([tube(wh, [((.075 + .008 * math.sin(i * 1.3)) * math.cos(i * .5), -.21 - .012 * math.sin(i * .37), 1.33 + (.085 + .008 * math.sin(i * 1.3)) * math.sin(i * .5)) for i in range(64)], .0085, 5)])
    st = steel()
    p, n = s.at(205)
    s.parts += rigid([rod(st, p + n * .03 + [0, 0, -.02], p + n * .04 + [0, .02, -.36], .010, 8), rod(st, p + n * .03 + [0, .03, -.02], p + n * .04 + [0, -.02, -.36], .010, 8), box(st, (.02, .05, .08), p + n * .03 + [0, .01, .03], bevel=.006)], at=p)
    us_shovel(s)
    mk2s(s, ((.0, 1.30),))
    return s


def usa_inf_06():
    s = us(Man(dict(top=M41)), gloves=(.16, .10, .055))
    # ammunition vest with big shell pockets front and back
    m = cloth((.215, .19, .11), .2, .45)
    shell, st = paint((.32, .24, .05), .5, .1, -9), steel()
    for f in (True, False):
        panel(s, m, .15, .92, 1.44, f, .020, .3)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    for f in (1, -1):
        for sx in (-1, 1):
            q = V[(abs(V[:, 0] - sx * .08) < .03) & (abs(V[:, 2] - 1.2) < .05), 1]
            y = (q.max() if f > 0 else q.min())
            o = [box(m, (.135, .085, .24), (sx * .078, y + f * .055, 1.17), bevel=.022, seg=2)] + tooth_shells(shell, st, 2, .030, .24, [(sx * .078 + d, y + f * .055, 1.12) for d in (-.033, .033)], (0, 0, 0))
            s.parts += rigid(o, 'spine' if f > 0 else 'chest')
    holster(s, 15, br_())
    us_flask(s, 215)
    return s


def usa_inf_07():
    s = us(Man(dict(top=(.125, .125, .066))), bottom=WOOL)
    goggles(s, .060, .012)
    # bag with three rockets
    m = web()
    od, yl = paint((.075, .085, .04), .5, .1, -9), paint((.30, .24, .05), .4, .1, -9)
    o = [box(m, (.24, .13, .34), (0, -.22, 1.20), bevel=.025, seg=2), box(m, (.25, .14, .04), (0, -.22, 1.36), bevel=.012, seg=2)]
    for x in (-.075, 0, .075):
        o += [xf(lathe(od, [(0, 0), (.030, 0), (.030, .12), (.012, .19), (.006, .20), (0, .20)], n=14), (x, -.22, 1.34)), cyl(yl, .0305, .02, (x, -.22, 1.40), n=14)]
    s.back(o)
    for sx in (-1, 1):
        s.strap([(sx * .10, .13, 1.10), (sx * .11, .14, 1.3), (sx * .10, .0, 1.53), (sx * .09, -.13, 1.40)], .034, mat=web())
    for d in (45, 62, 118, 135):
        s.pouch(web(), d, (.062, .032, .085), -.01, .008)
    us_flask(s, 215)
    us_shovel(s, 330)
    return s


def usa_inf_08():
    s = us(Man(dict(top=M41)))
    c = HC
    for a in (90, 0, 180, 270):
        ca, sa = math.cos(R(a)), math.sin(R(a))
        t = 1.02
        p = c + np.array([.1225 * math.sin(t) ** .86 * ca, .1425 * math.sin(t) ** .86 * sa, .133 * math.cos(t) ** .92 - .012 * (1 - math.cos(t)) ** 1.4 + .002])
        p = p + np.array([0, .002, -.004 - .012 * sa])
        s.parts += rigid(redcross(p, (ca * .80, sa * .80, .62), .034), 'head')
    armband(s, 'L')
    for d, sg in ((345, 1), (195, -1)):
        side_bag(s, web(), d, (.25, .13, .25), -.14, strap=web(), cross=True)
    us_flask(s, 235)
    us_flask(s, 305)
    return s


def usa_inf_09():
    s = us(Man(dict(top=(.215, .185, .11))), bottom=(.135, .115, .068))
    binocs(s)
    side_bag(s, br_(), 185, (.21, .035, .27), -.16, strap=br_())
    holster(s, 18, leather((.15, .08, .04)))
    s.pouch(web(), 60, (.11, .035, .09), -.01)
    # radio handset on the shoulder strap, cord to the set on the back
    b, od = steel((.02, .02, .02), 0, 0, .5), paint((.075, .088, .04), .8, .2, -9)
    o = [box(od, (.27, .12, .34), (0, -.215, 1.28), bevel=.012), box(od, (.275, .125, .03), (0, -.215, 1.46), bevel=.006), cyl(b, .004, .55, (-.10, -.215, 1.74), n=6), cyl(b, .010, .05, (-.10, -.215, 1.49), n=8)] + [cyl(b, .014, .015, (x, -.215, 1.48), n=10) for x in (0, .05, .10)]
    P = np.array([-.115, .155, 1.36])
    o += [tube(b, [P + [0, 0, -.075], P + [0, .012, 0], P + [0, 0, .075]], .014, 8), cyl(b, .026, .025, tuple(P + [0, .012, .08]), 'y', 14, bevel=.004), cyl(b, .024, .025, tuple(P + [0, .012, -.08]), 'y', 14, bevel=.004)]
    o.append(tube(b, [P + [0, 0, -.09], P + [-.03, .02, -.16], P + [-.09, -.05, -.12], (-.19, -.02, 1.33), (-.17, -.14, 1.34), (-.13, -.19, 1.36)], .005, 5))
    s.back(o)
    us_suspenders(s)
    # white stripe officers wore on the back of the helmet
    s.parts += rigid([box(cloth(WHITE, .1, .2), (.016, .004, .055), tuple(HC + [0, -.143, .035]), (-12, 0, 0), 0)], 'head')
    return s


def usa_inf_10():
    camo = [(.05, .045, .03)]
    s = us(Man(dict(top=(.20, .175, .10))), bottom=(.135, .13, .072), helmet=False, legs=.33, belt=True)
    m, d, st = leather((.045, .034, .022)), steel((.004, .004, .004), 0), steel()
    c = HC + [0, -.002, -.002]
    q = lambda a, t, k=1.: (.112 * k * math.sin(t) ** .9 * math.cos(a), .133 * k * math.sin(t) ** .9 * math.sin(a), .124 * k * math.cos(t))
    A = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    o = [loft(m, [[q(a, t) for a in A] for t in np.linspace(.03, 1.56, 10)], caps=False, smooth=80), tube(m, [q(a, 1.55, 1.02) for a in A], .007, 6, True)]
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):       # rows of round holes
        for t in (.62, 1.02):
            p = Vector(q(a, t, 1.0))
            o.append(cyl(d, .010, .004, tuple(p), rot=p.normalized().to_track_quat('Z', 'Y').to_matrix(), n=12))
    for a in np.linspace(0, np.pi, 4, endpoint=False):
        o.append(tube(m, [q(a + (np.pi if t < 0 else 0), abs(t) + .001, 1.012) for t in np.linspace(-1.5, 1.5, 17)], .0045, 5, flat=.6))
    for sx in (-1, 1):
        o += [hull(m, [(sx * x, y, z) for x in (.084, .108) for y, z in ((-.05, .0), (.045, .0), (.036, -.075), (-.035, -.075), (.0, -.10))], .012, 2), cyl(m, .037, .032, (sx * .115, .0, -.034), 'x', 20, bevel=.008), cyl(st, .020, .012, (sx * .136, .0, -.034), 'x', 14, bevel=.003)]
    for x in o:
        xf(x, tuple(c), (-5, 0, 0))
    ch = J0['jaw____tail'] + np.array([0, .003, -.012])
    o.append(tube(m, [c + [-.10, .01, -.09], ch + [-.045, -.015, .004], ch, ch + [.045, -.015, .004], c + [.10, .01, -.09]], .006, 5, flat=.5))
    s.parts += rigid(o, 'head')
    goggles(s, .055, .006, w=.115)
    # zip and knitted cuffs of the tanker jacket
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    z = [(0, V[(abs(V[:, 0]) < .03) & (abs(V[:, 2] - h) < .03), 1].max() + .003, h) for h in np.linspace(1.10, 1.44, 9)]
    s.parts += near([tube(steel((.40, .33, .18), .1), z, .005, 5, flat=.5)], torso=True)
    kn = cloth_mat((.11, .095, .05))
    r = [slice_ring(*s.torso, (0, 0, h), (0, 0, 1), (0, 1, 0), 48, w) for h, w in ((1.07, .013), (1.09, .018), (1.13, .018), (1.15, .010))]
    s.parts += near([loft(kn, r, caps=False, smooth=70)], torso=True)
    holster(s, 95, br_())
    s.strap([(.0, .15, 1.12), (-.09, .13, 1.42), (-.10, 0, 1.53), (-.03, -.13, 1.36), (.10, -.12, 1.15)], .026, (.12, .07, .04))
    return s


# ------------------------------------------------------------------ Germany
def ger_inf_04():
    camo = [(.050, .055, .028), (.095, .060, .030)]
    k = dict(camo=camo, splinter=True, mud=.4, strength=1.3)
    col = (.235, .225, .145)
    s = Man(dict(top=col, topk=k))
    s.clothes(5, col, STONE, None).skirt(col, z0=1.06, z1=.74, flare=.05, **k)
    s.shoes(col=BLACKL)
    s.legs('boot', BLACKL)
    s.hands('skin_young_caucasian_male2.jpg')
    s.belt(1.05, col=BLACKL, off=.016)
    s.helmet('m40', HGREY)
    cm = cloth_mat(col, **k)
    # hood stretched over the helmet
    H = []
    for t in np.linspace(.03, 1.55, 9):
        H.append([(.128 * math.sin(t) ** .86 * math.cos(a), .148 * math.sin(t) ** .86 * math.sin(a), .134 * math.cos(t) ** .92 - (.020 + .055 * max(0, -math.sin(a)) + .03 * abs(math.cos(a)) ** 1.5) * (1 - math.cos(t)) ** 1.4) for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)])
    o = loft(cm, H, caps=False, smooth=80)
    xf(o, tuple(HC), (-6, 0, 0))
    s.parts += rigid([o], 'head')
    # neck flap of the hood and the lowered face veil
    n = loft(cm, [[(rx * math.cos(a), dy + ry * math.sin(a), z) for a in np.linspace(R(155), R(385), 20)] for z, rx, ry, dy in ((HC[2] - .045, .128, .150, 0), (HC[2] - .10, .115, .130, -.005), (HC[2] - .16, .118, .120, -.01), (HC[2] - .215, .165, .140, -.015))], closed=False, caps=False, smooth=80)
    solid(n, .006)
    W = np.zeros((len(n.data.vertices), len(BN)))
    z = np.array([v.co.z for v in n.data.vertices])
    t = np.clip((z - (HC[2] - .19)) / .09, 0, 1)
    W[:, BN.index('head')], W[:, BN.index('chest')] = t, 1 - t
    add_weights(n, W)
    s.parts.append(n)
    veil = cloth((.10, .105, .060), .4, .2)
    s.parts += near([tube(veil, [(x, .115 + .02 * math.cos(x * 14), 1.50 - .035 * math.cos(x * 12) - i * .016) for x in np.linspace(-.10, .10, 9)], [.013] * 9, 6, flat=.6) for i in range(4)], torso=True)
    for d in (57, 123):
        for q in (-.5, .5):
            s.pouch(bk(), d + q * 13, (.055, .035, .075), bevel=.008)
    side_bag(s, cloth((.12, .12, .085)), 305, (.22, .07, .22), strap=bk())
    binocs(s, 1.24)
    return s


def ger_inf_06():
    s = ger_common(Man(dict(top=(.092, .104, .084))))
    s.hands(gloves=(.045, .035, .028), up=.86)
    m, st = paint((.075, .083, .080), .9, .3, -9, rust=.4), steel()
    # metal shell boxes on straps: one at each hip
    for d in (350, 190):
        p, n = s.at(d)
        o = [box(m, (.30, .125, .22), (0, .08, -.24), bevel=.008), box(m, (.305, .13, .03), (0, .08, -.135), bevel=.005), tube(st, [(-.05, .08, -.12), (-.05, .08, -.09), (.05, .08, -.09), (.05, .08, -.12)], .006, 6)] + [box(st, (.02, .008, .05), (x, .147, -.15), bevel=.002) for x in (-.09, .09)] + [box(m, (.012, .128, .20), (x, .08, -.25), bevel=.002) for x in (-.05, .05)]
        for x in o:
            xf(x, tuple(p), (0, 0, d - 90))
        s.parts += rigid(o, at=p)
    s.strap([(.16, .02, 1.05), (.06, .14, 1.26), (-.06, .10, 1.46), (-.09, .0, 1.53), (-.05, -.12, 1.42), (.06, -.13, 1.2), (.16, -.02, 1.05)], .034)
    s.strap([(-.16, .02, 1.05), (-.06, .15, 1.26), (.06, .11, 1.46), (.09, .0, 1.53), (.05, -.13, 1.42), (-.06, -.14, 1.2), (-.16, -.02, 1.05)], .034, lift=.027)
    for k in (-1, 0, 1):
        s.pouch(bk(), 123 + k * 13, (.055, .035, .075), bevel=.008)
    gasmask(s)
    return s


def ger_inf_07():
    col = (.115, .120, .122)
    k = dict(quilt=False, mud=.45, strength=1.6)
    s = Man(dict(top=col, topk=k))
    s.clothes(5, col, STONE, None).skirt(col, z0=1.06, z1=.80, flare=.03, **k)
    s.shoes(col=BLACKL)
    s.legs('boot', BLACKL)
    s.hands(gloves=(.10, .10, .10))
    s.belt(1.05, col=BLACKL, off=.016)
    s.helmet('m40', HGREY)
    # knitted face hood under the helmet
    kn = cloth_mat((.10, .105, .10), mud=.2)
    rows = [[(rx * math.cos(a), dy + ry * math.sin(a), HC[2] + z) for a in np.linspace(R(90 + op), R(450 - op), 24)] for z, rx, ry, dy, op in ((.03, .098, .118, 0, 48), (-.04, .098, .118, 0, 44), (-.085, .088, .108, .002, 34), (-.125, .078, .098, .004, 2), (-.165, .086, .094, -.004, 2), (-.20, .115, .11, -.012, 2))]
    h = loft(kn, rows, closed=False, caps=False, smooth=80)
    solid(h, .010)
    W = np.zeros((len(h.data.vertices), len(BN)))
    z = np.array([v.co.z for v in h.data.vertices])
    t = np.clip((z - (HC[2] - .18)) / .08, 0, 1)
    W[:, BN.index('head')], W[:, BN.index('chest')] = t, 1 - t
    add_weights(h, W)
    s.parts.append(h)
    hood(s, cloth_mat(col, **k), up=False)
    # rocket bag
    m, g, st = cloth((.13, .13, .095)), paint((.21, .175, .10), .6, .2, -9), steel()
    o = [box(m, (.30, .14, .36), (0, -.225, 1.20), bevel=.025, seg=2)]
    for x in (-.075, .075):
        o += [xf(lathe(g, [(0, 0), (.040, 0), (.044, .06), (.044, .12), (.02, .20), (.012, .21), (0, .21)], n=16), (x, -.225, 1.36))]
    s.back(o)
    for sx in (-1, 1):
        s.strap([(sx * .10, .13, 1.10), (sx * .11, .14, 1.3), (sx * .10, .0, 1.53), (sx * .09, -.13, 1.40)], .034, BLACKL)
    for d in (57, 123):
        s.pouch(bk(), d, (.12, .045, .085))
    w, sg = wood((.32, .22, .12), 2), steel((.09, .10, .07))
    p, n = s.at(155)
    s.parts += rigid([cyl(w, .012, .23, tuple(p + n * .02 + [0, 0, -.1]), n=8), cyl(sg, .032, .07, tuple(p + n * .025 + [0, 0, .05]), n=14, bevel=.004)], at=p)
    entrench(s, 205)
    return s


def ger_inf_08():
    s = Man(dict(top=FELD))
    s.clothes(5, FELD, STONE, None)
    s.shoes(col=BLACKL)
    s.legs('boot', BLACKL)
    s.hands('skin_young_caucasian_male2.jpg')
    s.belt(1.04, col=BLACKL, off=.012)
    s.helmet('m40', HGREY)
    wh = cloth(WHITE, .1, .35)
    for f in (True, False):
        panel(s, wh, .155, .86 if False else .98, 1.47, f, .030, .12)
    for sx in (-1, 1):
        s.strap([(sx * .10, .14, 1.40), (sx * .10, .06, 1.52), (sx * .10, -.04, 1.53), (sx * .09, -.13, 1.40)], .055, lift=.030, mat=wh)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    for f in (1, -1):
        q = V[(abs(V[:, 0]) < .05) & (abs(V[:, 2] - 1.27) < .05), 1]
        y = q.max() + .034 if f > 0 else q.min() - .034
        s.parts += rigid(redcross((0, y, 1.27), (0, f, .05 if f > 0 else 0), .085, white=False), 'chest')
    for a in (90, 0, 180):
        ca, sa = math.cos(R(a)), math.sin(R(a))
        p = HC + np.array([.112 * ca, .130 * sa, .048 - .013 * sa])
        s.parts += rigid(redcross(p, (ca * .86, sa * .86, .5), .033), 'head')
    armband(s, 'L')
    for d in (15, 165):
        s.pouch(leather((.12, .065, .032)), d, (.17, .10, .16), -.05, .014)
    side_bag(s, cloth((.12, .12, .085)), 305, (.22, .07, .22), strap=None)
    flask(s, 325, (.09, .065, .045))
    flask(s, 215, (.09, .065, .045))
    return s


def ger_inf_09():
    s = Man(dict(top=(.088, .098, .082)))
    s.clothes(5, s.k['top'], (.085, .09, .085), None).skirt(s.k['top'], z0=1.06, z1=.84, flare=.022)
    s.shoes(col=(.012, .011, .010))
    s.legs('boot', (.012, .011, .010))
    s.hands('skin_young_caucasian_male2.jpg', gloves=(.07, .068, .062))
    s.belt(1.05, .055, (.05, .034, .022), off=.018)
    s.strap([(-.14, .06, 1.07), (-.03, .14, 1.27), (.085, .10, 1.46), (.10, 0, 1.53), (.05, -.12, 1.40), (-.08, -.13, 1.2), (-.14, -.06, 1.07)], .026, (.05, .034, .022))
    # dark collar without patches
    cl = cloth((.030, .044, .036), .1, .1)
    s.parts += near([loft(cl, [[(.078 * math.cos(a) * k, .004 + .080 * math.sin(a) * k, z + .012 * math.sin(a) * -1) for a in np.linspace(R(108), R(432), 24)] for z, k in ((1.555, .93), (1.560, 1.0), (1.525, 1.18), (1.518, 1.14))], closed=False, caps=False, smooth=70)], torso=True)
    visor_cap(s, (.092, .102, .086), (.026, .038, .031), (.35, .34, .30))
    binocs(s, 1.26)
    side_bag(s, bk(), 185, (.21, .035, .27), -.16, strap=bk())
    holster(s, 158, bk())
    return s


def ger_inf_10():
    s = Man(dict(tuck=.315, top=PBLACK, topk=dict(mud=.25, camo=[(.034, .030, .024)])))
    s.clothes(5, PBLACK, (.024, .024, .025), None)
    s.shoes(col=BLACKL)
    s.legs('boot', BLACKL, .30)
    s.hands('skin_young_caucasian_male2.jpg')
    s.belt(1.05, .05, (.03, .022, .018), off=.012)
    s.pilotka((.022, .022, .023), badge=False)
    holster(s, 155, bk())
    # headphones around the neck and throat microphone cord
    b, st = steel((.02, .02, .02), 0, 0, .5), steel((.12, .12, .12), .1)
    o = [tube(st, [(.105 * math.cos(a), -.005 + .10 * math.sin(a), 1.548 - .025 * math.sin(a) ** 2 * (math.sin(a) > 0) - .01) for a in np.linspace(R(155), R(385), 18)], .006, 6)]
    for sx in (-1, 1):
        o += [cyl(b, .036, .026, (sx * .082, .075, 1.500), 'y', 18, bevel=.006, rot=(70, 0, sx * -20)), cyl(leather((.03, .025, .02)), .033, .012, (sx * .078, .058, 1.507), n=18, rot=(70, 0, sx * -20))]
    o.append(tube(b, [(.082, .09, 1.47), (.07, .135, 1.40), (.05, .145, 1.28), (.09, .14, 1.16), (.12, .10, 1.07)], .005, 5))
    s.parts += near(o, torso=True)
    # wide lapels, shirt and tie are in the suit; oil rag in the belt
    p, n = s.at(20)
    s.parts += rigid([hull(cloth((.22, .20, .16), .5, .6), [p + n * a + [b_, 0, c_] for a, b_, c_ in ((.01, -.03, .02), (.03, .03, .02), (.02, -.05, -.16), (.045, .02, -.19), (.04, -.01, -.1))], .006)], at=p)
    return s


MEN2 = {k: v for k, v in list(globals().items()) if k[:4] in ('ussr', 'ger_', 'usa_') and k[-7:-3] == '_inf' or k[4:9] == '_inf_' or k[3:8] == '_inf_'}
MEN2 = {k: v for k, v in MEN2.items() if v.__module__ == __name__}
