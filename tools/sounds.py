"""All game sounds, synthesised with numpy (own work, CC0). python3 tools/sounds.py -> assets/audio/"""
import os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'audio')
SR = 32000
r = np.random.RandomState(1945)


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


def save(name, x, peak=.9, fade=.02, fmt='wav'):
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


def shot(crack, body, low, d=.5, k=.05, f=150, wet=.35):
    c = bp(nz(d), 1800 * r.uniform(.9, 1.1), 12000) * env(d, .0003, .010) * crack
    b = bp(nz(d), 300, 2600) * env(d, .0006, k) * body
    l = sweep(d, f * 2.2 * r.uniform(.9, 1.1), f * .5, .03) * env(d, .001, k * 1.6) * low
    return verb(drive(add(c, b, l), 2.2), .9, .22, wet)


def boom(d=2.6, f=70, k=.45, grit=1., wet=.35):
    b = bp(nz(d), 20, 380) * env(d, .002, k * .7) * 3.2
    s = sweep(d, f * 2.5, f * .45, .10) * env(d, .002, k)
    c = bp(nz(d), 900, 9000) * env(d, .0005, .035) * 1.0
    g = bp(nz(d), 500, 5000) * env(d, .05, .5) * (np.abs(bp(nz(d), 20, 30)) > .012 * 1) * .22 * grit
    return verb(drive(add(b, s * 1.6, c, g), 2.6), 2.0, .55, wet, 1800)


def main():
    for i in range(5):
        save(f'rifle_{i}', shot(1.5, 1.6, .8, .5, .045, 170))
        save(f'mg_ussr_{i}', shot(1.1, 1.5, 1.0, .34, .035, 140, .25), .8)
        save(f'mg_ger_{i}', shot(1.6, 1.2, .7, .26, .022, 190, .22), .8)
        save(f'smg_{i}', shot(.8, 1.4, .5, .26, .026, 210, .2), .7)
        save(f'tank_mg_{i}', shot(.9, 1.5, 1.2, .34, .035, 120, .25), .75)
    for i in range(4):
        save(f'tank_{i}', add(boom(2.4, 85, .28, .1), shot(2.2, 2, 1.5, .6, .06, 110) * .8))
        save(f'tank_heavy_{i}', add(boom(3.0, 62, .40, .15), shot(2.4, 2, 1.8, .6, .08, 90) * .8))
        save(f'explosion_{i}', boom(2.8, 66, .42, 1.3))
        save(f'explosion_far_{i}', bp(boom(3.2, 48, .7, .0, .8), 20, 240), .8)
        # ricochet: falling whistle with a metallic start
        d = .55
        f0 = r.uniform(3200, 5200)
        w = sweep(d, f0, f0 * r.uniform(.35, .55), .22) * env(d, .004, .13) * (1 + .4 * np.sin(2 * np.pi * r.uniform(28, 50) * T(d)))
        save(f'ricochet_{i}', verb(add(w * .5, bp(nz(d), 2500, 9000) * env(d, .0005, .012)), .6, .2, .3), .6)
        ring = sum(np.sin(2 * np.pi * fr * r.uniform(.95, 1.05) * T(1.0)) * np.exp(-T(1.0) / q) for fr, q in ((310, .25), (742, .20), (1190, .14), (2130, .08), (3370, .05)))
        save(f'armor_{i}', verb(drive(add(ring * .5, bp(nz(.2), 500, 6000) * env(.2, .0005, .02) * 2), 1.8), .8, .25, .3), .85)
        save(f'dirt_{i}', add(bp(nz(.3), 200, 2600) * env(.3, .002, .035), bp(nz(.3), 2000, 7000) * env(.3, .01, .05) * .25), .55)
        save(f'step_{i}', add(bp(nz(.22), 90, 700) * env(.22, .004, .025) * 1.4, bp(nz(.22), 1200, 5000) * env(.22, .012, .03) * .35), .4)
        save(f'hammer_{i}', verb(add(bp(nz(.3), 600, 3000) * env(.3, .0005, .012) * 1.3, np.sin(2 * np.pi * r.uniform(260, 420) * T(.3)) * env(.3, .001, .04)), .5, .15, .3), .5)
        save(f'bolt_{i}', add(*[late(bp(nz(.06), 1500, 8000) * env(.06, .0005, .008) * g, t + r.uniform(0, .02)) for t, g in ((0, .8), (.12, .5), (.30, .6), (.42, 1))]), .35)
    for i in range(2):
        d = 4.5
        crumble = sum(late(bp(nz(.5), 150, r.uniform(900, 3500)) * env(.5, .003, r.uniform(.03, .10)) * r.uniform(.3, 1), t) [:int(d * SR)] if True else 0 for t in [0]) if False else np.zeros(int(d * SR))
        for t in np.sort(r.gamma(2., .7, 90)):
            if t < d - .6:
                x = bp(nz(.5), 120, r.uniform(700, 3500)) * env(.5, .003, r.uniform(.03, .11)) * r.uniform(.3, 1)
                k = int(t * SR)
                crumble[k:k + len(x)] += x
        save(f'collapse_{i}', verb(drive(add(crumble, bp(nz(d), 20, 160) * env(d, .1, 1.1) * 5), 1.6), 1.5, .4, .3, 2500), .95, .3)
    save('reload', add(*[late(x, t) for x, t in ((bp(nz(.12), 800, 5000) * env(.12, .0005, .02), 0), (bp(nz(.5), 300, 1800) * env(.5, .1, .15) * .4, .15), (bp(nz(.2), 200, 3000) * env(.2, .0005, .04) * 1.6, .62), (np.sin(2 * np.pi * 480 * T(.4)) * env(.4, .001, .09) * .5, .63))]), .55)
    # engines: firing pulses of a 12 cylinder diesel (V-2) and a petrol Maybach, through body resonances
    for name, f0, rough, hi in (('engine_diesel', 34, .35, 900), ('engine_petrol', 48, .16, 1500)):
        d = 4.5
        t = T(d)
        ph = np.cumsum(f0 * (1 + .012 * bp(nz(d), 0, 5) / .02 * .02)) / SR
        x = np.zeros_like(t)
        for h in range(1, 14):
            x += np.sin(2 * np.pi * ph * h + r.uniform(0, 6)) / h ** (.75 if name.endswith('l') else .9) * (1 + rough * np.sin(2 * np.pi * ph * .5 + h))
        puls = (np.sin(2 * np.pi * ph * 2) > .55) * bp(nz(d), 120, hi) * 3
        x = drive(bp(x * .5 + puls + bp(nz(d), 40, hi) * .5, 30, hi), 1.4)
        save(name, loop(x), .7, 0, 'ogg')
    d = 4.5
    x = np.zeros(int(d * SR))
    for k in range(int(d * 13)):
        s = int((k / 13 + r.uniform(0, .012)) * SR)
        q = add(bp(nz(.14), 700, 5200) * env(.14, .001, .018), sum(np.sin(2 * np.pi * f * T(.14)) for f in r.uniform(500, 2600, 4)) * env(.14, .001, .03) * .10) * r.uniform(.4, 1)
        e = min(len(x), s + len(q))
        x[s:e] += q[:e - s]
    save('tracks', loop(x + bp(nz(d), 100, 900) * .15), .5, 0, 'ogg')
    d = 6.5
    x = bp(nz(d), 60, 700) * (1 + .5 * bp(nz(d), 0, 3) / .01 * .012) * .8
    for t in r.uniform(0, d - .1, 130):
        q = bp(nz(.05), 1200, 9000) * env(.05, .0004, r.uniform(.002, .010)) * r.uniform(.3, 1.8)
        x[int(t * SR):int(t * SR) + len(q)] += q
    save('fire', loop(x), .55, 0, 'ogg')
    # ambience: wind plus a far front line
    d = 41
    g = np.interp(T(d), np.linspace(0, d, 24), r.uniform(.35, 1, 24))
    x = bp(nz(d), 90, 420) * g * .6 + bp(nz(d), 420, 1500, 1) * g ** 3 * .10
    for t in r.uniform(0, d - 5, 26):
        b = bp(boom(2.6, r.uniform(38, 60), .5, 0, .7), 20, r.uniform(110, 260))
        b *= r.uniform(.2, .8) / np.abs(b).max() * .45
        x[int(t * SR):int(t * SR) + len(b)] += b[:len(x) - int(t * SR)]
    for t in r.uniform(0, d - 3, 9):
        for k in range(r.randint(5, 14)):
            q = bp(shot(.2, 1, .6, .22, .03, 140, .5), 100, 900)
            q *= .045 / np.abs(q).max()
            s = int((t + k * .085) * SR)
            if s + len(q) < len(x):
                x[s:s + len(q)] += q
    save('ambience', loop(x, 2), .6, 0, 'ogg')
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


main()
