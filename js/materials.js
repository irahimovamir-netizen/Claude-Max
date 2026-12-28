// Physically based materials: weave, skin, wood, metal, and the light they reflect.
// Loads before the figures, which use G.mat for everything.
(function () {
  const G = window.G, cache = {};
  // Noise that repeats cleanly at the tile edge
  const lat = G.lattice = (() => { const r = G.rng(99), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = r(); return a; })();
  G.vnoise = function (x, y, p) { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), m = (a, b) => lat[(((a % p) + p) % p) * 251 + (((b % p) + p) % p) * 7 + p & 65535]; const a = m(xi, yi), b = m(xi + 1, yi), c = m(xi, yi + 1), d = m(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
  G.fbm = function (u, v, p, o) { let s = 0, a = 0.5, t = 0; for (let i = 0; i < o; i++) { s += a * G.vnoise(u * p, v * p, p); t += a; a *= 0.5; p *= 2; } return s / t; };
  G.mat = (color, o) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.82, metalness: 0, envMapIntensity: 0.35 }, o));
  // A small tiling normal map from a height formula
  function normalFrom(n, fn, k) {
    const h = new Float32Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) h[y * n + x] = fn(x / n, y / n); const at = (x, y) => h[((y + n) % n) * n + ((x + n) % n)];
    return G.canvas(n, n, c => { const im = c.createImageData(n, n), d = im.data; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = (at(x - 1, y) - at(x + 1, y)) * k, b = (at(x, y + 1) - at(x, y - 1)) * k, l = 1 / Math.hypot(a, b, 1), i = (y * n + x) * 4; d[i] = (a * l + 1) * 127.5; d[i + 1] = (b * l + 1) * 127.5; d[i + 2] = (l + 1) * 127.5; d[i + 3] = 255; } c.putImageData(im, 0, 0); });
  }
  const shared = (key, make, rx, ry) => { const id = key + rx + ',' + ry; if (!cache[id]) { const t = G.tex(cache[key + '#'] || (cache[key + '#'] = make()), rx, ry); t.colorSpace = THREE.NoColorSpace; t.shared = true; cache[id] = t; } return cache[id]; };
  const sin = Math.sin, TAU = Math.PI * 2;
  G.weave = (rx, ry) => shared('weave', () => normalFrom(128, (u, v) => { const a = sin(u * TAU * 16), b = sin(v * TAU * 16); return (a * b > 0 ? Math.abs(a) : Math.abs(b)) * 0.7 + G.fbm(u, v, 8, 2) * 0.5; }, 1.1), rx, ry);
  G.pores = (rx, ry) => shared('pores', () => normalFrom(256, (u, v) => -Math.pow(G.vnoise(u * 64, v * 64, 64), 6) * 1.8 + G.fbm(u, v, 10, 4) * 1.3, 1.5), rx, ry);
  G.grain = (rx, ry) => shared('grain', () => normalFrom(256, (u, v) => G.fbm(u * 1, v * 0.06, 64, 3) * 1.4 + G.fbm(u, v, 6, 2) * 0.4, 1.3), rx, ry);
  G.brushed = (rx, ry) => shared('brushed', () => normalFrom(256, (u, v) => G.fbm(u, v * 0.03, 128, 2) * 0.8 + G.fbm(u, v, 5, 3) * 0.5, 0.8), rx, ry);
  const V2 = k => new THREE.Vector2(k, k);
  G.cloth = (color, o) => G.mat(color, Object.assign({ roughness: 0.94, normalMap: G.weave(5, 5), normalScale: V2(0.55), envMapIntensity: 0.15 }, o));
  G.skinMat = (o) => G.mat('#ffffff', Object.assign({ roughness: 0.56, normalMap: G.pores(2, 2), normalScale: V2(0.5), envMapIntensity: 0.3 }, o));
  G.metal = (color, o) => G.mat(color, Object.assign({ metalness: 0.82, roughness: 0.36, envMapIntensity: 1 }, o));

  // Painted wood, seen up close: long streaks, knots, worn varnish
  G.woodCanvas = () => cache.wood || (cache.wood = G.canvas(512, 512, c => { const n = 512, im = c.createImageData(n, n), d = im.data; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n, v = y / n, warp = G.fbm(u, v, 3, 3) * 0.35, ringv = sin((u * 9 + warp * 6) * TAU) * 0.5 + 0.5, f = G.fbm(u, v * 0.05, 96, 3), k = 0.62 + ringv * 0.2 + (f - 0.5) * 0.8 - Math.max(0, G.fbm(u, v, 5, 4) - 0.6) * 1.6, i = (y * n + x) * 4; d[i] = Math.min(255, 255 * k * 1.05); d[i + 1] = Math.min(255, 255 * k * 0.98); d[i + 2] = Math.min(255, 255 * k * 0.9); d[i + 3] = 255; } c.putImageData(im, 0, 0); }));

  // The dim room every shiny thing reflects
  G.reflections = function (gl) {
    const s = new THREE.Scene(), room = new THREE.Mesh(new THREE.BoxGeometry(5, 4, 12), new THREE.MeshBasicMaterial({ color: '#15130f', side: THREE.BackSide })); s.add(room);
    const add = (w, h, d, x, y, z, k) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial()); m.material.color.setRGB(k[0], k[1], k[2]); m.position.set(x, y, z); s.add(m); };
    add(1.2, 0.05, 0.4, 0, 1.9, -3, [9, 8, 6.5]); add(1.2, 0.05, 0.4, 0, 1.9, 1, [7, 7, 6]); add(1.2, 0.05, 0.4, 0, 1.9, 4.5, [4, 4, 4]); add(5, 0.1, 12, 0, -1.95, 0, [0.06, 0.045, 0.035]); add(0.1, 1.6, 0.9, -2.4, 0, -1.5, [0.5, 0.3, 0.16]); add(0.1, 1.6, 0.9, 2.4, 0, 2, [0.2, 0.28, 0.36]);
    const p = new THREE.PMREMGenerator(gl), t = p.fromScene(s, 0.03).texture; p.dispose(); return t;
  };
})();
