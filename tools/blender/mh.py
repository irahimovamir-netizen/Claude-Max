"""MakeHuman CC0 body data -> numpy arrays in metres, Blender axes, facing +Y (= Godot -Z).

Data: `npm pack ara3d-data@1.4.0`, unpack, set MH_DATA=<...>/package/assets
"""
import gzip, json, os, struct
import numpy as np

A = os.environ.get('MH_DATA', '/tmp/claude-0/s/455983722949/scratchpad/tools/ara/package/assets').rstrip('/') + '/'
_T = dict(Float32Array='f4', Uint32Array='u4', Uint16Array='u2', Int16Array='i2', Uint8Array='u1')


def load(f):
    b = open(A + f, 'rb').read()
    b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    n = struct.unpack('<I', b[4:8])[0]
    j = json.loads(b[8:8 + n])
    d = b[8 + n:]
    return j['meta'], {a['name']: np.frombuffer(d, '<' + _T[a['type']], a['length'], a['offset']) for a in j['arrays']}


BM, BA = load('base.pack')
TM, TA = load('targets.pack')
_d = [(TA[a + 'lo'].astype('i4') | (TA[a + 'hi'].astype('i4') << 8)) for a in 'xyz']


def human(weights):
    P = BA['positions'].reshape(-1, 3).astype('f8').copy()
    for n, w in weights.items():
        o, c, s = TM['targets'][n]
        idx = np.cumsum(TA['idx'][o:o + c].astype('i8'))
        for k in range(3):
            v = (np.cumsum(_d[k][o:o + c].astype('i8')) & 65535).astype('u2').astype('i2')
            np.add.at(P[:, k], idx, v * s * w)
    return P


def fit(f, P):
    m, a = load(f)
    r = a['refs'].reshape(-1, 3)
    w = a['weights'].reshape(-1, 3)
    sc = np.array([abs(P[i][k] - P[j][k]) / d for k, (i, j, d) in enumerate(m['scale'])])
    V = (P[r] * w[:, :, None]).sum(1) + a['offsets'].reshape(-1, 3) * sc
    return a, V, r, w


def to_blender(V):
    return np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1) * 0.1


def weights():
    n = len(BA['wOff']) - 1
    W = np.zeros((n, len(BM['bones'])))
    k = np.repeat(np.arange(n), np.diff(BA['wOff']))
    np.add.at(W, (k, BA['wBone']), BA['wVal'])
    return W[:19158]


def joints(P):
    B = to_blender(P)
    return {k: B[v].mean(0) for k, v in BM['joints'].items()}
