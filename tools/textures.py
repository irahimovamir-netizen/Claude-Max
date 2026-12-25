"""Tileable ground textures and effect sprites, made from noise with numpy (no downloaded images).

python3 tools/textures.py            -> assets/textures/*.jpg|png
Ground sets: <name>_a (albedo, alpha=height packed separately), <name>_n (normal), <name>_o (AO, rough, height)
"""
import math, os, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'textures')
N = 1024


def spec(seed, beta, lo=1, hi=1e9, n=N):
    """Periodic noise with power spectrum 1/f^beta inside a band, normalised to 0..1-ish."""
    r = np.random.RandomState(seed)
    f = np.fft.rfft2(r.normal(size=(n, n)))
    fy, fx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij')
    k = np.hypot(fx, fy)
    k[0, 0] = 1
    a = k ** (-beta / 2) * (k >= lo) * (k <= hi)
    a[0, 0] = 0
    z = np.fft.irfft2(f * a, s=(n, n))
    z /= z.std()
    return z


def noise3(seed, n, beta, lo):
    r = np.random.RandomState(seed)
    f = np.fft.rfftn(r.normal(size=(n, n, n)).astype(np.float32))
    k = np.sqrt(sum(a ** 2 for a in np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, np.fft.rfftfreq(n) * n, indexing='ij')))
    k[0, 0, 0] = 1
    z = np.fft.irfftn(f * k ** (-beta / 2) * (k >= lo), s=(n, n, n)).astype(np.float32)
    return z / z.std()


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def stamp(h, idm, count, rmin, rmax, seed, shape='stone', height=1.0, power=1.6):
    """Scatter random convex stones / shards periodically; writes max height and an id map."""
    r = np.random.RandomState(seed)
    n = h.shape[0]
    sizes = rmin * (1 - r.uniform(size=count)) ** (-1 / power)
    sizes = np.sort(np.clip(sizes, rmin, rmax))[::-1]
    for i, R in enumerate(sizes):
        cx, cy = r.uniform(0, n, 2)
        m = int(R * 1.5) + 2
        y, x = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        x -= cx % 1
        y -= cy % 1
        th = r.uniform(0, 6.28)
        if shape == 'brick':
            c, s = np.cos(th), np.sin(th)
            u, v = np.abs(x * c + y * s) / R, np.abs(-x * s + y * c) / (R * .48)
            cut = r.uniform(.45, 1.0)
            d = np.maximum(u / cut, v)
            tilt = 1 + .25 * (x * r.normal() + y * r.normal()) / R
        else:
            k = r.randint(5, 9)
            an = np.sort(r.uniform(0, 6.28, k))
            d = np.zeros_like(x)
            for a in an:
                d = np.maximum(d, (x * np.cos(a) + y * np.sin(a)) / (R * r.uniform(.6, 1.0)))
            tilt = 1 + .18 * (x * r.normal() + y * r.normal()) / R
        top = np.clip((1 - d) * 3.2, 0, 1) ** .6 * tilt
        z = height * R / rmax * top + .15 * height * r.uniform()
        ok = d < 1
        yy = (np.arange(-m, m + 1) + int(cy)) % n
        xx = (np.arange(-m, m + 1) + int(cx)) % n
        g = np.ix_(yy, xx)
        base = h[g]
        lift = base[m, m] * .6 + z
        w = ok & (lift > base)
        base = np.where(w, lift, base)
        h[g] = base
        q = idm[g]
        idm[g] = np.where(w, i + 1 + seed * 10000, q)


def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    l = np.sqrt(gx * gx + gy * gy + 1)
    return np.stack([-gx / l, gy / l, 1 / l], -1) * .5 + .5


def ao(h, s, k):
    o = np.ones_like(h)
    for r, w in ((3, .4), (9, .6), (25, .5)):
        b = ndi.gaussian_filter(h, r, mode='wrap')
        o -= w * np.clip((b - h) / s, 0, 1) * k
    return np.clip(o, .15, 1)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def C(r, g, b):
    return np.array([r, g, b], np.float32)[None, None]


def idcol(idm, cols, seed, var=.18):
    ids, inv = np.unique(idm, return_inverse=True)
    r = np.random.RandomState(seed)
    cc = np.array(cols, np.float32)[r.randint(len(cols), size=len(ids))] * (1 + r.normal(0, var, (len(ids), 1)))
    return cc[inv.reshape(idm.shape)]


def save(name, alb, h, rough, nk=6, aos=.12, aok=1.):
    os.makedirs(OUT, exist_ok=True)
    h = (h - h.min()) / (h.max() - h.min())
    o = ao(h, aos, aok)
    alb = np.clip(alb * (.55 + .45 * o[..., None]), 0, 1) ** (1 / 2.2)   # inputs are linear
    f = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    f(alb).save(f'{OUT}/{name}_a.jpg', quality=90)
    f(normal(h, nk)).save(f'{OUT}/{name}_n.jpg', quality=92)
    f(np.stack([o, np.clip(rough, 0, 1), h], -1)).save(f'{OUT}/{name}_o.jpg', quality=90)
    print(name)


def dirt():
    h = spec(1, 2.6, 2) * .10 + spec(2, 1.6, 20) * .035 + .4
    idm = np.zeros((N, N), int)
    stamp(h, idm, 1500, 2.0, 15, 1, height=.12)
    big = spec(3, 3, 1, 8)
    fine = spec(4, 1.2, 60)
    a = mix(C(.115, .085, .058) * np.ones((N, N, 1)), C(.19, .150, .108) * np.ones((N, N, 1)), smooth(-1.2, 1.2, big + fine * .4))
    st = idcol(idm, [(.24, .22, .19), (.17, .15, .125), (.30, .27, .23), (.20, .10, .07)], 5)
    a = np.where(idm[..., None] > 0, st, a) * (1 + .10 * fine[..., None])
    save('dirt', a, h, .92 + .03 * fine, 9)


def mud():
    h = spec(11, 3.0, 2) * .12 + spec(12, 2, 12) * .03 + .4
    # ruts and clods
    y = np.mgrid[0:N, 0:N][1] / N
    warp = spec(13, 3.4, 1, 10) * .012
    for c in (.18, .30, .62, .74):
        d = np.abs(((y + warp - c + .5) % 1) - .5)
        h -= .16 * np.exp(-(d / .022) ** 2) - .07 * np.exp(-((d - .04) / .014) ** 2)
    idm = np.zeros((N, N), int)
    stamp(h, idm, 700, 2.5, 18, 12, height=.10)
    wet = smooth(.40, .22, (h - h.min()) / (h.max() - h.min()))
    a = mix(C(.110, .080, .054) * np.ones((N, N, 1)), C(.045, .034, .025) * np.ones((N, N, 1)), wet)
    a *= (1 + .10 * spec(14, 1.4, 30)[..., None])
    save('mud', a, h, .85 - .6 * wet, 9)


def grass():
    """Trampled dry autumn grass: thousands of short blades stamped with orientation noise."""
    r = np.random.RandomState(21)
    h = spec(22, 2.6, 2) * .05 + .2
    a = mix(C(.085, .066, .044) * np.ones((N, N, 1)), C(.12, .095, .062) * np.ones((N, N, 1)), smooth(-1, 1, spec(23, 2, 4))).astype(np.float32)
    cl = smooth(-.9, .5, spec(24, 2.6, 2, 60))
    cols = np.array([(.27, .215, .11), (.21, .175, .085), (.14, .135, .058), (.33, .27, .15), (.10, .105, .045)], np.float32)
    for i in range(26000):
        x, y = r.uniform(0, N, 2)
        if r.uniform() > cl[int(y), int(x)] + .12:
            continue
        L = r.uniform(12, 38)
        th = r.normal(0, .9) + (i % 3) * 2.1
        bend = r.normal(0, .025)
        t = np.arange(0, L, .7)
        ang = th + bend * t
        px = x + np.cumsum(np.cos(ang)) * .7
        py = y + np.cumsum(np.sin(ang)) * .7
        c = cols[r.randint(5)] * r.uniform(.7, 1.2)
        z = .32 + .3 * i / 26000 + .12 * np.sin(np.pi * t / L)
        for ox in (0, 1) if L > 18 else (0,):
            ix, iy = (px.astype(int) + ox) % N, py.astype(int) % N
            a[iy, ix] = c * (.55 + .45 * (t / L))[:, None]
            h[iy, ix] = z
    h = ndi.gaussian_filter(h, .6, mode='wrap')
    save('grass', a, h, .9 + 0 * h, 7, .2, .9)


def rubble():
    """Crushed brick, plaster and dust."""
    h = spec(31, 2.6, 2) * .10 + .3
    idm = np.zeros((N, N), int)
    stamp(h, idm, 260, 16, 46, 31, 'brick', .30, 2.2)
    stamp(h, idm, 1100, 5, 26, 32, 'stone', .20, 1.7)
    stamp(h, idm, 2600, 2, 7, 33, 'stone', .08)
    a = mix(C(.20, .175, .15) * np.ones((N, N, 1)), C(.27, .225, .185) * np.ones((N, N, 1)), smooth(-1, 1, spec(34, 2.4, 3)))
    st = idcol(idm, [(.30, .115, .065), (.24, .095, .06), (.36, .16, .095), (.34, .32, .29), (.27, .25, .225), (.40, .37, .33)], 35, .16)
    dust = smooth(-.3, 1.4, spec(36, 2.2, 3) + 0)
    st = mix(st, C(.29, .25, .21) * np.ones((N, N, 1)), .55 * dust)
    a = np.where(idm[..., None] > 0, st, a) * (1 + .09 * spec(37, 1.0, 60)[..., None])
    save('rubble', a, h, .93 + 0 * h, 10, .14)


def cobble():
    """Square setts with sand joints, a few missing."""
    n = 16
    r = np.random.RandomState(41)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N * n
    xx += spec(42, 3, 2, 20) * .05
    yy += spec(43, 3, 2, 20) * .05
    row = np.floor(yy).astype(int) % n
    xs = xx + (row % 2) * .5
    col = np.floor(xs).astype(int) % n
    fx, fy = xs % 1 - .5, yy % 1 - .5
    k = 4.5
    sx = r.uniform(.40, .455, (n, n))[row, col]
    sy = r.uniform(.40, .455, (n, n))[row, col]
    d = ((np.abs(fx) / sx) ** k + (np.abs(fy) / sy) ** k) ** (1 / k)
    lift = r.normal(0, .035, (n, n))[row, col]
    miss = (r.uniform(size=(n, n)) < .03)[row, col]
    top = np.clip((1 - d) * 4.5, 0, 1) ** .55
    chips = spec(44, 1.7, 14)
    h = .30 + (.42 + lift + (fx * r.normal(0, .08, (n, n))[row, col])) * top * ~miss + .018 * chips * (top > .1) + .02 * spec(45, 1.6, 8) * (top <= .1)
    base = np.array([(.17, .165, .16), (.13, .127, .125), (.20, .185, .17), (.155, .14, .13)], np.float32)[r.randint(4, size=(n, n))][row, col]
    base = base * (1 + r.normal(0, .10, (n, n))[row, col])[..., None] * (1 + .10 * chips[..., None])
    sand = C(.15, .12, .088) * (1 + .15 * spec(46, 1.0, 40)[..., None])
    t = smooth(.1, .5, top) * ~miss
    a = mix(sand * np.ones((N, N, 1)), base, t)
    a = mix(a, C(.19, .158, .125) * np.ones((N, N, 1)), .45 * smooth(-.2, 1.6, spec(47, 2.6, 2)))
    save('cobble', a, h, .95 - .28 * t, 9, .16)


def sprites():
    """Particle flipbooks (8x8 smoke is too heavy for phones; 4x4 at 1024 total) and single sprites."""
    def fbm2(seed, n, beta=2.6, lo=2):
        return spec(seed, beta, lo, n=n)
    # smoke: 4x4 frames of a real volumetric puff, lit from above (RGB = light, A = density)
    F = 256
    y, x = np.mgrid[0:F, 0:F].astype(np.float32) / F * 2 - 1
    out = np.zeros((1024, 1024, 4), np.float32)
    M = 112
    n1, n2 = noise3(61, M, 3.6, 2), noise3(62, M, 3.6, 2)
    n3 = noise3(63, M, 2.9, 5)
    g = np.mgrid[0:M, 0:M, 0:M].astype(np.float32) / M * 2 - 1          # up, depth, right
    rad = np.sqrt((g ** 2).sum(0))
    for i in range(16):
        t = i / 15
        ph = t * 1.3
        nn = n1 * np.cos(ph) + n2 * np.sin(ph)
        d = .56 + .06 * t - rad + .15 * nn + (.055 + .03 * t) * np.roll(n3, i * 2, 0)
        d = np.clip(d * (9 - 4 * t), 0, 1) * smooth(.98, .85, rad)
        shade = np.exp(-np.cumsum(d[::-1], 0)[::-1] * 13 / M)            # light from the top
        side = np.exp(-np.cumsum(d[:, :, ::-1], 2)[:, :, ::-1] * 13 / M)
        L = .28 + .62 * shade + .22 * side
        T = np.exp(-np.cumsum(d, 1) * (16 - 8 * t) / M)
        w = np.concatenate([np.ones_like(T[:, :1]), T[:, :-1]], 1) - T
        al = 1 - T[:, -1]
        c = (w * L).sum(1) / np.maximum(al, 1e-3)
        c = np.where(al > .01, c, .6)
        z = [ndi.zoom(q[::-1], F / M, order=1) for q in (c, al)]
        oy, ox = (i // 4) * F, (i % 4) * F
        out[oy:oy + F, ox:ox + F, :3] = z[0][..., None] * .9
        out[oy:oy + F, ox:ox + F, 3] = z[1] * (1 - .25 * t)
    png('smoke', out)
    # fire: 4x4 loop of rising tongues
    out[:] = 0
    P, Q = spec(71, 3.4, 2, n=512), spec(72, 3.0, 5, n=512)
    for i in range(16):
        s = i * 32
        n1 = np.roll(P, -s, 0)[128:128 + F, 100:100 + F]
        n2 = np.roll(Q, -s * 2, 0)[60:60 + F, 200:200 + F]
        v = (1 - y) / 2                      # 0 bottom, 1 top
        xw = x + .20 * v * n1 + .10 * n2 * v
        tongues = .5 + .5 * np.cos(xw * 9 + 1.5 * n1)
        top = .55 + .34 * tongues + .12 * n2
        w = .60 * np.sqrt(np.clip(1 - v / np.maximum(top, .1), 0, 1)) * smooth(-.03, .14, v)
        q = np.clip(1 - np.abs(xw) / np.maximum(w, .015), 0, 1) ** .7
        q = np.clip(q * (1.15 - .75 * v) + .10 * n2 * q, 0, 1) * smooth(1, .8, np.abs(x)) * smooth(1, .85, v)
        q = ndi.gaussian_filter(q, 1.6)
        c = np.stack([smooth(0, .3, q), smooth(.12, .85, q) * .82, smooth(.55, 1.05, q) * .55], -1)
        oy, ox = (i // 4) * F, (i % 4) * F
        out[oy:oy + F, ox:ox + F, :3] = c
        out[oy:oy + F, ox:ox + F, 3] = smooth(.0, .45, q)
    png('fire', out)
    # muzzle flash star, dirt clods, spark
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    th, r = np.arctan2(y, x), np.hypot(x, y)
    rr = np.random.RandomState(5)
    spike = sum(np.exp(-(np.angle(np.exp(1j * (th - a))) / w) ** 2) * L for a, w, L in zip(rr.uniform(-3.1, 3.1, 11), rr.uniform(.08, .28, 11), rr.uniform(.35, .85, 11)))
    q = np.clip(1.1 - r / (.22 + .6 * np.clip(spike, 0, 1.2)), 0, 1)
    png('flash', np.dstack([smooth(0, .4, q), smooth(.05, .75, q) * .9, smooth(.35, 1, q) * .75, smooth(0, .5, q)]))
    g = np.clip(1 - r, 0, 1)
    png('glow', np.dstack([np.ones_like(g)] * 3 + [g ** 2.2]))
    s = np.zeros((n, n), np.float32)
    for k in range(26):
        cx, cy = rr.normal(0, .36, 2)
        R = rr.uniform(.03, .15)
        s = np.maximum(s, smooth(1.0, .7, np.hypot(x - cx, (y - cy)) / R * (1 + .25 * np.sin(th * 5 + k))))
    c = .6 + .25 * spec(81, 2.4, 6, n=n).clip(-1, 1)
    png('clods', np.dstack([c, c, c, s * (r < .97)]))
    # crater / scorch decal, track, blood-free impact dust
    n = 512
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    f, f2 = spec(91, 2.4, 2, n=n), spec(92, 1.6, 10, n=n)
    ray = sum(np.cos(th * k + rr.uniform(0, 6)) / k ** .6 for k in (5, 9, 14, 23)) * .10
    a = smooth(1.0, .25, r * (1 + .10 * f) + ray * r)
    c = mix(C(.012, .010, .009) * np.ones((n, n, 1)), C(.055, .043, .032) * np.ones((n, n, 1)), smooth(.2, .75, r + .08 * f2))
    png('scorch', np.dstack([np.clip(c, 0, 1) ** (1 / 2.2), np.clip(a * (.85 + .15 * f2), 0, 1)]))
    hgt = -.8 * np.exp(-(r / .33) ** 2.4) + .42 * np.exp(-((r - .52) / .13) ** 2) * (1 + .3 * f) + .03 * f2 * (r < .9) + .10 * ray * smooth(.4, .6, r) * smooth(1, .7, r)
    Image.fromarray((normal(hgt * smooth(1, .85, r), 22) * 255).astype(np.uint8)).save(f'{OUT}/scorch_n.png')
    # track print: tileable vertically, links across
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    ln = np.abs(((y * 4) % 1) - .5) * 2
    rough = spec(95, 1.8, 4, n=n)
    a = smooth(0, .12, x) * smooth(1, .88, x) * (.45 + .55 * smooth(.35, .75, ln + .10 * rough)) * (.75 + .25 * smooth(-1, 1, rough))
    a *= 1 - .35 * smooth(.06, .0, np.abs(x - .5))
    c = np.ones((n, n, 1)) * C(.05, .038, .027) ** (1 / 2.2)
    png('track', np.dstack([c, np.clip(a, 0, 1) * .85]))
    Image.fromarray((normal(-.25 * a, 8) * 255).astype(np.uint8)).save(f'{OUT}/track_n.png')
    # general noise for shaders (RGBA: 4 periodic noises)
    z = np.dstack([smooth(-2.2, 2.2, spec(100 + i, b, 1 if i < 2 else 3, n=512)) for i, b in enumerate((3.0, 2.4, 2.0, 1.4))])
    png('noise', z)
    # window glow gradient & grass blade card
    G = np.zeros((256, 256, 4), np.float32)
    r = np.random.RandomState(9)
    for i in range(70):
        x0, L, b = r.uniform(40, 216), r.uniform(90, 240), r.normal(0, .0016)
        c = np.array([(.30, .24, .12), (.22, .185, .085), (.36, .30, .17), (.17, .16, .07)][r.randint(4)]) ** (1 / 2.2) * r.uniform(.8, 1.1)
        lean = r.normal(0, .18)
        for t in np.arange(0, L, .5):
            w = 3.2 * (1 - t / L) + .4
            cx = x0 + lean * t + b * t * t
            for q in range(int(cx - w), int(cx + w) + 1):
                if 0 <= q < 256:
                    G[int(255 - t), q] = [*(c * (.5 + .5 * t / L)), 1]
    col = G[..., :3].sum((0, 1)) / G[..., 3].sum()
    G[..., :3] = np.where(G[..., 3:] > 0, G[..., :3], col)
    png('grass_card', G)


def png(name, a):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}.png', optimize=True)
    print(name)


def cards():
    """Wheat, sunflowers and reeds for the fields of the other maps (drawn here, own work)."""
    from PIL import ImageDraw
    for nm in ('wheat', 'sunflower', 'reed'):
        S = 1024
        im = Image.new('RGBA', (S, S), {'wheat': (176, 138, 62, 0), 'sunflower': (84, 98, 40, 0), 'reed': (120, 112, 62, 0)}[nm])
        d = ImageDraw.Draw(im)
        q = np.random.RandomState(6)
        sh = lambda c, k: tuple(int(min(255, v * k)) for v in c) + (255,)

        def blade(x, y, a, L, w, c, bend=.3):
            pts = [(x, y)]
            for i in range(8):
                a += bend / 8
                x, y = x + math.cos(a) * L / 8, y + math.sin(a) * L / 8
                pts.append((x, y))
            for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
                d.line((*p0, *p1), fill=c, width=max(2, int(w * (1 - i / 9))))
            return x, y, a
        if nm == 'wheat':
            for i in range(105):
                x = q.uniform(.03, .97) * S
                k = q.uniform(.6, 1.12)
                ex, ey, a = blade(x, S, -math.pi / 2 + q.normal(0, .06), S * q.uniform(.62, .84), 7, sh((186, 150, 74), k), q.normal(0, .25))
                for j in range(9):                                    # the ear with its beard
                    px, py = ex + math.cos(a) * j * 13, ey + math.sin(a) * j * 13
                    for s_ in (-1, 1):
                        d.ellipse((px + s_ * 7 - 7, py - 9, px + s_ * 7 + 7, py + 9), fill=sh((206, 162, 78), k * q.uniform(.85, 1.1)))
                        d.line((px, py, px + s_ * 26 + math.cos(a) * 40, py + math.sin(a) * 60), fill=sh((214, 178, 100), k), width=2)
        elif nm == 'sunflower':
            for i in range(9):
                x = (i + .5) / 9 * S + q.uniform(-20, 20)
                k = q.uniform(.75, 1.1)
                ex, ey, a = blade(x, S, -math.pi / 2, S * q.uniform(.62, .80), 15, sh((86, 104, 44), k), q.normal(0, .12))
                for j in range(6):
                    y = S - (S - ey) * (.22 + j * .13)
                    s_ = 1 if j % 2 else -1
                    L = q.uniform(75, 125)
                    d.polygon([(x, y), (x + s_ * L * .5, y - 42), (x + s_ * L, y + 22), (x + s_ * L * .45, y + 36)], fill=sh((72, 98, 38), k * q.uniform(.75, 1.15)))
                for j in range(20):
                    t = j * math.tau / 20
                    d.polygon([(ex + 24 * math.cos(t - .16), ey + 24 * math.sin(t - .16)), (ex + 66 * math.cos(t), ey + 62 * math.sin(t)), (ex + 24 * math.cos(t + .16), ey + 24 * math.sin(t + .16))], fill=sh((224, 160, 28), k * q.uniform(.85, 1.1)))
                d.ellipse((ex - 32, ey - 30, ex + 32, ey + 30), fill=sh((66, 42, 20), k))
        else:
            for i in range(60):
                x = q.uniform(.05, .95) * S
                k = q.uniform(.55, 1.1)
                L = S * q.uniform(.5, .92)
                ex, ey, a = blade(x, S, -math.pi / 2 + q.normal(0, .10), L, 10, sh([(116, 116, 60), (142, 124, 72), (92, 104, 50)][q.randint(3)], k), q.normal(0, .5))
                if i % 4 == 0:
                    d.rounded_rectangle((ex - 10, ey - 20, ex + 10, ey + 60), 9, fill=sh((84, 52, 28), k))
        im.resize((512, 512), Image.LANCZOS).save(f'{OUT}/{nm}_card.png', optimize=True)
        print(nm + '_card')


def arrays():
    """Stack the five ground sets into texture arrays; the single files are only the source."""
    for k in 'ano':
        W = Image.new('RGB', (N, N * 5))
        for i, n in enumerate(('dirt', 'mud', 'grass', 'rubble', 'cobble')):
            W.paste(Image.open(f'{OUT}/{n}_{k}.jpg'), (0, N * i))
        W.save(f'{OUT}/ground_{k}.jpg', quality=91)
        for n in ('dirt', 'mud', 'grass', 'rubble', 'cobble'):
            os.remove(f'{OUT}/{n}_{k}.jpg')


if __name__ == '__main__':
    for f in sys.argv[1:] or ('dirt', 'mud', 'grass', 'rubble', 'cobble', 'sprites', 'arrays', 'cards'):
        globals()[f]()
