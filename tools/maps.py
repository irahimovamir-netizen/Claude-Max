"""Nine more battlefields: layout, heights, ground masks, light and weather, route checks.

python3 tools/maps.py [map_01 ...] -> data/maps/<id>.json, _h.bin (float32 metres, 1 m step), _s1.png, _s2.png
Same frame as Stalingrad (tools/map_04.py): x east, z south, field 196 x 168 m, first side at x=+80, second at x=-80.
"""
import json, math, os, sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ENV = ROOT + '/assets/models/env/'
X0, Z0, W, D = -120, -100, 240, 200
PLAY = [-104, -84, 92, 84]
BIG = {'izba', 'cottage_a', 'cottage_b', 'church', 'fort', 'hall', 'adobe', 'pillbox', 'house_a', 'house_b', 'house_c', 'house_d', 'factory', 'chimney', 'fountain', 'ship', 'pier', 'bridge', 'gat', 'rail', 'boat'}
FLAT = {'gat', 'rail', 'pier', 'ship', 'bridge'}                       # nothing is levelled for them
TREES = {'spruce', 'pine', 'palm', 'willow', 'oak', 'apple', 'poplar', 'birch', 'snag'}
CRUSH = {'sandbags', 'crates', 'barrels', 'wire', 'pole', 'lamp_post', 'fence', 'haystack'}
zz, xx = np.mgrid[0:D + 1, 0:W + 1].astype(float)
xx += X0
zz += Z0


def noise(seed, beta, lo, hi, n=512):
    q = np.random.RandomState(seed)
    F = np.fft.rfft2(q.normal(size=(n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.rfftfreq(n)[None] * n)
    k[0, 0] = 1
    z = np.fft.irfft2(F * k ** (-beta / 2) * (k >= lo) * (k <= hi), s=(n, n))
    return z / z.std()


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def line_d(P, X=xx, Z=zz):
    """Distance to a polyline."""
    o = np.full(X.shape, 1e9)
    for (ax, az), (bx, bz) in zip(P, P[1:]):
        t = np.clip(((X - ax) * (bx - ax) + (Z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        o = np.minimum(o, np.hypot(X - ax - t * (bx - ax), Z - az - t * (bz - az)))
    return o


def foot(k):
    p = ENV + k + '.json'
    return json.load(open(p)) if os.path.exists(p) else [[-1.5, -1.5, 1.5, 1.5, 1]]


def rect_d(it, f):
    a = math.radians(it['yaw'])
    dx, dz = xx - it['x'], zz - it['z']
    c, s = math.cos(a), math.sin(a)
    lx, lz = (dx * c - dz * s) / it['s'], (dx * s + dz * c) / it['s']
    qx, qz = np.maximum(f[0] - lx, lx - f[2]), np.maximum(f[1] - lz, lz - f[3])
    return (np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)) * it['s']


class Map:
    def __init__(s, id, ru, en, seed, points, note_ru, note_en, year, bases=None):
        s.id, s.ru, s.en, s.year = id, ru, en, year
        s.note = [note_ru, note_en]
        s.r = np.random.RandomState(seed)
        s.seed = seed
        s.items, s.woods, s.fires, s.fields, s.cr = [], [], [], [], []
        s.points = [dict(id=i, x=x, z=z, r=r, ru=a, en=b) for i, x, z, r, a, b in points]
        s.bases = bases or dict(
            ussr=dict(hq=[80, 0, 90], spawn=[69, 0], start=[[71, 1.5], [66, -16], [66, 14], [70, -7]], build=[[76, -24], [76, 24], [86, 13], [86, -13], [60, 15]], guard=[[52, -12, 90], [38.5, -6, 90], [51.5, 28, 90], [44, -21, 90]]),
            germany=dict(hq=[-80, 0, -90], spawn=[-70, 0], start=[[-71, 1.5], [-67, 16], [-67, -14], [-70, -7], [-66, 5], [-66, -20]], build=[[-76, 25], [-78, -26], [-85, 13], [-89, -14], [-63, -15]], guard=[[-55.5, 11.8, -90], [-43, 0, -90], [-55.5, 26.5, -90], [-55, -21, -90]]))
        s.h = np.zeros(xx.shape)
        s.road = np.full(xx.shape, 99.)
        s.cob = np.zeros(xx.shape)
        s.mud = np.zeros(xx.shape)
        s.wet = np.zeros(xx.shape)
        s.rub = np.zeros(xx.shape)
        s.grass = np.ones(xx.shape)
        s.sand = np.zeros(xx.shape)          # bare base layer
        s.water = None
        s.theme = {}

    def put(s, kind, x, z, yaw=0, k=1., h=None):
        s.items.append(dict(k=kind, x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1), s=round(float(k), 3), y=0))
        if h is not None:
            s.items[-1]['h'] = h

    def many(s, rows):
        for r in rows:
            s.put(*r)

    def guard(s, side, i, x, z):
        s.bases[side]['guard'][i][:2] = [x, z]

    def base_props(s, kinds=('crates', 'barrels')):
        """Stores and bags of both camps, positions round the points."""
        for x, z, a in ((72, 10, 20), (75, -9, 0), (-93, 7, 15), (-82, -13, 80)):
            s.put(kinds[0], x, z, a)
        for x, z, a in ((74, 6, 20), (-93, -5, 15), (68, 20, 0), (-72, -18, 0)):
            s.put(kinds[1], x, z, a)
        for x, z, a in ((56, -5, 90), (56, 5, 90), (-60, -5, -90), (-60, 5, -90)):
            s.put('sandbags', x, z, a)

    def bags(s, p, n=3, r=None):
        """Bags on both faces of a point."""
        p = s.points['ABC'.index(p)]
        r = r or p['r'] - 2
        for side in (1, -1):
            for i in range(n):
                a = math.radians((i - (n - 1) / 2) * 38)
                s.put('sandbags', p['x'] + side * r * math.cos(a), p['z'] + r * math.sin(a), 90 * side - side * math.degrees(a))

    def way(s, P, w=3.5, kind='dirt', key=True):
        d = line_d(P) + .35 * noise(s.seed + 50, 2.4, 8, 60)[:D + 1, :W + 1]
        s.road = np.minimum(s.road, d - w)
        if kind == 'cob':
            s.cob = np.maximum(s.cob, sm(w + .6, w - .6, d))
        else:
            s.mud = np.maximum(s.mud, .95 * sm(w + .8, w - 1.0, d))

    def hills(s, amp=.55, seed=None):
        q = seed or s.seed
        s.h += amp * noise(q, 3.2, 2, 14)[:D + 1, :W + 1] + .06 * noise(q + 1, 2, 14, 90)[:D + 1, :W + 1]

    def bump(s, x, z, rx, rz, h, yaw=0):
        a = math.radians(yaw)
        dx, dz = xx - x, zz - z
        u, v = (dx * math.cos(a) - dz * math.sin(a)) / rx, (dx * math.sin(a) + dz * math.cos(a)) / rz
        s.h += h * np.exp(-(u * u + v * v) ** 1.2)

    def ditch(s, P, w, depth, rim=.0):
        d = line_d(P)
        s.h += -depth * sm(w, w * .35, d) + rim * np.exp(-((d - w * 1.25) / (w * .35)) ** 2)
        s.mud = np.maximum(s.mud, .8 * sm(w, w * .4, d))

    def river(s, P, w, level, bed=1.7, bank=5.):
        d = line_d(P) + .9 * noise(s.seed + 7, 3, 3, 14)[:D + 1, :W + 1]
        k = sm(w / 2 + bank, w / 2 - .5, d)
        s.h = s.h * (1 - k) + (level - bed) * k
        s.wet = np.maximum(s.wet, sm(w / 2 + 3, w / 2, d))
        s.mud = np.maximum(s.mud, sm(w / 2 + 2.6, w / 2 + .5, d))
        s.grass *= sm(w / 2 - .5, w / 2 + 1.5, d)
        s.water = level

    def cross(s, x, z, yaw, L=20, w=8.4, h=.1, prop='bridge'):
        """A dam with a bridge on it; yaw 0 = along x."""
        a = math.radians(yaw)
        dx, dz = xx - x, zz - z
        u, v = np.abs(dx * math.cos(a) - dz * math.sin(a)), np.abs(dx * math.sin(a) + dz * math.cos(a))
        k = sm(L / 2 + 5, L / 2 - 1, u) * (v < w / 2 + .6)
        s.h = s.h * (1 - k) + h * k
        s.wet *= 1 - (v < w / 2 + .6) * (u < L / 2 + 3)
        s.dams = getattr(s, 'dams', []) + [(u < L / 2 + 4) & (v < w / 2 + 2)]
        if prop == 'bridge':
            s.put('bridge', x, z, yaw, 1, h)
        if prop == 'gat':
            for t in np.arange(-L / 2 + 4, L / 2, 7.6):
                s.put('gat', x + t * math.cos(a), z - t * math.sin(a), yaw + 90, 1.25)

    # ---- trees
    def free(s, x, z, gap=3.):
        for p in s.points:
            if math.hypot(x - p['x'], z - p['z']) < p['r'] + 1:
                return False
        for b in s.bases.values():
            if math.hypot(x - b['hq'][0], z - b['hq'][1]) < 16 or any(math.hypot(x - q[0], z - q[1]) < 8 for q in b['build'] + b['guard'] + b['start'] + [b['spawn']]):
                return False
        i, j = int(z - Z0), int(x - X0)
        if 0 <= i <= D and 0 <= j <= W:
            if s.road[i, j] < 2.2 or s.wet[i, j] > .5 or s.near[i, j] < gap:
                return False
        return not any(math.hypot(x - t['x'], z - t['z']) < gap for t in s.items if t['k'].split('_')[0] in TREES)

    def grove(s, kinds, x, z, rx, rz, n, gap=3.6, k=(.85, 1.15)):
        for _ in range(n * 6):
            if n <= 0:
                break
            a, q = s.r.uniform(0, 6.283), s.r.uniform() ** .5
            px, pz = x + rx * q * math.cos(a), z + rz * q * math.sin(a)
            if PLAY[0] + 1 < px < PLAY[2] - 1 and PLAY[1] + 1 < pz < PLAY[3] - 1 and s.free(px, pz, gap):
                s.put(kinds[s.r.randint(len(kinds))], px, pz, s.r.uniform(0, 360), s.r.uniform(*k))
                n -= 1

    def belt(s, kinds, n, sides='nsew', k=(.9, 1.35), depth=70):
        """The wood beyond the field: only a picture, drawn in one go."""
        for _ in range(n):
            q = sides[s.r.randint(len(sides))]
            t = s.r.uniform(0, 1) ** 1.6 * depth
            x, z = s.r.uniform(-190, 170), s.r.uniform(-170, 170)
            if q == 'n':
                z = -90 - t
            elif q == 's':
                z = 90 + t
            elif q == 'e':
                x = 98 + t
            else:
                x = -110 - t
            s.woods.append([kinds[s.r.randint(len(kinds))], round(x, 1), round(z, 1), int(s.r.uniform(0, 360)), round(float(s.r.uniform(*k)), 2)])

    def solids(s):
        s.near = np.full(s.h.shape, 99.)
        for it in s.items:
            if it['k'] in BIG and foot(it['k']):
                s.near = np.minimum(s.near, np.min([rect_d(it, f) for f in foot(it['k'])], 0))

    def craters(s, n, smax=4.6):
        t = 0
        while len(s.cr) < n and t < 6000:
            t += 1
            x, z, R = s.r.uniform(-100, 88), s.r.uniform(-80, 80), min(smax, 1.4 * (1 - s.r.uniform()) ** -.5)
            i, j = int(z - Z0), int(x - X0)
            if s.near[i, j] < R + 1 or s.wet[i, j] > .2 or any(math.hypot(x - a, z - b) < (R + q) * 1.2 for a, b, q in s.cr) or math.hypot(x - 80, z) < 14 or math.hypot(x + 88, z) < 14 or any(dm[i, j] for dm in getattr(s, 'dams', [])):
                continue
            s.cr.append((x, z, R))

    def level(s):
        """Flat ground under houses and camps."""
        for it in s.items:
            if it['k'] in BIG and it['k'] not in FLAT and foot(it['k']):
                d = np.min([rect_d(it, f) for f in foot(it['k'])], 0)
                m = d < 1
                lv = s.h[m].mean() if m.any() else 0
                s.h = s.h * sm(0, 7, d) + lv * (1 - sm(0, 7, d))
        for b in s.bases.values():
            d = np.hypot(xx - b['hq'][0], zz - b['hq'][1])
            i = d < 4
            s.h = s.h * sm(6, 15, d) + s.h[i].mean() * (1 - sm(6, 15, d))

    def save(s, grass=1., rub=.75, cob_wear=.5, soot=.5, wet=.8):
        dig = np.zeros_like(s.h)
        for x, z, R in s.cr:
            q = np.hypot(xx - x, zz - z) / R
            s.h += -.26 * R * np.exp(-(q / .62) ** 2.6) + .10 * R * np.exp(-((q - 1.02) / .24) ** 2)
            dig = np.maximum(dig, sm(1.9, .8, q))
        s.h.astype('<f4').tofile(f'{ROOT}/data/maps/{s.id}_h.bin')
        N = 4
        up = lambda a: ndi.zoom(a[:D, :W].astype(float), N, order=1)
        q = s.seed
        n1, n2, n3 = (ndi.zoom(noise(a, b, lo, hi)[:D, :W], N, order=1) for a, b, lo, hi in ((q + 11, 2.4, 6, 200), (q + 12, 2.0, 12, 250), (q + 13, 3, 3, 40)))
        digu, near, sand = up(dig), up(np.minimum(s.near, 60)), up(s.sand)
        cob = np.clip(up(s.cob) + .25 * n1 * up(s.cob), 0, 1) * (1 - digu) * (1 - cob_wear * sm(.4, 1.6, n3 + .3 * n1))
        rb = np.maximum(rub * sm(6.5, .5, near + 1.4 * n1), up(s.rub) * sm(-.8, .8, n1 + up(s.rub)))
        for it in s.items:
            if it['k'].startswith('rubble'):
                rb = np.maximum(rb, sm(7, 3, np.hypot(np.mgrid[0:D * N, 0:W * N][1] / N + X0 - it['x'], np.mgrid[0:D * N, 0:W * N][0] / N + Z0 - it['z']) + n1))
        cob *= 1 - .9 * sm(.35, .75, rb)
        mud = np.clip(up(s.mud) * (1 + .3 * n1) * (1 - cob) + .8 * digu * (1 - sand * .8), 0, 1)
        gra = np.clip(up(s.grass) * sm(-1.3, .2, n1 + .8 * n3 + grass) * min(1, grass), 0, 1) * (1 - mud) * (1 - rb) * (1 - digu) * (1 - cob) * (1 - sand)
        so = np.clip(soot * digu * sm(-1.2, .8, n2) + soot * .6 * sm(5, 0, near + n1) + soot * .35 * sm(.8, 2.2, n3 + .4 * n1), 0, 1)
        wt = np.clip(up(s.wet) + wet * (sm(.9, 1.7, -n3 + .3 * n1) * sm(3, 8, near) * .8 + .6 * digu * sm(.2, 1.2, n1)), 0, 1)
        im = lambda *c: Image.fromarray((np.clip(np.dstack(c), 0, 1) * 255).astype(np.uint8))
        im(cob, rb, gra).save(f'{ROOT}/data/maps/{s.id}_s1.png')
        im(mud, so, wt).save(f'{ROOT}/data/maps/{s.id}_s2.png')
        crush = CRUSH | {i['k'] for i in s.items if i['k'].split('_')[0] in TREES}
        out = dict(id=s.id, ru=s.ru, en=s.en, note=s.note, year=s.year, rect=[X0, Z0, W, D], play=PLAY, points=s.points, bases=s.bases, crush=sorted(crush), big=sorted(BIG), craters=[[round(float(v), 1) for v in c] for c in s.cr], items=s.items, woods=s.woods, fields=s.fields, fires=s.fires, theme=s.theme)
        if s.water is not None:
            out['water'] = s.water
        if getattr(s, 'ice', False):
            out['ice'] = True
        json.dump(out, open(f'{ROOT}/data/maps/{s.id}.json', 'w'), ensure_ascii=False, separators=(',', ':'), default=float)
        return s.check(crush)

    def check(s, crush):
        tall = np.zeros(s.h.shape, bool)
        low = tall.copy()
        for it in s.items:
            if it['k'] in crush:
                continue
            for f in foot(it['k']):
                (tall if f[4] > 1.6 else low)[:] |= rect_d(it, f) < .3
        deep = (s.h < s.water - .35) if s.water is not None and not getattr(s, 'ice', False) else np.zeros_like(tall)
        play = (xx > PLAY[0]) & (xx < PLAY[2]) & (zz > PLAY[1]) & (zz < PLAY[3])
        inf = play & ~(tall | low | deep)
        tank = ndi.distance_transform_edt(play & ~(tall | low | deep)) > 2.4
        ix = lambda x, z: (int(z - Z0), int(x - X0))
        bad = []
        for nm, g in (('inf', inf), ('tank', tank)):
            lab, _ = ndi.label(g)
            a = lab[ix(69, 0)]
            if a == 0 or lab[ix(-70, 0)] != a:
                bad.append(nm + ' bases are not connected')
            for p in s.points:
                q = np.hypot(xx - p['x'], zz - p['z'])
                if not (lab[(q < p['r'] - 3) & g] == a).any():
                    bad.append(f'{nm} cannot reach {p["id"]}')
                l2, k = ndi.label((q > p['r'] + 5) & (q < p['r'] + 7) & (lab == a))
                an = sum((l2 == i + 1).sum() > (8 if nm == 'tank' else 4) for i in range(k))
                if an < 1:
                    bad.append(f'{nm} {p["id"]} closed ring')
                s.gaps = getattr(s, 'gaps', '') + f' {nm[0]}{p["id"]}{an}'
            for b in s.bases.values():
                bad += [f'{nm} spot {q}' for q in b['build'] + b['guard'] + b['start'] if lab[ix(q[0], q[1])] != a]
        v = np.zeros(s.h.shape + (3,), np.uint8) + 90
        sh = np.clip((s.h - np.roll(s.h, 1, 1)) * 120, -40, 40)[..., None]
        v[play] = (150, 140, 120)
        v[tank] = (190, 180, 150)
        v = np.clip(v + sh, 0, 255).astype(np.uint8)
        v[deep] = (40, 80, 130)
        v[low] = (180, 120, 40)
        v[tall] = (60, 30, 20)
        for it in s.items:
            if it['k'].split('_')[0] in TREES:
                i, j = ix(it['x'], it['z'])
                v[max(0, i - 1):i + 2, max(0, j - 1):j + 2] = (50, 110, 50)
        for p in s.points:
            v[np.abs(np.hypot(xx - p['x'], zz - p['z']) - p['r']) < .7] = (40, 90, 220)
        os.makedirs(ROOT + '/build', exist_ok=True)
        Image.fromarray(v).resize((W * 3, D * 3), 0).save(f'{ROOT}/build/{s.id}_plan.png')
        print(s.id, s.en, '| items', len(s.items), 'woods', len(s.woods), '| gaps', s.gaps, '|', 'OK' if not bad else 'BAD ' + '; '.join(bad))
        return bad


ROAD = [(-104, 0), (-60, 0), (-22, 0), (0, 0), (22, 0), (60, 0), (92, 0)]


def flanks(m, n=-50, s=48, w=2.6):
    m.way([(-86, -6), (-72, -26), (-42, n + 6), (0, n), (42, n + 6), (70, -26), (82, -6)], w)
    m.way([(-86, 6), (-72, 28), (-42, s - 4), (0, s), (42, s - 4), (70, 28), (82, 6)], w)


def map_01():
    m = Map('map_01', 'Дюнкерк, 1944', 'Dunkirk, 1944', 101, [('A', 0, -54, 13, 'Пляж', 'Beach'), ('B', 0, 0, 14, 'Дюны', 'Dunes'), ('C', 0, 52, 13, 'Посёлок', 'Village')], 'Широкий пляж, дюны, разбитый посёлок и длинный пирс.', 'A wide beach, dunes, a broken village and a long pier.', 1944)
    m.hills(.25)
    for x, z, a in [(-60, -28, 12), (-30, -26, -8), (28, -28, 10), (58, -29, -10), (-44, 16, 20), (44, 18, -20), (-18, -24, 0), (14, -22, 5), (-24, 22, 40), (26, 24, -30)]:
        m.bump(x, z, 13, 5, 1.9, a)
    m.h += -2.0 * sm(-36, -66, zz) - 3.2 * sm(-74, -96, zz)
    m.way(ROAD, 3.4)
    flanks(m, -44, 50)
    m.way([(0, -84), (0, -50), (0, 0), (0, 40)], 2.4)
    m.many([('cottage_a', -34, 34, 0), ('cottage_b', -16, 34, 90), ('cottage_a', 34, 36, 180), ('cottage_b', 17, 66, 0), ('house_c', -40, 62, 90), ('cottage_b', -18, 70, 180), ('house_d', 42, 64, 20), ('cottage_a', 62, 52, 90), ('cottage_b', -66, 50, 90), ('house_c', 4, 76, 0), ('cottage_b', -50, -8, 0), ('cottage_b', 48, 6, 10),
            ('truck', -28, -52, 80), ('truck', -36, -55, 100), ('truck', -21, -56, 70), ('truck', 24, -58, 95), ('truck', 33, -52, 60), ('truck', 41, -57, 110), ('truck', 14, 16, 30), ('truck', -46, 4.5, 95), ('truck', 27, -9, 80),
            ('boat', -48, -78, 170), ('boat', 52, -80, 15), ('boat', 22, -83, 200), ('hedgehog', -12, -40, 0), ('hedgehog', 12, -38, 40), ('hedgehog', -20, -42, 70), ('hedgehog', 21, -42, 10)])
    for i in range(4):
        m.put('pier', 6 + .2 * i, -78 - i * 16, 0, 1, -3.0 + .4)
    m.many([('ship', -110, -250, 78, 1.2), ('ship', 60, -270, 95, 1.3), ('ship', 170, -230, 60, 1.)])
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    for x, z, a in [(-26, -34, 0), (-22, -34, 5), (26, -34, 0), (30, -34, -5), (-34, 26, 0), (32, 27, 0)]:
        m.put('wire', x, z, a)
    for x in range(-90, 92, 26):
        m.put('pole', x, -8.6, 90)
    m.sand = np.maximum(sm(-10, -30, zz + 4 * noise(5, 3, 2, 12)[:D + 1, :W + 1]), .85 * sm(.6, 1.6, m.h))
    m.wet = sm(-62, -76, zz + 2 * noise(6, 3, 2, 12)[:D + 1, :W + 1])
    m.solids()
    m.level()
    m.water = -3.0
    m.craters(34)
    m.grove(['oak_1', 'apple_1', 'snag_1'], 0, 56, 90, 24, 22)
    m.belt(['oak_1', 'oak_2', 'poplar_1'], 90, 's')
    m.fields = [[-100, -44, 88, -14, 'dune', .5], [-60, 8, 60, 28, 'dune', .35]]
    m.fires = [[-34, 5, 34], [42, 1.5, 64], [-28, 1.5, -52], [24, 1.5, -58], [-90, 9, 92], [90, 8, 96], [60, 12, -262], [-100, 11, -242]]
    m.theme = dict(sun=[-38, -30], sun_col=[1.0, .96, .90], sun_e=2.7, amb=[.62, .67, .74], amb_e=1.45, exposure=1.42, sky=dict(zen=[.26, .33, .42], hor=[.55, .57, .58], glow=[.72, .70, .66], cloud=[.30, .31, .33], lit=[.62, .62, .62], cover=.62),
                   fog=[.56, .58, .60], fog_e=0.7, fog_d=.0017, ground=[[.46, .41, .32, .8], [.25, .22, .18, .5], [.24, .24, .16, .5], [.36, .30, .26, .3], [.30, .29, .27, .3]], grass=[1.25, 1.2, 1.0], water=[.055, .075, .078], foam=1, weather='ash', amount=.35, contrast=1.18, sat=1.1, lut=[[.012, .014, .020], [.212, .219, .228], [.555, .555, .55], [.99, .985, .97]], mini=[[.43, .39, .31], [.24, .32, .36]])
    return m


def map_02():
    m = Map('map_02', 'Брестская крепость, 1941', 'Brest Fortress, 1941', 202, [('A', 0, -52, 13, 'Казармы', 'Barracks'), ('B', 0, 0, 14, 'Двор', 'Yard'), ('C', 0, 60, 13, 'Мост', 'Bridge')], 'Красные кирпичные казармы, арочные ворота, река и мосты.', 'Red brick barracks, arched gates, a river and bridges.', 1941)
    m.guard('ussr', 3, 52, -31)
    m.guard('germany', 2, -58, 20)
    m.hills(.3)
    m.way(ROAD, 4, 'cob')
    m.way([(0, -84), (0, 20), (0, 84)], 3.4, 'cob')
    m.way([(-84, -6), (-66, -40), (-40, -46), (0, -46), (40, -46), (66, -40), (82, -6)], 2.8)
    m.way([(-84, 6), (-66, 22), (-50, 24), (-50, 52), (-20, 60), (20, 60), (50, 52), (50, 24), (66, 22), (82, 6)], 2.8)
    m.river([(-140, 46), (-90, 44), (-50, 38), (0, 35), (50, 38), (92, 44), (140, 46)], 10, -2.2)
    for x, z in ((-50, 38), (0, 35), (50, 38)):
        m.cross(x, z, 90)
    m.many([('fort', -33, -25, 0), ('fort', 33, -25, 0), ('fort', -34, -66, 180), ('fort', 34, -66, 180), ('fort', -27, 17, 180, .82), ('fort', 28, 17, 180, .82), ('fort', 0, -78, 0, .8), ('house_c', -70, 62, 90), ('cottage_a', 70, 62, 90), ('cottage_b', -28, 72, 0), ('cottage_b', 30, 72, 0), ('church', -64, -58, 0, .9),
            ('truck', 16, -8, 60), ('truck', -44, 4.8, 95), ('truck', 24, 52, 20), ('tram', 0, 0, 0, .001)][:-1])
    for x, z, k, a in [(-12, -34, 'rubble_a', 0), (14, -20, 'rubble_b', 40), (-50, -34, 'rubble_a', 80), (52, -18, 'rubble_a', 20), (-46, 24, 'rubble_b', 0), (47, 23, 'rubble_b', 80), (16, -62, 'rubble_a', 100), (-14, -66, 'rubble_b', 0)]:
        m.put(k, x, z, a)
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    m.many([('hedgehog', -20, -6, 0), ('hedgehog', 20, 6, 50), ('hedgehog', -8, 26, 20), ('hedgehog', 8, 25, 60), ('wire', -20, -44, 0), ('wire', 20, -44, 0), ('barrels', 12, -56, 0), ('crates', -9, -58, 30), ('crates', 8, 66, 0)])
    m.solids()
    m.level()
    m.craters(44)
    m.grove(['oak_1', 'oak_2', 'poplar_1'], 0, 66, 90, 16, 20)
    m.grove(['oak_1', 'poplar_2'], 66, -56, 24, 24, 9)
    m.grove(['oak_2', 'poplar_1', 'snag_1'], -78, -56, 22, 24, 9)
    m.grove(['willow_1', 'willow_2'], 0, 48, 95, 5, 9)
    m.belt(['oak_1', 'oak_2', 'poplar_1', 'poplar_2'], 170)
    m.fires = [[-33, 7, -25], [33, 7, -25], [-34, 8, -66], [28, 6, 17], [-64, 9, -58], [70, 5, 62], [-70, 6, 62], [16, 1.6, -8]]
    m.theme = dict(sun=[-15, 78], sun_col=[1.0, .84, .68], sun_e=3.1, amb=[.56, .62, .72], amb_e=1.45, exposure=1.5, sky=dict(zen=[.20, .28, .42], hor=[.58, .52, .50], glow=[1.0, .70, .46], cloud=[.30, .24, .26], lit=[.92, .70, .56], cover=.42),
                   fog=[.58, .52, .48], fog_e=.75, fog_d=.0018, ground=[[.36, .25, .18, .35], [.27, .19, .14, .3], [.20, .23, .11, .5], [.40, .20, .14, .55], [.33, .28, .25, .3]], grass=[.95, 1.1, .75], water=[.045, .068, .080], weather='dust', amount=.5, contrast=1.13, sat=1.04, lut=[[.011, .014, .020], [.208, .216, .226], [.566, .548, .522], [1.0, .975, .93]], mini=[[.30, .23, .17], [.16, .22, .26]])
    return m


def map_03():
    m = Map('map_03', 'Под Москвой, 1941', 'Near Moscow, 1941', 303, [('A', 0, -52, 13, 'Опушка', 'Forest edge'), ('B', 0, 0, 14, 'Деревня', 'Village'), ('C', 0, 52, 13, 'Река', 'River')], 'Деревня под снегом, ельник, замёрзшая река, метель.', 'A village under snow, spruce forest, a frozen river, a blizzard.', 1941)
    m.guard('ussr', 3, 55, -22)
    m.hills(.6)
    m.river([(-140, 70), (-70, 64), (-30, 40), (20, 38), (60, 58), (140, 66)], 11, -.85, .0, 7)
    m.ice = True
    m.way(ROAD, 3.4)
    flanks(m, -46, 52)
    m.way([(0, -84), (0, 0), (0, 84)], 2.4)
    m.many([('izba', -22, -14, 0), ('izba', -24, 15, 180), ('izba', 22, -15, 0), ('izba', 24, 14, 180), ('izba', -41, -16, 5), ('izba', 41, -18, 0), ('izba', -44, 17, 175), ('izba', 45, 16, 180), ('house_d', -8, -27, 20), ('izba', 14, -32, 90), ('izba', -26, -36, 90), ('house_d', 30, 32, 0), ('church', 48, -58, 0, .85), ('izba', -58, -48, 30), ('izba', 60, 66, 10), ('izba', -56, 40, -10)])
    for x, z, a in [(-14, -10.5, 0), (-31, -9.5, 0), (13, -10, 0), (31, -10, 0), (-33, 10, 0), (-15, 10.5, 0), (14, 9.8, 0), (34, 10, 0), (-31, 22, 90), (31, 20, 90), (-49, -10, 0), (50, 10, 0)]:
        m.put('fence', x, z, a)
    m.many([('haystack', 12, 27, 0), ('haystack', -13, 30, 0), ('haystack', 36, -34, 0), ('haystack', -50, 28, 0), ('truck', -47, 4.2, 95), ('truck', 27, -5, 70), ('truck', 10, 60, 30), ('hedgehog', -17, -4, 0), ('hedgehog', 17, 4, 40), ('hedgehog', -17, 5, 60), ('hedgehog', 17, -5, 10), ('crates', 7, -56, 0), ('barrels', -8, -48, 0), ('wire', -24, -46, 0), ('wire', 24, -46, 0), ('wire', -24, 58, 0), ('wire', 24, 58, 0)])
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    for x in range(-94, 92, 26):
        m.put('pole', x, -7.6, 90)
    m.solids()
    m.level()
    m.craters(32)
    f = ['spruce_1', 'spruce_2', 'pine_1', 'birch_1', 'spruce_1']
    m.grove(f, 0, -72, 95, 11, 34)
    m.grove(f, -50, -62, 20, 18, 10)
    m.grove(f, 22, -58, 10, 10, 5)
    m.grove(['birch_1', 'birch_2', 'spruce_2'], 0, 74, 95, 9, 26)
    m.belt(['spruce_1', 'spruce_2', 'pine_1', 'pine_2', 'birch_2'], 420)
    m.fires = [[-8, 1, -27], [30, 1, 32], [-22, 4.5, -14], [48, 8, -58], [10, 1.5, 60], [-90, 4, -40]]
    m.theme = dict(sun=[-17, -52], sun_col=[.86, .90, 1.0], sun_e=2.0, amb=[.50, .60, .78], amb_e=1.25, exposure=1.22, sky=dict(zen=[.30, .37, .48], hor=[.60, .66, .73], glow=[.88, .78, .70], cloud=[.36, .41, .49], lit=[.74, .76, .80], cover=.7),
                   fog=[.62, .69, .78], fog_e=.8, fog_d=.0032, snow=.95, grass=[1.0, .95, .85], ground=[[.24, .20, .17, .3], [.30, .28, .27, .55], [.30, .27, .20, .5], [.30, .26, .24, .3], [.3, .3, .3, .3]], water=[.10, .16, .20], ice=1, weather='snow', amount=1.0, contrast=1.10, sat=.95, lut=[[.010, .015, .028], [.196, .216, .246], [.540, .555, .58], [.985, .99, 1.0]], mini=[[.62, .66, .71], [.42, .54, .62]], lamps=1)
    return m


def map_05():
    m = Map('map_05', 'Эль-Аламейн, 1942', 'El Alamein, 1942', 505, [('A', 0, -54, 13, 'Гряда', 'Ridge'), ('B', 0, 0, 14, 'Колодец', 'Well'), ('C', 0, 52, 13, 'Окопы', 'Trenches')], 'Каменистая пустыня, низкая гряда, окопы, колодец с пальмами.', 'Stony desert, a low ridge, trenches, a well with palms.', 1942)
    m.hills(.75)
    m.bump(0, -58, 62, 13, 3.4)
    m.bump(-58, 56, 26, 9, 2.0, 15)
    m.bump(58, 58, 26, 9, 2.0, -15)
    m.way(ROAD, 3.2)
    flanks(m, -44, 46)
    for q in (-1, 1):
        m.ditch([(q * 17, 36), (q * 14, 44), (q * 19, 51), (q * 15, 58), (q * 18, 67)], 1.5, 1.1, .35)
        m.ditch([(q * 34, -20), (q * 31, -8), (q * 35, 6), (q * 32, 20)], 1.4, 1.0, .35)
    m.many([('adobe', -21, -15, 0), ('adobe', 22, 16, 180), ('adobe', 21, -19, 90), ('adobe', -22, 20, -90), ('well', 0, 0, 0), ('adobe', -50, -34, 30), ('adobe', 52, -38, 200),
            ('truck', -43, 4, 95), ('truck', 44, -5, 85), ('truck', 12, 40, 10), ('truck', -26, -44, 130), ('truck', 48, 40, 20)])
    q = np.random.RandomState(5)
    for _ in range(300):
        x, z = q.uniform(-100, 88), q.uniform(-80, 80)
        if sum(i['k'].startswith('rock') for i in m.items) >= 38:
            break
        if min(math.hypot(x - p['x'], z - p['z']) - p['r'] for p in m.points) < 2 or min(math.hypot(x - i['x'], z - i['z']) for i in m.items) < 11 or abs(z) < 7 or abs(x) > 54 and abs(z) < 34 or m.road[int(z - Z0), int(x - X0)] < 3:
            continue
        m.put('rock_a' if q.uniform() < .4 else 'rock_b', x, z, q.uniform(0, 360), q.uniform(.7, 1.3))
    for x, z, a in [(-26, 34, 90), (-26, 42, 95), (26, 34, 90), (26, 42, 85), (-41, -14, 90), (41, -14, 90), (-41, 12, 90), (41, 12, 90), (-16, -40, 0), (16, -40, 0), (-24, -62, 90), (24, -62, 90)]:
        m.put('wire', x, z, a)
    m.many([('barrels', -9, -58, 0), ('crates', 8, -50, 20), ('crates', 6, 56, 0), ('barrels', -6, 47, 40), ('barrels', 11, 10, 0), ('crates', -11, 9, 30)])
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    m.sand[:] = 1
    m.sand *= 1 - .9 * sm(1.2, 1.9, noise(77, 3, 3, 20)[:D + 1, :W + 1])
    m.rub = .55 * sm(.9, 2.2, m.h) + .3 * sm(1.0, 2.0, noise(78, 2.6, 4, 40)[:D + 1, :W + 1])
    m.solids()
    m.level()
    m.craters(40)
    m.grove(['palm_1', 'palm_2'], -8, 9, 14, 12, 0)
    for x, z in ((-7, 8), (8, 7), (-6, -9), (9, -8), (-13, 3), (13, -3), (3, 13), (-3, -14), (-29, -8), (30, 10), (-32, 24), (33, -24), (16, 27), (-15, -27)):
        m.put(('palm_1', 'palm_2')[(x + z) % 2], x, z, x * 37 % 360, .9 + .02 * (x % 9))
    m.belt(['palm_1', 'palm_2'], 14, 'ew')
    m.woods += [['rock_a', round(float(q.uniform(-190, 170)), 1), round(float(q.choice([-1, 1]) * q.uniform(92, 150)), 1), int(q.uniform(0, 360)), round(float(q.uniform(1.2, 3.4)), 2)] for _ in range(46)]
    m.fires = [[-21, 3, -15], [27, 1.5, -6], [-26, 1.5, -44], [48, 1.5, 40], [52, 3, -38], [-100, 2, 90], [96, 2, -92]]
    m.theme = dict(sun=[-17, 78], sun_col=[1.0, .83, .64], sun_e=3.2, amb=[.58, .64, .78], amb_e=1.4, exposure=1.42, sky=dict(zen=[.17, .24, .40], hor=[.70, .56, .46], glow=[1.0, .72, .46], cloud=[.36, .31, .33], lit=[.98, .74, .56], cover=.30, stars=1),
                   fog=[.66, .56, .46], fog_e=.7, fog_d=.0018, ground=[[.50, .36, .23, .85], [.40, .29, .19, .7], [.4, .32, .2, .6], [.46, .36, .26, .65], [.4, .33, .25, .5]], grass=[1.3, 1.1, .8], weather='sand', amount=.7, contrast=1.12, sat=1.05, lut=[[.012, .013, .018], [.210, .215, .220], [.570, .555, .520], [1.0, .98, .93]], mini=[[.50, .39, .28], [.2, .3, .35]], bricks=[[.42, .33, .24], [.36, .29, .22]])
    return m


def map_06():
    m = Map('map_06', 'Прохоровка, 1943', 'Prokhorovka, 1943', 606, [('A', 0, -54, 13, 'Сад', 'Orchard'), ('B', 0, 0, 14, 'Станция', 'Station'), ('C', 0, 52, 13, 'Хутор', 'Farmstead')], 'Пшеница и подсолнухи, железная дорога, овраги, сады.', 'Wheat and sunflowers, a railway, gullies, orchards.', 1943)
    m.hills(.95)
    m.way(ROAD, 3.6)
    flanks(m, -44, 46, 3.0)
    m.ditch([(-40, -84), (-37, -60), (-44, -34), (-38, -14)], 6, 1.7)
    m.ditch([(40, 84), (37, 60), (44, 34), (38, 14)], 6, 1.7)
    for i in range(-7, 8):
        m.put('rail', 11, i * 12, 0)
    m.h = m.h * sm(3, 10, np.abs(xx - 11)) + (1 - sm(3, 10, np.abs(xx - 11))) * ndi.uniform_filter1d(m.h, 60, axis=0)
    m.many([('wagon', 11, -25, 0), ('wagon', 11, -33.4, 0), ('wagon', 11, 28, 0), ('wagon', 11, 66, 0), ('house_c', -12, 19, 180), ('izba', -10, -21, 90), ('izba', -20, 42, 0), ('izba', 26, 58, 90), ('izba', -20, 68, 180), ('house_d', 25, 40, 0), ('izba', -26, -66, 0), ('izba', 28, -70, 0), ('izba', 64, 58, 30), ('izba', -66, -56, 20),
            ('truck', 26, -5, 100), ('truck', -30, 5, 80), ('truck', -60, 50, 30), ('truck', 58, -50, 200), ('haystack', -58, 36, 0), ('haystack', -52, 42, 0), ('haystack', 56, -36, 0), ('haystack', 50, -42, 0), ('haystack', -66, -34, 0), ('haystack', 70, 40, 0), ('crates', 5, 9, 0), ('barrels', -7, -10, 0), ('crates', -6, 56, 0)])
    for x, z, a in [(-26, 48, 90), (-20, 36, 0), (-14, 36, 0), (20, 66, 0), (-24, -44, 0), (-18, -44, 0), (22, -44, 0), (28, -44, 0)]:
        m.put('fence', x, z, a)
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    m.solids()
    m.level()
    m.craters(44)
    for i in range(7):
        for j in range(4):
            for sx in (-1, 1):
                x, z = sx * (18 + i * 6.2), -78 + j * 6.4
                if m.free(x, z, 3):
                    m.put(('apple_1', 'apple_2')[(i + j) % 2], x, z, i * 77 + j * 41, 1 + .04 * ((i * 3 + j) % 5))
    for x in range(-96, 92, 13):
        for z in (-9, 9.5):
            if m.free(x, z, 3) and abs(x) > 24:
                m.put(('poplar_1', 'poplar_2')[x % 2], x, z, x * 7, .95)
    m.belt(['poplar_1', 'poplar_2', 'oak_1', 'apple_1'], 130)
    m.fields = [[-100, 22, -28, 82, 'wheat', 1], [22, 12, 88, 56, 'wheat', 1], [-98, -80, -52, -24, 'sunflower', 1], [48, -80, 88, -24, 'wheat', 1], [-190, -160, 160, -88, 'wheat', .5], [-190, 88, 160, 160, 'wheat', .5]]
    m.fires = [[-12, 6, 19], [25, 1.5, 40], [11, 3, -25], [26, 1.5, -5], [58, 1.5, -50], [-60, 1.5, 50], [-80, 2, 90], [80, 2, -92]]
    m.theme = dict(sun=[-47, -40], sun_col=[1.0, .95, .86], sun_e=3.3, amb=[.60, .66, .74], amb_e=1.35, exposure=1.28, sky=dict(zen=[.24, .36, .52], hor=[.64, .66, .64], glow=[.95, .90, .78], cloud=[.48, .50, .52], lit=[.92, .91, .86], cover=.40),
                   fog=[.62, .63, .60], fog_e=.8, fog_d=.0015, ground=[[.30, .23, .155, .4], [.26, .20, .14, .4], [.27, .25, .10, .6], [.34, .28, .23, .3], [.3, .3, .3, .3]], grass=[1.35, 1.25, .85], weather='dust', amount=.8, contrast=1.12, sat=1.06, lut=[[.010, .013, .018], [.206, .216, .216], [.565, .558, .525], [1.0, .99, .95]], mini=[[.36, .31, .18], [.2, .3, .35]])
    return m


def map_07():
    m = Map('map_07', 'Омаха-Бич, 1944', 'Omaha Beach, 1944', 707, [('A', -2, -54, 13, 'Северный дот', 'North bunker'), ('B', 0, 0, 14, 'Посёлок', 'Village'), ('C', -2, 52, 13, 'Южный дот', 'South bunker')], 'Мокрый песок, ежи, крутой обрыв, доты наверху и катера в прибое.', 'Wet sand, hedgehogs, a steep bluff, bunkers on top, craft in the surf.', 1944)
    m.hills(.45)
    e = xx + 3.5 * noise(71, 3, 2, 12)[:D + 1, :W + 1]
    m.h = m.h * sm(60, 20, xx) + 5.2 * sm(46, 22, e) + 1.6 * sm(92, 50, xx) - .9
    for z in (-28, 0, 28):                                           # draws: easy ways up
        k = np.exp(-((zz - z) / 8) ** 2) * sm(6, 20, xx) * sm(66, 46, xx)
        m.h += k * (-.9 + 5.2 * sm(60, 6, xx) + 1.0 - m.h) * .9
    m.h -= 3.4 * sm(90, 112, xx)
    m.way([(-104, 0), (-40, 0), (0, 0), (30, 0), (52, 0), (70, 0)], 3.2)
    m.way([(-86, -6), (-60, -36), (-20, -46), (10, -42), (34, -28), (58, -24), (80, -8)], 2.6)
    m.way([(-86, 6), (-60, 34), (-20, 44), (10, 42), (34, 28), (58, 24), (80, 8)], 2.6)
    m.many([('pillbox', 16, -58, -90), ('pillbox', 16, 57, -90), ('pillbox', 17, -16, -90), ('pillbox', 17, 15, -90), ('cottage_a', -20, -16, 0), ('cottage_b', -21, 16, 180), ('cottage_b', -2, 23, 90), ('cottage_a', -40, 17, 180), ('cottage_b', -40, -19, 0), ('church', -54, -54, 0, .85), ('cottage_a', -30, 62, 0), ('cottage_b', -26, -66, 0), ('cottage_b', -56, 58, 40), ('house_c', -4, -26, 0),
            ('boat', 97, -34, -86), ('boat', 95, 34, -95), ('boat', 99, -58, -80), ('boat', 98, 60, -92), ('boat', 103, 8, -90), ('boat', 108, -14, -100), ('boat', 118, 40, -85), ('boat', 122, -46, -92), ('truck', -46, 4, 90), ('truck', 62, 44, 30), ('truck', 58, -46, 70)])
    q = np.random.RandomState(8)
    for z in range(-76, 80, 9):
        for x in (52, 62):
            zz_ = z + q.uniform(-2, 2) + (4.5 if x == 62 else 0)
            if min(abs(zz_), abs(zz_ - 25), abs(zz_ + 25)) > 6.5 and abs(zz_) > 20 and all(math.hypot(x - g[0], zz_ - g[1]) > 7 for b in m.bases.values() for g in b['guard'] + b['build']):
                m.put('hedgehog', x + q.uniform(-1.5, 1.5), zz_, q.uniform(0, 360), 1.15)
    for z in (-72, -66, -46, -40, -34, 34, 40, 46, 66, 72):
        m.put('wire', 40, z, 90)
    m.many([('ship', 240, -70, 10, 1.3), ('ship', 275, 30, -12, 1.4), ('ship', 230, 130, 20, 1.1), ('ship', 300, -170, 0, 1.4), ('crates', -8, -58, 0), ('crates', -8, 57, 0), ('barrels', 5, 60, 0), ('barrels', -9, 9, 0), ('crates', 8, -9, 30)])
    m.base_props()
    for p in 'ABC':
        m.bags(p, 3)
    m.sand = sm(30, 46, e)
    m.rub = .8 * np.exp(-((e - 48) / 3.5) ** 2)
    m.wet = sm(64, 84, xx + 3 * noise(72, 3, 2, 14)[:D + 1, :W + 1])
    m.solids()
    m.level()
    m.water = -2.6
    m.craters(48)
    m.grove(['oak_1', 'oak_2', 'apple_1', 'snag_2'], -56, 0, 44, 80, 34)
    m.belt(['oak_1', 'oak_2', 'apple_1'], 130, 'w')
    m.fires = [[16, 3, -16], [-20, 6, -16], [62, 1.5, 44], [97, 2, -34], [-54, 9, -54], [-40, 5, 17], [275, 14, 30]]
    m.theme = dict(sun=[-34, 60], sun_col=[.98, .97, .95], sun_e=2.1, amb=[.60, .66, .72], amb_e=1.5, exposure=1.40, sky=dict(zen=[.21, .26, .32], hor=[.47, .53, .58], glow=[.66, .70, .74], cloud=[.20, .23, .27], lit=[.56, .61, .66], cover=.75),
                   fog=[.54, .58, .60], fog_e=.8, fog_d=.0021, ground=[[.36, .32, .26, .8], [.24, .22, .19, .5], [.19, .23, .13, .5], [.33, .33, .33, .6], [.3, .3, .3, .4]], grass=[.9, 1.1, .8], water=[.045, .070, .080], foam=1, weather='rain', amount=.7, contrast=1.18, sat=1.08, lut=[[.010, .014, .019], [.205, .216, .226], [.555, .553, .545], [.99, .99, .97]], mini=[[.36, .34, .29], [.20, .30, .36]], bricks=[[.36, .36, .36], [.30, .29, .27]])
    return m


def map_08():
    m = Map('map_08', 'Беларусь, 1944', 'Belarus, 1944', 808, [('A', 0, -52, 13, 'Гать', 'Log road'), ('B', 0, 0, 14, 'Мост', 'Bridge'), ('C', 0, 52, 13, 'Лесник', 'Forester')], 'Болота, гати, сосны и ивы, туман над водой.', 'Swamps, log roads, pines and willows, fog over the water.', 1944)
    m.guard('ussr', 3, 52, -22)
    m.guard('ussr', 1, 46, 7)
    m.hills(.5)
    lv = -1.5
    m.river([(4, -140), (-3, -84), (-2, -70), (24, -30), (20, 0), (22, 28), (4, 74), (-2, 140)], 7, lv, 1.3, 5)
    for x, z, rx, rz in [(-34, -24, 12, 8), (-32, 30, 11, 8), (48, -40, 9, 8), (52, 48, 10, 7), (-62, -58, 13, 7), (-60, 56, 13, 7), (30, -66, 9, 6)]:
        d = np.hypot((xx - x) / rx, (zz - z) / rz) + .22 * noise(int(abs(x * 7)), 3, 3, 18)[:D + 1, :W + 1]
        k = sm(1.45, .75, d)
        m.h = m.h * (1 - k) + (lv - 1.0) * k
        m.wet = np.maximum(m.wet, sm(1.5, 1.05, d))
        m.grass *= sm(.9, 1.1, d)
    m.way(ROAD, 3.0)
    flanks(m, -45, 46, 2.4)
    m.cross(20.5, 0, 0, 20, 8.4, .1, 'gat')
    m.cross(15, -45, 0, 20, 8, .1, 'gat')
    m.cross(16, 46, 0, 20, 8, .1, 'gat')
    m.many([('fence', 20.5, -5.2, 0), ('fence', 20.5, 5.4, 0), ('izba', -14, 66, 0), ('izba', -20, -16, 90), ('izba', -21, 14, 90), ('house_d', -14, -34, 10), ('izba', 42, 24, 200), ('izba', -46, -40, 30), ('house_d', 36, -18, 0, .8), ('izba', 60, 70, 0),
            ('truck', -44, 4, 95), ('truck', 36, -4, 80), ('truck', -9, 40, 20), ('crates', -8, -46, 0), ('barrels', 7, -58, 0), ('crates', -5, 8, 0), ('barrels', 8, 57, 0), ('haystack', -30, 64, 0), ('haystack', 36, 34, 0)])
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    m.solids()
    m.level()
    m.craters(24, 3.4)
    p, w = ['pine_1', 'pine_2', 'pine_1', 'birch_1', 'spruce_1'], ['willow_1', 'willow_2', 'birch_2']
    m.grove(p, 0, -74, 95, 9, 26)
    m.grove(p, 0, 74, 95, 9, 24)
    m.grove(p, -46, -8, 16, 60, 12)
    m.grove(p, 46, 4, 12, 60, 12)
    m.grove(w, 14, 0, 30, 70, 14, 4)
    m.grove(w, -34, 0, 16, 50, 8, 4)
    m.belt(['pine_1', 'pine_2', 'spruce_1', 'birch_1', 'birch_3'], 420)
    m.fields = [[-104, -84, 92, 84, 'reed', .5]]
    m.fires = [[-14, 1, -34], [44, 1, -20], [36, 1.5, -4], [-90, 3, -88], [92, 2, 90]]
    m.theme = dict(sun=[-24, 64], sun_col=[1.0, .93, .80], sun_e=2.9, amb=[.58, .64, .68], amb_e=1.65, exposure=1.46, sky=dict(zen=[.32, .40, .44], hor=[.60, .65, .62], glow=[.86, .82, .68], cloud=[.42, .46, .46], lit=[.76, .78, .72], cover=.60),
                   fog=[.62, .66, .66], fog_e=.8, fog_d=.0015, mist=1, ground=[[.17, .14, .09, .4], [.12, .10, .07, .5], [.155, .165, .08, .6], [.25, .22, .17, .3], [.3, .3, .3, .3]], grass=[.85, 1.05, .65], water=[.030, .040, .026], weather='fog', amount=.8, contrast=1.18, sat=1.12, lut=[[.010, .014, .017], [.204, .217, .218], [.553, .560, .535], [1.0, .99, .95]], mini=[[.21, .25, .14], [.13, .20, .20]])
    return m


def map_09():
    m = Map('map_09', 'Бастонь, 1944', 'Bastogne, 1944', 909, [('A', 0, -54, 13, 'Ельник', 'Spruce wood'), ('B', 0, 0, 15, 'Площадь', 'Square'), ('C', 0, 52, 13, 'Ферма', 'Farm')], 'Каменный городок с церковью, ельник, окопы в снегу, сумерки.', 'A stone town with a church, spruce wood, foxholes in the snow, dusk.', 1944)
    m.guard('ussr', 3, 55, -22)
    m.hills(.7)
    m.way(ROAD, 4, 'cob')
    m.way([(0, -84), (0, 84)], 3.6, 'cob')
    flanks(m, -46, 46)
    d = np.maximum(np.abs(xx) - 16, np.abs(zz) - 15)
    m.cob = np.maximum(m.cob, sm(1, -1, d))
    m.road = np.minimum(m.road, d)
    m.many([('church', -24, -30, 0), ('cottage_a', 26, -20, 0), ('cottage_b', -24, 21, 180), ('cottage_a', 25, 22, 180), ('cottage_a', -44, -14, 0), ('cottage_b', 42, -15, 0), ('cottage_a', -42, 16, 180), ('cottage_b', 42, 17, 180), ('house_c', 14, -36, 90), ('cottage_b', -9, -33, 90), ('cottage_b', 12, 37, 90), ('cottage_a', -13, 36, 90), ('well', 0, 0, 0),
            ('cottage_a', 26, 62, 0), ('cottage_b', -26, 62, 0), ('house_d', -40, 44, 0), ('cottage_b', 60, -52, 40), ('cottage_b', -62, 54, 20), ('truck', -28, 4.5, 90), ('truck', 32, -4.5, 90), ('truck', 5, 28, 10), ('truck', 48, 50, 60), ('haystack', 14, 62, 0), ('haystack', 20, 47, 0), ('crates', 8, 8, 0), ('barrels', -9, -8, 0), ('crates', -7, -58, 0), ('barrels', 7, 58, 0), ('hedgehog', -19, 8, 0), ('hedgehog', 19, -8, 30), ('hedgehog', -19, -7, 0), ('hedgehog', 19, 8, 30)])
    for x, z, k in [(-36, -26, 'rubble_a'), (36, 26, 'rubble_a'), (20, -33, 'rubble_b'), (-34, 24, 'rubble_b')]:
        m.put(k, x, z, x)
    for x in (-60, -34, 34, 58):
        m.put('lamp_post', x, 6.6, 0)
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    for x, z, a in [(-22, -46, 0), (22, -46, 0), (-24, 52, 90), (24, 52, 90)]:
        m.put('wire', x, z, a)
    m.solids()
    m.level()
    m.craters(40, 3.8)
    f = ['spruce_1', 'spruce_2', 'spruce_1', 'spruce_2', 'pine_2']
    m.grove(f, 0, -72, 95, 11, 38)
    m.grove(f, -52, -56, 24, 16, 12)
    m.grove(f, 40, -58, 18, 14, 9)
    m.grove(f + ['oak_1'][:0], 0, 76, 95, 7, 20)
    m.belt(['spruce_1', 'spruce_2'], 420)
    m.fires = [[26, 6, -20], [-42, 6, 16], [-40, 1, 44], [48, 1.5, 50], [-24, 12, -21], [90, 3, -90], [-28, 1.5, 4.5]]
    m.theme = dict(sun=[-13, -66], sun_col=[1.0, .82, .72], sun_e=1.8, amb=[.52, .58, .76], amb_e=1.45, exposure=1.32, sky=dict(zen=[.20, .24, .38], hor=[.56, .49, .56], glow=[.95, .58, .48], cloud=[.28, .29, .40], lit=[.78, .56, .58], cover=.60),
                   fog=[.50, .50, .62], fog_e=.8, fog_d=.0034, snow=.85, grass=[1.0, .95, .85], ground=[[.24, .20, .17, .3], [.29, .27, .26, .55], [.30, .27, .20, .5], [.30, .28, .27, .4], [.3, .3, .3, .3]], weather='snow', amount=.45, contrast=1.10, sat=1.0, lut=[[.011, .014, .025], [.204, .213, .240], [.552, .546, .555], [1.0, .98, .96]], mini=[[.52, .54, .62], [.2, .3, .35]], lamps=1)
    return m


def map_10():
    m = Map('map_10', 'Берлин, 1945', 'Berlin, 1945', 1010, [('A', 0, -40, 13, 'Большое здание', 'Great hall'), ('B', 0, 4, 14, 'Площадь', 'Square'), ('C', 0, 60, 13, 'За каналом', 'Over the canal')], 'Широкая площадь в воронках, канал, мосты, здание с колоннами.', 'A wide cratered square, a canal, bridges, a building with columns.', 1945)
    m.guard('germany', 2, -58, 26)
    m.hills(.3)
    m.way(ROAD, 5.5, 'cob')
    m.way([(0, -40), (0, 84)], 5, 'cob')
    m.way([(-50, -84), (-50, 84)], 4, 'cob')
    m.way([(50, -84), (50, 84)], 4, 'cob')
    m.way([(-92, 62), (92, 62)], 3.6, 'cob')
    d = np.maximum(np.abs(xx) - 40, np.abs(zz + 14) - 32)
    m.cob = np.maximum(m.cob, sm(1, -1, d))
    m.road = np.minimum(m.road, d)
    m.river([(-140, 37), (140, 37)], 9, -2.6, 1.7, 1.6)
    m.mud *= .5
    for x in (-50, 0, 50):
        m.cross(x, 37, 90)
    m.many([('hall', 0, -66, 0), ('house_a', -70, -46, 90), ('house_b', 70, -46, 90), ('house_a', -30, -78, 0, .01), ('house_b', -66, 73, 0, .9), ('house_c', -26, 74, 0), ('house_a', 28, 75, 0), ('house_c', 70, 74, 0), ('house_b', -36, 22, 180, .9), ('house_b', 34, 22, 180, .9), ('chimney', -96, -70, 0), ('house_c', -32, 51, 180, .85), ('house_c', 26, 51, 180, .85)])
    m.items = [i for i in m.items if i['s'] > .1]
    m.many([('tram', -22, -2, 20), ('tram', 23, 10, 20), ('truck', 14, -18, 35), ('truck', -44, 6, 95), ('truck', 44, -14, 10), ('truck', -15, 15, 70), ('truck', 14, 48, 0)])
    for x, z, a in [(-20, -14, 0), (-14, -20, 40), (20, -12, 10), (17, -4, 60), (-22, 8, 20), (22, 16, 70), (-8, 24, 0), (8, 25, 45), (-30, -28, 0), (30, -28, 30), (-56, -14, 0), (56, 18, 0)]:
        m.put('hedgehog', x, z, a)
    for x, z, k, a in [(-24, -46, 'rubble_a', 0), (25, -48, 'rubble_a', 60), (-30, 10, 'rubble_b', 0), (31, 9, 'rubble_a', 100), (-60, -28, 'rubble_a', 0), (60, -30, 'rubble_b', 0), (-16, 68, 'rubble_b', 0), (15, 72, 'rubble_a', 0), (-42, -58, 'rubble_a', 30), (42, -60, 'rubble_b', 0)]:
        m.put(k, x, z, a)
    for x in (-34, -12, 12, 34):
        m.put('lamp_post', x, -8, 90 * (x % 4))
    m.base_props()
    for p in 'ABC':
        m.bags(p)
    m.many([('crates', -8, -34, 0), ('barrels', 9, -46, 0), ('crates', 8, 66, 0), ('barrels', -8, 55, 0), ('wire', -26, -32, 0), ('wire', 26, -32, 0), ('wire', -30, 0, 90), ('wire', 30, 0, 90)])
    m.grass *= .25
    m.rub = .5 * sm(.6, 1.8, noise(99, 2.6, 4, 30)[:D + 1, :W + 1])
    m.solids()
    m.level()
    m.craters(72, 5.2)
    m.grove(['snag_1', 'snag_2'], 0, -20, 46, 22, 14, 6)
    m.grove(['snag_1', 'snag_2', 'oak_1'], 0, 64, 90, 12, 12, 5)
    for x, z, k, a in [(-90, -95, 'house_a', 0), (-55, -96, 'house_b', 0), (30, -97, 'house_a', 180), (62, -95, 'house_c', 0), (-70, 97, 'house_a', 180), (-30, 98, 'house_b', 0), (40, 98, 'house_c', 180), (72, 97, 'house_b', 0), (-116, -50, 'house_c', 90), (-117, 24, 'house_b', 90), (-117, 66, 'house_a', 90), (110, -50, 'house_a', 90), (110, 60, 'house_b', 90), (112, -10, 'house_c', 90), (-5, -98, 'house_b', 0)]:
        m.put(k, x, z, a)
    m.fires = [[-14, 9, -62], [12, 10, -64], [0, 13, -66], [-70, 8, -46], [70, 7, -46], [-36, 6, 22], [34, 7, 22], [28, 8, 75], [-66, 7, 73], [-22, 1.6, -2], [14, 1.5, -18], [-90, 9, -95], [30, 9, -97], [110, 9, -50], [-117, 9, 66], [40, 8, 98]]
    m.theme = dict(sun=[-22, 48], sun_col=[1.0, .80, .62], sun_e=2.1, amb=[.52, .55, .62], amb_e=1.55, exposure=1.50, sky=dict(zen=[.17, .17, .19], hor=[.42, .34, .29], glow=[.98, .60, .32], cloud=[.12, .11, .11], lit=[.50, .34, .25], cover=.72),
                   fog=[.42, .36, .32], fog_e=.75, fog_d=.0026, ground=[[.24, .21, .18, .4], [.20, .18, .16, .5], [.2, .2, .12, .4], [.33, .28, .24, .4], [.29, .28, .27, .5]], grass=[.9, .9, .8], water=[.030, .044, .052], weather='ash', amount=1.0, contrast=1.18, sat=1.0, lut=[[.011, .012, .017], [.210, .208, .212], [.560, .540, .510], [1.0, .965, .91]], mini=[[.29, .27, .25], [.15, .20, .22]])
    return m


ARGS = dict(map_01=dict(grass=1., soot=.35), map_02=dict(grass=1.1), map_03=dict(grass=.35, soot=.4, wet=0), map_05=dict(grass=.1, rub=.35, soot=.35, wet=0), map_06=dict(grass=1.25, soot=.35, wet=.25), map_07=dict(grass=1.1, wet=1.), map_08=dict(grass=1.4, soot=.2, wet=1.), map_09=dict(grass=.35, soot=.35, wet=0), map_10=dict(grass=.6, rub=.95, soot=.8))

if __name__ == '__main__':
    bad = []
    for k in sys.argv[1:] or [f'map_{i:02d}' for i in range(1, 11) if i != 4]:
        bad += globals()[k]().save(**ARGS[k])
    raise SystemExit(len(bad))
