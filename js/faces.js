// Everything painted by hand onto canvases: faces, clothes and skins.
window.G = window.G || {};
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

  function teethRow(c, x0, x1, y, h, n, up) {
    const w = (x1 - x0) / n;
    for (let i = 0; i < n; i++) {
      c.fillStyle = i % 3 ? '#d9cda6' : '#c4b488';
      c.beginPath(); c.moveTo(x0 + i * w + 0.5, y); c.lineTo(x0 + (i + 1) * w - 0.5, y); c.lineTo(x0 + (i + 0.5) * w, y + (up ? -h : h)); c.fill();
    }
  }

  // Head textures wrap a sphere: the face is centred at x=256 of a 1024x512 sheet.
  // m = mutation while a disguise fails: grin, slip, eyes (each 0..1)
  G.paintFace = function (c, f, m) {
    m = m || {};
    const cx = 256, slip = (m.slip || 0) * 62, skin = f.skin;
    c.globalAlpha = 1; c.fillStyle = skin; c.fillRect(0, 0, 1024, 512);
    G.speckle(c, 1024, 512, 900, [shade(skin, -0.4), shade(skin, 0.25), '#7a2c20'], 5, f.seed || 3);
    if (f.veins) {
      const r = G.rng(f.seed || 5); c.strokeStyle = f.veins; c.lineWidth = 2; c.globalAlpha = 0.55;
      for (let i = 0; i < 34; i++) { let x = r() * 512, y = r() * 512; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 44; y += (r() - 0.3) * 34; c.lineTo(x, y); } c.stroke(); }
      c.globalAlpha = 1;
    }
    // planes of the face
    blob(c, cx - 125, 270, 70, 190, shade(skin, -0.65), 0.7); blob(c, cx + 125, 270, 70, 190, shade(skin, -0.65), 0.7);
    blob(c, cx, 430, 150, 60, shade(skin, -0.6), 0.7); blob(c, cx, 160, 90, 50, shade(skin, 0.3), 0.35);
    blob(c, cx - 62, 296, 40, 30, f.blush || '#a4503c', f.age > 0.6 ? 0.15 : 0.32); blob(c, cx + 62, 296, 40, 30, f.blush || '#a4503c', f.age > 0.6 ? 0.15 : 0.32);
    if (f.gaunt) { blob(c, cx - 74, 325, 30, 52, shade(skin, -0.75), 0.85); blob(c, cx + 74, 325, 30, 52, shade(skin, -0.75), 0.85); }
    if (f.hairline) { c.fillStyle = f.hairline; c.beginPath(); c.moveTo(0, 0); c.lineTo(1024, 0); c.lineTo(1024, 340); c.lineTo(470, 340); c.quadraticCurveTo(400, 150, 330, 120); c.quadraticCurveTo(256, 96, 182, 120); c.quadraticCurveTo(112, 150, 42, 340); c.lineTo(0, 340); c.fill(); }
    if (f.blank) { // only the hollows where a face should be
      blob(c, cx - 58, 246, 40, 34, '#000', f.blank); blob(c, cx + 58, 246, 40, 34, '#000', f.blank); blob(c, cx, 340, 46, 14, '#000', f.blank * 0.8);
      return;
    }
    if (f.clown) {
      c.fillStyle = '#ece7dd'; c.beginPath(); c.ellipse(cx, 280, 118, 148, 0, 0, 7); c.fill();
      G.speckle(c, 380, 440, 300, ['#8c7f74', '#fff'], 6, 11);
      c.fillStyle = '#28587c'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * 58, 178); c.lineTo(cx + s * 86, 246); c.lineTo(cx + s * 58, 306); c.lineTo(cx + s * 32, 246); c.fill(); }
    }
    // features slide down together when the face slips
    const fy = v => v + slip * (1 + (v - 246) / 220);
    c.save(); if (slip) { c.translate(cx, 246); c.rotate(m.slip * 0.3); c.scale(1, 1 + m.slip * 0.75); c.translate(-cx, -246); }
    if (slip) { blob(c, cx, 200, 110, 70, '#7a2a22', 0.75 * m.slip); for (let i = 0, r = G.rng(15); i < 26; i++) { const x = cx + (r() - 0.5) * 190; c.strokeStyle = i % 3 ? shade(skin, -0.6) : '#5d1512'; c.lineWidth = 2 + r() * 6; c.globalAlpha = 0.65 * m.slip; c.beginPath(); c.moveTo(x, 190 + r() * 20); c.quadraticCurveTo(x + 6, 240, x + (r() - 0.5) * 22, 232 + r() * 90); c.stroke(); } c.globalAlpha = 1; }
    const ex = f.eyeGap || 58, ew = f.eyeW || 48, eh = f.eyeH || 17;
    if (!f.noEyes) {
      eye(c, cx - ex, fy(246), ew, eh, f, -1); eye(c, cx + ex, fy(246), ew, eh, f, 1);
      c.strokeStyle = f.brow || '#2a1b13'; c.lineWidth = f.browW || 8; c.lineCap = 'round';
      const w = f.worry == null ? 0.5 : f.worry;
      for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * (ex - 24), fy(217 - w * 9)); c.quadraticCurveTo(cx + s * ex, fy(205 - w * 2), cx + s * (ex + 27), fy(212 + w * 9)); c.stroke(); }
    }
    // nose shadow
    blob(c, cx, fy(306), 27, 11, shade(skin, -0.7), 0.85); blob(c, cx - 13, fy(280), 9, 34, shade(skin, -0.5), 0.45);
    c.fillStyle = shade(skin, -0.8); c.beginPath(); c.ellipse(cx - 9, fy(305), 5, 3, 0, 0, 7); c.ellipse(cx + 9, fy(305), 5, 3, 0, 0, 7); c.fill();
    // mouth
    const lip = f.lips || shade(skin, -0.35), my = fy(341), g = m.grin || 0;
    if (g > 0.02) {
      const W = 34 + g * 132, L = g * 104, D = 7 + g * 54;
      blob(c, cx, my, W * 1.2, D * 2.4, '#2a0504', 0.8);
      c.fillStyle = '#160203'; c.beginPath(); c.moveTo(cx - W, my - L); c.quadraticCurveTo(cx, my + L * 0.35, cx + W, my - L); c.quadraticCurveTo(cx, my + L * 0.5 + D * 2, cx - W, my - L); c.fill();
      c.save(); c.clip(); const n = 9 + Math.round(g * 15);
      for (let i = 0; i < n; i++) { const u = i / (n - 1) * 2 - 1, x = cx + u * W, yt = my - L * u * u + (1 - u * u) * L * 0.17; c.save(); c.translate(x, yt); c.fillStyle = i % 4 ? '#dfd3ae' : '#b9a878'; const tw = W * 2 / n - 1.5; c.fillRect(-tw / 2, -3, tw, D * 0.75); c.fillRect(-tw / 2, D * 0.85, tw, D * 0.9); c.restore(); }
      c.restore();
      c.strokeStyle = '#6b1712'; c.lineWidth = 4; c.beginPath(); c.moveTo(cx - W, my - L); c.quadraticCurveTo(cx, my + L * 0.35, cx + W, my - L); c.stroke();
    } else {
      const open = f.mouthOpen || 0, mw = f.mouthW || 33;
      c.fillStyle = lip; c.beginPath(); c.moveTo(cx - mw, my); c.quadraticCurveTo(cx - 10, my - 10, cx, my - 5); c.quadraticCurveTo(cx + 10, my - 10, cx + mw, my); c.quadraticCurveTo(cx, my + 13 + open, cx - mw, my); c.fill();
      c.fillStyle = '#1c0907'; c.beginPath(); c.moveTo(cx - mw + 2, my); c.quadraticCurveTo(cx, my - 2 + (f.frown || 0) * -7, cx + mw - 2, my); c.quadraticCurveTo(cx, my + 3 + open, cx - mw + 2, my); c.fill();
      if (open > 6) { c.fillStyle = '#d8cfb6'; c.fillRect(cx - mw * 0.5, my - 1, mw, 4); }
      if (f.clown) { c.strokeStyle = '#a81e1e'; c.lineWidth = 13; c.beginPath(); c.arc(cx, my - 26, 56, 0.35, 2.8); c.stroke(); }
    }
    if (f.age > 0.4) {
      c.strokeStyle = shade(skin, -0.5); c.lineWidth = 3; c.globalAlpha = f.age * 0.75;
      for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * 24, 306); c.quadraticCurveTo(cx + s * 48, 326, cx + s * 46, 362); c.stroke(); }
      for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(cx - 48, 150 + i * 15); c.quadraticCurveTo(cx, 143 + i * 15, cx + 48, 151 + i * 15); c.stroke(); }
      c.globalAlpha = 1;
    }
    if (f.stubble) { const r = G.rng(9); c.fillStyle = f.stubble; c.globalAlpha = 0.4; for (let i = 0; i < 900; i++) { const a = r() * 6.3, d = Math.sqrt(r()); const x = cx + Math.cos(a) * d * 105, y = 372 + Math.sin(a) * d * 62; if (Math.abs(x - cx) < 36 && y < 356 && y > 326) continue; c.fillRect(x, y, 2, 3); } c.globalAlpha = 1; }
    if (f.moustache) { c.fillStyle = f.moustache; c.beginPath(); c.moveTo(cx, 313); c.quadraticCurveTo(cx + 40, 310, cx + 50, 340); c.quadraticCurveTo(cx + 20, 328, cx, 328); c.quadraticCurveTo(cx - 20, 328, cx - 50, 340); c.quadraticCurveTo(cx - 40, 310, cx, 313); c.fill(); }
    if (f.soot) for (let i = 0, r = G.rng(4); i < 9; i++) blob(c, cx + (r() - 0.5) * 190, 170 + r() * 220, 22 + r() * 30, 14 + r() * 20, '#0d0b0a', 0.6);
    if (f.tears) { c.strokeStyle = '#17110f'; c.lineWidth = 5; c.globalAlpha = 0.55; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(cx + s * ex, 260); c.quadraticCurveTo(cx + s * (ex + 7), 300, cx + s * (ex - 3), 352); c.stroke(); } c.globalAlpha = 1; }
    c.restore();
    if (f.bandage) {
      for (let i = 0; i < 6; i++) { c.save(); c.translate(cx, 120 + i * 21); c.rotate((i % 2 ? 1 : -1) * 0.07 - 0.05); c.fillStyle = i % 2 ? '#cfc6b2' : '#bdb39d'; c.fillRect(-260, 0, 1040, 23); c.fillStyle = 'rgba(40,30,20,.4)'; c.fillRect(-260, 21, 1040, 2); c.restore(); }
      blob(c, cx - 62, 190, 36, 30, '#6d1410', 0.75); eye(c, cx + ex, 246, ew, eh, f, 1);
    }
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

  G.paintTorso = function (o) {
    return G.canvas(512, 256, (c, w, h) => {
      c.fillStyle = o.color; c.fillRect(0, 0, w, h);
      G.speckle(c, w, h, 500, [shade(o.color, -0.5), shade(o.color, 0.3)], 6, 5);
      (T[o.style] || T.plain)(c, o);
      for (let i = 0, r = G.rng(8); i < 12; i++) { c.save(); c.translate(r() * w, r() * h); c.rotate(r() - 0.5); blob(c, 0, 0, 7, 50, '#000', 0.35); c.restore(); }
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
