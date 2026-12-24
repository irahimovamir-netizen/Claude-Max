"""All soldier animations on the shared skeleton, posed by analytic IK and exported once.

A pose is a dict of numbers (metres / degrees, soldier faces +Y). Hands follow the weapon unless
explicit hand targets are given. python3 anims.py [--shot]
"""
import sys
from soldiers import *

BI = {n: i for i, n in enumerate(BN)}
HEAD = {b[0]: J0[b[2]] for b in BONES}
TAIL = {b[0]: J0[b[3]] for b in BONES}
nz = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))
rx, ry, rz = lambda a: rot_axis((1, 0, 0), a), lambda a: rot_axis((0, 1, 0), a), lambda a: rot_axis((0, 0, 1), a)


def fr(d, n):
    d = nz(d)
    n = nz(n - d * np.dot(n, d))
    return np.stack([d, n, np.cross(d, n)], 1)


def palm(S):
    wr, i, p = J0[f'wrist.{S}____head'], J0[f'finger2-1.{S}____head'], J0[f'finger5-1.{S}____head']
    n = nz(np.cross(i - wr, p - wr))
    return nz(J0[f'finger3-1.{S}____head'] - wr), (n if n[2] < 0 else -n)


PALM = {S: palm(S) for S in 'LR'}
HGT = HEAD['hips'][2]

D = dict(hx=0, hy=0, hz=0, hp=0, hyaw=0, hr=0, sp=0, syaw=0, sr=0, cp=0, cyaw=0, np_=0, nyaw=0, nr=0,
         wx=.12, wy=.26, wz=1.10, wyaw=0, wpitch=0, wroll=0, gl=1, gr=1, lgy=.36, lgz=-.005,
         lfx=-.12, lfy=0, lfz=0, lfp=0, lfyaw=12, rfx=.12, rfy=0, rfz=0, rfp=0, rfyaw=-12, lkx=-.12, lky=1, lkz=0, rkx=.12, rky=1, rkz=0,
         lhx=-.35, lhy=.12, lhz=.85, rhx=.35, rhy=.12, rhz=.85, lex=-.5, ley=-.25, lez=-1, rex=.6, rey=-.35, rez=-1)
ANKLE = J0['foot.L____head'][2]


def P(base=None, **k):
    d = dict(base or D)
    assert all(q in D for q in k), k
    d.update(k)
    return d


def solve(p):
    """Pose dict -> {bone: 4x4 pose matrix delta (world_pose * world_rest^-1)}, weapon matrix."""
    G, O = {}, {}
    Rh = rz(p['hyaw']) @ rx(-p['hp']) @ ry(p['hr'])
    O['hips'] = HEAD['hips'] + [p['hx'], p['hy'], p['hz']]
    G['hips'] = Rh
    Rs = Rh @ rz(p['syaw'] * .5) @ rx(-p['sp']) @ ry(p['sr'] * .5)
    Rc = Rs @ rz(p['syaw'] * .5 + p['cyaw']) @ rx(-p['cp']) @ ry(p['sr'] * .5)
    G['spine'], G['chest'] = Rs, Rc

    def place(b, par):
        O[b] = O[par] + G[par] @ (HEAD[b] - HEAD[par])
    place('spine', 'hips')
    place('chest', 'spine')
    place('neck', 'chest')
    # head: orientation given in world space so eyes stay on target
    Hd = rz(p['nyaw']) @ rx(-p['np_']) @ ry(p['nr'])
    q0, q1 = Matrix(Rc.tolist()).to_quaternion(), Matrix(Hd.tolist()).to_quaternion()
    G['neck'] = np.array(q0.slerp(q1, .5).to_matrix())
    place('head', 'neck')
    G['head'] = np.array(q0.slerp(q1, .95).to_matrix())
    # weapon
    Wr = rz(p['wyaw']) @ rx(p['wpitch']) @ ry(p['wroll'])
    Wo = np.array([p['wx'], p['wy'], p['wz']])
    for S, sx in (('R', 1), ('L', -1)):
        k = 'r' if S == 'R' else 'l'
        w = p['g' + k]
        if S == 'R':
            grip, f, n = np.array([.022, -.045, -.035]), np.array([-.15, .85, -.10]), np.array([-1, .05, .1])
        else:
            grip, f, n = np.array([-.035, p['lgy'] - .05, p['lgz'] - .035]), np.array([.55, .75, .15]), np.array([.25, .0, 1])
        tgt = (Wo + Wr @ grip) * w + np.array([p[k + 'hx'], p[k + 'hy'], p[k + 'hz']]) * (1 - w)
        Fw = Wr @ fr(f, n)
        cl, ua, fa, ha = (f'{b}.{S}' for b in ('clav', 'uarm', 'farm', 'hand'))
        # shoulder reaches a little towards the target
        place(cl, 'chest')
        sh0 = O[cl] + Rc @ (HEAD[ua] - HEAD[cl])
        reach = Rc.T @ nz(tgt - sh0)
        yaw = np.clip(reach[1] * 16, -6, 16) * -sx if S == 'R' else np.clip(reach[1] * 16, -6, 16)
        yaw = abs(yaw) * (1 if S == 'R' else -1) * np.sign(reach[1])
        G[cl] = Rc @ rz(yaw) @ ry(-sx * np.clip(reach[2] * 12, -4, 12))
        O[ua] = O[cl] + G[cl] @ (HEAD[ua] - HEAD[cl])
        l1, l2 = np.linalg.norm(HEAD[fa] - HEAD[ua]), np.linalg.norm(HEAD[ha] - HEAD[fa])
        pole = Rh @ np.array([p[k + 'ex'], p[k + 'ey'], p[k + 'ez']], float)
        b, c = ik(O[ua], tgt, l1, l2, pole)
        O[fa], O[ha] = b, c
        d0, d1 = nz(HEAD[fa] - HEAD[ua]), nz(HEAD[ha] - HEAD[fa])
        h0 = nz(np.cross(d0, np.array([0, 1, 0])))
        h1 = nz(np.cross(b - O[ua], c - b) + 1e-6 * np.cross(b - O[ua], -pole))
        G[ua] = fr(b - O[ua], h1) @ fr(d0, h0).T
        Rf = fr(c - b, h1) @ fr(d1, h0).T
        if w < .5:
            Rhand = Rf
        else:
            Rhand = Fw @ fr(*PALM[S]).T
            # share the twist between forearm and wrist
            ax = nz(c - b)
            q = Matrix((Rhand @ Rf.T).tolist()).to_quaternion()
            tw = 2 * math.atan2(np.dot([q.x, q.y, q.z], ax), q.w)
            tw = (tw + math.pi) % (2 * math.pi) - math.pi
            Rf = rot_axis(ax, math.degrees(tw) * .5) @ Rf
        G[fa], G[ha] = Rf, Rhand
        # legs
        th, sn, ft = (f'{b_}.{S}' for b_ in ('thigh', 'shin', 'foot'))
        O[th] = O['hips'] + Rh @ (HEAD[th] - HEAD['hips'])
        fy = p[k + 'fyaw']
        foot = np.array([p[k + 'fx'], p[k + 'fy'], p[k + 'fz'] + ANKLE])
        l1, l2 = np.linalg.norm(HEAD[sn] - HEAD[th]), np.linalg.norm(HEAD[ft] - HEAD[sn])
        pole = np.array([p[k + 'kx'], p[k + 'ky'], p[k + 'kz']], float)
        b, c = ik(O[th], foot, l1, l2, pole)
        O[sn], O[ft] = b, c
        d0, d1 = nz(HEAD[sn] - HEAD[th]), nz(HEAD[ft] - HEAD[sn])
        h0 = nz(np.cross(d0, np.array([0, -1., 0])))
        h1 = nz(np.cross(b - O[th], c - b) + 1e-6 * np.cross(b - O[th], -pole))
        G[th] = fr(b - O[th], h1) @ fr(d0, h0).T
        G[sn] = fr(c - b, h1) @ fr(d1, h0).T
        rest_yaw = math.degrees(math.atan2(*(TAIL[ft] - HEAD[ft])[:2]))  # rest splay
        G[ft] = rz(fy + rest_yaw) @ rx(-p[k + 'fp'])
        # toe pitch is about the foot's own sideways axis; fp>0 = toes down
    M = {}
    for b in BN:
        m = np.eye(4)
        m[:3, :3] = G[b]
        m[:3, 3] = O[b] - G[b] @ HEAD[b]
        M[b] = m
    w = np.eye(4)
    w[:3, :3], w[:3, 3] = Wr, Wo
    return M, w


def ik(a, c, l1, l2, pole):
    v = c - a
    d = np.linalg.norm(v)
    L = (l1 + l2) * .998
    if d > L:
        c = a + v * L / d
        v = c - a
        d = L
    d = max(d, abs(l1 - l2) + .02)
    u = nz(v)
    x = (d * d + l1 * l1 - l2 * l2) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    n = pole - u * np.dot(pole, u)
    return a + u * x + nz(n) * h, a + u * d if d > np.linalg.norm(c - a) else c


# ------------------------------------------------------------------ clips
def lerp(a, b, t):
    return {k: a[k] + (b[k] - a[k]) * t for k in a}


def ease(t):
    return t * t * (3 - 2 * t)


def keys(ks, fps=30, wob=None):
    """[(time, pose)] -> frames with smooth interpolation."""
    n = int(round(ks[-1][0] * fps))
    out = []
    for i in range(n + 1):
        t = i / fps
        j = max(0, min(len(ks) - 2, next((q for q in range(len(ks) - 1) if t <= ks[q + 1][0] + 1e-6), len(ks) - 2)))
        a, b = ks[j], ks[j + 1]
        p = lerp(a[1], b[1], ease(min(1, max(0, (t - a[0]) / (b[0] - a[0])))))
        out.append(wob(p, t) if wob else p)
    return out


def loop(dur, fn, fps=30):
    n = int(round(dur * fps))
    return [fn(i / n) for i in range(n + 1)]


S1 = lambda t, k=1, ph=0: math.sin(2 * math.pi * (t * k + ph))

STAND = P(hz=-.02, lfx=-.13, rfx=.14, lfy=.10, rfy=-.10, lfyaw=8, rfyaw=-28, hyaw=-10, sp=4, cp=3, np_=4,
          wx=.17, wy=.20, wz=1.02, wyaw=48, wpitch=-22, wroll=-12, nyaw=0)
AIM = P(hz=-.05, lfx=-.13, lfy=.22, lfyaw=4, rfx=.16, rfy=-.20, rfyaw=-42, hyaw=-32, hp=3, sp=5, cp=4, wx=.07, wy=.36, wz=1.41, wyaw=0, wpitch=0, np_=10, nr=10, nyaw=0, rex=.9, rey=-.2, rez=-.5, lex=-.35, ley=0, lez=-1)
KNEEL = P(hz=-.45, hy=-.06, lfx=-.13, lfy=.26, lfyaw=4, rfx=.17, rfy=-.42, rfz=.06, rfp=62, rfyaw=-12, rkx=.2, rky=.6, rkz=-1, hyaw=-22, hp=6, sp=6, cp=5, wx=.14, wy=.24, wz=.62, wyaw=35, wpitch=-14, np_=2)
KAIM = P(KNEEL, wx=.07, wy=.37, wz=.98, wyaw=0, wpitch=0, np_=10, nr=10, hyaw=-26, rex=.9, rey=-.2, rez=-.6, lex=-.3, ley=.1, lez=-1)
PRONE = P(hz=-.855, hy=-.30, hp=84, sp=-14, cp=-16, lfx=-.24, lfy=-1.20, lfz=-.02, lfp=70, lfyaw=30, rfx=.24, rfy=-1.18, rfz=-.02, rfp=70, rfyaw=-30, lkx=-1, lky=0, lkz=-.6, rkx=1, rky=0, rkz=-.6,
          wx=.08, wy=.62, wz=.20, wyaw=0, wpitch=1, np_=-2, nr=6, lex=-1, ley=.3, lez=-.9, rex=1, rey=-.1, rez=-.7, hyaw=-6)


def gait(speed, lean, stride, lift, duty, bob, weapon, crouch=0., head=0., arm=1.):
    def f(t):
        p = P(weapon, hp=lean, hz=-.03 - crouch + bob * abs(S1(t, 1, .12)) - bob * .5, hr=2.5 * S1(t), hyaw=-7 * S1(t, 1, .02), syaw=12 * S1(t, 1, .02), np_=head)
        for k, ph, sx in (('l', 0., -1), ('r', .5, 1)):
            u = (t + ph) % 1
            if u < duty:
                s = u / duty
                y, z = stride * (.5 - s), 0
                pit = -14 * max(0, 1 - s * 5) + 38 * max(0, (s - .65) / .35) ** 1.5
                z = .10 * max(0, (s - .65) / .35) ** 1.5
            else:
                s = (u - duty) / (1 - duty)
                y = stride * (-.5 + ease(s) * 1.0)
                z = .10 * (1 - s) ** 2 + lift * math.sin(math.pi * min(1, s * 1.08) ** .8) if s < .93 else .02
                pit = 38 + 30 * math.sin(math.pi * s) - 52 * ease(s)
            p[k + 'fx'], p[k + 'fy'], p[k + 'fz'], p[k + 'fp'] = sx * .085, y - .02, z, pit
            p[k + 'fyaw'] = -sx * 5
        p['wx'] += .018 * S1(t)
        p['wz'] += .022 * abs(S1(t, 1, .1)) - .01 - crouch * .95
        p['wyaw'] += 3 * S1(t)
        return p
    return f


CARRY = P(wx=.15, wy=.24, wz=1.06, wyaw=58, wpitch=22, wroll=-15, np_=6)
RUNC = P(CARRY, wy=.30, wz=1.08, sp=5, cp=4)
LOWC = P(CARRY, wy=.40, wz=1.05, wyaw=50, wpitch=4, sp=12, cp=8)


def breathe(base, a=1.):
    return lambda t: P(base, cp=base['cp'] + 1.1 * S1(t) * a, wz=base['wz'] + .005 * S1(t, 1, -.05) * a, hx=base['hx'] + .008 * S1(t, 1, .3) * a, nyaw=base['nyaw'] + 9 * S1(t, 1, .15) * (a if base is not AIM else 0))


def recoil(base, k=1., rep=1):
    q = lambda f: P(base, wy=base['wy'] - .045 * k * f, wpitch=base['wpitch'] + 3.5 * k * f, wz=base['wz'] + .012 * k * f, cp=base['cp'] - 3 * k * f, np_=base['np_'] - 3 * f)
    return keys([(0, base), (.04, q(1)), (.20, q(.25)), (.42, base)])


def auto(base):
    return loop(.4, lambda t: P(base, wy=base['wy'] - .016 * (.5 + .5 * S1(t, 4)), wpitch=base['wpitch'] + .9 * S1(t, 4, .2) + .5 * S1(t, 1), wz=base['wz'] + .003 * S1(t, 4), cp=base['cp'] - 1.2 * (.5 + .5 * S1(t, 4))))


def boltact(base):
    away = P(base, gr=0, rhx=base['wx'] + .06, rhy=base['wy'] - .02, rhz=base['wz'] + .06, wpitch=base['wpitch'] + 4)
    back = P(away, rhy=base['wy'] - .14, rhz=base['wz'] + .05)
    return keys([(0, base), (.18, away), (.36, back), (.56, away), (.8, base)])


def crawl(t):
    p = P(PRONE, wx=.10, wy=.55, wz=.18, wyaw=32, hyaw=-4 + 7 * S1(t), syaw=-12 * S1(t), np_=-6, hz=-.84)
    for k, ph, sx in (('l', 0, -1), ('r', .5, 1)):
        u = S1(t, 1, ph)
        p[k + 'fy'] = -1.02 + .20 * u
        p[k + 'fx'] = sx * (.28 + .10 * u)
    p['wy'] += .05 * S1(t, 1, .25)
    p['wx'] += .05 * S1(t)
    return p


def throw():
    a = P(STAND, gr=0, rhx=.30, rhy=.05, rhz=1.05, wx=-.05, wy=.24, wz=1.0, wyaw=-25, wpitch=20)
    b = P(a, hyaw=-55, sr=-6, sp=-8, rhx=.42, rhy=-.42, rhz=1.62, lfy=.28, rfy=-.25, hy=-.06, np_=-6)
    c = P(a, hyaw=28, sp=20, cp=10, rhx=.12, rhy=.62, rhz=1.55, lfy=.34, rfy=-.28, rfp=35, rfz=.06, hy=.12, hz=-.08)
    return keys([(0, a), (.45, b), (.62, b), (.80, c), (1.2, a)])


def dig(t):
    s = .5 - .5 * math.cos(2 * math.pi * t)
    b = P(hz=-.16, hp=26, sp=14, cp=8, lfx=-.18, lfy=.24, rfx=.2, rfy=-.14, rfyaw=-30, hyaw=-14, wx=.12, wy=.36, wz=.92, wyaw=6, wpitch=-52, lgy=.45, np_=36)
    c = P(b, hp=10, sp=6, cp=2, wx=.20, wy=.30, wz=1.06, wyaw=52, wpitch=-6, hyaw=22, np_=22, hz=-.08)
    d = P(b, wz=.80, wy=.40, hz=-.22, hp=32)
    if t < .3:
        return lerp(c, d, ease(t / .3))
    if t < .5:
        return lerp(d, b, ease((t - .3) / .2))
    return lerp(b, c, ease(min(1, (t - .5) / .4)))


LIMP = dict(gr=0, gl=0)
DOWN_W = dict(wx=.55, wy=.35, wz=.05, wyaw=70, wpitch=0, wroll=88)
BACKD = P(hz=-.86, hy=-.35, hp=-86, sp=-2, cp=2, np_=-80, nyaw=25, lfx=-.22, lfy=.52, lfz=-.03, lfp=-40, lfyaw=25, rfx=.18, rfy=.40, rfz=-.03, rfp=-10, rfyaw=-35, rkx=.6, rky=.1, rkz=1, lkx=-.7, lky=0, lkz=1,
          lhx=-.62, lhy=-.95, lhz=.06, rhx=.52, rhy=-.62, rhz=.06, lex=-1, ley=0, lez=.2, rex=1, rey=0, rez=.2, **LIMP, **DOWN_W)
FACED = P(hz=-.85, hy=.35, hp=86, sp=-2, cp=0, np_=84, nyaw=-35, lfx=-.20, lfy=-.55, lfz=-.02, lfp=80, lfyaw=30, rfx=.30, rfy=-.35, rfz=-.02, rfp=70, rfyaw=-50, rkx=1, rky=.4, rkz=-.3, lkx=-.4, lky=.2, lkz=-1,
          lhx=-.42, lhy=1.10, lhz=.06, rhx=.55, rhy=.72, rhz=.06, **LIMP, **DOWN_W)
SIDED = P(hz=-.80, hy=.02, hx=-.25, hp=20, hr=-84, sp=14, cp=10, np_=30, nr=-80, lfx=-.62, lfy=-.35, lfz=-.02, lfp=20, rfx=-.72, rfy=-.10, rfz=.04, rfp=20, lkx=0, lky=1, lkz=-.1, rkx=0, rky=1, rkz=.1,
          lhx=-.55, lhy=.45, lhz=.06, rhx=-.25, rhy=.42, rhz=.10, **LIMP, **DOWN_W)


def die(a, b, c, t1=.35, t2=.85):
    return keys([(0, a), (t1, b), (t2, c), (t2 + .12, P(c, hz=c['hz'] + .02)), (t2 + .3, c)])


HITB = P(AIM, hp=-18, sp=-14, cp=-8, hz=-.16, hy=-.14, np_=-20, gl=0, gr=.6, lhx=-.55, lhy=.15, lhz=1.25, rhx=.45, rhy=.2, rhz=1.2, wz=1.15, wx=.32, wpitch=35, lfy=.25, rfy=-.35)
HITF = P(AIM, hp=30, sp=22, cp=10, hz=-.42, hy=.12, np_=45, gl=0, gr=0, lhx=-.1, lhy=.30, lhz=.95, rhx=.12, rhy=.32, rhz=.95, wx=.42, wy=.4, wz=.5, wpitch=-40, wroll=50, rfp=40, rfz=.05)
HITS = P(AIM, hp=14, sr=-14, hr=-22, hz=-.36, hx=-.10, np_=25, gl=0, gr=0, lhx=-.42, lhy=.25, lhz=.7, rhx=-.1, rhy=.28, rhz=1.0, wx=.40, wy=.4, wz=.5, wpitch=-40, wroll=50)

CLIPS = {  # name: (frames, loop)
    'idle': loop(3.6, breathe(STAND)),
    'walk': loop(1.05, gait(1.5, 5, .78, .09, .60, .022, CARRY, head=5)),
    'run': loop(.70, gait(3.6, 15, 1.35, .24, .40, .05, RUNC, head=5)),
    'run_low': loop(.72, gait(3.2, 36, 1.15, .16, .46, .035, LOWC, crouch=.22, head=10)),
    'aim': loop(3.0, breathe(AIM, .4)),
    'fire': recoil(AIM),
    'fire_auto': auto(AIM),
    'bolt': boltact(AIM),
    'kneel': loop(3.4, breathe(KNEEL)),
    'kneel_aim': loop(3.0, breathe(KAIM, .4)),
    'kneel_fire': recoil(KAIM),
    'kneel_auto': auto(KAIM),
    'prone_aim': loop(3.0, breathe(PRONE, .3)),
    'prone_fire': recoil(PRONE, .7),
    'prone_auto': auto(PRONE),
    'crawl': loop(1.5, crawl),
    'throw': throw(),
    'dig': loop(1.5, dig),
    'cower': loop(1.6, lambda t: P(KNEEL, hz=-.52, hp=30, sp=24, cp=14, np_=52, wx=.10, wy=.30, wz=.45, wyaw=12, wpitch=62, hx=.006 * S1(t, 5), cyaw=1.2 * S1(t, 4))),
    'die_back': die(AIM, HITB, BACKD),
    'die_front': die(AIM, HITF, FACED, .4, .95),
    'die_side': die(AIM, HITS, SIDED, .4, .95),
    'die_prone': keys([(0, PRONE), (.2, P(PRONE, sp=-20, np_=-25)), (.6, P(PRONE, cp=0, sp=-2, np_=80, nyaw=30, **LIMP, lhx=-.4, lhy=.55, lhz=.05, rhx=.45, rhy=.5, rhz=.05, wz=.05, wroll=80)), (.8, P(PRONE, cp=0, sp=-2, np_=80, nyaw=30, **LIMP, lhx=-.4, lhy=.55, lhz=.05, rhx=.45, rhy=.5, rhz=.05, wz=.05, wroll=80))]),
}


def bake_actions(arm):
    pb = arm.pose.bones
    order = BN + ['weapon']
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
    par = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
    # weapon model axes are world axes (barrel +Y): fix bone offset so an attached mesh is upright
    wrest = np.eye(4)
    for b in pb:
        b.rotation_mode = 'QUATERNION'
    arm.animation_data_create()
    for name, frames in CLIPS.items():
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        arm.animation_data.action = act
        prev = {}
        for f, p in enumerate(frames):
            M, W = solve(p)
            pose = {b: M[b] @ rest[b] for b in BN}
            pose['weapon'] = W @ WREST
            for b in order:
                m = pose[b]
                if par[b]:
                    loc = np.linalg.inv(np.linalg.inv(rest[par[b]]) @ rest[b]) @ np.linalg.inv(pose[par[b]]) @ m
                else:
                    loc = np.linalg.inv(rest[b]) @ m
                q = Matrix(loc.tolist())
                l, r, _ = q.decompose()
                if b in prev and prev[b].dot(r) < 0:
                    r.negate()
                prev[b] = r
                pb[b].rotation_quaternion = r
                pb[b].keyframe_insert('rotation_quaternion', frame=f, group=b)
                if b in ('hips', 'weapon'):
                    pb[b].location = l
                    pb[b].keyframe_insert('location', frame=f, group=b)
        tr = arm.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 0, act)
        st.name = name
        tr.mute = True
    arm.animation_data.action = None


# weapon bone rest: +Y along barrel (Blender bone axis), Z up
WREST = np.eye(4)


def main():
    reset()
    sys.argv = [a for a in sys.argv]
    arm = armature()
    if '--shot' in sys.argv:
        contact(arm)
    bake_actions(arm)
    # a tiny skinned triangle keeps the skeleton in the file
    o = obj('stub', [(0, 0, 1), (.001, 0, 1), (0, .001, 1)], [(0, 1, 2)], cached_stub())
    rigid([o], 'hips')
    o.parent = arm
    m = o.modifiers.new('a', 'ARMATURE')
    m.object = arm
    path = f'{ROOT}/assets/models/soldiers/anims.glb'
    select([o, arm])
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS',
                              export_skins=True, export_force_sampling=True, export_optimize_animation_size=True, export_frame_step=1)
    print('EXPORT', path, os.path.getsize(path) / 1e6, {k: len(v) for k, v in CLIPS.items()})


def cached_stub():
    m = bpy.data.materials.new('stub')
    return m


def contact(arm):
    """Render key frames with a real soldier and rifle."""
    who = next((a for a in sys.argv[1:] if a.startswith('--who=')), '--who=ussr_inf_01')[6:]
    gun = next((a for a in sys.argv[1:] if a.startswith('--gun=')), '--gun=mosin')[6:]
    only = next((a for a in sys.argv[1:] if a.startswith('--only=')), '--only=')[7:]
    bpy.ops.import_scene.gltf(filepath=f'{ROOT}/assets/models/soldiers/{who}.glb')
    body = next(o for o in bpy.context.selected_objects if o.type == 'MESH')
    bpy.ops.import_scene.gltf(filepath=f'{ROOT}/assets/models/soldiers/heads.glb')
    hs = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    bpy.ops.import_scene.gltf(filepath=f'{ROOT}/assets/models/soldiers/weapons.glb')
    gs = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    head = next(o for o in hs if o.name.startswith('Head0'))
    wp = next(o for o in gs if o.name.startswith(gun))
    V = np.array([v.co for v in body.data.vertices])
    gn = [g.name for g in body.vertex_groups]
    W = np.zeros((len(V), len(gn)))
    for v in body.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    H = np.concatenate([V, np.ones((len(V), 1))], 1)
    names = [c for c in CLIPS if not only or c in only.split(',')]
    n = 0
    cols = 9
    fr_ = []
    for c in names:
        f = CLIPS[c]
        idx = [0] if ('aim' in c or c in ('idle', 'kneel', 'cower')) else ([len(f) - 1] if c.startswith('die') else [int(len(f) * q) for q in (0, .25, .5, .75)] if ('run' in c or c in ('walk', 'crawl', 'dig')) else [int(len(f) * .5)] if c != 'throw' else [14, 24])
        fr_ += [f[i] for i in idx]
    for i, p in enumerate(fr_):
        M, Wm = solve(p)
        q = np.zeros((len(V), 3))
        for j, g in enumerate(gn):
            if g in M:
                q += (H @ M[g].T)[:, :3] * W[:, j:j + 1]
        off = np.array([-(i % cols) * 1.5, -(i // cols) * 2.6, 0])
        d = body.copy()
        d.modifiers.clear()
        d.parent = None
        d.data = body.data.copy()
        d.data.vertices.foreach_set('co', (q + off).ravel().astype('f4'))
        d.matrix_world = Matrix()
        bpy.context.scene.collection.objects.link(d)
        for src, m in ((head, M['head']), (wp, Wm)):
            e = src.copy()
            e.parent = None
            bpy.context.scene.collection.objects.link(e)
            t = np.eye(4)
            t[:3, 3] = off
            e.matrix_world = Matrix((t @ m).tolist())
    for o in hs + gs + [body]:
        o.hide_render = True
    gm = obj('ground', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], earth())
    from preview import shot
    rows = (len(fr_) - 1) // cols
    shot(f'{ROOT}/build/anims.png', (-(cols - 1) * .75, -rows * 1.3, .6), 17, 140 if '--front' in sys.argv else 118, 24, (1800, 1000), 42, 12, 3.5)
    for o in list(bpy.context.scene.objects):
        if o != arm:
            bpy.data.objects.remove(o)


if __name__ == '__main__':
    main()
