const GIN = '#dd9a55', GIN2 = '#a85c26', CREAM = '#fff8ea', PINK = '#d98a80', RED = '#c8372a', RED2 = '#8f1f1a', SUIT = '#e9ebea', SUITE = '#5d7088';
const A = {};                      // all sprites
const streaks = (c, x0, y0, x1, y1, n, col, a, w0, w1) => { for (let i = 0; i < n; i++) { const y = rnd(y0, y1), x = rnd(x0, x1), L = rnd(.15, .5) * (x1 - x0); drawS(c, mk(qcurve(x - L / 2, y, x + L / 2, y + rnd(-20, 20), rnd(-25, 25), 24), rnd(w0, w1), typeof col === 'function' ? col(y) : col, { a: a * rnd(.5, 1), rough: .3 })); } };
const stars = (c, n, x0, y0, x1, y1, avoid) => { for (let i = 0; i < n; i++) { const x = rnd(x0, x1), y = rnd(y0, y1), r = Math.pow(rnd(), 3) * 4 + 1.3; if (avoid && avoid(x, y)) continue; ell(c, x, y, r, r * rnd(.8, 1.1)); fil(c, '#ffffff'); if (r > 3.6) { c.strokeStyle = 'rgba(255,255,255,.6)'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(x - r * 3, y); c.lineTo(x + r * 3, y); c.moveTo(x, y - r * 3); c.lineTo(x, y + r * 3); c.stroke(); } } };

// ---------- cat ----------
const HEAD = mir([[0, -84], [38, -84], [74, -66], [98, -28], [108, 14], [92, 50], [58, 76], [0, 86]]);
function headSprites(s) {
  const stripes = back => c => { const k = (p, w) => drawS(c, mk(p, w, GIN2, { prof: 'tip', nb: 3, a: .9, rough: .25 }));
    k(qcurve(0, -84, 0, back ? -10 : -38, 0, 10), 13); k(qcurve(-26, -82, -20, -44, 4, 10), 11); k(qcurve(26, -82, 20, -44, -4, 10), 11);
    for (const m of [-1, 1]) { k(qcurve(m * 108, 4, m * (back ? 50 : 74), 8, 5 * m, 10), 10); k(qcurve(m * 104, 30, m * (back ? 52 : 72), 26, 5 * m, 10), 10); if (back) k(qcurve(m * 98, -24, m * 46, -14, 5, 10), 10); } };
  const mkh = back => paint([-125, -100, 125, 100], s, [[c => { blob(c, HEAD); const g = c.createRadialGradient(-20, -30, 10, 0, 0, 125); g.addColorStop(0, '#f0b977'); g.addColorStop(.6, GIN); g.addColorStop(1, '#c97d3c'); fil(c, g);
    if (!back) { c.save(); blob(c, HEAD); c.clip(); c.filter = `blur(${2.5 * s}px)`; blob(c, mir([[0, 6], [26, 14], [58, 34], [56, 66], [30, 90], [0, 96]])); fil(c, CREAM); c.filter = 'none'; c.restore(); } }, { er: 7 * s, wob: 2 * s, e: .8, v: .45 }], [stripes(back), { e: .3, wob: 2 * s, er: 3 * s }]]);
  const ear = back => paint([-46, -92, 46, 24], s, [[c => { blob(c, [[-40, 14], [-32, -28], [-6, -82], [8, -80], [32, -26], [38, 14], [0, 20]]); fil(c, '#d58f49'); if (!back) { blob(c, [[-20, 8], [-16, -22], [-1, -56], [16, -20], [18, 8]]); fil(c, '#e6a58f'); } }, { er: 6 * s, wob: 2 * s, e: .8 }]]);
  return { front: mkh(false), back: mkh(true), ear: ear(false), earB: ear(true) };
}
const EXP0 = { open: 1, pup: .7, lx: 0, ly: 0, ear: 0, sad: 0, mouth: 0, tongue: null, happy: 0, moon: 0, earth: 0 };
function catHead(c, H, x, y, k, e = {}, rot = 0) {
  e = { ...EXP0, ...e }; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k, k);
  const et = e.twitch || 0;
  if (e.back) { sp(c, H.earB, -62, -60, 1, -.3 - e.ear * .75 - et * .2); sp(c, H.earB, 62, -60, 1, .3 + e.ear * .75); sp(c, H.back, 0, 0, 1); c.restore(); return; }
  sp(c, H.ear, -62, -60, 1, -.3 - e.ear * .8 - et * .22); sp(c, H.ear, 62, -60, 1, .3 + e.ear * .8); sp(c, H.front, 0, 0, 1);
  const fx = e.lx * 7, fy = e.ly * 6; c.translate(fx, fy);
  for (const m of [-1, 1]) {
    const X = m * 45, Y = -8;
    if (e.happy > .5 || e.open < .08) { const d = e.happy > .5 ? -1 : 1; inkL(c, [[X - 23, Y + 4], [X, Y + 4 + d * 13], [X + 23, Y + 4]], 5, .9); continue; }
    const ry = 29 * e.open; ell(c, X, Y, 27, ry); fil(c, '#fffdf4'); c.save(); ell(c, X, Y, 27, ry); c.clip();
    ell(c, X + e.lx * 5, Y + e.ly * 7, 25, 27); c.fillStyle = swatch('#a9b55c'); c.fill();
    const pr = 22 * e.pup, px = X + e.lx * 7, py = Y + e.ly * 9; ell(c, px, py, pr, pr * 1.12); fil(c, '#231d22');
    if (e.moon > 0) { const q = e.moon; ell(c, px - 4, py - 7, 10.5 * q, 10.5 * q); fil(c, '#fff3d2'); ell(c, px - 7, py - 9, 2.6 * q, 2 * q); fil(c, 'rgba(190,170,130,.5)'); ell(c, px - 1, py - 4, 2.8 * q, 2.2 * q); fil(c, 'rgba(190,170,130,.4)'); ell(c, px + 8, py + 10, 4, 4); fil(c, 'rgba(255,255,255,.75)'); }
    else if (e.earth > 0) { const q = e.earth; ell(c, px + 4, py - 7, 10 * q, 10 * q); fil(c, '#8cc6e4'); ell(c, px + 2, py - 9, 4 * q, 3 * q); fil(c, '#a9c088'); ell(c, px + 6, py - 4, 5 * q, 1.8 * q); fil(c, '#ffffff'); ell(c, px - 8, py + 9, 4, 4); fil(c, 'rgba(255,255,255,.75)'); }
    else { ell(c, px - 7, py - 9, 6, 7); fil(c, '#ffffff'); }
    if (e.sad > 0) { c.beginPath(); c.moveTo(X - m * -34, Y - 34 + 26 * e.sad); c.lineTo(X + m * -34, Y - 38 - 2 * e.sad); c.lineTo(X, -80); c.closePath(); c.fillStyle = swatch(GIN); c.fill(); }
    c.restore();
    const top = []; for (let i = 0; i <= 8; i++) { const a = Math.PI + i / 8 * Math.PI; top.push([X + Math.cos(a) * 27, Y + Math.sin(a) * ry]); } if (e.sad < .3) inkL(c, top, 4.6, .9); else inkL(c, [[X + m * 28, Y - 34 + 26 * e.sad + 4], [X, Y - 22 + 8 * e.sad], [X - m * 27, Y - 28]], 4.6, .9);
    const bot = []; for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI; bot.push([X + Math.cos(a) * 27, Y + Math.sin(a) * ry]); } inkL(c, bot, 1.8, .5);
  }
  if (e.tongue !== null) { const u = e.tongue; ell(c, lerp(-26, 26, u), 48 - Math.sin(u * Math.PI) * 6, 13, 10, lerp(.5, -.5, u)); c.fillStyle = swatch('#d9776f'); c.fill(); }
  if (e.lap > 0) { limb(c, [[0, 40], [0, 40 + e.lap * 30], [0, 40 + e.lap * 58]], 20, 24, '#d9776f', '#8f3a38', 2, 4); }
  blob(c, [[-12, 18], [0, 15], [12, 18], [0, 31]]); c.fillStyle = swatch(PINK); c.fill();
  const q = e.sad > .4 ? -1 : 1; inkL(c, [[0, 30], [-1, 36]], 2.6); inkL(c, q > 0 ? [[-24, 40], [-12, 47], [0, 37], [12, 47], [24, 40]] : [[-20, 50], [-9, 42], [0, 40], [9, 42], [20, 50]], 2.8);
  for (const m of [-1, 1]) for (let i = 0; i < 3; i++) inkL(c, [[m * 50, 34 + i * 8], [m * 88, 28 + i * 11], [m * 128, 26 + i * 17 + e.ear * 12]], 1.5, .55);
  c.restore();
}
function bodies(s) {
  const B = mir([[0, -232], [36, -228], [56, -196], [72, -140], [100, -78], [112, -30], [88, 2], [40, 8], [0, 8]]);
  const st = c => { for (let i = 0; i < 6; i++) { const y = -190 + i * 32, w = 26 + i * 9; for (const m of [-1, 1]) drawS(c, mk(qcurve(m * (w * 1.9 + 20), y + 14, m * 8, y, -8 * m, 10), 12, GIN2, { prof: 'tip', nb: 3, a: .85 })); } drawS(c, mk(qcurve(0, -225, 0, -20, 0, 14), 12, GIN2, { nb: 4, a: .7 })); };
  const fur = c => { blob(c, B); const g = c.createLinearGradient(-90, 0, 110, 0); g.addColorStop(0, '#eab173'); g.addColorStop(.55, GIN); g.addColorStop(1, '#b86e35'); fil(c, g); };
  A.sitBack = paint([-130, -250, 130, 24], s, [[fur, { e: .8 }], [st, { e: .3 }]]);
  A.sitFront = paint([-130, -250, 130, 30], s, [[c => { fur(c); c.save(); blob(c, B); c.clip(); c.filter = 'blur(5px)'; blob(c, mir([[0, -235], [30, -210], [40, -150], [30, -90], [0, -70]])); fil(c, CREAM); c.filter = 'none'; c.restore(); }, { e: .8 }],
    [c => { for (const m of [-1, 1]) for (let i = 0; i < 3; i++) drawS(c, mk(qcurve(m * 108, -90 + i * 28, m * 66, -84 + i * 28, 6 * m, 8), 11, GIN2, { prof: 'tip', nb: 3, a: .85 })); }, { e: .3 }],
    [c => { for (const m of [-1, 1]) { blob(c, [[m * 6, -120], [m * 36, -118], [m * 40, -40], [m * 48, 6], [m * 26, 14], [m * 4, 8]]); fil(c, '#ecb475'); } }, { e: 1 }], [c => { for (const m of [-1, 1]) { ell(c, m * 27, 4, 24, 13); fil(c, CREAM); inkL(c, [[m * 20, 2], [m * 20, 12]], 2, .5); inkL(c, [[m * 32, 2], [m * 32, 12]], 2, .5); } }, { over: 1, e: .6, free: 1 }]]);
  const suitG = c => { const g = c.createLinearGradient(-90, 0, 100, 0); g.addColorStop(0, '#f8f6ee'); g.addColorStop(.5, '#dfe5e8'); g.addColorStop(1, '#9fb0c2'); return g; };
  A.suitBack = paint([-130, -250, 130, 24], s, [[c => { blob(c, B); fil(c, suitG(c)); }, { e: 1 }], [c => { blob(c, [[-46, -186], [46, -186], [52, -90], [40, -74], [-40, -74], [-52, -90]]); fil(c, '#c2ccd4'); }, { e: 1.2 }],
    [c => { for (const y of [-150, -120]) { c.fillStyle = '#8394a8'; c.fillRect(-34, y, 68, 7); } ell(c, 0, -30, 14, 14); fil(c, '#8394a8'); }, { e: .5 }]]);
  A.suitTorso = paint([-90, -170, 90, 24], s, [[c => { blob(c, mir([[0, -158], [40, -152], [62, -120], [64, -60], [70, -10], [46, 12], [0, 14]])); fil(c, suitG(c)); }, { e: 1 }], [c => { c.fillStyle = '#b9c4cd'; c.fillRect(-34, -96, 68, 44); }, { e: 1 }],
    [c => { ell(c, -18, -80, 6, 6); fil(c, RED); ell(c, 0, -80, 6, 6); fil(c, '#d9a441'); ell(c, 18, -80, 6, 6); fil(c, '#6f9a86'); c.fillStyle = '#7d8ca0'; c.fillRect(-22, -66, 44, 5); }, { e: .5 }]]);
  A.scarf = paint([-90, -34, 90, 34], s, [[c => { blob(c, mir([[0, -16], [44, -22], [74, -8], [70, 14], [36, 24], [0, 26]])); fil(c, RED); }, { e: .9 }], [c => { for (let i = -2; i < 3; i++) drawS(c, mk(qcurve(i * 28 - 8, -18, i * 28 + 8, 22, 6, 8), 5, RED2, { nb: 2, a: .6 })); }, {}]]);
}
function scarfTail(c, x, y, k, t, dir = 1, wind = 1) {
  const P = []; for (let i = 0; i <= 5; i++) { const u = i / 5; P.push([x + dir * k * (12 + u * 92 * wind), y + k * (u * 58 * (1.35 - wind) + Math.sin(t * 3.2 - u * 3.4) * 15 * u + 8)]); }
  limb(c, P, 26 * k, 34 * k, RED, RED2, 2.6 * k);
}
function tail(c, x, y, k, t, dir = 1, amp = 1, col = GIN) {
  const w = Math.sin(t * 1.9) * .34 * amp, P = [[x, y]]; let a = dir > 0 ? -.1 : Math.PI + .1, X = x, Y = y;
  for (let i = 1; i <= 7; i++) { a += dir * (-.27 + w * .32 * (i / 4)); X += Math.cos(a) * 31 * k; Y += Math.sin(a) * 31 * k; P.push([X, Y]); }
  limb(c, P, 30 * k, 21 * k, col, GIN2, 2.6 * k); const S = smooth(P, 6); for (const j of [16, 23, 30, 36]) { const a1 = S[j], b1 = S[j + 1], an = Math.atan2(b1[1] - a1[1], b1[0] - a1[0]) + Math.PI / 2, r = 12 * k; c.beginPath(); c.moveTo(a1[0] - Math.cos(an) * r, a1[1] - Math.sin(an) * r); c.lineTo(a1[0] + Math.cos(an) * r, a1[1] + Math.sin(an) * r); c.lineWidth = 8 * k; c.lineCap = 'butt'; c.strokeStyle = rgba(GIN2, .55); c.stroke(); }
}
function jarSprite(s) {
  const J = c => { c.beginPath(); c.moveTo(-104, 116); c.lineTo(-104, 96); c.bezierCurveTo(-150, 80, -152, 40, -152, 0); c.lineTo(-152, -110); c.bezierCurveTo(-152, -176, -112, -186, 0, -186); c.bezierCurveTo(112, -186, 152, -176, 152, -110); c.lineTo(152, 0); c.bezierCurveTo(152, 40, 150, 80, 104, 96); c.lineTo(104, 116); c.closePath(); };
  const cv = mkcv(330 * s, 340 * s), c = cv.getContext('2d'); c.setTransform(s, 0, 0, s, 165 * s, 200 * s);
  J(c); c.fillStyle = 'rgba(150,190,205,.17)'; c.fill(); c.save(); J(c); c.clip();
  for (const [w, a] of [[34, .10], [18, .16], [8, .3], [3.5, .55]]) { J(c); c.lineWidth = w; c.strokeStyle = `rgba(70,110,135,${a})`; c.stroke(); } c.restore();
  for (const y of [100, 109]) inkL(c, [[-102, y], [0, y + 6], [102, y]], 3, .45, '#4a6f86');
  withSeed(5, () => { drawS(c, mk(qcurve(-122, 20, -112, -140, -16, 16), 17, '#ffffff', { a: .85, nb: 5 })); drawS(c, mk(qcurve(-92, -158, -30, -172, -6, 10), 9, '#ffffff', { a: .8, nb: 3 })); drawS(c, mk(qcurve(126, -60, 122, 40, -8, 10), 8, '#ffffff', { a: .6, nb: 2 })); });
  return { cv, x0: -165, y0: -200, x1: 165, y1: 140, s };
}
// ---------- rocket: a milk can with a funnel on top ----------
function rocket(s) {
  const grad = (c, a, b, d, w) => { const g = c.createLinearGradient(-w, 0, w, 0); g.addColorStop(0, b); g.addColorStop(.3, a); g.addColorStop(1, d); return g; }, bx = [-190, -560, 190, 30];
  A.rCan = paint(bx, s, [[c => { c.beginPath(); c.moveTo(-92, -56); c.lineTo(-96, -270); c.bezierCurveTo(-96, -318, -58, -322, -56, -356); c.lineTo(-56, -384); c.lineTo(56, -384); c.lineTo(56, -356); c.bezierCurveTo(58, -322, 96, -318, 96, -270); c.lineTo(92, -56); c.closePath(); fil(c, grad(c, '#dfe7ea', '#a9bac5', '#7288a0', 98)); }, { e: 1 }],
    [c => { for (const y of [-74, -286, -352]) { c.beginPath(); c.moveTo(-98, y); c.quadraticCurveTo(0, y + 14, 98, y); c.lineWidth = 9; c.strokeStyle = '#8c9eb0'; c.stroke(); } streaks(c, 30, -270, 90, -90, 6, '#93a6b8', .5, 8, 16); }, { e: .5 }]]);
  A.rFun = paint(bx, s, [[c => { c.beginPath(); c.moveTo(-74, -380); c.quadraticCurveTo(-20, -430, -12, -486); c.lineTo(-7, -540); c.lineTo(9, -546); c.lineTo(12, -486); c.quadraticCurveTo(20, -430, 74, -380); c.quadraticCurveTo(0, -364, -74, -380); fil(c, grad(c, '#f0cf86', '#d9ac5a', '#a87432', 74)); }, { e: 1 }]]);
  A.rFin = paint(bx, s, [[c => { for (const m of [-1, 1]) { poly(c, [[m * 88, -170], [m * 160, -70], [m * 172, 8], [m * 128, -10], [m * 88, -52]]); fil(c, m < 0 ? '#86b09c' : '#5d8a78'); } }, { e: 1 }], [c => { for (const m of [-1, 1]) for (let i = 0; i < 3; i++) inkL(c, [[m * (104 + i * 18), -120 + i * 24], [m * (112 + i * 20), -20 + i * 6]], 3, .6, '#3f6456'); }, { e: .2 }]]);
  A.rNoz = paint(bx, s, [[c => { poly(c, [[-62, -58], [62, -58], [78, -8], [-78, -8]]); fil(c, grad(c, '#8d8792', '#6b6674', '#4b4757', 78)); }, { e: 1 }]]);
  A.rWin = paint([-70, -270, 70, -130], s, [[c => { ell(c, 0, -200, 58, 58); fil(c, '#c99a4e'); }, { e: 1 }], [c => { ell(c, 0, -200, 44, 44); fil(c, '#24304f'); }, { over: 1, e: .6 }]]);
}
function drawRocket(c, x, y, k, r = 0, o = {}) {
  c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); sp(c, A.rNoz); sp(c, A.rFin); sp(c, A.rCan); sp(c, A.rFun); sp(c, A.rWin);
  if (o.cat !== false) { c.save(); ell(c, 0, -200, 43, 43); c.clip(); catHead(c, A.hS, 0, -190 + (o.bob || 0), .36, o.exp || { pup: .9, ly: -1 }); ell(c, 0, -200, 44, 44); c.fillStyle = 'rgba(150,190,210,.14)'; c.fill(); drawS(c, A.glint); c.restore(); }
  c.restore();
}
// ---------- backgrounds ----------
const MOON1 = { x: 1085, y: 372, r: 268 };
function moonFace(c, m, prints) {
  ell(c, m.x, m.y, m.r, m.r); fil(c, '#fffaf0'); c.save(); ell(c, m.x, m.y, m.r, m.r); c.clip(); c.filter = 'blur(6px)';
  withSeed(31, () => { for (const [a, b, r] of [[-.35, -.3, .3], [.05, -.42, .22], [.35, -.05, .26], [-.15, .1, .2], [.2, .42, .24], [-.5, .3, .14]]) { blob(c, Array.from({ length: 9 }, (_, i) => { const t = i / 9 * 6.283, q = r * rnd(.7, 1.15); return [m.x + (a + Math.cos(t) * q) * m.r, m.y + (b + Math.sin(t) * q * .8) * m.r]; })); fil(c, 'rgba(214,196,160,.62)'); } });
  const g = c.createRadialGradient(m.x - m.r * .3, m.y - m.r * .3, m.r * .5, m.x, m.y, m.r); g.addColorStop(0, 'rgba(226,204,160,0)'); g.addColorStop(1, 'rgba(214,180,130,.55)'); c.filter = 'none'; ell(c, m.x, m.y, m.r, m.r); fil(c, g); c.restore();
  if (prints) for (let i = 0; i < 7; i++) paw(c, m.x - m.r * .55 + i * m.r * .17, m.y + m.r * (.42 - i * .1) + (i % 2 ? 9 : -9), .3, .9, '#8d7a5e');
}
function paw(c, x, y, k, r = 0, col = RED, a = 1) { c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); c.globalAlpha *= a; c.fillStyle = col; blob(c, [[0, -4], [20, 10], [24, 28], [8, 30], [0, 27], [-8, 30], [-24, 28], [-20, 10]]); c.fill(); for (const [X, Y, q] of [[-30, -4, -.4], [-11, -24, -.12], [11, -24, .12], [30, -4, .4]]) { ell(c, X, Y, 9, 13, q); c.fill(); } c.restore(); }
function skyWash(c, w, h, stops, n = 34) { const g = c.createLinearGradient(0, 0, 0, h); stops.forEach(([p, col]) => g.addColorStop(p, col)); c.fillStyle = g; c.fillRect(0, 0, w, h);
  const at = y => { const u = clamp(y / h); let i = 0; while (i < stops.length - 2 && u > stops[i + 1][0]) i++; return mixc(stops[i][1], stops[i + 1][1], clamp((u - stops[i][0]) / (stops[i + 1][0] - stops[i][0]))); };
  streaks(c, -100, 0, w + 100, h, n, y => mixc(at(y), '#1c2444', .16), .5, 30, 90); streaks(c, -100, 0, w + 100, h, n >> 1, y => mixc(at(y), '#ffffff', .16), .22, 40, 110); }
function houses(c, base, seed, col, k, lit) {
  withSeed(seed, () => { let x = -40; while (x < 1960) { const w = rnd(120, 230) * k, h = rnd(60, 190) * k, r = rnd(50, 110) * k, y = base - h; const cc = mixc(col, pick(['#6d5a7c', '#4a5a80', '#7b6274']), rnd(0, .5));
    poly(c, [[x, base + 400], [x, y], [x - 12 * k, y], [x + w / 2, y - r], [x + w + 12 * k, y], [x + w, y], [x + w, base + 400]]); fil(c, cc);
    if (rnd() < .6) { c.fillRect(x + w * .68, y - r * .95, 20 * k, r * .8); }
    for (let i = 0; i < 3; i++) if (rnd() < lit) { c.fillStyle = '#f6cf76'; c.fillRect(x + w * (.2 + i * .25), y + rnd(16, 60) * k, 17 * k, 24 * k); }
    x += w - rnd(4, 26) * k; } });
}
function roof(c, warm = 0) {                                   // the cat's own roof: a ridge across the frame
  const R = x => 806 + Math.sin(x * .0016 + .6) * 26, P = [[-20, 1100]]; for (let x = -20; x <= 1940; x += 40) P.push([x, R(x)]); P.push([1940, 1100]); poly(c, P);
  const g = c.createLinearGradient(0, 790, 0, 1080); g.addColorStop(0, mixc('#a56a58', '#c98a66', warm)); g.addColorStop(1, mixc('#5e4256', '#8d5c58', warm)); fil(c, g);
}
const roofY = x => 806 + Math.sin(x * .0016 + .6) * 26;
function tiles(c) { for (let r = 0; r < 6; r++) for (let x = -40; x < 1960; x += 62) { const X = x + (r % 2) * 31 + rnd(-3, 3), Y = roofY(X) + 16 + r * 46; drawS(c, mk(qcurve(X - 28, Y, X + 28, Y, 22, 8), rnd(4, 8), mixc('#6f4450', '#8a5648', rnd()), { nb: 2, a: rnd(.5, .85) })); } }
function chimney(c) { c.fillStyle = '#93605a'; c.fillRect(300, 640, 120, 230); c.fillStyle = '#7a4c50'; c.fillRect(284, 616, 152, 36); }
function buildAll() {
  withSeed(1, () => { A.hB = headSprites(3.4); A.hM = headSprites(1.6); A.hS = headSprites(.9); });
  withSeed(2, () => bodies(1.5)); A.jar = jarSprite(2.2); withSeed(3, () => rocket(1.5));
  A.glint = withSeed(4, () => mk(qcurve(-30, -190, -8, -232, -8, 8), 7, '#ffffff', { nb: 2, a: .8 }));
  const night = [[0, '#33406a'], [.45, '#5a6592'], [.75, '#a694ae'], [1, '#e3b9a0']], dawn = [[0, '#4a5a8a'], [.4, '#8a8fb4'], [.68, '#dcaea8'], [1, '#f6cf9e']];
  const roofBG = (stops, warm, prints, seed) => withSeed(seed, () => paint([0, 0, 1920, 1080], 1, [
    [c => { skyWash(c, 1920, 1080, stops); const m = MOON1, g = c.createRadialGradient(m.x, m.y, m.r, m.x, m.y, m.r * 2.1); g.addColorStop(0, 'rgba(255,240,214,.62)'); g.addColorStop(1, 'rgba(255,240,214,0)'); c.fillStyle = g; c.fillRect(0, 0, 1920, 1080); stars(c, warm ? 26 : 74, 0, 0, 1920, 560, (x, y) => Math.hypot(x - m.x, y - m.y) < m.r + 60); }, { v: .5, wob: 3 }],
    [c => { moonFace(c, MOON1, prints); }, { over: 1, e: .5, er: 12, wob: 3 }]]));
  A.sky1 = roofBG(night, 0, false, 11); A.sky6 = roofBG(dawn, 1, true, 12);
  A.town = withSeed(13, () => paint([0, 0, 1920, 1080], 1, [[c => houses(c, 700, 21, '#7d7ba0', .8, 0), { e: .7, am: .8 }]])); A.town2 = withSeed(14, () => paint([0, 0, 1920, 1080], 1, [[c => houses(c, 820, 23, '#5b5b84', 1.15, .55), { e: .8 }]]));
  const rf = w => withSeed(15, () => paint([0, 0, 1920, 1080], 1, [[c => { chimney(c); roof(c, w); }, { e: .9 }], [tiles, { e: .3 }], [c => { for (let i = 0; i < 5; i++) drawS(c, mk(qcurve(302, 672 + i * 34, 418, 672 + i * 34, 2, 8), 4, '#6b4048', { nb: 2, a: .7 })); }, {}]])); A.roof1 = rf(0); A.roof6 = rf(.8);
  // the tall sheet of the launch: 1920 × 4300
  A.tall = withSeed(16, () => paint([0, 0, 1920, 4300], 1, [[c => { skyWash(c, 1920, 4300, [[0, '#1d2747'], [.3, '#2c3a66'], [.55, '#4a588c'], [.8, '#6a74a6'], [.93, '#b6a0b8'], [1, '#e3b9a0']], 90); stars(c, 330, 0, 0, 1920, 2300, (x, y) => Math.hypot(x - 1500, y + 40) < 560); }, { v: .5 }], [c => { moonFace(c, { x: 1500, y: -40, r: 520 }); }, { over: 1, e: .5, er: 12 }]]));
  A.clouds = [0, 1, 2, 3].map(i => withSeed(40 + i, () => paint([-420, -170, 420, 150], 1, [[c => { const P = Array.from({ length: 16 }, (_, k) => { const a = k / 16 * 6.283; return [Math.cos(a) * 350 * rnd(.82, 1.1), Math.sin(a) * (Math.sin(a) > 0 ? 70 : 120) * rnd(.75, 1.15)]; }); blob(c, P); const g = c.createLinearGradient(0, -130, 0, 90); g.addColorStop(0, '#fffaf2'); g.addColorStop(.55, '#e8dce4'); g.addColorStop(1, '#a9a0c2'); fil(c, g); }, { e: .7, wob: 7, er: 16 }], [c => { c.filter = 'blur(9px)'; streaks(c, -300, -10, 300, 80, 8, '#a79cc0', .55, 26, 50); c.filter = 'none'; }, { e: 0 }]])));
  A.puff = [0, 1, 2].map(i => withSeed(50 + i, () => paint([-110, -110, 110, 110], 1, [[c => { blob(c, Array.from({ length: 11 }, (_, k) => { const a = k / 11 * 6.283, r = 88 * rnd(.8, 1.12); return [Math.cos(a) * r, Math.sin(a) * r]; })); const g = c.createRadialGradient(-20, -30, 10, 0, 0, 105); g.addColorStop(0, '#fffaf0'); g.addColorStop(.6, '#f2dcc8'); g.addColorStop(1, '#c9a9ae'); fil(c, g); }, { e: .7, wob: 5 }]])));
  // Moon panorama 3300 wide
  const gy = x => 720 + Math.sin(x * .0021) * 34 + Math.sin(x * .0057 + 1) * 13; A.gy = gy;
  const crater = (c, x, y, a) => { ell(c, x, y, a, a * .27); fil(c, '#a89a90'); ell(c, x + a * .08, y + a * .06, a * .86, a * .2); fil(c, '#c9bba8'); c.beginPath(); c.ellipse(x, y, a * 1.04, a * .29, 0, .25, 2.9); c.lineWidth = a * .06; c.strokeStyle = '#fff8ea'; c.stroke(); };
  const lunar = (w, seed, gf, cr) => withSeed(seed, () => paint([0, 0, w, 1080], 1, [[c => { skyWash(c, w, 1080, [[0, '#1f294b'], [.6, '#39466f'], [1, '#5a6289']], 40); stars(c, w / 13, 0, 0, w, 760); }, { v: .5 }],
    [c => { const P = [[-10, 1100]]; for (let x = -10; x <= w + 10; x += 36) P.push([x, gf(x) - 70 + Math.sin(x * .01) * 20 - fbm(x * .006) * 60]); P.push([w + 10, 1100]); poly(c, P); fil(c, '#a79fae'); }, { over: 1, e: .8 }],
    [c => { const P = [[-10, 1100]]; for (let x = -10; x <= w + 10; x += 36) P.push([x, gf(x)]); P.push([w + 10, 1100]); poly(c, P); const g = c.createLinearGradient(0, 690, 0, 1080); g.addColorStop(0, '#efe4cf'); g.addColorStop(1, '#bfae9f'); fil(c, g); cr.forEach(q => crater(c, ...q)); streaks(c, 0, 780, w, 1060, w / 70, '#b6a596', .35, 10, 26); }, { over: 1, e: .9 }]]));
  A.lunar = lunar(3300, 17, gy, [[380, 900, 120], [900, 820, 60], [1330, 960, 150], [1750, 810, 54], [2360, 905, 215], [2900, 830, 80], [3080, 990, 130]]);
  A.lunar5 = lunar(1920, 18, x => 860 - 90 * Math.exp(-Math.pow((x - 700) / 420, 2)) + Math.sin(x * .004) * 14, [[1420, 950, 130], [240, 960, 90], [1760, 905, 50]]);
  A.earth = withSeed(19, () => paint([-330, -330, 330, 330], 1.1, [[c => { ell(c, 0, 0, 300, 300); const g = c.createRadialGradient(90, -90, 30, 0, 0, 300); g.addColorStop(0, '#8cc4de'); g.addColorStop(.6, '#4f8fbd'); g.addColorStop(1, '#3a6a9e'); fil(c, g);
      c.save(); ell(c, 0, 0, 298, 298); c.clip(); for (const [x, y, r, q] of [[-90, -120, 95, '#9db07a'], [-150, 60, 80, '#c0b27c'], [110, 20, 105, '#8fa873'], [40, 190, 70, '#b9ad78'], [170, -170, 60, '#a3b588']]) { blob(c, Array.from({ length: 12 }, (_, i) => { const a = i / 12 * 6.283, k = r * rnd(.55, 1.3); return [x + Math.cos(a) * k, y + Math.sin(a) * k * .85]; })); fil(c, q); }
      for (let i = 0; i < 11; i++) { const y = rnd(-240, 240), x = rnd(-160, 160); drawS(c, mk(qcurve(x - 120, y, x + 120, y + rnd(-30, 30), rnd(-60, 60), 20), rnd(14, 34), '#ffffff', { a: .95, nb: 6 })); } c.restore(); }, { e: .7, er: 14, wob: 4 }],
    [c => { ell(c, 0, 0, 300, 300); const g = c.createLinearGradient(-230, 150, 120, -90); g.addColorStop(0, '#2c3560'); g.addColorStop(.4, '#6f78a0'); g.addColorStop(.75, '#ffffff'); fil(c, g); }, { e: 0, v: .25 }]]));
  A.saucer = withSeed(20, () => paint([-620, -260, 620, 330], 1.2, [[c => { ell(c, 0, 40, 580, 236); fil(c, '#dfe6ec'); }, { e: 1, er: 14 }], [c => { c.save(); ell(c, 0, 40, 580, 236); c.clip(); ell(c, 0, 14, 560, 214); c.lineWidth = 16; c.strokeStyle = '#6d93b8'; c.stroke(); for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283; ell(c, Math.cos(a) * 522, 14 + Math.sin(a) * 190, 11, 6); fil(c, '#6d93b8'); } c.restore(); }, { e: .4 }], [c => { ell(c, 0, 18, 440, 150); fil(c, '#b7c3d2'); }, { e: .8 }], [c => { ell(c, 0, 26, 428, 141); const g = c.createLinearGradient(-300, -100, 300, 170); g.addColorStop(0, '#f7f3f2'); g.addColorStop(.55, '#d3d7ea'); g.addColorStop(1, '#b4bcdc'); fil(c, g); }, { over: 1, e: .15, v: .3, g: .15 }]]));
  A.moonR = withSeed(33, () => paint([-160, -160, 160, 160], 1.4, [[c => moonFace(c, { x: 0, y: 0, r: 150 }), { e: .5 }]]));
  A.wood = withSeed(22, () => paint([0, 0, 1920, 1080], 1, [[c => { const g = c.createLinearGradient(0, 0, 0, 1080); g.addColorStop(0, '#6c5a7c'); g.addColorStop(.5, '#a87468'); g.addColorStop(1, '#8a5a5e'); c.fillStyle = g; c.fillRect(0, 0, 1920, 1080); }, {}], [c => { for (let r = 0; r < 8; r++) for (let x = -100; x < 2050; x += 230) { const X = x + (r % 2) * 115, Y = 120 + r * 140; drawS(c, mk(qcurve(X - 108, Y, X + 108, Y, 84, 14), rnd(10, 20), mixc('#6f4450', '#8a5648', rnd()), { nb: 5, a: .75 })); } }, { e: .3 }]]));
  A.spoon = paint([-24, -170, 24, 46], 1.6, [[c => { ell(c, 0, 14, 20, 28); fil(c, '#c3cbd3'); c.fillStyle = '#a7b2bd'; c.fillRect(-5, -160, 10, 150); }, { e: 1, er: 5, wob: 2 }]]);
}
