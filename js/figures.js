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

  const HATS = {
    nurse(h) { const m = mat('#e9e6dc'); h.add(box(0.15, 0.06, 0.05, m, 0, 0.142, 0.045), box(0.035, 0.012, 0.004, mat('#a32020'), 0, 0.146, 0.072), box(0.012, 0.035, 0.004, mat('#a32020'), 0, 0.146, 0.072)); },
    chef(h) { const m = mat('#e8e4d8'); h.add(cyl(0.108, 0.104, 0.09, m, 0, 0.13, -0.01, 18)); for (let i = 0; i < 7; i++) h.add(ball(0.06, m, Math.cos(i * 0.9) * 0.065, 0.2, Math.sin(i * 0.9) * 0.065 - 0.01)); },
    cap(h, c) { const m = mat(c); h.add(cyl(0.1, 0.112, 0.065, m, 0, 0.108, -0.008, 18), ball(0.1, m, 0, 0.135, -0.008, 1, 0.3, 1)); const b = cyl(0.085, 0.085, 0.01, mat(G.shade(c, -0.4)), 0, 0.083, 0.085, 18); b.rotation.x = 0.2; h.add(b); },
    guard(h, c) { HATS.cap(h, c); h.add(cyl(0.135, 0.105, 0.035, mat(c), 0, 0.152, -0.008, 18), ball(0.018, mat('#c8a546'), 0, 0.118, 0.1, 1, 1.2, 0.4)); },
    hard(h, c) { const m = mat(c); const d = mesh(new THREE.SphereGeometry(0.13, 20, 10, 0, PI * 2, 0, PI / 2), m, 0, 0.065, -0.005); h.add(d, cyl(0.15, 0.152, 0.012, m, 0, 0.066, 0.012, 22), box(0.03, 0.02, 0.22, m, 0, 0.19, -0.005)); },
    fire(h) { const m = mat('#7f1d17'); h.add(mesh(new THREE.SphereGeometry(0.132, 20, 10, 0, PI * 2, 0, PI / 2), m, 0, 0.062, -0.005), cyl(0.155, 0.17, 0.014, m, 0, 0.062, -0.03, 22), box(0.02, 0.05, 0.2, m, 0, 0.185, -0.01), box(0.07, 0.07, 0.012, mat('#c8a546'), 0, 0.12, 0.122)); },
    scarf(h, c) { const m = mat(c); const d = mesh(new THREE.SphereGeometry(0.135, 20, 14, 0, PI * 2, 0, PI * 0.62), m, 0, 0.006, -0.016); d.rotation.x = -0.62; d.scale.set(0.74, 0.96, 0.98); h.add(d, ball(0.022, m, 0, -0.128, 0.078, 1.3, 1, 0.8)); },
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
    const d = Object.assign({ leg: 0.88, torso: 0.5, neck: 0.03, arm: 0.54, w: 1, belly: 0, head: G.HEAD, limb: 1, scale: 1 }, s.dims);
    const f = { spec: s, root: new THREE.Group(), j: {}, hold: {}, mutate: {}, extra: [] }, j = f.j;
    const body = grp(f.root); f.body = body; body.scale.setScalar(d.scale);
    const face = Object.assign({ skin: '#c99b7d', age: 0.2 }, s.face);
    if (s.hair && s.hair.style !== 'none' && s.hair.style !== 'balding' && !face.hairline) face.hairline = s.hair.color;
    const skinTex = s.skinTex ? G.skinMat({ map: G.tex(s.skinTex) }) : G.skinMat({ color: face.skin });
    const topC = s.top.color, top = Object.assign({ skin: face.skin }, s.top);
    const grown = !s.torsoMat && !s.jointed, kind = G.clothKind(s.top.style); // jointed dolls keep their separate parts
    const topM = grown ? G.garment(topC, kind) : G.cloth(topC), legM = s.legs.bare ? skinTex : grown ? G.garment(s.legs.color, kind === 'wool' ? 'wool' : 'canvas') : G.cloth(s.legs.color), shoeM = mat(s.shoes || '#171310', { roughness: 0.38 });
    const sleeveM = top.sleeves === 'none' ? skinTex : topM, foreM = top.sleeves ? skinTex : topM;

    j.hips = grp(body, 0, d.leg, 0);
    if (!grown) j.hips.add(ball(0.155, s.legs.type === 'pants' ? legM : topM, 0, 0.0, 0, 1.02 * d.w, 0.72, 0.78 + d.belly * 0.5));
    // torso
    const fem = s.female ? 1 : 0, W = d.w, tl = d.torso;
    const prof = [[0.001, -0.06], [0.145, -0.05], [0.158 - fem * 0.0, 0.0], [0.142 - fem * 0.018, 0.14], [0.155 - fem * 0.012, 0.27], [0.174 - fem * 0.022, 0.37], [0.176 - fem * 0.022, 0.42], [0.142 - fem * 0.01, 0.466], [0.062, 0.503], [0.001, 0.51]].map(([x, y]) => new THREE.Vector2(x * W * (1 + d.belly * Math.exp(-Math.pow((y - 0.12) / 0.16, 2))), y * tl / 0.5));
    const tg = new THREE.LatheGeometry(prof, 26); tg.rotateY(PI); tg.scale(1.08, 1, 0.66 + d.belly * 0.32);
    const tp = tg.attributes.position; for (let i = 0; i < tp.count; i++) { const y = tp.getY(i), z = tp.getZ(i); if (fem && z > 0) tp.setZ(i, z + Math.exp(-Math.pow((y - 0.31) / 0.07, 2)) * 0.035 * Math.min(1, z / 0.05)); if (s.pregnant && z > 0) tp.setZ(i, z + Math.exp(-Math.pow((y - 0.14) / 0.12, 2)) * 0.16 * Math.min(1, z / 0.07)); }
    tg.computeVertexNormals();
    j.spine = grp(j.hips, 0, 0.04, 0);
    if (!grown) j.spine.add(mesh(tg, s.torsoMat || G.cloth('#ffffff', { map: G.tex(G.paintTorso(top)), normalMap: G.weave(16, 9) })));
    if (['shirt', 'suit', 'guard', 'courier', 'jacket'].includes(top.style)) for (const x of [-1, 1]) { const c = box(0.075, 0.05, 0.008, top.style === 'suit' ? mat('#d8d4c9') : topM, x * 0.038, tl * 0.965, 0.062); c.rotation.set(-0.35, x * 0.55, x * -0.42); j.spine.add(c); }
    if (s.legs.type === 'pants' && !grown && !s.torsoMat && !d.belly) { const w = mesh(new THREE.TorusGeometry(0.146 * d.w, 0.013, 8, 32), mat('#1a120c'), 0, 0.03, 0); w.rotation.x = PI / 2; w.scale.set(1.07, 0.7, 1.4); j.hips.add(w, G.bev(0.045, 0.035, 0.01, mat('#a5884a'), 0, 0.03, 0.115)); }
    // head
    j.neck = grp(j.spine, 0, tl * 0.985, 0);
    f.neckMesh = cyl(0.05, 0.062, d.neck + 0.08, skinTex, 0, d.neck / 2 - 0.01, -0.005); j.neck.add(f.neckMesh);
    f.headY = d.neck + 0.1 * Math.min(1, 0.4 + d.head * 0.6); j.head = grp(j.neck, 0, f.headY, 0.012); j.head.scale.setScalar(d.head);
    f.face = face; if (s.hair && !/none|balding/.test(s.hair.style)) face.hairline = G.shade(s.hair.color, -0.25); f.faceCanvas = G.canvas(G.faceSize || 2048, (G.faceSize || 2048) / 2, c => G.paintFace(c, face)); f.faceTex = G.tex(f.faceCanvas); f.faceTex.anisotropy = 8;
    const maps = G.faceMaps(face.photo ? -1 : face.age || 0), hs = { face, jaw: s.jaw, female: s.female, small: s.small && s.dims && s.dims.scale < 0.8, noNose: s.noNose, hair: s.hair };
    f.headMat = G.skinMat({ map: f.faceTex, normalMap: maps.n, roughnessMap: maps.r, roughness: 1, normalScale: new THREE.Vector2(0.8, 0.8) }, { tile: 15, aspect: 0.56, pore: 0.3, bump: face.photo ? 0.75 : 0.25 }); if (face.photo && !G.PHOTO[face.photo].im) G.whenPhotos(() => { f.looks = {}; f.repaint(f.lastMask); });
    const hg = G.headGeometry(hs); f.headMesh = mesh(hg, f.headMat); j.head.add(f.headMesh);
    // eyes, brows, lashes: rebuilt whenever the face itself changes shape
    const features = S => { (f.parts || []).forEach(p => { if (p.parent) p.parent.remove(p); if (!p.geometry.userData.shared) p.geometry.dispose(); p.material.dispose(); }); f.eyes = G.makeEyes(S, face); const h = G.faceHair(S, hs); f.brows = h.brows; f.lashes = h.lashes; f.lashY = 0.008; f.parts = f.eyes.flatMap(e => [e.ball, e.film]).concat(Object.values(h)); f.parts.forEach(p => { p.userData.noShadow = 1; p.layers.mask = f.headMesh.layers.mask; j.head.add(p); }); };
    features(hg.userData.S); f.nose = [];
    const shapeKey = m => JSON.stringify([m.slip || 0, face.eyeH, face.eyeW, face.pupil, face.iris, face.worry]); f.shapes = {}; f.shape = null;
    f.repaint = m => { m = m || {}; f.lastMask = m; wear(m); if (!f.headMesh.parent) return; const key = shapeKey(m); if (key === f.shape) return; const first = f.shape == null && !m.slip; if (first) f.shapes[key0] = keepShape(); f.shape = key; if (first && !m.grin) return;
      // every shape a face can take is grown once and kept, so a change of face costs nothing later
      let q = f.shapes[key]; f.parts.forEach(p => { if (p.parent) p.parent.remove(p); }); if (q) { f.headMesh.geometry = q.g; Object.assign(f, q.f); f.parts.forEach(p => { p.layers.mask = f.headMesh.layers.mask; j.head.add(p); }); } else { const g = G.headGeometry(hs, m.slip || 0.0001); f.headMesh.geometry = g; f.parts = null; features(g.userData.S); f.shapes[key] = keepShape(); } f.headMesh.updateMorphTargets(); };
    // The same for its paint. While f.rehearsing, every new look gets a picture of its own; later they are only swapped.
    const lookKey = m => { const q = {}; for (const k in m) if (m[k]) q[k] = m[k]; return JSON.stringify([q, face]); }; f.looks = {}; f.looks[lookKey({})] = f.faceTex;
    const wear = m => { const k = lookKey(m), T = f.looks[k]; if (T) { f.headMat.map = T; return; } if (f.rehearsing) { const x = f.looks[k] = G.tex(G.canvas(f.faceCanvas.width, f.faceCanvas.height, c => G.paintFace(c, face, m))); x.anisotropy = 8; f.headMat.map = x; return; } G.paintFace(f.faceCanvas.getContext('2d'), face, m); f.faceTex.needsUpdate = true; f.headMat.map = f.faceTex; f.looks = {}; };
    const key0 = shapeKey({}), keepShape = () => ({ g: f.headMesh.geometry, f: { eyes: f.eyes, brows: f.brows, lashes: f.lashes, lashY: f.lashY, parts: f.parts } });
    if (face.clown) { const n = ball(0.0225, mat('#a81c1c', { roughness: 0.3 }), 0, -0.036, 0.128); j.head.add(n); f.nose.push(n); }
    if (!s.noEars) for (const x of [-1, 1]) { const e = mesh(G.ear(x > 0 ? 'L' : 'R'), G.skinMat({ color: face.skin, vertexColors: true }, { sss: 1.6, tile: 4 }), x * 0.079, -0.007, -0.006); e.rotation.set(-0.12, -x * 0.32, -x * 0.08); e.scale.setScalar(0.96); j.head.add(e); }
    f.hair = G.hair(j.head, s.hair, s.seed, s.hat && s.hat !== 'veil' && s.hat !== 'nurse' && s.hat !== 'party');
    const bareHead = j.head.children.length; if (s.hat) HATS[s.hat](j.head, s.hatColor || '#22304a');
    if (s.glasses) { const m = mat('#17130f', { roughness: 0.3 }), z0 = 0.004; for (const x of [-1, 1]) j.head.add(mesh(new THREE.TorusGeometry(0.0235, 0.0014, 8, 32), m, x * 0.0335, 0.004, 0.118), mesh(new THREE.CircleGeometry(0.023, 24), new THREE.MeshBasicMaterial({ color: '#cfe0dd', transparent: true, opacity: 0.045, depthWrite: false }), x * 0.0335, 0.004, 0.118)); j.head.add(box(0.021, 0.0025, 0.0025, m, 0, 0.007, 0.119)); for (const x of [-1, 1]) { const t = box(0.0022, 0.003, 0.125, m, x * 0.0705, 0.008, 0.055); t.rotation.y = x * 0.2; j.head.add(t); } }
    if (s.beard) { const b = strands(Array.from({ length: 44 }, (_, i) => { const a = (i / 43 - 0.5) * 2.7; return [Math.sin(a) * 0.082, -0.052 - Math.cos(a) * 0.012, Math.cos(a) * 0.1 + 0.004, s.beardLen || 0.09, -0.05, -Math.sin(a) * 0.25]; }), mat(s.beard), 0.013); j.head.add(b); }
    if (s.mask) j.head.add(mesh(G.faceCloth(hg.userData.S, 158, 20, 196), G.cloth(s.mask, { side: THREE.DoubleSide, roughness: 0.8 })));
    // arms and legs
    const L0 = s.legs;
    const al = d.arm / 2, ll = (d.leg - 0.07) / 2, q = d.limb;
    [['L', 1], ['R', -1]].forEach(([n, x]) => {
      const sh = j['sh' + n] = grp(j.spine, x * (0.163 * W - fem * 0.016), tl * 0.85, 0); if (!grown) sh.add(limb(al, 0.05 * q, 0.041 * q, sleeveM, foreM)); sh.rotation.z = x * 0.12;
      const el = j['el' + n] = grp(sh, 0, -al, 0); if (!grown) el.add(limb(al * 0.92, 0.041 * q, 0.028 * q, foreM, skinTex));
      const ha = j['ha' + n] = grp(el, 0, -al * 0.92, 0); ha.userData.m = s.gloves ? G.cloth(s.gloves, { roughness: 0.7 }) : skinTex;
      const th = j['th' + n] = grp(j.hips, x * 0.082 * W, -0.02, 0); if (!grown) th.add(limb(ll, 0.077 * q, 0.055 * q, legM));
      const kn = j['kn' + n] = grp(th, 0, -ll, 0); if (!grown) kn.add(limb(ll, 0.054 * q, 0.037 * q, legM));
      const ft = grp(kn, 0, -ll, 0); if (s.barefoot) { ft.add(ball(0.045, skinTex, 0, -0.022, 0.045, 0.8, 0.62, 1.8)); for (let i = 0; i < 5; i++) ft.add(ball(0.0125 - i * 0.0012, skinTex, x * (-0.024 + i * 0.0125), -0.036, 0.128 - i * i * 0.0022, 1, 0.8, 1.4)); }
      else { const sole = mat('#0f0d0b'); ft.add(ball(0.05, shoeM, 0, -0.018, 0.05, 0.84, 0.66, 1.88), cyl(0.045, 0.05, 0.05, shoeM, 0, 0.012, 0, 14), box(0.074, 0.014, 0.13, sole, 0, -0.049, 0.07), cyl(0.037, 0.037, 0.014, sole, 0, -0.049, 0.132, 16), box(0.07, 0.026, 0.055, sole, 0, -0.043, -0.012)); for (let i = 0; i < 3; i++) ft.add(box(0.036, 0.004, 0.006, sole, 0, 0.012 - i * 0.009, 0.055 + i * 0.02)); }
      if (!grown && L0.type === 'pants' && !s.legs.bare) kn.add(mesh(new THREE.TorusGeometry(0.04 * q, 0.006, 6, 18), legM, 0, -ll + 0.035, 0).rotateX(PI / 2)); if (!grown && !top.sleeves && !s.torsoMat) el.add(mesh(new THREE.TorusGeometry(0.031 * q, 0.0055, 6, 18), topM, 0, -al * 0.86, 0).rotateX(PI / 2)); j['ft' + n] = ft;
    });
    const L = s.legs;
    if (L.type === 'skirt' || L.type === 'gown') {
      const len = L.len || (L.type === 'gown' ? d.leg - 0.08 : 0.42), sk = mesh(G.skirtGeo(0.158 * W, L.flare || 0.25, len, s.seed), G.garment(L.color, kind, { side: THREE.DoubleSide }), 0, 0.03, 0);
      sk.userData.free = 1; j.hips.add(sk); f.skirt = sk;
    }
    if (s.apron) j.spine.add(mesh(new THREE.CylinderGeometry(0.172, 0.2, 0.75, 16, 1, true, -0.85, 1.7), mat(s.apron, { side: THREE.DoubleSide }), 0, -0.05, 0.015));
    (s.props || []).forEach(p => Array.isArray(p) ? PROPS[p[0]](f, p[1]) : PROPS[p](f));
    j.head.children.slice(bareHead).forEach(c => { if (!/scarf|beanie/.test(s.hat)) { c.position.multiplyScalar(0.92); c.position.y -= 0.004; c.scale.multiplyScalar(0.92); } });
    // hands last: they close around whatever was put in them
    for (const n of ['L', 'R']) { const h = j['ha' + n], held = h.children.length > 0 && !s.gloves, o = Object.assign({ pose: held ? 'grip' : f.hold[n] ? 'hold' : 'rest' }, s.hand); h.add(G.hand(h.userData.m, o, n)); }
    f.focus = j.head;
    f.legLen = (d.leg - 0.07) / 2; f.shadow = G.blobShadow(0.42 * d.w); f.root.add(f.shadow);
    f.tick = (t, dt, st) => { G.walk(f, st); G.live(f, st); };
    if (grown) f.clothes = G.dress(f, s, d, { torso: G.garment('#ffffff', kind, { map: G.tex(G.paintTorso(top)) }), sleeve: topM, skin: skinTex, legs: s.legs.type === 'pants' || /suit|priest|wool/.test(s.top.style) ? legM : skinTex });
    for (const n of ['L', 'R']) { G.bake(j['ft' + n]); weld(j['sh' + n]); weld(j['el' + n]); weld(j['th' + n]); weld(j['kn' + n]); }
    weld(j.hips); weld(j.spine);
    return f;
  };

  // --- Animation --------------------------------------------------------------
  // st: {phase, amp (0 idle..1 walk..1.6 run), t, dt, dist (metres from the door), reveal}
  // Ground covered by one full cycle of steps. The game turns speed into steps with the same number,
  // so feet do not skate.
  G.stride = (s, amp) => { const g = s.gait || {}, long = s.legs && s.legs.type === 'gown' && !(s.legs.len < 0.7) ? 0.38 : 0.52; return (amp > 1.3 ? 2.2 : 1.5) * Math.min(g.stride || 0.52, long) / 0.52 * (s.dims && s.dims.scale || 1); };
  // The skirt is pushed out wherever a thigh, knee or shin would come through it.
  function drape(f) {
    const g = f.skirt.geometry, P = g.attributes.position, B = g.userData.rest || (g.userData.rest = P.array.slice()), A = P.array, legs = []; for (const [n, x] of [['L', 1], ['R', -1]]) { const a = -f.j['th' + n].rotation.x, b = a - f.j['kn' + n].rotation.x, l = f.legLen, kz = Math.sin(a) * l, ky = -0.05 - Math.cos(a) * l; legs.push([x * 0.082 * (f.spec.dims && f.spec.dims.w || 1), ky, kz, ky - Math.cos(b) * l, kz + Math.sin(b) * l]); }
    for (let i = 0; i < A.length; i += 3) { const x = B[i], y = B[i + 1]; let z = B[i + 2]; for (const [lx, ky, kz, ay, az] of legs) { const e = Math.max(0, Math.abs(x - lx) - 0.07), q = Math.exp(-e * e / 0.006); if (q < 0.05) continue; const c = y > ky ? kz * Math.min(1, Math.max(0, (-0.05 - y) / (-0.05 - ky))) : kz + (az - kz) * Math.min(1, (ky - y) / Math.max(0.05, ky - ay)); if (B[i + 2] >= 0) { const need = c + 0.115; if (need > z) z += (need - z) * q; } else { const need = c - 0.115; if (need < z) z += (need - z) * q; } } A[i + 2] = z; } P.needsUpdate = true;
  }
  G.walk = function (f, st) {
    const j = f.j, s = f.spec, p = st.phase, A = st.amp, g = s.gait || {}, t = st.t, run = Math.max(0, A - 1);
    const breathe = Math.sin(t * 2.2) * 0.012;
    if (s.gait && s.gait.wheel) {
      for (const n of ['L', 'R']) { j['th' + n].rotation.x = -1.45; j['kn' + n].rotation.x = 1.35; j['sh' + n].rotation.x = -0.15 + Math.sin(p) * 0.5 * A; j['el' + n].rotation.x = -0.9 + Math.sin(p + 1) * 0.35 * A; }
      j.hips.position.y = 0.56; f.wheels.forEach(w => { w.rotation.x += st.dt * st.speed / 0.29; }); j.spine.rotation.x = 0.06 + Math.sin(p) * 0.06 * A; j.head.rotation.x = -0.05; return;
    }
    const stiff = st.stiff || 0, full = Math.min(1, A), sc = s.dims && s.dims.scale || 1, D = G.stride(s, A) / sc, stance = 0.6 - 0.2 * run * 2.5 * 0.4, reach = stance * D / 2 * full, L0 = f.legLen, bob = Math.sin(p) * Math.sin(p);
    // hips ride highest over a straight leg and sink as the feet spread
    j.hips.position.y = (s.dims && s.dims.leg || 0.88) - 0.012 - (0.012 + 0.036 * bob + run * 0.05) * full + (g.limp ? Math.sin(p) * 0.02 * A : 0);
    for (const [n, o] of [['L', 0], ['R', PI]]) {
      const q = Math.sin(p + o), limp = g.limp && n === 'L' ? 0.6 : 1; let u = (p + o - PI / 2) / (2 * PI); u -= Math.floor(u);
      // A planted foot stays where it was put down: it moves back exactly as fast as the body moves on.
      let z, y = 0, pitch; if (u < stance) { const k = u / stance; z = reach * (1 - 2 * k); const heel = Math.max(0, k - 0.62) / 0.38; pitch = -0.32 * Math.max(0, 1 - k * 7) + 0.75 * heel * heel; y = 0.1 * heel * heel; z += 0.035 * heel * heel; } else { const k = (u - stance) / (1 - stance), e = k * k * (3 - 2 * k); z = -reach + 0.035 + (2 * reach - 0.035) * e; y = 0.1 * (1 - k) * (1 - k) + (0.09 + run * 0.22) * Math.sin(k * PI) * limp; pitch = 0.75 * (1 - e) - 0.32 * e; }
      z *= limp; y *= full; pitch *= full; const hy = j.hips.position.y - 0.02 - 0.075 - y, len = Math.min(L0 * 2 * 0.998, Math.hypot(z, hy)), bend = 2 * Math.acos(Math.min(1, len / (2 * L0)));
      j['th' + n].rotation.x = -Math.atan2(z, hy) - bend / 2; j['kn' + n].rotation.x = bend; j['ft' + n].rotation.x = pitch - j['th' + n].rotation.x - bend;
      const h = f.hold[n], sw = Math.sin(p + o - 0.25) * 0.46 * Math.min(1.25, A) * (1 - stiff);
      j['sh' + n].rotation.x = h ? h[0] + sw * 0.08 : sw + (g.arms || 0);
      j['el' + n].rotation.x = h ? h[1] : -0.2 * (1 - stiff) - run * 1.5 - Math.max(0, -q) * 0.35 * Math.min(1.25, A) * (1 - stiff);
      if (!h) j['ha' + n].rotation.x = sw * 0.35;
    }
    // weight rolls from foot to foot
    j.hips.position.x = Math.sin(p) * 0.018 * full + (1 - full) * Math.sin(t * 0.55) * 0.012; j.hips.rotation.y = Math.sin(p) * -0.1 * full * (1 - stiff * 0.7);
    j.hips.rotation.z = Math.sin(p) * 0.035 * A + (g.limp ? Math.sin(p) * 0.05 : 0);
    j.spine.rotation.x = (g.stoop || 0) + run * 0.32 + breathe;
    j.spine.rotation.y = Math.sin(p) * 0.09 * A * (1 - stiff);
    j.neck.rotation.x = -(g.stoop || 0) * 0.75 - run * 0.2;
    j.head.rotation.y = g.look ? Math.sin(t * 1.7) * g.look : 0;
    j.head.rotation.z = Math.sin(p * 0.5) * 0.02 + (g.tilt || 0);
    if (g.shiver) { j.spine.rotation.z = Math.sin(t * 38) * 0.008; j.head.rotation.z += Math.sin(t * 43) * 0.012; }
    // cloth and hair arrive a moment after the body does
    const S = f.spring || (f.spring = { a: 0, va: 0, b: 0, vb: 0, x: 0, z: 0, vx: 0, vz: 0, p: new THREE.Vector3(), v: new THREE.Vector3(), n: new THREE.Vector3(), first: 1 }), h = Math.min(0.04, st.dt || 0);
    if (h > 0) { if (f.skirt) { const push = Math.sin(p * 2) * 0.05 * A - 0.06 * full * (st.speed || 1) * 0.5; S.va += ((push - S.a) * 90 - S.va * 7) * h; S.a += S.va * h; S.vb += ((-j.hips.rotation.z * 1.6 - S.b) * 70 - S.vb * 5) * h; S.b += S.vb * h; f.skirt.rotation.x = S.a; f.skirt.rotation.z = S.b; drape(f); }
      if (f.hair) { j.head.getWorldPosition(S.n); if (S.first || S.n.distanceTo(S.p) > 0.6) { S.p.copy(S.n); S.v.set(0, 0, 0); S.first = 0; } const vx = (S.n.x - S.p.x) / h, vz = (S.n.z - S.p.z) / h, ax = vx - S.v.x, az = vz - S.v.z, w = G.windAt ? G.windAt(S.n.x, S.n.z) : 0; S.v.set(vx, 0, vz); S.p.copy(S.n); S.vx += (-S.x * 60 - S.vx * 5) * h - ax * 0.05; S.vz += ((w && w[1] || 0) * 1.6 - S.z * 60 - S.vz * 5) * h - az * 0.05; S.x = Math.max(-0.05, Math.min(0.05, S.x + S.vx * h)); S.z = Math.max(-0.06, Math.min(0.06, S.z + S.vz * h)); const u = f.hair.material.userData.sway; if (u) u.value.set(S.x, 0, S.z - vz * 0.012); } }
    if (f.balloon) { f.balloon.rotation.x = 1.9; f.balloon.rotation.z = Math.sin(t * 1.3) * 0.1; }
    if (f.upright) f.upright.rotation.x = 1.5;
  };

  G.castShadows = f => { f.root.traverse(o => { if (o.isMesh && o !== f.shadow && !o.userData.noShadow && (o.material.length || !o.material.transparent && o.material.colorWrite)) { o.castShadow = o.receiveShadow = true; } }); if (f.shadow) { f.shadow.castShadow = false; f.shadow.material.opacity = G.shadowK || 1; } };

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
    if (f.pooled) { f.busy = false; if (f.root.parent) f.root.parent.remove(f.root); return; } // back to the waiting room, still made up
    for (const k in f.looks) f.looks[k].dispose(); for (const k in f.shapes) { const q = f.shapes[k]; if (!q.g.userData.shared) q.g.dispose(); q.f.parts.forEach(p => { if (!p.geometry.userData.shared) p.geometry.dispose(); p.material.dispose(); }); }
    f.root.traverse(o => { if (o.geometry && !o.geometry.userData.shared) o.geometry.dispose(); if (o.skeleton) o.skeleton.dispose(); if (o.material) for (const m of [].concat(o.material)) { if (m.map && m.map !== shadowTex && !m.map.shared) m.map.dispose(); m.dispose(); } });
    if (f.root.parent) f.root.parent.remove(f.root);
  };
  G.V = V;
})();
