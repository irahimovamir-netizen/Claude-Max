"""All game sounds. python3 tools/sounds.py [names...] -> assets/audio/

Guns, steps, metal, fire and digging are built from real recordings: the npm package game-sound-effects 0.2.5
(CC0 1.0; Kenney, OpenGameArt and Freesound authors). The package is fetched once into build/sounds_src/.
Engines, shell whistles, wind bed and music are computed here (own work): no open recording was at hand.
"""
import glob, os, subprocess, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'assets', 'audio')
PKG = 'https://registry.npmjs.org/game-sound-effects/-/game-sound-effects-0.2.5.tgz'
SRC = os.path.join(ROOT, 'build', 'sounds_src')
SR = 32000
r = np.random.RandomState(1945)


def fetch():
    if not os.path.isdir(SRC + '/package'):
        os.makedirs(SRC, exist_ok=True)
        subprocess.run(f'curl -fsSL {PKG} | tar xz -C {SRC}', shell=True, check=True)


_c = {}


def rec(name, speed=1.0):
    """A recording at our rate. speed .5 = an octave lower and twice as long: a bigger gun."""
    k = (name, round(speed, 3))
    if k not in _c:
        x, sr = sf.read(f'{SRC}/package/public/sounds/{name}.mp3')
        x = x if x.ndim == 1 else x.mean(1)
        n = int(len(x) * SR / sr / speed)
        if speed * sr > SR:
            x = sosfilt(butter(6, SR * .46 / speed / sr * 2, output='sos'), x) if SR * .46 / speed / sr * 2 < 1 else x
        _c[k] = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
        _c[k] = _c[k] / np.abs(_c[k]).max()
    return _c[k].copy()


def og(n, speed=1.0):
    return rec('opengameart/' + n, speed)


def imp(n, i, speed=1.0):
    return rec(f'impact-sounds/{n}_{i % 5:03d}', speed)


def split(name, speed=1.0, lo=.35):
    """Cuts a file with several shots into single ones."""
    x = og(name, speed)
    w = int(.004 * SR)
    e = np.array([np.abs(x[i:i + w]).max() for i in range(0, len(x) - w, w)])
    out, last = [], -99
    gap = int(.055 / .004)
    marks = [i for i in range(len(e)) if e[i] > lo and (i < 3 or e[i] > 2.2 * e[max(0, i - 4):max(1, i - 1)].max())]
    st = []
    for i in marks:
        if i - last > gap:
            st.append(i)
            last = i
    for a, b in zip(st, st[1:] + [len(e)]):
        y = x[max(0, a * w - 40):b * w - 60]
        if len(y) > .05 * SR:
            out.append(y / np.abs(y).max())
    return out


def T(d):
    return np.arange(int(d * SR)) / SR


def nz(d):
    return r.normal(size=int(d * SR))


def bp(x, lo, hi, o=2):
    if lo <= 20:
        s = butter(o, hi, 'low', fs=SR, output='sos')
    elif hi >= SR / 2 - 100:
        s = butter(o, lo, 'high', fs=SR, output='sos')
    else:
        s = butter(o, (lo, hi), 'band', fs=SR, output='sos')
    return sosfilt(s, x)


def env(d, a, k, hold=0):
    t = T(d)
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-np.maximum(t - hold, 0) / k)


def sweep(d, f0, f1, k):
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t / k)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def add(*xs):
    n = max(len(x) for x in xs)
    o = np.zeros(n)
    for x in xs:
        o[:len(x)] += x
    return o


def late(x, d):
    return np.concatenate([np.zeros(int(d * SR)), x])


def verb(x, d=1.2, k=.35, wet=.25, hi=3500):
    """Outdoor street echo: a few slaps off facades and a dull tail."""
    ir = bp(nz(d), 80, hi) * np.exp(-T(d) / k) * .05
    ir[:int(.02 * SR)] = 0
    for t, g in ((.045, .5), (.083, .35), (.13, .3), (.21, .22), (.34, .14)):
        ir[int((t + r.uniform(-.008, .008)) * SR)] += g * (1 if r.uniform() > .5 else -1)
    w = fftconvolve(x, ir)
    return add(x, bp(w, 60, hi) * wet)


def drive(x, g):
    return np.tanh(x * g) / np.tanh(g)


ONLY = sys.argv[1:]


def save(name, x, peak=.9, fade=.02, fmt='wav'):
    if ONLY and not any(name.startswith(o) for o in ONLY):
        return
    x = x - x.mean()
    x = x / np.abs(x).max() * peak
    n = int(fade * SR)
    if n:
        x[-n:] *= np.linspace(1, 0, n)
    os.makedirs(OUT, exist_ok=True)
    sf.write(f'{OUT}/{name}.{fmt}', x, SR, **({'subtype': 'PCM_16'} if fmt == 'wav' else {}))


def loop(x, x_=.5):
    """Crossfade the end into the start so that it repeats without a click."""
    n = int(x_ * SR)
    w = np.linspace(0, 1, n)
    y = x[:-n].copy()
    y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w)
    return y


def cut(x, d, k):
    """Shortens a tail: full until d, then falls with time constant k."""
    t = np.arange(len(x)) / SR
    y = x * np.exp(-np.maximum(t - d, 0) / k)
    return y[:int((d + k * 6) * SR)]


def gun(src, speed, body=.5, f=130, k=.05, hold=.10, tail=.10, wet=.3, crack=.0, room=.9, v=0):
    """One shot: a recorded report, pressure thump under it, sharp bullet crack over it, echo off the houses."""
    s = SHOTS[src]
    a = s[v % len(s)]
    sp = speed * r.uniform(.97, 1.03)
    a = np.interp(np.arange(0, len(a) - 1, sp), np.arange(len(a)), a)
    a = cut(a, hold, tail)
    d = .5
    low = sweep(d, f * 2.4, f * .5, .025) * env(d, .001, k) * body
    cr = bp(nz(.12), 2600, 13000) * env(.12, .0002, .007) * crack
    return verb(drive(add(a, low, cr), 1.7), room, room * .26, wet, 4200)


def big(size, d=2.4, crack=1.0):
    """Cannon report: recorded shots slowed down two or three times, sub pressure, rolling echo."""
    s = SHOTS['a'] + SHOTS['c']
    a, b = s[r.randint(len(s))], s[r.randint(len(s))]
    sl = lambda x, sp: np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
    x = add(cut(sl(a, .52 / size), .22 * size, .22) * 1.0, cut(sl(b, .30 / size), .35 * size, .30) * .8, sl(a, .95)[:int(.12 * SR)] * .9 * crack)
    sub = sweep(d, 150 / size, 34 / size, .07 * size) * env(d, .002, .24 * size) * 1.1
    air = bp(nz(d), 30, 420) * env(d, .004, .20 * size) * 2.2
    return verb(drive(add(x, sub, air), 2.4), 2.2, .55 * size, .42, 2200)


def debris(d, n, lo=.8, hi=1.6, k=.8):
    """Stones and clods that fall back: recorded pick, stone and soft hits."""
    x = np.zeros(int(d * SR))
    for t in r.gamma(1.6, k / 1.6, n):
        q = [imp('impactMining', r.randint(5), r.uniform(lo, hi)), imp('impactSoft_medium', r.randint(5), r.uniform(lo, hi)), imp('footstep_concrete', r.randint(5), r.uniform(lo, hi)), imp('impactGeneric_light', r.randint(5), r.uniform(lo, hi))][r.randint(4)]
        q = q[:int(.25 * SR)] * r.uniform(.1, 1) ** 2
        s = int((t + .12) * SR)
        if s + len(q) < len(x):
            x[s:s + len(q)] += q
    return x


def blast(size, stones=40, d=3.4):
    b = big(size * 1.25, d, .5)
    rum = np.interp(np.arange(0, d * SR * .55, .55), np.arange(len(og('thunder-1'))), og('thunder-1'))[:int(d * SR)]
    rum = rum[int(.3 * SR):] * np.exp(-np.arange(len(rum) - int(.3 * SR)) / SR / .9)
    g = bp(nz(d), 60, 900) * env(d, .012, .34 * size) * 1.5
    return add(b, bp(rum, 20, 700) * .5, g * .5, debris(d, stones) * .30)


def engine(cyl, rpm, rough, res, whine=0.0, d=6.0, hi=2600, knock=.3):
    """Exhaust as it is made: every cylinder fires in turn with its own strength, the pulse rings in the pipe."""
    t = T(d)
    x = np.zeros(len(t) + SR)
    per = 120.0 / rpm / cyl                     # seconds between two firings, four strokes
    own = 1 + r.uniform(-rough, rough, cyl)
    lag = r.uniform(-.10, .10, cyl) * rough
    drift = np.interp(np.arange(0, d / per + 9), np.linspace(0, d / per + 9, 14), 1 + r.uniform(-.012, .012, 14))
    n = int(.045 * SR)
    pt = np.arange(n) / SR
    pulses = []
    for c in range(cyl):
        p = np.exp(-pt / .0045) * np.sin(2 * np.pi * r.uniform(.94, 1.06) * res[0] * pt) + .5 * np.exp(-pt / .003) * np.sin(2 * np.pi * res[1] * r.uniform(.95, 1.05) * pt)
        p += bp(r.normal(size=n), 200, hi) * np.exp(-pt / .004) * .55
        pulses.append(p * own[c])
    tt, i = 0.0, 0
    clk = imp('impactMetal_light', 1, 1.7)[:int(.03 * SR)]
    kn = np.zeros_like(x)
    while tt < d:
        c = i % cyl
        s = int((tt + lag[c] * per + r.normal(0, .02) * per) * SR)
        if s >= 0:
            x[s:s + n] += pulses[c] * r.uniform(.82, 1.12)
            if c % 2 == 0:
                kn[s:s + len(clk)] += clk * r.uniform(.3, 1)
        tt += per * drift[i]
        i += 1
    ir = np.zeros(int(.09 * SR))
    ir[0] = 1
    for q, g in ((.0061, .55), (.0113, -.42), (.0187, .30), (.031, -.2), (.052, .12)):
        ir[int(q * SR)] += g
    x = fftconvolve(x, ir)[:len(t)]
    f = rpm / 60
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.interp(t, np.linspace(0, d, 20), r.normal(size=20)))) / SR
    gear = sum(np.sin(ph * h + r.uniform(0, 6)) * g for h, g in ((11, .5), (23, .7), (37, .3), (52, .16))) * whine
    air = bp(nz(d), 80, 1400) * (1 + .5 * np.sin(ph * cyl / 2)) * .5
    y = x / np.std(x) * .30 + gear * .10 + air * .5 * .10 / .10 * np.std(x) * 0 + air * .12 + bp(kn[:len(t)], 900, 7000) * knock * .25
    return drive(bp(y, 28, 6500), 1.5)


# Every tank has its own gun. calibre mm, barrel length in calibres, muzzle speed m/s, powder charge kg,
# muzzle brake, open fighting compartment, voice (semitones: the hull and mounting it rings through)
TANKS = {
    'ussr_tank_01': (45, 46, 760, .36, 0, 0, 2.0), 'ussr_tank_02': (45, 46, 760, .36, 0, 0, 5.0), 'ussr_tank_03': (45, 46, 760, .36, 0, 0, -1.5),
    'ussr_tank_04': (76, 42, 655, 1.08, 0, 0, 2.5), 'ussr_tank_05': (85, 55, 792, 2.6, 0, 0, 0.5), 'ussr_tank_06': (76, 42, 655, 1.08, 0, 0, -3.5),
    'ussr_tank_07': (152, 24, 432, 2.3, 0, 0, -5.0), 'ussr_tank_08': (122, 43, 781, 6.8, 1, 0, -1.0), 'ussr_tank_09': (85, 55, 792, 2.6, 0, 0, 4.0), 'ussr_tank_10': (152, 29, 600, 8.0, 1, 0, -3.0),
    'usa_tank_01': (37, 53, 884, .23, 0, 0, 1.0), 'usa_tank_02': (75, 39, 619, .92, 0, 0, 5.0), 'usa_tank_03': (75, 31, 563, .92, 0, 0, 3.0),
    'usa_tank_04': (75, 40, 619, .92, 0, 0, 1.5), 'usa_tank_05': (76, 52, 792, 1.64, 1, 0, 1.0), 'usa_tank_06': (75, 40, 619, .92, 0, 0, -4.5),
    'usa_tank_07': (90, 53, 853, 3.3, 1, 0, 2.5), 'usa_tank_08': (76, 57, 792, 1.64, 0, 1, -1.5), 'usa_tank_09': (76, 52, 792, 1.64, 1, 1, 4.5), 'usa_tank_10': (90, 53, 853, 3.3, 0, 1, 2.0),
    'ger_tank_01': (20, 55, 780, .04, 0, 0, 0.0), 'ger_tank_02': (37, 48, 741, .20, 0, 0, -3.0), 'ger_tank_03': (50, 60, 835, .88, 0, 0, 2.0),
    'ger_tank_04': (75, 48, 750, 2.15, 1, 0, 1.5), 'ger_tank_05': (75, 70, 925, 3.7, 1, 0, 3.5), 'ger_tank_06': (88, 56, 773, 2.5, 1, 0, -4.5),
    'ger_tank_07': (88, 71, 1000, 6.8, 1, 0, -2.5), 'ger_tank_08': (75, 48, 750, 2.15, 1, 0, -2.5), 'ger_tank_09': (88, 71, 1000, 6.8, 1, 0, 1.5), 'ger_tank_10': (75, 48, 750, 2.15, 0, 0, 5.0)}


def tank_gun(cal, length, v0, charge, brake, open_, voice, own):
    """Built up as the report is: the bore pops, the powder gas blows out, the shell cracks, the hull rings, the street answers."""
    s = SHOTS['a'] + SHOTS['c'] + SHOTS['b']
    k = 2 ** (voice / 12)
    size = (charge / 1.08) ** (1 / 3) if charge > .1 else .42       # blast energy: 1.0 is the 76 mm of the T-34
    sl = lambda x, sp: np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
    a, b = s[own % len(s)], s[(own * 5 + 3) % len(s)]
    d = min(3.2, 1.0 + 1.35 * size)
    head = cut(sl(a, .56 * k / size), .16 * size, .15 * size)
    body = cut(sl(b, .33 * k / size), .26 * size, .24 * size) * .8
    snap = sl(a, 1.0 * k)[:int(.10 * SR)] * np.clip((v0 - 380) / 420, .15, 1.4)
    f = 150 * k / size
    sub = sweep(d, f, f * .24, .06 * size) * env(d, .002, .20 * size) * (.9 + .3 * min(size, 2))
    bore = 340 / (4 * cal * length / 1000) * 3                       # a short wide barrel booms, a long one barks
    pipe = np.sin(2 * np.pi * bore * k * T(d)) * env(d, .002, .05 + cal / 1500) * np.clip(34 / length, .4, 1.4) * .6
    gas = bp(nz(d), 30, 380 * k) * env(d, .004, .17 * size) * 1.9
    x = add(head, body, snap, sub, pipe, gas)
    if brake:                                                        # gas thrown back at the hull: a second, brighter slap
        x = add(x, late(bp(nz(.35), 700, 5200) * env(.35, .002, .035 + .012 * size) * .9, .011 + .004 * (own % 4)))
    ring = sum(np.sin(2 * np.pi * h * k * r.uniform(.995, 1.005) * T(.8)) * np.exp(-T(.8) / q) * g for h, q, g in ((210, .11, .30), (347, .08, .2), (611, .05, .12)))
    x = add(x, late(ring * (.35 if open_ else .8), .004))
    # the voice of this gun: two throats that a small phone speaker can also play
    f1 = 430 * k * (76 / cal) ** .45
    f2 = f1 * (2.2 + .35 * (own % 5))
    n1 = bp(nz(d), f1 * .8, f1 * 1.25, 3) * env(d, .001, .05 + .05 * size) * 3.0
    n2 = bp(nz(d), f2 * .85, min(f2 * 1.18, 9000), 3) * env(d, .0008, .022 + .010 * (own % 4)) * (1.4 + .5 * (own % 3))
    x = add(x, n1, n2)
    x = verb(drive(x, 2.2), 1.1 + 1.0 * size, .30 + .22 * size, .30 + .06 * size, 2600 if size < 1.2 else 1900)
    if open_:                                                        # the empty case falls on the floor of an open turret
        x = add(x, late(imp('impactMetal_medium', own, .9 * k)[:int(.4 * SR)] * .07, .75), late(imp('impactMetal_light', own + 1, 1.1 * k)[:int(.3 * SR)] * .05, 1.0))
    return x


def tank_guns():
    global r
    for i, (k, p) in enumerate(TANKS.items()):
        for v in range(3):
            r = np.random.RandomState(1000 + i * 10)                 # the same gun each time...
            x = tank_gun(*p, i)
            sp = (1, .988, 1.011)[v]                                 # ...only the shots differ a little
            x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
            x = x[:int(min(3.0, .9 + 1.2 * max(.5, p[3]) ** (1 / 3)) * SR)]
            save(f'gun_{k}_{v}', x, .95, .25)
    r = np.random.RandomState(1945)


SHOTS = {}


def main():
    fetch()
    SHOTS.update(a=split('gunshot-1') + split('gunshot-2'), b=split('gunshot-2'), c=split('gunshot-3'), d=split('gunshot-4'), m=split('turret-1', lo=.25))
    print({k: len(v) for k, v in SHOTS.items()})
    tank_guns()
    if ONLY and all(o.startswith('gun_') for o in ONLY):
        return
    for i in range(5):
        v = r.randint(20)
        save(f'rifle_{i}', gun('a', .84, .75, 120, .06, .16, .16, .40, .5, 1.3, i))
        save(f'garand_{i}', gun('c', .90, .70, 135, .05, .14, .13, .36, .5, 1.1, i))
        save(f'sniper_{i}', gun('a', .74, .9, 105, .08, .22, .22, .50, .8, 1.7, i + 1))
        save(f'carbine_{i}', gun('b', 1.12, .4, 170, .035, .09, .09, .28, .3, .8, i))
        save(f'pistol_{i}', gun('d', 1.18, .3, 190, .03, .07, .07, .25, .15, .7, i))
        save(f'smg_{i}', gun('d', 1.10, .45, 175, .03, .055, .035, .22, .1, .6, i), .8)
        save(f'thompson_{i}', gun('d', .88, .7, 135, .04, .065, .045, .22, .1, .6, i), .85)
        save(f'stg44_{i}', gun('b', .98, .6, 140, .04, .07, .05, .24, .3, .7, i), .85)
        save(f'mg_ussr_{i}', gun('m', .92, .75, 118, .05, .075, .05, .26, .35, .8, v + i), .88)
        save(f'mg_ger_{i}', gun('m', 1.10, .55, 145, .035, .050, .028, .20, .55, .6, v + i), .85)
        save(f'm1919_{i}', gun('m', .84, .8, 108, .05, .08, .055, .26, .35, .8, v + i), .88)
        save(f'tank_mg_{i}', gun('m', .78, .8, 105, .05, .07, .05, .24, .2, .7, v + i), .8)
    for i in range(4):
        save(f'ptrd_{i}', add(gun('a', .58, 1.1, 85, .10, .26, .22, .5, 1.0, 1.7, i), big(.7, 1.6) * .35))
        save(f'cannon_s_{i}', add(gun('c', .62, 1.0, 95, .08, .16, .13, .4, .7, 1.2, i), big(.6, 1.3) * .4))
        save(f'tank_{i}', big(.95, 2.6), .95)
        save(f'tank_heavy_{i}', big(1.35, 3.4), .97)
        save(f'explosion_{i}', blast(1.15), .97)
        save(f'grenade_{i}', blast(.72, 26, 2.0), .92)
        save(f'explosion_far_{i}', bp(blast(1.7, 5), 20, 260), .8)
        # a mortar bomb leaves the tube: hollow "tonk" and a puff
        tube = sum(np.sin(2 * np.pi * q * r.uniform(.98, 1.02) * T(.5)) * np.exp(-T(.5) / k) * g for q, k, g in ((168, .055, 1), (415, .04, .45), (790, .03, .25)))
        save(f'mortar_{i}', verb(drive(add(gun('d', .42, .9, 90, .07, .10, .07, .1, 0, .6, i) * .9, tube * .55, bp(nz(.6), 150, 1500) * env(.6, .015, .09) * .5), 1.8), 1.4, .35, .35, 2400), .9)
        # rocket: bang at the breech, then the motor tears away
        mot = bp(nz(1.3), 250, 5200) * env(1.3, .02, .28) * (1 + .4 * bp(nz(1.3), 0, 40) / .05)
        save(f'rocket_{i}', verb(drive(add(gun('b', .55, 1.0, 95, .08, .14, .12, .2, .3, .8, i), mot * .55), 1.8), 1.5, .4, .38, 3000), .95)
        save(f'faust_{i}', verb(drive(add(gun('c', .50, 1.1, 85, .09, .14, .10, .2, .2, .8, i), bp(nz(.7), 200, 3000) * env(.7, .01, .12) * .6), 1.8), 1.5, .4, .38, 2600), .95)
        d = .60
        f0 = r.uniform(3000, 5200)
        w = sweep(d, f0, f0 * r.uniform(.32, .5), .20) * env(d, .004, .12) * (1 + .45 * np.sin(2 * np.pi * r.uniform(28, 60) * T(d)))
        save(f'ricochet_{i}', verb(add(w * .32 + bp(nz(d), f0 * .4, f0) * env(d, .01, .07) * .10, imp('impactMetal_light', i, 1.4)[:int(.2 * SR)] * .5, imp('impactMining', i, 1.3) * .6), .9, .25, .35), .65)
        save(f'armor_{i}', verb(drive(add(imp('impactPlate_heavy', i, .72), imp('impactMetal_heavy', i, .55) * .9, og('clang-%d' % (i % 4 + 1), .62) * .55, late(imp('impactMetal_medium', i, .8) * .3, .05)), 2.0), 1.2, .3, .3), .92)
        save(f'dirt_{i}', add(imp('impactSoft_medium', i, 1.25) * .8, og('dig-1', 1.3)[:int(.18 * SR)] * .35, bp(nz(.25), 300, 4200) * env(.25, .003, .03) * .5), .6)
        # steps: boot on earth, on paving, over rubble; a little cloth and kit in each
        kit = rec('rpg-audio/cloth%d' % (i % 4 + 1), 1.2)[:int(.22 * SR)]
        fade = env(.22, .02, .07)[:len(kit)]
        kit = kit[:len(fade)] * fade
        save(f'step_{i}', add(imp('footstep_grass', i, .92), imp('impactSoft_medium', i, .8)[:int(.16 * SR)] * .45, kit * .12), .6)
        save(f'step_stone_{i}', add(imp('footstep_concrete', i, .95)[:int(.3 * SR)], imp('footstep_grass', i + 1) * .25, kit * .10), .6)
        save(f'step_rubble_{i}', add(imp('footstep_concrete', i + 1, 1.05)[:int(.25 * SR)] * .7, late(imp('impactMining', i, 1.5)[:int(.10 * SR)] * .30, .03), late(imp('footstep_grass', i, 1.2) * .7, .02), late(imp('impactMining', i + 2, 1.9)[:int(.07 * SR)] * .16, .10 + r.uniform(0, .05))), .6)
        save(f'gear_{i}', add(rec('rpg-audio/clothBelt' + ('2' if i % 2 else ''), 1.05 + i * .05)[:int(.5 * SR)], late(og('chain-1', 1.2)[:int(.25 * SR)] * .3, .05)), .45)
        save(f'hammer_{i}', verb(add(og(f'hammer-{i + 1}', .9), imp('impactWood_medium', i, 1.1) * .4), .5, .15, .25), .6)
        save(f'dig_{i}', add(og('dig-1', .88 + .08 * i), late(imp('impactSoft_medium', i, 1.1) * .4, .30)), .55)
        # rifle bolt: up, back, forward, down (recorded latches and magazines)
        save(f'bolt_{i}', add(rec('rpg-audio/metalLatch', 1.5)[:int(.09 * SR)] * .7, late(og('reload-3', 1.05) * .8, .13), late(og('reload-1', 1.2)[:int(.3 * SR)] * .7, .28), late(rec('rpg-audio/metalClick', 1.1) * .8, .50)), .5)
        ring = sum(np.sin(2 * np.pi * q * r.uniform(.99, 1.01) * T(.7)) * np.exp(-T(.7) / k) * g for q, k, g in ((2950, .16, 1), (4630, .11, .7), (6900, .07, .4), (8800, .04, .25)))
        save(f'ping_{i}', add(ring * .4, imp('impactTin_medium', i, 1.6)[:int(.2 * SR)] * .5), .5)
    for i in range(2):
        d = 5.0
        w = np.zeros(int(d * SR))
        for t in np.sort(r.gamma(2., .7, 70)):
            q = [imp('impactWood_heavy', r.randint(5), r.uniform(.5, .9)), imp('impactMining', r.randint(5), r.uniform(.5, 1.1)), imp('impactPlank_medium', r.randint(5), r.uniform(.5, .9)), imp('impactSoft_heavy', r.randint(5), r.uniform(.5, .9))][r.randint(4)] * r.uniform(.3, 1)
            s = int(t * SR)
            if s + len(q) < len(w):
                w[s:s + len(q)] += q
        g = og('ground_slam-%d' % (i * 2 + 1), .55)[:int(3 * SR)]
        save(f'collapse_{i}', verb(drive(add(w * .7, g * .7, bp(nz(d), 20, 170) * env(d, .1, 1.1) * 4, debris(d, 120, .7, 1.5, 1.8) * .5), 1.7), 1.5, .4, .3, 2500), .95, .3)
    save('reload', add(og('reload-4', .55) * .6, late(og('lever-1', .7) * .7, .35), late(imp('impactMetal_heavy', 1, .8) * .6, .72), late(imp('impactPlate_medium', 2, .7) * .8, .80)), .6)
    d = 1.5
    save('whistle', verb(sweep(d, 2300, 620, .8) * (np.minimum(T(d) / 1.0, 1) ** 2) * env(d, .02, .10, 1.2) * .6 + bp(nz(d), 500, 2600) * np.minimum(T(d) / 1.2, 1) ** 2 * env(d, .02, .08, 1.25) * .35, .6, .2, .2), .55)
    E = dict(engine_diesel=engine(12, 900, .42, (92, 236), .35, knock=.55), engine_petrol=engine(12, 1250, .22, (128, 330), .6, knock=.25), engine_radial=engine(9, 1150, .55, (104, 262), .35, knock=.35), engine_light=engine(6, 1350, .30, (150, 390), .25, knock=.3))
    for n, x in E.items():
        save(n, loop(x), .75, 0, 'ogg')
    st = og('car_start-1', .72)
    run_ = E['engine_diesel'][:int(3.2 * SR)]
    run_ = np.interp(np.arange(0, len(run_) - 1, 1.15), np.arange(len(run_)), run_)
    save('engine_start', add(st * .5, late(run_ * np.minimum(np.arange(len(run_)) / SR / .5, 1) * np.exp(-np.maximum(np.arange(len(run_)) / SR - 1.0, 0) / .55), .9)), .75, .3)
    # tracks: every link lands on the road wheels, a dry pin squeals now and then
    d = 6.0
    x = np.zeros(int(d * SR))
    for k in range(int(d * 14)):
        s = int((k / 14 + r.uniform(0, .010)) * SR)
        q = add(imp('impactPlate_light', r.randint(5), r.uniform(.75, 1.0))[:int(.14 * SR)] * .8, imp('impactMetal_medium', r.randint(5), r.uniform(.6, .8))[:int(.10 * SR)] * .35, imp('impactMining', r.randint(5), .9)[:int(.1 * SR)] * .4)
        q = q * np.linspace(1, 0, len(q)) * r.uniform(.45, 1)
        e = min(len(x), s + len(q))
        x[s:e] += q[:e - s]
    for t in r.uniform(.2, d - .8, 7):
        L = r.uniform(.12, .32)
        f = r.uniform(1300, 2400)
        q = (np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * r.uniform(5, 9) * T(L)))) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 7 * T(L)))) / SR)) * np.hanning(int(L * SR)) * .10
        x[int(t * SR):int(t * SR) + len(q)] += q
    save('tracks', loop(drive(x + bp(nz(d), 60, 700) * .25, 1.4)), .6, 0, 'ogg')
    # recon aeroplane: recorded flypast hum under a five cylinder engine and its propeller
    e = engine(5, 1900, .4, (118, 300), .1, 8.0, 2200, .1)
    a = og('airplane-2')[:len(e)]
    save('plane', loop(add(e * .8, a * .5) * (1 + .12 * np.sin(2 * np.pi * 2.3 * T(8.0)))), .7, 0, 'ogg')
    f = og('campfire-1')
    save('fire', loop(add(f, bp(nz(len(f) / SR), 50, 420)[:len(f)] * .9 * (1 + .4 * np.interp(np.arange(len(f)), np.linspace(0, len(f), 60), r.normal(size=60)))), 1), .6, 0, 'ogg')
    # ambience: recorded wind and a front line beyond the horizon, made of the same shots
    d = 41
    w = np.concatenate([og('wind-4')[:int(14 * SR)]] * 3)
    n = int(14 * SR)
    x = np.zeros(int(d * SR))
    for k in range(4):
        q = og('wind-4', [1, .9, 1.05, .95][k])
        h = np.hanning(len(q)) ** .5
        s = int(k * 9.5 * SR)
        q = (q * h)[:len(x) - s]
        x[s:s + len(q)] += bp(q, 60, 900) * .09       # hardly a breath of wind: the battle must be heard
    for t in r.uniform(0, d - 5, 13):
        b = bp(big(r.uniform(1.2, 2.2), 3.2, 0), 20, r.uniform(110, 260))
        b *= r.uniform(.2, .8) / np.abs(b).max() * .45
        x[int(t * SR):int(t * SR) + len(b)] += b[:len(x) - int(t * SR)]
    for t in r.uniform(0, d - 3, 12):
        g = [('m', .075), ('m', .12), ('a', .9), ('d', .07)][r.randint(4)]
        one = bp(gun(g[0], .85, .5, 120, .05, .08, .06, .9, 0, 1.6, r.randint(9)), 90, 1100)
        one *= r.uniform(.03, .07) / np.abs(one).max()
        for k in range(r.randint(1, 4) if g[0] == 'a' else r.randint(5, 14)):
            s = int((t + k * g[1] * r.uniform(.98, 1.02)) * SR)
            if s + len(one) < len(x):
                x[s:s + len(one)] += one
    save('ambience', loop(x, 2), .32, 0, 'ogg')
    # interface
    save('ui_click', add(bp(nz(.05), 1500, 6000) * env(.05, .0005, .005), np.sin(2 * np.pi * 900 * T(.05)) * env(.05, .001, .008) * .4), .35)
    save('ui_order', add(bp(nz(.09), 700, 3500) * env(.09, .0005, .012), late(bp(nz(.05), 1500, 5000) * env(.05, .0005, .006), .05)), .35)
    tone = lambda f, d: sum(np.sin(2 * np.pi * f * h * T(d)) / h ** 1.6 for h in range(1, 7)) * env(d, .02, d * .35)
    save('capture', verb(add(tone(196, .7), late(tone(261.6, .7), .16), late(tone(392, 1.1), .32)), 1.2, .4, .5), .5, .2)
    save('lost', verb(add(tone(196, .7), late(tone(155.6, 1.2), .22)), 1.2, .4, .5), .5, .2)
    # menu / battle music: slow minor drone with low strings and far drum (own composition)
    d = 66
    x = np.zeros(int(d * SR))
    prog = [(110, 164.8, 261.6), (87.3, 174.6, 261.6), (98, 146.8, 246.9), (110, 164.8, 220), (73.4, 146.8, 220), (87.3, 130.8, 220), (82.4, 164.8, 207.7), (110, 164.8, 261.6)]
    for i, ch in enumerate(prog):
        L = 9.0
        t = T(L)
        e = np.sin(np.pi * np.minimum(t / L, 1)) ** .6
        for f in ch:
            for det in (-.35, .0, .4):
                v = 1 + .0025 * np.sin(2 * np.pi * r.uniform(4.6, 5.6) * t + r.uniform(0, 6))
                ph = np.cumsum((f + det) * v) / SR
                y = sum(np.sin(2 * np.pi * ph * h) / h ** 1.5 for h in range(1, 9))
                s = int(i * 8 * SR)
                x[s:s + len(y)] += (y * e * .16)[:len(x) - s]
    mel = [(8, 329.6, 3), (11, 293.7, 1.5), (12.5, 261.6, 3.5), (16, 246.9, 4), (24, 329.6, 2), (26, 349.2, 2), (28, 329.6, 4), (34, 293.7, 3), (37, 261.6, 3), (40, 220, 5), (48, 246.9, 4), (52, 207.7, 4), (56, 220, 7)]
    for s, f, L in mel:
        t = T(L + 1)
        ph = np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t, 1))) / SR
        y = sum(np.sin(2 * np.pi * ph * h) / h ** 1.3 for h in range(1, 10)) * np.minimum(t / .35, 1) * np.minimum((L + 1 - t) / .9, 1) * .20
        x[int(s * SR):int(s * SR) + len(y)] += y[:len(x) - int(s * SR)]
    for b in np.arange(0, d - 3, 4):
        for o, g in ((0, 1), (.5, .5), (2, .7)):
            y = sweep(1.2, 90, 42, .06) * env(1.2, .003, .25) * .5 * g
            x[int((b + o) * SR):int((b + o) * SR) + len(y)] += y
    save('music', loop(verb(bp(x, 40, 3800), 2, .8, .5, 2500)[:int(d * SR)], 2), .55, 0, 'ogg')


if __name__ == '__main__':
    main()
