// Fine geometry: moulded doors, cornices, lamp housings, lift hardware.
(function () {
  const G = window.G, PI = Math.PI, { mat, mesh, grp, box, cyl, ball } = G;

  // A box with softened edges. Its texture coordinates are in metres.
  const bev = G.bev = function (w, h, d, m, x, y, z, b) {
    b = Math.min(b || 0.006, w / 3, h / 3, d / 3); const s = new THREE.Shape(), a = w / 2 - b, c = h / 2 - b;
    s.moveTo(-a, -c); s.lineTo(a, -c); s.lineTo(a, c); s.lineTo(-a, c); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, steps: 1 }); g.translate(0, 0, -d / 2 + b); return mesh(g, m, x, y, z);
  };
  // A picture-frame ring: outer size, bar width, depth
  const ring = G.ring = function (w, h, t, d, m, x, y, z) {
    const s = new THREE.Shape(); s.moveTo(-w / 2, -h / 2); s.lineTo(w / 2, -h / 2); s.lineTo(w / 2, h / 2); s.lineTo(-w / 2, h / 2); s.closePath();
    const o = new THREE.Path(), a = w / 2 - t, c = h / 2 - t; o.moveTo(-a, -c); o.lineTo(-a, c); o.lineTo(a, c); o.lineTo(a, -c); o.closePath(); s.holes.push(o);
    return mesh(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: d * 0.4, bevelThickness: d * 0.4, bevelSegments: 2 }), m, x, y, z);
  };
  // A moulding: a 2D profile [out from wall, up] pulled along the hall
  function moulding(profile, len, m, side, x, y, z) {
    const s = new THREE.Shape(); profile.forEach(([a, b], i) => s[i ? 'lineTo' : 'moveTo'](-side * a, b)); s.closePath();
    return mesh(new THREE.ExtrudeGeometry(s, { depth: len, bevelEnabled: false, curveSegments: 6 }), m, x, y, z);
  }
  // Welds everything inside a rigid group into one mesh per material.
  G.bake = function (g) {
    const sets = new Map(), keep = [], inv = new THREE.Matrix4(); g.updateMatrixWorld(true); inv.copy(g.matrixWorld).invert();
    g.traverse(o => { if (o === g) return; if (o.isInstancedMesh || o.isLine) { keep.push([o, new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)]); } else if (o.isMesh) { if (!sets.has(o.material)) sets.set(o.material, []); sets.get(o.material).push(o); } });
    const out = []; sets.forEach((list, m) => {
      const parts = list.map(o => { const q = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); q.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); o.geometry.dispose(); return q; });
      const n = parts.reduce((a, q) => a + q.attributes.position.count, 0), geo = new THREE.BufferGeometry();
      for (const [k, z] of [['position', 3], ['normal', 3], ['uv', 2]]) { const arr = new Float32Array(n * z); let at = 0; parts.forEach(q => { if (q.attributes[k]) arr.set(q.attributes[k].array, at); at += q.attributes.position.count * z; }); geo.setAttribute(k, new THREE.BufferAttribute(arr, z)); }
      const r = new THREE.Mesh(geo, m); r.renderOrder = list[0].renderOrder; out.push(r);
    });
    g.clear(); out.forEach(o => g.add(o)); keep.forEach(([o, mx]) => { mx.decompose(o.position, o.quaternion, o.scale); g.add(o); }); return g;
  };
  // Many copies of one small shape drawn in a single call
  G.many = function (geo, m, list) { const im = new THREE.InstancedMesh(geo, m, list.length), o = new THREE.Object3D(); list.forEach(([x, y, z, rx, ry, rz, s], i) => { o.position.set(x, y, z); o.rotation.set(rx || 0, ry || 0, rz || 0); o.scale.setScalar(s || 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); }); return im; };

  G.doorLeaf = function (m, brass, dark) { // origin at the leaf's centre, front at +z
    const g = new THREE.Group(); g.add(bev(0.86, 2.02, 0.034, m, 0, 0, 0));
    [[0.62, 0.72, -0.5], [0.62, 0.86, 0.45]].forEach(([w, h, y]) => { g.add(ring(w, h, 0.028, 0.009, m, 0, y, 0.017), bev(w - 0.13, h - 0.13, 0.016, m, 0, y, 0.02, 0.007)); });
    const lock = grp(g, -0.36, -0.02, 0.02); lock.add(bev(0.05, 0.2, 0.01, brass, 0, 0, 0, 0.004), cyl(0.012, 0.012, 0.05, brass, 0, 0.03, 0.025, 14).rotateX(PI / 2)); const lever = cyl(0.0095, 0.0075, 0.115, brass, 0.052, 0.03, 0.05, 12); lever.rotation.z = PI / 2; lock.add(lever, ball(0.011, brass, 0.11, 0.03, 0.05), ball(0.0125, brass, 0, 0.03, 0.05), cyl(0.0065, 0.0065, 0.004, dark, 0, -0.05, 0.007, 10).rotateX(PI / 2), box(0.005, 0.02, 0.003, dark, 0, -0.06, 0.007));
    g.add(mesh(new THREE.TorusGeometry(0.0095, 0.003, 8, 18), brass, 0, 0.53, 0.032), ball(0.007, dark, 0, 0.53, 0.031, 1, 1, 0.4));
    g.add(bev(0.15, 0.085, 0.007, brass, 0, 0.66, 0.031, 0.003), bev(0.74, 0.15, 0.004, brass, 0, -0.93, 0.02, 0.0015));
    for (const y of [-0.75, 0.05, 0.8]) g.add(cyl(0.011, 0.011, 0.1, brass, 0.432, y, 0.017, 10), ball(0.0125, brass, 0.432, y + 0.052, 0.017), ball(0.0125, brass, 0.432, y - 0.052, 0.017));
    return G.bake(g);
  };
  G.doorCase = function (m) {
    const g = new THREE.Group(); for (const s of [-1, 1]) g.add(bev(0.085, 2.0, 0.05, m, s * 0.475, 1.12, 0.02, 0.012), bev(0.03, 2.0, 0.072, m, s * 0.5, 1.12, 0.026, 0.008), bev(0.115, 0.19, 0.07, m, s * 0.48, 0.095, 0.026, 0.006));
    g.add(bev(1.04, 0.085, 0.05, m, 0, 2.07, 0.02, 0.012), bev(1.13, 0.045, 0.1, m, 0, 2.135, 0.035, 0.012), bev(1.08, 0.022, 0.08, m, 0, 2.105, 0.03, 0.006)); return G.bake(g);
  };
  G.lampBody = function (z, H, tube) {
    const g = new THREE.Group(), shell = mat('#6c6a62'), dark = mat('#26241f'); g.position.set(0, H, z);
    g.add(bev(0.72, 0.05, 0.26, shell, 0, -0.025, 0, 0.012)); for (const s of [-1, 1]) { const p = box(0.66, 0.05, 0.006, shell, 0, -0.07, s * 0.118); p.rotation.x = -s * 0.5; g.add(p, bev(0.03, 0.07, 0.24, shell, s * 0.345, -0.065, 0, 0.008)); const t = cyl(0.016, 0.016, 0.61, tube, 0, -0.072, s * 0.048, 14); t.rotation.z = PI / 2; g.add(t); for (const e of [-1, 1]) g.add(cyl(0.0175, 0.0175, 0.03, dark, e * 0.312, -0.072, s * 0.048, 12).rotateZ(PI / 2)); }
    g.add(G.many(new THREE.BoxGeometry(0.004, 0.032, 0.2), shell, Array.from({ length: 13 }, (_, i) => [-0.3 + i * 0.05, -0.105, 0]))); return G.bake(g);
  };

  G.addDetail = function (W, hall, car, L) {
    const { HALL, HW, HH, DOORS, trim } = L, brass = W.brass, dark = mat('#0e0d0c'), chrome = G.metal('#b9bdb6'), zEnd = -HALL - 0.16;
    // skirting board and cornice
    const skirt = [[0, 0], [0.022, 0], [0.022, 0.095], [0.017, 0.108], [0.017, 0.118], [0.008, 0.135], [0, 0.138]], crown = [[0, 0], [0, -0.13], [0.012, -0.13], [0.018, -0.105], [0.04, -0.085], [0.05, -0.05], [0.085, -0.03], [0.095, -0.012], [0.11, -0.01], [0.11, 0]];
    W.crowns = []; for (const s of [-1, 1]) { hall.add(moulding(skirt, HALL, trim, s, s * HW, 0, zEnd)); const c = moulding(crown, HALL, W.crownM, s, s * HW, HH, zEnd); hall.add(c); W.crowns.push(c); }
    // ceiling furniture: vents, sprinklers, smoke alarms
    for (const z of [-3.4, -10.4]) { hall.add(ring(0.52, 0.34, 0.03, 0.01, chrome, 0.72, HH - 0.012, z).rotateX(PI / 2), box(0.46, 0.004, 0.28, dark, 0.72, HH - 0.004, z), G.many(new THREE.BoxGeometry(0.45, 0.004, 0.022), chrome, Array.from({ length: 9 }, (_, i) => [0.72, HH - 0.016, z - 0.125 + i * 0.031, 0.7]))); }
    for (const z of [-2.6, -6.9, -11]) hall.add(cyl(0.022, 0.03, 0.03, chrome, -0.62, HH - 0.015, z, 14), cyl(0.006, 0.006, 0.05, chrome, -0.62, HH - 0.05, z, 8), cyl(0.024, 0.024, 0.003, chrome, -0.62, HH - 0.077, z, 14));
    const al = grp(hall, 0.1, HH, -6.8); al.add(cyl(0.062, 0.07, 0.03, mat('#cfcabb'), 0, -0.015, 0, 22), cyl(0.04, 0.055, 0.015, mat('#cfcabb'), 0, -0.037, 0, 22), ball(0.006, new THREE.MeshBasicMaterial({ color: '#ff2a18' }), 0.03, -0.044, 0));
    // the lift: chrome strips, rail brackets, screws, buttons that stand proud of the panel
    for (const x of [-1, 1]) { for (const z of [0.02, 0.9, 1.78]) car.add(bev(0.02, 2.44, 0.03, chrome, x * 1.098, 1.25, z, 0.006)); car.add(bev(0.03, 0.05, 2.6, chrome, x * 1.095, 0.9, 1.3, 0.01), bev(0.035, 0.12, 2.6, dark, x * 1.09, 0.06, 1.3, 0.01)); for (const z of [0.3, 1.2]) { const b = cyl(0.011, 0.011, 0.07, chrome, x * 1.075, 0.95, z, 10); b.rotation.z = PI / 2; car.add(b, cyl(0.03, 0.03, 0.008, chrome, x * 1.1, 0.95, z, 16).rotateZ(PI / 2)); } }
    const scr = []; for (const x of [-0.8, 0.8, -1.02, 1.02]) for (const y of [0.12, 0.72, 1.86, 2.1]) scr.push([x, y, 0.018]); for (const [x, y] of [[0.81, 0.88], [1.05, 0.88], [0.81, 1.72], [1.05, 1.72]]) scr.push([x, y, 0.036]); for (const x of [-0.26, 0.26]) for (const y of [2.255, 2.465]) scr.push([x, y, 0.042]);
    car.add(G.many(new THREE.SphereGeometry(0.0065, 10, 6), chrome, scr), ring(0.29, 0.88, 0.012, 0.006, chrome, 0.93, 1.3, 0.032), ring(0.59, 0.28, 0.018, 0.012, chrome, 0, 2.36, 0.036));
    const b = []; for (let i = 0; i < 50; i++) b.push([0.93 + ((18 + (i % 5) * 31) / 160 - 0.5) * 0.25, 1.3 + (0.5 - (24 + (i / 5 | 0) * 40) / 512) * 0.8, 0.037]);
    car.add(G.many(new THREE.TorusGeometry(0.0215, 0.0032, 8, 22), chrome, b), G.many(new THREE.TorusGeometry(0.046, 0.0055, 10, 28), chrome, [40, 120].map(x => [0.93 + (x / 160 - 0.5) * 0.25, 1.3 + (0.5 - 464 / 512) * 0.8, 0.038])));
    car.add(G.many(new THREE.BoxGeometry(1.5, 0.006, 0.009), dark, [-0.13, -0.1, -0.07, -0.04].map(z => [0, 0.01, z])), G.many(new THREE.CylinderGeometry(0.004, 0.004, 0.006, 8), dark, Array.from({ length: 45 }, (_, i) => [-0.99 + (i % 9) * 0.02, 1.62 + (i / 9 | 0) * 0.02, 0.017, PI / 2])), ring(0.98, 0.32, 0.03, 0.01, chrome, 0, 2.52, 1.05).rotateX(PI / 2), ring(0.62, 0.62, 0.02, 0.01, chrome, 0, 2.53, 1.95).rotateX(PI / 2));
  };
})();
