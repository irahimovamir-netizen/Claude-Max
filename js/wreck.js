// Things that break, bleed and leave marks.
//  - stains and footprints are painted into the wall and floor materials themselves
//  - props are pre-cut into pieces that fly apart as rigid boxes with real contacts
//  - drops fall, hit something and leave a stain there
//  - glow points: sparks, dust and (see souls.js) voices
(function () {
  const G = window.G, PI = Math.PI, HALL = 15.5, HW = 1.35, HH = 2.62, rand = (a, b) => a + Math.random() * (b - a), V3 = (x, y, z) => new THREE.Vector3(x, y, z);

  G.Wreck = function (W) {
    const S = this, { gl, scene } = W; let theme = 'hotel';

    // Marks ------------------------------------------------------------------------
    const CELL = 512, atlasC = G.canvas(CELL * 4, CELL * 2, c => { c.fillStyle = '#000'; c.fillRect(0, 0, CELL * 4, CELL * 2); c.fillStyle = '#fff'; c.save(); c.translate(0, CELL);
      const e = (x, y, a, b, r) => { c.beginPath(); c.ellipse(x, y, a, b, r || 0, 0, 7); c.fill(); };
      // shoe: sole and heel with a tread. The toe points up.
      e(256, 170, 78, 130); e(256, 408, 62, 72); c.fillStyle = '#000'; for (let y = 60; y < 300; y += 26) c.fillRect(170, y, 172, 7); for (let y = 356; y < 480; y += 24) c.fillRect(180, y, 152, 7); c.fillStyle = '#fff';
      // bare foot
      c.translate(CELL, 0); e(262, 190, 84, 72, -0.2); e(286, 300, 44, 100, 0.06); e(262, 416, 58, 62); [[178, 92, 27, 34], [228, 70, 19, 25], [268, 70, 17, 23], [303, 82, 15, 20], [333, 104, 13, 17]].forEach(q => e(q[0], q[1], q[2], q[3]));
      // claw
      c.translate(CELL, 0); e(256, 330, 56, 70); [-0.62, -0.2, 0.2, 0.62].forEach(a => { c.save(); c.translate(256, 310); c.rotate(a); c.beginPath(); c.moveTo(-26, 0); c.quadraticCurveTo(-16, -160, 0, -260); c.quadraticCurveTo(16, -160, 26, 0); c.fill(); c.restore(); });
      // one drop
      c.translate(CELL, 0); e(256, 256, 120, 112); for (let i = 0; i < 14; i++) { const a = i * 0.449 * 2, r = 140 + (i * 37 % 60); e(256 + Math.cos(a) * r, 256 + Math.sin(a) * r, 6 + i % 5 * 3, 5 + i % 4 * 3); } c.restore(); });
    const atlas = new THREE.CanvasTexture(atlasC); atlas.shared = true; if (G.STONE && G.STONE.blood) G.whenStone(() => { const c = atlasC.getContext('2d'); [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([x, y], i) => { const z = 512 / [1.25, 1.2, 1.35, 2.3][i], o = (512 - z) / 2; c.drawImage(G.stoneTex.blood.im, x * 512 + o, y * 512 + o, z, z, i * CELL, 0, CELL, CELL); }); atlas.needsUpdate = true; });
    const opt = { type: THREE.UnsignedByteType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 }, floorRT = new THREE.WebGLRenderTarget(2048, 512, opt), wallRT = new THREE.WebGLRenderTarget(2048, 1024, opt);
    const MAXQ = 48, qg = new THREE.BufferGeometry(), qp = new Float32Array(MAXQ * 12), qu = new Float32Array(MAXQ * 8), qc = new Float32Array(MAXQ * 12), ix = []; for (let i = 0; i < MAXQ; i++) ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
    qg.setAttribute('position', new THREE.BufferAttribute(qp, 3)); qg.setAttribute('uv', new THREE.BufferAttribute(qu, 2)); qg.setAttribute('ch', new THREE.BufferAttribute(qc, 3)); qg.setIndex(ix);
    const qm = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { t: { value: atlas } }, vertexShader: 'attribute vec3 ch;varying vec2 u;varying vec3 c;void main(){u=uv;c=ch;gl_Position=vec4(position.xy*2.-1.,0.,1.);}', fragmentShader: 'varying vec2 u;varying vec3 c;uniform sampler2D t;void main(){gl_FragColor=vec4(c*texture2D(t,u).r,1.);}' }), qs = new THREE.Scene(), qmesh = new THREE.Mesh(qg, qm), qcam = new THREE.Camera(); qmesh.frustumCulled = false; qs.add(qmesh);
    const queue = [[], []]; let wipe = true;
    // where: 0 floor (x, z), -1 left wall, 1 right wall (y, z). Sizes in metres. ch: 0 blood, 1 print
    S.stamp = (where, a, z, size, rot, cell, ch, k) => { if (z > -0.16 || z < -HALL) return; const q = queue[where ? 1 : 0]; if (q.length < 200) q.push([where, a, z, size, rot, cell, ch, k == null ? 1 : k]); };
    S.flush = () => {
      if (!wipe && !queue[0].length && !queue[1].length) return; const was = gl.getRenderTarget(), ac = gl.autoClear, cc = new THREE.Color(); gl.getClearColor(cc); const ca = gl.getClearAlpha(); gl.autoClear = false;
      [floorRT, wallRT].forEach((rt, w) => { const q = queue[w].splice(0, MAXQ); if (!wipe && !q.length) return; gl.setRenderTarget(rt); if (wipe) { gl.setClearColor(0, 1); gl.clear(true, false, false); }
        q.forEach(([where, a, z, size, rot, cell, ch, k], i) => { const co = Math.cos(rot), si = Math.sin(rot); [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([x, y], j) => { const dx = (x * co - y * si) * size / 2, dz = (x * si + y * co) * size / 2, o = i * 4 + j; qp[o * 3] = (-z - 0.16 + dz) / HALL; const v = a + dx; qp[o * 3 + 1] = where ? Math.max(0, Math.min(1, v / HH)) * 0.5 + (where > 0 ? 0.5 : 0) : (v + HW) / (2 * HW); qu[o * 2] = (cell % 4 + (x + 1) / 2) / 4; qu[o * 2 + 1] = (cell < 4 ? 0.5 : 0) + (y + 1) / 4; for (let c = 0; c < 3; c++) qc[o * 3 + c] = c === ch ? k : 0; }); });
        if (q.length) { qg.attributes.position.needsUpdate = qg.attributes.uv.needsUpdate = qg.attributes.ch.needsUpdate = true; } qg.setDrawRange(0, q.length * 6); gl.render(qs, qcam); });
      wipe = false; gl.setRenderTarget(was); gl.autoClear = ac; gl.setClearColor(cc, ca);
    };
    W.stains.floor.value = floorRT.texture; W.stains.wall.value = wallRT.texture;

    // Rigid pieces -------------------------------------------------------------------
    const bodies = [], v = V3(), r = V3(), n = V3(), t1 = V3(), t2 = V3(), qd = new THREE.Quaternion(), iq = new THREE.Quaternion(), CORN = Array.from({ length: 8 }, (_, i) => [i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1]);
    const invI = (b, x) => { iq.copy(b.q).conjugate(); x.applyQuaternion(iq); x.set(x.x * b.i.x, x.y * b.i.y, x.z * b.i.z); return x.applyQuaternion(b.q); };
    const add = (h, p, vel, spin, o) => { const b = Object.assign({ p, v: vel, q: new THREE.Quaternion().setFromEuler(new THREE.Euler(rand(0, 6), rand(0, 6), rand(0, 6))), w: V3(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(spin), h, i: V3(3 / (h.y * h.y + h.z * h.z), 3 / (h.x * h.x + h.z * h.z), 3 / (h.x * h.x + h.y * h.y)), rest: 0, e: 0.28, mu: 0.55, life: 0 }, o); bodies.push(b); return b; };
    // One contact plane: push every corner that is through it back out, with friction
    function plane(b, nx, ny, nz, d) {
      n.set(nx, ny, nz); if (b.p.dot(n) - d > b.h.length()) return; let deep = 0, hits = 0, hard = 0;
      for (const c of CORN) { r.set(c[0] * b.h.x, c[1] * b.h.y, c[2] * b.h.z).applyQuaternion(b.q); const g = b.p.dot(n) + r.dot(n) - d; if (g >= 0) continue; if (g < deep) deep = g; hits++; v.crossVectors(b.w, r).add(b.v); const vn = v.dot(n); if (vn >= 0) continue; hard = Math.max(hard, -vn);
        t1.crossVectors(r, n); invI(b, t1); t2.crossVectors(t1, r); const j = -(1 + (vn < -0.6 ? b.e : 0)) * vn / (1 + t2.dot(n)); v.addScaledVector(n, -vn); const vt = v.length(); t2.copy(n).multiplyScalar(j); if (vt > 1e-4) t2.addScaledVector(v, -Math.min(b.mu * j, vt * 0.4) / vt);
        b.v.add(t2); t1.crossVectors(r, t2); b.w.add(invI(b, t1)); }
      if (deep < 0) b.p.addScaledVector(n, -deep * 0.8); if (hits && hard > 1.1 && b.clink && b.life < 3) { b.clink--; if (Math.random() < 0.3) S.sound(b.kind, b.p, Math.min(0.5, hard * 0.09)); } b.touch = b.touch || hits > 0;
    }
    const kinds = { glass: 'tinkle', wood: 'splinter', stone: 'rubble' }; let quiet = 0, skid = 0; const litter = []; // where broken glass lies: x, z, radius
    S.shards = (x, z) => litter.reduce((m, q) => Math.max(m, 1 - Math.hypot(q[0] - x, q[1] - z) / q[2]), 0);
    S.sound = (kind, p, vol) => { if (quiet > 0 || !G.audio.clink) return; quiet = 0.05; G.audio.clink(kind, p, vol); };
    function physics(dt, actors) {
      const steps = 2, h = dt / steps;
      for (const b of bodies) { b.life += dt; if (b.sleep) { // a foot can still kick it
          for (const a of actors) if (!a.gone && a.fig.root.visible && Math.abs(a.z - b.p.z) < 0.2 && Math.abs(a.x - b.p.x) < 0.24 && b.p.y < 0.3) { if (b.kind === 'glass' && skid < 0 && a.speed > 0.4) { skid = rand(0.35, 0.8); G.audio.skitter(b.p, 0.35 + a.speed * 0.22); } b.sleep = false; b.rest = 0; b.v.set((b.p.x - a.x) * 4 + rand(-0.4, 0.4), rand(0.3, 1.1), a.speed * 0.5 * (a.turn ? -1 : 1)); b.w.set(rand(-9, 9), rand(-9, 9), rand(-9, 9)); break; } if (b.sleep) continue; }
        for (let k = 0; k < steps; k++) { b.touch = false; b.v.y -= 9.81 * h; b.p.addScaledVector(b.v, h); const wl = b.w.length(); if (wl > 40) b.w.multiplyScalar(40 / wl); if (wl > 1e-4) { qd.setFromAxisAngle(t1.copy(b.w).divideScalar(wl), Math.min(40, wl) * h); b.q.premultiply(qd).normalize(); }
          const lim = b.p.z > -0.1 ? 1.08 : HW - 0.03; plane(b, 0, 1, 0, b.p.z > -0.1 ? 0.003 : 0.004); plane(b, 1, 0, 0, -lim); plane(b, -1, 0, 0, -lim); if (b.car) plane(b, 0, 0, 1, -0.06); }
        const d = Math.exp(-dt * (b.touch ? 2.6 : 0.15)); b.v.x *= d; b.v.z *= d; b.w.multiplyScalar(Math.exp(-dt * (b.touch ? 4 : 0.4)));
        if (b.touch && b.v.lengthSq() + b.w.lengthSq() * b.h.lengthSq() < 0.045) { if ((b.rest += dt) > 0.25) { b.sleep = true; b.v.set(0, 0, 0); b.w.set(0, 0, 0); } } else b.rest = 0; b.show(b); }
    }

    // Small chips come from three shared pools -------------------------------------------
    const tri = () => { const g = new THREE.CylinderGeometry(1, 1, 2, 3, 1); g.scale(1, 1, 0.72); g.computeVertexNormals(); return g; }, rough = seed => { const g = new THREE.BoxGeometry(2, 2, 2, 2, 2, 2).toNonIndexed(), p = g.attributes.position, m = {}, q = G.rng(seed); for (let i = 0; i < p.count; i++) { const k = p.getX(i) + ',' + p.getY(i) + ',' + p.getZ(i), s = m[k] || (m[k] = [0.68 + q() * 0.4, 0.68 + q() * 0.4, 0.68 + q() * 0.4]); p.setXYZ(i, p.getX(i) * s[0], p.getY(i) * s[1], p.getZ(i) * s[2]); } g.computeVertexNormals(); return g; };
    const glassM = G.mat('#cfe0dc', { roughness: 0.04, metalness: 0, envMapIntensity: 3, transparent: true, opacity: 0.5, side: THREE.DoubleSide }), mk = (geo, m, N) => { const o = new THREE.InstancedMesh(geo, m, N); o.count = 0; o.frustumCulled = false; o.receiveShadow = true; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < N; i++) o.setColorAt(i, new THREE.Color('#fff')); scene.add(o); return { o, N, next: 0 }; };
    const pools = { glass: mk(tri(), glassM, 160), wood: mk(rough(3), G.mat('#ffffff', { roughness: 0.85 }), 120), stone: mk(rough(8), G.mat('#ffffff', { roughness: 0.95 }), 200) }, M4 = new THREE.Matrix4(), col = new THREE.Color();
    const draw = b => { b.pool.o.setMatrixAt(b.id, M4.compose(b.p, b.q, b.h)); b.pool.o.instanceMatrix.needsUpdate = true; };
    S.chip = (kind, p, vel, h, color, o) => { const pool = pools[kind], id = pool.next++ % pool.N; const old = bodies.findIndex(b => b.pool === pool && b.id === id); if (old >= 0) bodies.splice(old, 1); pool.o.count = Math.min(pool.N, Math.max(pool.o.count, id + 1)); if (kind !== 'glass') { pool.o.setColorAt(id, col.set(color || '#888')); pool.o.instanceColor.needsUpdate = true; } return add(h, p, vel, 14, Object.assign({ pool, id, show: draw, kind, clink: 2, e: kind === 'wood' ? 0.3 : 0.22 }, o)); };
    S.burst = (kind, x, y, z, count, power, size, colors, dir) => { count = Math.round(count * [0.35, 0.6, 1, 1, 1][W.level]); for (let i = 0; i < count; i++) { const s = size * rand(0.45, 1.3), a = rand(0, 6.28), q = kind === 'glass' ? V3(s, s * 0.09, s * rand(0.5, 1)) : kind === 'wood' ? V3(s * 0.2, s * rand(0.8, 2.6), s * 0.28) : V3(s * rand(0.5, 1), s * rand(0.4, 0.8), s * rand(0.5, 1)); S.chip(kind, V3(x + rand(-0.06, 0.06), y + rand(-0.06, 0.06), z + rand(-0.06, 0.06)), V3(Math.cos(a) * power * rand(0.2, 1) + (dir ? dir[0] : 0), rand(0.1, 1) * power * 0.7 + (dir ? dir[1] : 0), Math.sin(a) * power * rand(0.2, 1) + (dir ? dir[2] : 0)), q, colors && colors[i % colors.length]); } };

    // Props, cut in advance ---------------------------------------------------------------
    const center = g => { g.computeBoundingBox(); const c = g.boundingBox.getCenter(V3()), h = g.boundingBox.getSize(V3()).multiplyScalar(0.5); g.translate(-c.x, -c.y, -c.z); h.x = Math.max(0.004, h.x * 0.86); h.y = Math.max(0.004, h.y * 0.86); h.z = Math.max(0.004, h.z * 0.86); return { g, c, h }; };
    // a turned shape (vase, bottle) splits along a crooked net; every shard keeps its curve and thickness
    function turned(prof, nt, nh, thick, seed) {
      const q = G.rng(seed), R = y => { const f = y * (prof.length - 1), i = Math.min(prof.length - 2, f | 0), k = f - i, s = k * k * (3 - 2 * k); return [prof[i][0] + (prof[i + 1][0] - prof[i][0]) * s, prof[i][1] + (prof[i + 1][1] - prof[i][1]) * k]; }, net = []; for (let j = 0; j <= nh; j++) { net[j] = []; for (let i = 0; i < nt; i++) net[j][i] = [(i + (j % 2) * 0.5 + (j && j < nh ? (q() - 0.5) * 0.7 : 0)) / nt, (j + (j && j < nh ? (q() - 0.5) * 0.7 : 0)) / nh]; }
      const out = []; for (let j = 0; j < nh; j++) for (let i = 0; i < nt; i++) { const w = (a, b) => { const m = net[a][((b % nt) + nt) % nt]; return [m[0] + Math.floor(b / nt), m[1]]; }, a = w(j, i), b = w(j, i + 1), c = w(j + 1, i + 1 - (j % 2 ? 0 : 0)), d = w(j + 1, i), N = 3, P = [], I = []; if (j % 2) { c[0] = w(j + 1, i + 2)[0]; d[0] = w(j + 1, i + 1)[0]; c[1] = w(j + 1, i + 2)[1]; d[1] = w(j + 1, i + 1)[1]; }
        for (let s = 0; s < 2; s++) for (let y = 0; y <= N; y++) for (let x = 0; x <= N; x++) { const u = x / N, m = y / N, th = ((a[0] * (1 - u) + b[0] * u) * (1 - m) + (d[0] * (1 - u) + c[0] * u) * m) * 2 * PI, yy = Math.max(0, Math.min(1, (a[1] * (1 - u) + b[1] * u) * (1 - m) + (d[1] * (1 - u) + c[1] * u) * m)), [rr, py] = R(yy), k = Math.max(0.001, rr - s * thick); P.push(Math.cos(th) * k, py, Math.sin(th) * k); }
        const M = N + 1, at = (s, x, y) => s * M * M + y * M + x; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { I.push(at(0, x, y), at(0, x, y + 1), at(0, x + 1, y), at(0, x + 1, y), at(0, x, y + 1), at(0, x + 1, y + 1), at(1, x, y), at(1, x + 1, y), at(1, x, y + 1), at(1, x + 1, y), at(1, x + 1, y + 1), at(1, x, y + 1)); } for (let x = 0; x < N; x++) for (const [y, f] of [[0, 1], [N, 0]]) { const e = [at(0, x, y), at(0, x + 1, y), at(1, x, y), at(1, x + 1, y)]; f ? I.push(e[0], e[1], e[2], e[1], e[3], e[2]) : I.push(e[0], e[2], e[1], e[1], e[2], e[3]); const z = [at(0, y, x), at(0, y, x + 1), at(1, y, x), at(1, y, x + 1)]; f ? I.push(z[0], z[2], z[1], z[1], z[2], z[3]) : I.push(z[0], z[1], z[2], z[1], z[3], z[2]); }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); out.push(center(g)); } return out;
    }
    // a plank snaps across the grain, at a slant
    function plank(w, h, d, x, y, z, cuts, seed) { const q = G.rng(seed), out = [], ax = h >= w && h >= d ? 1 : w >= d ? 0 : 2, L = [w, h, d][ax]; let lo = -L / 2, sl = 0; for (let i = 0; i <= cuts; i++) { const hi = i === cuts ? L / 2 : -L / 2 + L * (i + 1 + (q() - 0.5) * 0.6) / (cuts + 1), sh = i === cuts ? 0 : (q() - 0.5) * L * 0.22, g = new THREE.BoxGeometry(w, h, d, 1, 1, 1), p = g.attributes.position; for (let k = 0; k < p.count; k++) { const c = [p.getX(k), p.getY(k), p.getZ(k)], side = c[(ax + 1) % 3] > 0 ? 1 : -1; c[ax] = c[ax] < 0 ? lo + sl * side : hi + sh * side; p.setXYZ(k, c[0] + x, c[1] + y, c[2] + z); } g.computeVertexNormals(); out.push(center(g)); lo = hi; sl = sh; } return out; }
    const china = G.mat('#d8d2c0', { roughness: 0.22, envMapIntensity: 0.8, side: THREE.DoubleSide }), jade = G.mat('#2f5a4c', { roughness: 0.18, envMapIntensity: 0.9, side: THREE.DoubleSide }), bottle = G.mat('#7fb0c4', { roughness: 0.05, envMapIntensity: 2, transparent: true, opacity: 0.5, side: THREE.DoubleSide }), brown = G.mat('#5a2c10', { roughness: 0.06, envMapIntensity: 1.8, transparent: true, opacity: 0.78, side: THREE.DoubleSide }), deal = G.mat('#6d5236', { map: G.tex(G.woodCanvas(), 1, 1), roughness: 0.8 }), black = G.mat('#17110e', { roughness: 0.95 }), stand = G.mat('#3a2415', { map: deal.map, roughness: 0.5 });
    const VASE = [[0.055, 0], [0.09, 0.05], [0.135, 0.17], [0.12, 0.28], [0.055, 0.36], [0.05, 0.4], [0.075, 0.44]], JUG = [[0.13, 0], [0.14, 0.03], [0.14, 0.26], [0.12, 0.32], [0.045, 0.37], [0.04, 0.42]], VIAL = [[0.035, 0], [0.036, 0.02], [0.036, 0.13], [0.018, 0.155], [0.018, 0.19]];
    const legs = (h, r, m) => { const g = new THREE.Group(); for (const x of [-r, r]) for (const z of [-r, r]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.03, h, 0.03), m); l.position.set(x, h / 2, z); g.add(l); } const top = new THREE.Mesh(new THREE.BoxGeometry(r * 2 + 0.06, 0.03, r * 2 + 0.06), m); top.position.y = h; g.add(top); return g; };
    // name: what stands there, how high, what sound, chips
    const PROPS = {
      hotel: () => ({ y: 0.735, base: legs(0.72, 0.13, stand), parts: [[turned(VASE, 7, 5, 0.007, 3), jade]], kind: 'glass', loud: 'glass', chips: ['stone', 14, 0.007, ['#2f5a4c', '#e4dfd2']] }),
      office: () => ({ y: 0.955, base: legs(0.94, 0.13, G.mat('#a9adaf', { roughness: 0.5 })), parts: [[turned(JUG, 7, 5, 0.004, 5), bottle]], kind: 'glass', loud: 'glass', chips: ['glass', 26, 0.012], wet: 1 }),
      ward: () => ({ y: 0.815, base: legs(0.8, 0.16, G.mat('#9aa39d', { metalness: 0.7, roughness: 0.35 })), parts: [[-0.09, -0.06], [0.03, 0.05], [0.1, -0.07], [-0.05, 0.1]].map(([x, z], i) => [turned(VIAL, 5, 3, 0.003, 9 + i).map(q => { q.c.x += x; q.c.z += z; return q; }), i % 2 ? brown : bottle]), kind: 'glass', loud: 'glass', chips: ['glass', 30, 0.009], wet: 1 }),
      flooded: () => ({ y: 0, parts: [[[...[-0.16, 0, 0.16].flatMap((y, i) => [plank(0.5, 0.13, 0.02, 0, 0.25 + y, 0.24, 1, i + 1), plank(0.5, 0.13, 0.02, 0, 0.25 + y, -0.24, 1, i + 5), plank(0.02, 0.13, 0.46, 0.24, 0.25 + y, 0, 1, i + 9), plank(0.02, 0.13, 0.46, -0.24, 0.25 + y, 0, 1, i + 13)]).flat(), ...[-0.16, 0, 0.16].flatMap(x => plank(0.14, 0.02, 0.5, x, 0.49, 0, 1, x * 50 + 20))], deal]], kind: 'wood', loud: 'wood', chips: ['wood', 26, 0.022, ['#6d5236', '#8a6c49', '#4a3826']] }),
      burnt: () => ({ y: 0, parts: [[[...[[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]].flatMap(([x, z], i) => plank(0.035, z < 0 ? 0.92 : 0.44, 0.035, x, z < 0 ? 0.46 : 0.22, z, z < 0 ? 2 : 1, i + 2)), ...plank(0.42, 0.03, 0.42, 0, 0.45, 0, 3, 7), ...[0.62, 0.74, 0.86].flatMap((y, i) => plank(0.36, 0.05, 0.02, 0, y, -0.18, 1, i + 11))], black]], kind: 'wood', loud: 'wood', chips: ['wood', 30, 0.02, ['#0f0c0a', '#241b15', '#5a3a22']], ash: 1 }),
    };
    const cache = {}; let prop = null; const root = new THREE.Group(); scene.add(root);
    function place(name, z, side) { if (!PROPS[name]) return; const d = cache[name] || (cache[name] = PROPS[name]()), g = new THREE.Group(); if (d.base) g.add(d.base); prop = { d, g, z, x: side * 1.06, side, broken: false, pieces: [] }; d.parts.forEach(([list, m]) => list.forEach(p => { const o = new THREE.Mesh(p.g, m); o.position.copy(p.c); o.position.y += d.y; o.receiveShadow = true; o.castShadow = !m.transparent; g.add(o); prop.pieces.push([o, p.h]); })); g.position.set(prop.x, 0, z); g.rotation.y = side * 0.25; root.add(g); }
    const show = b => { b.m.position.copy(b.p); b.m.quaternion.copy(b.q); };
    S.smash = (vx, vz) => { if (!prop || prop.broken) return; prop.broken = true; if (prop.d.kind === 'glass') litter.push([prop.x + vx * 0.3, prop.z + vz * 0.25, 1]); const { d, g } = prop, c = V3(prop.x, d.y + 0.2, prop.z); g.updateMatrixWorld(true);
      prop.pieces.forEach(([o, h]) => { const p = o.getWorldPosition(V3()), q = o.getWorldQuaternion(new THREE.Quaternion()); root.attach(o); const out = p.clone().sub(c).normalize(); add(h.clone(), p, V3(vx * rand(0.5, 1.2) + out.x * rand(0.4, 1.8), rand(0.2, 1.7) + out.y * 0.8, vz * rand(0.4, 1.2) + out.z * rand(0.4, 1.6)), 7, { q, m: o, show, kind: d.kind, clink: 3 }); });
      const k = d.chips; S.burst(k[0], prop.x, d.y + 0.2, prop.z, k[1], 1.8, k[2], k[3], [vx * 0.6, 0.6, vz * 0.6]); G.audio.smash(d.loud, { x: prop.x, y: d.y + 0.2, z: prop.z }, 0.9); if (d.wet) S.spray(prop.x, d.y + 0.2, prop.z, 26, 1.4, 1, [vx * 0.4, 0.4, vz * 0.5]); S.puff(prop.x, 0.3, prop.z, 9, d.ash ? [0.03, 0.016, 0.01] : [0.022, 0.021, 0.018], 0.6, 1.5); };

    // Drops: 0 blood, 1 water ---------------------------------------------------------------
    const ND = 260, dg = new THREE.SphereGeometry(1, 6, 5), dm = G.mat('#ffffff', { roughness: 0.12, envMapIntensity: 1.4 }), DI = new THREE.InstancedMesh(dg, dm, ND), drops = []; DI.count = 0; DI.frustumCulled = false; for (let i = 0; i < ND; i++) DI.setColorAt(i, col); DI.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(DI); const UP = V3(0, 1, 0), RED = new THREE.Color(0.16, 0.004, 0.004), SEA = new THREE.Color(0.35, 0.45, 0.45);
    S.spray = (x, y, z, count, power, water, dir) => { count = Math.round(count * [0.4, 0.7, 1, 1, 1][W.level]); for (let i = 0; i < count && drops.length < ND; i++) { const a = rand(0, 6.28), k = Math.pow(Math.random(), 0.7) * power; drops.push({ p: V3(x + rand(-0.03, 0.03), y + rand(-0.03, 0.03), z), v: V3(Math.cos(a) * k + (dir ? dir[0] : 0), rand(-0.1, 1) * power + (dir ? dir[1] : 0), Math.sin(a) * k * 0.7 + (dir ? dir[2] : 0)), s: rand(0.0025, 0.0075) * (water ? 0.8 : 1), water: water ? 1 : 0 }); } };
    S.drip = (x, y, z) => { if (drops.length < ND) drops.push({ p: V3(x, y, z), v: V3(rand(-0.1, 0.1), 0, rand(-0.1, 0.1)), s: rand(0.004, 0.008), water: 0 }); };
    function wet(dt) {
      for (let i = drops.length - 1; i >= 0; i--) { const d = drops[i]; d.v.y -= 9.81 * dt; d.p.addScaledVector(d.v, dt); const car = d.p.z > -0.1, sz = d.s * (d.water ? 9 : rand(9, 17)); let dead = false;
        if (d.p.y < 0.005) { dead = true; if (!d.water) S.stamp(0, d.p.x, d.p.z, sz, rand(0, 6), 7, 0, 0.9); else S.stamp(0, d.p.x, d.p.z, sz * 1.5, rand(0, 6), 7, 1, 0.8); } else if (Math.abs(d.p.x) > (car ? 1.08 : HW - 0.02)) { dead = true; if (!d.water) S.stamp(Math.sign(d.p.x), d.p.y, d.p.z, sz * 1.3, rand(0, 6), 7, 0, 0.9); } if (dead || d.p.z > 1.8) drops.splice(i, 1); }
      drops.forEach((d, i) => { const sp = d.v.length(); qd.setFromUnitVectors(UP, t1.copy(d.v).divideScalar(sp || 1)); DI.setMatrixAt(i, M4.compose(d.p, qd, t2.set(d.s, d.s * (1 + sp * 0.9), d.s))); DI.setColorAt(i, d.water ? SEA : RED); }); if (drops.length || DI.count) { DI.count = drops.length; DI.instanceMatrix.needsUpdate = true; DI.instanceColor.needsUpdate = true; }
    }

    // Glow points: sparks, dust, voices ----------------------------------------------------------
    const NP = 900, pp = new Float32Array(NP * 3), pcol = new Float32Array(NP * 4), ps = new Float32Array(NP), pg = new THREE.BufferGeometry(), pts = []; pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('tint', new THREE.BufferAttribute(pcol, 4)); pg.setAttribute('size', new THREE.BufferAttribute(ps, 1));
    const pm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { h: { value: 600 } }, vertexShader: 'attribute vec4 tint;attribute float size;varying vec4 c;uniform float h;void main(){c=tint;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(size*h/-p.z,1.,h*.5);}', fragmentShader: 'varying vec4 c;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);if(r>1.)discard;float a=(1.-r)*(1.-r);gl_FragColor=vec4(c.rgb*a,c.a*a);}' });
    const P = new THREE.Points(pg, pm); P.frustumCulled = false; scene.add(P);
    // o: p, v, c (HDR colour), a (how much it hides), s (size m), grow, life, drag, g (gravity), wind, move(o, dt)
    S.point = o => { if (pts.length < NP) { o.age = 0; pts.push(o); } };
    S.puff = (x, y, z, count, c, size, life) => { for (let i = 0; i < count; i++) S.point({ p: V3(x + rand(-0.1, 0.1), y + rand(-0.08, 0.12), z + rand(-0.1, 0.1)), v: V3(rand(-0.35, 0.35), rand(0.02, 0.4), rand(-0.35, 0.35)), c, a: 0.05, s: size * rand(0.5, 1), grow: size * 0.7, life: life * rand(0.6, 1.2), drag: 2.2, g: 0, wind: 1, lit: 1 }); };
    S.sparks = (x, y, z, count) => { for (let i = 0; i < count; i++) { const a = rand(0, 6.28), k = rand(0.3, 2.2); S.point({ p: V3(x, y, z), v: V3(Math.cos(a) * k, rand(-0.5, 1.3), Math.sin(a) * k), c: [9, 5.2, 1.8], a: 0, s: rand(0.006, 0.013), grow: 0, life: rand(0.4, 1.3), drag: 0.4, g: 6, bounce: 1, hot: 1 }); } };
    function points(dt) {
      const lampK = W.power * (1 - W.black); for (let i = pts.length - 1; i >= 0; i--) { const o = pts[i]; o.age += dt; if (o.age > o.life) { pts[i] = pts[pts.length - 1]; pts.pop(); continue; } const f = Math.exp(-dt * o.drag); if (o.move) o.move(o, dt); if (o.wind) { const w = W.air.at(o.p.x, o.p.z); o.v.x += w[0] * dt * 1.5 * o.wind; o.v.z += w[1] * dt * 1.5 * o.wind; } o.v.multiplyScalar(f); o.v.y -= o.g * dt; o.p.addScaledVector(o.v, dt); if (o.bounce && o.p.y < 0.01) { o.p.y = 0.01; o.v.y *= -0.4; } }
      for (let i = 0; i < pts.length; i++) { const o = pts[i], k = o.age / o.life, fade = o.hot ? 1 - k * k : Math.min(1, k * 6) * (1 - k) * (1 - k * 0.3), q = (o.lit ? 0.25 + lampK : 1) * fade; pp[i * 3] = o.p.x; pp[i * 3 + 1] = o.p.y; pp[i * 3 + 2] = o.p.z; ps[i] = o.s + (o.grow || 0) * k; pcol[i * 4] = o.c[0] * q; pcol[i * 4 + 1] = o.c[1] * q * (o.hot ? 1 - k * 0.6 : 1); pcol[i * 4 + 2] = o.c[2] * q * (o.hot ? 1 - k * 0.8 : 1); pcol[i * 4 + 3] = o.a * fade; }
      pg.setDrawRange(0, pts.length); P.visible = pts.length > 0; if (pts.length) pg.attributes.position.needsUpdate = pg.attributes.tint.needsUpdate = pg.attributes.size.needsUpdate = true; pm.uniforms.h.value = gl.domElement.height * W.cam.projectionMatrix.elements[5];
    }
    // rings on standing water
    const rings = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(G.ringGeo || (G.ringGeo = new THREE.RingGeometry(0.95, 1, 48).rotateX(-PI / 2)), new THREE.MeshBasicMaterial({ color: '#9fd8d4', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); m.visible = false; scene.add(m); return { m, t: 9 }; }); let ring = 0;

    // Events from the game ---------------------------------------------------------------------------
    const BLEED = { hinge: 1, split: 1, glutton: 1, surgeon: 1.4, couple: 0.8, centipede: 1, slip: 0.9, witness: 0.6, crawler: 0.5, long: 0.3, ceiling: 0.6 }, DUST = { office: 0.22, burnt: 0.5, hotel: 0.12 };
    // a foot came down
    S.step = (a, left) => { if (!a.fig.j) return; const f = a.fig.j[left ? 'ftL' : 'ftR']; if (!f) return; const p = f.getWorldPosition(V3()), m = a.kind === 'monster' && a.fig.monster, open = m && (a.tell == null || a.told), sz = 0.31 * (a.spec.dims && a.spec.dims.scale || 1), cell = m && open && ['long', 'split', 'ceiling'].includes(m.id) ? 6 : a.spec.barefoot ? 5 : 4, dir = a.turn ? PI + a.turn : 0; if (p.z > -0.2) return;
      a.soak = a.soak || 0; if (S.blood(p.x, p.z)) a.soak = 1; if (open && BLEED[m.id] && theme !== 'flooded') a.soak = Math.max(a.soak, 0.75 * BLEED[m.id]);
      if (a.soak > 0.06) { S.stamp(0, p.x, p.z + 0.03, sz, PI + dir, cell, 0, Math.min(1, a.soak)); a.soak *= 0.72; }
      if (theme === 'flooded') { S.spray(p.x, 0.02, p.z, 5, 0.75, 1, [0, 0.5, 0.2]); const q = rings[ring++ % rings.length]; q.t = 0; q.m.position.set(p.x, 0.012, p.z); } else if (theme !== 'lobby') S.stamp(0, p.x, p.z + 0.03, sz, PI + dir, cell, 1, 0.75);
      if (DUST[theme]) S.puff(p.x, 0.03, p.z + 0.05, theme === 'burnt' ? 3 : 1, theme === 'burnt' ? [0.02, 0.012, 0.009] : [0.013, 0.012, 0.01], DUST[theme] * 0.5, 0.9); };
    const pools2 = []; S.blood = (x, z) => pools2.some(q => (q[0] - x) ** 2 + (q[1] - z) ** 2 < q[2] * q[2]);
    S.pool = (x, z, size) => { S.stamp(0, x, z, size, rand(0, 6), 3, 0, 1); pools2.push([x, z, size * 0.24]); };
    // the mask comes off
    S.tear = a => { const f = V3(); a.fig.focus.getWorldPosition(f); S.spray(f.x, f.y, f.z, 46, 1.7, 0, [0, 0.4, 0.5]); S.pool(a.x + rand(-0.1, 0.1), a.z + 0.25, rand(0.5, 0.8)); S.stamp(0, a.x, a.z + 0.3, 1.2, rand(0, 6), 0, 0, 0.9); };
    // each frame a wounded thing drips
    S.drips = (a, dt) => { const m = a.kind === 'monster' && a.fig.monster, k = m && (a.tell == null || a.told) && BLEED[m.id]; if (!k || a.z < -9 || Math.random() > dt * 5 * k) return; const f = V3(); a.fig.focus.getWorldPosition(f); S.drip(f.x + rand(-0.1, 0.1), f.y - rand(0, 0.25), f.z); };
    S.breakLamp = i => { const l = W.lamps[i]; if (!l || l.dead) return; l.dead = true; litter.push([0, l.z, 0.95]); S.burst('glass', 0, HH - 0.2, l.z, 34, 1.3, 0.014, null, [0, -0.4, 0]); S.sparks(0, HH - 0.16, l.z, 46); G.audio.smash('glass', { x: 0, y: 2.4, z: l.z }, 0.9); G.audio.cut(); };
    // something hits the closed doors: plaster comes down in the car
    S.slam = k => { S.burst('stone', rand(-0.5, 0.5), 2.45, rand(0.2, 0.5), 12 * k, 0.5, 0.009, ['#8d8a80', '#6b685f', '#3b3a36'], [0, -0.3, 0.1]); for (let i = 0; i < 5; i++) S.puff(rand(-0.8, 0.8), 2.35, rand(0.1, 0.5), 3, [0.02, 0.0195, 0.017], 0.4, 1.8); };
    // what was left outside runs in under the doors and stays for the rest of the ride
    const seepM = G.mat('#1c0202', { roughness: 0.09, envMapIntensity: 1.3, transparent: true, alphaMap: null, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), seeps = []; { const T = atlas.clone(); T.shared = true; T.repeat.set(0.25, 0.5); T.offset.set(0.75, 0.5); seepM.alphaMap = T; if (G.STONE && G.STONE.blood) G.whenStone(() => { T.needsUpdate = true; }); T.needsUpdate = true; }
    S.seep = () => { if (seeps.length > 5) return; const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 1, 1).rotateX(-PI / 2), seepM); m.position.set(rand(-0.45, 0.45), 0.012 + seeps.length * 0.0006, 0.02); m.rotation.y = rand(0, 6); m.scale.setScalar(0.01); m.receiveShadow = true; scene.add(m); seeps.push({ m, k: 0, to: rand(1.4, 2.1) }); };
    S.clean = () => { seeps.splice(0).forEach(q => { scene.remove(q.m); q.m.geometry.dispose(); }); };

    // a new floor: old marks go, and the lower it is, the worse it looks
    S.reset = (name, p, empty) => {
      theme = name; wipe = true; queue[0].length = queue[1].length = 0; pools2.length = 0; litter.length = 0; bodies.length = 0; drops.length = 0; pts.length = 0; for (const k in pools) pools[k].o.count = pools[k].next = 0; if (prop) { root.clear(); prop = null; } W.lamps.forEach(l => { l.dead = false; }); rings.forEach(q => { q.t = 9; q.m.visible = false; });
      W.stains.prints.value.set(...({ hotel: [0.3, 1], office: [0.28, 0.9], ward: [0.3, 0.12], burnt: [0.55, 1], flooded: [0.2, 0.05], lobby: [0, 1] }[name])); if (name === 'lobby') return; place(name, [-4.15, -6.4, -7.3][Math.random() * 3 | 0], Math.random() < 0.5 ? -1 : 1);
      if (empty) return;
      // someone has been here before: a lamp or a window lies in the way
      if (Math.random() < { hotel: 0.35, office: 0.5, ward: 0.65, flooded: 0.45, burnt: 0.6 }[name]) for (let i = Math.random() < 0.4 ? 2 : 1; i--;) { const x = rand(-0.3, 0.3), z = rand(-7.5, -1.3); litter.push([x, z, 0.7]); S.burst('glass', x, 0.05, z, 26, 0.75, 0.017); quiet = 1.6; }
      const n = Math.floor(p * 5 + Math.random() * 1.6); for (let i = 0; i < n; i++) { const z = rand(-11, -1), q = Math.random(); if (q < 0.4) { const s = Math.random() < 0.5 ? -1 : 1; S.stamp(s, rand(0.5, 1.6), z, rand(0.7, 1.5), rand(0, 6), Math.random() < 0.6 ? 0 : 1, 0, rand(0.6, 1)); } else if (q < 0.7) { const x = rand(-0.7, 0.7); for (let k = 0; k < 4; k++) S.stamp(0, x + k * 0.05, z - k * 0.42, 0.75, PI / 4 + rand(-0.1, 0.1), 2, 0, rand(0.5, 0.9)); } else S.pool(rand(-0.9, 0.9), z, rand(0.9, 1.9)); }
    };
    S.near = a => { if (!prop || prop.broken || Math.abs(a.z - prop.z) > 0.32 || a.speed < 0.5) return; const m = a.kind === 'monster', open = m && (a.tell == null || a.told); if (open || a.run) S.smash(prop.side * -0.7, 2.2 + a.speed * 0.4); };
    S.step2 = dt => { quiet -= dt; skid -= dt; physics(dt, W.actors || []); wet(dt); points(dt); rings.forEach(q => { if (q.t > 1.2) { q.m.visible = false; return; } q.t += dt; q.m.visible = true; q.m.scale.setScalar(0.05 + q.t * 0.42); q.m.material.opacity = 0.16 * Math.max(0, 1 - q.t / 1.2); }); seeps.forEach(q => { q.k += (1 - q.k) * dt * 0.5; q.m.scale.setScalar(q.to * q.k + 0.01); }); };
    S.rehearse = () => { S.breakLamp(1); S.slam(1); S.spray(0, 1.2, -1, 24, 1, 0); S.spray(0, 1.2, -1.4, 24, 1, 1); S.seep(); S.drip(0, 1, -1); S.smash(1, 1); S.step2(0.016); S.step2(0.016); }; // one of everything, so nothing is seen for the first time in a ride
    S.targets = { floorRT, wallRT, atlas, queue };
    S.stats = () => ({ bodies: bodies.length, awake: bodies.filter(b => !b.sleep).length, drops: drops.length, points: pts.length, low: bodies.reduce((m, b) => Math.min(m, b.p.y), 9), wide: bodies.reduce((m, b) => Math.max(m, Math.abs(b.p.x)), 0), prop });
  };
})();
