// Builds jointed people (and the parts monsters are made of) from simple shapes.
// Figures stand on y=0 and face +z, towards the elevator.
(function () {
  const G = window.G, PI = Math.PI;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const mat = G.mat;
  const mesh = (g, m, x, y, z) => { const a = new THREE.Mesh(g, m); a.position.set(x || 0, y || 0, z || 0); return a; };
  const grp = (p, x, y, z) => { const g = new THREE.Group(); g.position.set(x || 0, y || 0, z || 0); if (p) p.add(g); return g; };
  const add = (p, ...c) => { c.forEach(x => p.add(x)); return c[0]; };
  const box = (w, h, d, m, x, y, z) => mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z);
  const cyl = (a, b, h, m, x, y, z, n) => mesh(new THREE.CylinderGeometry(a, b, h, n || 12), m, x, y, z);
  const ball = (r, m, x, y, z, sx, sy, sz) => { const a = mesh(new THREE.SphereGeometry(r, 14, 10), m, x, y, z); a.scale.set(sx || 1, sy || 1, sz || 1); return a; };
  const cone = (r, h, m, x, y, z, n) => mesh(new THREE.ConeGeometry(r, h, n || 8), m, x, y, z);
  Object.assign(G, { mesh, grp, add, box, cyl, ball, cone });

  function limb(len, r1, r2, m, m2) { // hangs down from its joint
    const g = new THREE.Group(); g.userData.rigid = 1;
    g.add(cyl(r1, r2, len, m, 0, -len / 2, 0, 10), ball(r1, m), ball(r2, m2 || m, 0, -len, 0));
    return g;
  }

  function headGeo(k) {
    const g = new THREE.SphereGeometry(0.12, 30, 24), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i) / 0.12, y = p.getY(i) / 0.12, z = p.getZ(i) / 0.12;
      if (y < 0) { const t = Math.pow(-y, 1.5); x *= 1 - 0.3 * t * (k || 1); z = z * (1 - 0.1 * t) + 0.09 * t; }
      if (z > 0.2) { const e = Math.exp(-Math.pow((y - 0.1) / 0.14, 2)) * Math.exp(-Math.pow((Math.abs(x) - 0.42) / 0.17, 2)); z -= e * 0.07; z += Math.exp(-Math.pow((y + 0.62) / 0.16, 2)) * Math.exp(-(x * x) / 0.08) * 0.05; }
      p.setXYZ(i, x * 0.12 * 0.83, y * 0.12 * 1.14, z * 0.12 * 0.96);
    }
    g.computeVertexNormals(); return g;
  }

  function hand(m, o) {
    o = o || {}; const g = new THREE.Group(), L = o.finger || 0.055, n = o.fingers || 4;
    g.add(ball(0.042, m, 0, -0.035, 0, 0.62, 1.15, 0.95));
    for (let i = 0; i < n; i++) { // three joints to a finger
      const k = (i - (n - 1) / 2), f = grp(g, 0, -0.072, k * 0.021); f.rotation.x = k * -(o.spread || 0.06); f.rotation.z = (o.curl || 0) + 0.04;
      const a = L * 0.45, b = L * 0.32, c = L * 0.27; f.add(ball(0.0108, m), cyl(0.0098, 0.0085, a, m, 0, -a / 2, 0, 8), ball(0.0092, m, 0, -a, 0)); const f2 = grp(f, 0, -a, 0); f2.rotation.x = -0.16; f2.rotation.z = 0.1; f2.add(cyl(0.0085, 0.0075, b, m, 0, -b / 2, 0, 8), ball(0.008, m, 0, -b, 0)); const f3 = grp(f2, 0, -b, 0); f3.rotation.x = -0.12; f3.add(cyl(0.0074, 0.006, c, m, 0, -c / 2, 0, 8), ball(0.0061, m, 0, -c, 0));
      if (o.claw) { const w = cone(0.0085, o.claw, o.clawMat || m, 0, -c - o.claw / 2, 0, 8); w.rotation.x = PI; f3.add(w); } else f3.add(ball(0.0052, G.nail || (G.nail = mat('#c9a596')), 0.0035, -c * 0.8, 0, 0.5, 1.2, 0.9));
    }
    const th = cyl(0.011, 0.008, 0.05, m, 0, -0.045, 0.045, 6); th.rotation.x = -0.7; g.add(th);
    return G.bake(g);
  }
  G.hand = hand;

  // One mesh of many tapered strands. pts: [x,y,z,len,tiltX,tiltZ]
  function strands(pts, m, r) {
    const pos = [], idx = [], nor = [];
    pts.forEach(([x, y, z, len, tx, tz, bulge]) => {
      const b = pos.length / 3, w = (r || 0.012);
      for (let s = 0; s <= 4; s++) {
        const u = s / 4, o = 1 + (bulge || 0) * Math.sin(Math.min(1, u * 2.2) * 1.57), cy = y - len * u, cx = x * o + tz * len * u + Math.sin(u * 5 + x * 70) * 0.012, cz = z * o + tx * len * u + Math.cos(u * 4 + z * 60) * 0.01, q = w * (1 - u * 0.8);
        pos.push(cx - q, cy, cz, cx, cy, cz + q, cx + q, cy, cz); nor.push(-0.7, 0.1, 0.7, 0, 0.1, 1, 0.7, 0.1, 0.7);
        if (s) { const a = b + (s - 1) * 3, d = b + s * 3; idx.push(a, d, a + 1, a + 1, d, d + 1, a + 1, d + 1, a + 2, a + 2, d + 1, d + 2); }
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
    m.side = THREE.DoubleSide; return new THREE.Mesh(g, m);
  }
  G.strands = strands;

  function hair(head, h, seed) {
    if (!h || h.style === 'none') return;
    const m = mat(h.color, { roughness: 0.48 }), S = h.style, r = G.rng(seed || 3);
    const cap = (k, th, tilt, y) => { const c = mesh(new THREE.SphereGeometry(0.12 * k, 22, 12, 0, PI * 2, 0, th), m, 0, y || 0.008, -0.008); c.scale.set(0.87, 1.12, 1); c.rotation.x = tilt; head.add(c); };
    if (S === 'balding') { for (const s of [-1, 1]) head.add(ball(0.045, m, s * 0.085, 0.015, -0.035, 0.5, 1, 1.2)); head.add(ball(0.09, m, 0, 0.0, -0.05, 1, 0.7, 0.75)); return; }
    cap(1.09, PI * 0.5, -0.42, 0.014);
    if (S === 'short') cap(1.12, PI * 0.36, -0.12, 0.012);
    if (S === 'curly') for (let i = 0; i < 46; i++) { const a = r() * PI * 2, e = r() * 1.25, x = Math.cos(a) * Math.sin(e), z = Math.sin(a) * Math.sin(e); if (z > 0.55 && e > 0.8) continue; head.add(ball(0.028 + r() * 0.014, m, x * 0.115, 0.03 + Math.cos(e) * 0.115, z * 0.115 - 0.02)); }
    if (S === 'bun') { head.add(ball(0.052, m, 0, 0.125, -0.075)); cap(1.12, PI * 0.38, -0.3, 0.01); }
    if (S === 'pony') { const t = strands(Array.from({ length: 18 }, () => [(r() - 0.5) * 0.05, 0.075, -0.125 - r() * 0.03, 0.26, -0.2, (r() - 0.5) * 0.2]), m, 0.014); head.add(t); }
    if (S === 'long' || S === 'bob') {
      const L = S === 'bob' ? 0.22 : 0.38, p = [];
      for (let i = 0; i < 64; i++) { const a = 0.95 + (i / 63) * (PI * 2 - 1.9), x = Math.sin(a) * 0.105, z = Math.cos(a) * 0.112; p.push([x * 0.72, 0.095, z * 0.72 - 0.018, L * (0.85 + r() * 0.25), 0, 0, 0.42]); }
      head.add(strands(p, m, 0.014));
    }
  }
  G.hair = hair;

  const HATS = {
    nurse(h) { const m = mat('#e9e6dc'); h.add(box(0.15, 0.06, 0.05, m, 0, 0.142, 0.045), box(0.035, 0.012, 0.004, mat('#a32020'), 0, 0.146, 0.072), box(0.012, 0.035, 0.004, mat('#a32020'), 0, 0.146, 0.072)); },
    chef(h) { const m = mat('#e8e4d8'); h.add(cyl(0.108, 0.104, 0.09, m, 0, 0.13, -0.01, 18)); for (let i = 0; i < 7; i++) h.add(ball(0.06, m, Math.cos(i * 0.9) * 0.065, 0.2, Math.sin(i * 0.9) * 0.065 - 0.01)); },
    cap(h, c) { const m = mat(c); h.add(cyl(0.1, 0.112, 0.065, m, 0, 0.108, -0.008, 18), ball(0.1, m, 0, 0.135, -0.008, 1, 0.3, 1)); const b = cyl(0.085, 0.085, 0.01, mat(G.shade(c, -0.4)), 0, 0.083, 0.085, 18); b.rotation.x = 0.2; h.add(b); },
    guard(h, c) { HATS.cap(h, c); h.add(cyl(0.135, 0.105, 0.035, mat(c), 0, 0.152, -0.008, 18), ball(0.018, mat('#c8a546'), 0, 0.118, 0.1, 1, 1.2, 0.4)); },
    hard(h, c) { const m = mat(c); const d = mesh(new THREE.SphereGeometry(0.13, 20, 10, 0, PI * 2, 0, PI / 2), m, 0, 0.065, -0.005); h.add(d, cyl(0.15, 0.152, 0.012, m, 0, 0.066, 0.012, 22), box(0.03, 0.02, 0.22, m, 0, 0.19, -0.005)); },
    fire(h) { const m = mat('#7f1d17'); h.add(mesh(new THREE.SphereGeometry(0.132, 20, 10, 0, PI * 2, 0, PI / 2), m, 0, 0.062, -0.005), cyl(0.155, 0.17, 0.014, m, 0, 0.062, -0.03, 22), box(0.02, 0.05, 0.2, m, 0, 0.185, -0.01), box(0.07, 0.07, 0.012, mat('#c8a546'), 0, 0.12, 0.122)); },
    scarf(h, c) { const m = mat(c); const d = mesh(new THREE.SphereGeometry(0.135, 20, 14, 0, PI * 2, 0, PI * 0.62), m, 0, 0.006, -0.016); d.rotation.x = -0.62; d.scale.set(0.92, 1.08, 1); h.add(d, ball(0.03, m, 0, -0.142, 0.075, 1.3, 1, 0.8)); },
    beanie(h, c) { const m = mat(c); h.add(mesh(new THREE.SphereGeometry(0.133, 20, 10, 0, PI * 2, 0, PI * 0.48), m, 0, 0.03, -0.01), cyl(0.125, 0.122, 0.035, mat(G.shade(c, 0.15)), 0, 0.052, -0.008, 20)); },
    party(h) { const c = cone(0.06, 0.17, mat('#d6b23c'), 0, 0.2, 0, 16); c.rotation.z = -0.15; h.add(c, ball(0.02, mat('#b32a2a'), 0.013, 0.29, 0)); },
    towel(h, c) { const m = mat(c); h.add(ball(0.13, m, 0, 0.09, -0.02, 1, 0.72, 1), ball(0.075, m, 0.02, 0.17, 0.02, 1, 0.8, 1)); },
    veil(h) { const m = mat('#e9e6df', { transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false }); const c = mesh(new THREE.CylinderGeometry(0.12, 0.33, 0.95, 20, 1, true, 0.9, PI * 2 - 1.8), m, 0, -0.35, -0.03); h.add(c); for (let i = 0; i < 9; i++) h.add(ball(0.015, mat('#efece4'), Math.sin((i - 4) * 0.3) * 0.112, 0.105, Math.cos((i - 4) * 0.3) * 0.1)); },
  };

  // Things people carry. Each returns nothing; it hangs itself on a joint.
  const PROPS = {
    cane(f) { f.j.haR.add(cyl(0.011, 0.011, 0.78, mat('#4a2f1c'), 0, -0.42, 0.03), cyl(0.012, 0.012, 0.12, mat('#4a2f1c'), 0, -0.035, 0.03)); },
    mop(f) { const g = grp(f.j.haR, 0, -0.05, 0.03); g.add(cyl(0.012, 0.012, 1.5, mat('#87683f'), 0, 0.15, 0), ball(0.1, mat('#8d8a7d'), 0, -0.6, 0, 1, 1.1, 1)); g.rotation.x = 1.55; g.rotation.z = 0.12; f.hold.R = [-0.75, -0.9]; },
    briefcase(f) { f.j.haL.add(box(0.09, 0.27, 0.4, mat('#2b1d14'), 0, -0.24, 0.01), box(0.095, 0.02, 0.05, mat('#b79a4a'), 0, -0.13, 0.1)); },
    bag(f, c) { f.j.haR.add(box(0.11, 0.3, 0.32, mat(c || '#7a5b34'), 0, -0.29, 0)); f.j.haR.add(cyl(0.02, 0.02, 0.1, mat('#5d7a35'), 0.02, -0.12, 0.06), ball(0.04, mat('#b3541f'), -0.01, -0.14, -0.06)); },
    bear(f) { const m = mat('#7b5230'), g = grp(f.j.haL, 0.02, -0.12, 0.05); g.add(ball(0.075, m, 0, 0, 0, 1, 1.2, 0.9), ball(0.058, m, 0, 0.13, 0), ball(0.02, m, 0.045, 0.18, 0), ball(0.02, m, -0.045, 0.18, 0), ball(0.026, mat('#c09a6b'), 0, 0.12, 0.045), ball(0.03, m, 0.06, -0.09, 0.03), ball(0.03, m, -0.06, -0.09, 0.03)); },
    balloon(f) { const g = grp(f.j.haR, 0, -0.05, 0.03); f.balloon = g; g.add(cyl(0.002, 0.002, 0.85, mat('#ccc'), 0, 0.42, 0), ball(0.15, mat('#a81c1c', { emissive: '#2a0404' }), 0, 0.98, 0, 1, 1.18, 1)); f.hold.R = [-0.9, -1.0]; },
    parcel(f) { const g = grp(f.j.spine, 0, 0.16, 0.33); g.add(box(0.42, 0.3, 0.3, mat('#a07a4c')), box(0.06, 0.305, 0.305, mat('#c7a878')), box(0.12, 0.08, 0.002, mat('#eee'), 0.12, 0.06, 0.152)); f.hold.L = f.hold.R = [-0.55, -1.0]; },
    violin(f) { const g = grp(f.j.haL, 0, -0.17, 0), m = mat('#191512'); g.add(ball(0.12, m, 0, 0, -0.17, 0.5, 1, 1.4), ball(0.1, m, 0, 0, 0.06, 0.5, 1, 1.2), box(0.08, 0.1, 0.4, m, 0, 0, 0.2)); },
    iv(f) { const g = grp(f.j.haR, 0, -0.05, 0.04), m = mat('#9aa0a0'); g.add(cyl(0.011, 0.011, 1.75, m, 0, 0.15, 0), box(0.2, 0.012, 0.012, m, 0, 1.02, 0), box(0.09, 0.15, 0.025, mat('#c9b98c', { transparent: true, opacity: 0.8 }), 0.08, 0.92, 0), box(0.3, 0.02, 0.03, m, 0, -0.72, 0), box(0.03, 0.02, 0.3, m, 0, -0.72, 0)); g.rotation.x = 0.05; f.hold.R = [-0.75, -0.75]; f.upright = g; },
    torch(f) { const g = grp(f.j.haR, 0, -0.07, 0.03); const c = cyl(0.02, 0.026, 0.2, mat('#1b1b1d'), 0, 0, 0.06); c.rotation.x = PI / 2; g.add(c); const l = mesh(new THREE.CircleGeometry(0.028, 14), new THREE.MeshBasicMaterial({ color: '#fff3c8' }), 0, 0, 0.165); g.add(l); g.rotation.x = 1.5; f.hold.R = [-0.35, -1.1]; },
    phones(f) { const m = mat('#b3302a'); for (const s of [-1, 1]) f.j.head.add(cyl(0.042, 0.042, 0.035, m, s * 0.115, 0, -0.01).rotateZ(PI / 2)); const b = mesh(new THREE.TorusGeometry(0.122, 0.009, 8, 20, PI), m, 0, 0.012, -0.01); b.scale.y = 1.2; f.j.head.add(b); },
    backpack(f, c) { f.j.spine.add(box(0.3, 0.4, 0.16, mat(c || '#2c4a63'), 0, 0.27, -0.2)); for (const s of [-1, 1]) f.j.spine.add(box(0.035, 0.36, 0.02, mat(c || '#2c4a63'), s * 0.115, 0.3, 0.135)); },
    axe(f) { const g = grp(f.j.haR, 0, -0.05, 0.02); g.add(cyl(0.014, 0.014, 0.8, mat('#7c2018'), 0, -0.05, 0), box(0.02, 0.1, 0.2, mat('#8f9496'), 0, -0.4, 0.06)); g.rotation.x = -0.5; },
    bouquet(f) { const g = grp(f.j.haR, 0, -0.06, 0.07); for (let i = 0; i < 9; i++) g.add(ball(0.03, mat(i % 3 ? '#8c1f2b' : '#d9cdbb'), Math.cos(i) * 0.05 * (i % 3), 0.09 + (i % 2) * 0.03, Math.sin(i * 2) * 0.05)); g.add(cone(0.05, 0.16, mat('#2f4a2a'), 0, 0, 0).rotateX(PI)); g.rotation.x = 1.7; f.hold.R = [-0.55, -1.2]; f.hold.L = [-0.4, -0.9]; },
    book(f) { f.j.haL.add(box(0.05, 0.2, 0.15, mat('#1a1012'), 0, -0.1, 0.04), box(0.052, 0.09, 0.012, mat('#b49a55'), 0, -0.1, 0.04)); f.hold.L = [-0.4, -1.35]; },
    wrench(f) { f.j.haR.add(box(0.02, 0.3, 0.03, mat('#8f9496'), 0, -0.17, 0.02), box(0.022, 0.06, 0.08, mat('#8f9496'), 0, -0.33, 0.02)); },
    chair(f) {
      const g = grp(f.root), m = mat('#24262a'), s = mat('#868b8f'); f.wheels = [];
      g.add(box(0.46, 0.05, 0.44, m, 0, 0.47, 0.02), box(0.46, 0.45, 0.04, m, 0, 0.72, -0.22));
      for (const x of [-1, 1]) { const w = grp(g, x * 0.29, 0.3, -0.06); w.add(mesh(new THREE.TorusGeometry(0.29, 0.016, 8, 24), m).rotateY(PI / 2)); for (let i = 0; i < 4; i++) w.add(box(0.008, 0.56, 0.008, s).rotateX(i * PI / 4)); f.wheels.push(w); g.add(box(0.03, 0.03, 0.4, s, x * 0.25, 0.66, 0.02), cyl(0.06, 0.06, 0.03, m, x * 0.2, 0.06, 0.38).rotateZ(PI / 2), box(0.14, 0.015, 0.14, s, x * 0.11, 0.12, 0.48)); }
    },
  };

  // Welds only the meshes that hang directly on a joint; moving parts stay free.
  function weld(jt) { const g = new THREE.Group(), take = jt.children.filter(o => (o.isMesh && !o.isInstancedMesh && !o.userData.free) || (o.userData.rigid)); if (take.length < 2) return; take.forEach(o => g.add(o)); G.bake(g); jt.add(g); }

  // --- The person builder -------------------------------------------------------
  G.person = function (s) {
    const d = Object.assign({ leg: 0.88, torso: 0.5, neck: 0.03, arm: 0.54, w: 1, belly: 0, head: 1.14, limb: 1, scale: 1 }, s.dims);
    const f = { spec: s, root: new THREE.Group(), j: {}, hold: {}, mutate: {}, extra: [] }, j = f.j;
    const body = grp(f.root); f.body = body; body.scale.setScalar(d.scale);
    const face = Object.assign({ skin: '#c99b7d', age: 0.2 }, s.face);
    if (s.hair && s.hair.style !== 'none' && s.hair.style !== 'balding' && !face.hairline) face.hairline = s.hair.color;
    const skinTex = s.skinTex ? G.skinMat({ map: G.tex(s.skinTex) }) : G.skinMat({ color: face.skin });
    const topC = s.top.color, top = Object.assign({ skin: face.skin }, s.top);
    const topM = G.cloth(topC), legM = s.legs.bare ? skinTex : G.cloth(s.legs.color), shoeM = mat(s.shoes || '#171310', { roughness: 0.38 });
    const sleeveM = top.sleeves === 'none' ? skinTex : topM, foreM = top.sleeves ? skinTex : topM;

    j.hips = grp(body, 0, d.leg, 0);
    j.hips.add(ball(0.155, s.legs.type === 'pants' ? legM : topM, 0, 0.0, 0, 1.02 * d.w, 0.72, 0.78 + d.belly * 0.5));
    // torso
    const fem = s.female ? 1 : 0, W = d.w, tl = d.torso;
    const prof = [[0.001, -0.06], [0.145, -0.05], [0.158 - fem * 0.0, 0.0], [0.142 - fem * 0.018, 0.14], [0.155 - fem * 0.012, 0.27], [0.174 - fem * 0.022, 0.37], [0.176 - fem * 0.022, 0.42], [0.142 - fem * 0.01, 0.466], [0.062, 0.503], [0.001, 0.51]].map(([x, y]) => new THREE.Vector2(x * W * (1 + d.belly * Math.exp(-Math.pow((y - 0.12) / 0.16, 2))), y * tl / 0.5));
    const tg = new THREE.LatheGeometry(prof, 26); tg.rotateY(PI); tg.scale(1.08, 1, 0.66 + d.belly * 0.32);
    const tp = tg.attributes.position; for (let i = 0; i < tp.count; i++) { const y = tp.getY(i), z = tp.getZ(i); if (fem && z > 0) tp.setZ(i, z + Math.exp(-Math.pow((y - 0.31) / 0.07, 2)) * 0.035 * Math.min(1, z / 0.05)); if (s.pregnant && z > 0) tp.setZ(i, z + Math.exp(-Math.pow((y - 0.14) / 0.12, 2)) * 0.16 * Math.min(1, z / 0.07)); }
    tg.computeVertexNormals();
    j.spine = grp(j.hips, 0, 0.04, 0);
    j.spine.add(mesh(tg, s.torsoMat || G.cloth('#ffffff', { map: G.tex(G.paintTorso(top)), normalMap: G.weave(16, 9) })));
    if (['shirt', 'suit', 'guard', 'courier', 'jacket'].includes(top.style)) for (const x of [-1, 1]) { const c = box(0.075, 0.05, 0.008, top.style === 'suit' ? mat('#d8d4c9') : topM, x * 0.038, tl * 0.965, 0.062); c.rotation.set(-0.35, x * 0.55, x * -0.42); j.spine.add(c); }
    if (s.legs.type === 'pants' && !s.torsoMat && !d.belly) { const w = mesh(new THREE.TorusGeometry(0.146 * d.w, 0.013, 8, 32), mat('#1a120c'), 0, 0.03, 0); w.rotation.x = PI / 2; w.scale.set(1.07, 0.7, 1.4); j.hips.add(w, G.bev(0.045, 0.035, 0.01, mat('#a5884a'), 0, 0.03, 0.115)); }
    // head
    j.neck = grp(j.spine, 0, tl * 0.985, 0);
    f.neckMesh = cyl(0.05, 0.062, d.neck + 0.08, skinTex, 0, d.neck / 2 - 0.01, -0.005); j.neck.add(f.neckMesh);
    j.head = grp(j.neck, 0, d.neck + 0.115, 0.012); j.head.scale.setScalar(d.head);
    f.face = face; f.faceCanvas = G.canvas(1024, 512, c => G.paintFace(c, face)); f.faceTex = G.tex(f.faceCanvas);
    f.repaint = m => { if (f.wet && m && (m.slip || m.eyes || m.grin)) f.wet.forEach(e => { e.visible = false; }); G.paintFace(f.faceCanvas.getContext('2d'), face, m); f.faceTex.needsUpdate = true; };
    f.headMat = G.skinMat({ map: f.faceTex, normalMap: G.pores(5, 3), normalScale: new THREE.Vector2(0.45, 0.45) });
    f.headMesh = mesh(headGeo(s.jaw), f.headMat); j.head.add(f.headMesh);
    if (!face.blank && !s.noNose) { const nm = mat(face.clown ? '#a81c1c' : G.shade(face.skin, -0.06)); if (face.clown) j.head.add(ball(0.027, nm, 0, -0.02, 0.128)); else { const n = cone(0.018, 0.055, nm, 0, -0.008, 0.115, 10); n.rotation.x = -0.22; j.head.add(n, ball(0.0155, nm, 0, -0.031, 0.121, 1.15, 0.8, 0.9)); } f.nose = j.head.children.slice(1); }
    // a wet film over each eye, so it catches the lamps
    if (!face.blank && !face.noEyes) { const wet = mat('#0b0b0b', { transparent: true, opacity: 0.22, roughness: 0.03, envMapIntensity: 2, depthWrite: false }); f.wet = [-1, 1].filter(x => !(face.bandage && x < 0)).map(x => { const e = ball(0.0125, wet, x * 0.0355, 0.0085, 0.0905, 1.25, 0.62, 1); j.head.add(e); return e; }); }
    if (!s.noEars) for (const x of [-1, 1]) { const e = grp(j.head, x * 0.103, -0.004, -0.012); e.rotation.y = -x * 0.35; e.add(ball(0.024, skinTex, 0, 0, 0, 0.3, 1.2, 0.8), mesh(new THREE.TorusGeometry(0.019, 0.0055, 8, 18), skinTex, x * 0.004, 0.004, 0).rotateY(PI / 2), ball(0.0105, skinTex, x * 0.002, -0.026, 0.004, 0.6, 1, 0.9), ball(0.008, mat(G.shade(face.skin, -0.6)), x * 0.005, 0, 0.005, 0.4, 1.2, 1)); }
    f.hairStart = j.head.children.length; hair(j.head, s.hair, s.seed);
    if (s.hat) HATS[s.hat](j.head, s.hatColor || '#22304a');
    if (s.glasses) { const m = mat('#17130f'); for (const x of [-1, 1]) j.head.add(mesh(new THREE.TorusGeometry(0.025, 0.0035, 6, 18), m, x * 0.037, 0.012, 0.114), mesh(new THREE.CircleGeometry(0.024, 14), new THREE.MeshBasicMaterial({ color: '#cfe0dd', transparent: true, opacity: 0.16, depthWrite: false }), x * 0.037, 0.012, 0.115)); j.head.add(box(0.02, 0.004, 0.004, m, 0, 0.014, 0.116)); }
    if (s.beard) { const b = strands(Array.from({ length: 44 }, (_, i) => { const a = (i / 43 - 0.5) * 2.7; return [Math.sin(a) * 0.082, -0.052 - Math.cos(a) * 0.012, Math.cos(a) * 0.1 + 0.004, s.beardLen || 0.09, -0.05, -Math.sin(a) * 0.25]; }), mat(s.beard), 0.013); j.head.add(b); }
    if (s.mask) { const m = mat(s.mask); const k = mesh(new THREE.SphereGeometry(0.118, 18, 10, 0.25, PI - 0.5, PI * 0.5, PI * 0.3), m, 0, -0.004, 0.006); k.scale.set(0.9, 1.12, 1.05); j.head.add(k); }
    // arms and legs
    const L0 = s.legs;
    const al = d.arm / 2, ll = (d.leg - 0.07) / 2, q = d.limb;
    [['L', 1], ['R', -1]].forEach(([n, x]) => {
      const sh = j['sh' + n] = grp(j.spine, x * (0.163 * W - fem * 0.016), tl * 0.85, 0); sh.add(limb(al, 0.05 * q, 0.041 * q, sleeveM, foreM)); sh.rotation.z = x * 0.12;
      const el = j['el' + n] = grp(sh, 0, -al, 0); el.add(limb(al * 0.92, 0.041 * q, 0.028 * q, foreM, skinTex));
      const ha = j['ha' + n] = grp(el, 0, -al * 0.92, 0); ha.add(hand(s.gloves ? mat(s.gloves) : skinTex, s.hand));
      const th = j['th' + n] = grp(j.hips, x * 0.082 * W, -0.02, 0); th.add(limb(ll, 0.077 * q, 0.055 * q, legM));
      const kn = j['kn' + n] = grp(th, 0, -ll, 0); kn.add(limb(ll, 0.054 * q, 0.037 * q, legM));
      const ft = grp(kn, 0, -ll, 0); if (s.barefoot) { ft.add(ball(0.045, skinTex, 0, -0.022, 0.045, 0.8, 0.62, 1.8)); for (let i = 0; i < 5; i++) ft.add(ball(0.0125 - i * 0.0012, skinTex, x * (-0.024 + i * 0.0125), -0.036, 0.128 - i * i * 0.0022, 1, 0.8, 1.4)); }
      else { const sole = mat('#0f0d0b'); ft.add(ball(0.05, shoeM, 0, -0.018, 0.05, 0.84, 0.66, 1.88), cyl(0.045, 0.05, 0.05, shoeM, 0, 0.012, 0, 14), box(0.074, 0.014, 0.13, sole, 0, -0.049, 0.07), cyl(0.037, 0.037, 0.014, sole, 0, -0.049, 0.132, 16), box(0.07, 0.026, 0.055, sole, 0, -0.043, -0.012)); for (let i = 0; i < 3; i++) ft.add(box(0.036, 0.004, 0.006, sole, 0, 0.012 - i * 0.009, 0.055 + i * 0.02)); }
      if (L0.type === 'pants' && !s.legs.bare) kn.add(mesh(new THREE.TorusGeometry(0.04 * q, 0.006, 6, 18), legM, 0, -ll + 0.035, 0).rotateX(PI / 2)); if (!top.sleeves && !s.torsoMat) el.add(mesh(new THREE.TorusGeometry(0.031 * q, 0.0055, 6, 18), topM, 0, -al * 0.86, 0).rotateX(PI / 2)); j['ft' + n] = ft;
    });
    const L = s.legs;
    if (L.type === 'skirt' || L.type === 'gown') {
      const len = L.len || (L.type === 'gown' ? d.leg - 0.08 : 0.42), sk = mesh(new THREE.CylinderGeometry(0.15 * W, L.flare || 0.25, len, 24, 3, true), L.tex ? topM : G.cloth(L.color, { normalMap: G.weave(14, 9) }), 0, -len / 2 + 0.03, 0);
      sk.material.side = THREE.DoubleSide; sk.scale.z = 0.86; sk.userData.free = 1; j.hips.add(sk); f.skirt = sk;
    }
    if (s.apron) j.spine.add(mesh(new THREE.CylinderGeometry(0.172, 0.2, 0.75, 16, 1, true, -0.85, 1.7), mat(s.apron, { side: THREE.DoubleSide }), 0, -0.05, 0.015));
    (s.props || []).forEach(p => Array.isArray(p) ? PROPS[p[0]](f, p[1]) : PROPS[p](f));
    f.focus = j.head;
    f.shadow = G.blobShadow(0.42 * d.w); f.root.add(f.shadow);
    f.tick = (t, dt, st) => G.walk(f, st);
    for (const n of ['L', 'R']) { G.bake(j['ft' + n]); weld(j['sh' + n]); weld(j['el' + n]); weld(j['th' + n]); weld(j['kn' + n]); }
    weld(j.hips); weld(j.spine);
    return f;
  };

  // --- Animation --------------------------------------------------------------
  // st: {phase, amp (0 idle..1 walk..1.6 run), t, dt, dist (metres from the door), reveal}
  G.walk = function (f, st) {
    const j = f.j, s = f.spec, p = st.phase, A = st.amp, g = s.gait || {}, t = st.t, run = Math.max(0, A - 1);
    const breathe = Math.sin(t * 2.2) * 0.012;
    if (s.gait && s.gait.wheel) {
      for (const n of ['L', 'R']) { j['th' + n].rotation.x = -1.45; j['kn' + n].rotation.x = 1.35; j['sh' + n].rotation.x = -0.15 + Math.sin(p) * 0.5 * A; j['el' + n].rotation.x = -0.9 + Math.sin(p + 1) * 0.35 * A; }
      j.hips.position.y = 0.56; f.wheels.forEach(w => { w.rotation.x += st.dt * st.speed / 0.29; }); j.spine.rotation.x = 0.06 + Math.sin(p) * 0.06 * A; j.head.rotation.x = -0.05; return;
    }
    const leg = (g.stride || 0.52) * A, stiff = st.stiff || 0;
    for (const [n, o] of [['L', 0], ['R', PI]]) {
      const q = Math.sin(p + o), limp = g.limp && n === 'L' ? 0.45 : 1;
      j['th' + n].rotation.x = -q * leg * limp - run * 0.15;
      j['kn' + n].rotation.x = Math.max(0, Math.cos(p + o) * 0.85) * A * limp + 0.06 + run * 0.35;
      j['ft' + n].rotation.x = -q * 0.18 * A;
      const h = f.hold[n], sw = q * 0.5 * A * (1 - stiff);
      j['sh' + n].rotation.x = h ? h[0] + sw * 0.08 : sw + (g.arms || 0);
      j['el' + n].rotation.x = h ? h[1] : -0.18 * (1 - stiff) - run * 1.5 - Math.max(0, -q) * 0.3 * A * (1 - stiff);
    }
    j.hips.position.y = (s.dims && s.dims.leg || 0.88) - Math.abs(Math.sin(p)) * -0.022 * A - 0.018 * A + (g.limp ? Math.sin(p) * 0.025 * A : 0);
    j.hips.rotation.z = Math.sin(p) * 0.035 * A + (g.limp ? Math.sin(p) * 0.05 : 0);
    j.spine.rotation.x = (g.stoop || 0) + run * 0.32 + breathe;
    j.spine.rotation.y = Math.sin(p) * 0.09 * A * (1 - stiff);
    j.neck.rotation.x = -(g.stoop || 0) * 0.75 - run * 0.2;
    j.head.rotation.y = g.look ? Math.sin(t * 1.7) * g.look : 0;
    j.head.rotation.z = Math.sin(p * 0.5) * 0.02 + (g.tilt || 0);
    if (g.shiver) { j.spine.rotation.z = Math.sin(t * 38) * 0.008; j.head.rotation.z += Math.sin(t * 43) * 0.012; }
    if (f.skirt) { f.skirt.rotation.x = Math.sin(p * 2) * 0.03 * A - 0.03; f.skirt.scale.x = 1 + Math.abs(Math.sin(p)) * 0.05 * A; }
    if (f.balloon) { f.balloon.rotation.x = 1.9; f.balloon.rotation.z = Math.sin(t * 1.3) * 0.1; }
    if (f.upright) f.upright.rotation.x = 1.5;
  };

  G.castShadows = f => { f.root.traverse(o => { if (o.isMesh && o !== f.shadow && !o.material.transparent && o.material.colorWrite) { o.castShadow = o.receiveShadow = true; } }); if (f.shadow) { f.shadow.castShadow = false; f.shadow.material.opacity = G.shadowK || 1; } };

  let shadowTex;
  G.blobShadow = function (r) {
    if (!shadowTex) shadowTex = new THREE.CanvasTexture(G.canvas(64, 64, c => { const g = c.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(0,0,0,.85)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64); }));
    const m = mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }), 0, 0.022, 0);
    m.rotation.x = -PI / 2; m.renderOrder = 1; return m;
  };

  // --- Monster parts ----------------------------------------------------------
  // A mouth that opens: maw.open(k) with k 0..1
  G.maw = function (w, h, o) {
    o = o || {}; const g = new THREE.Group(), inner = grp(g), n = o.teeth || 14;
    inner.add(ball(1, new THREE.MeshBasicMaterial({ color: '#070102' }), 0, 0, 0, w, h, 0.03));
    const gum = mesh(new THREE.TorusGeometry(1, 0.1, 8, 28), mat('#5d1613', { emissive: '#1c0403' })); gum.scale.set(w, h, Math.min(w, h) * 0.6); inner.add(gum);
    const tm = mat('#d6c99c', { emissive: '#2b2616' });
    for (let i = 0; i < n; i++) { const a = i / n * PI * 2 + 0.1, L = (o.len || 0.05) * (0.6 + ((i * 7) % 5) / 6), c = cone(L * 0.24, L, tm, Math.cos(a) * (w - L * 0.35), Math.sin(a) * (h - L * 0.35), 0.02, 6); c.rotation.z = a + PI / 2; c.rotation.x = 0.15; inner.add(c); }
    if (o.tongue) { const t = ball(1, mat('#7a2526'), 0, -h * 0.55, 0.03, w * 0.45, h * 0.4, 0.05); inner.add(t); }
    g.open = k => { inner.scale.set(0.35 + 0.65 * Math.min(1, k * 1.6), Math.max(0.02, k), 1); g.visible = k > 0.03; };
    g.open(o.at == null ? 1 : o.at); return g;
  };

  G.eyeball = function (r, iris) {
    const g = new THREE.Group();
    g.add(ball(r, mat('#d9cfbd', { emissive: '#2b2722' })), ball(r * 0.55, mat(iris || '#7a1410', { emissive: '#200' }), 0, 0, r * 0.6, 1, 1, 0.8), ball(r * 0.28, new THREE.MeshBasicMaterial({ color: '#000' }), 0, 0, r * 0.93));
    return g;
  };

  // Cuts every mesh of a head down the middle so the halves can fall open.
  G.splitHead = function (f) {
    const h = f.j.head, halves = [grp(h, 0, -0.1, 0), grp(h, 0, -0.1, 0)];
    h.children.slice().filter(c => !halves.includes(c)).forEach(o => {
      o.updateMatrix();
      halves.forEach((half, k) => {
        if (!o.isMesh) return;
        const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); g.applyMatrix4(o.matrix);
        const out = {}; for (const a of ['position', 'normal', 'uv']) out[a] = [];
        const P = g.attributes.position;
        for (let i = 0; i < P.count; i += 3) { const cx = P.getX(i) + P.getX(i + 1) + P.getX(i + 2); if ((cx >= 0) === (k === 0)) for (const a in out) { const at = g.attributes[a]; if (at) for (let v = i; v < i + 3; v++) for (let c = 0; c < at.itemSize; c++) out[a].push(at.array[v * at.itemSize + c]); } }
        if (!out.position.length) return;
        const ng = new THREE.BufferGeometry(); for (const a in out) if (out[a].length) ng.setAttribute(a, new THREE.Float32BufferAttribute(out[a], a === 'uv' ? 2 : 3));
        const m = o.material.clone(); m.side = THREE.DoubleSide; half.add(mesh(ng, m, 0, 0.1, 0));
      });
      h.remove(o);
    });
    halves.forEach((half, k) => {
      const x = k ? -1 : 1, m = mat('#5a1210', { emissive: '#1a0302', side: THREE.DoubleSide });
      const flesh = mesh(new THREE.CircleGeometry(0.115, 20), m, x * 0.002, 0.1, 0); flesh.rotation.y = -x * PI / 2; flesh.scale.y = 1.12; half.add(flesh);
      const tm = mat('#d6c99c', { emissive: '#2b2616' });
      for (let i = 0; i < 9; i++) { const c = cone(0.009, 0.06, tm, -x * 0.018, 0.02 + i * 0.02, 0.1 - Math.pow((i - 4) / 4, 2) * 0.03, 6); c.rotation.z = x * PI / 2; half.add(c); }
    });
    return halves;
  };

  G.disposeFigure = function (f) {
    f.root.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { const m = o.material; if (m.map && m.map !== shadowTex) m.map.dispose(); m.dispose(); } });
    if (f.root.parent) f.root.parent.remove(f.root);
  };
  G.V = V;
})();
