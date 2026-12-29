// The lift doors: bronze, with tall old glass behind an iron grille, and the shaft that slides past behind them.
// G.liftDoor(side, steel) -> a group for one leaf; side: -1 left, 1 right. The leaf is 0.765 x 2.18 m, its foot at 0.
(function () {
  const G = window.G, PI = Math.PI, LW = 0.765, LH = 2.18, T = 0.04;
  const M = (c, o) => G.mat(c, o || {});
  const at = (m, x, y, z) => { m.position.set(x, y, z || 0); return m; }, box = (w, h, d, m, x, y, z) => at(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m), x, y, z);
  const rr = (P, x, y, w, h, r) => { P.moveTo(x + r, y); P.lineTo(x + w - r, y); P.quadraticCurveTo(x + w, y, x + w, y + r); P.lineTo(x + w, y + h - r); P.quadraticCurveTo(x + w, y + h, x + w - r, y + h); P.lineTo(x + r, y + h); P.quadraticCurveTo(x, y + h, x, y + h - r); P.lineTo(x, y + r); P.quadraticCurveTo(x, y, x + r, y); return P; };
  const hole = (x, y, w, h, r) => rr(new THREE.Path(), x - w / 2, y - h / 2, w, h, r);
  // a slab with holes cut through it, keeping the picture of the metal in place
  function slab(m, holes, w, h, d, y0, bevel) { const s = rr(new THREE.Shape(), -w / 2, y0, w, h, 0.004); s.holes = holes; const g = new THREE.ExtrudeGeometry(s, { depth: d - (bevel || 0) * 2, bevelEnabled: !!bevel, bevelSize: bevel || 0, bevelThickness: bevel || 0, bevelSegments: 2, curveSegments: 28 }); g.translate(0, 0, -d / 2 + (bevel || 0)); const p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / LW + 0.5, p.getY(i) / LH); return new THREE.Mesh(g, m); }
  const frame = (m, x, y, w, h, r, t, d, z) => { const s = rr(new THREE.Shape(), -w / 2 - t, -h / 2 - t, w + 2 * t, h + 2 * t, r + t); s.holes = [hole(0, 0, w, h, r)]; const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.004, bevelThickness: 0.004, bevelSegments: 2, curveSegments: 16 }); return at(new THREE.Mesh(g, m), x, y, z); };
  // old glass: haze at the edges, wipe marks, a hand or a crack
  function glass(w, h, o) {
    const W = 512, H = Math.round(512 * h / w), k = W / w, r = G.rng(o.seed), c = G.canvas(W, H, (c) => {
      const haze = c.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.25, W / 2, H / 2, Math.max(W, H) * 0.62); haze.addColorStop(0, 'rgba(120,130,118,.05)'); haze.addColorStop(1, 'rgba(70,72,58,.62)'); c.fillStyle = haze; c.fillRect(0, 0, W, H);
      for (let i = 0; i < 26; i++) { c.strokeStyle = `rgba(200,205,190,${0.02 + r() * 0.05})`; c.lineWidth = 6 + r() * 26; c.beginPath(); const x = r() * W, y = r() * H; c.arc(x, y, 60 + r() * 220, r() * 6, r() * 6 + 1); c.stroke(); }
      for (let i = 0; i < 40; i++) { const x = r() * W, l = 30 + r() * H * 0.3, y = r() * H * 0.8, g = c.createLinearGradient(0, y, 0, y + l); g.addColorStop(0, 'rgba(190,190,170,.16)'); g.addColorStop(1, 'rgba(190,190,170,0)'); c.fillStyle = g; c.fillRect(x, y, 1 + r() * 3, l); }
      if (o.crack) { const [cx, cy] = [o.crack[0] * W, o.crack[1] * H]; for (let i = 0; i < 11; i++) { let a = i / 11 * 6.28 + r() * 0.4, x = cx, y = cy; c.beginPath(); c.moveTo(x, y); const n = 3 + r() * 5 | 0; for (let j = 0; j < n; j++) { a += (r() - 0.5) * 0.6; x += Math.cos(a) * (0.025 + r() * 0.03) * k; y += Math.sin(a) * (0.025 + r() * 0.03) * k; c.lineTo(x, y); } c.strokeStyle = 'rgba(225,235,225,.75)'; c.lineWidth = 0.0013 * k; c.stroke(); } }
      if (o.hand) { const [hx, hy, a, col] = o.hand; c.save(); c.translate(hx * W, hy * H); c.rotate(a); c.scale(k, k); c.fillStyle = col; const dab = (x, y, a, b, t) => { c.beginPath(); c.ellipse(x, y, a, b, t || 0, 0, 7); c.fill(); }; dab(0, 0.012, 0.034, 0.038); [[-0.032, -0.055, -0.22], [-0.011, -0.07, -0.06], [0.011, -0.069, 0.06], [0.031, -0.053, 0.22]].forEach(([x, y, t]) => { dab(x, y, 0.0075, 0.024, t); dab(x * 1.25, y - 0.034, 0.007, 0.011, t); }); dab(0.05, 0.002, 0.008, 0.026, 0.9); for (let i = 0; i < 5; i++) { const x = -0.03 + r() * 0.06, l = 0.06 + r() * 0.16, g = c.createLinearGradient(0, 0.03, 0, 0.03 + l); g.addColorStop(0, col); g.addColorStop(1, 'rgba(60,0,0,0)'); c.fillStyle = g; c.fillRect(x, 0.03, 0.004 + r() * 0.005, l); } c.restore(); }
    });
    const t = G.tex(c), dirt = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M('#ffffff', { map: t, transparent: true, depthWrite: false, roughness: 0.6, envMapIntensity: 0.3 })), sheen = new THREE.Mesh(new THREE.PlaneGeometry(w, h), M('#0c1210', { transparent: true, opacity: 0.16, depthWrite: false, roughness: 0.06, metalness: 0.2, envMapIntensity: 1.4 }));
    const g = new THREE.Group(); sheen.position.z = 0.002; g.add(dirt, sheen); return g;
  }
  const seam = (g, s) => g.add(box(0.012, LH, 0.05, M('#151412', { roughness: 0.95 }), -s * 0.379, LH / 2, 0));
  G.liftDoor = function (s, steel) {
      const g = new THREE.Group(), y = 1.42, w = 0.57, h = 1.16, iron = M('#23201d', { metalness: 0.75, roughness: 0.42, normalMap: G.brushed(1, 1), envMapIntensity: 0.9 }), gold = M('#7d6034', { metalness: 0.85, roughness: 0.4, envMapIntensity: 1.1 }), bronze = steel.clone(); bronze.color.set('#a08462');
      g.add(slab(bronze, [hole(0, y, w, h, 0.012)], LW, LH, T, 0), frame(gold, 0, y, w, h, 0.012, 0.016, 0.01, 0.018), at(glass(w, h, { seed: s + 13, crack: s > 0 ? [0.3, 0.3] : 0, hand: s < 0 ? [0.6, 0.45, 0.2, 'rgba(96,8,6,.7)'] : [0.35, 0.66, -0.3, 'rgba(150,150,135,.3)'] }), 0, y, -0.008));
      const bar = (x1, y1, x2, y2, t) => { const l = Math.hypot(x2 - x1, y2 - y1), b = box(t || 0.011, l, 0.014, iron, (x1 + x2) / 2, (y1 + y2) / 2, 0.012); b.rotation.z = -Math.atan2(x2 - x1, y2 - y1); g.add(b); }, b0 = y - h / 2, b1 = y + h / 2, H = w / 2, foot = b0 + 0.25;
      [-0.5, 0, 0.5].forEach(k => bar(k * H, b0, k * H, foot)); bar(-H, foot, H, foot, 0.016); bar(-H, b1 - 0.17, H, b1 - 0.17, 0.016); // the fan above and the pickets below leave the middle open to look through
      const top = b1 - 0.17, sun = (a, r0) => { const dx = Math.cos(a), dy = Math.sin(a), l = Math.min(Math.abs(dx) > 1e-3 ? H / Math.abs(dx) : 9, dy > 1e-3 ? 0.17 / dy : 9); bar(dx * r0, top + dy * r0, dx * l, top + dy * l, 0.009); };
      [0.28, 0.62, 1.05, PI / 2, PI - 1.05, PI - 0.62, PI - 0.28].forEach(a => sun(a, 0.06)); const half = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.007, 8, 28, PI), gold); g.add(at(half, 0, top, 0.014)); bar(0, foot, 0, top, 0.012);
      g.add(frame(gold, 0, 0.42, 0.52, 0.5, 0.01, 0.008, 0.004, 0.018)); [0.34, 0.24, 0.14].forEach((q, i) => { const a = new THREE.Mesh(new THREE.TorusGeometry(q * 0.7, 0.005, 8, 30, PI), gold); g.add(at(a, 0, 0.2, 0.022)); }); g.add(box(0.012, 0.4, 0.008, gold, 0, 0.4, 0.022)); seam(g, s);
    const panes = g.children.filter(c => c.isGroup); panes.forEach(c => g.remove(c)); G.bake(g); panes.forEach(c => g.add(c)); return g;
  };

  // The shaft. One storey is 3 m: a slab with its lintel, then the back of a landing door with light in its cracks.
  // shaft.set(d, D): the lift has sunk d metres out of D. The hall it left is above the strip, the next one below it.
  const STOREY = 3, OPEN = 2.3;
  G.makeShaft = function (car) {
    const W = 512, H = 1024, k = H / STOREY, glow = [], face = G.canvas(W, H, c => {
      const r = G.rng(21), slab = (STOREY - OPEN) * k; c.fillStyle = '#6a6459'; c.fillRect(0, 0, W, H); c.fillStyle = '#4b4740'; c.fillRect(0, 0, W, slab);
      for (let y = slab, n = 0; y < H; y += 34, n++) for (let x = -(n % 2) * 42; x < W; x += 84) { const v = 62 + r() * 34 | 0; c.fillStyle = `rgb(${v + 8},${v},${v - 9})`; c.fillRect(x + 2, y + 2, 80, 30); } // brick
      c.fillStyle = '#33312d'; c.fillRect(0, slab - 26, W, 26); c.fillStyle = '#23211e'; c.fillRect(0, 0, W, 12); for (let x = 20; x < W; x += 58) { c.fillStyle = '#5a554c'; c.beginPath(); c.arc(x, slab - 13, 4, 0, 7); c.fill(); } // the beam
      c.fillStyle = '#3c3f3c'; c.fillRect(86, slab + 22, 340, H - slab - 22); c.fillStyle = '#2a2c2a'; for (let y = slab + 60; y < H; y += 118) c.fillRect(86, y, 340, 9); c.fillStyle = '#4a4d49'; c.fillRect(86, slab + 22, 9, H); c.fillRect(417, slab + 22, 9, H); // the landing door from behind
      [[22, 9], [44, 5], [474, 12]].forEach(([x, w]) => { c.fillStyle = '#191715'; c.fillRect(x - 3, 0, w + 6, H); c.fillStyle = '#54504a'; c.fillRect(x, 0, w * 0.5, H); }); // rails and cables
      for (let i = 0; i < 60; i++) { const x = r() * W, y = r() * H, l = 40 + r() * 260, g = c.createLinearGradient(0, y, 0, y + l); g.addColorStop(0, 'rgba(14,12,9,.55)'); g.addColorStop(1, 'rgba(14,12,9,0)'); c.fillStyle = g; c.fillRect(x, y, 2 + r() * 14, l); }
      for (let i = 0; i < 14; i++) G.blob(c, r() * W, r() * H, 30 + r() * 60, 30 + r() * 60, i % 3 ? '#0f0d0b' : '#4a2413', 0.5); glow.push(slab);
    }), light = G.canvas(W, H, c => { const y = glow[0]; c.fillStyle = '#000'; c.fillRect(0, 0, W, H); c.filter = 'blur(5px)'; c.fillStyle = '#c98a44'; c.fillRect(253, y + 24, 7, H); c.fillRect(90, y + 20, 332, 5); c.filter = 'none'; c.fillStyle = '#ffd99a'; c.fillRect(255, y + 24, 2, H); c.fillRect(92, y + 21, 328, 2); });
    const map = G.tex(face, 1, 1), lit = G.tex(light, 1, 1), m = G.mat('#ffffff', { map, emissive: '#ffffff', emissiveMap: lit, emissiveIntensity: 0.9, roughness: 0.95, envMapIntensity: 0.25 }), geo = new THREE.PlaneGeometry(1.9, 1), P = geo.attributes.position, U = geo.attributes.uv, mesh = new THREE.Mesh(geo, m);
    m.color.setScalar(2.4); mesh.position.z = -0.24; mesh.frustumCulled = false; car.add(mesh); const S = { mesh, material: m, up: 0, down: 0 };
    S.span = n => STOREY * Math.max(2, n);
    S.set = (d, D) => { const top = d, bot = d - (D - OPEN), a = Math.max(-0.1, Math.min(2.6, bot)), b = Math.max(a, Math.min(2.6, top)); if (a === S.down && b === S.up) return; S.down = a; S.up = b; // corners: 0, 1 the upper edge, 2, 3 the lower
      [b, b, a, a].forEach((y, i) => { P.setY(i, y); U.setY(i, 1 - (top - y) / STOREY); }); P.needsUpdate = U.needsUpdate = true; };
    // has the wall reached the top of the glass, and is it still over the bottom of it?
    S.covers = () => S.up > 2.1 && S.down < 0.7; S.set(-1, 6); return S;
  };
})();
