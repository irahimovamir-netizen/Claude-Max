// Watercolour simulation: flat paint in → pigment density out (Beer–Lambert), pooled edges, wobble, blooms, granulation.
const mkcv = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
const NT = 1024;
function tileNoise(cell, seed) {            // tileable value noise, NT×NT, 0..1
  const g = NT / cell, r = mulberry(seed), G = new Float32Array(g * g).map(() => r()), out = new Float32Array(NT * NT);
  for (let y = 0; y < NT; y++) { const fy = y / cell, y0 = Math.floor(fy), ty = fy - y0, uy = ty * ty * (3 - 2 * ty), a = (y0 % g) * g, b = ((y0 + 1) % g) * g;
    for (let x = 0; x < NT; x++) { const fx = x / cell, x0 = Math.floor(fx), tx = fx - x0, ux = tx * tx * (3 - 2 * tx), x1 = (x0 + 1) % g;
      out[y * NT + x] = (G[a + x0] * (1 - ux) + G[a + x1] * ux) * (1 - uy) + (G[b + x0] * (1 - ux) + G[b + x1] * ux) * uy; } }
  return out;
}
let NL, NM, NG;
function initNoise() {
  const a = tileNoise(256, 1), b = tileNoise(128, 2), c = tileNoise(64, 3), d = tileNoise(32, 4), e = tileNoise(16, 5), f = tileNoise(4, 6), g = tileNoise(2, 7);
  NL = a.map((v, i) => v * .45 + b[i] * .3 + c[i] * .25); NM = d.map((v, i) => v * .6 + e[i] * .4); NG = f.map((v, i) => v * .6 + g[i] * .4);
}
let WCN = 0;
function wcify(src, o = {}) {
  const w = src.width, h = src.height, c = src.getContext('2d', { willReadFrequently: true });
  const id = c.getImageData(0, 0, w, h), d = id.data, bc = mkcv(w, h), b = bc.getContext('2d', { willReadFrequently: true });
  b.filter = `blur(${o.er ?? 8}px)`; b.drawImage(src, 0, 0); const B = b.getImageData(0, 0, w, h).data;
  const out = c.createImageData(w, h), O = out.data, wob = (o.wob ?? 3) * 2, den = o.d ?? 1, vr = (o.v ?? .55) * 2, ed = o.e ?? .6, gr = (o.g ?? .22) * 2;
  const ox = (WCN * 377) & 1023, oy = (WCN * 211) & 1023; WCN++;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const n = ((y + oy) & 1023) * NT + ((x + ox) & 1023), n2 = ((y + oy + 500) & 1023) * NT + ((x + ox + 300) & 1023);
    let sx = Math.round(x + (NM[n] - .5) * wob), sy = Math.round(y + (NM[n2] - .5) * wob);
    sx = sx < 0 ? 0 : sx >= w ? w - 1 : sx; sy = sy < 0 ? 0 : sy >= h ? h - 1 : sy;
    const s = (sy * w + sx) * 4, A = d[s + 3]; if (!A) continue;
    let eg = (A - B[s + 3]) / 127; eg = eg < 0 ? 0 : eg > 1 ? 1 : eg;
    const D = Math.max(.12, den * (.86 + (NL[n] - .5) * vr + eg * eg * ed + (NG[n] - .5) * gr)), i = (y * w + x) * 4;
    O[i] = 255 * Math.pow(d[s] / 255, D); O[i + 1] = 255 * Math.pow(d[s + 1] / 255, D); O[i + 2] = 255 * Math.pow(d[s + 2] / 255, D); O[i + 3] = A;
  }
  c.putImageData(out, 0, 0); return src;
}
// layered painting → sprite. layers: [fn(ctx), opts]. box = [x0,y0,x1,y1] in local units; s = pixels per unit
function paint(box, s, layers) {
  const [x0, y0, x1, y1] = box, w = (x1 - x0) * s, h = (y1 - y0) * s, cv = mkcv(w, h), c = cv.getContext('2d');
  layers.forEach(([fn, o = {}], i) => {
    const t = mkcv(w, h), q = t.getContext('2d', { willReadFrequently: true }); q.setTransform(s, 0, 0, s, -x0 * s, -y0 * s); fn(q); q.setTransform(1, 0, 0, 1, 0, 0);
    wcify(t, o);
    if (i && !o.free) { q.globalCompositeOperation = 'destination-in'; q.drawImage(cv, 0, 0); }
    c.globalCompositeOperation = i && !o.over ? 'multiply' : 'source-over'; c.globalAlpha = o.am ?? 1; c.drawImage(t, 0, 0); c.globalAlpha = 1;
  });
  return { cv, x0, y0, s, x1, y1 };
}
function sp(c, p, x = 0, y = 0, k = 1, r = 0, ky = k, am = 1) {
  c.save(); c.translate(x, y); c.rotate(r); c.scale(k, ky); c.globalAlpha *= am; c.imageSmoothingQuality = 'high';
  c.drawImage(p.cv, p.x0, p.y0, p.x1 - p.x0, p.y1 - p.y0); c.restore();
}
// smooth closed blob through points (Catmull–Rom), and an open curve
function blob(c, P) {
  const n = P.length; c.beginPath(); c.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i < n; i++) { const a = P[(i + n - 1) % n], b = P[i], d = P[(i + 1) % n], e = P[(i + 2) % n];
    c.bezierCurveTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1]); }
  c.closePath();
}
const poly = (c, P) => { c.beginPath(); P.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.closePath(); };
const mir = P => [...P, ...P.slice().reverse().filter(p => Math.abs(p[0]) > .01).map(p => [-p[0], p[1]])];
const ell = (c, x, y, a, b, r = 0) => { c.beginPath(); c.ellipse(x, y, Math.max(.01, a), Math.max(.01, b), r, 0, 7); };
const fil = (c, col) => { c.fillStyle = col; c.fill(); };
// wet swatches used as fills for moving parts
const PAT = {}; let PATC;
function swatch(col) {
  if (PAT[col]) return PAT[col]; const t = mkcv(512, 512), q = t.getContext('2d', { willReadFrequently: true });
  q.fillStyle = col; q.fillRect(0, 0, 512, 512); wcify(t, { e: 0, v: .35, wob: 0 }); return PAT[col] = PATC.createPattern(t, 'repeat');
}
function smooth(P, m = 6) { const o = [], n = P.length; for (let i = 0; i < n - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n - 1, i + 2)];
  for (let k = 0; k < m; k++) { const t = k / m, t2 = t * t, t3 = t2 * t, f = j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3); o.push([f(0), f(1)]); } } o.push(P[n - 1]); return o; }
function ribbon(c, P, w0, w1) {
  const n = P.length, L = [], R = [];
  for (let i = 0; i < n; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)], an = Math.atan2(b[1] - a[1], b[0] - a[0]), w = lerp(w0, w1, i / (n - 1)) / 2; L.push([P[i][0] - Math.sin(an) * w, P[i][1] + Math.cos(an) * w]); R.push([P[i][0] + Math.sin(an) * w, P[i][1] - Math.cos(an) * w]); }
  const e = P[n - 1], f = P[n - 2], an = Math.atan2(e[1] - f[1], e[0] - f[0]), g = Math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]);
  c.beginPath(); L.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.arc(e[0], e[1], w1 / 2, an + Math.PI / 2, an - Math.PI / 2, true);
  R.reverse().forEach(p => c.lineTo(...p)); c.arc(P[0][0], P[0][1], w0 / 2, g - Math.PI / 2, g - Math.PI * 1.5, true); c.closePath();
}
function limb(c, P, w0, w1, col, edge, lw = 2.6, m = 6) {
  ribbon(c, P.length > 2 ? smooth(P, m) : P, w0, w1); c.fillStyle = swatch(col); c.fill();
  c.save(); c.clip(); c.lineWidth = lw * 2.6; c.strokeStyle = rgba(edge, .16); c.stroke(); c.lineWidth = lw * 1.3; c.strokeStyle = rgba(edge, .5); c.stroke(); c.restore();
}
const inkL = (c, P, w, a = .85, col = INK) => { c.beginPath(); smooth(P, 8).forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = rgba(col, a); c.stroke(); };

// ---------- brush masks: a sheet or an object is revealed by broad, dry-edged strokes ----------
function maskStrokes(x0, y0, x1, y1, rows, seed, over = 60) {
  return withSeed(seed, () => { const L = [], h = (y1 - y0) / rows;
    for (let i = 0; i < rows; i++) { const y = y0 + h * (i + .5), a = x0 + rnd(-14, 14), b = x1 + rnd(-14, 14), rev = i % 2, G = [];
      const go = (ya, xa, xb, w, nb) => { const P = []; for (let k = 0; k <= 44; k++) { const u = k / 44; P.push([lerp(rev ? xb : xa, rev ? xa : xb, u), ya + Math.sin(u * 5 + i * 2) * h * .05 + (u - .5) * h * .08]); } const s = mk(P, w, '#000000', { prof: 'even', nb, a: 1, rib: 1, rough: .1 });
        s.ws = nb < 0 ? s.ws : s.ws.map((v, k) => { const d = Math.min(k, 44 - k); return w < h ? v * (d < 1 ? .25 : 1) : Math.max(v, w * .82); }); return s; };
      G.push(go(y, a, b, h * 1.3, 0));
      const nb = Math.max(6, Math.round(h / 5)); for (let k = 0; k < nb; k++) { const v = rnd(-.6, .6), e = over * (.35 + .65 * vnoise(v * 7 + i * 5)) * Math.sqrt(1 - Math.min(.98, v * v * 2.6)); G.push(go(y + v * h, a - e * rnd(.25, 1), b + e * rnd(.25, 1) * (rnd() < .2 ? 1.5 : 1), rnd(1.5, h * .13), 0)); }
      L.push(G); }
    return L; });
}
function drawMask(c, L, p) { const n = L.length, d = 1.7 / n; L.forEach((G, i) => { const q = clamp((p - i / n * (1 - d)) / d); if (q > 0) G.forEach(s => drawS(c, s, ss(q), '#000000')); }); }
const TMP = {};
const tmp = (k, w = W, h = H) => { const c = TMP[k] || (TMP[k] = mkcv(w, h)), q = c.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.globalAlpha = 1; q.clearRect(0, 0, c.width, c.height); return q; };
// paint a sprite in with strokes
function spIn(c, s, x, y, k, p, r = 0) {
  if (p <= 0) return; if (p >= 1) return sp(c, s, x, y, k, r);
  const w = s.cv.width, h = s.cv.height, q = (() => { const t = mkcv(w, h); return t.getContext('2d'); })();
  s.mask = s.mask || maskStrokes(w * .02, 0, w * .98, h, Math.max(4, Math.min(9, Math.round(h / 90))), 9 + w, 10);
  drawMask(q, s.mask, p); q.globalCompositeOperation = 'source-in'; q.drawImage(s.cv, 0, 0); sp(c, { ...s, cv: q.canvas }, x, y, k, r);
}
