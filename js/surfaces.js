// Height fields for every wall and floor. They push the real mesh in and out
// (displacement), and give the matching normals and darkened crevices.
(function () {
  const G = window.G, N = 512;
  // Noise that repeats cleanly at the tile edge
  const lat = (() => { const r = G.rng(99), a = new Float32Array(65536); for (let i = 0; i < 65536; i++) a[i] = r(); return a; })();
  G.vnoise = function (x, y, p) { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy), m = (a, b) => lat[(((a % p) + p) % p) * 251 + (((b % p) + p) % p) * 7 + p & 65535]; const a = m(xi, yi), b = m(xi + 1, yi), c = m(xi, yi + 1), d = m(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
  G.fbm = function (u, v, p, o) { let s = 0, a = 0.5, t = 0; for (let i = 0; i < o; i++) { s += a * G.vnoise(u * p, v * p, p); t += a; a *= 0.5; p *= 2; } return s / t; };
  // Distance to cell borders: cracked char, broken concrete
  const cells = (u, v, p) => { const x = u * p, y = v * p, xi = Math.floor(x), yi = Math.floor(y); let a = 9, b = 9; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const cx = ((xi + i) % p + p) % p, cy = ((yi + j) % p + p) % p, k = (cx * 131 + cy * 17) & 65535, dx = xi + i + lat[k] - x, dy = yi + j + lat[k + 9000] - y, d = Math.sqrt(dx * dx + dy * dy); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return b - a; };
  const g = v => { v = v * 255 | 0; return `rgb(${v},${v},${v})`; };
  const bevel = (c, x, y, w, h, lo, hi, n) => { for (let i = 0; i <= n; i++) { c.fillStyle = g(lo + (hi - lo) * i / n); c.fillRect(x + i, y + i, w - 2 * i, h - 2 * i); } };

  // Each returns a drawing (large forms) and a formula (fine grain) added on top
  const S = {
    hotel: { wall: [c => { c.fillStyle = g(0.5); c.fillRect(0, 0, N, N); c.fillStyle = g(0.56); for (let x = 0; x < N; x += 32) c.fillRect(x, 0, 16, 326);
      c.lineWidth = 5; for (const [w, k] of [[7, 0.64], [3, 0.8]]) { c.strokeStyle = g(k); c.lineWidth = w; for (let y = 24; y < 330; y += 64) for (let x = 24; x < N; x += 64) { c.beginPath(); c.ellipse(x, y, 9, 17, 0, 0, 7); c.stroke(); c.beginPath(); c.moveTo(x, y + 17); c.lineTo(x, y + 34); c.stroke(); c.beginPath(); c.arc(x, y, 4, 0, 7); c.stroke(); } }
      c.fillStyle = g(0.36); c.fillRect(0, 338, N, 180); for (let x = 0; x < N; x += 86) { bevel(c, x + 6, 352, 72, 138, 0.36, 0.06, 5); bevel(c, x + 16, 364, 52, 114, 0.06, 0.7, 11); } bevel(c, -20, 322, N + 40, 18, 0.5, 1, 6); },
      (u, v) => v < 0.35 ? (G.fbm(u * 0.25, v * 8, 64, 2) - 0.5) * 0.07 : (G.fbm(u, v, 16, 4) - 0.5) * 0.1],
      floor: [c => { c.fillStyle = g(0.62); c.fillRect(0, 0, N, N); c.strokeStyle = g(0.92); c.lineWidth = 7; for (let y = -64; y < N + 64; y += 64) for (let x = 0; x < N + 64; x += 64) { c.beginPath(); c.moveTo(x, y); c.lineTo(x + 32, y + 32); c.lineTo(x, y + 64); c.lineTo(x - 32, y + 32); c.closePath(); c.stroke(); } }, (u, v) => (G.vnoise(u * 256, v * 256, 256) - 0.5) * 0.4 + (G.fbm(u, v, 5, 3) - 0.5) * 0.5], s: [0.05, 0.022] },
    office: { wall: [c => { c.fillStyle = g(0.7); c.fillRect(0, 0, N, N); for (let x = 0; x < N; x += 128) { c.fillStyle = g(0.1); c.fillRect(x - 1, 0, 5, N); } bevel(c, -20, 296, N + 40, 20, 0.7, 1, 5); }, (u, v) => (G.fbm(u, v, 96, 2) - 0.5) * 0.22 + Math.max(0, 0.36 - G.fbm(u + 0.3, v, 5, 4)) * -2.4], floor: [c => { c.fillStyle = g(0.2); c.fillRect(0, 0, N, N); for (let y = 0; y < N; y += 64) for (let x = 0; x < N; x += 64) bevel(c, x + 1, y + 1, 62, 62, 0.3, 0.66, 3); }, (u, v) => (G.vnoise(u * 256, v * 256, 256) - 0.5) * 0.42], s: [0.035, 0.018] },
    ward: { wall: [c => { c.fillStyle = g(0.55); c.fillRect(0, 0, N, 250); c.fillStyle = g(0.12); c.fillRect(0, 250, N, N); const r = G.rng(12); for (let y = 250; y < N; y += 32) for (let x = 0; x < N; x += 32) { if (r() < 0.05) continue; bevel(c, x + 2, y + 2, 28, 28, 0.2, 0.62 + r() * 0.14, 4); } bevel(c, -20, 232, N + 40, 17, 0.55, 1, 6); }, (u, v) => v < 0.45 ? (G.fbm(u, v, 48, 3) - 0.5) * 0.2 - Math.max(0, G.fbm(u, v + 0.4, 4, 5) - 0.6) * 3.2 : (G.fbm(u, v, 64, 2) - 0.5) * 0.07], floor: [c => { c.fillStyle = g(0.2); c.fillRect(0, 0, N, N); const r = G.rng(4); for (let y = 0; y < N; y += 64) for (let x = 0; x < N; x += 64) bevel(c, x + 1, y + 1, 62, 62, 0.35, r() < 0.07 ? 0.4 : 0.6 + r() * 0.12, 3); }, (u, v) => (G.fbm(u, v, 32, 3) - 0.5) * 0.12 - (cells(u, v, 5) < 0.02 ? 0.3 : 0)], s: [0.045, 0.02] },
    flooded: { wall: [c => { c.fillStyle = g(0.68); c.fillRect(0, 0, N, N); for (let y = 0; y < N; y += 128) { c.fillStyle = g(0.25); c.fillRect(0, y - 2, N, 6); for (let x = 32; x < N; x += 128) { c.fillStyle = g(0.05); c.beginPath(); c.arc(x, y + 64, 6, 0, 7); c.fill(); } } }, (u, v) => (G.fbm(u, v, 12, 5) - 0.5) * 0.4 - Math.max(0, G.fbm(u + 0.7, v, 4, 5) - 0.56) * 5 - (cells(u, v, 4) < 0.018 ? 0.35 : 0)], floor: [c => { c.fillStyle = g(0.55); c.fillRect(0, 0, N, N); }, (u, v) => (G.fbm(u, v, 6, 4) - 0.5) * 0.8 + Math.sin((u * 9 + G.fbm(u, v, 4, 2) * 2) * 6.283) * 0.07], s: [0.075, 0.02] },
    burnt: { wall: [c => { c.fillStyle = g(0.5); c.fillRect(0, 0, N, N); }, (u, v) => Math.min(0.55, cells(u, v, 18) * 1.4) - 0.25 + (G.fbm(u, v, 5, 5) - 0.5) * 0.9 - Math.max(0, G.fbm(u, v + 0.2, 3, 4) - 0.6) * 5], floor: [c => { c.fillStyle = g(0.45); c.fillRect(0, 0, N, N); }, (u, v) => Math.min(0.45, cells(u, v, 22) * 1.1) - 0.2 + (G.fbm(u, v, 8, 5) - 0.5) * 0.9], s: [0.09, 0.045] },
    lobby: { wall: [c => { c.fillStyle = g(0.4); c.fillRect(0, 0, N, N); for (let x = 0; x < N; x += 128) { bevel(c, x - 2, 0, 16, 440, 0.4, 0.95, 4); bevel(c, x + 26, 60, 90, 350, 0.4, 0.15, 5); bevel(c, x + 34, 70, 74, 330, 0.15, 0.5, 6); } bevel(c, -20, 436, N + 40, 90, 0.4, 0.85, 6); }, () => 0], floor: [c => { c.fillStyle = g(0.3); c.fillRect(0, 0, N, N); for (let y = 0; y < N; y += 128) for (let x = 0; x < N; x += 128) bevel(c, x + 1, y + 1, 126, 126, 0.45, 0.6, 2); }, () => 0], s: [0.05, 0.006] },
  };

  // -> { h: Float32Array, height: canvas, normal: canvas, scale, mean, cavity(ctx) }
  G.surface = function (name, kind) {
    const [draw, fine] = S[name][kind], h = new Float32Array(N * N), src = G.canvas(N, N, c => { draw(c); }).getContext('2d').getImageData(0, 0, N, N).data; let mean = 0;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, v = Math.max(0, Math.min(1, src[i * 4] / 255 + fine(x / N, y / N))); h[i] = v; mean += v; } mean /= N * N;
    const at = (x, y) => h[((y + N) % N) * N + ((x + N) % N)], scale = S[name].s[kind === 'wall' ? 0 : 1], k = scale / (2.6 / N) * 0.5;
    const paint = fn => G.canvas(N, N, c => { const im = c.createImageData(N, N), d = im.data; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = (y * N + x) * 4; fn(d, i, x, y); d[i + 3] = 255; } c.putImageData(im, 0, 0); });
    const height = paint((d, i, x, y) => { d[i] = d[i + 1] = d[i + 2] = (at(x, y) * 2 + at(x + 1, y) + at(x - 1, y) + at(x, y + 1) + at(x, y - 1)) / 6 * 255; });
    const normal = paint((d, i, x, y) => { const nx = (at(x - 1, y) - at(x + 1, y)) * k, ny = (at(x, y + 1) - at(x, y - 1)) * k, l = 1 / Math.sqrt(nx * nx + ny * ny + 1); d[i] = (nx * l * 0.5 + 0.5) * 255; d[i + 1] = (ny * l * 0.5 + 0.5) * 255; d[i + 2] = (l * 0.5 + 0.5) * 255; });
    const cavity = c => { const im = c.getImageData(0, 0, N, N), d = im.data; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, a = (at(x - 5, y) + at(x + 5, y) + at(x, y - 5) + at(x, y + 5)) / 4, q = Math.max(0.35, Math.min(1.25, 1 + (h[i] - a) * 1.7)); for (let j = 0; j < 3; j++) d[i * 4 + j] *= q; } c.putImageData(im, 0, 0); };
    return { h, height, normal, scale, mean, cavity };
  };

  // A sheet of triangles, finest near the elevator where you can see it
  G.sheet = function (len, wid, nl, nw, flip) { // u runs along the hall for walls
    const pos = [], uv = [], idx = []; for (let i = 0; i <= nl; i++) { const t = Math.pow(i / nl, 1.7), u = flip ? 1 - t : t; for (let j = 0; j <= nw; j++) { const v = j / nw; pos.push((u - 0.5) * len, (v - 0.5) * wid, 0); uv.push(u, v); if (i && j) { const a = (i - 1) * (nw + 1) + j - 1, b = a + nw + 1; flip ? idx.push(a, a + 1, b, b, a + 1, b + 1) : idx.push(a, b, a + 1, b, b + 1, a + 1); } } }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 2 ? 1 : 0), 3)); q.setIndex(idx); return q;
  };
})();
