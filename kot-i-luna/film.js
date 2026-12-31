const cv = document.getElementById('c'), ctx = cv.getContext('2d'); PATC = ctx;
const BT = .6, BAR = 2.4;   // 100 bpm, 4/4
const T = { roof: 0, eyes: 3 * BAR, plan: 5 * BAR, launch: 9 * BAR, moon: 13 * BAR, dig: 15 * BAR, face: 17 * BAR, earth: 18 * BAR, home: 21 * BAR, milk: 23 * BAR, title: 25 * BAR, end: 28 * BAR + BT };
window.DUR = T.end;
const kf = (...k) => monotone(k), pulse = (t, a, d) => { const u = (t - a) / d; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; };
const blink = (t, ...at) => at.reduce((m, a) => m * (1 - pulse(t, a, .22)), 1);
let PAPERI, GRAINC, MF, MA;
const view = (c, k, wx, wy, sx = 960, sy = 475) => { c.translate(sx, sy); c.scale(k, k); c.translate(-wx, -wy); };

// ---------- scenes ----------
function sRoof(c, t) {
  const k = 1 + .1 * ss(seg(t, 1, 7.6)); view(c, k, 1010, 500, lerp(1010, 985, ss(seg(t, 1, 7.6))), 500);
  sp(c, A.sky1); spIn(c, A.town, 0, 0, 1, seg(t, 1.2, 2.2)); spIn(c, A.town2, 0, 0, 1, seg(t, 1.5, 2.6)); spIn(c, A.roof1, 0, 0, 1, seg(t, 1.8, 3));
  const p = seg(t, 2.1, 3.3), Y = roofY(985) + 14, K = .95; if (p <= 0) return;
  if (p < 1) { spIn(c, A.sitBack, 985, Y, K, p); if (p > .35) { c.globalAlpha = ss(seg(p, .35, .8)); catHead(c, A.hM, 985, Y - 292 * K, K, { back: 1 }); c.globalAlpha = 1; } return; }
  const g = ss(seg(t, 3.3, 3.8)); tail(c, 1060, Y - 16, .95 * g + .02, t, 1); sp(c, A.sitBack, 985, Y, K);
  const tilt = .1 * ss(seg(t, 4.4, 5)) - .04 * ss(seg(t, 6, 6.6));
  scarfTail(c, 940, Y - 222 * K, .85 * g + .01, t, -1, .75); sp(c, A.scarf, 985, Y - 226 * K, K * .85); catHead(c, A.hM, 985 + tilt * 60, Y - 300 * K, K, { back: 1, twitch: pulse(t, 3.9, .22) + pulse(t, 5.8, .2) }, tilt);
}
function sEyes(c, t) {
  const u = t - T.eyes; c.save(); view(c, 2.2 + .12 * ss(u / 4.8), 480, 560); sp(c, A.sky1); sp(c, A.town, 0, 0); sp(c, A.town2, 0, 0); c.restore();
  const y = 560 - 14 * ss(seg(u, .5, 2)), k = 3.05 + .2 * ss(seg(u, .3, 4.6)), lick = seg(u, 1.8, 2.7);
  scarfTail(c, 860, y + 330, 3, t, -1, .8); sp(c, A.sitFront, 960, y + 900, 3.0); sp(c, A.scarf, 960, y + 330, 3.0);
  catHead(c, A.hB, 960, y, k, { pup: lerp(.6, .96, eo(seg(u, .7, 1.3))), ly: -.75, lx: .15, moon: ss(seg(u, .2, .8)), open: blink(t, T.eyes + .35, T.eyes + 3.9) * lerp(1, 1.08, seg(u, .7, 1.3)), tongue: lick > 0 && lick < 1 ? ss(lick) : null, twitch: pulse(u, 3.1, .22) }, .035 * Math.sin(u * 1.1));
}
const PL = { can: 12.7, fun: 13.8, fin: 14.4, noz: 15, win: 15.6, cat: 14.6, jar: 17.4 };
function sPlan(c, t) {
  const k = 1.05 - .05 * ss(seg(t, 12, 19)); view(c, k, 960, 540, 960, 540);
  const x = 740, y = 965, K = 1.36, q = (s, a, d = .75) => spIn(c, s, x, y, K, seg(t, a, a + d)); q(A.rNoz, PL.noz, .5); q(A.rFin, PL.fin, .6); q(A.rCan, PL.can, .95); q(A.rFun, PL.fun, .6); q(A.rWin, PL.win, .5);
  const sh = seg(t, 13, 14); c.globalAlpha = .5; withSeed(8, () => drawS(c, mk(qcurve(470, 985, 1010, 990, 6, 20), 26, '#cdbfae', { nb: 7, a: .7 }), sh)); withSeed(9, () => drawS(c, mk(qcurve(1300, 985, 1690, 990, 6, 20), 26, '#cdbfae', { nb: 7, a: .7 }), seg(t, 15, 15.8))); c.globalAlpha = 1;
  const p = seg(t, PL.cat, PL.cat + 1.1), cx = 1490, cy = 975, ck = 1.18; if (p <= 0) return;
  const hit = t - PL.jar, sq = hit > 0 ? Math.exp(-hit * 7) * Math.cos(hit * 24) : 0, hy = cy - 300 * ck + sq * 16;
  if (p < 1) { spIn(c, A.sitFront, cx, cy, ck, p); c.globalAlpha = ss(seg(p, .4, .9)); catHead(c, A.hB, cx, cy - 300 * ck, ck, { lx: -1 }); c.globalAlpha = 1; return; }
  const g = ss(seg(t, 15.7, 16.2)); tail(c, cx + 100, cy - 14, 1.15 * g + .02, t, 1); sp(c, A.sitFront, cx, cy + 4, ck, 0, ck * (1 - sq * .03));
  const up = ss(seg(t, 16.4, 16.8)), proud = hit > .75;
  catHead(c, A.hB, cx, hy, ck, { lx: lerp(-1, 0, up), ly: hit < 0 ? -up : 0, pup: hit < 0 ? lerp(.7, 1, up) : .8, open: hit > 0 && hit < .35 ? .02 : 1, happy: proud ? 1 : 0, ear: hit > 0 ? .25 : 0 }, hit > .75 ? .04 * Math.sin((t - 18.1) * 2.2) : 0);
  if (t > 16.5) { const d = ei(seg(t, 16.6, PL.jar)), jy = lerp(-520, hy, d); sp(c, A.jar, cx, jy, ck * 1.02, hit < 0 ? .07 * Math.sin(t * 7) * (1 - d) : proud ? .04 * Math.sin((t - 18.1) * 2.2) : 0); }
  sp(c, A.scarf, cx, cy - 212 * ck, ck * .98); scarfTail(c, cx - 48, cy - 206 * ck, ck * .9, t, -1, .35);
}
// launch: one tall sheet
const rY = kf([24, 4040], [25.2, 3660], [26.4, 2760], [27.6, 1700], [28.8, 1010], [31.2, 760], [32.4, 690]), cY = kf([24.15, 3220], [25.3, 2960], [26.4, 2080], [27.6, 1010], [28.8, 330], [31.2, 20], [32.4, 0]);
const rX = y => 960 + 120 * Math.sin((4040 - y) / 760) * ss((4040 - y) / 900), L0 = 4040, L1 = 1010;
let TRAIL, CL;
function sLaunch(c, t) {
  const cy = cY(t), shake = t > 22.8 && t < 28.6 ? (t < 24 ? seg(t, 22.8, 24) * 4 : 5 * (1 - seg(t, 26.4, 28.6))) : 0, jx = (vnoise(t * 17) - .5) * shake * 2, jy = (vnoise(t * 19 + 50) - .5) * shake * 2;
  c.translate(jx, jy); c.drawImage(A.tall.cv, 0, cy, 1920, 1080, -14, -8, 1948, 1096);
  const dy = 3220 - cy; if (dy < 1300) { sp(c, A.town, 0, dy * .72); sp(c, A.town2, 0, dy * .88); sp(c, A.roof1, 0, dy); }
  for (const [x, y, k, s, par, dr] of CL) if (par < 1) { const Y = (y - cy) * par + 400; if (Y > -260 && Y < 1300) sp(c, A.clouds[s], x + t * dr, Y, k, 0, k, .8); }
  const y = rY(t), x = rX(y), p = clamp((L0 - Math.max(y, L1)) / (L0 - L1));
  c.save(); c.translate(0, -cy); const tf = 1 - ss(seg(t, 28.7, 29.9)); if (p > .002 && tf > 0) TRAIL.forEach(s => drawS(c, s, p, null, tf));
  if (t > 22.8) withSeed(71, () => { for (let i = 0; i < 26; i++) { const a = 22.9 + i * .085, u = (t - a) / 3.4, d = pick([-1, 1]), v = rnd(60, 300), q = rnd(.35, 1), s = i % 3, h = rnd(-10, 70); if (u <= 0 || u >= 1) continue; sp(c, A.puff[s], rX(4040) + d * v * eo(u) * 1.3, 4055 - h * eo(u), q * (.35 + eo(u) * 1.1), i + u, undefined, 1 - ss(seg(u, .55, 1))); } });
  const r = t < 24 ? jx * .006 : Math.atan2(rX(y) - rX(y + 60), 60) * (1 - ss(seg(t, 28, 29.4))) + .2 * ss(seg(t, 28.6, 31));
  if (t > 23.6 && t < 28.85) { const f = seg(t, 23.6, 24.1) * (1 - seg(t, 28.5, 28.85)), n = vnoise(t * 14); c.save(); c.translate(x, y - 6); c.rotate(r); for (const [w, l, col] of [[40, 190, '#e8a35a'], [26, 130, '#f6d584'], [13, 80, '#fffaf0']]) { blob(c, [[-w, 0], [w, 0], [w * .7, l * .4 * f], [0, l * f * (.8 + .4 * n)], [-w * .7, l * .4 * f]]); c.fillStyle = col; c.fill(); } c.restore(); }
  const bob = t > 29 ? Math.sin((t - 29) * 1.6) * 5 : 0;
  drawRocket(c, x, y + bob, .66, r, { exp: t < 24 ? { pup: .8, open: blink(t, 22.5) } : t < 28.6 ? { pup: .42, open: 1.25, ear: .95 } : { pup: 1.05, lx: .7, ly: -.8, open: blink(t, 29.6), moon: ss(seg(t, 29, 29.8)) } });
  c.restore();
  for (const [x, y, k, s, par, dr] of CL) if (par >= 1) { const Y = (y - cy) * par + 400; if (Y > -500 && Y < 1500) sp(c, A.clouds[s], x + t * dr, Y, k, 0, k, .96); }
}
// ---------- astronaut ----------
function astro(c, x, y, k, t, o = {}) {
  const air = o.air || 0, sq = o.sq || 0, hy = -80 + sq * 26, lean = o.lean || 0; c.save(); c.translate(x, y); c.scale(k, k); c.rotate(lean);
  tail(c, -44, hy - 6, .85, t, -1, 1.2);
  for (const m of [-1, 1]) { const fx = m * 34 + (m < 0 ? -air * 16 : air * 14), fy = -8 - air * (m < 0 ? 4 : 22); limb(c, [[m * 28, hy - 6], [m * 36 + air * 12 + sq * m * 14, (hy + fy) / 2], [fx, fy]], 46, 40, SUIT, SUITE); ell(c, fx + 7, fy, 30, 16); c.fillStyle = swatch('#8c9bb0'); c.fill(); }
  sp(c, A.suitTorso, 0, hy, 1);
  const H = o.hands || [[-96, hy - 40], [96, hy - 40]], arm = (m, h) => { const sx = m * 54, sy = hy - 122; limb(c, [[sx, sy], [(sx + h[0]) / 2 + m * 14, (sy + h[1]) / 2 + 12], h], 40, 34, SUIT, SUITE); ell(c, h[0], h[1], 20, 19); c.fillStyle = swatch(GIN); c.fill(); };
  arm(-1, H[0]); const Y = hy - 226 + sq * 8; catHead(c, A.hM, 0, Y, .96, o.exp || {}, o.tilt || 0); sp(c, A.jar, 0, Y, .98, o.tilt || 0);
  if (o.glow) { c.save(); c.globalCompositeOperation = 'source-over'; sp(c, A.earth, 78, Y - 92, .1, 0, .1, o.glow * .75); c.restore(); }
  sp(c, A.scarf, 0, hy - 128, .92); scarfTail(c, -40, hy - 122, .8, t, -1, o.wind ?? .6);
  if (o.spoon) { const h = H[1]; c.save(); c.translate(h[0], h[1]); c.rotate(o.spoon.r); sp(c, A.spoon, 0, 70, 1.15); if (o.spoon.dust > 0) { ell(c, 0, 78, 20 * o.spoon.dust, 13 * o.spoon.dust); c.fillStyle = swatch('#c9b79c'); c.fill(); } c.restore(); }
  arm(1, H[1]); c.restore();
}
const HOP = [0, 1, 2, 3].map(i => T.moon + i * 1.2), HX = i => 720 + i * 350, GY = 878;
function hopState(t) { let i = Math.floor((t - T.moon) / 1.2); if (i < 0) i = 0; if (i > 3) return { x: HX(4), z: 0, air: 0, sq: Math.exp(-(t - T.moon - 4.8) * 6) * .8, n: 4 };
  const u = (t - T.moon) / 1.2 - i, a = seg(u, .14, .96), z = 4 * a * (1 - a); return { x: HX(i) + 350 * a, z: z * 170, air: ss(z * 1.6), sq: u < .14 ? .9 * Math.sin(u / .14 * Math.PI) + (i ? .3 * (1 - u / .14) : 0) : u > .96 ? .5 : 0, n: i + (u > .96 ? 1 : 0) }; }
function prints(c, n) { for (let i = 0; i <= n; i++) for (const m of [-1, 1]) { c.save(); c.translate(HX(i) + m * 24, GY + 8 + m * 5); c.scale(1, .42); paw(c, 0, 0, .62, 1.57, '#93857c', .75); c.restore(); } }
function lunarProps(c, t) { sp(c, A.lunar); c.globalAlpha = .4; ell(c, 330, 866, 150, 20); fil(c, '#8d8088'); c.globalAlpha = 1; drawRocket(c, 330, 868, .82, -.07, { cat: false }); }
function sMoon(c, t) {
  const h = hopState(t), cam = kf([T.moon - .1, 900], [T.moon + 1.2, 1020], [T.moon + 4.8, 1960], [T.moon + 6, 2060])(t); view(c, 1, cam, 540, 960, 540); lunarProps(c, t); prints(c, h.n);
  for (let i = 1; i <= 4; i++) { const u = (t - T.moon - i * 1.2 + .05) / 1.5; if (u > 0 && u < 1) for (const m of [-1, 0, 1]) sp(c, A.puff[m + 1], HX(i) + m * 80 * eo(u), GY + 2 - 26 * eo(u), .16 + .4 * eo(u), m, .1 + .2 * eo(u), .75 * (1 - u)); }
  c.globalAlpha = .38 * (1 - h.z / 300); ell(c, h.x, GY + 4, 74 - h.z * .16, 13); fil(c, '#6f6472'); c.globalAlpha = 1;
  const f = h.air; astro(c, h.x, GY - h.z, .92, t, { air: f, sq: h.sq, lean: .07 * f, wind: .5 + .5 * f, exp: { lx: 1, pup: .9, happy: f > .75 ? 1 : 0 }, hands: [[-92 - f * 26, -120 - f * 86], [126 + f * 10, -120 - f * 80]], spoon: { r: 2.75 + f * .3 } });
}
const DIGX = 2110;
function sDig(c, t) {
  const u = t - T.dig, z = 1.42 + .12 * ss(u / 4.8); view(c, z, 2190, 678, 960, 470); lunarProps(c, t); prints(c, 4);
  const X = kf([0, 0], [.45, 0], [1.0, 1], [2.2, 1.0], [3.0, 2], [3.3, 2], [3.7, 3], [5.5, 3])(u), sc = u > 1 && u < 2.4 ? Math.sin((u - 1) / .6 * Math.PI) * 26 : 0;
  const K = [[134, -200, -3.5], [132, -112, -.35], [168, -222, -2.75], [172, -214, -1.15]], i = Math.min(2, Math.floor(X)), f = ss(X - i), m = j => lerp(K[i][j], K[i + 1][j], f), hx = m(0) + sc, hy = m(1) + Math.abs(sc) * .16, dig = 1 - Math.abs(clamp(X, 0, 2) - 1);
  c.globalAlpha = .4; ell(c, DIGX, GY + 6, 80, 14); fil(c, '#6f6472'); c.globalAlpha = 1;
  const sad = ss(seg(u, 3.9, 4.5)), look = u < 2.4 ? { lx: .9, ly: .7, pup: 1.02, mouth: 1 } : { lx: .75, ly: lerp(.2, .8, seg(u, 3.4, 4)), pup: lerp(1, .6, sad), sad, ear: sad, open: blink(t, T.dig + 3.05) };
  const d = u < 1.1 ? 0 : 1 - seg(u, 3.62, 4.3);
  astro(c, DIGX, GY, .92, t, { sq: .55 * dig, lean: .1 * dig, exp: look, wind: .25, hands: [[-88, -132 + 20 * dig], [hx, hy]], spoon: { r: m(2), dust: d * ss(seg(u, 1.1, 1.8)) } });
  withSeed(91, () => { for (let k = 0; k < 46; k++) { const a = T.dig + (k < 16 ? 1.05 + k * .08 : 3.62 + (k - 16) * .024), life = k < 16 ? .9 : 2.6, v = (t - a) / life, s = rnd(3, 9), ox = rnd(-18, 18), vx = rnd(-40, 40), vy = rnd(-70, -20); if (v <= 0 || v >= 1) continue; const bx = k < 16 ? DIGX + 150 : DIGX + 226, by = k < 16 ? GY - 6 : GY - 170; ell(c, bx + ox + vx * v, by + vy * v * (k < 16 ? 1 : .2) + (k < 16 ? 70 : 160) * v * v, s, s * .8); c.fillStyle = rgba(k < 16 ? '#a8937a' : '#8f7a62', .95 * (1 - v * v)); c.fill(); } });
}
function sFace(c, t) {
  const u = t - T.face; c.save(); view(c, 1.9, 1500, 330); sp(c, A.lunar); c.restore(); const g = ss(seg(u, 1.35, 2.1)), y = 520 + 10 * ss(u / 1.4) - 22 * g, k = 2.25 + .08 * u;
  sp(c, A.suitTorso, 960, y + 560, 2.9); const sd = 1 - ss(seg(u, 1.5, 1.95)) * .9;
  const br = Math.sin(u * 2.4) * 4; catHead(c, A.hB, 960, y + br, k, { sad: sd, ear: lerp(1.05, .1, ss(seg(u, 1.5, 2))), pup: lerp(.62, 1.05, g), lx: lerp(-.2, .7, g), ly: lerp(.8, -.8, g), open: blink(t, T.face + .55) * lerp(.88, 1.1, g), earth: ss(seg(u, 1.75, 2.2)) }, lerp(.05, -.03, g)); sp(c, A.jar, 960, y + br, k * 1.02, lerp(.05, -.03, g));
  sp(c, A.earth, 1205, y - 215, .24, 0, .24, .6 * ss(seg(u, 1.3, 2))); sp(c, A.scarf, 960, y + 305, 2.7);
}
const EA = [1235, 385];
function sEarth(c, t) {
  const u = t - T.earth, z = 1.42 - .42 * ss(u / 5.2); view(c, z, lerp(820, 960, ss(u / 5.2)), lerp(560, 475, ss(u / 5.2))); sp(c, A.lunar5);
  const p = seg(u, .5, 2.5), eg = ss(p); const g = c.createRadialGradient(EA[0], EA[1], 250, EA[0], EA[1], 520); g.addColorStop(0, `rgba(190,220,236,${.5 * eg})`); g.addColorStop(1, 'rgba(190,220,236,0)'); c.fillStyle = g; c.fillRect(600, 0, 1320, 780); if (p >= 1) sp(c, A.earth, ...EA, .96, -.05 + u * .012); else if (p > 0) { // painted in with one spiral stroke
    const q = mkcv(A.earth.cv.width, A.earth.cv.height).getContext('2d'), R = q.canvas.width / 2; q.translate(R, R); q.lineCap = q.lineJoin = 'round'; for (const [o, w] of [[0, 118], [9, 128], [-7, 122]]) { q.beginPath(); for (let i = 0; i <= 240 * ss(p); i++) { const a = i / 240 * 6.283 * 4.2, r = i / 240 * (R - 36) + o + vnoise(i * .4 + o) * 9; i ? q.lineTo(Math.cos(a) * r, Math.sin(a) * r * .98) : q.moveTo(0, 0); } q.lineWidth = w; q.stroke(); }
    q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-in'; q.drawImage(A.earth.cv, 0, 0); sp(c, { ...A.earth, cv: q.canvas }, ...EA, .96, -.05 + u * .012); }
  c.save(); const P = [[-10, 1100]]; sp(c, A.hill5); c.restore();
  const X = 690, Y = 786, K = .86, up = ss(seg(u, 1.6, 2.2)); tail(c, X + 66, Y - 14, .85, t * (1 + .0), 1, .5 + up * .7); sp(c, A.suitBack, X, Y, K); const r = .1 * up; catHead(c, A.hM, X + r * 50, Y - 300 * K, K, { back: 1, ear: 1 - up, twitch: pulse(u, 4.85, .25) }, r); sp(c, A.jar, X + r * 50, Y - 300 * K, K, r); sp(c, A.scarf, X, Y - 206 * K, K * .85); scarfTail(c, X - 40, Y - 200 * K, .76, t, -1, .3);
  const w = u - 4.8; if (w > 0) { const lx = 1090, ly = 505, a = eo(w / .35), f = 1 + .12 * Math.sin(t * 5) + Math.exp(-w * 4) * 1.6, q = c.createRadialGradient(lx, ly, 1, lx, ly, 46 * f); q.addColorStop(0, `rgba(255,226,130,${.95 * a})`); q.addColorStop(.25, `rgba(255,206,100,${.5 * a})`); q.addColorStop(1, 'rgba(255,200,90,0)'); c.fillStyle = q; c.fillRect(lx - 90, ly - 90, 180, 180); ell(c, lx, ly, 6 * a, 6 * a); fil(c, '#fff6cf'); }
}
function milkMoon(c, cx, cy, rx, ry, en, t) {               // the Moon's reflection: the painted Moon cut into slices that ripple
  const g = c.createRadialGradient(0, 0, rx * .7, 0, 0, rx * 1.9); g.addColorStop(0, 'rgba(255,248,226,.75)'); g.addColorStop(1, 'rgba(255,248,226,0)'); c.save(); c.translate(cx, cy); c.scale(1, ry / rx); c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx * 1.9, 0, 7); c.fill(); c.restore();
  const n = Math.max(12, Math.round(ry)), im = A.moonR.cv, sh = im.height / n, k = 160 / 150; for (let i = 0; i < n; i++) { const v = (i + .5) / n * 2 - 1, o = (Math.sin(v * 9 + t * 9) * 26 + Math.sin(v * 17 - t * 6) * 14) * en * rx / 158; c.drawImage(im, 0, i * sh, im.width, sh, cx - rx * k + o, cy + (i / n * 2 - 1) * ry * k, rx * 2 * k, 2 * ry * k / n + .8); }
}
function sHome(c, t) {
  const u = t - T.home, z = 1 + .13 * ss(u / 5); view(c, z, lerp(960, 800, ss(u / 5)), lerp(500, 620, ss(u / 5)), 960, 500); sp(c, A.sky6); sp(c, A.town); sp(c, A.town2); sp(c, A.roof6);
  drawRocket(c, 1590, roofY(1590) + 20, .6, .05, { cat: false }); sp(c, A.jar, 1390, roofY(1390) - 40, .42, 1.45);
  const sx = 640, sy = roofY(640) - 12; c.globalAlpha = .35; ell(c, sx, sy + 40, 118, 14); fil(c, '#4a3040'); c.globalAlpha = 1; sp(c, A.saucer, sx, sy, .2); milkMoon(c, sx + 16, sy + 5, 34, 12, .03, t);
  const X = 985, Y = roofY(985) + 14, K = .95, tr = seg(u, 2.4, 2.75); tail(c, 1060, Y - 16, .95, t, 1, 1); sp(c, tr > .5 ? A.sitFront : A.sitBack, X, Y, K); scarfTail(c, 940, Y - 222 * K, .85, t, -1, .6); sp(c, A.scarf, X, Y - 226 * K, K * .85);
  const sqx = Math.abs(Math.cos(tr * Math.PI)); c.save(); c.translate(X - 10 * ss(seg(u, 2.75, 3.2)), Y - 300 * K); c.scale(Math.max(.35, sqx), 1); catHead(c, A.hM, 0, 0, K, tr <= .5 ? { back: 1, twitch: pulse(u, 2.1, .25) } : { lx: -1.1, ly: .8, pup: lerp(.6, 1.05, seg(u, 3, 3.4)), open: blink(t, T.home + 3.7) }, tr > .5 ? -.12 * ss(seg(u, 2.8, 3.2)) : .05); c.restore();
}
const LAPS = [2.4, 3.0, 3.6, 4.2];
function sMilk(c, t) {
  const u = t - T.milk, z = 1.0 + .06 * ss(u / 4.8); view(c, z, 960, 520, 960, 500); sp(c, A.wood);
  const dn = ss(seg(u, 1.5, 2.3)), lap = LAPS.reduce((m, a) => m + pulse(u, a - .2, .4), 0), hy = 312 + 72 * dn + lap * 12, en = clamp(LAPS.reduce((m, a) => m + (u > a ? Math.exp(-(u - a) * 1.6) : 0), 0)) + .05;
  sp(c, A.sitFront, 960, 870, 1.95); c.globalAlpha = .35; ell(c, 975, 735, 690, 285); fil(c, '#3d2836'); c.globalAlpha = 1; sp(c, A.saucer, 960, 665, 1.16);
  c.save(); ell(c, 960, 695, 494, 162); c.clip(); milkMoon(c, 1105, 712, 200, 84, en, t); LAPS.forEach(a => { for (const d of [0, .28]) { const v = (u - a - d) / 1.7; if (v > 0 && v < 1) { ell(c, 960, 640, 40 + 440 * v, 14 + 150 * v); c.lineWidth = 7 * (1 - v) + 1; c.strokeStyle = `rgba(120,140,175,${.55 * (1 - v)})`; c.stroke(); } } }); c.restore();
  sp(c, A.scarf, 960, hy + 136, 1.8); catHead(c, A.hB, 960, hy, 1.75, { lx: lerp(.8, 0, dn), ly: .9, pup: lerp(.6, .84, seg(u, .4, .9)), happy: u > 2 ? 1 : 0, open: blink(t, T.milk + 1.2), lap: clamp(lap), moon: ss(seg(u, .3, .9)) }, lerp(.05, 0, dn));
}
function sTitle(c, t) {
  const u = t - T.title; const b = Math.sin(u * 2) * 3; const p = seg(u, .4, 1.4); 
  if (p > .3) { c.globalAlpha = ss(seg(p, .3, .9)); sp(c, A.sitFront, 960, 500, .92); catHead(c, A.hB, 960, 258 + b, .98, { happy: 1 }, .03 * Math.sin(u * 1.4)); sp(c, A.scarf, 960, 330 + b * .5, .92); c.globalAlpha = 1; }
  c.save(); c.globalAlpha = .4 * p; ell(c, 960, 505, 270, 34); fil(c, '#cdbfae'); c.restore(); spIn(c, A.saucer, 960, 440, .5, p); if (p > .6) { c.globalAlpha = seg(p, .6, 1); milkMoon(c, 1015, 453, 88, 36, .04, t); c.globalAlpha = 1; }
  withSeed(77, () => drawS(c, mk(qcurve(600, 760, 1320, 752, -10, 30), 13, '#5a6592', { nb: 6, a: .75, rough: .3 }), seg(u, 1.5, 2.2)));
  const s = u - 2.4; if (s > 0) paw(c, 1492, 590, 1.55 * (1 + .5 * Math.exp(-s * 16)), .32, RED, clamp(s * 12) * .92);
}
// ---------- sheet composition ----------
const SC = [['roof', sRoof, 'frame', 1.8], ['eyes', sEyes, 'frame', .6], ['plan', sPlan, 'sheet', .8], ['launch', sLaunch, 'grow', .7, 1], ['moon', sMoon, 'frame', .75, 1], ['dig', sDig, 'frame', .6], ['face', sFace, 'frame', .6], ['earth', sEarth, 'frame', .7], ['home', sHome, 'frame', .9, 1], ['milk', sMilk, 'frame', .6], ['title', sTitle, 'sheet', .9]].map(a => ({ id: a[0], t0: T[a[0]], fn: a[1], mask: a[2], w: a[3], fresh: a[4] }));
const FM = {}; const fullMask = k => { if (!FM[k]) { FM[k] = mkcv(W, H); drawMask(FM[k].getContext('2d'), k === 'frame' ? MF : MA, 1); } return FM[k]; };
function maskTo(q, L, k, p) { p >= 1 ? q.drawImage(fullMask(k), 0, 0) : drawMask(q, L, p); }
function layer(s, t) {
  const p = seg(t, s.t0, s.t0 + s.w); if (p <= 0) return;
  if (s.fresh && p < 1) { const m = tmp('m'); drawMask(m, MA, clamp(p * 1.5)); m.globalCompositeOperation = 'source-in'; m.drawImage(PAPERI, 0, 0); ctx.drawImage(m.canvas, 0, 0); }
  else if (s.fresh) ctx.drawImage(PAPERI, 0, 0);
  const q = tmp('s'); q.fillStyle = '#ffffff'; q.fillRect(0, 0, W, H); q.save(); s.fn(q, t); q.restore(); q.globalAlpha = 1;
  q.globalCompositeOperation = 'multiply'; q.drawImage(PAPERI, 0, 0); q.globalCompositeOperation = 'overlay'; q.globalAlpha = .5; q.drawImage(GRAINC, 0, 0); q.globalAlpha = 1; q.globalCompositeOperation = 'source-over';
  const m = tmp('m'); if (s.mask === 'frame') maskTo(m, MF, 'frame', p); else if (s.mask === 'sheet') maskTo(m, MA, 'full', p); else { maskTo(m, MF, 'frame', p); const g = seg(t, 23.7, 24.7); if (g > 0) maskTo(m, MA, 'full', g); }
  q.globalCompositeOperation = 'destination-in'; q.drawImage(m.canvas, 0, 0); q.globalCompositeOperation = 'source-over'; ctx.drawImage(q.canvas, 0, 0);
}
// ---------- the cat's logbook ----------
const PW = '#fff7e8';
const TX = [ // id, text, x, y, size, t0, t1, opts
  ['n1', 'Ночь первая. Луна — это блюдце молока.', 960, 988, 66, 2.2, 7.4, { spd: .03 }], ['n2', 'Надо лететь.', 960, 988, 66, 8.9, 12.0],
  ['h2', 'Корабль', 150, 130, 92, 12.5, 21.6, { al: 'left' }], ['l1', 'бидон (под молоко)', 150, 520, 50, 13.5, 21.6, { al: 'left', ld: [470, 545, 618, 610, 16] }], ['l2', 'воронка', 960, 235, 50, 14.3, 21.6, { al: 'left', ld: [948, 240, 790, 340, 18] }], ['l3', 'совки', 260, 800, 50, 14.95, 21.6, { al: 'left', ld: [378, 812, 525, 880, 14] }], ['l4', 'окошко', 985, 640, 50, 16, 21.6, { al: 'left', ld: [972, 650, 806, 692, 14] }],
  ['l5', 'шлем: банка от варенья', 1490, 1036, 50, 17.6, 21.6], ['go', 'Пуск!', 1290, 470, 190, 23.35, 25.75, { col: PW, halo: '#4a5684', drift: 1 }], ['q', 'Тихо.', 480, 560, 100, 28.95, 31.45, { col: PW, halo: '#28345c' }],
  ['n4', 'Молока нет. Одна пыль.', 960, 988, 66, 39.4, 43.3], ['n5', 'Зато отсюда видно дом.', 960, 988, 66, 45.4, 50.4], ['l6', 'дом', 912, 664, 66, 48.15, 50.45, { al: 'center', col: PW, halo: '#39466f', ld: [938, 632, 1078, 514, -16], ink: PW }],
  ['n6', 'Ночь седьмая. Дома.', 960, 988, 66, 51.0, 55.1], ['n7', 'Вот она где.', 960, 988, 66, 56.0, 60.0], ['tt', 'Кот и Луна', 960, 670, 190, 61.0, 99, { font: 'Cormorant', wt: 'italic 500', spd: .09 }], ['e', 'Экспедиция окончена. Молоко найдено.', 960, 850, 62, 62.4, 99, { spd: .03 }]];
const wr = a => a[1].length * (a[7]?.spd ?? .036), fnt = a => `${a[7]?.wt || 600} ${a[4]}px ${a[7]?.font || 'Caveat'}`;
function geo(a) { ctx.font = fnt(a); const w = ctx.measureText(a[1]).width, al = a[7]?.al || 'center'; return [al === 'left' ? a[2] : a[2] - w / 2, w]; }
function writeText(t) {
  for (const a of TX) { const [, txt, , y, size, t0, t1, o = {}] = a, f = 1 - ss(seg(t, t1 - .3, t1)); if (t < t0 || f <= 0) continue; const p = seg(t, t0, t0 + wr(a)), [x0, w] = geo(a), Y = y - (o.drift ? 260 * ei(seg(t, 24.4, 25.8)) * -1 : 0);
    ctx.save(); ctx.globalAlpha = f; if (o.ld) { const [a1, b1, a2, b2, bd] = o.ld, m = Math.max(1, Math.round(16 * seg(t, t0 - .1, t0 + .5))); inkL(ctx, qcurve(a1, b1, a2, b2, bd, 16).slice(0, m + 1), 2.6, .8, o.ink || INK); if (m >= 16) { ell(ctx, a2, b2, 4.5, 4.5); fil(ctx, o.ink || INK); } }
    ctx.font = fnt(a); ctx.textBaseline = 'middle'; ctx.beginPath(); ctx.rect(x0 - 40, Y - size, (w + 80) * p, size * 2); ctx.clip(); ctx.shadowColor = o.halo || PAPER; ctx.shadowBlur = 14; ctx.fillStyle = rgba(o.col || INK, .92); ctx.fillText(txt, x0, Y); ctx.shadowBlur = 0; ctx.fillText(txt, x0, Y); ctx.restore(); }
}
window.TEXTS = t => TX.filter(a => t >= a[5] + wr(a) && t < Math.min(a[6], T.end) - .3).map(a => { const [x, w] = geo(a); return { id: a[0], text: a[1], x0: x, y0: a[3] - a[4] / 2, x1: x + w, y1: a[3] + a[4] / 2 }; });
window.render = t => {
  t = clamp(t, 0, T.end); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.drawImage(PAPERI, 0, 0);
  let i = SC.length - 1; while (i > 0 && t < SC[i].t0) i--; if (i > 0 && t < SC[i].t0 + SC[i].w) layer(SC[i - 1], t); layer(SC[i], t); writeText(t);
};
// ---------- sound cues ----------
const EV = window.EV = []; const ev = (t, type, o = {}) => EV.push({ t, type, ...o });
SC.forEach(s => ev(s.t0, 'brush', { d: s.w + .15, g: s.t0 ? .8 : 1 })); ev(1.2, 'brush', { d: 1.4, g: .6, pan: -.4 }); ev(2.1, 'brush', { d: 1.1, g: .7 });
TX.forEach(a => ev(a[5], a[0] === 'tt' ? 'brush' : 'pencil', { d: wr(a), g: a[0] === 'tt' ? .7 : 1, pan: (a[2] - 960) / 1400 })); ev(9.05, 'lick');
for (const [k, d] of [['can', .95], ['fun', .6], ['fin', .6], ['noz', .5], ['win', .5], ['cat', 1.1]]) ev(PL[k], 'brush', { d, g: .8, pan: k === 'cat' ? .35 : -.2 });
ev(PL.jar, 'jar'); ev(18.2, 'mrr'); ev(22.8, 'fuse', { d: 1.2 }); ev(24, 'blast', { d: 4.8 }); HOP.forEach((a, i) => { ev(a + .16, 'spring'); ev(a + 1.15, 'land', { pan: -.1 + i * .1 }); });
ev(37.0, 'dig'); [37.6, 38.2].forEach(a => ev(a, 'scrape')); ev(39.6, 'dust', { d: 2 }); ev(42.2, 'shine'); ev(43.7, 'brush', { d: 2, g: .8, pan: .3 }); ev(48, 'window'); ev(52.5, 'drip'); ev(52.8, 'mrrq'); LAPS.forEach(a => ev(T.milk + a, 'lap')); ev(57.4, 'purr', { d: 9.4 }); ev(60.4, 'brush', { d: 1, g: .7 }); ev(61.5, 'brush', { d: .7, g: .6 }); ev(62.4, 'stamp'); EV.sort((a, b) => a.t - b.t);
window.TL = { T, BT, BAR, TX: TX.map(a => ({ id: a[0], text: a[1], t0: a[5], t1: Math.min(a[6], T.end) })) };
(async () => {
  PAPERI = new Image(); PAPERI.src = 'paper.jpg'; await PAPERI.decode(); await Promise.all(['600 60px Caveat', 'italic 500 60px Cormorant'].map(f => document.fonts.load(f, 'Кот и Луна')));
  if (location.search.includes('noart') || !window.requestAnimationFrame) { window.READY = true; return; }
  initNoise(); buildAll();
  A.hill5 = (() => { const cv = mkcv(1920, 1080), c = cv.getContext('2d'); const f = x => 860 - 90 * Math.exp(-Math.pow((x - 700) / 420, 2)) + Math.sin(x * .004) * 14; const P = [[-10, 1100]]; for (let x = -10; x <= 1930; x += 12) P.push([x, f(x) - 1]); P.push([1930, 1100]); poly(c, P); c.save(); c.clip(); c.drawImage(A.lunar5.cv, 0, 0); c.restore(); return { cv, x0: 0, y0: 0, x1: 1920, y1: 1080, s: 1 }; })();
  GRAINC = mkcv(W, H); { const g = GRAINC.getContext('2d'), im = g.createImageData(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const n = (y & 1023) * NT + (x & 1023), v = 128 + (NG[n] - .5) * 120 + (NG[((y * 2) & 1023) * NT + ((x * 2 + 300) & 1023)] - .5) * 70, i = (y * W + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }
  MF = maskStrokes(95, 52, 1825, 898, 8, 501, 44); MA = maskStrokes(-120, -60, 2040, 1140, 9, 502, 10);
  TRAIL = withSeed(61, () => { const path = (o, w) => { const P = []; for (let i = 0; i <= 150; i++) { const y = lerp(L0, L1, i / 150); P.push([rX(y) + o + (vnoise(i * .16 + o) - .5) * w, y]); } return P; }; const S = []; S.push(mk(path(0, 26), 86, '#fff3dd', { prof: 'even', nb: 0, a: .93, rib: 1, rough: .28 })); for (const [o, w, col, a] of [[-26, 30, '#f3bd84', .75], [24, 26, '#eea873', .7], [0, 34, '#fffaf0', .9]]) S.push(mk(path(o, 22), w, col, { prof: 'even', nb: 7, a, rough: .5, rib: .5 })); return S; });
  CL = withSeed(62, () => [[300, 3050, 1.0, 0, .8, 6], [1650, 2900, .9, 1, .8, -5], [1300, 2560, 1.15, 2, .85, 4], [420, 2360, 1.3, 3, .85, -4], [200, 2900, 1.7, 1, 1.25, 10], [1760, 2620, 1.9, 0, 1.25, -9], [560, 2250, 1.5, 2, 1.3, 6], [1500, 2080, 1.4, 3, 1.3, -6]]);
  window.READY = true;
})();
