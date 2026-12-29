// Bodies and clothes: one skin of cloth grown over the joints, with folds where cloth folds,
// real weave, and dust, soot or water climbing up from whatever floor they walked on.
(function () {
  const G = window.G, PI = Math.PI, { sin, cos, exp, abs, max, min, sqrt, pow, hypot, atan2 } = Math, sm = (a, b, x) => { const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, bump = (x, c, s) => exp(-((x - c) / s) * ((x - c) / s));
  // --- Cloth ------------------------------------------------------------------
  const TILE = { wool: 0.075, cotton: 0.06, knit: 0.085, canvas: 0.07, lace: 0.13, terry: 0.05, denim: 0.032, linen: 0.09 }, fab = {};
  const grey = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); grey.needsUpdate = true;
  for (const k in G.FABRIC || {}) { const t = fab[k] = { value: grey }, im = new Image(); G.loads.push(im); im.onload = () => { const x = new THREE.CanvasTexture(G.canvas(im.width, im.height, c => c.drawImage(im, 0, 0))); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = 8; x.shared = true; t.value = x; }; im.src = G.FABRIC[k]; }
  G.floorDirt = { uWetH: { value: 0 }, uDirtH: { value: 0.18 }, uDirtC: { value: new THREE.Color('#4a3a2a') }, uDirtK: { value: 0.35 } };
  G.setDirt = th => { const D = G.floorDirt, q = { hotel: [0, 0.14, '#6b5538', 0.22], office: [0, 0.16, '#77746a', 0.25], ward: [0, 0.14, '#5c6257', 0.25], flooded: [0.5, 0.42, '#1c2420', 0.5], burnt: [0, 0.85, '#0c0a09', 0.75], lobby: [0, 0.1, '#6b5538', 0.15] }[th] || [0, 0.14, '#5a4a38', 0.25]; D.uWetH.value = q[0]; D.uDirtH.value = q[1]; D.uDirtC.value.set(q[2]); D.uDirtK.value = q[3]; };
  G.garment = function (color, kind, o) {
    kind = kind || 'cotton'; o = Object.assign({}, o); const pic = o.pic, relief = o.relief; delete o.pic; delete o.relief; // pic: cloth cut from a photographed garment; relief: its seams, buttons and folds stand out
    const m = G.mat(color, Object.assign({ roughness: 0.93, envMapIntensity: 0.16 }, o)); m.defines = Object.assign(m.defines || {}, { FAB: 1 }); if (pic) m.defines.PIC = 1; if (relief) m.defines.RELIEF = 1; const U = Object.assign({ uFab: fab[kind] || { value: grey }, uTile: { value: 1 / (TILE[kind] || 0.06) }, uPic: { value: pic ? pic.tex : null }, uPicK: { value: pic ? 1 / pic.size : 1 } }, G.floorDirt);
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec3 cloth;varying vec3 vCl;varying vec3 vWp;\nvoid main() {\n vCl=cloth;').replace('#include <project_vertex>', '#include <project_vertex>\n vWp=(modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform sampler2D uFab;
#ifdef PIC
uniform sampler2D uPic;uniform float uPicK;
#endif
uniform float uTile,uWetH,uDirtH,uDirtK;uniform vec3 uDirtC;varying vec3 vCl;varying vec3 vWp; float gWet; float cn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+vec2(1,1),vec2(127.1,311.7))))*43758.5);return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}\nvoid main() {`)
        .replace('#include <map_fragment>', `#include <map_fragment>
#ifdef PIC
 diffuseColor.rgb*=texture2D(uPic,vCl.xy*uPicK).rgb;
#endif
 {float w=texture2D(uFab,vCl.xy*uTile).r*2.; diffuseColor.rgb*=mix(1.,w,.55)*mix(.52,1.,vCl.z); float n=cn(vCl.xy*9.)*.6+cn(vCl.xy*27.)*.4; diffuseColor.rgb*=.9+.2*n; float d=uDirtK*smoothstep(uDirtH*(1.1+n),0.,vWp.y)*(.45+n); diffuseColor.rgb=mix(diffuseColor.rgb,uDirtC*.55,clamp(d,0.,.85)); gWet=uWetH>0.?smoothstep(uWetH*(.8+.5*n)+.04,uWetH*(.8+.5*n)-.06,vWp.y):0.; diffuseColor.rgb*=mix(1.,.42,gWet);}`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(roughnessFactor,.34,gWet);')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
 {vec2 q=vCl.xy*uTile;float e=.006;float a=texture2D(uFab,q).r;vec2 g=vec2(a-texture2D(uFab,q+vec2(e,0.)).r,a-texture2D(uFab,q+vec2(0.,e)).r); vec3 dx=dFdx(vWp),dy=dFdy(vWp);vec2 qx=dFdx(q),qy=dFdy(q);float fade=clamp(1.-length(fwidth(q))*2.2,0.,1.); vec3 T=normalize(dx*qy.y-dy*qx.y+1e-9),B=normalize(dy*qx.x-dx*qy.x+1e-9); vec3 off=mat3(viewMatrix)*(T*g.x+B*g.y)*sign(qx.x*qy.y-qy.x*qx.y); normal=normalize(normal+off*2.4*fade);
#ifdef RELIEF
 vec2 mx=dFdx(vMapUv),my=dFdy(vMapUv);vec3 Tm=normalize(dx*my.y-dy*mx.y+1e-9),Bm=normalize(dy*mx.x-dx*my.x+1e-9);float ms=sign(mx.x*my.y-my.x*mx.y);vec3 L3=vec3(.3,.59,.11);vec2 me=vec2(1./900.,1./450.);float m0=dot(texture2D(map,vMapUv).rgb,L3);vec2 mg=vec2(m0-dot(texture2D(map,vMapUv+vec2(me.x,0.)).rgb,L3),m0-dot(texture2D(map,vMapUv+vec2(0.,me.y)).rgb,L3))/(.1+m0);normal=normalize(normal+mat3(viewMatrix)*(Tm*mg.x+Bm*mg.y)*ms*1.1);
#endif
}`); };
    m.customProgramCacheKey = () => 'cloth'; return m;
  };

  // --- Growing a body -----------------------------------------------------------
  const cache = {}; const ARM = 0.62; // arms are grown held away from the body
  const cap = (a, b, r1, r2) => G.bone(a, b, r1, r2), egg = G.egg;
  function measure(s, d) { const fem = s.female ? 1 : 0, W = d.w, tl = d.torso, al = d.arm / 2, ll = (d.leg - 0.07) / 2; return { fem, W, tl, al, ll, q: d.limb, b: d.belly, sx: 0.163 * W - fem * 0.016, sy: 0.04 + tl * 0.85, hx: 0.082 * W, k: tl / 0.5 }; }
  const along = (p, sgn, M) => { const x = p[0] * sgn - M.sx, y = p[1] - M.sy, s = x * sin(ARM) - y * cos(ARM), u = x * cos(ARM) + y * sin(ARM); return [s, u]; }; // distance down the arm, and out from it
  const armPt = (M, sgn, s) => [sgn * (M.sx + sin(ARM) * s), M.sy - cos(ARM) * s, 0];
  // the smallest smooth union, skipping parts that are far away
  const union = (parts, k) => (x, y, z) => { let d = 9; for (let i = 0; i < parts.length; i++) d = G.smin(d, parts[i](x, y, z), k); return d; };
  function torsoParts(M, puff) {
    const { W, k, b, fem, sx, sy, tl } = M, y0 = 0.04, P = [egg([0, y0 + 0.33 * k, -0.004], [0.148 * W + puff, 0.17 * k, 0.098 + puff]), egg([0, y0 + 0.12 * k, 0], [(0.132 - fem * 0.012) * W + puff, 0.19 * k, 0.088 + puff]), egg([0, 0.0, -0.006], [(0.15 + fem * 0.006) * W + puff, 0.13, 0.1 + puff])];
    for (const x of [-1, 1]) { P.push(cap([0, y0 + tl * 0.965, -0.012], [x * sx * 0.9, sy - 0.016, -0.006], 0.036 + puff * 0.7, 0.044 * M.q + puff * 0.8)); if (fem) P.push(egg([x * 0.064, y0 + 0.31 * k, 0.066], [0.058 + puff, 0.06 + puff, 0.048 + puff])); else P.push(egg([x * 0.066 * W, y0 + 0.345 * k, 0.052], [0.072 + puff, 0.06 + puff, 0.045 + puff])); P.push(egg([x * 0.075 * W, y0 + 0.36 * k, -0.06], [0.066 + puff, 0.09, 0.04 + puff])); }
    if (b) P.push(egg([0, y0 + 0.11 * k, 0.02 + 0.06 * b], [0.13 * W + 0.12 * b, 0.15 + 0.05 * b, 0.09 + 0.16 * b])); if (M.preg) P.push(egg([0, 0.17, 0.082], [0.128, 0.148, 0.135])); return P;
  }
  const foldsTop = (M, stiff) => (x, y, z) => { // cloth hangs from the shoulders, bunches at the waist and breaks at the elbow
    const sg = x < 0 ? -1 : 1, [s, u] = along([x, y], sg, M), A = 1 - stiff * 0.6; if (s > 0.05 && u > -0.09) { const a = atan2(z, u), E = M.al; return A * (0.0042 * bump(s, E, 0.065) * cos((s - E) * 175 + 1.3 * cos(a)) * (0.55 + 0.45 * cos(a + PI)) + 0.0022 * sin(s * 62 + a * 2 + sg) * sm(0.05, 0.12, s) + 0.0036 * bump(s, 0.09, 0.045) * cos(s * 120 + a * 1.5) * (0.5 - 0.5 * cos(a))); }
    const a = atan2(x, z), w = 1 - sm(0.03, 0.1, s); return A * w * (0.0032 * sin(abs(x) * 58 + y * 46 + 1.4 * sin(y * 17 + sg)) * sm(0.02, 0.13, abs(x)) * sm(0.1, 0.24, y) + 0.0046 * bump(y, 0.075, 0.065) * cos(y * 128 + 1.6 * sin(a * 3 + 0.7) + a) + 0.0024 * sin(a * 9 + y * 11) * (1 - sm(0.02, 0.2, y)));
  };
  const foldsLegs = (M, len) => (x, y, z) => { const sg = x < 0 ? -1 : 1, a = atan2(z, x - sg * M.hx), K = -0.02 - M.ll, bot = -len; return 0.0046 * bump(y, K, 0.07) * cos((y - K) * 150 + 1.2 * sin(a)) * (0.6 - 0.4 * sin(a)) + 0.0062 * bump(y, bot + 0.055, 0.065) * cos(y * 145 + 1.3 * cos(a + sg)) + 0.0035 * bump(y, -0.09, 0.06) * cos(abs(x) * 95 + y * 80) * sm(0, 0.05, z) + 0.0017 * sin(y * 34 + a * 2); };
  function wrapMesh(g, M, o) { // bones and weights, metric cloth coordinates, and hollows that hold shadow
    const p = g.attributes.position, n = p.count, si = new Uint8Array(n * 4), sw = new Float32Array(n * 4), cl = new Float32Array(n * 3), uv = new Float32Array(n * 2), arm = new Float32Array(n);
    for (let i = 0; i < n; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), sg = x < 0 ? -1 : 1, R = sg > 0 ? 0 : 1; let w = [];
      if (o.legs) { const kn = sm(0.045, -0.045, y + 0.02 + M.ll), th = sm(0.05, -0.09, y + 0.02) * sm(-0.004, 0.03, abs(x)); w = [[0, 1 - th], [6 + R * 2, th * (1 - kn)], [7 + R * 2, th * kn]]; cl[i * 3] = atan2(x - sg * M.hx, z) * 0.075; cl[i * 3 + 1] = y; arm[i] = 0; }
      else { const [s, u] = along([x, y], sg, M), a = o.arms ? 1 : sm(-0.035, 0.055, s) * sm(-0.115, -0.05, u), e = sm(-0.045, 0.045, s - M.al), sp = sm(-0.03, 0.13, y); w = [[2 + R * 2, a * (1 - e)], [3 + R * 2, a * e], [1, (1 - a) * sp], [0, (1 - a) * (1 - sp)]]; arm[i] = o.arms ? 1 : (s > 0.012 && u > -0.09 ? 1 : 0); if (arm[i]) { cl[i * 3] = atan2(z, u) * 0.05; cl[i * 3 + 1] = -s; } else { cl[i * 3] = atan2(x, z) * 0.15; cl[i * 3 + 1] = y; }
        const yy = (y - 0.04) / M.k; uv[i * 2] = atan2(-x, -z) / (2 * PI); if (uv[i * 2] < 0) uv[i * 2] += 1; const lo = (o.hem - 0.04) / M.k; uv[i * 2 + 1] = o.arms ? 0 : max(0, min(1, (yy - lo) / (0.505 - lo))); }
      w.sort((a, b) => b[1] - a[1]); let t = 0; for (let k = 0; k < 4; k++) t += w[k] ? w[k][1] : 0; for (let k = 0; k < 4; k++) { si[i * 4 + k] = w[k] ? w[k][0] : 0; sw[i * 4 + k] = w[k] ? w[k][1] / t : 0; } if (o.legs || o.arms) { uv[i * 2] = cl[i * 3] * 6; uv[i * 2 + 1] = cl[i * 3 + 1] * 6; } cl[i * 3 + 2] = o.fold ? max(0, min(1, 0.72 + o.fold(x, y, z) * 85)) : 1; }
    // two materials meet at the armhole, and the painted front closes at the back seam
    const ix = g.index.array, A = [], B = [], P = [...p.array], N = [...g.attributes.normal.array], UV = [...uv], CL = [...cl], SI = [...si], SW = [...sw], twin = {}; const dup = i => { if (twin[i] == null) { twin[i] = P.length / 3; P.push(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); N.push(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]); CL.push(CL[i * 3] + 2 * PI * 0.15, CL[i * 3 + 1], CL[i * 3 + 2]); UV.push(UV[i * 2] + 1, UV[i * 2 + 1]); for (let k = 0; k < 4; k++) { SI.push(SI[i * 4 + k]); SW.push(SW[i * 4 + k]); } } return twin[i]; };
    for (let i = 0; i < ix.length; i += 3) { let t = [ix[i], ix[i + 1], ix[i + 2]]; if (!o.arms && arm[t[0]] + arm[t[1]] + arm[t[2]] > 1.5) { B.push(...t); continue; } if (!o.legs && !o.arms) { const u = t.map(k => UV[k * 2]); if (max(...u) - min(...u) > 0.5) t = t.map(k => UV[k * 2] < 0.5 ? dup(k) : k); } A.push(...t); }
    const q = new THREE.BufferGeometry(), F = (a, k) => new THREE.Float32BufferAttribute(a, k); q.setAttribute('position', F(P, 3)); q.setAttribute('normal', F(N, 3)); q.setAttribute('uv', F(UV, 2)); q.setAttribute('cloth', F(CL, 3)); q.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(SI, 4)); q.setAttribute('skinWeight', F(SW, 4)); q.setIndex(A.concat(B)); if (A.length) q.addGroup(0, A.length, 0); if (B.length) q.addGroup(A.length, B.length, A.length ? 1 : 0); q.userData.shared = true; return q;
  }
  const cell = () => [0.0135, 0.0105, 0.0085][G.headDetail == null ? 2 : G.headDetail];
  function topGeo(M, sleeve, hem, puff, stiff) { // sleeve: length down the arm, 0 for none
    return cache[JSON.stringify([M, sleeve, hem, puff, stiff, cell()])] = cache[JSON.stringify([M, sleeve, hem, puff, stiff, cell()])] || (() => {
      const body = union(torsoParts(M, puff), 0.05), arms = [], E = M.al, L = sleeve || 0, r = 0.0405 * M.q + puff * 0.9; for (const s of [-1, 1]) if (L) { arms.push(cap(armPt(M, s, 0.0), armPt(M, s, E), r - 0.002, r - 0.003)); if (L > E) arms.push(cap(armPt(M, s, E), armPt(M, s, M.al * 1.92), r - 0.003, 0.031 * M.q + puff)); }
      const sl = union(arms, 0.03), fold = foldsTop(M, stiff), neck = 0.04 + M.tl * 0.99; const f = (x, y, z) => { let d = max(body(x, y, z), hem - y), g = 9; /* the hem cuts the jacket, not a long arm hanging past it */ if (L) { const [s] = along([x, y], x < 0 ? -1 : 1, M); g = max(sl(x, y, z) - (L < M.al ? 0.007 * sm(0.03, L, s) : 0), s - L); d = G.smin(d, g, 0.035); } else { const [s, u] = along([x, y], x < 0 ? -1 : 1, M); d = max(d, min(s - 0.014, u + 0.052)); } d = max(d, y - neck); return d < 0.05 ? d - fold(x, y, z) : d; };
      const wx = L ? M.sx + sin(ARM) * L + r + 0.02 : M.sx + 0.1 + M.b * 0.08, zz = 0.13 + puff + M.b * 0.2 + (M.preg ? 0.12 : 0); return wrapMesh(G.skinOver(f, [-wx, min(hem, L ? M.sy - cos(ARM) * L - 0.05 : hem) - 0.02, -0.14 - puff], [wx, neck + 0.03, zz], cell()), M, { fold, hem }); })();
  }
  function legGeo(M, len, puff, bare) { const key = JSON.stringify(['leg', M, len, puff, bare, cell()]); return cache[key] = cache[key] || (() => {
    const P = [egg([0, -0.002, -0.004], [0.152 * M.W + puff, 0.1, 0.1 + puff + M.b * 0.05])], K = -0.02 - M.ll, A = K - M.ll, q = M.q; for (const s of [-1, 1]) { const x = s * M.hx; P.push(egg([s * 0.066 * M.W, -0.035, -0.045], [0.08 + puff, 0.08, 0.07 + puff]), cap([x, -0.03, 0], [x, K, 0.004], 0.078 * q + puff, 0.053 * q + puff)); if (bare) P.push(cap([x, K, 0.004], [x, A + 0.02, -0.004], 0.047 * q, 0.028 * q), egg([x, K - 0.12, -0.022], [0.043 * q, 0.105, 0.042 * q])); else P.push(cap([x, K, 0.004], [x, A - 0.02, 0.002], 0.052 * q + puff, 0.046 * q + puff)); }
    const u = union(P, bare ? 0.03 : 0.035), fold = bare ? null : foldsLegs(M, len), f = (x, y, z) => { let d = max(u(x, y, z), -len - y, y - 0.075); if (abs(x) < 0.02 && y < -0.09) d = max(d, 0.004 - abs(x)); return fold && d < 0.05 ? d - fold(x, y, z) : d; }; return wrapMesh(G.skinOver(f, [-M.hx - 0.11 * M.W - puff, -len - 0.02, -0.15 - puff], [M.hx + 0.11 * M.W + puff, 0.09, 0.14 + puff + M.b * 0.08], cell()), M, { legs: 1, fold }); })(); }
  function armGeo(M, from) { const key = JSON.stringify(['arm', M, from, cell()]); return cache[key] = cache[key] || (() => { const E = M.al, q = M.q, P = [], T = E * 1.92 + 0.012; for (const s of [-1, 1]) { const mid = armPt(M, s, E + 0.06), up = armPt(M, s, E * 0.5); P.push(cap(armPt(M, s, 0), armPt(M, s, E), 0.038 * q, 0.031 * q), cap(armPt(M, s, E), armPt(M, s, T), 0.0315 * q, 0.0215 * q), G.egg([mid[0], mid[1], 0.004], [0.031 * q, 0.034, 0.034 * q]), G.egg([up[0], up[1], 0.008], [0.034 * q, 0.036, 0.0375 * q])); } const u = union(P, 0.03), f = (x, y, z) => { const [s] = along([x, y], x < 0 ? -1 : 1, M); return max(u(x, y, z), s - T, from - s); }; const X = M.sx + sin(ARM) * T + 0.06; return wrapMesh(G.skinOver(f, [-X, M.sy - cos(ARM) * T - 0.06, -0.08], [X, M.sy + 0.08, 0.09], cell() * 0.9), M, { arms: 1 }); })(); }

  const KIND = { suit: 'wool', cardigan: 'knit', hoodie: 'knit', jacket: 'canvas', guard: 'cotton', courier: 'canvas', fire: 'canvas', hivis: 'canvas', robe: 'terry', chef: 'cotton', priest: 'wool', bride: 'lace', grave: 'linen' }, LONG = { suit: -0.13, robe: -0.1, jacket: -0.06, fire: -0.14, cardigan: -0.09, hivis: -0.05, courier: -0.05, chef: -0.09, hoodie: -0.045 };
  // Dresses a jointed figure. Returns the skinned meshes; the joints themselves are the bones.
  G.dress = function (f, s, d, M4) {
    const j = f.j, M = measure(s, d); M.preg = s.pregnant ? 1 : 0; const st = s.top.style, sl = s.top.sleeves, puff = { suit: 0.012, jacket: 0.014, fire: 0.022, hivis: 0.016, robe: 0.016, cardigan: 0.01, hoodie: 0.016, courier: 0.012, chef: 0.012, scrubs: 0.012, gown: 0.012 }[st] || 0.007, len = d.leg - 0.052, out = [];
    // hold the pose the cloth was grown in while the bones are measured
    const keep = Object.values(j).filter(Boolean).map(o => [o, o.quaternion.clone(), o.position.clone(), o.scale.clone()]); j.shL.rotation.set(0, 0, ARM); j.shR.rotation.set(0, 0, -ARM);
    const par = f.body.parent, inv = new THREE.Matrix4(); f.root.updateMatrixWorld(true); const bones = [j.hips, j.spine, j.shL, j.elL, j.shR, j.elR, j.thL, j.knL, j.thR, j.knR], base = new THREE.Matrix4().copy(j.hips.matrixWorld), sk = new THREE.Skeleton(bones, bones.map(b => new THREE.Matrix4().copy(b.matrixWorld).invert().multiply(base)));
    const wear = (g, m) => { const x = new THREE.SkinnedMesh(g, m); x.userData.free = 1; x.frustumCulled = false; j.hips.add(x); x.bind(sk, inv.identity()); x.bindMode = 'attached'; out.push(x); return x; };
    wear(topGeo(M, sl === 'none' ? 0 : sl === 'short' ? M.al * 0.62 : M.al * 1.9, LONG[st] || (s.legs.type === 'pants' ? -0.035 : -0.04), puff, st === 'suit' ? 0.6 : 0), [M4.torso, M4.sleeve]);
    if (sl) wear(armGeo(M, sl === 'none' ? 0.0 : M.al * 0.45), M4.skin); if (!(s.legs.type === 'gown' && (s.legs.len || 1) > 0.72)) /* a floor-length gown hides them */ wear(legGeo(M, len, s.legs.type === 'pants' ? 0.007 : 0, s.legs.type !== 'pants' || s.legs.bare), M4.legs);
    keep.forEach(([o, q, p, c]) => { o.quaternion.copy(q); o.position.copy(p); o.scale.copy(c); }); void par; return out;
  };
  G.clothKind = st => KIND[st] || 'cotton';
  // A skirt that falls in pleats. Rows of points are swung by G.sway while walking.
  G.skirtGeo = function (r0, r1, len, seed) { const N = 72, K = 14, g = new THREE.BufferGeometry(), p = [], c = [], u = [], ix = [], R = G.rng(seed || 3), ph = R() * 6, m = 9 + (R() * 4 | 0); for (let k = 0; k <= K; k++) for (let i = 0; i <= N; i++) { const v = k / K, a = i / N * 2 * PI, w = v * v * 0.6 + v * 0.4, fo = sin(a * m + ph + 0.7 * sin(a * 3)) * 0.5 + sin(a * (m * 2 - 3) + ph) * 0.2, r = r0 + (r1 - r0) * w + fo * 0.028 * sm(0.03, 0.6, v) * (r1 / 0.25); p.push(sin(a) * r, -len * v, cos(a) * r * 0.88); u.push(i / N, 1 - v); c.push(a * 0.2, -len * v, min(1, 0.72 + fo * 0.42)); if (i < N && k < K) { const q = k * (N + 1) + i; ix.push(q, q + N + 1, q + 1, q + 1, q + N + 1, q + N + 2); } } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('cloth', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); g.computeVertexNormals(); return g; };
})();
