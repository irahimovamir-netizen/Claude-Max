// The monsters. Each body was grown from one picture: its outline was blown up into a rounded shape,
// its shadows pressed into the surface, joints were set inside it, and the picture became its skin.
// The shapes and skins are in beasts-art.js. This file unpacks them and makes them move.
(function () {
  const G = window.G, PI = Math.PI, { sin, cos, abs, max, min, hypot, atan2, acos } = Math, clamp = (x, a, b) => max(a, min(b, x)), sm = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
  const ART = G.BEAST || {}, skins = {}, shapes = {}, small = () => (G.faceSize || 2048) < 1024;
  for (const k in ART) { const im = new Image(); G.loads.push(im); im.src = ART[k].pic; ART[k].im = im; }

  // One texture and one mesh per monster, shared by every copy of it
  function skin(id) {
    const a = ART[id], half = small(), key = id + half; if (skins[key]) return skins[key]; const w = half ? a.size[0] >> 1 : a.size[0], h = half ? a.size[1] >> 1 : a.size[1], ready = a.im.complete && a.im.naturalWidth;
    const t = ready && !half ? new THREE.Texture(a.im) : new THREE.CanvasTexture(G.canvas(w, h, c => { if (ready) c.drawImage(a.im, 0, 0, w, h); else { c.fillStyle = '#444'; c.fillRect(0, 0, w, h); } })); t.needsUpdate = true; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.shared = true; if (ready) skins[key] = t; return t;
  }
  function shape(id) {
    if (shapes[id]) return shapes[id]; const a = ART[id], s = atob(a.geo), n = a.v, b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i);
    let at = 0; const take = (T, k) => { const x = new T(b.buffer.slice(at, at += k * T.BYTES_PER_ELEMENT)); return x; }, q = take(Uint16Array, n * 3), P = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) P[i] = a.lo[i % 3] + q[i] / 65535 * (a.hi[i % 3] - a.lo[i % 3]);
    const g = new THREE.BufferGeometry(), put = (k, arr, size, norm) => g.setAttribute(k, new THREE.BufferAttribute(arr, size, norm)); put('position', P, 3); put('uv', take(Uint16Array, n * 2), 2, true); g.setIndex(new THREE.BufferAttribute(take(Uint16Array, a.t * 3), 1));
    const N = take(Int8Array, n * 3); for (let i = 0; i < n * 3; i += 3) if (hypot(N[i], N[i + 1], N[i + 2]) < 60) { N[i] = N[i + 1] = 0; N[i + 2] = 127; } put('normal', N, 3, true); put('skinIndex', take(Uint8Array, n * 4), 4); put('skinWeight', take(Uint8Array, n * 4), 4, true); const d = take(Uint8Array, n), C = new Uint8Array(n * 3); for (let i = 0; i < n * 3; i++) C[i] = d[i / 3 | 0]; put('color', C, 3, true);
    g.userData.shared = true; g.computeBoundingSphere(); return shapes[id] = g;
  }

  // --- Moving -------------------------------------------------------------------
  // Two bones reaching for a spot in the plane they walk in. Angles are measured from straight down.
  function reachFor(L, z, y) { const { a, b } = L, d = clamp(hypot(z, y), abs(a - b) + 0.01, (a + b) * 0.999), dir = atan2(z, y), k = acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)), t = dir + k, s = atan2(z - Math.sin(t) * a, y - cos(t) * a); return [t, s]; }
  // Loose spines, all in one mesh. at(): where one stands, which way it points, length, thickness, droop
  function quills(n, at, m) {
    const P = [], N = [], I = [], up = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), v = new THREE.Vector3(), d = new THREE.Vector3(), S = 5;
    for (let i = 0; i < n; i++) { const [x, y, z, dx, dy, dz, L, w, droop] = at(), o = P.length / 3; d.set(dx, dy, dz).normalize(); q.setFromUnitVectors(up, d); for (let k = 0; k < 4; k++) { const u = k / 3, r = w * (1 - u) + 0.0006; for (let s = 0; s < S; s++) { const a = s / S * PI * 2; v.set(cos(a), 0, sin(a)).applyQuaternion(q); N.push(v.x, v.y, v.z); P.push(x + d.x * L * u + v.x * r, y + d.y * L * u + v.y * r - droop * u * u * L, z + d.z * L * u + v.z * r); if (k < 3) { const p = o + k * S + s, e = o + k * S + (s + 1) % S; I.push(p, p + S, e, e, p + S, e + S); } } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return new THREE.Mesh(g, m);
  }
  // Dark smoke that hides where it touches the floor
  let puffT; const smoke = (f, n, w, z, color, k) => { if (!puffT) { puffT = new THREE.CanvasTexture(G.canvas(64, 64, c => { const g = c.createRadialGradient(32, 32, 2, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64); })); puffT.shared = true; } const L = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: puffT, color, transparent: true, opacity: Math.min(0.95, k), depthWrite: false })); m.userData.noShadow = 1; m.renderOrder = 2; m.position.set((i / (n - 1) - 0.5) * w, 0.1, z + (i % 3) * 0.09); f.root.add(m); L.push(m); } f.puffs = t => L.forEach((m, i) => { const q = t * 0.35 + i * 1.7; m.position.y = k * 0.24 + sin(q) * 0.03; m.rotation.z = q; m.scale.setScalar(k * (0.9 + 0.14 * sin(q * 1.6))); }); };
  // Which bones carry it, in stepping order: [upper, lower, foot, phase]
  const WALK = { crawler: [['shR', 'elR', 'haR', 0], ['shL', 'elL', 'haL', PI], ['thL', 'knL', 'ftL', 0.35], ['thR', 'knR', 'ftR', PI + 0.35]], long: [['thR', 'knR', 'ftR', 0], ['thL', 'knL', 'ftL', PI], ['rrR', 'frR', null, PI * 0.8], ['rrL', 'frL', null, PI * 1.8]] };
  function legs(f, st, o) {
    const j = f.j, p = st.phase, A = min(1, st.amp), run = max(0, st.amp - 1), D = G.stride({}, st.amp), stance = 0.6 - run * 0.2, reach = min(f.legLen * 0.62, stance * D / 2) * A * (o.reach == null ? 1 : o.reach), bob = sin(p) * sin(p);
    f.hips.position.y = f.hips.userData.y - (0.012 + 0.03 * bob + run * 0.03) * A * f.legLen; f.hips.position.x = f.hips.userData.x + sin(p) * 0.02 * A;
    for (const L of f.legs) {
      let u = (p + L.o - PI / 2) / (2 * PI); u -= Math.floor(u); let z, y = 0, pitch; if (u < stance) { const k = u / stance, heel = max(0, k - 0.62) / 0.38; z = reach * (1 - 2 * k); pitch = -0.2 * max(0, 1 - k * 7) + 0.5 * heel * heel; y = 0.05 * heel * heel; } else { const k = (u - stance) / (1 - stance), e = sm(k); z = reach * (2 * e - 1); y = (0.09 + run * 0.16) * sin(k * PI); pitch = 0.5 * (1 - e) - 0.2 * e; }
      const drop = f.hips.userData.y - f.hips.position.y; let th, kn = 0; if (L.B) { const [t, s] = reachFor(L, L.z + z, L.y - drop - y * A * f.legLen); th = -(t - L.ta); kn = -(s - L.sa) - th; } else { th = -atan2(z, L.y); }
      swing(L.A, th, f.ax); if (L.B) swing(L.B, kn, f.ax); if (L.F) swing(L.F, pitch * A - th - kn, f.ax);
    }
  }
  const swing = (b, a, ax) => { b.quaternion.setFromAxisAngle(ax, a); };

  G.beast = function (id) {
    const a = ART[id], f = { root: new THREE.Group(), j: {}, spec: {} }, B = {}, list = []; f.body = new THREE.Group(); f.root.add(f.body); f.turned = new THREE.Group(); f.body.add(f.turned); const yaw = a.yaw || 0; f.turned.rotation.y = yaw; f.ax = new THREE.Vector3(cos(yaw), 0, sin(yaw));
    a.bones.forEach(([n, p, x, y, z]) => { const b = new THREE.Bone(), q = p < 0 ? [0, 0, 0, 0, 0] : a.bones[p]; b.position.set(x - q[2], y - q[3], z - q[4]); b.userData.x = b.position.x; b.userData.y = b.position.y; b.userData.at = [x, y, z]; b.name = n; list.push(b); if (p >= 0) list[p].add(b); B[n] = b; });
    const m = f.mat = G.skinMat({ map: skin(id), alphaTest: 0.5, vertexColors: true, roughness: 0.62, envMapIntensity: 0.32 }, Object.assign({ tile: 26, pore: 0.2, bump: 0.55, px: small() ? 650 : 1300, sss: 0.55 }, LOOK[id])), o = f.mesh = new THREE.SkinnedMesh(shape(id), m); o.frustumCulled = false; f.turned.add(o); o.add(list[0]); f.root.updateMatrixWorld(true); o.bind(new THREE.Skeleton(list)); f.B = B; f.hips = list[0];
    // eyes that shine on their own
    f.eyes = null; f.glow = (a.eyes || []).map(([x, y, z, r]) => { const q = B.head.userData.at, e = G.ball(r, new THREE.MeshBasicMaterial({ color: new THREE.Color(a.glow).multiplyScalar(a.gk < 1 ? 0.8 : 1.6), transparent: a.gk < 1, opacity: a.gk < 1 ? a.gk : 1, depthWrite: a.gk >= 1 }), x - q[0], y - q[1], z - q[2]); e.userData.noShadow = 1; B.head.add(e); return e; });
    const h = (B.head || f.hips).userData.at, F = f.focus = new THREE.Group(); F.position.set(a.focus[0] - h[0], a.focus[1] - h[1], a.focus[2] - h[2]); (B.head || f.hips).add(F);
    const nose = new THREE.Group(); nose.position.z = a.hi[2] - 0.09 - f.hips.userData.at[2]; f.hips.add(nose); f.j = Object.assign({ nose }, B); f.shadow = G.blobShadow(clamp((a.hi[0] - a.lo[0]) * 0.36, 0.4, 0.75)); f.root.add(f.shadow);
    f.legs = (WALK[id] || [['thL', 'knL', 'ftL', 0], ['thR', 'knR', 'ftR', PI]]).filter(q => B[q[0]]).map(([u, l, t, ph]) => { const P = B[u].userData.at, K = B[l] && B[l].userData.at, T = (B[t] || {}).userData ? B[t].userData.at : K ? [K[0], 0.04, K[2]] : null, L = { A: B[u], B: K && T ? B[l] : null, F: B[t], o: ph, y: P[1] - (T || [0, 0])[1], z: 0 }; if (L.B) { L.a = hypot(P[1] - K[1], K[2] - P[2]); L.b = hypot(K[1] - T[1], T[2] - K[2]); L.ta = atan2(K[2] - P[2], P[1] - K[1]); L.sa = atan2(T[2] - K[2], K[1] - T[1]); L.z = clamp(T[2] - P[2], -0.12, 0.12); } return L; });
    f.legLen = f.legs.length ? max(...f.legs.map(l => l.y)) : 0.8; f.k = Math.random() * 40; f.open = 0; f.up = 0; const act = ACT[id] || {};
    const rest = () => { for (const b of list) { b.rotation.set(0, 0, 0); b.scale.setScalar(1); b.position.x = b.userData.x; b.position.y = b.userData.y; } };
    if (act.make) act.make(f, B); if (act.poses) { let n = Math.random() * 9 | 0; f.pose = () => { rest(); n++; act.poses(f, B, n % 5); }; f.pose(); }
    f.tick = (t, dt, st) => {
      const A = min(1, st.amp), p = st.phase, d = (q, k) => G.drift(t * q, f.k + k), near = f.lunge ? 1 : sm(1 - (st.dist - 0.6) / 3.2), jolt = max(0, d(1.7, 40) - 0.62) * 2.4; f.up += (near - f.up) * min(1, dt * 5);
      if (!act.poses || f.lunge) { rest(); legs(f, st, act);
        // it breathes, sways over its feet, and the arms trail behind
        const br = sin(t * 1.9 + f.k); if (B.spine) { B.spine.scale.set(1 + br * 0.008, 1, 1 + br * 0.03); B.spine.rotation.set((0.05 + 0.12 * f.up) * (act.lean == null ? 1 : act.lean) + cos(p * 2) * 0.02 * A + br * 0.01, sin(p) * 0.1 * A, sin(p) * -0.035 * A + d(0.6, 1) * 0.03); } f.hips.rotation.y = sin(p) * -0.08 * A; f.hips.rotation.z = sin(p) * 0.03 * A;
        if (!WALK[id] || id === 'long') for (const [n, x, o] of [['L', 1, PI], ['R', -1, 0]]) { const s = B['sh' + n], e = B['el' + n], h = B['ha' + n], rest1 = act.stay && act.stay[n], c = rest1 ? 0 : f.up * (act.grab == null ? 1 : act.grab); if (!s) continue; if (rest1) { s.rotation.set(sin(p + o) * 0.05 * A, 0, 0); if (e) e.rotation.set(0, 0, 0); if (h) h.rotation.set(0, 0, d(1.6, 15 + x) * 0.04); continue; } s.rotation.set(sin(p + o) * 0.26 * A * (1 - c * 0.7) - c * (0.62 + 0.1 * sin(t * 5 + o)) + d(0.9, 3 + x) * 0.05, 0, x * (d(0.7, 6 + x) * 0.05 + c * 0.1)); if (e) e.rotation.set(-0.08 - max(0, sin(p + o + 0.6)) * 0.22 * A - c * 0.5 + d(1.1, 9 + x) * 0.06, 0, 0); if (h) h.rotation.set(sin(p + o + 1.2) * 0.12 * A + c * 0.35 + d(1.9, 12 + x) * 0.1, 0, d(1.6, 15 + x) * 0.09); }
        if (B.head) B.head.rotation.set(-0.03 - f.up * 0.1 - (B.spine ? B.spine.rotation.x * 0.7 : 0) + d(1.1, 20) * 0.05, d(0.8, 21) * 0.16 * (1 - f.up * 0.6) - (B.spine ? B.spine.rotation.y * 0.8 : 0), d(0.7, 22) * 0.09 + (jolt ? sin(t * 40) * jolt * 0.16 : 0)); if (B.neck) B.neck.rotation.set(d(0.9, 23) * 0.05, d(0.7, 24) * 0.1, d(0.6, 25) * 0.05);
      }
      const want = f.lunge ? 0.8 + 0.2 * sin(t * 31) : clamp(0.25 + d(1.3, 30) * 0.35 + f.up * 0.5 + (f.up > 0.4 ? sin(t * 12) * 0.12 : 0), 0, 1); f.open += (want - f.open) * min(1, dt * 12); if (B.jaw) { const k = f.open * (act.jaw || 0.022); B.jaw.position.y = B.jaw.userData.y - k; B.jaw.rotation.x = k * 3; } if (B.jaw2) { B.jaw2.position.y = B.jaw2.userData.y - (0.3 + 0.7 * abs(sin(t * 2.3))) * 0.016; }
      if (act.tick) act.tick(f, B, t, st, d, p, A);
      f.glow.forEach((e, i) => e.scale.setScalar(0.9 + 0.18 * d(3, 50) + f.up * 0.25));
    };
    return f;
  };

  // How each skin takes the light
  const LOOK = { split: { wet: 0.3 }, ember: { wet: 0.3, sss: 0 }, grin: { sss: 0.15 }, slip: { wet: 0.35 }, crawler: { wet: 0.2 }, hinge: { wet: 0.25 }, drowned: { wet: 0.8, sss: 0.2 }, dark: { wet: 0.4, sss: 0.1 }, ceiling: { wet: 0.5, sss: 0 }, glutton: { sss: 0.1, pore: 0.1 }, mannequin: { sss: 0.2, pore: 0.08, tile: 40 }, hair: { sss: 0.1 }, centipede: { wet: 0.2, sss: 0.3 }, reversed: { sss: 0.1 }, long: { sss: 0.2 }, couple: { wet: 0.3 } };

  // What only one of them does
  const ACT = {
    // the sheet hangs still, and is somewhere else after every blink of the lamp
    mannequin: { jaw: 0.05, reach: 0, make(f) { smoke(f, 7, 0.7, 0.18, '#26302c', 0.5); }, poses(f, B, n) { const k = [[0, 0, 0], [-1.3, -0.1, 0.12], [-0.2, -1.4, -0.16], [-1.25, -1.35, 0.05], [-0.5, -0.5, 0.26]][n]; B.shL.rotation.x = k[0]; B.shR.rotation.x = k[1]; B.elL.rotation.x = k[0] * 0.3; B.elR.rotation.x = k[1] * 0.3; B.head.rotation.z = k[2]; B.head.rotation.y = -k[2]; B.spine.rotation.z = -k[2] * 0.4; f.body.position.y = [0, 0.03, 0.05, 0.1, 0.02][n]; }, tick(f, B, t, st, d) { f.puffs(t); for (const [n, k] of [['clL', 1], ['clR', 2], ['clM', 3]]) { B[n].rotation.x = d(0.5, k) * 0.05; B[n].rotation.z = d(0.4, k + 4) * 0.03; } } },
    drowned: { poses(f, B, n) { const k = [[0, 0, 0], [-0.9, 0.2, 0.2], [0.2, -1.0, -0.15], [-0.7, -0.8, 0.1], [0.3, 0.1, 0.3]][n]; B.shL.rotation.x = k[0]; B.shR.rotation.x = k[1]; B.head.rotation.z = k[2]; B.head.rotation.y = k[2] * 1.2; B.spine.rotation.x = 0.08 * n; const s = n % 2 ? 1 : -1; B.thL.rotation.x = 0.22 * s; B.thR.rotation.x = -0.26 * s; B.knL.rotation.x = s < 0 ? 0.25 : 0; B.knR.rotation.x = s > 0 ? 0.25 : 0; }, tick(f, B, t) { if (!f.lunge) B.head.rotation.x = sin(t * 47) * 0.008; } },
    // eight points of the compass: opposite legs lift together
    hair: { grab: 0.8, stay: { L: 1 }, tick(f, B, t, st, d, p, A) { for (let i = 1; i <= 6; i++) { const s = i < 4 ? -1 : 1, q = p * 1.5 + (i % 2 ? 0 : PI) + i * 0.25, up = max(0, sin(q)) * A, a = B['a' + i], b = B['b' + i], c = B['c' + i]; a.rotation.set(-cos(q) * 0.2 * A, 0, s * (up * 0.26 + d(1.3, i) * 0.015)); b.rotation.set(cos(q) * -0.12 * A, 0, -s * up * 0.3); if (c) c.rotation.set(0, 0, -s * up * 0.16); } f.hips.position.y = f.hips.userData.y + abs(sin(p * 1.5)) * 0.03 * A + d(0.8, 7) * 0.012; f.hips.position.x = f.hips.userData.x + sin(p * 1.5) * 0.03 * A; B.ab.rotation.set(d(0.7, 8) * 0.05, 0, d(0.9, 9) * 0.05 + sin(p * 1.5) * 0.03 * A); B.haR.rotation.z = sin(t * 3.1) * 0.14; } },
    centipede: { lean: 1.6, reach: 0.8, tick(f, B, t, st, d, p, A) { f.body.position.y = abs(sin(p)) * 0.05 * A; f.hips.rotation.z = sin(p) * 0.09 * A; ['t1', 't2', 't3'].forEach((n, i) => { B[n].rotation.z = sin(t * 3.4 - i * 0.9) * (0.1 + i * 0.05) + sin(p - i * 0.7) * 0.1 * A; B[n].rotation.x = sin(t * 2.6 - i) * 0.08 - f.up * 0.12; }); for (const [n, k] of [['hrL', 0], ['hrM', 1], ['hrR', 2]]) { B[n].rotation.z = d(1.4, 60 + k) * 0.07 + sin(p * 2 - 0.8 - k) * 0.05 * A; B[n].rotation.x = sin(p * 2 - 1) * 0.08 * A; } } },
    couple: { tick(f, B, t, st, d, p) { B.head2.rotation.set(d(1.5, 70) * 0.09, d(1.2, 71) * 0.2, d(1, 72) * 0.12 + sin(t * 37) * max(0, d(1.1, 73) - 0.6) * 0.12); B.shL.rotation.z += sin(t * 1.7) * 0.1; B.haL.rotation.z += sin(t * 2.4) * 0.12; } },
    witness: { jaw: 0.03, tick(f, B, t, st, d, p, A) { B.skL.rotation.x = sin(p - 0.6) * 0.12 * A; B.skR.rotation.x = -sin(p - 0.6) * 0.12 * A; B.head.rotation.z += sin(t * 1.3) * 0.14; } },
    stretch: { stay: { R: 1 }, tick(f, B, t, st, d) { B.head.rotation.z += 0.08 + sin(t * 0.9) * 0.1; } },
    crawler: { tick(f, B, t, st, d, p, A) { const run = max(0, st.amp - 1); f.body.position.y = abs(sin(p)) * (0.03 + run * 0.12) * A; B.spine.rotation.x = sin(p * 2) * 0.04 * A; B.neck.rotation.x = -sin(p * 2 - 0.5) * 0.08 * A + f.up * 0.12; B.head.rotation.x = f.up * -0.12 + d(1.2, 80) * 0.06; B.tail.rotation.z = sin(t * 5) * 0.2; } },
    hinge: { jaw: 0.035, tick(f, B, t, st, d, p, A) { const w = d(1.1, 90) * 0.1 + f.up * 0.22; B.wL1.rotation.y = -w; B.wL2.rotation.y = -w * 0.8; B.wL1.rotation.z = w * 0.4; B.wR.rotation.y = w * 0.6; B.wRb.rotation.y = w * 0.4; } },
    // it hangs from the ceiling by its fingers, face down the hall
    ceiling: { grab: 0, reach: 0, tick(f, B, t, st, d, p, A) { const drop = f.lunge ? Math.min(1, (f.fall = (f.fall || 0) + (st.dt || 0) * 6)) : (f.fall = 0); f.body.rotation.z = PI * (1 - drop); f.body.position.y = 2.6 * (1 - drop);  for (let i = 1; i <= 5; i++) { const s = i < 3 ? -1 : 1, q = p * 1.4 + (i % 2 ? 0 : PI) + i * 0.5, up = max(0, sin(q)) * A; B['a' + i].rotation.set(-cos(q) * 0.16 * A + d(1.1, i) * 0.03, 0, s * up * 0.16); B['b' + i].rotation.set(-cos(q) * 0.14 * A, 0, -s * up * 0.2); if (B['c' + i]) B['c' + i].rotation.set(0, 0, d(1.7, i + 5) * 0.09 - s * up * 0.14); } f.hips.position.y = f.hips.userData.y + sin(p * 1.4) * 0.03 * A; B.head.rotation.set(f.up * -0.15, d(0.8, 95) * 0.16, d(0.7, 96) * 0.16 + sin(t * 43) * max(0, d(1.3, 97) - 0.55) * 0.2); } },
    // the wings beat faster than the eye follows
    marionette: { reach: 0, grab: 0.9, tick(f, B, t, st, d, p, A) { f.body.position.y = 0.3 + sin(t * 2.3) * 0.06 + d(1.1, 100) * 0.05; f.body.position.x = d(0.9, 101) * 0.06; f.body.rotation.z = d(0.8, 102) * 0.1; const w = sin(t * 71) * 0.42; B.wL1.rotation.set(0, w, w * 0.16); B.wL2.rotation.set(0, -w * 0.9, w * 0.1); B.wR1.rotation.set(0, -w, -w * 0.16); B.wR2.rotation.set(0, w * 0.9, -w * 0.1); B.tl1.rotation.z = sin(t * 1.7) * 0.08; B.tl2.rotation.z = sin(t * 1.7 - 0.7) * 0.12; B.tl3.rotation.z = sin(t * 1.7 - 1.4) * 0.16 + f.up * 0.2; for (const [n, k] of [['L', 1], ['R', 2]]) { B['th' + n].rotation.x = -0.15 + d(0.9, 103 + k) * 0.14; B['ft' + n].rotation.x = 0.2 + d(1.2, 106 + k) * 0.18; } } },
    // short, quick hops; the raised finger keeps calling you closer
    reversed: { reach: 0, grab: 0.35, jaw: 0.035, tick(f, B, t, st, d, p, A) { const h = abs(sin(p)); f.body.position.y = h * h * 0.16 * A; f.body.scale.y = 1 + (h - 0.4) * 0.05 * A; B.spine.rotation.x += (0.5 - h) * 0.12 * A; const c = sin(t * 5.2) > 0 ? sin(t * 10.4) : 0; B.haR.rotation.x = -0.1 + max(0, c) * 0.45; B.elR.rotation.z += max(0, c) * 0.06; B.erL.rotation.z = d(1.6, 110) * 0.14 - h * 0.1 * A; B.erR.rotation.z = d(1.4, 111) * 0.14 + h * 0.1 * A; B.erL.rotation.x = B.erR.rotation.x = (0.5 - h) * 0.25 * A; } },
    glutton: { lean: 0.6, grab: 0.7, jaw: 0.07, make(f) { smoke(f, 13, 1.25, 0.24, '#0b0b0c', 0.9); }, tick(f, B, t, st, d, p, A) { f.puffs(t); f.hips.rotation.z = sin(p) * 0.07 * A; const k = 0.5 + 0.5 * sin(t * 2.2); B.spine.scale.x = 1 + k * 0.035; B.spine.scale.y = 1 - k * 0.015; } },
    long: { tick(f, B, t, st, d, p, A) { B.neck.rotation.z = sin(t * 0.8) * 0.08 + sin(p) * 0.05 * A; B.neck.rotation.x = f.up * 0.24; B.head.rotation.x -= f.up * 0.2; B.head.rotation.z += sin(t * 0.8 - 0.8) * 0.1; B.tail.rotation.z = sin(t * 2) * 0.1; } },
    // two halves of a jaw, a tongue with a will of its own, rags that swing late
    split: { lean: 0.7, tick(f, B, t, st, d, p, A) { const k = f.open; B.jL.rotation.z = 0.04 + k * 0.3; B.jR.rotation.z = -0.04 - k * 0.3; B.jL.rotation.y = k * 0.25; B.jR.rotation.y = -k * 0.25; ['t1', 't2', 't3', 't4'].forEach((n, i) => { B[n].rotation.z = sin(t * 3.1 - i * 0.8) * (0.05 + i * 0.05) + sin(p - i * 0.6) * 0.06 * A; B[n].rotation.x = sin(t * 2.2 - i) * 0.05 - f.up * 0.1; }); B.cl.rotation.x = sin(p * 2 - 0.9) * 0.07 * A + d(0.7, 121) * 0.03; B.cl.rotation.z = sin(p - 0.7) * 0.05 * A; } },
    grin: { grab: 1.1, tick(f, B, t, st, d) { B.head.rotation.z += -0.05 + sin(t * 0.8) * 0.13; for (const n of ['L', 'R']) B['ha' + n].rotation.x += 0.25 + sin(t * 7 + (n === 'L' ? 0 : 2)) * 0.07; } },
    // the spines stand up when it smells you
    ember: { lean: 1.5, grab: 0.7, make(f, B) { const r = G.rng(31), rr = (a, b) => a + r() * (b - a), m = G.mat('#17140f', { roughness: 0.32, envMapIntensity: 0.6 }), q = quills(190, () => { const y = rr(-0.05, 0.52), x = rr(-1, 1); return [x * 0.17, y, -0.09 - (1 - x * x) * 0.03, x * 0.6 + rr(-0.15, 0.15), 0.75 + rr(-0.2, 0.5), -1, rr(0.14, 0.46) * (0.6 + y), rr(0.003, 0.006), 0.08]; }, m); f.back = new THREE.Group(); f.back.add(q); B.spine.add(f.back); }, tick(f, B, t, st, d, p, A) { const k = f.up * 0.16 + d(1.5, 130) * 0.05; B.q1.rotation.x = -0.1 + k + sin(p * 2) * 0.05 * A; B.q2.rotation.z = k * 0.6 + sin(p * 2 - 0.5) * 0.03 * A; B.q3.rotation.z = -k * 0.6 - sin(p * 2 - 0.5) * 0.03 * A; f.back.rotation.x = k; ['t1', 't2', 't3'].forEach((n, i) => { B[n].rotation.z = sin(t * 5 - i * 0.9) * (0.08 + i * 0.07); B[n].rotation.x = -f.up * 0.12; }); B.head.rotation.z += d(1.3, 131) * 0.16; } },
    slip: { lean: 0.5 }, dark: { lean: 1.3, tick(f, B, t) { B.head.rotation.z += sin(t * 0.7) * 0.12; } }, surgeon: { lean: 1.2 }
  };

  // --- The borrowed face ----------------------------------------------------------
  // It walks up as a resident (without swinging its arms: the first, quiet tell). Then the body cannot hold it any more.
  G.disguise = function (base, make) {
    const man = G.person(base), b = make(), f = { root: man.root, body: man.body, spec: man.spec, shadow: man.shadow, base, man, beast: b, looks: man.looks, shapes: man.shapes, out: false }; man.root.add(b.root); b.root.remove(b.shadow); const parts = man.root.children.filter(c => c !== b.root && c !== man.shadow);
    const show = on => { f.out = on; b.root.visible = on; parts.forEach(c => { c.visible = !on; }); }; Object.defineProperties(f, { j: { get: () => f.out ? b.j : man.j }, focus: { get: () => f.out ? b.focus : man.focus }, lunge: { get: () => b.lunge, set: v => { b.lunge = v; } }, talk: { value: 0, writable: true } }); show(false); f.both = on => { if (on) { b.root.visible = true; parts.forEach(c => { c.visible = true; }); } else show(f.out); };
    f.tick = (t, dt, st) => {
      const r = st.reveal || 0; if (r > 0.42 !== f.out) show(!f.out);
      if (!f.out) { st.stiff = 0.85; G.walk(man, st); G.live(man, st); if (r) { const k = r / 0.42, j = man.j, q = sin(t * 53) * k; j.spine.rotation.x = -0.5 * k + q * 0.12; j.spine.rotation.z += q * 0.16; j.head.rotation.x = -0.7 * k; j.head.rotation.z = q * 0.4; for (const [n, x] of [['L', 1], ['R', -1]]) { j['sh' + n].rotation.z = x * (0.12 + k * 0.7); j['el' + n].rotation.x = -0.9 * k + q * 0.3; } j.spine.scale.set(1 + k * 0.25, 1, 1 + k * 0.35); man.rot(Math.round(k * 6) / 6); } else if (man.j.spine.scale.x !== 1) { man.j.spine.scale.setScalar(1); man.rot(0); } return; }
      b.tick(t, dt, st); const k = clamp((r - 0.42) / 0.58, 0, 1), e = 1 + 2.4 * Math.pow(k - 1, 3) + 1.4 * Math.pow(k - 1, 2); b.root.scale.set(0.7 + 0.3 * e, 0.62 + 0.38 * e, 0.7 + 0.3 * e); if (k < 1 && b.B && b.B.spine) { b.B.spine.rotation.x += (1 - k) * 0.7; b.B.spine.rotation.z += sin(t * 49) * (1 - k) * 0.1; }
    };
    return f;
  };
})();
