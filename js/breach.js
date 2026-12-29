// Through the glass: something outside breaks a window of the shut doors and reaches for whoever stands inside.
// The arm is the monster's own: its triangles are drawn a second time, on bones of their own that stretch into the lift.
(function () {
  const G = window.G, { sin, max, min, hypot, abs } = Math, V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => max(a, min(b, v)), ease = k => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  // which limb it uses, where that is not simply its longer arm: joint, joint, end (the hoofed one has no hands and comes in head first)
  const LIMB = { ceiling: ['a1', 'b1', 'c1'], long: ['spine', 'neck', 'head'], crawler: ['shL', 'elL', 'haL'], drowned: ['shL', 'elL', 'haL'], hinge: ['shR', 'elR', 'haR'], centipede: ['shR', 'elR', 'haR'], stretch: ['shR', 'elR', 'haR'], dark: ['shR', 'elR', 'haR'] };
  const UPPER = 0.92, LOWER = 0.86, HITS = [0.3, 0.72, 1.14], GRABS = [0.34, 0.98, 1.62], OUT = 2.1, END = 2.5;
  const cuts = {};
  function limb(id, src) {
    if (cuts[id]) return cuts[id]; const list = src.skeleton.bones, no = n => list.findIndex(b => b.name === n), at = n => V3(...list[no(n)].userData.at);
    let names = LIMB[id]; if (!names) { const len = s => no('ha' + s) < 0 || no('el' + s) < 0 ? 0 : at('sh' + s).distanceTo(at('el' + s)) + at('el' + s).distanceTo(at('ha' + s)); const s = len('L') > len('R') ? 'L' : 'R'; names = ['sh' + s, 'el' + s, 'ha' + s]; }
    const jaw = names[2] === 'head' ? no('jaw') : -9, g = src.geometry, ix = names.map(no), J = names.map(at), si = g.attributes.skinIndex, sw = g.attributes.skinWeight, P = g.attributes.position, I = g.index, part = new Int8Array(P.count).fill(-1);
    for (let i = 0; i < P.count; i++) { let b = -1, w = 0; for (let k = 0; k < 4; k++) { const q = sw.getComponent(i, k); if (q > w) { w = q; b = si.getComponent(i, k); } } part[i] = b === jaw ? 2 : ix.indexOf(b); }
    const keep = []; for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2); if (part[a] >= 0 && part[b] >= 0 && part[c] >= 0) keep.push(a, b, c); }
    const cut = new THREE.BufferGeometry(); for (const k in g.attributes) cut.setAttribute(k, g.attributes[k]); cut.setIndex(keep); cut.userData.shared = true;
    // the far end of the hand, and how thick the forearm is
    const p = V3(), d1 = J[1].clone().sub(J[0]), d2 = J[2].clone().sub(J[1]), l1 = d1.length(), l2 = d2.length(); d1.normalize(); d2.normalize(); let tip = J[2].clone(), far = 0, thick = 0, n = 0;
    for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i); if (part[i] === 2) { const d = p.distanceTo(J[2]); if (d > far) { far = d; tip.copy(p); } } else if (part[i] === 1) { p.sub(J[1]); const a = p.dot(d2); thick += Math.sqrt(max(0, p.lengthSq() - a * a)); n++; } }
    thick = n ? thick / n : 0.05; const d3 = tip.sub(J[2]); if (d3.lengthSq() < 1e-6) d3.copy(d2); d3.normalize();
    return cuts[id] = { names, ix, jaw, J, cut, dir: [d1, d2, d3], len: [l1, l2, max(0.08, far)], thick };
  }

  G.Breach = function (W) {
    const B = this, Z = V3(0, 0, 1), up = V3(0, 1, 0); let arm = null, now = null; B.corner = 0; B.off = 0; B.lean = 0;
    const beastOf = f => f.beast || f;
    B.limb = limb; B.prep = f => { const b = beastOf(f); if (b.mesh) limb(f.monster.id, b.mesh); };
    function make(f) { const b = beastOf(f), L = limb(f.monster.id, b.mesh); drop(); const bones = b.mesh.skeleton.bones.map(() => { const o = new THREE.Bone(); o.matrixAutoUpdate = o.matrixWorldAutoUpdate = false; return o; }), inv = b.mesh.skeleton.boneInverses, m = new THREE.SkinnedMesh(L.cut, b.mesh.material); m.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4()); m.frustumCulled = false; m.receiveShadow = true; m.userData.noShadow = 1; W.scene.add(m);
      const q = clamp(0.06 / L.thick, 0.36, 1.6), hand = clamp(0.29 / L.len[2], 0.5, 1.9); arm = { m, L, src: b.mesh, inv, q, hand, tipLen: L.len[2] * hand }; }
    function drop() { if (arm) { W.scene.remove(arm.m); arm.m.skeleton.dispose(); arm = null; } }

    // one bone: its rest place and direction laid onto a new place and direction, longer than it was, face to the light
    const X = V3(), Y = V3(), N = V3(), R0 = new THREE.Matrix4(), R1 = new THREE.Matrix4(), S = new THREE.Matrix4(), T = new THREE.Matrix4();
    const basis = (M, d, n) => { Y.copy(d); N.copy(n).addScaledVector(d, -n.dot(d)); if (N.lengthSq() < 1e-5) N.set(1, 0, 0).addScaledVector(d, -d.x); N.normalize(); X.crossVectors(Y, N); return M.makeBasis(X, Y, N); };
    function lay(out, place, rest, dir, face, along, thick) { basis(R0, rest, Z).transpose(); basis(R1, dir, face); S.makeScale(thick, along, thick); out.copy(R1).multiply(S).multiply(R0); T.makeTranslation(place.x, place.y, place.z); return out.premultiply(T); }
    const Mx = [0, 1, 2].map(() => new THREE.Matrix4()), root = V3(), wrist = V3(), elbow = V3(), tip = V3(), aim = V3(), pole = V3(), eye = V3(), a1 = V3(), a2 = V3(), a3 = V3(), face = V3();
    // up: how far the hand is raised with its fingers spread (1) or thrown forward (0)
    function pose(side, raise, twist) {
      const L = arm.L; face.subVectors(eye, tip).normalize(); a3.subVectors(tip, root).normalize().multiplyScalar(1 - raise).addScaledVector(face, 0.3).addScaledVector(up, raise * 1.25); a3.x += twist; a3.normalize(); wrist.copy(tip).addScaledVector(a3, -arm.tipLen * 0.5);
      let d = wrist.distanceTo(root); const k = max(1, d / ((UPPER + LOWER) * 0.985)), u = UPPER * k, l = LOWER * k; aim.subVectors(wrist, root).normalize(); const x = clamp((u * u - l * l + d * d) / (2 * d), -u, u), h = Math.sqrt(max(0, u * u - x * x)); pole.set(-side * 0.25, 1, 0).addScaledVector(aim, -aim.y + side * 0.25 * aim.x).normalize(); elbow.copy(root).addScaledVector(aim, x).addScaledVector(pole, min(h, 0.34));
      a1.subVectors(elbow, root); const u1 = a1.length(); a1.divideScalar(u1); a2.subVectors(wrist, elbow); const l1 = a2.length(); a2.divideScalar(l1); face.subVectors(eye, elbow).normalize().addScaledVector(up, 0.8);
      lay(Mx[0], root, L.dir[0], a1, face, u1 / L.len[0], arm.q * 1.05); lay(Mx[1], elbow, L.dir[1], a2, face, l1 / L.len[1], arm.q); lay(Mx[2], wrist, L.dir[2], a3, face.subVectors(eye, wrist).normalize(), arm.hand, arm.hand);
      arm.m.skeleton.bones.forEach((b, i) => { b.matrixWorld.copy(Mx[i === L.jaw ? 2 : max(0, L.ix.indexOf(i))]); });
    }

    // a: the actor outside, already on its way to the pane on `side`
    B.start = (a, side) => { B.stop(); const p = W.panes[side > 0 ? 1 : 0]; now = { a, side, p, t: 0, hit: 0, grab: 0, in: -1, was: p.broken }; B.live = true; };
    B.stop = () => { drop(); now = null; B.live = false; B.corner = 0; B.lean = 0; };
    B.mend = () => { B.stop(); W.panes.forEach(p => p.mend()); };
    // behind the loading screen: the cracked panes (0), then the broken ones with an arm through them (1)
    B.rehearse = (k, f) => { if (!k) { W.panes.forEach(p => p.crack(2)); return; } W.panes.forEach(p => p.smash()); if (f) { make(f); const L = W.look; eye.set(L.x, L.y, L.z); root.set(0.38, 1.5, -0.3); tip.set(0.2, 1.4, 1); pose(1, 1, 0); } };
    // here: it stands at the glass. clear: nobody is still walking past the player. True when it is over.
    B.step = (dt, t, here, clear) => {
      if (!now) return true; const n = now, A = G.audio, K = W.wreck, L = W.look, px = n.side * 0.38, calm = W.reduce; if (clear) B.corner += (1 - B.corner) * min(1, dt * (calm ? 3 : 5));
      if (n.in < 0) {
        if (!here || !clear) return false; n.t += dt; const next = n.was ? 0.35 : HITS[n.hit]; if (!n.wind && n.t > next - 0.2) { n.wind = 1; n.a.z -= 0.24; }
        if (n.t < next) return false; n.wind = 0; n.hit++; W.jolt = 1.4; L.shake = max(L.shake, 1.5);
        if (!n.was && n.hit < 3) { n.p.crack(n.hit); A.bang(1); A.smash('glass', { x: px, y: 1.4, z: -0.1 }, 0.16 * n.hit); K.burst('glass', px, 1.45, 0, 5 * n.hit, 0.5, 0.008, null, [0, 0, 0.5]); K.slam(0.4); return false; }
        n.in = 0; if (!n.was) { n.p.smash(); A.smash('glass', { x: px, y: 1.4, z: 0.2 }, 1.15); A.smash('glass', { x: px, y: 1.2, z: 0.4 }, 0.6); A.bang(1); for (let i = 0; i < 9; i++) K.burst('glass', px + (i % 3 - 1) * 0.17, 1.05 + (i / 3 | 0) * 0.36, 0.02, 9, 0.8, i % 2 ? 0.034 : 0.015, null, [-n.side * 0.35, 0.25, 1.5 + (i % 3) * 0.4]); K.slam(1); }
        A.growl(n.a); K.spray(px, 1.45, 0.05, 26, 0.8, 0, [-n.side * 0.2, 0.3, 1.2]); L.shake = 2.4; make(n.a.fig);
      }
      n.in += dt; const s = n.in, f = beastOf(n.a.fig); if (!arm || arm.src !== f.mesh) make(n.a.fig);
      if (n.grab < 3 && s > GRABS[n.grab]) { n.grab++; L.shake = max(L.shake, 1.1); A.play(n.grab === 2 ? 'growl' : 'breath', { x: px, y: 1.45, z: 0.6, car: 1 }, 1, 0.95); K.spray(tip.x, tip.y, tip.z, 5, 0.6, 0, [0, 0.2, 0]); }
      if (!n.off && s > OUT) { n.off = 1; W.jolt = 1.2; L.shake = max(L.shake, 1.4); A.play('clunk', null, 0.7, 0.8); K.burst('glass', px, 1.1, 0.02, 12, 0.6, 0.012, null, [0, 0, 0.4]); }
      // three grabs, each one nearer, between them it feels its way along the air
      eye.set(L.x, L.y, L.z); const shoot = ease(s / 0.17), back = ease((s - OUT) / (END - OUT)); let g = 0.42; GRABS.forEach((q, i) => { const e = (s - q) / (s < q ? 0.17 : 0.34); g = max(g, 0.42 + ([0.68, 0.84, 1][i] - 0.42) * Math.exp(-e * e)); });
      root.set(px, 1.5, -0.3); const gap = 0.44, dx = eye.x - root.x, dy = eye.y - 0.1 - root.y, dz = eye.z - root.z, D = hypot(dx, dy, dz), r = (D - gap) * (0.5 + 0.5 * g) * (0.12 + 0.88 * shoot) * (1 - 0.95 * back), sweep = (1 - g) * 0.7 + 0.05, w = min(shoot, 1 - back);
      tip.set(root.x + dx / D * r + sin(s * 6.1 + 0.6) * sweep * 0.5 * w, root.y + dy / D * r + (sin(s * 8.3) * sweep * 0.3 - (1 - g) * 0.12) * w + sin(t * 37) * 0.006, root.z + dz / D * r);
      if (tip.z < 0.35) tip.x += (px - tip.x) * (1 - max(0, tip.z) / 0.35); arm.m.visible = back < 0.98; pose(n.side, w * clamp(1.25 - g * 0.75, 0.42, 1), sin(s * 6.1 + 0.2) * 0.35 * w); if (Math.random() < dt * 9 && back < 0.4) K.spray(elbow.x, elbow.y - 0.05, elbow.z, 1, 0.2, 0);
      // the arm that is in here cannot hang out there as well
      if (back < 0.98) { const o = f.B[arm.L.names[0]]; if (o) o.scale.setScalar(0.001); }
      B.lean += ((g > 0.6 && !calm ? n.side * 0.07 * g : 0) - B.lean) * min(1, dt * 9); if (s > OUT) B.corner += (0.35 - B.corner) * min(1, dt * 5);
      if (s < END) return false; drop(); now = null; B.live = false; return true;
    };
    // the player: out of the middle, into the corner away from that window, eyes on it
    B.look = dt => { const L = W.look, s = now ? now.side : B.last || 1; if (now) B.last = now.side; else { B.corner *= Math.exp(-dt * 3); B.lean *= Math.exp(-dt * 5); if (B.corner < 0.001) B.corner = 0; } const c = B.corner; L.x = -s * 0.66 * c; L.z = 1.86 - 0.04 * c + abs(B.lean) * 0.9; const off = -s * 0.44 * c; if (c || B.lit) { const q = W.carLight.position; q.set(-s * 0.3 * c, 2.3 - 0.3 * c, 1.15 + 1.2 * c); /* the lamp shows the hand, not its back */ B.lit = c; } L.yaw += off - B.off; B.off = off; if (now || c) L.roll = B.lean; else if (B.rolled) L.roll = 0; B.rolled = now || c; };
    B.focus = () => now && now.in >= 0 ? max(0.35, tip.distanceTo(eye) + 0.12) : now ? 1.9 : 0;
  };
})();
