// The sound stage: places every sound in the hall, gives each floor its own echo,
// and muffles the hall when the lift doors shut. The sounds themselves are in voices.js.
(function () {
  const G = window.G, A = G.audio = { muted: false, ready: false, played: {} };
  let ac, out, car, hall, muffle, wet, loops = {}, beatT = 0, theme = 'hotel', open = 0, next = 6, dripT = 1, stepT = {};
  // echo per floor: seconds, brightness, how much of it
  const ROOM = { hotel: [0.8, 2600, 0.22], office: [1.0, 3600, 0.3], ward: [2.3, 6200, 0.5], flooded: [3.4, 4200, 0.62], burnt: [1.4, 1700, 0.34], lobby: [2.8, 7000, 0.45] }, echoes = {};
  const buffers = {}, turn = {};
  const now = () => ac.currentTime, gain = (v, to) => { const g = ac.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
  function buffer(n, i) { const k = n + i; if (!buffers[k]) { const d = G.sound(n, i), b = ac.createBuffer(1, d.length, G.SR); b.copyToChannel(d, 0); buffers[k] = b; } return buffers[k]; }
  function echo(t) { if (echoes[t]) return echoes[t]; const [len, cut] = ROOM[t], n = len * ac.sampleRate | 0, b = ac.createBuffer(2, n, ac.sampleRate), r = G.rng(t.length * 17); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { const u = i / n, k = 1 - Math.exp(-6.283 * cut * Math.pow(1 - u, 1.6) / ac.sampleRate - 0.004); y += ((r() * 2 - 1) - y) * k; d[i] = y * Math.exp(-u * 6.9) * (i < 260 ? i / 260 : 1); }
      for (let e = 0; e < 7; e++) { const o = (0.007 + e * 0.0083 + r() * 0.006) * ac.sampleRate | 0; if (o < n) d[o] += (0.75 - e * 0.09) * (r() > 0.5 ? 1 : -1); } } return echoes[t] = b; } // first reflections off the walls

  const spaces = {}, space = t => { if (!spaces[t]) { const c = ac.createConvolver(); c.buffer = echo(t); c.connect(muffle); spaces[t] = gain(ROOM[t][2], c); } return spaces[t]; };

  A.start = function (ctx) {
    if (ac) { if (ac.state === 'suspended' && ac.resume) ac.resume().catch(() => {}); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!ctx && !C) return;
    try { ac = ctx || new C(); } catch (e) { return; }
    const lim = ac.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 14; lim.attack.value = 0.002; lim.release.value = 0.16; out = gain(A.muted ? 0 : 0.85, lim); // round off whatever still gets past the limiter
    const soft = ac.createWaveShaper(), sc = new Float32Array(2049); for (let i = 0; i < 2049; i++) { const x = (i / 1024 - 1) * 2, a = Math.abs(x); sc[i] = Math.sign(x) * (a < 0.6 ? a : 0.6 + 0.36 * Math.tanh((a - 0.6) / 0.36)); } soft.curve = sc; const pre = gain(0.5, soft); lim.connect(pre); soft.connect(ac.destination);
    car = gain(1, out); muffle = ac.createBiquadFilter(); muffle.type = 'lowpass'; muffle.frequency.value = 420; muffle.Q.value = 0.3; hall = gain(1, muffle); muffle.connect(out);
    wet = space(theme); hall.connect(wet);
    ac.createPanner().panningModel = 'HRTF'; // the browser loads its head model now, not at the first footstep
    const L = ac.listener; if (L.positionX) { L.positionY.value = 1.58; L.positionZ.value = 1.86; } else L.setPosition(0, 1.58, 1.86);
    const loop = (n, v, to, rate, type, f) => { const s = ac.createBufferSource(), g = gain(v, to); s.buffer = buffer(n, 0); s.loop = true; s.playbackRate.value = rate; let F = null; if (type) { F = ac.createBiquadFilter(); F.type = type; F.frequency.value = f; F.Q.value = 1.2; s.connect(F); F.connect(g); } else s.connect(g); s.start(0, Math.random() * 2); return { g: g.gain, f: F && F.frequency }; };
    loops = { dark: loop('air', 0.09, car, 0.22, 'lowpass', 130), wind: loop('air', 0.05, hall, 1, 'bandpass', 420), whine: loop('air', 0, hall, 1.3, 'bandpass', 900), tube: loop('tube', 0.02, hall, 1), winch: loop('winch', 0, car, 1) }; loops.whine.q = 9;
    drone = [[36.7, 0.09], [38.9, 0.075], [55, 0.04]].map(([f, v]) => { const o = ac.createOscillator(), g = gain(0, car); o.frequency.value = f; o.connect(g); o.start(); return { g: g.gain, v }; }); A.ready = true; A.dread(0.1);
  };
  // Everything the stage will ever play is mixed down before the ride, one piece per call
  let warm = null; A.warm = () => { if (!ac) return false; if (!warm) { warm = Object.keys(ROOM).map(t => () => space(t)); G.soundNames.forEach(n => { for (let i = 0; i < G.soundVariants(n); i++) warm.push(() => buffer(n, i)); }); warm.all = warm.length; } const f = warm.shift(); if (f) f(); A.warmed = 1 - warm.length / warm.all; return warm.length > 0; };
  let drone = [], roll = null;

  // play(name, where, volume, rate, delay). where: null = inside the lift, else {x, y, z} in the hall
  function play(n, at, v, rate, delay) {
    if (!ac || (ac.state === 'suspended' && !A.offline)) return; const c = G.soundVariants(n); let i = Math.random() * c | 0; if (c > 1 && i === turn[n]) i = (i + 1) % c; turn[n] = i; A.played[n] = (A.played[n] || 0) + 1;
    const s = ac.createBufferSource(), g = gain(v); s.buffer = buffer(n, i); if (A.heard) A.heard(n, at, s.buffer, v, rate, delay); s.playbackRate.value = (rate || 1) * (0.96 + Math.random() * 0.08); s.connect(g);
    if (at) { const p = ac.createPanner(); p.panningModel = 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = 1.7; p.rolloffFactor = 1.05; const y = at.y == null ? 0.1 : at.y; if (p.positionX) { p.positionX.value = at.x || 0; p.positionY.value = y; p.positionZ.value = at.z; } else p.setPosition(at.x || 0, y, at.z);
      // air and carpet swallow the highs of far-off sounds
      const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = Math.min(at.dull || 20000, 17000 / (1 + Math.max(0, 1 - at.z) * 0.32)); g.connect(f); f.connect(p); p.connect(at.car ? car : hall); let e = null;
      if (at.far && !at.car) { e = gain(0.17 * Math.min(1, Math.max(0, -at.z) / 9), wet); f.connect(e); } // far steps are mostly echo; close ones are dry and at your feet
      s.onended = () => { p.disconnect(); if (e) { f.disconnect(); e.disconnect(); } }; }
    else { g.connect(car); s.onended = () => g.disconnect(); } s.start(now() + (delay || 0)); return s;
  }
  A.play = play;
  const who = (a, y) => a && a.z != null ? { x: a.x || 0, y: y == null ? 1.5 : y, z: a.z } : { x: 0, y: 1.4, z: -(a || 3) };

  A.mute = m => { A.muted = m; if (ac) out.gain.setTargetAtTime(m ? 0 : 0.85, now(), 0.02); };
  A.suspend = s => { if (ac && ac.suspend) (s ? ac.suspend() : ac.resume()).catch(() => {}); };
  // every floor has its own echo standing by; the hall is only plugged into another one
  A.room = t => { if (theme === t) return; theme = t; if (!ac) return; hall.disconnect(wet); wet = space(t); hall.connect(wet); };
  A.motor = on => { if (!ac) return; loops.winch.g.setTargetAtTime(on ? 0.2 : 0, now(), on ? 0.3 : 0.12); if (!on) play('clunk', null, 0.3, 0.8); else if (Math.random() < 0.6) play('groan', { x: 0.4, y: 4, z: 1.2, car: 1 }, 0.4, 0.8 + Math.random() * 0.3, 0.5); };
  A.dread = k => { if (!ac) return; loops.dark.g.setTargetAtTime(0.07 + k * 0.15, now(), 0.4); loops.dark.f.setTargetAtTime(110 + k * 260, now(), 0.4); drone.forEach(d => d.g.setTargetAtTime(d.v * (0.4 + k), now(), 0.5)); };
  A.lamp = k => { if (ac) loops.tube.g.setTargetAtTime(0.012 + k * 0.09, now(), 0.05); };
  A.ding = () => play('bell', null, 0.34);
  A.doors = o => { play('slide', null, 0.42, o ? 1 : 1.45); play('clunk', null, o ? 0.3 : 0.8, o ? 1.1 : 0.9, o ? 0.86 : 0.55); };
  A.click = () => play('click', null, 0.4);
  // A foot has touched the floor. o: side (-1, 1), force, heavy, bare, size (1 = grown-up), glass (0..1, what lies under it)
  const FLOOR = { hotel: ['stepcarpet', 1.05], office: ['stepcarpet', 0.95], ward: ['steptile', 0.9], burnt: ['steprubble', 1.05], lobby: ['steptile', 0.8], car: ['steptile', 0.5] }, any = (a, b) => a + Math.random() * (b - a);
  A.step = (a, o) => {
    o = o || {}; const car = a.z > -0.05, wet = theme === 'flooded' && !car, at = { x: (a.x || 0) + (o.side || 0) * 0.1, y: 0.05, z: a.z, car, far: 1 };
    if (!a.sole) a.sole = any(0.94, 1.07); const r = a.sole / Math.sqrt(o.size || 1) * (o.heavy ? 0.84 : 1), v = 1.8 * (o.force || 1) * any(0.82, 1.12) * Math.min(1.15, 0.35 + 0.65 * (o.size || 1));
    if (wet) { // in to the shin, the water closes and swings, then the foot is pulled out again
      if (o.heavy) { play('plunge', at, v * 1.45, r * any(0.94, 1.04)); play('slosh', at, v * 0.6, 0.7, 0.34); } else { play(o.bare ? 'splashbare' : 'stepwater', at, v * 1.15, r); if (a.z > -8 && Math.random() < 0.75) play('slosh', at, v * any(0.2, 0.42), any(0.9, 1.15), any(0.26, 0.36)); }
      if (a.z > -6 && Math.random() < 0.5) play('drip', at, v * any(0.12, 0.3), any(0.8, 1.3), any(0.45, 0.8)); a.soaked = 1;
    } else {
      const [n, k] = FLOOR[car ? 'car' : theme], soft = o.bare && n !== 'steprubble'; if (o.heavy) play('beast', at, v * 1.25, r); play(soft ? 'stepbare' : n, at, v * k * (o.heavy ? 0.6 : 1) * (soft && n === 'stepcarpet' ? 0.75 : 1) * (car ? 1 + (o.bare ? 0.3 : 0) : 1), car ? r * 0.9 : r); if (o.bare && !soft) play('stepbare', at, v * 0.5, r);
      if (a.soaked > 0.1) { play('splashbare', at, v * 0.3 * a.soaked, 1.25); a.soaked *= 0.72; } // shoes full of water squelch for a while
    }
    if (o.glass) play('crunch', Object.assign({}, at, wet ? { dull: 2400 } : null), v * (wet ? 0.7 : 1) * (0.55 + 0.45 * o.glass), (o.heavy ? 0.82 : 1) * any(0.92, 1.1), 0.012);
  };
  A.scuttle = (a, o) => { const at = { x: a.x || 0, y: 0.1, z: a.z, far: 1 }, wet = theme === 'flooded'; play('scuttle', at, wet ? 0.55 : theme === 'hotel' || theme === 'office' ? 0.85 : 1.4, any(0.9, 1.1)); if (wet) play('splashbare', at, 1.35, any(1.2, 1.45)); if (o && o.glass) play('crunch', at, 1, 1.25); };
  // loose shards pushed along the floor by a foot
  A.skitter = (p, v) => play('skitter', { x: p.x, y: 0.03, z: p.z, car: p.z > -0.1, far: 1, dull: theme === 'flooded' ? 2600 : 0 }, 2.3 * Math.min(0.9, v) * (theme === 'hotel' || theme === 'office' ? 0.6 : 1), any(0.9, 1.15));
  A.crack = a => { play('crack', who(a, 1.5), 2.4, 0.9); play('growl', who(a, 1.5), 0.55, 1.15, 0.35); };
  A.growl = a => play('growl', who(a, 1.4), 1.15, 0.85 + Math.random() * 0.25);
  A.breath = a => play('breath', who(a, 1.5), 0.8, 0.85 + Math.random() * 0.2);
  A.cut = () => play('fuse', { x: 0, y: 2.4, z: -2 }, 1.8);
  A.bang = n => { for (let i = 0; i < (n || 1); i++) play('bang', { x: (Math.random() - 0.5) * 0.7, y: 1.2, z: -0.1, car: 1 }, 1.5, 0.92 + Math.random() * 0.14, i * 0.27); play('roar', who({ x: 0, z: -0.8 }), 1.1, 0.9, 0.12); };
  A.knock = a => play('knock', a ? who(a, 1.3) : { x: 0, y: 1.3, z: -0.15, car: 1 }, 0.8);
  A.creak = a => play('creak', who(a, 1.2), 0.85);
  A.plead = () => play('wait', { x: 0, y: 1.5, z: -0.5 }, 0.75);
  A.board = () => { if (!ac) return; [523, 784].forEach((f, i) => { const o = ac.createOscillator(), g = gain(0, car), t = now() + i * 0.09; o.type = 'triangle'; o.frequency.value = f; o.connect(g); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.055, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0004, t + 0.32); o.start(t); o.stop(t + 0.35); }); };
  A.say = (a, v, rate) => play('say' + (Math.random() * G.WHISPERS.length | 0), who(a, a && a.y), v || 0.8, rate || 1);
  A.whisper = a => A.say(a, 1.2);
  A.scream = () => { play('scream', null, 0.62, 1); play('roar', null, 0.8, 0.8); play('scream', null, 0.4, 0.66, 0.02); play('bang', null, 0.85, 0.55); play('glass', null, 0.16, 0.6, 0.03); };
  A.smash = (kind, a, v) => play(kind, who(a, a && a.y), (v || 1) * (kind === 'glass' && G.foleyReady ? 2.6 : 1));
  // a single piece landing
  A.clink = (kind, p, v) => { const at = { x: p.x, y: p.y, z: p.z, car: p.z > -0.1 }; if (kind === 'glass') play(theme === 'flooded' && !at.car ? 'drip' : 'tink', at, v * 3, any(0.85, 1.25)); else play(kind === 'wood' ? 'wood' : 'debris', at, v, kind === 'wood' ? 1.9 : 1.1); };
  A.dawn = () => { if (!ac) return; [130.8, 196, 261.6, 329.6, 392, 523.3].forEach((f, i) => [1, 1.004].forEach(d => { const o = ac.createOscillator(), g = gain(0, hall), t = now() + i * 0.4; o.type = i < 2 ? 'triangle' : 'sine'; o.frequency.value = f * d; o.connect(g); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05, t + 1.4); g.gain.linearRampToValueAtTime(0, t + 7); o.start(t); o.stop(t + 7.1); })); };
  A.heart = (k, dt) => { beatT -= dt; if (k > 0.05 && beatT <= 0) { beatT = 1.05 - k * 0.6; play('heart', null, 0.35 + k * 0.75, 0.95 + k * 0.15); } };

  // The building between events: wind, drips, things far away
  A.tick = (dt, s) => {
    if (!ac) return; const t = now(); if (Math.abs(s.door - open) > 0.01 || s.door === 0 || s.door === 1) { open = s.door; muffle.frequency.setTargetAtTime(s.door > 0 ? 900 + 19000 * s.door * s.door : 420, t, 0.04); }
    const w = Math.min(1.4, s.wind); loops.wind.g.setTargetAtTime(0.03 + w * 0.42, t, 0.25); loops.wind.f.setTargetAtTime(230 + w * 620, t, 0.3); loops.whine.g.setTargetAtTime(Math.max(0, w - 0.25) * 0.35, t, 0.3); loops.whine.f.setTargetAtTime(560 + w * 720, t, 0.4);
    // the wheelchair: one long recording that follows it down the hall
    const seat = (s.actors || []).find(a => a.kind === 'human' && !a.gone && !(a.wait > 0) && a.spec.gait && a.spec.gait.wheel);
    if (seat && !roll && (ac.state === 'running' || A.offline)) { const src = ac.createBufferSource(), g = gain(0), p = ac.createPanner(); p.panningModel = 'HRTF'; p.refDistance = 1.7; p.rolloffFactor = 1.05; src.buffer = buffer('wheels', 0); src.loop = true; src.connect(g); g.connect(p); p.connect(hall); src.start(); roll = { src, g, p, wash: 0.3 }; src.onended = () => p.disconnect(); A.played.wheels = (A.played.wheels || 0) + 1; }
    if (roll && seat) { const at = { x: seat.x || 0, y: 0.2, z: seat.z, far: 1 }, inn = seat.z > -0.05; if (roll.p.positionX) { roll.p.positionX.value = at.x; roll.p.positionY.value = 0.2; roll.p.positionZ.value = at.z; } else roll.p.setPosition(at.x, 0.2, at.z); if (inn && !roll.inn) { roll.inn = 1; roll.p.disconnect(); roll.p.connect(car); } roll.g.gain.setTargetAtTime(theme === 'flooded' && !inn ? 0.9 : 1.7, t, 0.12); roll.src.playbackRate.value = 0.8 + Math.min(0.5, (seat.speed || 1) * 0.2);
      if (theme === 'flooded' && !inn && (roll.wash -= dt) < 0) { roll.wash = any(0.32, 0.6); play('slosh', at, any(1, 1.7), any(0.75, 1.1)); } }
    if (roll && !seat) { roll.g.gain.setTargetAtTime(0, t, 0.08); roll.src.stop(t + 0.5); roll = null; }
    if (!s.live) return; const far = () => ({ x: (Math.random() - 0.5) * 2, y: 1.4, z: -11 - Math.random() * 9 });
    if (theme === 'flooded' && (dripT -= dt) < 0) { dripT = 0.25 + Math.random() * 1.3; play('drip', { x: (Math.random() - 0.5) * 2.4, y: 0.1, z: -0.8 - Math.random() * 9 }, 0.5); }
    if ((next -= dt) < 0) { next = 5 + Math.random() * 8; const pick = { hotel: ['creak', 'laugh', 'knock', 'wail'], office: ['rustle', 'knock', 'creak', 'sob'], ward: ['sob', 'wail', 'creak', 'gasp', 'laugh'], flooded: ['groan', 'wail', 'knock'], burnt: ['wood', 'groan', 'sob', 'scream'], lobby: ['rustle'] }[theme], n = pick[Math.random() * pick.length | 0]; play(n, far(), n === 'scream' ? 0.5 : 0.95, 0.85 + Math.random() * 0.25); }
    // the things in the hall can be heard breathing
    (s.actors || []).forEach(a => { if (a.kind !== 'monster' || a.gone || a.done || a.wait > 0 || (a.tell != null && !a.told)) return; a.huff = (a.huff == null ? 0.4 : a.huff) - dt; if (a.huff < 0) { a.huff = 2.6 + Math.random() * 1.4; A.breath(a); } });
  };
  A.reset = () => { ac = null; warm = null; for (const k in spaces) delete spaces[k]; loops = {}; roll = null; drone = []; for (const k in buffers) delete buffers[k]; for (const k in echoes) delete echoes[k]; A.played = {}; }; // for the offline test
})();
