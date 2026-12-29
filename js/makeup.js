// The make-up room: turns the pictures in flesh.js and wear.js into skins, wounds, teeth, mouths and clothes.
// Without those pictures everything falls back to the painted versions in faces.js.
(function () {
  const G = window.G, PI = Math.PI, { sin, cos, abs, max, min, pow } = Math, cache = {}, pics = {};
  const load = (o, k) => { const im = new Image(); G.loads.push(im); im.src = o; pics[k] = im; };
  for (const k in G.FLESH || {}) load(G.FLESH[k], k);
  for (const k in G.WEAR || {}) { load(G.WEAR[k].img, 'w:' + k); load(G.WEAR[k].tile, 't:' + k); }
  const pic = G.pic = k => { const im = pics[k]; return im && im.complete && im.naturalWidth ? im : null; };
  const once = (k, f) => { if (cache[k]) return cache[k]; const t = f(); if (t) { t.shared = true; if (t.image) t.image.keep = true; /* copies of this texture use the same picture */ cache[k] = t; } return t; };
  const small = () => (G.faceSize || 2048) < 1024;
  const tiled = (c, w) => { const t = G.tex(c, 1, 1); t.anisotropy = 8; if (w) t.colorSpace = THREE.NoColorSpace; return t; };

  // Lay a tile over whatever is on the canvas: its middle grey changes nothing, so the colour below stays.
  G.overlay = function (c, kind, w, h, size, alpha) { const im = pic(kind); if (!im) return; c.save(); c.globalCompositeOperation = 'hard-light'; c.globalAlpha = alpha == null ? 1 : alpha; for (let y = 0; y < h; y += size) for (let x = 0; x < w; x += size) c.drawImage(im, x, y, size, size); c.restore(); };
  // A skin (or gum, tongue, horn) of a given colour, as a repeating texture
  G.hide = (kind, base, veins, seed) => { const im = pic(kind); if (!im) return tiled(G.paintSkin(base, veins, seed)); const n = min(im.width, small() ? 256 : 512); return once('hide' + [kind, base, n], () => tiled(G.canvas(n, n, c => { c.fillStyle = base; c.fillRect(0, 0, n, n); G.overlay(c, kind, n, n, n); }))); };
  G.hideMat = (kind, base, veins, seed, k) => G.skinMat({ map: G.hide(kind, base, veins, seed) }, Object.assign({ bump: 0.6, px: small() ? 256 : 512 }, k));
  const wet = (key, kind, base, o) => { const im = pic(kind); return G.mat(im ? '#ffffff' : base, Object.assign({ map: im ? G.hide(kind, base) : null }, o)); };
  G.gumMat = o => { const im = pic('gum'); return G.mat(im ? '#ffffff' : '#5d1613', Object.assign({ map: im ? once('gum', () => tiled(G.canvas(256, 256, c => c.drawImage(im, 0, 0, 256, 256)))) : null, roughness: 0.22, envMapIntensity: 0.55, emissive: '#1c0403' }, o)); };
  G.toothMat = o => wet('tooth', 'enamel', '#d2c193', Object.assign({ vertexColors: true, roughness: 0.3, envMapIntensity: 0.45, emissive: '#2b2616' }, o));

  // --- Teeth ------------------------------------------------------------------
  // One curved, slightly crooked fang per entry, all in a single mesh.
  // list: [x, y, z, angle (where the tip points), length, width, lean towards the viewer]
  G.fangs = function (list, m, seed) {
    const P = [], U = [], C = [], I = [], r = G.rng(seed || 5), R = 5, N = 7;
    list.forEach(([x, y, z, a, L, w, lean]) => { const o = P.length / 3, bend = (r() - 0.5) * 0.35, hook = 0.1 + r() * 0.25, fat = 0.85 + r() * 0.3, chip = r() < 0.18 ? 0.72 + r() * 0.15 : 1, u0 = r(), dx = cos(a), dy = sin(a), k0 = 0.7 + r() * 0.35;
      for (let i = 0; i <= R; i++) { const t = i / R * chip, s = w * fat * pow(1 - i / R * chip, 0.72) * (1 + 0.25 * sin(t * PI)) + 0.00015, b = bend * t * t * L, h = (lean || 0) * t * L - hook * t * t * L * 0.6; for (let j = 0; j <= N; j++) { const q = j / N * 2 * PI, cx = cos(q) * s, cz = sin(q) * s * 0.8; P.push(x + dx * L * t - dy * (cx + b), y + dy * L * t + dx * (cx + b), z + cz + h); U.push(u0 + j / N * 0.22, t * 0.4 + u0); const g = (0.42 + 0.58 * min(1, t * 2.4)) * k0; C.push(g, g * (0.72 + 0.28 * min(1, t * 2)), g * (0.62 + 0.38 * min(1, t * 1.8))); if (i < R && j < N) { const p = o + i * (N + 1) + j; I.push(p, p + 1, p + N + 1, p + 1, p + N + 2, p + N + 1); } } } });
    const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.Float32BufferAttribute(a, n); g.setAttribute('position', F(P, 3)); g.setAttribute('uv', F(U, 2)); g.setAttribute('color', F(C, 3)); g.setIndex(I); g.computeVertexNormals(); return new THREE.Mesh(g, m || G.toothMat({ side: THREE.DoubleSide }));
  };
  // A lumpy ring of gum around a mouth w x h, thicker where the teeth are rooted
  function gumRing(w, h, fat, seed) { const g = new THREE.TorusGeometry(1, fat, 9, 46), p = g.attributes.position, n = g.attributes.uv, d = min(w, h); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), a = Math.atan2(y, x), l = 1 + 0.05 * sin(a * 11 + seed) + 0.035 * sin(a * 23 + seed * 2), z = p.getZ(i); p.setXYZ(i, x * l * w, y * l * h, z * d * (0.75 + 0.2 * sin(a * 17 + seed))); n.setXY(i, n.getX(i) * 5, n.getY(i) * 0.9); } g.computeVertexNormals(); return g; }
  // A mouth that opens: maw.open(k) with k 0..1
  G.maw = function (w, h, o) {
    o = o || {}; const g = new THREE.Group(), inner = G.grp(g), n = o.teeth || 14, r = G.rng(n * 7 + 3), L0 = o.len || 0.05, d = min(w, h), list = [];
    inner.add(G.ball(1, new THREE.MeshBasicMaterial({ color: '#070102' }), 0, 0, -d * 0.12, w * 0.86, h * 0.86, 0.03));
    const gum = G.gumMat({ side: THREE.DoubleSide }), pit = new THREE.SphereGeometry(1, 20, 10, 0, 2 * PI, 0, PI * 0.42), pu = pit.attributes.uv; for (let i = 0; i < pu.count; i++) pu.setXY(i, pu.getX(i) * 4, pu.getY(i) * 2); // the wet funnel of the throat, seen from the front
    const ring = G.mesh(gumRing(w, h, 0.13, n), gum); inner.add(ring); const back = G.mesh(new THREE.TorusGeometry(1, 0.2, 6, 30), G.gumMat({ color: '#7a5450' }), 0, 0, -d * 0.1); back.scale.set(w * 0.8, h * 0.8, d * 0.5); inner.add(back); pit.dispose();
    for (let i = 0; i < n; i++) { const a = i / n * 2 * PI + 0.1 + (r() - 0.5) * 0.12, L = L0 * (0.6 + ((i * 7) % 5) / 6) * (0.85 + r() * 0.3), q = 0.98; list.push([cos(a) * w * q, sin(a) * h * q, 0.006 + r() * 0.006, Math.atan2(-sin(a) * h, -cos(a) * w) + (r() - 0.5) * 0.35, L, L * 0.17 + d * 0.012, 0.18]); }
    if (d > 0.04) for (let i = 0; i < n * 0.7; i++) { const a = (i + 0.5) / (n * 0.7) * 2 * PI, L = L0 * 0.5 * (0.7 + r() * 0.5); list.push([cos(a) * w * 0.84, sin(a) * h * 0.84, -d * 0.03, Math.atan2(-sin(a) * h, -cos(a) * w) + (r() - 0.5) * 0.5, L, L * 0.19, 0.3]); }
    inner.add(G.fangs(list, null, n));
    if (o.tongue) { const q = new THREE.SphereGeometry(1, 20, 14), p = q.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, p.getZ(i) * (1 - 0.35 * Math.exp(-x * x * 18)) + 0.25 * y * y); } q.computeVertexNormals(); const im = pic('tongue'), t = G.mesh(q, G.mat(im ? '#ffffff' : '#7a2526', { map: im ? G.hide('tongue', '#8c3a38') : null, roughness: 0.2, envMapIntensity: 0.6, emissive: '#160302' }), 0, -h * 0.52, 0.02); t.scale.set(w * 0.46, h * 0.42, 0.05); inner.add(t); g.tongue = t; }
    g.open = k => { inner.scale.set(0.35 + 0.65 * min(1, k * 1.6), max(0.02, k), 1); g.visible = k > 0.03; if (g.tongue) { g.tongue.rotation.z = sin(performance.now() * 0.0021) * 0.16; g.tongue.position.y = -h * (0.52 + 0.05 * sin(performance.now() * 0.0034)); } };
    g.open(o.at == null ? 1 : o.at); return g;
  };
  // A painted mouthful of real-looking teeth, bent to a smile. c is clipped to the mouth already.
  G.paintTeeth = function (c, cx, my, W, L, D) { const im = pic('teeth'); if (!im) return false; const n = Math.ceil(W * 2), sw = im.width * 0.96 / n; for (let i = 0; i < n; i++) { const u = (i + 0.5) / n * 2 - 1, q = 1 - u * u, y0 = my - L + q * L * 0.675 - 3, y1 = my - L + q * (0.75 * L + D) + 3; c.drawImage(im, im.width * 0.02 + i * sw, im.height * 0.03, sw + 1, im.height * 0.94, cx - W + i * W * 2 / n, y0, W * 2 / n + 0.6, y1 - y0); } return true; };

  // --- Wounds -------------------------------------------------------------------
  const KIND = ['gash', 'claws', 'bite', 'stitch', 'rot', 'burn', 'bruise', 'torn'];
  // painted into a face, a shirt or a skin
  G.paintWound = function (c, kind, x, y, s, rot, alpha) { const im = pic('wounds'), k = KIND.indexOf(kind); if (!im) return; const e = im.width / 4; c.save(); c.translate(x, y); c.rotate(rot || 0); c.globalAlpha = alpha == null ? 1 : alpha; c.drawImage(im, (k % 4) * e, (k >> 2) * e, e, e, -s / 2, -s / 2, s, s); c.restore(); };
  // or laid over an arm or a back as a curved patch: R is the radius of what it lies on, s its size in metres
  const woundMat = () => once('woundMat', () => { const im = pic('wounds'); if (!im) return null; const t = G.tex(G.canvas(small() ? 1024 : 1536, small() ? 512 : 768, (c, w, h) => c.drawImage(im, 0, 0, w, h))); t.shared = true; t.anisotropy = 8; return G.mat('#ffffff', { map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, roughness: 0.26, envMapIntensity: 0.5 }); });
  G.wound = function (kind, R, s, o) {
    o = o || {}; const m = woundMat(); if (!m) return new THREE.Group(); const k = KIND.indexOf(kind), N = 8, e = (o.flat ? 0 : 1), g = new THREE.PlaneGeometry(1, 1, N, N), p = g.attributes.position, u = g.attributes.uv, rr = o.rot || 0;
    for (let i = 0; i < p.count; i++) { const a = p.getX(i) * s, b = p.getY(i) * s, x = a * cos(rr) - b * sin(rr), y = a * sin(rr) + b * cos(rr), q = min(2.7, max(-2.7, x / R)); if (e) p.setXYZ(i, sin(q) * R, y * (o.sy || 1), (cos(q) * (o.sz || 1)) * R); else p.setXYZ(i, x, y, 0); u.setXY(i, (k % 4 + 0.01 + u.getX(i) * 0.98) / 4, 1 - ((k >> 2) + 0.01 + (1 - u.getY(i)) * 0.98) / 2); }
    g.computeVertexNormals(); const x = new THREE.Mesh(g, m); x.renderOrder = 1; x.userData.free = 1; x.userData.noShadow = 1; x.receiveShadow = true; const h = new THREE.Group(); h.add(x); h.userData.wound = 1; if (o.at) h.position.set(...o.at); h.rotation.y = o.turn || 0; return h;
  };

  // --- Clothes --------------------------------------------------------------------
  G.wearOf = id => id && G.WEAR && G.WEAR[id] && pic('w:' + id) && pic('t:' + id) ? G.WEAR[id] : null;
  // plain cloth cut from the same garment, for sleeves, skirts and trousers
  G.wearTile = (id, tint) => once('wt' + id + (tint || ''), () => { const im = pic('t:' + id); return im && tiled(G.canvas(256, 256, c => { c.drawImage(im, 0, 0, 256, 256); if (tint) { c.globalCompositeOperation = 'multiply'; c.fillStyle = tint; c.fillRect(0, 0, 256, 256); } })); });
  // Heights at which the turned (not grown) torso has its rings, bottom to top
  const RINGS = [-0.06, -0.05, 0, 0.14, 0.27, 0.37, 0.42, 0.466, 0.503, 0.51];
  G.paintWear = function (o, turned) {
    const im = pic('w:' + o.look); if (!im) return null; const K = min(2.5, G.torsoK || 2.5); return G.canvas(512 * K, 256 * K, c => {
      c.scale(K, K); c.fillStyle = o.skin || '#c99b7d'; c.fillRect(0, 0, 512, 256); G.overlay(c, 'pores', 512, 256, 128, 0.5); c.fillStyle = 'rgba(236,232,228,0.34)'; c.fillRect(0, 0, 512, 256); /* cloth shades warmer than skin: a neckline should match the neck */
      if (!turned) c.drawImage(im, 0, 0, 512, 256); else for (let j = 0; j < 9; j++) { const f = y => (0.51 - y) / 0.57 * im.height, a = f(RINGS[j + 1]), b = f(RINGS[j]); c.drawImage(im, 0, a, im.width, max(1, b - a), 0, 256 * (8 - j) / 9, 512, 256 / 9 + 0.5); }
      const r = G.rng(o.seed || 6); if (o.tint) { c.globalCompositeOperation = 'multiply'; c.fillStyle = o.tint; c.fillRect(0, 0, 512, 256); c.globalCompositeOperation = 'source-over'; }
      if (o.dirt) for (let i = 0; i < 12; i++) G.blob(c, r() * 512, r() * 256, 30 + r() * 40, 20 + r() * 40, o.dirt, 0.45);
      (o.gore || []).forEach(q => { for (let i = 0; i < 7; i++) G.blob(c, q[1] + (r() - 0.5) * q[3] * 0.7, q[2] + (r() - 0.35) * q[3] * 0.9, q[3] * (0.25 + r() * 0.35), q[3] * (0.3 + r() * 0.5), '#2c0705', 0.75); G.paintWound(c, ...q); G.blob(c, q[1], q[2], q[3] * 0.62, q[3] * 0.62, '#3a0906', 0.35); });
    });
  };
})();
