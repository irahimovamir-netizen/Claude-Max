"""Every tank must have its own gun sound, and no two may sound alike, a phone speaker included. python3 tests/test_guns.py"""
import glob, itertools, os
import numpy as np
import soundfile as sf

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(R + '/data/units/*_tank_*.tres'))
F, bad = {}, 0
for k in ids:
    for v in range(3):
        if not os.path.exists(f'{R}/assets/audio/gun_{k}_{v}.wav'):
            print('FAIL no sound', k, v)
            bad += 1
    x, sr = sf.read(f'{R}/assets/audio/gun_{k}_0.wav')
    e = []
    for a, b in ((0, .06), (.06, .25), (.25, .9)):          # bang, body, echo
        y = x[int(a * sr):int(b * sr)]
        P, f = np.abs(np.fft.rfft(y, 2 ** 16)) ** 2, np.fft.rfftfreq(2 ** 16, 1 / sr)
        g = np.geomspace(220, 9000, 22)                      # what a phone can play
        e += [10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-6) for lo, hi in zip(g, g[1:])]
    F[k] = np.array(e) - np.mean(e)
D = sorted((float(np.sqrt(((F[a] - F[b]) ** 2).mean())), a, b) for a, b in itertools.combinations(F, 2))
for d, a, b in D[:4]:
    print(round(d, 2), a, b)
print('T-34 and KV-1:', round(float(np.sqrt(((F['ussr_tank_04'] - F['ussr_tank_06']) ** 2).mean())), 2))
bad += D[0][0] < 2.0
print('tanks', len(ids), 'guns failed', bad)
raise SystemExit(bad)
