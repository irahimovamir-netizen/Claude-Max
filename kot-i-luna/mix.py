"""Original score + procedural foley for «Кот и Луна». Reads events.json (exported from film.js) → out/mix.wav, out/score.wav"""
import json, os, sys
import numpy as np, soundfile as sf
LIB = os.environ['LIB']; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, LIB + '/core/audio')
import sampler as S, sfx as X
SR = 48000; assert X.SR == SR
E = json.load(open(HERE + '/events.json')); DUR = E['dur']; EV = E['ev']; BT = .6; rng = np.random.default_rng(7)
ev = []
def n(bar, beat, inst, p, d=1, v=.6, pan=0., g=1.):
    for q in (p if isinstance(p, (list, tuple)) else [p]): ev.append(dict(t=((bar - 1) * 4 + beat) * BT + (rng.normal(0, .004) if beat % 4 else 0), inst=inst, pitch=q, dur=d * BT, vel=v, pan=pan, gain=g))
def motif(bar, inst, tr=0, v=.7, pan=0., g=1., notes=(('D4', 0, .5), ('F#4', .5, .5), ('A4', 1, 1), ('B4', 2, .5), ('A4', 2.5, 1.5))):
    for p, b, d in notes: n(bar, b, inst, S.midi_name(S.midi(p) + tr) if hasattr(S, 'midi_name') else up(p, tr), d, v, pan, g)
NN = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
def mid(p): i = 2 if p[1] == '#' else 1; return NN.index(p[:i]) + 12 * (int(p[i:]) + 1)
def up(p, k): m = mid(p) + k; return NN[m % 12] + str(m // 12 - 1)
def arp(bar, ch, inst='harp', step=.5, v=.45, pan=.2, g=1., beats=4):
    for i in range(int(beats / step)): n(bar, i * step, inst, ch[i % len(ch)], 1.5, v * (1 if i % 4 == 0 else .82), pan, g)
def pad(bar, ch, bars=1, v=.4, g=.5):
    for i, p in enumerate(ch): n(bar, 0, 'cellos' if mid(p) < 60 else 'violins', p, bars * 4 + .3, v, (-.35, .1, .35, .2)[i % 4], g)
K = 'kalimba'
# 1–5 the roof: a question
motif(1, K, v=.75); n(1, 0, 'cellos_pizz', 'D3', 2, .4, -.2, .8)
motif(2, K, notes=(('D4', 0, .5), ('F#4', .5, .5), ('B4', 1, 1), ('A4', 2, .5), ('F#4', 2.5, 1.5))); n(2, 0, 'cellos_pizz', 'B2', 2, .45, -.2); n(2, 2, 'cellos_pizz', 'F#3', 2, .35, -.2)
motif(3, K, notes=(('B3', 0, .5), ('D4', .5, .5), ('G4', 1, 1), ('A4', 2, .5), ('B4', 2.5, 1.5))); n(3, 0, 'cellos_pizz', 'G2', 2, .45, -.2); arp(3, ['G3', 'B3', 'D4', 'G4'], v=.3)
arp(4, ['E3', 'G3', 'B3', 'D4', 'G4', 'D4', 'B3', 'G3'], v=.38); pad(4, ['E3', 'B3', 'G4'], v=.3, g=.4); n(4, 0, 'glockenspiel', 'B5', 2, .35, .3, .5); n(4, 1, 'glockenspiel', 'D6', 2, .35, .3, .5); n(4, 2, 'glockenspiel', 'G6', 3, .4, .3, .5)
arp(5, ['A2', 'E3', 'A3', 'C#4', 'E4', 'C#4', 'A3', 'E3'], v=.42); pad(5, ['A2', 'E3', 'C#4', 'A4'], v=.36, g=.45); n(5, 3, K, 'A4', .5, .6); n(5, 3.5, K, 'C#5', .5, .7)
# 6–9 the drawing board: busy pizzicato
for b, r, ch in [(6, 'D', ('F#3', 'A3', 'D4')), (7, 'G', ('G3', 'B3', 'D4')), (8, 'B', ('F#3', 'B3', 'D4')), (9, 'A', ('G3', 'A3', 'C#4'))]:
    lo = {'D': 'D2', 'G': 'G2', 'B': 'B1', 'A': 'A1'}[r]
    for q in (0, 2): n(b, q, 'contrabass_pizz', lo if q == 0 else up(lo, 7), 1, .6, -.1, .95)
    for q in (1, 3): n(b, q, 'violas_pizz', list(ch), .6, .5, .25, .7)
    for q in (1.5, 3.5): n(b, q, 'violas_pizz', ch[-1], .4, .35, .25, .7)
for b, L in [(6, [('D4', 0, .5), ('F#4', .5, .5), ('A4', 1, .5), ('F#4', 1.5, .5), ('B4', 2, .5), ('A4', 2.5, .5), ('F#4', 3, 1)]), (7, [('G4', 0, .5), ('B4', .5, .5), ('A4', 1, .5), ('G4', 1.5, .5), ('D4', 2, .5), ('E4', 2.5, .5), ('G4', 3, 1)]),
             (8, [('F#4', 0, .5), ('D4', .5, .5), ('F#4', 1, .5), ('B4', 1.5, .5), ('A4', 2, 1)]), (9, [('C#4', 0, .5), ('E4', .5, .5), ('A4', 1, .5), ('G4', 2, .5), ('E4', 2.5, .5), ('C#5', 3, 1)])]:
    for p, q, d in L: n(b, q, K, p, d, .68); n(b, q, 'marimba', p, d, .4, -.25, .55)
for q in (3, 3.5): n(7, q, 'glockenspiel', 'D6' if q == 3 else 'G6', 1, .35, .35, .4)
n(9, 2, 'flute_stac', 'A5', .5, .5, .3, .5); n(9, 2.5, 'flute_stac', 'C#6', .5, .5, .3, .5); n(9, 3, 'flute_stac', 'E6', .5, .55, .3, .5)
# 10 fuse · 11–12 flight (acceleration) · 13 nothing
for i in range(8): n(10, i * .5, 'violas_pizz', ['B3', 'F#3'][i % 2], .4, .3 + i * .05, .25, .8); n(10, i * .5, 'cellos_pizz', 'B2', .4, .3 + i * .05, -.25, .8)
for i in range(4): n(10, 2 + i * .5, K, ['B3', 'D4', 'F#4', 'A4'][i], .5, .55 + i * .06)
for b, c, lo in [(11, ['G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5', 'D5'], 'G2'), (12, ['A3', 'C#4', 'E4', 'A4', 'C#5', 'E5', 'A5', 'E5'], 'A2')]:
    arp(b, c, step=.25, v=.55 if b == 11 else .68, g=.9); pad(b, [lo, up(lo, 7), c[1] if b == 11 else 'E4', 'D5' if b == 11 else 'E5'], v=.62 if b == 11 else .78, g=.75)
    for q in range(4): n(b, q, 'contrabass_pizz', up(lo, -12) if mid(lo) - 12 >= 28 else lo, .9, .6, -.1, .9)
for p, q, d in [('G5', 0, 1), ('A5', 1, 1), ('B5', 2, 1), ('D6', 3, 1)]: n(11, q, 'glockenspiel', p, d, .5, .2, .55); n(11, q, 'flute', p, d, .55, .15, .45)
for p, q, d in [('C#6', 0, 1), ('E6', 1, 1), ('C#6', 2, .5), ('E6', 2.5, .5), ('A6', 3, 1)]: n(12, q, 'glockenspiel', p, d, .55, .2, .55); n(12, q, 'flute', p, d, .6, .15, .45)
n(13, 2, 'vibraphone', 'A4', 4, .32, .1, .7); n(13, 3, 'vibraphone', 'F#5', 4, .28, .2, .7)
# 14–15 the hops: one landing every two beats · 16 the spoon · 17 silence
for i, (a, b) in enumerate([('D3', ['F#4', 'A4']), ('A2', ['E4', 'A4']), ('G2', ['D4', 'B4']), ('A2', ['E4', 'C#5'])]):
    B, q = 14 + i // 2, (i % 2) * 2
    n(B, q, 'cellos_pizz', a, 1, .5, -.2); n(B, q + .5, K, b[0], .5, .55); n(B, q + 1, K, b[1], 1, .6); n(B, q + 1, 'glockenspiel', up(b[1], 24 if mid(b[1]) + 24 >= 79 else 36), 1, .3, .3, .45)
n(16, 0, 'cellos_pizz', 'E3', 1, .5, -.2); n(16, .5, K, 'G4', .5, .5); n(16, 1, K, 'B4', 1, .55); n(16, 3, K, 'B4', .5, .5); n(16, 3.5, K, 'C#5', .5, .55)
# 18 no milk: the motif, alone and minor
for p, q, d in [('B3', 0, 1), ('D4', 1, 1), ('C#4', 2, 2)]: n(18, q, K, p, d, .42)
n(18, 2.33, 'vibraphone_bowed', 'A4', 5, .3, .2, .6)
# 19–21 the Earth
pad(19, ['G2', 'D3', 'B3', 'G4'], v=.42, g=.52); pad(20, ['F#2', 'D3', 'A3', 'F#4', 'A4'], v=.55, g=.55); pad(21, ['G2', 'D3', 'B3', 'D5'], v=.62, g=.55)
arp(19, ['G3', 'B3', 'D4', 'G4', 'B4', 'G4', 'D4', 'B3'], v=.35, g=.8); arp(20, ['F#3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3'], v=.45, g=.8); arp(21, ['G3', 'B3', 'D4', 'G4', 'D5', 'G4', 'D4', 'B3'], v=.45, g=.8)
motif(20, 'flute', 12, .5, .15, .55); motif(20, 'glockenspiel', 24, .35, .3, .45); n(21, 0, 'glockenspiel', ['D6', 'B6'], 4, .6, .2, .6); n(21, 2, 'flute', 'B5', 1, .45, .15, .5); n(21, 3, 'flute', 'A5', 1.2, .45, .15, .5)
# 22–28 home: the whole tune, answered
pad(22, ['D3', 'A3', 'F#4'], v=.34, g=.45); pad(23, ['G2', 'D3', 'B3'], v=.34, g=.45); motif(22, K, v=.72); arp(22, ['D3', 'A3', 'D4', 'F#4'], v=.3, g=.8); n(23, 0, K, 'B4', 1, .65); arp(23, ['G3', 'B3', 'D4', 'G4'], v=.32, g=.8, beats=2)
pad(24, ['E3', 'B3', 'G4'], v=.4, g=.5); arp(24, ['E3', 'G3', 'B3', 'D4', 'G4', 'D4', 'B3', 'G3'], v=.38); n(24, 0, 'glockenspiel', 'B5', 1, .35, .3, .5); n(24, 1, 'glockenspiel', 'D6', 1, .35, .3, .5); n(24, 2, 'glockenspiel', 'G6', 2, .42, .3, .5)
pad(25, ['A2', 'E3', 'C#4', 'G4'], v=.42, g=.5); arp(25, ['A2', 'E3', 'G3', 'C#4', 'E4', 'C#4', 'G3', 'E3'], v=.4)
for p, q, d in [('G4', 0, 1), ('F#4', 1, 1), ('E4', 2, 1), ('C#4', 3, 1)]: n(25, q, K, p, d, .6)
pad(26, ['D3', 'A3', 'F#4', 'D5'], v=.5, g=.6); motif(26, K, v=.78); motif(26, 'glockenspiel', 24, .4, .3, .5); arp(26, ['D3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3'], v=.42); n(26, 0, 'contrabass_pizz', 'D2', 3, .5)
pad(27, ['G2', 'D3', 'B3', 'G4'], v=.42, g=.5); n(27, 0, 'contrabass_pizz', 'G1', 3, .5); arp(27, ['G3', 'B3', 'D4', 'G4'], v=.36); motif(27, K, v=.65, notes=(('G4', 0, 1), ('F#4', 1, .5), ('E4', 1.5, .5), ('D4', 2, 2)))
pad(28, ['D3', 'A3', 'F#4'], v=.34, g=.45); n(28, 0, 'harp', ['D3', 'A3', 'D4', 'F#4'], 4, .4, .15); n(28, 1, K, 'A4', 1, .5); n(28, 2, K, 'D4', 2, .55); n(28, 2, 'glockenspiel', 'D7', 3, .35, .3, .45)
if '--need' in sys.argv: sys.exit()
names = sorted({e['inst'] for e in ev})
score = S.render(ev, dur=DUR + 3, master=False); score = np.asarray(S.room(score, size=.6, mix=.24), np.float64)
def gate(a, b, fi=.25, fo=.35):                              # the two silences: tails are cut like a lifted brush
    i0, i1 = int(a * SR), int(b * SR); g = np.ones(len(score)); f = int(fi * SR); o = int(fo * SR); g[i0:i0 + f] = np.linspace(1, .0, f); g[i0 + f:i1] = 0; g[i1:i1 + o] = np.linspace(0, 1, o); return g
score *= gate(28.8, 29.9)[:, None]; score *= gate(39.3, 40.75, .5, .02)[:, None]
# ---------- foley ----------
fx = np.zeros((int((DUR + 3) * SR), 2)); amb = np.zeros_like(fx); t_ = X.t_
def put(x, at, g=1., pan=0., b=None):
    b = fx if b is None else b; i = int(at * SR); m = min(len(x), len(b) - i)
    if m <= 0: return
    p0, p1 = pan if isinstance(pan, tuple) else (pan, pan); p = np.linspace(p0, p1, m); b[i:i + m, 0] += x[:m] * g * np.cos((p + 1) * np.pi / 4) * 1.2; b[i:i + m, 1] += x[:m] * g * np.sin((p + 1) * np.pi / 4) * 1.2
def env(d, a, r): m = int(round(d * SR)); e = np.ones(m); A, R = int(a * SR), int(r * SR); e[:A] *= np.linspace(0, 1, A) ** 1.5; e[-R:] *= np.linspace(1, 0, R) ** 1.5; return e
def brush(d): t = t_(d); return X.norm(X.bp(X.noise(d), 900, 5200) * env(d, d * .2, d * .4) * (.62 + .38 * np.sin(2 * np.pi * 8.5 * t + 3 * np.sin(5 * t))))
def pencil(d): t = t_(d); return X.norm(X.bp(X.noise(d), 2400, 7500) * np.clip(np.sin(2 * np.pi * 5.6 * t + 1.7 * np.sin(2 * np.pi * 1.3 * t)), .04, 1) ** 1.4 * env(d, .03, .08))
def tone(f0, f1, d, tau, h=(1,)): t = t_(d); f = f0 + (f1 - f0) * (t / d) ** .6; ph = 2 * np.pi * np.cumsum(f) / SR; return sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(h)) * np.exp(-t / tau) * np.minimum(1, t / .004)
def glass(f, d, tau): t = t_(d); return X.norm(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (tau * q)) for r, a, q in [(1, 1, 1), (2.32, .5, .6), (4.25, .3, .35), (6.63, .15, .2)]) * np.minimum(1, t / .001))
def voice(d, f, am=0.): # a small cat's trill
    t = t_(d); fr = np.interp(t / d, np.linspace(0, 1, len(f)), f); ph = 2 * np.pi * np.cumsum(fr * (1 + .01 * np.sin(2 * np.pi * 6 * t))) / SR; s = sum(np.sin(k * ph) / k ** .9 for k in range(1, 14)); s = X.bp(s, 500, 1300) * 1.2 + X.bp(s, 1900, 3200) * .6 + X.lp(s, 700) * .5
    if am: s *= .5 + .5 * np.clip(np.sin(2 * np.pi * am * t), -.6, 1)
    return X.norm(s * env(d, d * .18, d * .4))
def purr(d): t = t_(d); r = 1 + .06 * np.sin(2 * np.pi * .42 * t); ph = np.cumsum(25 * r) / SR; p = np.exp(-(ph % 1) * 7); return X.norm(X.bp(X.noise(d), 90, 620) * p * (.7 + .3 * np.sin(2 * np.pi * .42 * t)) * env(d, .8, 1.2))
def crickets(d):
    t = t_(d); o = np.zeros(len(t))
    for f, r, ph in [(4350, 1.9, 0), (3980, 1.55, .4)]: c = ((t * r + ph) % 1); o += np.sin(2 * np.pi * f * t) * (c < .34) * np.clip(np.sin(2 * np.pi * 38 * t), 0, 1) * np.sin(np.pi * np.clip(c / .34, 0, 1))
    return o * .5
for e in EV:
    k, at, d, g, pan = e['type'], e['t'], e.get('d', .5), e.get('g', 1.), e.get('pan', 0.)
    if k == 'brush': put(brush(d), at, .20 * g, (pan - .45, pan + .45))
    elif k == 'pencil': put(pencil(max(.35, d)), at, .085 * g, (pan - .12, pan + .12))
    elif k == 'lick': [put(X.norm(X.bp(X.noise(.16), 700, 2600) * env(.16, .05, .09)) + .5 * tone(300, 620, .16, .08), at + i * .3, .10) for i in range(2)]
    elif k == 'jar': put(X.thump(1., 120), at, .4, .35); put(glass(1180, 1.4, .28), at, .22, .35); put(glass(1560, .8, .14), at + .09, .08, .4)
    elif k == 'mrr': put(voice(.55, [420, 560, 700, 620], 27), at, .16, .3)
    elif k == 'mrrq': put(voice(.5, [380, 430, 640, 820], 24), at, .17, 0)
    elif k == 'fuse': put(X.norm(X.hp(X.noise(d), 3000) * np.linspace(.25, 1, int(round(d * SR))) * env(d, .1, .03)), at, .12)
    elif k == 'blast':
        t = t_(d); shp = np.interp(t, [0, .06, 1.4, 3.2, 4.5, d], [0, 1, .85, .7, .4, 0]); r = X.norm(X.brown(d)); put(X.norm((X.lp(r, 420) * 1.3 + X.bp(X.noise(d), 300, 2600) * .20) * shp * (.85 + .15 * np.sin(2 * np.pi * 13 * t))), at, .52)
        put(X.norm(X.bp(X.noise(d), 700, 2400) * np.interp(t, [0, 2, 3.4, d], [0, .9, .5, 0])), at, .10, (-.6, .6)); put(X.thump(1., 48), at, .6)
    elif k == 'spring': put(tone(210, 470, .34, .13, (1, .25)), at, .14, pan)
    elif k == 'land': put(X.thump(1., 82), at, .34, pan); put(X.norm(X.bp(X.noise(.7), 500, 2200) * X.env_exp(.7, .16)), at, .07, pan)
    elif k == 'dig': put(X.norm(X.bp(X.noise(.3), 350, 3200) * X.env_exp(.3, .06)), at, .28, .2); put(X.thump(1., 110), at, .22, .2)
    elif k == 'scrape': q = t_(.5); put(X.norm((X.bp(X.noise(.5), 1600, 5200) + .6 * X.bp(X.noise(.5), 2850, 3050)) * env(.5, .12, .2) * (.7 + .3 * np.sin(2 * np.pi * 31 * q))), at, .19, (.1, .35))
    elif k == 'dust': put(X.norm(X.hp(X.lp(X.noise(d), 5200), 1500) * np.interp(t_(d), [0, .15, d], [0, 1, 0]) ** 1.6 * (.6 + .4 * np.repeat(rng.random(int(d * 60) + 2), 800)[:int(round(d * SR))])), at, .07, (.15, .3))
    elif k == 'shine': t = t_(2.6); put(X.norm(sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((1174.7, 1760, 2349.3))) * env(2.6, 1.2, 1.2)), at, .05, .4)
    elif k == 'window': put(glass(2349.3, 2.4, .7), at, .26, .2)
    elif k == 'drip': put(tone(900, 1900, .22, .05), at, .20, -.35); put(tone(1100, 2100, .18, .04), at + .16, .08, -.35)
    elif k == 'lap': put(tone(420, 980, .12, .045), at, .20); put(X.norm(X.bp(X.noise(.14), 900, 3400) * env(.14, .03, .09)), at - .03, .12)
    elif k == 'purr': put(purr(d), at, .42)
    elif k == 'stamp': put(X.thump(1., 88), at, .6, .3); put(X.clack(.7, 1.), at, .12, .3)
def bed(x, a, b, g, fi=.8, fo=.8): m = int(round((b - a) * SR)); y = x[:m] * env(b - a, fi, fo); put(y, a, g, -.3, amb); put(np.roll(y, 9000), a, g, .4, amb)
night = crickets(16); wind = X.norm(X.bp(X.brown(14), 120, 900)); room = X.norm(X.lp(X.brown(12), 500))
bed(night, 0, 12.4, .030, 1.6, .9); bed(wind, 0, 12.4, .05); bed(room, 12, 22, .035); bed(night, 21.6, 25.2, .026, .5, 1.5); bed(wind, 21.6, 28.6, .10, .6, 1.); bed(night, 50.4, 61.4, .028); bed(wind, 50.4, 61.4, .045); bed(room, 60.6, 67.8, .03)
hum = X.norm(np.sin(2 * np.pi * 73.4 * t_(22)) + .6 * np.sin(2 * np.pi * 110.1 * t_(22)) + .3 * X.lp(X.brown(22), 200)); bed(hum, 29.4, 50.8, .016, 1.5, 1.5)
fx = np.asarray(S.room(fx.astype(np.float32), size=.35, mix=.12), np.float64)
rms = lambda x: np.sqrt((x ** 2).mean()); act = score[np.abs(score).max(1) > .002]; score *= .1 / rms(act)
duck = np.ones(len(score)); 
for a, b, q in [(24, 27.8, .72), (47.9, 48.5, .75), (52.4, 53.4, .7), (57.4, 59.6, .85)]: duck[int(a * SR):int(b * SR)] = q
duck = X.lp(duck, 4, 1); N = int(DUR * SR); fx *= 1.9; amb *= 1.5; mix = (score * duck[:len(score), None])[:N] + (fx + amb)[:N]
fade = np.ones(N); f = int(.5 * SR); fade[-f:] = np.linspace(1, 0, f); mix *= fade[:, None]
mix = np.stack([X.limit(mix[:, i] / np.abs(mix).max() * 1.35, .9) for i in (0, 1)], 1); os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', mix, SR, subtype='PCM_24')
print('events', len(ev), names); open(HERE + '/out/inst.txt', 'w').write('\n'.join(S.credits(names)))
for a in range(0, int(DUR), 4): s = mix[a * SR:(a + 4) * SR]; print(a, round(20 * np.log10(rms(s) + 1e-9), 1), end=' | ')
F = np.abs(np.fft.rfft(mix.mean(1))) ** 2; fr = np.fft.rfftfreq(N, 1 / SR); print('\nbands dB', [round(10 * np.log10(F[(fr >= a) & (fr < b)].sum() / F.sum()), 1) for a, b in [(20, 120), (120, 500), (500, 2000), (2000, 8000), (8000, 20000)]])
if os.environ.get('LEVELS'):
    for nm, a, b in [('brush', 7.2, 7.8), ('pencil', 13.5, 14), ('jar', 17.4, 17.7), ('mrr', 18.2, 18.7), ('blast', 24, 27), ('hop', 33.6, 34), ('scrape', 37.6, 38.1), ('dust', 39.6, 40.6), ('window', 48, 48.6), ('lap', 57.6, 58), ('purr', 63, 66), ('stamp', 62.4, 62.7), ('night', 5, 5.4)]:
        i, j = int(a * SR), int(b * SR); print(f'{nm:7} fx {20*np.log10(rms((fx+amb)[i:j])+1e-9):6.1f}  music {20*np.log10(rms(score[i:j])+1e-9):6.1f}')
