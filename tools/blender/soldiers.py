"""Soldiers: MakeHuman CC0 body + clothes re-dyed into uniforms, scripted gear, one shared skeleton.

python3 soldiers.py ussr_inf_01 [--shot]   |   python3 soldiers.py heads   |   python3 soldiers.py all
"""
import sys
from scipy.ndimage import gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree
from PIL import Image
from kit import *
import mh

LIFT = .842
BASE = {'macrodetails/caucasian-male-young': 1, 'macrodetails/universal-male-young-averagemuscle-averageweight': .8,
        'macrodetails/universal-male-young-maxmuscle-averageweight': .2}
P0 = mh.human(BASE)
B0 = mh.to_blender(P0) + [0, 0, LIFT]
J0 = {k: v + [0, 0, LIFT] for k, v in mh.joints(P0).items()}
WOMEN = ('ussr_inf_04', 'ussr_inf_08')
FEMALE = any(a in WOMEN for a in sys.argv[1:])
BASE_F = {'macrodetails/caucasian-female-young': 1, 'macrodetails/universal-female-young-averagemuscle-averageweight': 1}
TEX = mh.A + 'textures/'

# ------------------------------------------------------------ skeleton (21 bones + weapon)
BONES = [  # name, parent, MakeHuman joint at head, joint at tail
    ('hips', None, 'spine05____head', 'spine04____head'),
    ('spine', 'hips', 'spine04____head', 'spine02____head'),
    ('chest', 'spine', 'spine02____head', 'neck01____head'),
    ('neck', 'chest', 'neck01____head', 'head____head'),
    ('head', 'neck', 'head____head', 'head____tail'),
]
for S in 'LR':
    BONES += [(f'clav.{S}', 'chest', f'clavicle.{S}____head', f'upperarm01.{S}____head'), (f'uarm.{S}', f'clav.{S}', f'upperarm01.{S}____head', f'lowerarm01.{S}____head'),
              (f'farm.{S}', f'uarm.{S}', f'lowerarm01.{S}____head', f'wrist.{S}____head'), (f'hand.{S}', f'farm.{S}', f'wrist.{S}____head', f'finger3-1.{S}____head'),
              (f'thigh.{S}', 'hips', f'upperleg01.{S}____head', f'lowerleg01.{S}____head'), (f'shin.{S}', f'thigh.{S}', f'lowerleg01.{S}____head', f'foot.{S}____head'),
              (f'foot.{S}', f'shin.{S}', f'foot.{S}____head', f'toe3-1.{S}____head')]
BN = [b[0] for b in BONES]
_direct = {'root': 'hips', 'spine05': 'hips', 'spine04': 'spine', 'spine03': 'spine', 'spine02': 'chest', 'spine01': 'chest', 'neck01': 'neck', 'neck02': 'neck', 'neck03': 'neck', 'head': 'head'}
for S in 'LR':
    _direct |= {f'pelvis.{S}': 'hips', f'clavicle.{S}': f'clav.{S}', f'shoulder01.{S}': f'clav.{S}', f'upperarm01.{S}': f'uarm.{S}', f'upperarm02.{S}': f'uarm.{S}', f'lowerarm01.{S}': f'farm.{S}',
                f'lowerarm02.{S}': f'farm.{S}', f'wrist.{S}': f'hand.{S}', f'upperleg01.{S}': f'thigh.{S}', f'upperleg02.{S}': f'thigh.{S}', f'lowerleg01.{S}': f'shin.{S}', f'lowerleg02.{S}': f'shin.{S}', f'foot.{S}': f'foot.{S}'}
_par = {b['name']: b['parent'] for b in mh.BM['bones']}


def reduced():
    W = mh.weights()
    R_ = np.zeros((len(W), len(BN)))
    for i, b in enumerate(mh.BM['bones']):
        n = b['name']
        while n not in _direct:
            n = _par[n]
        R_[:, BN.index(_direct[n])] += W[:, i]
    return R_ / np.maximum(R_.sum(1, keepdims=True), 1e-9)


W0 = reduced()


def frame_(a, b):
    d = (b - a) / np.linalg.norm(b - a)
    x = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1))
    x /= np.linalg.norm(x)
    return np.stack([x, d, np.cross(x, d)], 1)


def warp(V, W):
    """Moves points of the female body onto the common skeleton, bone by bone."""
    if not FEMALE:
        return V
    out = np.zeros_like(V)
    for i, (n, _, h, t) in enumerate(BONES):
        a0, a1, b0, b1 = JF[h], JF[t], J0[h], J0[t]
        k = np.linalg.norm(b1 - b0) / np.linalg.norm(a1 - a0)
        A = frame_(b0, b1) @ np.diag([1, k, 1]) @ frame_(a0, a1).T
        out += ((V - a0) @ A.T + b0) * W[:, i:i + 1]
    return out


if FEMALE:
    P0 = mh.human(BASE_F)
    _B = mh.to_blender(P0)
    JF = {k: v for k, v in mh.joints(P0).items()}
    _l = J0['foot.L____head'][2] - JF['foot.L____head'][2]
    JF = {k: v + [0, 0, _l] for k, v in JF.items()}
    B0 = warp(_B + [0, 0, _l], W0)
    FLIFT = _l


def rot_axis(a, deg):
    return np.array(Matrix.Rotation(R(deg), 3, Vector(a)))


def curl(B):
    """Bake a gripping hand pose into the fingers (no finger bones in game)."""
    W = mh.weights()
    names = [b['name'] for b in mh.BM['bones']]
    out = B.copy()
    for S in 'LR':
        wr, i, p = J0[f'wrist.{S}____head'], J0[f'finger2-1.{S}____head'], J0[f'finger5-1.{S}____head']
        n = np.cross(i - wr, p - wr)
        n /= np.linalg.norm(n)
        if n[2] > 0:
            n = -n
        T = {}
        for f in range(1, 6):
            M = np.eye(4)
            for k, a in zip((1, 2, 3), (48, 62, 38) if f > 1 else (12, 30, 25)):
                h, t = J0[f'finger{f}-{k}.{S}____head'], J0[f'finger{f}-{k}.{S}____tail']
                d = (t - h) / np.linalg.norm(t - h)
                pn = n if f > 1 else (n * .5 + (p - i) / np.linalg.norm(p - i) * .8)
                ax = np.cross(d, pn)
                ax /= np.linalg.norm(ax)
                A = np.eye(4)
                A[:3, :3] = rot_axis(ax, a)
                A[:3, 3] = h - A[:3, :3] @ h
                M = M @ A
                T[f'finger{f}-{k}.{S}'] = M
        idx = [names.index(k) for k in T]
        w = W[:, idx]
        rest = 1 - w.sum(1)
        H = np.concatenate([B, np.ones((len(B), 1))], 1)
        q = B * rest[:, None]
        for c, k in enumerate(T):
            q += (H @ T[k].T)[:, :3] * w[:, c:c + 1]
        m = w.sum(1) > 0
        out[m] = (out[m] - B[m]) + q[m]
    return out


B1 = curl(B0)
TREE = cKDTree(B0[:13380])


# ------------------------------------------------------------ mesh helpers
def add_weights(ob, W):
    for i, n in enumerate(BN):
        g = ob.vertex_groups.new(name=n)
        for v in np.nonzero(W[:, i] > .01)[0]:
            g.add([int(v)], float(W[v, i]), 'REPLACE')
    return ob


def rigid(obs, bone=None, at=None, blend=None):
    """Weight whole objects to one bone, or to the averaged weights at a body point."""
    for o in obs:
        n = len(o.data.vertices)
        if bone:
            W = np.zeros((n, len(BN)))
            W[:, BN.index(bone)] = 1
        else:
            w = W0[TREE.query(at, 12)[1]].mean(0)
            W = np.tile(w / w.sum(), (n, 1))
        add_weights(o, W)
    return obs


def near(obs, k=10, torso=False):
    """Skin gear like the closest body surface."""
    for o in obs:
        V = np.array([v.co for v in o.data.vertices])
        W = W0[TREE.query(V, k)[1]].mean(1)
        if torso:
            for n in BN:
                if n.split('.')[0] in ('uarm', 'farm', 'hand'):
                    W[:, BN.index('chest')] += W[:, BN.index(n)]
                    W[:, BN.index(n)] = 0
        add_weights(o, W / W.sum(1, keepdims=True))
    return obs


def decimate(ob, tris_target):
    r = tris_target / max(1, tris(ob))
    if r < 1:
        m = ob.modifiers.new('d', 'DECIMATE')
        m.ratio = r
        m.use_collapse_triangulate = False
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        ob.modifiers.clear()
        ob.data = me
    return ob


def detail(tex, sigma=45, power=.8):
    """Cloth folds and seams of a source texture with its own colour removed."""
    out = f'{ROOT}/build/detail_{tex}.png'
    if not os.path.exists(out):
        im = np.asarray(Image.open(TEX + tex + '.jpg').convert('RGB')).astype('f4').mean(2) + 4
        s = sigma * im.shape[0] / 1024
        d = (im / gaussian_filter(im, s)) ** power
        Image.fromarray(np.clip(d * 128, 0, 255).astype('u1')).save(out)
    return out


def cloth_mat(col, tex=None, mud=.55, var=.18, strength=1.1, quilt=False, camo=None, worn=.3, splinter=False):
    g = G('uniform')
    z = g.xyz()[2]
    c = g.mix(g.noise(6, 6, .65), [x * (1 - var) for x in col], [min(1, x * (1 + var)) for x in col])
    if camo:
        for i, cc in enumerate(camo):
            if splinter:      # sharp cornered patches
                q = g.xyz(g.voro(7 + i * 2.6, out=1))[0]
                c = g.mix(g.math('GREATER_THAN', q, .60), c, cc)
            else:
                c = g.mix(g.ramp(g.noise(5 + i * 2, 1.2, .4), .56, .585), c, cc)
    normal = None
    if tex:
        c = g.mix(1., c, g.mix(1., g.img(detail(tex), cs='Non-Color'), (2, 2, 2), 'MULTIPLY'), 'MULTIPLY')
        p = TEX + tex + '_normal.jpg'
        if os.path.exists(p):
            nm = g.n('ShaderNodeNormalMap', uv_map='src')
            nm.inputs[0].default_value = strength
            g.put(nm.inputs[1], g.img(p, cs='Non-Color'))
            normal = nm.outputs[0]
    f = g.add(g.mul(g.noise(13, 4, .55, dist=.8), 1), g.mul(g.noise(220, 2), .15))
    if quilt:
        x, y = g.xyz()[0], g.xyz()[1]
        a = g.math('ARCTAN2', x, y)
        q = g.math('ABSOLUTE', g.math('SINE', g.mul(a, 11)))
        f = g.add(g.mul(f, .5), g.mul(g.ramp(q, 0, .5), 1.4))
        c = g.mix(g.mul(g.ramp(q, .22, 0), .55), c, [x_ * .3 for x_ in col])
    normal = g.bump(f, .55 if quilt else .4, .014, normal)
    # mud climbs from boots, on knees and elbows
    m = g.ramp(g.add(z, g.mul(g.noise(8, 6, .7), .55)), .95, .35)
    m = g.mx(m, g.mul(g.ramp(g.noise(5, 6, .7), .55, .7), .5))
    c = g.mix(g.mul(m, mud), c, g.mix(g.noise(30, 4), (.085, .062, .042), (.24, .185, .13)))
    c = g.mix(g.mul(g.edge(.012), worn), c, [min(1, x * 1.9 + .02) for x in col])
    return g.out(c, .95, 0, normal, .10, .85)


def skin_mat(tex, dirt=.35):
    g = G('skin')
    c = g.img(TEX + tex)
    c = g.mix(1., c, (.92, .84, .80), 'MULTIPLY')
    c = g.mix(g.mul(g.ramp(g.noise(16, 6, .7), .48, .7), dirt), c, (.10, .07, .05))
    return g.out(c, .62, 0, g.bump(g.noise(120, 3), .12, .002), .05, .8)


def slice_ring(V, F, o, n, up_hint, count=40, off=0.):
    """Convex outline of a mesh cut by plane (o, n), resampled evenly, pushed out by off."""
    o, n = np.array(o, float), np.array(n, float)
    n /= np.linalg.norm(n)
    u = np.cross(n, up_hint)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    d = (V - o) @ n
    pts = []
    for f in F:
        a = np.array(f)
        b = np.roll(a, -1)
        s = d[a] * d[b] < 0
        if s.any():
            t = d[a[s]] / (d[a[s]] - d[b[s]])
            pts.append(V[a[s]] + (V[b[s]] - V[a[s]]) * t[:, None])
    p = np.concatenate(pts) - o
    q = np.stack([p @ u, p @ v], 1)
    h = q[ConvexHull(q).vertices]
    c = h.mean(0)
    h2 = np.concatenate([h, h[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(h2, axis=0), axis=1))])
    t = np.linspace(0, s[-1], count, endpoint=False)
    r = np.stack([np.interp(t, s, h2[:, k]) for k in (0, 1)], 1)
    w = r - c
    r = c + w * (1 + off / np.linalg.norm(w, axis=1, keepdims=True))
    r = np.roll(r, -int(np.argmax(r[:, 0] - abs(r[:, 1]))), 0)
    return o + r[:, :1] * u + r[:, 1:] * v


class Man:
    def __init__(s, kit):
        reset()
        s.k = kit
        s.parts = []
        s.cl = None

    # ---- clothes
    def clothes(s, suit, top, bottom, legs):
        a, V, r, w = mh.fit(f'proxies/outfit_male_casualsuit0{suit}.pack', P0)
        W = (W0[r] * w[:, :, None]).sum(1).clip(0)
        W /= W.sum(1, keepdims=True)
        V = warp(mh.to_blender(V) + [0, 0, FLIFT if FEMALE else LIFT], W)
        sz = np.cumsum(a['faceSizes'])[:-1]
        F, U = np.split(a['faceVerts'], sz), np.split(a['faceUVs'], sz)
        uv = a['uvs'].reshape(-1, 2)
        fc = np.array([uv[u].mean(0) for u in U])
        if suit == 5:
            e = np.concatenate([np.stack([f, np.roll(f, 1)], 1) for f in F])
            _, l = connected_components(coo_matrix((np.ones(len(e)), e.T), (len(V), len(V))))
            fl = np.array([l[f[0]] for f in F])
            trouser, shirt = fl == 3, fl == 2
        else:
            trouser = (fc[:, 0] > .35) & (fc[:, 0] < .72)
            shirt = np.zeros(len(F), bool)
        # tuck trousers into boots / puttees
        tv = np.zeros(len(V), bool)
        for i in np.nonzero(trouser)[0]:
            tv[F[i]] = 1
        tk = s.k.get('tuck', .48)
        for S, sx in (('L', -1), ('R', 1)):
            kn, an = J0[f'lowerleg01.{S}____head'], J0[f'foot.{S}____head']
            k = tv & (V[:, 0] * sx > 0) & (V[:, 2] < tk)
            t = np.clip((V[k, 2] - an[2]) / (kn[2] - an[2]), 0, 1.2)
            ax = an[:2] + (kn - an)[:2] * t[:, None] + [0, -.012]
            sh = np.clip((tk - V[k, 2]) / .05, 0, 1)
            sc = 1 - .42 * sh
            V[k, :2] = ax + (V[k, :2] - ax) * sc[:, None]
            # breeches: a little fuller above the boots
            k = tv & (V[:, 0] * sx > 0) & (V[:, 2] > .50) & (V[:, 2] < .85)
            t = np.clip((V[k, 2] - kn[2]) / (.95 - kn[2]), 0, 1)
            hipj = J0[f'upperleg01.{S}____head']
            ax = kn[:2] + (hipj - kn)[:2] * t[:, None]
            V[k, :2] = ax + (V[k, :2] - ax) * (1 + .10 * np.sin(np.pi * np.clip((V[k, 2] - .5) / .35, 0, 1)))[:, None]
        t0 = f'outfit_male_casualsuit0{suit}'
        mt = cloth_mat(top, t0, **s.k.get('topk', {}))
        mb = cloth_mat(bottom, t0, mud=.7)
        ms = cloth_mat([x * .9 for x in top])
        for m, mask, tr in ((mt, ~trouser & ~shirt, 4200), (ms, shirt, 350), (mb, trouser, 2000)):
            idx = np.nonzero(mask)[0]
            if not len(idx):
                continue
            used = np.unique(np.concatenate([F[i] for i in idx]))
            mp = -np.ones(len(V), int)
            mp[used] = range(len(used))
            o = obj('cloth', V[used], [mp[F[i]] for i in idx], m, 180, np.concatenate([uv[U[i]] for i in idx]))
            add_weights(o, W[used])
            weld_uv(o)
            decimate(o, tr)
            s.parts.append(o)
        keep = ~trouser
        s.cl = (V, [F[i] for i in np.nonzero(keep)[0]])
        s.tr = (V, [F[i] for i in np.nonzero(trouser)[0]])
        s.dele = a['deleteVerts']
        # torso only outline (no sleeves)
        arm = W[:, [BN.index(b) for b in BN if b.split('.')[0] in ('uarm', 'farm', 'hand')]].sum(1)
        s.torso = (V, [f for f in (F if suit == 1 else s.cl[1]) if arm[f].max() < .35 and V[f][:, 2].min() > .9])
        return s

    def shoes(s, which='shoes03', col=(.045, .03, .022)):
        a, V, r, w = mh.fit(f'proxies/shoes_{which}.pack', P0)
        W = (W0[r] * w[:, :, None]).sum(1).clip(0)
        W /= W.sum(1, keepdims=True)
        V = warp(mh.to_blender(V) + [0, 0, FLIFT if FEMALE else LIFT], W)
        F = np.split(a['faceVerts'], np.cumsum(a['faceSizes'])[:-1])
        o = obj('shoes', V, F, leather(col), 60, a['uvs'].reshape(-1, 2)[a['faceUVs']])
        add_weights(o, W / W.sum(1, keepdims=True))
        decimate(o, 1000)
        s.parts.append(o)
        return s

    def legs(s, kind, col, top=.475):
        """High boots or puttees lofted around the shins."""
        V, F = B0[:13380], mh.BA['faceVerts'].reshape(-1, 4)
        F = F[(F < 13380).all(1)]
        for S, sx in (('L', -1), ('R', 1)):
            Fl = F[(V[F][:, :, 0] * sx > .05).all(1) & (V[F][:, :, 2] < .62).all(1)]
            kn, an = J0[f'lowerleg01.{S}____head'], J0[f'foot.{S}____head']
            rings = []
            zs = np.linspace(.085, top, 26 if kind == 'wrap' else 10)
            for i, z in enumerate(zs):
                t = (z - an[2]) / (kn[2] - an[2])
                c = an + (kn - an) * max(t, 0)
                off = .014 + .007 * max(0, (z - .3) / .17) if kind == 'boot' else .013 if kind == 'gaiter' else .009 + .004 * (i % 2)
                if kind == 'boot' and z < .24:
                    off += .006 * math.sin(z * 90)
                rings.append(slice_ring(V, Fl, (c[0], c[1], z), (0, 0, 1), (0, 1, 0), 16, off))
            if kind == 'boot':
                rings.append(rings[-1] * [1, 1, 1] - [0, 0, .012])
                rings[-1][:, :2] += (rings[-1][:, :2].mean(0) - rings[-1][:, :2]) * .1
            m = leather(col) if kind == 'boot' else cloth_mat(col, mud=.8)
            o = loft(m, rings, caps=False, smooth=70)
            W = np.zeros((len(o.data.vertices), len(BN)))
            z = np.array([v.co.z for v in o.data.vertices])
            f = np.clip((.17 - z) / .1, 0, .5)
            W[:, BN.index(f'shin.{S}')] = 1 - f
            W[:, BN.index(f'foot.{S}')] = f
            add_weights(o, W)
            s.parts.append(o)
        return s

    def hands(s, tex='skin_young_caucasian_male.jpg', gloves=None, up=.5):
        F = mh.BA['faceVerts'].reshape(-1, 4)
        UV = mh.BA['uvs'].reshape(-1, 2)[mh.BA['faceUVs'].reshape(-1, 4)]
        hw = W0[:, [BN.index('hand.L'), BN.index('hand.R')]].sum(1) + .5 * W0[:, [BN.index('farm.L'), BN.index('farm.R')]].sum(1)
        k = (hw[F] > up).all(1) & (F < 13380).all(1)
        f = F[k]
        used = np.unique(f)
        mp = -np.ones(len(B1), int)
        mp[used] = range(len(used))
        o = obj('hands', B1[used], mp[f], leather(gloves) if gloves else skin_mat(tex, .7), 180, UV[k].reshape(-1, 2))
        add_weights(o, W0[used])
        weld_uv(o)
        decimate(o, 1500)
        s.parts.append(o)
        return s

    def skirt(s, col, z0=1.02, z1=.80, flare=.022, **k):
        """Tunic skirt below the belt."""
        z0 = min(z0, s.tr[0][np.unique(np.concatenate(s.tr[1]))][:, 2].max() - .03)
        rings = []
        for i, z in enumerate(np.linspace(z0, z1, 6)):
            r = slice_ring(*s.tr, (0, 0, z), (0, 0, 1), (0, 1, 0), 44, .012 + flare * (i / 5) ** 1.2)
            a = np.arange(44) / 44 * 2 * np.pi
            c = r[:, :2].mean(0)
            r[:, :2] = c + (r[:, :2] - c) * (1 + .035 * (i / 5) * np.sin(a * 9 + 1) + .02 * (i / 5) * np.sin(a * 5))[:, None]
            r[:, 2] += .008 * np.sin(a * 4) * i / 5
            rings.append(r)
        rings.append(rings[-1] - [0, 0, -.004])
        rings[-1][:, :2] += (rings[-1][:, :2].mean(0) - rings[-1][:, :2]) * .05
        o = loft(cloth_mat(col, **k), rings, caps=False, smooth=80)
        V = np.array([v.co for v in o.data.vertices])
        t = np.clip((z0 - V[:, 2]) / (z0 - z1), 0, 1) * .55
        R_ = 1 / (1 + np.exp(-V[:, 0] * 35))
        W = np.zeros((len(V), len(BN)))
        W[:, BN.index('hips')] = 1 - t
        W[:, BN.index('thigh.R')] = t * R_
        W[:, BN.index('thigh.L')] = t * (1 - R_)
        add_weights(o, W)
        s.parts.append(o)
        return s

    # ---- gear
    def belt(s, z=1.03, h=.045, col=(.09, .05, .028), off=.008):
        s.bz = z
        r0 = slice_ring(*s.torso, (0, 0, z), (0, 0, 1), (0, 1, 0), 48, off)
        s.br = r0
        c = r0.mean(0)
        inn = lambda r, q: r + (c - r) * [q, q, 0]
        o = loft(leather(col), [inn(r0, .06) + [0, 0, -h / 2], r0 + [0, 0, -h / 2], r0 + [0, 0, h / 2], inn(r0, .06) + [0, 0, h / 2]], caps=False, smooth=30)
        s.parts += near([o], torso=True)
        p, n = s.at(90)
        s.parts += rigid([box(steel((.35, .33, .28), .1, 0, .35), (.055, .012, .045), p + n * .006, bevel=.004)], at=p)
        return s

    def at(s, deg, dz=0.):
        """Point on the belt ring and outward normal; 90 = front, 0 = right side, 270 = back."""
        a = R(deg)
        d = np.array([math.cos(a), math.sin(a), 0])
        c = s.br.mean(0)
        w = s.br - c
        i = int(np.argmax((w / np.linalg.norm(w, axis=1, keepdims=True)) @ d))
        return s.br[i] + [0, 0, dz], d

    def pouch(s, mat, deg, size, dz=-.02, bevel=.012, flap=True, tilt=0, extra=None):
        p, n = s.at(deg)
        q = (0, 0, deg - 90)
        obs = [box(mat, size, (0, size[1] / 2, 0), (tilt, 0, 0), bevel, 2)]
        if flap:
            obs.append(box(mat, (size[0] * 1.04, size[1] * 1.08, size[2] * .42), (0, size[1] / 2, size[2] * .31), (tilt, 0, 0), bevel, 2))
            obs.append(cyl(steel((.3, .28, .22), .2), .006, .01, (0, size[1] * 1.06, -size[2] * .02), 'y', 8))
        for o in obs:
            xf(o, tuple(p + [0, 0, dz]), q)
        s.parts += rigid(obs, at=p - n * .03)
        return s

    def strap(s, path_pts, w=.03, col=(.09, .05, .028), lift=.021, mat=None):
        """Band that hugs the clothes between rough waypoints."""
        V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
        t = cKDTree(V)
        P = []
        pts = np.array(path_pts, float)
        for a, b in zip(pts[:-1], pts[1:]):
            for i in range(7):
                P.append(a + (b - a) * i / 7)
        P.append(pts[-1])
        P = np.array(P)
        q = V[t.query(P, 5)[1]].mean(1)
        c = np.array([0, .01, 0])
        n = q - c
        n[:, 2] = np.where(q[:, 2] > 1.42, .12, 0)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        q = q + n * lift
        for _ in range(3):
            q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        tan = np.gradient(q, axis=0)
        sd = np.cross(tan, n)
        sd /= np.linalg.norm(sd, axis=1, keepdims=True)
        rings = [[q[i] - sd[i] * w / 2, q[i] - sd[i] * w / 2 + n[i] * .004, q[i] + sd[i] * w / 2 + n[i] * .004, q[i] + sd[i] * w / 2] for i in range(len(q))]
        o = loft(mat or leather(col), rings, smooth=40)
        s.parts += near([o], torso=True)
        return s

    def roll(s, col, r=.048):
        """Greatcoat roll over the left shoulder to the right hip."""
        n = np.array([.78, 0, .62])
        ring = slice_ring(*s.torso, (0, .0, 1.24), n, (0, 1, 0), 44, r * .72)
        rr = [r * (1 + .09 * math.sin(i * 2.1) + .05 * math.sin(i * 5.3)) for i in range(44)]
        o = tube(cloth_mat(col, mud=.4, var=.25), ring, rr, 12, True)
        V = np.array([v.co for v in o.data.vertices])
        W = np.zeros((len(V), len(BN)))
        t = np.clip((V[:, 2] - 1.02) / .22, 0, 1)
        t2 = np.clip((V[:, 2] - 1.2) / .15, 0, 1)
        W[:, BN.index('chest')] = t2
        W[:, BN.index('spine')] = (1 - t2) * t
        W[:, BN.index('hips')] = (1 - t2) * (1 - t)
        add_weights(o, W)
        s.parts.append(o)
        lo = ring[np.argmin(ring[:, 2])]
        k = [tube(leather(), [lo + np.array([.0, -.05, .02]) + [r * 1.08 * math.cos(a) * .7, 0, r * 1.08 * math.sin(a)] for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)], .006, 5, True)]
        s.parts += rigid(k, 'hips')
        return s

    def helmet(s, kind, col, net=None):
        c = J0['head____head'] + np.array([0, .006, .115])
        n, m = 36, 12
        rim = steel_paint(col)
        V, F = [], []
        for j in range(m + 5):
            for i in range(n):
                a = 2 * math.pi * i / n
                ca, sa = math.cos(a), math.sin(a)  # sa>0 front
                if kind == 'ssh40':
                    rx, ry, h = .118, .137, .128
                    low = -.012 - .012 * max(0, -sa) - .004 * abs(ca)
                    fl, dr = .014 + .006 * max(0, sa) ** 2, .022
                elif kind == 'm1':
                    rx, ry, h = .121, .141, .133
                    low = -.016 - .010 * max(0, -sa) - .012 * abs(ca) ** 2
                    fl, dr = .007 + .016 * max(0, sa) ** 3 + .004 * max(0, -sa), .013
                else:
                    rx, ry, h = .116, .134, .122
                    side = abs(ca) ** 1.5
                    low = .004 - .050 * side * (1 if sa < .55 else .5) - .058 * max(0, -sa) ** 1.2
                    fl = .012 + .030 * max(0, sa) ** 5 + .012 * side + .034 * max(0, -sa) ** 1.5
                    dr = .012 + .014 * side + .016 * max(0, -sa)
                if j <= m:
                    t = j / m * math.pi / 2
                    k = 1 - (1 - math.sin(t)) ** 1.0
                    e = math.sin(t) ** .86
                    z = h * math.cos(t) ** .92 if j < m else 0
                    z = z + low * (1 - math.cos(t)) ** 1.4
                    V.append((rx * e * ca, ry * e * sa, z))
                else:
                    f = (j - m) / 2
                    if j <= m + 2:
                        V.append(((rx + fl * f) * ca, (ry + fl * f) * sa, low - dr * f ** .8))
                    else:
                        g = j - m - 2
                        V.append(((rx + fl - .004 * g) * ca, (ry + fl - .004 * g) * sa, low - dr + (.004 if g == 1 else .02)))
        q = m + 5
        for j in range(q - 1):
            for i in range(n):
                k = (i + 1) % n
                F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k))
        o = obj('helmet', V, F, rim, 60)
        weld(o, 1e-4)
        obs = [o]
        if kind == 'm1':
            obs.append(tube(rim, [((.121 + .008) * math.cos(a), (.141 + .008 + .016 * max(0, math.sin(a)) ** 3) * math.sin(a), -.016 - .010 * max(0, -math.sin(a)) - .012 * abs(math.cos(a)) ** 2 - .013) for a in np.linspace(0, 2 * np.pi, 36, endpoint=False)], .0025, 5, True))
        elif kind == 'm40':
            for sx in (-1, 1):
                obs.append(cyl(rim, .007, .008, (sx * .114, .035, .035), 'x', 8))
        else:
            for a in (40, 140, 220, 320):
                obs.append(cyl(rim, .005, .006, (.112 * math.cos(R(a)), .13 * math.sin(R(a)), .02), rot=Vector((math.cos(R(a)), math.sin(R(a)), .2)).to_track_quat('Z', 'Y').to_matrix(), n=8))
        # leaves / scrim on the net
        if net and kind == 'm1':
            sm_ = cloth(tuple(x * .7 for x in net), 0, .2)
            q = lambda a, t: ((.1235 * math.sin(t) ** .86 * math.cos(a), .1435 * math.sin(t) ** .86 * math.sin(a), .1335 * math.cos(t) ** .92 - .018 * (1 - math.cos(t)) ** 1.4 + .002))
            for k in range(18):
                for d in (-1, 1):
                    obs.append(tube(sm_, [q(k * 2 * math.pi / 18 + d * t * .55, max(t, .02)) for t in np.linspace(.12, 1.5, 9)], .0017, 3))
        if net:
            rng = np.random.RandomState(5)
            for _ in range(26 if kind != 'm1' or s.k.get('leaves') else 7):
                a, t = rng.uniform(0, 2 * np.pi), rng.uniform(.5, 1.45)
                p = Vector((.122 * math.sin(t) ** .86 * math.cos(a), .141 * math.sin(t) ** .86 * math.sin(a), .125 * math.cos(t) ** .92 + .003))
                l = rng.uniform(.018, .034)
                obs.append(xf(prism(cloth(tuple(np.array(net) * rng.uniform(.6, 1.4)), 0, 0), [(0, -l), (l * .4, 0), (0, l), (-l * .4, 0)], .002, bevel=0), p, (Matrix.Rotation(rng.uniform(-.4, .4), 3, 'X') @ p.normalized().to_track_quat('Z', 'Y').to_matrix())))
        for o in obs:
            xf(o, tuple(c), (-6, 0, 0))
        # chin strap
        ch = J0['jaw____tail'] + np.array([0, .004, -.012])
        st = tube(leather((.08, .05, .03)), [c + [-.098, .02, -.03], c + [-.085, .035, -.09], ch + [-.045, -.015, .004], ch, ch + [.045, -.015, .004], c + [.085, .035, -.09], c + [.098, .02, -.03]], .0055, 5, flat=.5)
        s.parts += rigid(obs + [st], 'head')
        return s

    def pilotka(s, col, badge=True):
        c = J0['head____head'] + np.array([.012, .0, .135])
        m = cloth_mat(col, mud=.2)
        rings = []
        for z, rx, ry in ((-.045, .088, .112), (0, .092, .118), (.03, .086, .114), (.07, .045, .105), (.092, .012, .092)):
            rings.append([(rx * math.cos(a), ry * math.sin(a), z + .012 * abs(math.sin(a)) * (z > .05)) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)])
        o = [loft(m, rings, smooth=50)]
        rings = [[(rx * math.cos(a), ry * math.sin(a), z + .02 * abs(math.sin(a)) ** 4) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)] for z, rx, ry in ((-.046, .094, .119), (.024, .1, .127), (.026, .092, .12))]
        o.append(loft(m, rings, caps=False, smooth=50))
        if badge:
            st = [(.012 * (1 if i % 2 == 0 else .4) * math.sin(i * math.pi / 5), .012 * (1 if i % 2 == 0 else .4) * math.cos(i * math.pi / 5)) for i in range(10)]
            o.append(prism(paint((.35, .02, .012), .2, 0), st, .004, (0, .128, .0), FRONT, .0))
        for x in o:
            xf(x, tuple(c), (-8, 6, 0))
        s.parts += rigid(o, 'head')
        return s

    def back(s, obs, at=(0, -.16, 1.25)):
        """Backpack-like items: move with the chest."""
        s.parts += rigid(obs, 'chest')
        return s

    def done(s, id_, target=15000, raw=False):
        for o in s.parts:
            if o.data.uv_layers and 'src' in o.data.uv_layers:
                pass
            else:
                o.data.uv_layers.new(name='src')
        ob = join(s.parts, 'Body')
        ob.data.validate()
        if raw:
            return ob, None
        uv_atlas(ob, margin=.0025, angle=75)
        paths = bake(ob, id_, 2048 if '--hq' in sys.argv else 1024, 10)
        set_material(ob, baked_material(id_, paths))
        arm = armature()
        ob.parent = arm
        md = ob.modifiers.new('a', 'ARMATURE')
        md.object = arm
        return ob, arm


def weld_uv(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


@cached
def steel_paint(col):
    return paint(col, .5, .35, -9, rust=.25)


def armature():
    a = bpy.data.armatures.new('Skel')
    ob = bpy.data.objects.new('Armature', a)
    bpy.context.scene.collection.objects.link(ob)
    select([ob])
    bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in BONES:
        b = a.edit_bones.new(n)
        b.head, b.tail = J0[h], J0[t]
        if p:
            b.parent = a.edit_bones[p]
    b = a.edit_bones.new('weapon')
    b.head, b.tail = (0, .3, 1.2), (0, .5, 1.2)
    b.parent = a.edit_bones['hips']
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob


# ------------------------------------------------------------ uniforms (linear RGB)
KHAKI = (.185, .150, .080)
KHAKI2 = (.150, .125, .070)
OCHRE = (.215, .165, .085)
COATGREY = (.150, .128, .105)
FELD = (.098, .108, .088)
STONE = (.088, .096, .094)
HGREEN = (.075, .088, .040)
HGREY = (.070, .078, .072)
BLACKL = (.022, .018, .015)
canvas = lambda: cloth((.21, .185, .11), .25, .5)


def grenades(s, mat, deg, n=2):
    for i in range(n):
        p, d = s.at(deg + i * 11)
        o = [cyl(mat, .021, .085, tuple(p + d * .028 + [0, 0, -.05]), n=12, bevel=.004), cyl(mat, .014, .05, tuple(p + d * .028 + [0, 0, .015]), n=10)]
        s.parts += rigid(o, at=p)


def flask(s, deg, col):
    p, d = s.at(deg)
    o = lathe(cloth(col, .2, .4), [(0, -.09), (.045, -.085), (.056, -.05), (.056, .03), (.03, .07), (.014, .08), (.014, .1), (0, .1)], scale=(1, .62, 1), n=16)
    xf(o, tuple(p + d * .035 + [0, 0, -.08]), (0, 0, deg - 90))
    s.parts += rigid([o], at=p)


def entrench(s, deg):
    p, d = s.at(deg)
    w, l = wood((.28, .18, .10), 2), leather((.05, .035, .025))
    o = [box(l, (.16, .02, .2), (0, .015, -.1), bevel=.008), cyl(w, .014, .30, (0, .015, -.33), n=8), cyl(w, .02, .03, (0, .015, -.48), n=8)]
    for x in o:
        xf(x, tuple(p), (0, 0, deg - 90))
    s.parts += rigid(o, at=p)


def ussr_common(s, helmet=True, tel=False, boots=False):
    top = s.k['top']
    if tel:
        s.clothes(5, top, KHAKI2, None)
    else:
        s.clothes(1, top, KHAKI2, None).skirt(top)
    s.shoes()
    s.legs('boot' if boots else 'wrap', BLACKL if boots else (.12, .105, .065))
    s.hands()
    s.belt(1.02 if not tel else 1.05, off=.014)
    if helmet:
        s.helmet('ssh40', HGREEN)
    return s


def ussr_inf_01():
    s = ussr_common(Man(dict(top=KHAKI)))
    s.roll(COATGREY)
    for d in (62, 118):
        s.pouch(leather((.12, .07, .04)), d, (.125, .045, .075))
    s.pouch(canvas(), 215, (.22, .09, .22), -.12)
    flask(s, 325, KHAKI2)
    entrench(s, 262)
    return s


def ussr_inf_02():
    s = ussr_common(Man(dict(top=(.17, .145, .085), topk=dict(quilt=True))), tel=True, boots=True)
    for d in (60, 120):
        p, n = s.at(d)
        o = cyl(canvas(), .082, .055, (0, .032, 0), 'y', 18, bevel=.01)
        f = box(canvas(), (.10, .062, .06), (0, .034, .045), bevel=.01)
        for x in (o, f):
            xf(x, tuple(p + [0, 0, -.06]), (0, 0, d - 90))
        s.parts += rigid([o, f], at=p)
    grenades(s, steel((.09, .10, .06), .3), 150, 3)
    flask(s, 330, KHAKI2)
    entrench(s, 262)
    s.strap([(-.13, -.12, 1.02), (-.12, -.13, 1.3), (-.09, 0, 1.52), (-.09, .13, 1.35), (-.1, .14, 1.05)], .035)
    s.strap([(.13, -.12, 1.02), (.12, -.13, 1.3), (.09, 0, 1.52), (.09, .13, 1.35), (.1, .14, 1.05)], .035)
    return s


def ussr_inf_03():
    s = ussr_common(Man(dict(top=OCHRE)), boots=True)
    s.pouch(canvas(), 10, (.23, .10, .23), -.13)
    s.pouch(leather((.12, .07, .04)), 118, (.125, .045, .075))
    s.pouch(leather((.12, .07, .04)), 66, (.10, .05, .09))
    s.strap([(.14, .03, 1.03), (.10, .13, 1.2), (-.04, .13, 1.42), (-.09, 0, 1.52), (-.06, -.12, 1.4), (.1, -.13, 1.15), (.15, -.03, 1.03)], .04, mat=canvas())
    s.roll((.13, .125, .07), .040)
    flask(s, 215, KHAKI2)
    return s


def ussr_inf_05():
    s = ussr_common(Man(dict(top=(.15, .135, .09), topk=dict(quilt=True))), tel=True, boots=True)
    # SN-42 steel breastplate
    m = paint((.085, .10, .045), .9, .2, -9)
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    t = cKDTree(V)
    pl = []
    for zz, wd, u0, u1 in (((1.10, 1.46), .15, 0, 1), ((.96, 1.09), .13, 0, 1)):
        def fn(u, v, zz=zz, wd=wd):
            x = (u - .5) * 2 * wd * (1 - .35 * max(0, v - .75) * 2)
            z = zz[0] + (zz[1] - zz[0]) * v
            return (x, .185 - 2.2 * x * x + (.02 if v > .05 and v < .95 else 0) - .05 * max(0, v - .6), z)
        pl.append(grid(m, 11, 9, fn, thick=.008))
    s.parts += rigid(pl[:1], 'chest') + rigid(pl[1:], 'spine')
    s.strap([(-.13, .15, 1.44), (-.12, 0, 1.53), (-.03, -.13, 1.35), (.12, -.12, 1.12), (.17, .02, 1.08)], .035)
    s.strap([(.13, .15, 1.44), (.12, 0, 1.53), (.03, -.13, 1.35), (-.12, -.12, 1.12), (-.17, .02, 1.08)], .035)
    s.pouch(canvas(), 12, (.22, .09, .2), -.12)
    # wire cutters
    p, n = s.at(200)
    st = steel()
    o = [rod(st, p + n * .03 + [0, 0, -.02], p + n * .04 + [0, .02, -.36], .009, 8), rod(st, p + n * .03 + [0, .03, -.02], p + n * .04 + [0, -.02, -.36], .009, 8), box(st, (.02, .05, .08), p + n * .03 + [0, .01, .03], bevel=.006)]
    s.parts += rigid(o, at=p)
    grenades(s, steel((.09, .10, .06), .3), 140, 2)
    return s


def ger_common(s, boots=True, net=None):
    s.clothes(5, s.k['top'], STONE, None)
    s.shoes(col=BLACKL)
    s.legs('boot', BLACKL) if boots else s.legs('wrap', (.13, .12, .08))
    s.hands('skin_young_caucasian_male2.jpg')
    s.belt(1.04, col=BLACKL, off=.012)
    s.helmet('m40', HGREY, net)
    for sx in (-1, 1):
        s.strap([(sx * .10, .14, 1.06), (sx * .10, .13, 1.3), (sx * .095, .0, 1.53), (sx * .05, -.13, 1.36), (0, -.13, 1.22)], .028, BLACKL)
    s.strap([(0, -.13, 1.24), (0, -.13, 1.05)], .028, BLACKL)
    return s


def gasmask(s, deg=255):
    p, d = s.at(deg)
    m = paint((.075, .085, .06), .7, .3, -9)
    o = [cyl(m, .058, .24, (0, .065, .0), 'x', 18, bevel=.008), cyl(m, .061, .03, (.09, .065, 0), 'x', 18, bevel=.004)]
    o += [lathe(m, [(.059, x - .003), (.061, x), (.059, x + .003)], (0, .065, 0), 'x', 18) for x in (-.08, -.04, 0, .04)]
    for x in o:
        xf(x, tuple(p + [0, 0, .01]), (0, 25, deg - 90))
    s.parts += rigid(o, at=p)


def ger_inf_01():
    s = ger_common(Man(dict(top=FELD)))
    for d in (57, 123):
        for k in (-1, 0, 1):
            s.pouch(leather((.03, .024, .02)), d + k * 13, (.055, .035, .075), bevel=.008)
    s.pouch(cloth((.12, .12, .085)), 305, (.22, .07, .22), -.12)
    flask(s, 325, (.09, .065, .045))
    gasmask(s)
    entrench(s, 205)
    return s


def ger_inf_02():
    s = ger_common(Man(dict(top=(.115, .118, .088))), False, net=(.10, .105, .05))
    for d in (60, 120):
        for k in (-1, 0, 1):
            s.pouch(cloth((.15, .14, .09)), d + k * 11, (.045, .035, .19), -.09, .008)
    w, st = wood((.32, .22, .12), 2), steel((.09, .10, .07))
    for d in (150, 160):
        p, n = s.at(d)
        o = [cyl(w, .012, .23, tuple(p + n * .02 + [0, 0, -.1]), n=8), cyl(st, .032, .07, tuple(p + n * .025 + [0, 0, .05]), n=14, bevel=.004)]
        s.parts += rigid(o, at=p)
    gasmask(s)
    entrench(s, 205)
    return s


def ger_inf_03():
    s = ger_common(Man(dict(top=(.085, .098, .082))))
    # belts of MG ammunition around the neck
    br, lk = steel((.42, .27, .09), .05, .1, .3), steel((.12, .12, .12))
    V = s.torso[0][np.unique(np.concatenate(s.torso[1]))]
    t = cKDTree(V)
    obs = []
    for off in (0, .045):
        pts = np.array([(-.10 - off, .10, 1.02), (-.10 - off, .15, 1.2), (-.115 - off * .5, .13, 1.4), (-.105, .02, 1.53), (0, -.09, 1.55), (.105, .02, 1.53), (.115 + off * .5, .13, 1.4), (.10 + off, .15, 1.2), (.10 + off, .10, 1.05)])
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        u = np.arange(0, s_[-1], .019)
        q = np.stack([np.interp(u, s_, pts[:, k]) for k in range(3)], 1)
        for i in range(1, len(q) - 1):
            b = V[t.query(q[i], 4)[1]].mean(0)
            n = q[i] - [0, 0.01, q[i][2]]
            n[2] = .5 if q[i][2] > 1.47 else 0
            n /= np.linalg.norm(n)
            p = b + n * .02
            tan = q[i + 1] - q[i - 1]
            sd = np.cross(tan, n)
            sd /= np.linalg.norm(sd)
            obs.append(rod(br, p - sd * .034, p + sd * .018, .0062, 6))
            obs.append(rod(br, p + sd * .018, p + sd * .042, .0045, 5, .001))
    j = join(obs, 'belts')
    s.parts += near([j], torso=True)
    s.pouch(leather((.03, .024, .02)), 25, (.11, .06, .1), bevel=.012)
    p, d = s.at(320)
    s.parts += rigid([xf(cyl(paint((.075, .085, .06), .7, .2, -9), .035, .5, (0, .05, -.1), n=12, bevel=.006), tuple(p), (12, 0, 230))], at=p)
    gasmask(s)
    s.pouch(leather((.03, .024, .02)), 150, (.07, .04, .16), -.06)
    return s


def ger_inf_05():
    s = ger_common(Man(dict(top=FELD)), net=(.09, .095, .05))
    cv, st = cloth((.13, .13, .095)), steel((.09, .10, .07))
    o = [box(cv, (.30, .13, .36), (0, -.225, 1.30), bevel=.035, seg=3), box(cv, (.31, .15, .13), (0, -.23, 1.45), bevel=.035, seg=3), cyl(cloth((.15, .14, .10), .3), .062, .42, (0, -.23, 1.555), 'x', 14, bevel=.02)]
    for sx in (-1, 1):
        o.append(cyl(st, .036, .15, (sx * .19, -.24, 1.28), n=14, bevel=.005))
        o.append(cyl(st, .036, .15, (sx * .19, -.24, 1.44), n=14, bevel=.005))
        o.append(tube(leather(BLACKL), [(sx * .08, -.31, 1.55), (sx * .08, -.315, 1.3), (sx * .08, -.28, 1.11)], .008, 5))
    o += [rod(st, (.06, -.32, 1.16), (.05, -.32, 1.5), .01, 8), rod(st, (.03, -.32, 1.16), (.06, -.32, 1.5), .01, 8), box(st, (.05, .025, .1), (.055, -.32, 1.55), bevel=.008)]
    s.back(o)
    for d in (57, 123):
        s.pouch(leather((.03, .024, .02)), d, (.12, .045, .085))
    s.pouch(cloth((.12, .12, .085)), 305, (.22, .07, .22), -.12)
    entrench(s, 205)
    return s


MEN = dict(ussr_inf_01=ussr_inf_01, ussr_inf_02=ussr_inf_02, ussr_inf_03=ussr_inf_03, ussr_inf_05=ussr_inf_05, ger_inf_01=ger_inf_01, ger_inf_02=ger_inf_02, ger_inf_03=ger_inf_03, ger_inf_05=ger_inf_05)

# ------------------------------------------------------------ heads: six faces shared by both armies
BUN = 'bun'
HEADS = [
    ('skin_young_caucasian_male', {'macrodetails/caucasian-male-young': 1}, (.045, .028, .016)),
    ('skin_young_caucasian_male2', {'macrodetails/caucasian-male-young': 1, 'nose/nose-scale-horiz-incr': .5, 'chin/chin-width-incr': .5}, (.17, .11, .05)),
    ('skin_middleage_caucasian_male', {'macrodetails/caucasian-male-young': .5, 'macrodetails/caucasian-male-old': .5, 'cheek/l-cheek-bones-incr': .6, 'cheek/r-cheek-bones-incr': .6}, (.05, .035, .025)),
    ('skin_young_asian_male', {'macrodetails/asian-male-young': .8, 'macrodetails/caucasian-male-young': .2}, (.012, .010, .009)),
    ('skin_old_caucasian_male', {'macrodetails/caucasian-male-old': .7, 'macrodetails/caucasian-male-young': .3}, (.16, .15, .14)),
    ('skin_young_caucasian_male', {'macrodetails/caucasian-male-young': 1, 'head/head-square': .7, 'nose/nose-hump-incr': .7, 'mouth/mouth-scale-horiz-incr': .4}, (.09, .055, .03)),
    ('skin_young_caucasian_female', {'macrodetails/caucasian-female-young': 1}, (.12, .070, .032)),
    ('skin_young_caucasian_female2', {'macrodetails/caucasian-female-young': 1, 'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4}, (.040, .024, .014)),
]


def heads(shot_=False):
    reset()
    F = mh.BA['faceVerts'].reshape(-1, 4)
    UV = mh.BA['uvs'].reshape(-1, 2)[mh.BA['faceUVs'].reshape(-1, 4)]
    hb = J0['head____head']
    out = []
    for i, (skin, tw, hair) in enumerate(HEADS):
        w = {k: v for k, v in tw.items() if k in mh.TM['targets']}
        miss = set(tw) - set(w)
        if miss:
            print('missing targets', miss)
        lady = 'female' in skin
        w |= {k: v for k, v in (BASE_F if lady else BASE).items() if 'universal' in k}
        P = mh.human(w)
        B = mh.to_blender(P) + [0, 0, LIFT]
        J = {k: v + [0, 0, LIFT] for k, v in mh.joints(P).items()}
        B = B - J['head____head'] + hb  # same head joint for everyone
        k = (F < 13380).all(1) & (B[F][:, :, 2].min(1) > 1.44) & (abs(B[F][:, :, 0]).max(1) < .125) & (W0[F][:, :, [BN.index('neck'), BN.index('head')]].sum(2).min(1) > .15)
        # drop mouth cavity and inner eyelids (hidden, costs triangles)
        c = B[F].mean(1)
        f = F[k]
        used = np.unique(f)
        mp = -np.ones(len(B), int)
        mp[used] = range(len(used))
        g = G('face')
        col = g.img(TEX + skin + '.jpg')
        x, y, z = g.xyz()
        nz = g.noise(9, 5, .65)
        hz = hb[2]
        # hair: scalp above a hairline that drops towards the back
        line_ = g.add(g.mul(y, .75), hz + .026)
        hm = g.ramp(g.add(g.math('SUBTRACT', z, line_), g.mul(nz, .03)), .012, .024)
        strands = g.noise(1, 4, .7, (260, 60, 60))
        hc = g.mix(strands, [q * .5 for q in hair], [q * 1.7 for q in hair])
        # stubble
        sb = g.mul(g.ramp(z, hz + .02, hz - .02), g.ramp(y, .07, .10))
        col = g.mix(g.mul(sb, 0 if lady else .16 + .05 * i), col, [q * .7 + .02 for q in hair])
        col = g.mix(g.mul(g.ramp(g.noise(13, 6, .7), .5, .68), .18 if lady else .42), col, (.085, .06, .045))
        col = g.mix(1., col, (.95, .86, .82), 'MULTIPLY')
        col = g.mix(hm, col, hc)
        m = g.out(col, g.mix(hm, (.55,) * 3, (.85,) * 3), 0, g.bump(g.add(g.mul(hm, g.add(strands, .6)), g.mul(g.noise(150, 3), .05)), .5, .006), .04, .9)
        o = obj('h', B[used], mp[f], m, 180, UV[k].reshape(-1, 2))
        weld_uv(o)
        decimate(o, 3000)
        a, V, _, _ = mh.fit('proxies/eyes_low-poly.pack', P)
        V = mh.to_blender(V) + [0, 0, LIFT] - J['head____head'] + hb
        ge = G('eye')
        me = ge.out(ge.img(TEX + ('eyes_brown.png' if i % 2 == 0 else 'eyes_grey.png')), .25, 0, None, None)
        e = obj('e', V, np.split(a['faceVerts'], np.cumsum(a['faceSizes'])[:-1]), me, 180, a['uvs'].reshape(-1, 2)[a['faceUVs']])
        ex = [e]
        if lady:      # short wavy hair that shows below the cap
            hm_ = G('hairs')
            st_ = hm_.noise(1, 5, .7, (150, 150, 14), dist=.4)
            mt = hm_.out(hm_.mix(st_, [q * .45 for q in hair], [q * 1.9 for q in hair]), .55, 0, hm_.bump(st_, .8, .006), .06, .9)
            c0 = hb + np.array([0, .004, .105])
            rings = []
            for zz, rr in ((.055, .080), (.02, .094), (-.03, .098), (-.075, .096), (-.115, .088), (-.135, .070)):
                rings.append([c0 + np.array([rr * .92 * math.cos(a) * (1 + .03 * math.sin(a * 9 + zz * 40)), -.012 + rr * 1.10 * math.sin(a) * (1 + .03 * math.sin(a * 7)), zz + .006 * math.sin(a * 5)]) for a in np.linspace(math.radians(158), math.radians(382), 26)])
            hh = loft(mt, rings, closed=False, caps=False, smooth=80)
            solid(hh, .012)
            ex.append(hh)
        for q in ex:
            if 'src' not in q.data.uv_layers:
                q.data.uv_layers.new(name='src')
        h = join([o] + ex, f'Head{i}')
        uv_atlas(h, angle=80, margin=.004)
        p = bake(h, f'head{i}', 512, 24)
        set_material(h, baked_material(f'head{i}', p))
        h.hide_render = True
        out.append(h)
    for h in out:
        h.hide_render = False
    if shot_:
        for i, h in enumerate(out):
            h.location.x = -(i - 3.5) * .3
        from preview import shot
        shot(f'{ROOT}/build/heads.png', (0, 0, 1.62), 3.4, 170, 4, (1700, 460), 40, 12, 3)
        for h in out:
            h.location.x = 0
    export(f'{ROOT}/assets/models/soldiers/heads.glb', out)


def main():
    from troops import MEN2
    MEN.update(MEN2)
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    ids = list(MEN) + ['heads'] if a == ['all'] else a
    for i in ids:
        if i == 'heads':
            heads('--shot' in sys.argv)
            continue
        ob, arm = MEN[i]().done(i, raw='--raw' in sys.argv)
        print('TRIS', i, tris(ob))
        if '--shot' in sys.argv:
            from preview import shot
            d = ob.copy()
            d.data = ob.data
            d.modifiers.clear()
            bpy.context.scene.collection.objects.link(d)
            d.parent = None
            d.location = (1.15, 0, 0)
            d.rotation_euler = (0, 0, math.pi)
            shot(f'{ROOT}/build/{i}.png', (.57, 0, .92), 4.6, 172, 8, (720, 640), 28, 8, 3)
            bpy.data.objects.remove(d)
        if '--raw' in sys.argv:
            continue
        export(f'{ROOT}/assets/models/soldiers/{i}.glb', [ob, arm], skins=True)


if __name__ == '__main__':
    sys.modules['soldiers'] = sys.modules['__main__']
    main()
