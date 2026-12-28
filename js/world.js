// The elevator car, the hallway outside it, the lights, and the picture itself.
(function () {
  const G = window.G, PI = Math.PI, { mat, mesh, grp, box, cyl, ball } = G;
  const HALL = 15.5, HW = 1.35, HH = 2.62;
  const DOORS = [-3.4, -6.8, -10.2];

  // --- Hallway looks, from the top of the tower to the bottom ----------------
  const THEMES = {
    hotel: { light: '#ffc37d', power: 1, wall(c, w, h) {
      c.fillStyle = '#5c5a3f'; c.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 32) { c.fillStyle = '#4f4e36'; c.fillRect(x, 0, 16, h); }
      c.strokeStyle = '#7d7650'; c.lineWidth = 2; for (let y = 24; y < 330; y += 64) for (let x = 24; x < w; x += 64) { c.beginPath(); c.ellipse(x, y, 9, 17, 0, 0, 7); c.stroke(); c.beginPath(); c.moveTo(x, y + 17); c.lineTo(x, y + 34); c.stroke(); }
      c.fillStyle = '#3b2314'; c.fillRect(0, 330, w, h); c.fillStyle = '#2a180d'; for (let x = 0; x < w; x += 86) c.fillRect(x + 10, 356, 64, 130); c.fillStyle = '#55341e'; c.fillRect(0, 326, w, 12);
    }, floor(c, w, h) { c.fillStyle = '#5a1a17'; c.fillRect(0, 0, w, h); c.strokeStyle = '#a5753a'; c.lineWidth = 5; for (let y = -64; y < h + 64; y += 64) for (let x = 0; x < w + 64; x += 64) { c.beginPath(); c.moveTo(x, y); c.lineTo(x + 32, y + 32); c.lineTo(x, y + 64); c.lineTo(x - 32, y + 32); c.closePath(); c.stroke(); } c.fillStyle = '#2c0d0c'; for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) c.fillRect(x - 5, y + 27, 10, 10); }, door: '#4a2814' },
    office: { light: '#cfe0ff', power: 0.95, wall(c, w, h) { c.fillStyle = '#7d8287'; c.fillRect(0, 0, w, h); c.fillStyle = '#6d7277'; for (let x = 0; x < w; x += 128) c.fillRect(x, 0, 3, h); c.fillStyle = '#3c444d'; c.fillRect(0, 470, w, 42); c.fillStyle = '#59626b'; c.fillRect(0, 300, w, 14); }, floor(c, w, h) { c.fillStyle = '#343a42'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { c.fillStyle = (x + y) / 64 % 2 ? '#2e343c' : '#3c434c'; c.fillRect(x + 1, y + 1, 62, 62); } }, door: '#515a60' },
    ward: { light: '#d2ffdc', power: 0.9, wall(c, w, h) { c.fillStyle = '#9ba694'; c.fillRect(0, 0, w, h); c.fillStyle = '#54705f'; c.fillRect(0, 250, w, h); c.strokeStyle = '#48604f'; c.lineWidth = 2; for (let y = 250; y < h; y += 32) for (let x = 0; x < w; x += 32) c.strokeRect(x, y, 32, 32); c.fillStyle = '#7a1f1a'; c.fillRect(0, 236, w, 9); }, floor(c, w, h) { c.fillStyle = '#8a9185'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { c.fillStyle = (x + y) / 64 % 2 ? '#7c8377' : '#979d90'; c.fillRect(x, y, 63, 63); } }, door: '#7d8b80' },
    flooded: { light: '#9fd8d4', power: 0.75, wall(c, w, h) { c.fillStyle = '#5c625d'; c.fillRect(0, 0, w, h); c.strokeStyle = '#474c48'; c.lineWidth = 3; for (let y = 0; y < h; y += 128) c.strokeRect(-4, y, w + 8, 128); const r = G.rng(3); for (let i = 0; i < 26; i++) { const x = r() * w, l = 100 + r() * 380; const g = c.createLinearGradient(0, 0, 0, l); g.addColorStop(0, 'rgba(20,30,24,.75)'); g.addColorStop(1, 'rgba(20,30,24,0)'); c.fillStyle = g; c.fillRect(x, 0, 6 + r() * 22, l); } c.fillStyle = '#28332d'; c.fillRect(0, 420, w, 92); }, floor(c, w, h) { c.fillStyle = '#152321'; c.fillRect(0, 0, w, h); const r = G.rng(8); for (let i = 0; i < 60; i++) G.blob(c, r() * w, r() * h, 60, 14, '#3f6763', 0.35); }, door: '#4b3a2c' },
    burnt: { light: '#ff7a45', power: 0.72, wall(c, w, h) { c.fillStyle = '#3a312b'; c.fillRect(0, 0, w, h); const r = G.rng(5); for (let i = 0; i < 40; i++) G.blob(c, r() * w, r() * h, 50 + r() * 90, 60 + r() * 130, '#0b0908', 0.75); for (let i = 0; i < 16; i++) G.blob(c, r() * w, r() * h, 26, 36, '#6b5a49', 0.5); }, floor(c, w, h) { c.fillStyle = '#1f1a17'; c.fillRect(0, 0, w, h); const r = G.rng(6); for (let i = 0; i < 700; i++) { c.fillStyle = ['#0c0a09', '#3b332c', '#57483a'][i % 3]; c.fillRect(r() * w, r() * h, 2 + r() * 9, 2 + r() * 5); } }, door: '#241a14' },
    lobby: { light: '#ffd9a0', power: 0.5, wall(c, w, h) { c.fillStyle = '#d9cdb4'; c.fillRect(0, 0, w, h); c.fillStyle = '#b9a988'; for (let x = 0; x < w; x += 128) c.fillRect(x, 0, 10, h); c.fillRect(0, 440, w, 72); }, floor(c, w, h) { for (let y = 0; y < h; y += 128) for (let x = 0; x < w; x += 128) { c.fillStyle = (x + y) / 128 % 2 ? '#cfc2a6' : '#8d7a5e'; c.fillRect(x, y, 128, 128); } }, door: '#8d6b45' },
  };
  G.themeFor = n => n <= 1 ? 'lobby' : n > 40 ? 'hotel' : n > 30 ? 'office' : n > 20 ? 'ward' : n > 10 ? 'flooded' : 'burnt';

  function grime(c, w, h, k) { const r = G.rng(77); for (let i = 0; i < 24 * k; i++) G.blob(c, r() * w, r() * h, 20 + r() * 90, 20 + r() * 90, '#0a0806', 0.28); G.speckle(c, w, h, 1400, ['#000', '#fff', '#4a3a28'], 4, 5); }

  G.World = function (cv) {
    const W = this, gl = new THREE.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance' });
    gl.setPixelRatio(1); gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.LinearSRGBColorSpace;
    const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(58, 1, 0.05, 40);
    scene.background = new THREE.Color('#000'); scene.fog = new THREE.FogExp2('#020202', 0.085);
    Object.assign(W, { gl, scene, cam, HALL, HW, HH });
    const hemi = new THREE.HemisphereLight('#8fa0b0', '#1a1410', 0.16); scene.add(hemi);

    // Hallway ------------------------------------------------------------------
    const hall = W.hall = grp(scene), cache = {}; W.brass = G.metal('#c29a4c', { roughness: 0.34 }); W.crownM = mat('#6a6355', { roughness: 0.7 }); scene.environment = G.reflections(gl);
    const wood = G.tex(G.woodCanvas(), 1.1, 0.55), wallM = mat('#fff', { roughness: 1 }), floorM = mat('#fff', { roughness: 1, envMapIntensity: 0.6 }), ceilM = mat('#fff', { roughness: 0.95, normalMap: G.pores(5, 26) }), doorM = mat('#fff', { map: wood, roughness: 0.42, normalMap: G.grain(1.1, 0.55), envMapIntensity: 0.5 }), trim = mat('#33261d', { map: wood, roughness: 0.4, normalMap: G.grain(1.1, 0.55) });
    const plane = (w, h, m, x, y, z, rx, ry) => { const p = mesh(new THREE.PlaneGeometry(w, h, Math.max(1, w | 0), Math.max(1, h | 0)), m, x, y, z); p.rotation.set(rx || 0, ry || 0, 0); hall.add(p); return p; };
    const relief = (geo, m, x, y, rx, ry, rz) => { const p = mesh(geo, m, x, y, -HALL / 2 - 0.16); p.rotation.set(rx, ry, rz); hall.add(p); return p; };
    W.wallL = relief(G.sheet(HALL, HH, 340, 110, false), wallM, -HW, HH / 2, 0, PI / 2, 0); W.wallR = relief(G.sheet(HALL, HH, 340, 110, true), wallM, HW, HH / 2, 0, -PI / 2, 0);
    // the floor sheet runs along the hall too: turn it so its length points away
    W.floor = relief(G.sheet(HALL, HW * 2, 320, 100, false), floorM, 0, 0, -PI / 2, 0, PI / 2); plane(HW * 2, HALL, ceilM, 0, HH, -HALL / 2 - 0.16, PI / 2);
    plane(HW * 2, HH, mat('#4c473c'), 0, HH / 2, -HALL - 0.1);
    // the far door, always there, never opened
    const far = grp(hall, 0, 0, -HALL - 0.04); { const l = G.doorLeaf(doorM, W.brass, trim); l.position.y = 1.02; far.add(l, G.doorCase(trim)); }
    const exit = mesh(new THREE.PlaneGeometry(0.5, 0.17), new THREE.MeshBasicMaterial({ map: G.tex(G.canvas(128, 44, c => { c.fillStyle = '#2a0403'; c.fillRect(0, 0, 128, 44); c.fillStyle = '#ff4a35'; c.font = '700 32px sans-serif'; c.textAlign = 'center'; c.fillText('EXIT', 64, 34); })) }), 0, 2.32, -HALL + 0.02); hall.add(exit);
    W.sideDoors = [];
    const black = new THREE.MeshBasicMaterial({ color: '#000', fog: false });
    DOORS.forEach((z, i) => [-1, 1].forEach(s => {
      const g = grp(hall, s * (HW - 0.012), 0, z); g.rotation.y = -s * PI / 2;
      g.add(mesh(new THREE.PlaneGeometry(0.86, 2.02), black, 0, 1.01, 0));
      g.add(G.doorCase(trim));
      const piv = grp(g, 0.43, 0, 0.015); const leaf = G.doorLeaf(doorM, W.brass, trim); leaf.position.set(-0.43, 1.02, 0); piv.add(leaf);
      W.sideDoors.push({ z, s, piv, open: 0, target: 0 });
    }));
    // fixtures
    W.lamps = [-1.7, -5.1, -8.6, -12.2].map(z => { const m = new THREE.MeshBasicMaterial({ color: '#fff' }); const body = G.lampBody(z, HH, m); hall.add(body); return { z, m, body, on: 1 }; });
    const pts = [-1.7, -5.6, -11.2].map(z => { const l = new THREE.PointLight('#fff', 7, 11, 1.7); l.position.set(0, HH - 0.28, z); scene.add(l); return l; });
    // Two of the lamps throw real shadows. The second leans towards the lift,
    // so whatever walks beneath it sends its shadow ahead of it.
    const spots = W.spots = [[-1.7, -1.5, 1.22], [-5.1, -1.6, 1.12]].map(([z, tz, ang]) => { const l = new THREE.SpotLight('#fff', 0, 13, ang, 0.75, 1.5); l.position.set(0, HH - 0.14, z); l.target.position.set(0, 0, tz); l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0015; l.shadow.normalBias = 0.025; l.shadow.radius = 4; l.shadow.camera.near = 0.12; l.shadow.camera.far = 13; scene.add(l, l.target); return l; });
    W.air = new G.Air(W);
    // set dressing for each stretch of the tower
    const dress = {};
    const D = (n, fn) => { const g = dress[n] = grp(hall); fn(g); G.bake(g); };
    D('hotel', g => { const pot = mat('#6b4a2c'), leaf = mat('#26351d'); g.add(cyl(0.13, 0.1, 0.28, pot, -1.05, 0.14, -8.4)); g.add(G.strands(Array.from({ length: 16 }, (_, i) => [-1.05, 0.95, -8.4, 0.66, Math.sin(i * 2) * 0.35, Math.cos(i * 2) * 0.3]), leaf, 0.03)); for (const z of [-5, -8.5]) for (const s of [-1]) { const f = grp(g, s * 1.335, 1.62, z); f.rotation.y = -s * PI / 2; f.add(G.ring(0.7, 0.54, 0.05, 0.022, mat('#7a6036')), G.ring(0.6, 0.44, 0.012, 0.012, mat('#b39455')), box(0.6, 0.44, 0.008, mat(s > 0 ? '#20231f' : '#2f1f1a')), ball(0.075, mat('#8c8577'), 0, 0.04, 0.004, 0.9, 1.2, 0.1), ball(0.13, mat('#1a1613'), 0, -0.14, 0.003, 1.1, 0.8, 0.1)); const l = grp(g, s * 1.34, 1.78, z + 1.0 * (z > -6 ? 1 : -1) * 0.98); l.rotation.y = -s * PI / 2; l.add(G.bev(0.07, 0.2, 0.014, W.brass, 0, 0, 0.01), cyl(0.008, 0.008, 0.1, W.brass, 0, 0, 0.06).rotateX(PI / 2), cyl(0.03, 0.012, 0.03, W.brass, 0, 0.02, 0.11, 14), mesh(new THREE.CylinderGeometry(0.05, 0.085, 0.13, 20, 1, true), mat('#b39a6a', { side: THREE.DoubleSide, emissive: '#3a2408' }), 0, 0.11, 0.11)); } });
    D('office', g => { const c = grp(g, 0.95, 0, -4.9), m = mat('#22262b'); c.rotation.z = 1.35; c.position.y = 0.3; c.add(G.bev(0.46, 0.08, 0.46, m, 0, 0.45, 0, 0.026), G.bev(0.44, 0.52, 0.06, m, 0, 0.84, -0.22, 0.02), G.bev(0.06, 0.4, 0.02, m, 0, 0.6, -0.26), cyl(0.025, 0.03, 0.36, mat('#8a8d8e'), 0, 0.25, 0)); for (let i = 0; i < 5; i++) { const a = i * 1.257, l = G.bev(0.3, 0.03, 0.04, m, Math.cos(a) * 0.14, 0.07, Math.sin(a) * 0.14); l.rotation.y = -a; c.add(l, ball(0.03, m, Math.cos(a) * 0.28, 0.03, Math.sin(a) * 0.28)); } for (const x of [-0.25, 0.25]) c.add(G.bev(0.05, 0.03, 0.26, m, x, 0.66, 0), cyl(0.01, 0.01, 0.2, m, x, 0.56, 0)); { const f = grp(g, -1.13, 0, -8.5), q = mat('#6f757a'); f.rotation.y = PI / 2; f.add(G.bev(0.5, 1.3, 0.4, q, 0, 0.65, 0, 0.01)); for (let i = 0; i < 4; i++) { const o = i === 2 ? 0.16 : 0; f.add(G.bev(0.46, 0.29, 0.03, q, 0, 0.18 + i * 0.315, 0.21 + o, 0.008), G.bev(0.12, 0.018, 0.02, W.brass, 0, 0.21 + i * 0.315, 0.24 + o), G.ring(0.09, 0.05, 0.008, 0.004, W.brass, 0, 0.26 + i * 0.315, 0.226 + o)); if (o) f.add(box(0.42, 0.2, 0.17, mat('#41464a'), 0, 0.77, 0.13)); } } });
    D('ward', g => { const b = grp(g, 0.92, 0, -8.5), s = mat('#9aa09c'); b.add(box(0.62, 0.1, 1.7, mat('#b7bdb2'), 0, 0.72, 0), box(0.63, 0.12, 0.75, mat('#5c1512'), 0, 0.735, 0.35), box(0.5, 0.09, 0.3, mat('#d5d6cc'), 0, 0.81, -0.62)); for (const x of [-0.27, 0.27]) for (const z of [-0.75, 0.75]) { b.add(cyl(0.018, 0.018, 0.62, s, x, 0.39, z), cyl(0.05, 0.05, 0.025, mat('#1c1c1c'), x, 0.05, z, 18).rotateZ(PI / 2), G.bev(0.012, 0.09, 0.05, s, x + 0.02, 0.09, z)); } for (const x of [-0.33, 0.33]) { for (const y of [0.85, 0.98]) { const r = cyl(0.01, 0.01, 1.2, s, x, y, 0); r.rotation.x = PI / 2; b.add(r); } for (const z of [-0.55, -0.18, 0.18, 0.55]) b.add(cyl(0.007, 0.007, 0.26, s, x, 0.86, z)); } for (let i = 0; i < 9; i++) { const y = 0.1 + i * 0.075; g.add(cyl(0.035, 0.035, 0.62, s, -1.28, 0.42, -11.9 + i * 0.09 - 0.36, 10)); } g.add(box(0.05, 0.5, 0.4, mat('#c9cdc4'), -1.32, 1.5, -5.1), box(0.055, 0.22, 0.06, mat('#8c1f1a'), -1.32, 1.5, -5.1), box(0.055, 0.06, 0.22, mat('#8c1f1a'), -1.32, 1.5, -5.1)); });
    D('flooded', g => { const p = mat('#5c3a26'), q = mat('#39443f'); const a = cyl(0.07, 0.07, HALL, p, -1.12, 2.4, -HALL / 2, 10); a.rotation.x = PI / 2; const b = cyl(0.045, 0.045, HALL, q, -0.92, 2.48, -HALL / 2, 10); b.rotation.x = PI / 2; const c = cyl(0.09, 0.09, HALL, q, 1.13, 2.36, -HALL / 2, 10); c.rotation.x = PI / 2; g.add(a, b, c); for (const z of [-2.5, -5, -7.5, -10]) g.add(cyl(0.1, 0.1, 0.09, p, -1.12, 2.4, z, 10).rotateX(PI / 2)); g.add(cyl(0.26, 0.26, 0.75, mat('#2f4b55'), 0.95, 0.38, -8.7, 16), cyl(0.05, 0.05, 2.4, p, 1.24, 1.2, -4.9, 10)); });
    D('burnt', g => { const m = mat('#120e0c'); for (let i = 0; i < 7; i++) { const b = box(0.1, 0.09, 1.3 + (i % 3) * 0.5, m, (i % 2 ? 1 : -1) * (0.85 + (i % 3) * 0.1), 0.1 + (i % 4) * 0.12, -3.2 - i * 1.3); b.rotation.set(0.25 * (i % 3 - 1), i * 0.9, 0.12 * i); g.add(b); } });
    D('lobby', g => { for (const x of [-1.05, 1.05]) for (const z of [-5.1, -8.2]) { g.add(cyl(0.16, 0.12, 0.34, G.metal('#a8843f', { roughness: 0.4 }), x, 0.17, z, 24), G.strands(Array.from({ length: 34 }, (_, i) => [x, 1.0 + (i % 5) * 0.09, z, 0.7 + (i % 4) * 0.08, Math.sin(i * 2.4) * 0.36, Math.cos(i * 2.4) * 0.36]), mat('#3d5226', { roughness: 0.6 }), 0.026)); } });

    let theme; W.emberM = W.embers = new THREE.MeshBasicMaterial({ color: '#ff5a1c' }); W.density = 1;
    const litter = {};
    const build = name => { const t = THEMES[name];
      let c = cache[name]; if (!c) { const sw = G.surface(name, 'wall'), sf = G.surface(name, 'floor'); c = cache[name] = { sw, sf, wall: G.canvas(1024, 1024, (x, w, h) => { x.scale(2, 2); w = h = 512; t.wall(x, w, h); if (name !== 'lobby') grime(x, w, h, name === 'hotel' || name === 'office' ? 0.7 : 1.4); sw.cavity(x); }), floor: G.canvas(1024, 1024, (x, w, h) => { x.scale(2, 2); w = h = 512; t.floor(x, w, h); if (name !== 'lobby') grime(x, w, h, 0.8); sf.cavity(x); }) }; const g = litter[name] = G.scatter(W, name, sf, c.floor); g.visible = false; hall.add(g); } return c; };
    // Prepare the lower floors while the title is up, so no stop has to wait
    W.warm = () => { const n = Object.keys(THEMES).find(k => !cache[k]); if (n) build(n); return !!n; };
    W.setDensity = d => { W.density = d; for (const n in litter) litter[n].userData.parts.forEach(p => { p.count = Math.round(p.userData.full * d); }); };
    W.setTheme = name => { G.setDirt && G.setDirt(name);
      if (theme === name) return; theme = W.theme = name; const t = THEMES[name], c = build(name); W.setDensity(W.density); for (const n in litter) litter[n].visible = n === name;
      [[wallM, c.wall, c.sw, 1], [floorM, c.floor, c.sf, c.sf.mean]].forEach(([m, cnv, sf, top]) => {
        const data = q => { const x = G.tex(q, 6, 1); x.colorSpace = THREE.NoColorSpace; return x; };
        for (const k of ['map', 'normalMap', 'displacementMap', 'roughnessMap']) if (m[k]) m[k].dispose();
        m.map = G.tex(cnv, 6, 1); m.normalMap = data(sf.normal); m.roughnessMap = data(sf.rough); m.displacementMap = data(sf.height); m.displacementScale = sf.scale; m.displacementBias = -sf.scale * top; m.needsUpdate = true; });
      ceilM.color.set(name === 'lobby' ? '#d9cdb4' : name === 'burnt' ? '#1a1512' : '#4d4a43'); doorM.color.set(t.door);
      pts.concat(spots).forEach(l => l.color.set(t.light)); W.power = t.power; W.lampColor = new THREE.Color(t.light);
      for (const n in dress) dress[n].visible = n === name;
      const lob = name === 'lobby'; exit.visible = !lob; far.visible = !lob; scene.fog.density = lob ? 0.02 : 0.085;
      W.air.set(name); W.sideDoors.forEach(d => { d.open = d.target = d.was = 0; d.piv.rotation.y = 0; });
    };

    // Elevator car ------------------------------------------------------------
    const car = W.car = grp(scene);
    const steel = G.mat('#ffffff', { metalness: 0.6, roughness: 0.42, normalMap: G.brushed(1, 1), envMapIntensity: 0.8, map: G.tex(G.canvas(256, 512, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#7e827c'); g.addColorStop(0.5, '#666b66'); g.addColorStop(1, '#454944'); c.fillStyle = g; c.fillRect(0, 0, w, h); const r = G.rng(4); for (let i = 0; i < 900; i++) { c.fillStyle = r() > 0.5 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.07)'; c.fillRect(r() * w, 0, 1, h); } for (let i = 0; i < 16; i++) { c.strokeStyle = 'rgba(20,18,16,.5)'; c.lineWidth = 1 + r(); c.beginPath(); let x = r() * w, y = 150 + r() * 300; c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 60, y + r() * 60); c.stroke(); } G.blob(c, 60, 500, 90, 80, '#4a2a16', 0.7); G.blob(c, 220, 10, 100, 60, '#1a1714', 0.6); })) });
    const panelM = mat('#4a2c19', { map: wood, roughness: 0.55, normalMap: G.grain(1, 1), normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 0.35 });
    const side = (x, ry) => { for (let i = 0; i < 3; i++) { const p = box(0.84, 1.36, 0.03, panelM, x, 1.62, 0.46 + i * 0.88); p.rotation.y = ry; car.add(p); const q = box(0.84, 0.76, 0.03, steel, x, 0.47, 0.46 + i * 0.88); q.rotation.y = ry; car.add(q); } const r = cyl(0.022, 0.022, 2.5, mat('#a5a9a3'), x * 0.93, 0.95, 1.3); r.rotation.x = PI / 2; car.add(r, box(0.02, 2.5, 2.8, mat('#1b1815'), x * 1.02, 1.25, 1.3)); };
    side(-1.12, PI / 2); side(1.12, PI / 2);
    const front = (w, h, x, y) => car.add(box(w, h, 0.07, steel, x, y, -0.02));
    front(0.42, 2.16, -0.96, 1.08); front(0.42, 2.16, 0.96, 1.08); front(2.34, 0.42, 0, 2.37);
    car.add(box(2.3, 0.03, 2.8, mat('#fff', { roughness: 0.5, map: G.tex(G.canvas(128, 128, (c, w, h) => { c.fillStyle = '#26221e'; c.fillRect(0, 0, w, h); c.fillStyle = '#342e28'; for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if ((x + y) % 2) c.fillRect(x * 16, y * 16, 16, 16); grime(c, w, h, 0.5); }), 2, 2) }), 0, -0.014, 1.3));
    car.add(box(2.3, 0.04, 2.8, mat('#2a2825'), 0, 2.56, 1.3), box(1.56, 0.012, 0.16, mat('#8d918a'), 0, 0.003, -0.09));
    const tube = W.carTube = new THREE.MeshBasicMaterial({ color: '#dfe8cf' }); car.add(box(0.9, 0.02, 0.24, tube, 0, 2.53, 1.05));
    const carLight = W.carLight = new THREE.PointLight('#e2ecc8', 3.2, 6, 1.6); carLight.position.set(0, 2.3, 1.15); scene.add(carLight);
    // spill from the car onto whoever is standing at the threshold
    const spill = new THREE.SpotLight('#f3ecd2', 0, 7, 0.42, 1, 1.3); spill.position.set(0, 1.35, 0.3); spill.target.position.set(0, 1.72, -4); scene.add(spill, spill.target);
    // sliding doors
    const shell = car.children.slice(); const fixed = grp(car); shell.forEach(o => fixed.add(o)); G.bake(fixed);
    const dl = grp(car, -0.38, 0, -0.1), dr = grp(car, 0.38, 0, -0.1);
    [dl, dr].forEach((g, i) => { g.add(box(0.765, 2.18, 0.04, steel, 0, 1.09, 0), box(0.012, 2.18, 0.05, mat('#151412'), i ? -0.379 : 0.379, 1.09, 0), box(0.5, 0.02, 0.006, mat('#3f433e'), 0, 1.3, 0.023), box(0.5, 0.02, 0.006, mat('#3f433e'), 0, 0.5, 0.023)); });
    W.doorK = 0; W.setDoors = k => { W.doorK = k; const e = k * k * (3 - 2 * k); dl.position.x = -0.38 - e * 0.755; dr.position.x = 0.38 + e * 0.755; dl.position.z = dr.position.z = -0.1 + W.jolt * 0.035; };
    W.jolt = 0;
    // floor number above the doors, and the button panel
    const numC = G.canvas(160, 64, () => {}), numT = G.tex(numC); car.add(box(0.56, 0.25, 0.03, mat('#111'), 0, 2.36, 0.025)); car.add(mesh(new THREE.PlaneGeometry(0.5, 0.2), new THREE.MeshBasicMaterial({ map: numT }), 0, 2.36, 0.042));
    const padC = G.canvas(160, 512, () => {}), padT = G.tex(padC), padM = mat('#fff', { roughness: 0.45, map: padT, emissive: '#fff', emissiveMap: padT, emissiveIntensity: 0.16 }); car.add(box(0.27, 0.86, 0.02, mat('#898d86'), 0.93, 1.3, 0.024)); car.add(mesh(new THREE.PlaneGeometry(0.25, 0.8), padM, 0.93, 1.3, 0.036));
    let shown = null;
    W.setFloor = (n, moving, held) => {
      const key = n + '|' + moving + '|' + held; if (key === shown) return; shown = key;
      let c = numC.getContext('2d'); c.fillStyle = '#0c0303'; c.fillRect(0, 0, 160, 64); c.fillStyle = '#ff3a26'; c.font = '700 54px "Barlow Condensed", "Arial Narrow", sans-serif'; c.textAlign = 'center'; c.fillText(n === 1 ? '1' : String(n), 92, 51); if (moving) { c.beginPath(); c.moveTo(22, 24); c.lineTo(50, 24); c.lineTo(36, 46); c.fill(); }
      for (let y = 0; y < 64; y += 4) { c.fillStyle = 'rgba(0,0,0,.28)'; c.fillRect(0, y, 160, 1); } numT.needsUpdate = true;
      c = padC.getContext('2d'); c.fillStyle = '#3a3c38'; c.fillRect(0, 0, 160, 512); c.font = '600 15px "Barlow Condensed", sans-serif'; c.textAlign = 'center';
      for (let i = 0; i < 50; i++) { const f = 50 - i, x = 18 + (i % 5) * 31, y = 24 + (i / 5 | 0) * 40; c.fillStyle = f === n ? '#ffcf5a' : f > n ? '#1b1c1a' : '#aaa594'; c.beginPath(); c.arc(x, y, 13, 0, 7); c.fill(); c.fillStyle = f === n ? '#1a1000' : f > n ? '#4a4b46' : '#1d1b17'; c.fillText(f, x, y + 5); }
      [['◀▶', 40, '#77796f'], ['▶◀', 120, held ? '#ffcf5a' : '#c2392b']].forEach(([s, x, col]) => { c.fillStyle = col; c.beginPath(); c.arc(x, 464, 28, 0, 7); c.fill(); c.fillStyle = '#160f0c'; c.font = '700 20px sans-serif'; c.fillText(s, x, 471); }); padT.needsUpdate = true;
    };

    // Lighting state -----------------------------------------------------------
    W.flicker = 0; W.black = 0; W.carDim = 1; W.reduce = false; W.lightCut = -99; // every lamp with z < lightCut is dead
    let ft = 0, fv = 1, swing = 0.1, swV = 0;
    W.updateLights = (t, dt) => {
      ft -= dt; if (ft < 0) { const k = W.reduce ? W.flicker * 0.2 : W.flicker; fv = Math.random() < 0.18 + k * 0.5 ? 1 - Math.random() * (0.25 + k * 0.7) : 1; ft = 0.04 + Math.random() * (k > 0.4 ? 0.1 : 0.4); }
      const b = (1 - W.black) * W.power;
      W.lamps.forEach((l, i) => { const dead = l.z < W.lightCut; const v = dead ? 0.02 : b * (i === 1 ? fv : i === 3 ? 0.35 + fv * 0.2 : 0.9); l.m.color.copy(W.lampColor).multiplyScalar(v * 1.6 + 0.01); });
      const sh = spots[0].castShadow, fill = sh ? 0.16 : 1;
      [[0, 7.2 * fill, 1], [1, 6.4 * (sh ? 0.28 : 1), fv], [2, 3.4, 0.6 + fv * 0.4]].forEach(([i, p, v]) => { pts[i].intensity = pts[i].position.z < W.lightCut ? 0 : p * b * v; });
      // hanging lamps swing in the draught, and every shadow swings with them
      const loose = theme === 'burnt' ? 1 : theme === 'flooded' ? 0.6 : theme === 'ward' ? 0.25 : 0; const air = W.air.at(0, -5.1), hd = Math.min(dt, 0.05); swV += (-swing * 7.5 - swV * 0.25 + (air[0] * 2.4 + Math.sin(t * 1.1) * air[1] * 0.9) * loose) * hd; swing = Math.max(-0.4, Math.min(0.4, swing + swV * hd)); if (!loose) swing = swV = 0; W.swing = swing; W.lamps[1].body.rotation.z = swing; W.lamps[1].body.rotation.x = Math.cos(t * 1.2) * 0.07 * loose;
      spots[1].position.x = -Math.sin(W.swing) * 0.3; spots[1].target.position.x = Math.sin(W.swing) * 4.5; spots.forEach((l, i) => { l.intensity = !sh || l.position.z < W.lightCut ? 0 : [5, 21][i] * b * (i ? fv : 1); l.shadow.autoUpdate = l.intensity > 0; });
      if (W.embers) W.embers.color.setRGB(1.4 + Math.sin(t * 3) * 0.5, 0.35, 0.06);
      carLight.intensity = 3.0 * W.carDim * (W.flicker > 0.3 ? 0.55 + fv * 0.45 : 1); tube.color.setRGB(1.3 * W.carDim, 1.4 * W.carDim, 1.1 * W.carDim);
      spill.intensity = 8 * W.doorK * W.carDim * (theme === 'lobby' ? 0 : 1) * (1 - W.black * 0.8) * (W.lightCut > -5 ? 0.12 : 1);
      hemi.color.set(theme === 'lobby' || W.sun.k > 0 ? '#ffc890' : '#8fa0b0'); hemi.intensity = theme === 'lobby' ? 0.5 : 0.1 * W.sun.k + 0.2 * (0.4 + 0.6 * b) * (W.lightCut > -3 ? 0.4 : 1);
      W.sideDoors.forEach(d => { d.open += (d.target - d.open) * Math.min(1, dt * 4); d.piv.rotation.y = d.open * 1.75; });
      W.jolt *= Math.exp(-dt * 14); W.setDoors(W.doorK);
    };

    // The picture: drawn small, then scaled up with grain and dither ----------
    const half = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }, rt = new THREE.WebGLRenderTarget(4, 4, { ...half, samples: 4 }), smokeRT = new THREE.WebGLRenderTarget(4, 4, { ...half, depthBuffer: false }), rt2 = new THREE.WebGLRenderTarget(4, 4, { ...half, depthBuffer: false }); rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
    // lay the smoke over the scene; it is drawn smaller, so keep it from leaking across edges
    const mix = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tex: { value: rt.texture }, smoke: { value: smokeRT.texture }, depth: { value: rt.depthTexture }, px: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `varying vec2 u;uniform sampler2D tex,smoke,depth;uniform vec2 px;float D(vec2 p){float z=texture2D(depth,p).x;return .05*40./(40.-z*39.95);}
        void main(){float d=D(u),W=0.;vec4 s=vec4(0.);for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.),p=u+o*px;float w=exp(-dot(o,o)*.45)/(.02+abs(D(p)-d)/d);s+=texture2D(smoke,p)*w;W+=w;}s/=W;gl_FragColor=vec4(texture2D(tex,u).rgb*s.a+s.rgb,1.);}` });
    const post = new THREE.ShaderMaterial({
      depthTest: false, depthWrite: false,
      uniforms: { tex: { value: rt2.texture }, res: { value: new THREE.Vector2() }, t: { value: 0 }, red: { value: 0 }, fade: { value: 0 }, white: { value: 0 }, grain: { value: 1 }, warp: { value: 0 } },
      vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `varying vec2 u;uniform sampler2D tex;uniform vec2 res;uniform float t,red,fade,white,grain,warp;
        float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
        float b4(vec2 p){vec2 q=mod(floor(p),4.);float a=mod(q.x,2.),b=mod(q.y,2.),c=floor(q.x/2.),d=floor(q.y/2.);return (4.*mod(a+b*2.-a*b*4.+4.,4.)+mod(c+d*2.-c*d*4.+4.,4.))/16.;}
        void main(){vec2 p=u;p.x+=warp*.02*sin(p.y*38.+t*40.);vec2 d=(p-.5);float r=dot(d,d);float ca=.0004+r*.0032+warp*.012;
        vec3 c=vec3(texture2D(tex,p+d*ca).r,texture2D(tex,p).g,texture2D(tex,p-d*ca).b);
        vec3 bl=vec3(0.);for(int i=0;i<8;i++){float a=float(i)*.785;bl+=max(texture2D(tex,p+vec2(cos(a),sin(a))*vec2(res.y/res.x,1.)*.018).rgb-.75,0.);}c+=bl*.07;
        c*=1.25;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));
        float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.86);c=mix(c,vec3(l*1.5,l*.12,l*.08),red);
        c*=1.-smoothstep(.12,.62,r)*.85;c+=(h(u*res+fract(t)*91.)-.5)*.05*grain;
        c=floor(c*90.+b4(u*res))/90.;c=mix(c,vec3(0.),fade);c=mix(c,vec3(1.,.97,.9),white);gl_FragColor=vec4(c,1.);}` });
    const qs = new THREE.Scene(), qc = new THREE.Camera(), qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post); qm.frustumCulled = false; qs.add(qm);
    W.post = post.uniforms;
    // Picture quality. Auto starts high and steps down if frames come slowly.
    const LEVELS = [{ size: 640, density: 0.25, shadow: 0 }, { size: 960, density: 0.6, shadow: 512 }, { size: 1440, density: 1, shadow: 1024 }]; W.level = 2; W.Q = LEVELS[2];
    W.setQuality = n => { W.level = n; G.headDetail = Math.min(2, n); W.Q = LEVELS[n]; W.setDensity(W.Q.density); const q = W.Q.shadow;
      spots.concat(W.sun.light).forEach((l, i) => { const n = i < 2 ? q : q * 2; if (i < 2) l.castShadow = q > 0; if (n && l.shadow.mapSize.x !== n) { l.shadow.mapSize.set(n, n); if (l.shadow.map) { l.shadow.map.dispose(); l.shadow.map = null; } } if (i === 2 && !q) l.shadow.mapSize.set(512, 512); }); G.shadowK = q ? 0.45 : 1; W.air.quality(n); W.resize(); };
    W.look = { yaw: 0, pitch: 0, x: 0, y: 1.58, z: 1.86, shake: 0, roll: 0 };
    W.resize = () => {
      const w = cv.clientWidth || 640, h = cv.clientHeight || 360, dpr = Math.min(2, window.devicePixelRatio || 1), k = Math.min(dpr, W.Q.size / Math.max(w, h));
      const rw = Math.max(2, Math.round(w * k)), rh = Math.max(2, Math.round(h * k)); gl.setSize(rw, rh, false); rt.setSize(rw, rh); rt2.setSize(rw, rh); const sw = Math.max(2, Math.round(rw * W.air.scale)), sh = Math.max(2, Math.round(rh * W.air.scale)); smokeRT.setSize(sw, sh); mix.uniforms.px.value.set(1 / sw, 1 / sh); W.post.res.value.set(rw, rh);
      cam.aspect = w / h; const need = 2 * Math.atan(Math.tan(0.41) / cam.aspect) * 180 / PI; cam.fov = Math.max(56, Math.min(80, need)); cam.updateProjectionMatrix();
    };
    W.render = t => {
      const L = W.look, s = W.reduce ? L.shake * 0.25 : L.shake;
      cam.position.set(L.x + Math.sin(t * 61) * s * 0.03, L.y + Math.sin(t * 53 + 1) * s * 0.03, L.z); cam.rotation.set(L.pitch + Math.sin(t * 47) * s * 0.02, L.yaw + Math.sin(t * 43) * s * 0.02, L.roll + Math.sin(t * 39) * s * 0.02, 'YXZ');
      W.post.t.value = t % 100; gl.setRenderTarget(rt); gl.render(scene, cam); W.air.prepare(cam, rt.depthTexture);
      const pass = (m, to) => { qm.material = m; gl.setRenderTarget(to); gl.render(qs, qc); }; pass(W.air.mat, smokeRT); pass(mix, rt2); pass(post, null);
    };

    // Portraits for the case files and the passenger list ----------------------
    const ps = new THREE.Scene(), pc = new THREE.PerspectiveCamera(30, 0.8, 0.05, 20), PW = 176, PH = 220, prt = new THREE.WebGLRenderTarget(PW, PH, { samples: 4 }), shots = {};
    ps.background = new THREE.Color('#0d0f0d'); ps.environment = scene.environment; const pk = new THREE.PointLight('#fff0d8', 11, 12, 1.6); pk.position.set(-1.1, 2.3, 1.6); const pr = new THREE.PointLight('#7f9fb0', 6, 9, 1.6); pr.position.set(1.4, 1.7, -0.9); ps.add(pk, pr, new THREE.HemisphereLight('#fff', '#333', 0.32));
    W.portrait = (kind, id) => {
      const key = kind + id; if (shots[key]) return shots[key];
      const isM = kind === 'm', d = (isM ? G.MONSTERS : G.HUMANS).find(x => x.id === id);
      const f = isM ? G.makeMonster(d, G.HUMANS.find(h => h.id === G.fileCostume[id])) : G.makeHuman(d); ps.add(f.root); if (f.shadow) f.shadow.visible = false;
      const st = { phase: 0.9, amp: isM && d.role !== 'disguised' ? 0.6 : 0, t: 1.7, dt: 0.016, dist: 1, reveal: 1, speed: 0 }; f.tick(1.7, 0.016, st); if (isM && d.role === 'disguised') f.tick(1.72, 0.016, st);
      f.root.updateMatrixWorld(true); const v = new THREE.Vector3(); f.focus.getWorldPosition(v); const p = d.portrait || {};
      const small = d.small ? 0.1 : 0, y = p.y || v.y - (p.drop || (isM ? 0.12 : 0.07)) - small * 0.4, dist = p.d || (isM ? 1.35 : 1.32); const px0 = p.x == null ? v.x * 0.6 : p.x; if (p.turn) f.root.rotation.y = p.turn; pc.position.set(px0 + 0.12, y + 0.04, v.z + dist); pc.lookAt(px0, y, v.z - 0.1);
      pk.position.y = y + 0.9; pr.position.y = y + 0.4; pk.position.z = v.z + 1.5; pr.position.z = v.z - 0.9; if (id === 'dark') ps.background.set('#4a4f49'); 
      gl.setRenderTarget(prt); gl.render(ps, pc); const px = new Uint8Array(PW * PH * 4); gl.readRenderTargetPixels(prt, 0, 0, PW, PH, px); gl.setRenderTarget(null); ps.background.set('#0d0f0d');
      const c = G.canvas(PW, PH, x => { const im = x.createImageData(PW, PH); for (let yy = 0; yy < PH; yy++) for (let xx = 0; xx < PW; xx++) { const a = ((PH - 1 - yy) * PW + xx) * 4, b = (yy * PW + xx) * 4; for (let k = 0; k < 3; k++) im.data[b + k] = Math.pow(px[a + k] / 255, 1 / 2.2) * 255; im.data[b + 3] = 255; } x.putImageData(im, 0, 0); });
      G.disposeFigure(f); return shots[key] = c.toDataURL('image/jpeg', 0.85);
    };
    G.addDetail(W, hall, car, { HALL, HW, HH, DOORS, trim });
    W.sun = new G.Sun(W, hall, { HALL, HW, HH }); [hall, car].forEach(g => g.traverse(m => { if (m.isMesh && m.material !== black) { m.receiveShadow = true; if (g === hall && !m.material.transparent && !m.isInstancedMesh && ![W.wallL, W.wallR, W.floor].includes(m) && !m.geometry.parameters?.widthSegments) m.castShadow = true; } }));
    car.traverse(m => { if (m.isMesh && !m.material.transparent) m.castShadow = true; });
    W.lamps.forEach(l => l.body.traverse(m => { m.castShadow = false; })); far.traverse(m => { m.castShadow = false; }); W.setSun = f => { W.sun.set(f); W.power = THEMES[W.theme].power * (f > 40 ? 0.62 : 1); };
    W.air.cloth(W.sun.clothM); W.setTheme('hotel'); W.setSun(50); W.setFloor(50, false); W.setDoors(0);
  };
})();
