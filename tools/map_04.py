"""Stalingrad 1942: layout, height map, ground masks, route checks.

python3 tools/map_04.py  -> data/maps/map_04.json, map_04_h.bin (float32 metres, 1 m step), map_04_s1.png, map_04_s2.png
Axes are Godot's: x east, z south. Playable field 200 x 168 m, terrain a little wider.
"""
import json, math, os
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ENV = ROOT + '/assets/models/env/'
X0, Z0, W, D = -120, -100, 240, 200                  # terrain rectangle, metres
PLAY = [-104, -84, 92, 84]
r = np.random.RandomState(42)
FALL = dict(house_a=[[-13.5, -7, 13.5, 7, 14]], house_b=[[-10.5, -6, 10.5, 6, 11]], house_c=[[-8, -6.5, 8, 6.5, 10]])

items = []


def put(kind, x, z, yaw=0, s=1., y=0.):
    items.append(dict(k=kind, x=round(float(x), 2), z=round(float(z), 2), yaw=round(float(yaw), 1), s=round(float(s), 3), y=y))


# ---- quarters. Street z=-7..7, avenue x=-7..7, square around the fountain
put('fountain', 0, 0)
put('house_b', -33, -18, 0)
put('house_c', 30, -19, 180)
put('house_a', -37, 19, 180)
put('house_b', 34, 18, 180)
put('factory', -2, -57, 0)
put('chimney', 32, -66)
put('chimney', -36, -70)
put('house_a', 4, 71, 0)                               # point C: the yard in front of this house
put('house_c', -22, 50, 90)
put('house_d', 26, 44, 20)
put('house_c', -62, -34, 90)
put('house_b', -62, 44, 90)
put('house_a', 58, -40, 90)
put('house_c', 62, 40, 0)
put('house_d', -84, -56, -15)
put('house_d', -50, 70, 40)
put('house_d', 58, 69, -10)
put('house_d', 84, -58, 75)
put('house_c', -88, 58, 10)
# skyline outside the field
for x, z, k, a in [(-90, -95, 'house_a', 0), (-55, -96, 'house_b', 0), (30, -97, 'house_a', 180), (62, -95, 'house_c', 0), (-70, 95, 'house_a', 180), (-30, 97, 'house_b', 0), (40, 96, 'house_c', 180), (70, 95, 'house_b', 0), (-116, -50, 'house_c', 90), (-117, 30, 'house_b', 90), (-117, 66, 'house_a', 90), (-116, -18, 'chimney', 0)]:
    put(k, x, z, a)
# street wrecks and barricades
put('tram', -17, 3.6, 8)
put('tram', 45, -4.5, -96 + 180)
put('truck', 17, -30, 35)
put('truck', -52, 3.5, 100)
put('truck', 12, 40, -60)
put('truck', 70, -14, 15)
put('truck', -74, 14, 160)
for x, z, a in [(-21, -9, 20), (-19, -12.5, 60), (21, 9, 0), (18.5, 12, 45), (-44, -6, 10), (-44, 5.5, 30), (48, 6, 0), (50, 9.5, 50), (-13, -36, 5), (14, -39, 70), (-9, 34, 15), (15, 30, 80), (-30, -48, 0), (30, -48, 33), (-40, 58, 12), (38, 58, 0)]:
    put('hedgehog', x, z, a)
# rubble at the feet of houses and inside quarters
for x, z, k, a in [(-24, -12, 'rubble_a', 0), (20.5, -14, 'rubble_b', 40), (-26, 30, 'rubble_b', 90), (24, 27, 'rubble_a', 30), (-47, -23, 'rubble_a', 120), (45, 27, 'rubble_b', 10), (-27, -57, 'rubble_a', 60), (24, -61, 'rubble_b', 0), (-14, 62, 'rubble_a', 20), (20, 58, 'rubble_b', 140), (-52, -36, 'rubble_b', 10), (49, -30, 'rubble_a', 75), (-52, 38, 'rubble_a', 200), (51, 45, 'rubble_b', 20), (-72, -40, 'rubble_a', 0), (72, 42, 'rubble_a', 50), (0, -36, 'rubble_b', 15), (2, 29, 'rubble_b', 200), (-84, 36, 'rubble_b', 0), (76, -36, 'rubble_b', 77)]:
    put(k, x, z, a, r.uniform(.8, 1.15))
# sandbag positions facing the enemy: Soviet bags look west (yaw 90), German east (-90)
for x, z, a in [(12, -7, 90), (13, 6, 80), (12.5, 1, 95), (7.5, -46, 90), (8, 48, 90), (9.5, 52.5, 100), (56, -5, 90), (56, 5, 90), (28, -44, 95), (30, 36, 85),
                (-12, -6, -90), (-12.5, 7, -80), (-13, 0, -95), (-13, -46, -90), (-10, 47, -90), (-11, 52, -100), (-60, -5, -90), (-60, 5, -90), (-30, -41, -85), (-33, 40, -95)]:
    put('sandbags', x, z, a)
for x, z, a in [(-8, -58, 10), (6, -53, 40), (12, -60, 0), (-14, -53, 70), (72, 10, 20), (75, -9, 0), (-93, 7, 15), (-82, -13, 80), (5, 57, 0), (-5, 44, 30), (38, 7, 60), (-42, -9, 15)]:
    put('crates', x, z, a)
for x, z, a in [(1, -60, 10), (-18, -45, 40), (74, 6, 20), (-93, -5, 15), (10, 60, 0), (24, 7.5, 60), (-29, 9.5, 15), (68, 20, 0), (-72, -18, 0)]:
    put('barrels', x, z, a)
for x, z, a in [(-24, -36, 0), (-20, -36, 6), (24, -36, -4), (28, -36, 0), (-38, 33, 0), (-34, 33, 5), (38, 33, 3), (-56, -12, 90), (50, 14, 90)]:
    put('wire', x, z, a)
for i, x in enumerate(range(-98, 92, 24)):
    put('pole', x, -9.2, 90 + r.uniform(-4, 4))
for x in (-70, -28, 26, 52, 74):
    put('lamp_post', x, 8.8, r.uniform(0, 360))
for x, z in ((-9, -9), (9, 9), (9, -10), (-9.5, 10)):
    put('lamp_post', x, z, r.uniform(0, 360))
for x, z, k in [(88, -30, 'birch_1'), (86, -41, 'birch_2'), (89, 22, 'birch_3'), (87, 35, 'birch_1'), (90, 50, 'birch_2'), (84, 74, 'birch_3'), (-18, 80, 'birch_1'), (26, 79, 'snag_2'), (-44, -46, 'snag_1'), (42, -56, 'snag_2'), (-72, 66, 'birch_2'), (-90, 40, 'snag_1'), (-98, -36, 'birch_3'), (46, 74, 'birch_1'),
                (-96, 76, 'birch_1'), (70, -74, 'birch_2'), (20, 20, 'snag_1'), (-20, 24, 'snag_2'), (-21, -26, 'snag_1'), (40, 40, 'snag_2'), (-70, -76, 'snag_2'), (-46, 52, 'snag_1'), (90, -72, 'birch_1'), (90, 66, 'birch_1'), (92, 5, 'snag_1'), (-14, -76, 'birch_3'), (12, -78, 'snag_1')]:
    put(k, x, z, r.uniform(0, 360), r.uniform(.85, 1.12))

SKIP = {'skyline'}


def foot(it):
    p = ENV + it['k'] + '.json'
    f = json.load(open(p)) if os.path.exists(p) else FALL.get(it['k'], [[-1.5, -1.5, 1.5, 1.5, 1]])
    return f


zz, xx = np.mgrid[0:D + 1, 0:W + 1].astype(float)
xx += X0
zz += Z0


def rect_d(it, f, X=xx, Z=zz):
    """Signed distance to a footprint rectangle (negative inside)."""
    a = math.radians(it['yaw'])
    dx, dz = X - it['x'], Z - it['z']
    c, s = math.cos(a), math.sin(a)
    lx, lz = (dx * c - dz * s) / it['s'], (dx * s + dz * c) / it['s']          # Godot yaw about +Y
    qx = np.maximum(f[0] - lx, lx - f[2])
    qz = np.maximum(f[1] - lz, lz - f[3])
    return (np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)) * it['s']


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


BIG = {'house_a', 'house_b', 'house_c', 'house_d', 'factory', 'chimney', 'fountain'}
CRUSH = {'sandbags', 'crates', 'barrels', 'wire', 'pole', 'lamp_post', 'snag_1', 'snag_2', 'birch_1', 'birch_2', 'birch_3', 'hedgehog_'}
POINTS = [dict(id='A', x=-2, z=-57, r=13, ru='Завод', en='Factory'), dict(id='B', x=0, z=0, r=14, ru='Площадь', en='Square'), dict(id='C', x=0, z=50, r=13, ru='Дом', en='House')]
BASES = dict(ussr=dict(hq=[80, 0, 90], spawn=[69, 0], start=[[71, 1.5], [66, -16], [66, 14], [70, -7]], build=[[76, -24], [76, 24], [86, 13], [86, -13], [60, 15]], guard=[[52, -12, 90], [38.5, -6, 90], [51.5, 28, 90], [44, -21, 90]]),
             germany=dict(hq=[-80, 0, -90], spawn=[-70, 0], start=[[-71, 1.5], [-67, 16], [-67, -14], [-70, -7], [-66, 5], [-66, -20]], build=[[-76, 25], [-78, -26], [-85, 13], [-89, -14], [-63, -15]], guard=[[-55.5, 11.8, -90], [-43, 0, -90], [-55.5, 26.5, -90], [-55, -21, -90]]))

# ---- height
h = .55 * noise(1, 3.2, 2, 14)[:D + 1, :W + 1] + .06 * noise(2, 2, 14, 90)[:D + 1, :W + 1]
road = np.minimum(np.where(np.abs(xx) < 200, np.abs(zz) - 7, 99), np.abs(xx + 1) - 6)
sq = np.maximum(np.abs(xx) - 19, np.abs(zz) - 17)
road = np.minimum(road, sq)
h *= .25 + .75 * sm(0, 14, road)
h += .10 * sm(1.5, -1.5, road) * 0
solid = np.full(h.shape, 99.)
for it in items:
    if it['k'] in BIG:
        d = np.min([rect_d(it, f) for f in foot(it)], 0)
        if it['k'] == 'factory':
            d = rect_d(it, [-22, -10, 22, 10])
        solid = np.minimum(solid, d)
        lvl = h[(d < 1)].mean() if (d < 1).any() else 0
        h = h * sm(0, 7, d) + lvl * (1 - sm(0, 7, d))
for b in BASES.values():
    d = np.hypot(xx - b['hq'][0], zz - b['hq'][1])
    h = h * sm(6, 15, d)
# craters
cr = []
while len(cr) < 62:
    x, z, R = r.uniform(-100, 90), r.uniform(-82, 82), min(5.2, 1.5 * (1 - r.uniform()) ** -.55)
    i, j = int(z - Z0), int(x - X0)
    if solid[i, j] < R + 1 or any(math.hypot(x - a, z - b) < (R + q) * 1.2 for a, b, q in cr) or math.hypot(x - 80, z) < 14 or math.hypot(x + 88, z) < 14:
        continue
    cr.append((x, z, R))
dig = np.zeros_like(h)
for x, z, R in cr:
    q = np.hypot(xx - x, zz - z) / R
    h += -.26 * R * np.exp(-(q / .62) ** 2.6) + .10 * R * np.exp(-((q - 1.02) / .24) ** 2)
    dig = np.maximum(dig, sm(1.9, .8, q))
# Volga bank
bank = sm(92, 108, xx + 2.5 * noise(5, 3, 2, 12)[:D + 1, :W + 1])
h = h - 8.5 * bank
h[(xx < -112) | (np.abs(zz) > 92)] += 0
h.astype('<f4').tofile(ROOT + '/data/maps/map_04_h.bin')

# ---- ground masks at 0.25 m
N = 4
Z, X = np.mgrid[0:D * N, 0:W * N].astype(float) / N
X += X0
Z += Z0
up = lambda a: ndi.zoom(a[:D, :W], N, order=1)
n1, n2, n3 = (ndi.zoom(noise(s, b, lo, hi)[:D, :W], N, order=1) for s, b, lo, hi in ((11, 2.4, 6, 200), (12, 2.0, 12, 250), (13, 3, 3, 40)))
rd = up(road) + .7 * n1 * .6
near = up(np.minimum(solid, 60))
digu = up(dig)
cob = sm(.8, -.6, rd) * sm(-1.6, -.4, n3 + 1.0) * (1 - digu)
rub = np.maximum(sm(7.5, .5, near + 1.4 * n1), .75 * sm(.9, 1.9, n3 + .3 * n2))
for it in items:
    if it['k'].startswith('rubble'):
        rub = np.maximum(rub, sm(7, 3, np.hypot(X - it['x'], Z - it['z']) + n1))
cob *= 1 - .92 * sm(.35, .75, rub + .10 * n2)
far = np.minimum(near, up(np.maximum(road, 0)))
gra = sm(5, 13, far + 3 * n3) * (1 - digu) * (1 - rub) * sm(-.9, .3, n1 + .7)
gra = np.maximum(gra, sm(88, 93, X + n1 * 2) * sm(107, 101, X))
trk = np.zeros_like(X)                                         # worn vehicle tracks from bases along flanks
for pts in ([(-88, 6), (-74, 26), (-44, 34), (-10, 38), (30, 34), (50, 30), (70, 16), (80, 4)], [(-88, -8), (-74, -24), (-44, -40), (-26, -44), (-2, -44), (30, -46), (46, -24), (66, -20), (80, -4)]):
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        t = np.clip(((X - ax) * (bx - ax) + (Z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
        d = np.hypot(X - ax - t * (bx - ax), Z - az - t * (bz - az)) + .8 * n3
        trk = np.maximum(trk, sm(4.2, 2.2, d))
mud = np.clip(trk * .95 * (1 - cob) + sm(100, 106, X) + .8 * digu, 0, 1)
gra *= 1 - trk
soot = np.clip(.8 * digu * sm(-1.2, .8, n2) + .55 * sm(5, 0, near + n1) + .4 * sm(.8, 2.2, n3 + .4 * n1), 0, 1)
wet = sm(.9, 1.7, -n3 + .3 * n1) * sm(3, 8, near) * .8 + .6 * digu * sm(.2, 1.2, n1)
im = lambda *c: Image.fromarray((np.clip(np.dstack(c), 0, 1) * 255).astype(np.uint8))
im(cob, rub, gra).save(ROOT + '/data/maps/map_04_s1.png')
im(mud, soot, np.clip(wet + sm(103, 107, X), 0, 1)).save(ROOT + '/data/maps/map_04_s2.png')

# ---- small scatter that only the picture needs (no collision)
json.dump(dict(id='map_04', ru='Сталинград, 1942', en='Stalingrad, 1942', rect=[X0, Z0, W, D], play=PLAY, points=POINTS, bases=BASES, crush=sorted(CRUSH), big=sorted(BIG), craters=[[round(v, 1) for v in c] for c in cr], items=items, fires=[[-30, 7, -16], [28, 5, -17], [-44, 8, 20], [37, 6, 16], [8, 1.5, -61], [-14, 1, -52], [12, 9, 69], [-61, 6, -30], [60, 7, -46], [-83, 1, -55], [70, 1.6, -14], [58, 1, 69], [-52, 1.5, 3.5], [-60, 6, 46], [-90, 8, -95], [36, 8, -97], [44, 7, 96], [-66, 9, 95]]), open(ROOT + '/data/maps/map_04.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# ---- checks
tall = np.zeros(h.shape, bool)
low = tall.copy()
for it in items:
    if it['k'] in CRUSH:
        continue
    for f in foot(it):
        (tall if f[4] > 1.6 else low)[:] |= rect_d(it, f) < .3
play = (xx > PLAY[0]) & (xx < PLAY[2]) & (zz > PLAY[1]) & (zz < PLAY[3])
inf = play & ~(tall | low)
tank = ndi.distance_transform_edt(play & ~(tall | low)) > 2.4
ix = lambda x, z: (int(z - Z0), int(x - X0))
for nm, g in (('infantry', inf), ('tank', tank)):
    lab, n = ndi.label(g)
    a = lab[ix(69, 0)]
    print(nm, 'connected:', lab[ix(-70, 0)] == a, {p['id']: bool((lab[ndi.binary_dilation(np.hypot(xx - p['x'], zz - p['z']) < p['r'] - 3) & g] == a).any()) for p in POINTS},
          'guard/build ok:', [bool(lab[ix(q[0], q[1])] == a) for b in BASES.values() for q in b['build'] + b['guard'] + b['start']])
    # routes: count separate openings crossed on a ring round every point
    for p in POINTS:
        q = np.hypot(xx - p['x'], zz - p['z'])
        ring = (q > p['r'] + 5) & (q < p['r'] + 7) & (lab == a)
        l2, k = ndi.label(ring)
        an = sum((l2 == i + 1).sum() > (8 if nm == 'tank' else 4) for i in range(k))
        print('  ', p['id'], 'gaps in the ring:', an)
v = np.zeros(h.shape + (3,), np.uint8) + 90
v[play] = (150, 140, 120)
v[tank] = (190, 180, 150)
v[low] = (180, 120, 40)
v[tall] = (60, 30, 20)
for p in POINTS:
    v[np.abs(np.hypot(xx - p['x'], zz - p['z']) - p['r']) < .7] = (40, 90, 220)
Image.fromarray(v).resize((W * 4, D * 4), 0).save(ROOT + '/build/map.png')
s1 = np.asarray(Image.open(ROOT + '/data/maps/map_04_s1.png')).astype(float) / 255
Image.fromarray((s1 * 255).astype(np.uint8)).save(ROOT + '/build/splat.png')
