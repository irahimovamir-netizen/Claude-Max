// Everything painted by hand onto canvases: faces, clothes and skins.
window.G = window.G || {}; window.G.loads = []; // pictures still on their way
(function () {
  const G = window.G;

  G.rng = function (seed) {
    let s = seed >>> 0 || 1;
    return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  };

  G.canvas = function (w, h, draw) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    draw(c.getContext('2d'), w, h); return c;
  };

  G.tex = function (canvas, rx, ry) {
    const t = new THREE.CanvasTexture(canvas);
    t.colorSpace = THREE.SRGBColorSpace;
    if (rx) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry || 1); }
    t.anisotropy = 4;
    return t;
  };

  G.shade = function (hex, k) { // k<0 darker, k>0 lighter
    const n = parseInt(hex.slice(1), 16);
    const f = v => Math.max(0, Math.min(255, Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k)));
    return '#' + ((1 << 24) + (f(n >> 16) << 16) + (f((n >> 8) & 255) << 8) + f(n & 255)).toString(16).slice(1);
  };
  const shade = G.shade;

  function blob(c, x, y, rx, ry, color, a) {
    c.save(); c.translate(x, y); c.scale(rx, ry);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, color); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.globalAlpha = a; c.fillStyle = g; c.beginPath(); c.arc(0, 0, 1, 0, 7); c.fill(); c.restore();
  }
  G.blob = blob;

  G.speckle = function (c, w, h, n, colors, r, seed) {
    const rnd = G.rng(seed || 7);
    for (let i = 0; i < n; i++) {
      c.fillStyle = colors[(rnd() * colors.length) | 0]; c.globalAlpha = 0.04 + rnd() * 0.12;
      const s = 1 + rnd() * r; c.fillRect(rnd() * w, rnd() * h, s, s);
    }
    c.globalAlpha = 1;
  };

  // --- Eyes -----------------------------------------------------------------
  function eye(c, x, y, w, h, f, side) {
    blob(c, x, y - 2, w * 1.25, h * 2.1, f.socket || shade(f.skin, -0.55), f.tired ? 0.95 : 0.65);
    c.save(); c.translate(x, y); if (f.slant) c.rotate(side * f.slant);
    c.beginPath(); c.moveTo(-w / 2, 0);
    c.quadraticCurveTo(0, -h * 1.15, w / 2, 0); c.quadraticCurveTo(0, h * 0.95, -w / 2, 0);
    c.save(); c.clip();
    c.fillStyle = f.white || '#e6dfd2'; c.fillRect(-w, -h, w * 2, h * 2);
    const ir = h * 0.78;
    c.fillStyle = f.iris || '#4b3626'; c.beginPath(); c.arc(0, -1, ir, 0, 7); c.fill();
    c.fillStyle = '#050404'; c.beginPath(); c.arc(0, -1, ir * (f.pupil || 0.5), 0, 7); c.fill();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(ir * 0.35, -ir * 0.5, ir * 0.22, 0, 7); c.fill();
    c.fillStyle = 'rgba(0,0,0,.35)'; c.fillRect(-w, -h * 1.2, w * 2, h * 0.75);
    c.restore();
    c.lineWidth = f.lashes ? 5 : 3; c.strokeStyle = f.lashes ? '#140d0b' : shade(f.skin, -0.7);
    c.beginPath(); c.moveTo(-w / 2, 0); c.quadraticCurveTo(0, -h * 1.15, w / 2, 0); c.stroke();
    c.restore();
    if (f.age > 0.4) {
      c.strokeStyle = shade(f.skin, -0.4); c.lineWidth = 2; c.globalAlpha = 0.6;
      for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(x + side * w * 0.6, y + i * 7 - 6); c.lineTo(x + side * w * 0.95, y + i * 12 - 14); c.stroke(); }
      c.beginPath(); c.arc(x, y + 4, w * 0.6, 0.4, 2.7); c.stroke(); c.globalAlpha = 1;
    }
  }

  // Uneven colour under the skin: blood, sun and age. Painted once, laid over every face.
  let layers; const skinLayers = () => layers || (layers = (() => {
    const w = 1024, h = 512, make = f => G.canvas(w, h, c => { const im = c.createImageData(w, h), d = im.data; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = f(x / w, y / h, x, y), i = (y * w + x) * 4; d[i] = q[0]; d[i + 1] = q[1]; d[i + 2] = q[2]; d[i + 3] = q[3] * 255; } c.putImageData(im, 0, 0); });
    return { blood: make((u, v) => { const n = G.fbm(u * 2, v, 9, 4), k = G.fbm(u * 2, v, 60, 2); return [150, 40, 28, Math.max(0, (n - 0.44) * 0.95 + (k - 0.5) * 0.3)]; }), pale: make((u, v) => { const n = G.fbm(u * 2 + 0.37, v + 0.2, 7, 4); return [250, 222, 178, Math.max(0, (n - 0.5) * 0.7)]; }), grit: make((u, v) => { const n = G.fbm(u * 2, v, 120, 2); return [40, 18, 10, Math.max(0, (n - 0.56) * 0.9)]; }) };
  })());

  // Head textures wrap a sphere: the face is centred at x=256 of a 1024x512 sheet
  // (drawn at whatever size the canvas has). The bones, lids and nose are real geometry,
  // so paint only carries colour. m = mutation while a disguise fails: grin, slip, eyes (each 0..1)
  G.paintFace = function (c, f, m) {
    m = m || {}; const k = c.canvas.width / 1024; c.setTransform(k, 0, 0, k, 0, 0);
    const cx = 256, slip = (m.slip || 0) * 62, skin = f.skin, age = f.age || 0, n = parseInt(skin.slice(1), 16), dark = 1 - ((n >> 16) + (n >> 8 & 255)) / 510, rosy = f.blush || (dark > 0.5 ? '#6b2a1c' : '#b04a38');
    c.globalAlpha = 1; c.fillStyle = skin; c.fillRect(0, 0, 1024, 512);
    // forehead yellow, middle red, jaw cool: the three bands of every face
    blob(c, cx, 165, 130, 62, '#d8b26a', 0.16); blob(c, cx, 382, 120, 62, dark > 0.5 ? '#20130c' : '#6f7478', f.stubble ? 0.34 : 0.14);
    const Q = f.photo && G.PHOTO && G.PHOTO[f.photo], ph = Q && Q.im;
    const L = skinLayers(); c.globalAlpha = ph ? 0.2 : 0.36; c.drawImage(L.blood, 0, 0, 1024, 512); c.globalAlpha = 0.3; c.drawImage(L.pale, 0, 0, 1024, 512); c.globalAlpha = 0.6; c.drawImage(L.grit, 0, 0, 1024, 512); c.globalAlpha = 1;
    const R0 = G.rng((f.seed || 3) + 60); for (let i = 0; i < (ph ? 0 : 46); i++) { const x = cx + (R0() - 0.5) * 300, y = 150 + R0() * 270; blob(c, x, y, 1 + R0() * 1.5, 1 + R0() * 1.5, shade(skin, -0.55), 0.35 + R0() * 0.4); }
    if (age > 0.5 && !ph) for (let i = 0; i < 20; i++) blob(c, cx + (R0() - 0.5) * 330, 110 + R0() * 260, 3 + R0() * 7, 3 + R0() * 5, '#6b4024', 0.4 * age);
    if (ph) { c.save(); if (slip) { c.translate(cx, 246); c.rotate(m.slip * 0.3); c.scale(1, 1 + m.slip * 0.75); c.translate(-cx, -246); const a = 1 + slip / 220; c.translate(0, 246 + slip - 246 * a); c.scale(1, a); } c.drawImage(ph, 0, 0, 512, 512); c.restore(); }
    if (f.veins && !ph) {
      const r = G.rng(f.seed || 5); c.strokeStyle = f.veins; c.lineWidth = 1.6; c.globalAlpha = 0.5;
      for (let i = 0; i < 34; i++) { let x = r() * 512, y = r() * 512; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 44; y += (r() - 0.3) * 34; c.lineTo(x, y); } c.stroke(); }
      c.globalAlpha = 1;
    }
    for (const s of [-1, 1]) { if (!ph) blob(c, cx + s * 74, 292, 46, 34, rosy, (age > 0.6 ? 0.24 : 0.34)); blob(c, cx + s * 206, 252, 40, 50, rosy, 0.4); if (f.gaunt && !ph) blob(c, cx + s * 78, 326, 32, 50, shade(skin, -0.75), 0.55); }
    if (f.hairline) { // scalp under the hair, ending in single hairs
      const r = G.rng(31), edge = a => 512 / Math.PI * (0.93 + 1.15 * G.smoothstep(0.6, 1.5, Math.abs(a))), ang = x => { let a = (x - 256) / 1024 * 2 * Math.PI; return a > Math.PI ? a - 2 * Math.PI : a; }; c.fillStyle = c.strokeStyle = f.hairline; c.globalAlpha = 0.93; c.beginPath(); c.moveTo(0, 0); c.lineTo(1024, 0); for (let i = 64; i >= 0; i--) c.lineTo(i * 16, edge(ang(i * 16)) - 9); c.fill(); c.lineWidth = 0.8; for (let i = 0; i < 3400; i++) { const x = r() * 1024, e = edge(ang(x)), y = e - 16 + Math.pow(r(), 1.6) * 24; c.globalAlpha = 0.65; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 7, y - 9 - r() * 9); c.stroke(); } c.globalAlpha = 1; }
    if (f.blank) { // only the hollows where a face should be
      blob(c, cx - 58, 246, 40, 34, '#000', f.blank); blob(c, cx + 58, 246, 40, 34, '#000', f.blank); blob(c, cx, 340, 46, 14, '#000', f.blank * 0.8); if (f.tile) G.overlay(c, f.tile[0], 1024, 512, f.tile[1], f.tile[2]); (f.wounds || []).forEach(q => G.paintWound(c, ...q));
      return;
    }
    if (f.clown && !ph) {
      c.fillStyle = '#e4dfd4'; c.beginPath(); c.ellipse(cx, 280, 118, 148, 0, 0, 7); c.fill(); c.globalAlpha = 0.55; c.drawImage(L.grit, 0, 0, 1024, 512); c.globalAlpha = 1; G.speckle(c, 380, 440, 500, ['#8c7f74', '#a8877a', '#fff'], 5, 11);
      c.fillStyle = '#28587c'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * 58, 178); c.lineTo(cx + s * 86, 246); c.lineTo(cx + s * 58, 306); c.lineTo(cx + s * 32, 246); c.fill(); }
    }
    // features slide down together when the face slips
    const fy = v => v + slip * (1 + (v - 246) / 220);
    c.save(); if (slip) { c.translate(cx, 246); c.rotate(m.slip * 0.3); c.scale(1, 1 + m.slip * 0.75); c.translate(-cx, -246); }
    if (slip) { blob(c, cx, 200, 110, 70, '#7a2a22', 0.75 * m.slip); for (let i = 0, r = G.rng(15); i < 40; i++) { const x = cx + (r() - 0.5) * 190; c.strokeStyle = i % 3 ? shade(skin, -0.6) : '#5d1512'; c.lineWidth = 1 + r() * 4; c.globalAlpha = 0.65 * m.slip; c.beginPath(); c.moveTo(x, 190 + r() * 20); c.quadraticCurveTo(x + 6, 240, x + (r() - 0.5) * 22, 232 + r() * 90); c.stroke(); } c.globalAlpha = 1; }
    const ex = f.eyeGap || 58, ew = f.eyeW || 48, eh = f.eyeH || 17;
    if (!f.noEyes && ph) for (const s of [-1, 1]) { const x = cx + s * 56, y = fy(248); if (f.socket || m.slip) blob(c, x, y, 40, 24, f.socket || '#4a1512', m.slip ? 0.6 : 0.4); for (let i = 0; i < 9; i++) { const t = i / 4.5 - 1; blob(c, x + s * t * 25, fy(249 - 2.8 * t + 3.4 * Math.sqrt(1 - t * t * 0.98)), 4, 2, '#8a3a30', 0.22); } }
    else if (!f.noEyes) for (const s of [-1, 1]) {
      const x = cx + s * ex, y = fy(246), sock = f.socket || (dark > 0.5 ? '#1c0f0a' : '#5a2f2c'); blob(c, x, y - 7, ew * 0.82, 17 + eh * 0.4, sock, f.tired || f.socket ? 0.5 : 0.26); blob(c, x - s * 3, y + 17, ew * 0.62, 11, sock, f.tired ? 0.42 : 0.16); blob(c, x, y, ew * 0.62, eh * 0.8, '#7d2a22', 0.5); // lids run pink at the rim
      blob(c, x + s * 2, y - eh * 0.36, ew * 0.55, 4.5, '#160c0a', f.lashes ? 0.85 : 0.6);
      if (!f.clown) { const w = f.worry == null ? 0.5 : f.worry; for (let i = 0; i < 16; i++) { const u = i / 15; blob(c, cx + s * (ex - 25 + u * 54), fy(213 - w * 9 * (1 - u) + u * u * 4 - 7 * Math.sin(u * Math.PI) + w * 9 * u * u), 6, (f.browW || 8) * 0.55, f.brow || f.hairline || '#2a1b13', (m.slip ? 0.9 : 0.42) * (1 - u * 0.4)); } }
    }
    if (ph) for (const s of [-1, 1]) blob(c, cx + s * 14, fy(307), 7, 4, '#1a0705', 0.8); else for (const s of [-1, 1]) { blob(c, cx + s * 8.5, fy(309), 6.5, 4.5, '#1a0705', 0.95); blob(c, cx + s * 24, fy(300), 6, 11, rosy, 0.45); } if (!ph) blob(c, cx, fy(294), 17, 17, rosy, 0.32);
    // mouth
    const lip = f.lips || (dark > 0.5 ? '#5c3029' : '#a05a4e'), my = fy(341), g = m.grin || 0;
    if (g > 0.02) {
      const W = 34 + g * 132, L = g * 104, D = 7 + g * 54;
      blob(c, cx, my, W * 1.2, D * 2.4, '#2a0504', 0.8);
      c.fillStyle = '#160203'; c.beginPath(); c.moveTo(cx - W, my - L); c.quadraticCurveTo(cx, my + L * 0.35, cx + W, my - L); c.quadraticCurveTo(cx, my + L * 0.5 + D * 2, cx - W, my - L); c.fill();
      c.save(); c.clip(); const n = 9 + Math.round(g * 15), r = G.rng(8), real = G.paintTeeth && G.paintTeeth(c, cx, my, W, L, D);
      if (!real) for (let i = 0; i < n; i++) { const u = i / (n - 1) * 2 - 1, x = cx + u * W, yt = my - L * u * u + (1 - u * u) * L * 0.17, tw = W * 2 / n - 1; for (const [y0, h0] of [[-3, D * 0.8], [D * 0.85, D * 0.9]]) { const q = c.createLinearGradient(x - tw / 2, 0, x + tw / 2, 0), col = ['#cbbd92', '#d8cca6', '#b7a474', '#c9b98c'][r() * 4 | 0]; q.addColorStop(0, shade(col, -0.55)); q.addColorStop(0.4, col); q.addColorStop(1, shade(col, -0.45)); c.fillStyle = q; c.beginPath(); c.roundRect(x - tw / 2, yt + y0, tw, h0, tw * 0.3); c.fill(); blob(c, x, yt + y0 + (y0 < 0 ? 0 : h0), tw * 0.7, 6, '#6a1c12', 0.8); } }
      c.restore();
      c.strokeStyle = '#6b1712'; c.lineWidth = 4; c.beginPath(); c.moveTo(cx - W, my - L); c.quadraticCurveTo(cx, my + L * 0.35, cx + W, my - L); c.stroke();
    } else if (ph) { c.strokeStyle = '#140504'; c.lineCap = 'round'; c.lineWidth = 2.1; c.globalAlpha = 0.92; c.beginPath(); c.moveTo(cx - 63, my + 0.7); c.lineTo(cx + 63, my + 0.7); c.stroke(); c.globalAlpha = 1; 
    } else {
      const open = f.mouthOpen || 0, mw = (f.mouthW || 33) * 1.2; // three soft passes: lips have no hard outline
      for (const [o, al] of [[4, 0.22], [2, 0.4], [0, 0.6]]) { c.globalAlpha = al; c.fillStyle = lip; c.beginPath(); c.moveTo(cx - mw - o, my); c.quadraticCurveTo(cx - 12, my - 15 - o, cx - 4, my - 11 - o); c.quadraticCurveTo(cx, my - 8 - o, cx + 4, my - 11 - o); c.quadraticCurveTo(cx + 12, my - 15 - o, cx + mw + o, my); c.quadraticCurveTo(cx + 14, my + 17 + open + o, cx, my + 17 + open + o); c.quadraticCurveTo(cx - 14, my + 17 + open + o, cx - mw - o, my); c.fill(); } c.globalAlpha = 1;
      blob(c, cx, my + 9 + open * 0.8, 15, 5, shade(lip, 0.4), 0.32); c.strokeStyle = '#1d0806'; c.lineCap = 'round'; c.globalAlpha = 0.85; c.lineWidth = 2.6 + open * 0.8; c.beginPath(); c.moveTo(cx - mw + 1, my); c.quadraticCurveTo(cx, my - 1 + (f.frown || 0) * -5 + open * 0.4, cx + mw - 1, my); c.stroke(); c.globalAlpha = 1;
      if (f.clown) { c.strokeStyle = '#a81e1e'; c.lineWidth = 13; c.globalAlpha = 0.9; c.beginPath(); c.arc(cx, my - 26, 56, 0.35, 2.8); c.stroke(); c.globalAlpha = 1; }
    }
    if (age > 0.4 && !ph) { c.strokeStyle = shade(skin, -0.6); c.lineWidth = 2; c.globalAlpha = age * 0.35; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * 24, 306); c.quadraticCurveTo(cx + s * 40, 326, cx + s * 47, 364); c.stroke(); } c.globalAlpha = 1; }
    if (f.stubble && !ph) { const r = G.rng(9); c.fillStyle = f.stubble; for (let i = 0; i < 5200; i++) { const a = r() * 6.3, d = Math.pow(r(), 0.62), x = cx + Math.cos(a) * d * 122, y = 366 + Math.sin(a) * d * 72; if (Math.abs(x - cx) < 36 && y < 359 && y > 329 || Math.hypot((x - cx) / 118, (y - 285) / 48) < 0.62) continue; c.globalAlpha = (0.25 + r() * 0.5) * (1 - d * 0.6); c.fillRect(x, y, 0.7, 1 + r() * 1.3); } c.globalAlpha = 1; }
    if (f.soot && !ph) { for (let i = 0, r = G.rng(4); i < 22; i++) blob(c, cx + (r() - 0.5) * 230, 150 + r() * 260, 12 + r() * 34, 8 + r() * 22, '#0d0b0a', 0.42); }
    if (f.tears && !ph) for (const s of [-1, 1]) { c.strokeStyle = '#17110f'; for (let i = 0; i < 3; i++) { c.lineWidth = 2 + i * 3; c.globalAlpha = 0.1; c.beginPath(); c.moveTo(cx + s * (ex + i * 3 - 4), 258); c.quadraticCurveTo(cx + s * (ex + 9), 300, cx + s * (ex - 1 + i * 2), 346 + i * 9); c.stroke(); } c.globalAlpha = 1; }
    c.restore();
    (f.wounds || []).forEach(q => G.paintWound(c, ...q)); if (f.tile) G.overlay(c, f.tile[0], 1024, 512, f.tile[1], f.tile[2]);
    if (f.bandage) for (let i = 0; i < 7; i++) { c.save(); c.translate(cx, 104 + i * 21 + (i > 5 ? 0 : 0)); c.rotate((i % 2 ? 1 : -1) * 0.07 - 0.05); if (i > 4) { c.beginPath(); c.rect(-260, -4, 262, 34); c.rect(260, -4, 600, 34); c.clip(); } c.fillStyle = i % 2 ? '#c6bda9' : '#b6ac97'; c.fillRect(-260, 0, 1040, 24); c.strokeStyle = 'rgba(70,56,40,.28)'; c.lineWidth = 0.6; for (let y = 2; y < 24; y += 2.6) { c.beginPath(); c.moveTo(-260, y); c.lineTo(780, y); c.stroke(); } c.fillStyle = 'rgba(40,30,20,.5)'; c.fillRect(-260, 22, 1040, 2); c.restore(); if (i === 6) { blob(c, cx - 62, 214, 42, 36, '#6d1410', 0.8); blob(c, cx - 58, 226, 22, 20, '#3a0806', 0.7); } }
    if (m.eyes) {
      const r = G.rng(21), n = Math.round(m.eyes * 26);
      for (let i = 0; i < n; i++) { const a = r() * 6.3, d = 0.25 + Math.sqrt(r()) * 0.85, s = 0.45 + r() * 0.75; const o = Object.assign({}, f, { white: '#e9d9c8', iris: '#5d0f0c', pupil: 0.35, age: 0, slant: (r() - 0.5) * 2 }); eye(c, cx + Math.cos(a) * d * 128, 268 + Math.sin(a) * d * 150, ew * s, eh * s * 1.5, o, 1); }
    }
  };

  // --- Clothes ----------------------------------------------------------------
  // The front of the torso is centred at x=256 of a 512x256 sheet.
  const T = {
    plain() {},
    shirt(c, o) { c.fillStyle = shade(o.color, -0.35); c.fillRect(254, 0, 3, 256); c.fillStyle = '#ddd'; for (let y = 30; y < 256; y += 38) { c.beginPath(); c.arc(256, y, 3, 0, 7); c.fill(); } collar(c, shade(o.color, 0.2)); },
    suit(c, o) {
      c.fillStyle = '#d8d4c9'; c.beginPath(); c.moveTo(222, 0); c.lineTo(290, 0); c.lineTo(256, 170); c.fill();
      c.fillStyle = o.accent || '#6b1519'; c.beginPath(); c.moveTo(249, 6); c.lineTo(263, 6); c.lineTo(267, 120); c.lineTo(256, 142); c.lineTo(245, 120); c.fill();
      c.fillStyle = shade(o.color, -0.4); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(256 + s * 34, 0); c.lineTo(256 + s * 62, 50); c.lineTo(256 + s * 44, 66); c.lineTo(256, 172); c.lineTo(256 + s * 6, 150); c.fill(); }
      c.fillRect(255, 170, 2, 90);
    },
    scrubs(c, o) { c.fillStyle = shade(o.color, -0.45); c.beginPath(); c.moveTo(226, 0); c.lineTo(286, 0); c.lineTo(256, 58); c.fill(); c.strokeStyle = shade(o.color, -0.3); c.lineWidth = 3; c.strokeRect(284, 92, 36, 40); c.fillStyle = '#eee'; c.fillRect(290, 80, 26, 18); c.fillStyle = '#a22'; c.fillRect(293, 84, 9, 9); },
    hivis(c, o) { c.fillStyle = '#c9ccc0'; c.fillRect(0, 130, 512, 24); c.fillRect(204, 0, 20, 256); c.fillRect(288, 0, 20, 256); c.fillStyle = shade(o.color, -0.4); c.fillRect(254, 0, 4, 256); },
    chef(c, o) { collar(c, '#fff'); c.fillStyle = '#28241f'; for (let y = 50; y < 220; y += 38) for (const x of [234, 280]) { c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill(); } blob(c, 300, 170, 40, 30, '#7c3516', 0.6); blob(c, 220, 200, 30, 20, '#7c3516', 0.5); },
    guard(c, o) { c.fillStyle = '#0d0f14'; c.beginPath(); c.moveTo(249, 6); c.lineTo(263, 6); c.lineTo(265, 140); c.lineTo(256, 154); c.lineTo(247, 140); c.fill(); collar(c, shade(o.color, 0.12)); c.fillStyle = '#c8a546'; c.beginPath(); c.arc(306, 66, 12, 0, 7); c.fill(); c.fillStyle = shade(o.color, -0.4); c.fillRect(196, 60, 40, 5); c.fillRect(288, 88, 40, 5); },
    priest(c) { c.fillStyle = '#efece4'; c.fillRect(243, 0, 26, 17); c.fillStyle = '#16151a'; for (let y = 34; y < 256; y += 22) { c.beginPath(); c.arc(256, y, 3, 0, 7); c.fill(); } c.fillStyle = '#b49a55'; c.fillRect(253, 88, 6, 48); c.fillRect(242, 102, 28, 6); },
    cardigan(c, o) { c.fillStyle = o.accent || '#cabfa4'; c.beginPath(); c.moveTo(222, 0); c.lineTo(290, 0); c.lineTo(256, 120); c.fill(); c.strokeStyle = shade(o.color, -0.25); c.lineWidth = 2; for (let x = 0; x < 512; x += 12) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 256); c.stroke(); } c.fillStyle = shade(o.color, -0.5); c.fillRect(254, 118, 4, 140); },
    hoodie(c, o) { c.strokeStyle = '#ddd'; c.lineWidth = 4; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(256 + s * 13, 8); c.lineTo(256 + s * 17, 82); c.stroke(); } c.fillStyle = shade(o.color, -0.3); c.beginPath(); c.moveTo(206, 246); c.lineTo(222, 168); c.lineTo(290, 168); c.lineTo(306, 246); c.fill(); if (o.mark) { c.fillStyle = o.mark; c.font = '700 44px sans-serif'; c.textAlign = 'center'; c.fillText(o.text || '', 256, 140); } },
    courier(c, o) { c.fillStyle = o.accent || '#f0ead8'; c.fillRect(0, 92, 512, 22); c.fillStyle = shade(o.color, -0.4); c.fillRect(254, 0, 4, 256); collar(c, shade(o.color, -0.2)); },
    fire(c) { c.fillStyle = '#d8d06a'; c.fillRect(0, 96, 512, 22); c.fillRect(0, 196, 512, 22); c.fillStyle = '#c9ccc0'; c.fillRect(0, 102, 512, 9); c.fillRect(0, 202, 512, 9); c.fillStyle = '#17130e'; c.fillRect(250, 0, 12, 256); for (let y = 24; y < 250; y += 50) c.fillRect(234, y, 44, 7); },
    robe(c, o) { c.fillStyle = o.skin || '#c99b7d'; c.beginPath(); c.moveTo(228, 0); c.lineTo(284, 0); c.lineTo(256, 130); c.fill(); c.fillStyle = shade(o.color, 0.25); for (const s of [-1, 1]) { c.beginPath(); c.moveTo(256 + s * 28, 0); c.lineTo(256 + s * 54, 0); c.lineTo(256 + s * 9, 160); c.lineTo(256, 134); c.fill(); } c.fillRect(0, 214, 512, 24); },
    bride(c, o) { c.strokeStyle = shade(o.color, -0.2); c.lineWidth = 2; for (let i = 0; i < 26; i++) { c.beginPath(); c.arc((i * 53) % 512, 40 + (i * 37) % 200, 11, 0, 7); c.stroke(); } blob(c, 256, 0, 60, 44, o.skin || '#dab59a', 1); },
    clown(c, o) { const p = ['#b32a2a', '#d6b23c', '#2b6386', '#3f7a4a']; for (let i = 0; i < 8; i++) { c.fillStyle = p[i % 4]; c.fillRect(i * 64, 0, 64, 256); } c.fillStyle = '#eee'; for (const y of [60, 126, 192]) { c.beginPath(); c.arc(256, y, 14, 0, 7); c.fill(); } },
    gown(c, o) { c.fillStyle = shade(o.color, -0.25); for (let y = 8; y < 256; y += 22) for (let x = (y / 22 | 0) % 2 * 12; x < 512; x += 24) c.fillRect(x, y, 4, 4); if (o.blood) { blob(c, 256, 130, 90, 90, '#5c0b08', 0.95); blob(c, 210, 200, 60, 60, '#5c0b08', 0.9); } },
    tee(c, o) { c.fillStyle = shade(o.color, -0.3); c.fillRect(214, 0, 84, 12); for (let y = 60; y < 256; y += 44) { c.fillStyle = o.accent || shade(o.color, 0.3); c.fillRect(0, y, 512, 18); } },
    jacket(c, o) { c.fillStyle = shade(o.color, 0.25); c.fillRect(252, 0, 8, 256); c.fillStyle = shade(o.color, -0.4); c.fillRect(184, 150, 36, 5); c.fillRect(292, 150, 36, 5); collar(c, shade(o.color, -0.3)); },
  };
  function collar(c, col) { c.fillStyle = col; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(256, 14); c.lineTo(256 + s * 38, 0); c.lineTo(256 + s * 44, 30); c.lineTo(256 + s * 20, 42); c.fill(); } }

  G.paintTorso = function (o, turned) {
    const real = o.look && G.paintWear(o, turned); if (real) return real; const K = G.torsoK || 3; return G.canvas(512 * K, 256 * K, c => {
      const w = 512, h = 256; c.scale(K, K);
      c.fillStyle = o.color; c.fillRect(0, 0, w, h);
      G.speckle(c, w, h, 500, [shade(o.color, -0.5), shade(o.color, 0.3)], 6, 5);
      (T[o.style] || T.plain)(c, o);
      
      if (o.dirt) for (let i = 0, r = G.rng(6); i < 14; i++) blob(c, r() * w, r() * h, 30 + r() * 40, 20 + r() * 40, o.dirt, 0.6);
    });
  };

  G.paintSkin = function (base, veins, seed) {
    return G.canvas(256, 256, (c, w, h) => {
      c.fillStyle = base; c.fillRect(0, 0, w, h); const r = G.rng(seed || 2);
      for (let i = 0; i < 26; i++) blob(c, r() * w, r() * h, 12 + r() * 40, 12 + r() * 40, r() > 0.5 ? shade(base, -0.55) : shade(base, 0.2), 0.5);
      if (veins) { c.strokeStyle = veins; c.lineWidth = 1.6; c.globalAlpha = 0.7; for (let i = 0; i < 22; i++) { let x = r() * w, y = r() * h; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (r() - 0.5) * 30; y += (r() - 0.4) * 34; c.lineTo(x, y); } c.stroke(); } c.globalAlpha = 1; }
      G.speckle(c, w, h, 500, [shade(base, -0.7), shade(base, 0.3)], 4, seed);
    });
  };
})();
