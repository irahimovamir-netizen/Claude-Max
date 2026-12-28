// Air. A small fluid simulation of the wind in the hall (seen from above, x by z)
// carries smoke, dust, litter, curtains and hanging lamps. The smoke is then drawn
// as a real volume: rays march through it and pick up lamp light, sun and shadows.
(function () {
  const G = window.G, X0 = -1.35, SX = 2.7, Z0 = 1.2, SZ = 16.4, NX = 16, NZ = 84, N = NX * NZ, CX = SX / NX, CZ = SZ / NZ, half = THREE.DataUtils.toHalfFloat;
  // k thickness, layers [even, along the floor, under the ceiling], wind m/s, gusts, colour of the smoke, what drifts in it
  const AIR = {
    hotel: { k: 0.13, lay: [0.75, 0.3, 0.35], wind: 0.16, gust: 0.7, tint: '#d9c6a4', dust: 'gold' },
    office: { k: 0.12, lay: [0.7, 0.7, 0.2], wind: 0.22, gust: 1.1, tint: '#b4c0cf', dust: 'pale' },
    ward: { k: 0.17, lay: [0.45, 2.0, 0.1], wind: 0.14, gust: 0.8, tint: '#b7cfc2', dust: 'pale' },
    flooded: { k: 0.24, lay: [0.35, 2.6, 0], wind: 0.2, gust: 1.2, tint: '#9fc2c4', dust: 'drip' },
    burnt: { k: 0.36, lay: [0.4, 0.35, 1.9], wind: 0.34, gust: 1.5, tint: '#8d7a6c', dust: 'ash' },
    lobby: { k: 0.12, lay: [0.8, 0.2, 0], wind: 0.12, gust: 0.4, tint: '#ffe8c4', dust: 'gold' },
  };

  function noise3() { // tiling 3D noise, 40 cubed
    const n = 40, r = G.rng(77), lat = {}, d = new Uint8Array(n * n * n), get = p => lat[p] || (lat[p] = Float32Array.from({ length: p * p * p }, r)), s = t => t * t * (3 - 2 * t);
    const v = (x, y, z, p) => { const L = get(p), i = x | 0, j = y | 0, k = z | 0, a = s(x - i), b = s(y - j), c = s(z - k), q = (e, f, g) => L[((k + g) % p * p + (j + f) % p) * p + (i + e) % p], m = (A, B, t) => A + (B - A) * t; return m(m(m(q(0, 0, 0), q(1, 0, 0), a), m(q(0, 1, 0), q(1, 1, 0), a), b), m(m(q(0, 0, 1), q(1, 0, 1), a), m(q(0, 1, 1), q(1, 1, 1), a), b), c); };
    for (let z = 0, o = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = x / n, b = y / n, c = z / n; d[o++] = 255 * (v(a * 4, b * 4, c * 4, 4) * 0.52 + v(a * 8, b * 8, c * 8, 8) * 0.29 + v(a * 18, b * 18, c * 18, 18) * 0.19); }
    const t = new THREE.Data3DTexture(d, n, n, n); t.format = THREE.RedFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
  }

  G.Air = function (W) {
    const S = this, F = () => new Float32Array(N); let u = F(), w = F(), d = F(), ox = F(), oz = F(), a0 = F(), a1 = F(), p = F(); const div = F();
    let cfg = AIR.hotel, scroll = 0, gust = 0, gustT = 4, gustV = 0, lastDoor = 0;
    const tex = () => { const t = new THREE.DataTexture(new Uint16Array(N * 4), NX, NZ, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }, smokeT = tex(), windT = tex();
    const at = (f, x, z) => { let i = (x - X0) / CX - 0.5, k = (Z0 - z) / CZ - 0.5; i = i < 0 ? 0 : i > NX - 1.001 ? NX - 1.001 : i; k = k < 0 ? 0 : k > NZ - 1.001 ? NZ - 1.001 : k; const a = i | 0, b = k | 0, s = i - a, t = k - b, o = b * NX + a; return (f[o] * (1 - s) + f[o + 1] * s) * (1 - t) + (f[o + NX] * (1 - s) + f[o + NX + 1] * s) * t; };
    const mean = z => z < 0 ? (cfg.wind + gust) * S.flow : 0; S.flow = 1; // the draught along the hall, towards the lift
    // wind at a place: [across, along]
    S.at = (x, z) => [at(u, x, z), at(w, x, z) + mean(z)]; G.windAt = S.at;
    // push the air: a soft ball of radius r moved at (vx, vz), leaving `smoke` behind
    S.push = (x, z, r, vx, vz, amount, smoke) => { const i0 = Math.max(0, ((x - r * 2 - X0) / CX) | 0), i1 = Math.min(NX - 1, ((x + r * 2 - X0) / CX) | 0), k0 = Math.max(0, ((Z0 - z - r * 2) / CZ) | 0), k1 = Math.min(NZ - 1, ((Z0 - z + r * 2) / CZ) | 0); for (let k = k0; k <= k1; k++) for (let i = i0; i <= i1; i++) { const dx = X0 + (i + 0.5) * CX - x, dz = Z0 - (k + 0.5) * CZ - z, g = Math.exp(-(dx * dx + dz * dz) / (r * r)), o = k * NX + i, m = Math.min(1, amount * g); u[o] += (vx - u[o]) * m; w[o] += (vz - w[o]) * m; if (smoke) d[o] = Math.min(5, d[o] + smoke * g); } };
    // a burst: air thrown outwards from a point
    S.blast = (x, z, power, smoke) => { for (let k = 0; k < NZ; k++) for (let i = 0; i < NX; i++) { const dx = X0 + (i + 0.5) * CX - x, dz = Z0 - (k + 0.5) * CZ - z, l = Math.hypot(dx, dz) + 0.05; if (l > 2.2) continue; const g = Math.exp(-l * l / 0.6), o = k * NX + i; u[o] += dx / l * power * g; w[o] += dz / l * power * g; if (smoke) d[o] = Math.min(6, d[o] + smoke * g); } };
    const advect = (f, dt) => { for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) { const x = X0 + (i + 0.5) * CX, z = Z0 - (k + 0.5) * CZ; a0[o] = at(f, x - u[o] * dt, z - (w[o] + mean(z)) * dt); } const t = a0; a0 = f; return t; };
    const KD = Math.round(Z0 / CZ); // the row where the lift doors stand

    S.set = name => { cfg = AIR[name]; const r = G.rng(name.length * 31); u.fill(0); w.fill(0); ox.fill(0); oz.fill(0); p.fill(0); for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) d[o] = k < KD ? 0 : 0.7 + G.fbm(i / NX, k / NZ * 4, 4, 3) * 0.7; gust = 0; gustT = 2 + r() * 3; V.k.value = cfg.k; V.lay.value.set(...cfg.lay); V.tint.value.set(cfg.tint); seed(); };

    S.step = (dt, t, actors) => {
      if (dt <= 0) return; dt = Math.min(dt, 0.05); const door = W.doorK;
      // gusts come and go
      gustT -= dt; if (gustT < 0) { gustV = gustV > 0 ? 0 : cfg.gust * (0.4 + Math.random() * 0.6); gustT = gustV ? 0.8 + Math.random() * 1.4 : 3 + Math.random() * 6; } gust += (gustV - gust) * Math.min(1, dt * 1.6); S.level = (cfg.wind + gust) * 0.6;
      // the doors move air as they open and shut
      const dd = (door - lastDoor) / dt; lastDoor = door; if (Math.abs(dd) > 0.1) { S.push(0, -0.5, 0.7, 0, dd > 0 ? -0.9 : 0.5, dt * 8); if (dd < 0) { S.push(-0.5, -0.3, 0.4, -0.8, -0.6, dt * 6); S.push(0.5, -0.3, 0.4, 0.8, -0.6, dt * 6); } }
      W.sideDoors.forEach(q => { const v = q.open - (q.was || 0); q.was = q.open; if (Math.abs(v) > 0.001) S.push(q.s * 0.95, q.z, 0.5, -q.s * v / dt * 0.7, 0, 0.5, Math.abs(v) * 0.9); });
      // everyone who walks drags air behind them
      actors.forEach(a => { if (a.gone || a.wait > 0) { a.ax = null; return; } const r = a.fig.root.position; if (a.ax != null) { const vx = (r.x - a.ax) / dt, vz = (r.z - a.az) / dt; if (Math.abs(vz) < 9) S.push(r.x, r.z, 0.34, vx + Math.sin(a.phase) * 0.25, vz * 1.1, dt * 9, a.kind === 'monster' ? (a.fig.monster.dark ? 2.4 : 0.35) * dt : 0); } a.ax = r.x; a.az = r.z; });
      if (cfg === AIR.burnt) for (let i = 0; i < 4; i++) S.push(Math.sin(i * 2.6) * 0.9, -2.6 - i * 2.7, 0.3, Math.sin(t * 1.3 + i * 2) * 0.3, Math.cos(t * 0.9 + i) * 0.2, dt * 2, dt * 0.9);
      // swirl, so nothing ever quite settles
      for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) { const a = i / NX * 6.28, b = k / NZ * 31; u[o] += Math.sin(b + t * 0.5) * Math.sin(a) * dt * (0.07 + gust * 0.25); w[o] += Math.cos(b * 0.7 - t * 0.4) * Math.cos(a) * dt * (0.06 + gust * 0.2); }
      u = advect(u, dt); w = advect(w, dt);
      // walls stop it; the lift doors stop it when they are shut
      for (let k = 0; k < NZ; k++) { u[k * NX] *= 0.15; u[k * NX + NX - 1] *= 0.15; } for (let i = 0; i < NX; i++) { w[i] = 0; const o = KD * NX + i, x = Math.abs(X0 + (i + 0.5) * CX), f = x < 0.76 * door ? 1 : 0; w[o] *= f; w[o - NX] *= f; }
      // pressure: what flows into a cell has to flow out of it
      for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) div[o] = ((i < NX - 1 ? u[o + 1] : 0) - (i ? u[o - 1] : 0)) / (2 * CX) - ((k < NZ - 1 ? w[o + NX] : w[o]) - (k ? w[o - NX] : 0)) / (2 * CZ);
      const ix = 1 / (CX * CX), iz = 1 / (CZ * CZ), sm = 1 / (2 * ix + 2 * iz);
      for (let n = 0; n < 14; n++) for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) p[o] = ((p[i ? o - 1 : o] + p[i < NX - 1 ? o + 1 : o]) * ix + (p[k ? o - NX : o] + (k < NZ - 1 ? p[o + NX] : 0)) * iz - div[o]) * sm;
      const damp = Math.exp(-dt * 0.55);
      for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) { u[o] = (u[o] - (p[i < NX - 1 ? o + 1 : o] - p[i ? o - 1 : o]) / (2 * CX)) * damp; w[o] = (w[o] + ((k < NZ - 1 ? p[o + NX] : 0) - p[k ? o - NX : o]) / (2 * CZ)) * damp; }
      // carry the smoke, and carry the pattern inside it
      d = advect(d, dt); ox = advect(ox, dt); oz = advect(oz, dt); scroll += (cfg.wind + gust) * dt; const back = Math.exp(-dt * 0.22);
      const A = smokeT.image.data, B = windT.image.data;
      for (let k = 0, o = 0; k < NZ; k++) for (let i = 0; i < NX; i++, o++) { const inCar = k < KD, want = inCar ? 0 : 1; d[o] += (want - d[o]) * dt * (inCar ? 0.9 : 0.16); ox[o] = (ox[o] + u[o] * dt) * back; oz[o] = (oz[o] + w[o] * dt) * back; const q = o * 4, z = Z0 - (k + 0.5) * CZ; A[q] = half(d[o]); A[q + 1] = half(ox[o]); A[q + 2] = half(oz[o]); B[q] = half(u[o]); B[q + 1] = half(w[o] + mean(z)); }
      smokeT.needsUpdate = windT.needsUpdate = true; V.scroll.value = scroll; wind.t.value = t; motes(dt, t);
    };

    // Loose things and cloth feel the wind on the GPU ---------------------------
    const wind = S.uniforms = { wind: { value: windT }, t: { value: 0 } };
    const hook = (m, body) => { m.onBeforeCompile = s => { s.uniforms.windTex = wind.wind; s.uniforms.windT = wind.t; s.vertexShader = 'uniform sampler2D windTex;uniform float windT;vec2 windAt(vec3 q){return texture2D(windTex,vec2((q.x+1.35)/2.7,(1.2-q.z)/16.4)).xy;}\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + body); }; m.customProgramCacheKey = () => body; m.needsUpdate = true; };
    S.loose = (m, k) => hook(m, `{vec3 q=instanceMatrix[3].xyz;vec2 v=windAt(q);float f=length(v),a=windT*(7.+f*5.)+q.x*31.+q.z*17.,g=smoothstep(.25,1.7,f)*${k.toFixed(2)};transformed.y+=g*(.35+.65*abs(sin(a)))*(.25+abs(position.x)+abs(position.z))*.9;transformed.x+=g*sin(a*.7)*.35;transformed.z+=g*cos(a*.5)*.35;}`);
    S.cloth = m => hook(m, `{vec3 q=(modelMatrix*vec4(position,1.)).xyz;vec2 v=windAt(vec3(q.x-.25,q.y,q.z));float f=.12+length(v),h=pow(1.-uv.y,1.4);transformed.z+=h*f*(.13+.07*sin(windT*2.3+q.z*5.+uv.y*4.));transformed.x+=h*f*.05*sin(windT*1.7+uv.y*6.);}`);

    // Things you can see in the air ---------------------------------------------
    const M = 420, mp = new Float32Array(M * 3), mc = new Float32Array(M * 3), ms = Array.from({ length: M }, () => [Math.random(), Math.random() * 6.3]), mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.BufferAttribute(mp, 3)); mg.setAttribute('color', new THREE.BufferAttribute(mc, 3));
    const dot = G.tex(G.canvas(32, 32, c => { const g = c.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, '#fff'); g.addColorStop(0.35, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 32, 32); }));
    const mm = new THREE.PointsMaterial({ size: 0.016, map: dot, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), pts = S.points = new THREE.Points(mg, mm); pts.frustumCulled = false; W.hall.add(pts);
    const place = i => { mp[i * 3] = (Math.random() * 2 - 1) * 1.28; mp[i * 3 + 1] = Math.random() * 2.5; mp[i * 3 + 2] = -0.3 - Math.pow(Math.random(), 1.3) * 12; }, seed = () => { for (let i = 0; i < M; i++) place(i); };
    // is this point in one of the window beams?
    S.inSun = (x, y, z) => { const s = W.sun; if (!s || !s.base) return 0; const D = s.dir; if (W.theme === 'lobby') { const q = (-9 - z) / D.z, Y = y + D.y * q; return Y < 2.6 && Math.abs(x + D.x * q) < 1.3 ? 1 : 0; } if (!s.tall.visible) return 0; const q = (1.35 - x) / D.x, Y = y + D.y * q, Z = z + D.z * q; return Math.abs(Y - 1.36) < 0.84 && (Math.abs(Z + 5.1) < 0.66 || Math.abs(Z + 8.5) < 0.66) ? 1 : 0; };
    function motes(dt, t) {
      const kind = cfg.dust, L = W.lamps, sc = W.sun.light, base = kind === 'drip' ? [0.5, 0.75, 0.8] : kind === 'gold' ? [1, 0.8, 0.5] : [0.8, 0.9, 1];
      for (let i = 0; i < M; i++) { const o = i * 3, s = ms[i], x = mp[o], z = mp[o + 2], drip = kind === 'drip' && i < 50, ember = kind === 'ash' && i % 3 === 0; let y = mp[o + 1];
        const vx = at(u, x, z), vz = at(w, x, z) + mean(z);
        if (drip) y -= dt * 4.2; else { mp[o] = x + (vx + Math.sin(t * 0.7 + s[1]) * 0.05) * dt; mp[o + 2] = z + (vz + Math.cos(t * 0.5 + s[1] * 2) * 0.04) * dt; y += (ember ? 0.22 + s[0] * 0.3 : -0.02 - s[0] * 0.03 + Math.sin(t + s[1]) * 0.03) * dt; }
        if (y < 0.01 || y > 2.58 || Math.abs(mp[o]) > 1.33 || mp[o + 2] > 0.5) { place(i); y = drip ? 2.55 : ember ? 0.05 : mp[o + 1]; if (!drip && Math.random() < 0.7) mp[o + 2] -= 1; } mp[o + 1] = y;
        let r = 0, g = 0, b = 0; for (let j = 0; j < 3; j++) { const c = L[j].m.color, q = 0.22 / (0.35 + (x * x + (y - 2.4) * (y - 2.4) + (z - L[j].z) * (z - L[j].z))); r += c.r * q; g += c.g * q; b += c.b * q; }
        if (S.inSun(x, y, z)) { const q = Math.min(1.6, W.sun.base * 0.13); r += sc.color.r * q; g += sc.color.g * q; b += sc.color.b * q; }
        const tw = 0.55 + 0.45 * Math.sin(t * 2.2 * (0.4 + s[0]) + s[1]); if (ember) { const f = Math.max(0, 1 - y / 2.4) * (0.5 + 0.5 * Math.sin(t * 7 + s[1])) * 1.5; mc[o] = 1.6 * f; mc[o + 1] = 0.5 * f; mc[o + 2] = 0.09 * f; } else { mc[o] = r * base[0] * tw; mc[o + 1] = g * base[1] * tw; mc[o + 2] = b * base[2] * tw; } }
      mg.attributes.position.needsUpdate = mg.attributes.color.needsUpdate = true;
    }

    // The volume ------------------------------------------------------------------
    const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true; const v3 = () => new THREE.Vector3(), many = (n, f) => Array.from({ length: n }, f);
    const V = S.vol = { depth: { value: null }, smoke: { value: smokeT }, noise: { value: noise3() }, sunMap: { value: white }, spotMap: { value: white }, sunM: { value: new THREE.Matrix4() }, spotM: { value: new THREE.Matrix4() }, sunC: { value: v3() }, sunD: { value: v3() }, lampC: { value: many(4, v3) }, lampZ: { value: many(4, () => 0) }, spotX: { value: 0 }, inv: { value: new THREE.Matrix4() }, eye: { value: v3() }, scroll: { value: 0 }, k: { value: 0.1 }, lay: { value: v3() }, tint: { value: new THREE.Color() }, car: { value: 0 }, amb: { value: v3() }, lob: { value: 0 }, fr: { value: 0 }, fade: { value: 1 } };
    const mat = S.mat = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: V, defines: { STEPS: 28, FINE: 1 }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `
      precision highp sampler3D;varying vec2 u;uniform sampler2D depth,smoke,sunMap,spotMap;uniform sampler3D noise;uniform mat4 sunM,spotM,inv;uniform vec3 sunC,sunD,lampC[4],eye,lay,tint,amb;uniform float lampZ[4],spotX,scroll,k,car,lob,fr,fade;
      #include <packing>
      float lit(sampler2D m,mat4 M,vec3 p,float outside){vec4 q=M*vec4(p,1.);q.xyz/=q.w;if(q.w<=0.||any(lessThan(q.xyz,vec3(0.)))||any(greaterThan(q.xyz,vec3(1.))))return outside;return step(q.z-.002,unpackRGBAToDepth(texture2D(m,q.xy)));}
      float dens(vec3 p){if(p.z<-15.||p.z>1.1||abs(p.x)>1.36||p.y>2.62||p.y<0.)return 0.;vec4 s=texture2D(smoke,vec2((p.x+1.35)/2.7,(1.2-p.z)/16.4));
        vec3 q=vec3(p.x-s.y,p.y,p.z-s.z-scroll)*vec3(.36,.42,.3);q.y-=scroll*.03;float n=texture(noise,q).r;
        #ifdef FINE
        n=n*.68+texture(noise,q*2.7+vec3(.3,scroll*.05,.7)).r*.32;
        #endif
        float h=lay.x+lay.y*exp(-p.y*3.4)+lay.z*smoothstep(1.25,2.5,p.y);return s.x*h*smoothstep(.34,.66,n)*1.7;}
      void main(){float z=texture2D(depth,u).x;vec4 e=inv*vec4(u*2.-1.,z*2.-1.,1.);vec3 end=e.xyz/e.w,dir=end-eye;float len=length(dir);dir/=len;
        float a=.35,b=min(len,17.);if(dir.z>-.05){gl_FragColor=vec4(0.,0.,0.,1.);return;}
        float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+fr*.618034),st=(b-a)/float(STEPS),T=1.;vec3 S=vec3(0.);if(b<=a){gl_FragColor=vec4(0.,0.,0.,1.);return;}
        float mu=dot(dir,sunD),ph=.35+.65*pow(max(0.,mu*.5+.5),4.)*2.2;
        for(int i=0;i<STEPS;i++){vec3 p=eye+dir*(a+st*(float(i)+j));float d=dens(p);if(d<.004)continue;float x=d*k*st;vec3 L=amb;
          for(int l=0;l<4;l++){vec3 r=p-vec3(0.,2.45,lampZ[l]);float I=1./(.28+dot(r,r));if(l==1)I*=.25+.75*lit(spotMap,spotM,p,1.);L+=lampC[l]*I;}
          float s=1.;if(sunC.r>.001){if(lob>.5){vec3 g=p+sunD*((-9.-p.z)/sunD.z);s=g.y<2.6&&abs(g.x)<1.32?1.:0.;}if(s>0.)s*=lit(sunMap,sunM,p,0.);L+=sunC*s*ph;}
          L+=vec3(.9,1.,.8)*car/(.8+dot(p-vec3(0.,2.1,.9),p-vec3(0.,2.1,.9))*1.6);
          float A=1.-exp(-x);S+=T*A*L*tint;T*=1.-A;if(T<.02)break;}
        gl_FragColor=vec4(S*fade,mix(1.,T,fade));}` });
    S.prepare = (cam, depth) => {
      V.depth.value = depth; V.inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); V.eye.value.copy(cam.position); V.fr.value = (V.fr.value + 1) % 64;
      const l = W.sun.light, s = W.spots[1]; V.sunMap.value = l.shadow.map ? l.shadow.map.texture : white; V.sunM.value.copy(l.shadow.matrix); V.sunC.value.set(l.color.r, l.color.g, l.color.b).multiplyScalar(l.intensity * 0.16); V.sunD.value.copy(W.sun.dir); V.lob.value = W.theme === 'lobby' ? 1 : 0;
      V.spotMap.value = s.shadow.map && s.intensity ? s.shadow.map.texture : white; V.spotM.value.copy(s.shadow.matrix);
      W.lamps.forEach((q, i) => { V.lampZ.value[i] = q.z; V.lampC.value[i].set(q.m.color.r, q.m.color.g, q.m.color.b).multiplyScalar(0.36); }); V.car.value = 0.5 * W.carDim * W.doorK * (W.theme === 'lobby' ? 0 : 1); const c = W.lampColor, a = 0.05 * (1 - W.black) * W.power + 0.012; V.amb.value.set(c.r * a, c.g * a, c.b * a);
    };
    S.quality = n => { const st = [9, 16, 28][n]; if (mat.defines.STEPS !== st) { mat.defines.STEPS = st; if (n) mat.defines.FINE = 1; else delete mat.defines.FINE; mat.needsUpdate = true; } S.scale = [0.3, 0.4, 0.5][n]; mg.setDrawRange(0, [140, 280, M][n]); };
    S.quality(2);
  };
})();
