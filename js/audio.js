// All sound is made here, live. No recordings.
(function () {
  const G = window.G;
  const A = G.audio = { muted: false, ready: false };
  let ac, out, noiseBuf, motor, drone, buzz, beatT = 0;
  A.start = function () {
    if (ac) { if (ac.state === 'suspended') ac.resume().catch(() => {}); return; }
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return;
    try { ac = new C(); } catch (e) { return; }
    out = ac.createGain(); out.gain.value = A.muted ? 0 : 0.9; const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 7; out.connect(comp); comp.connect(ac.destination);
    noiseBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    drone = loop([[41, 'sine', 0.3], [43.6, 'sine', 0.24], [61.2, 'triangle', 0.07], [123.9, 'sine', 0.025]], 260, 0.16);
    motor = loop([[56, 'sawtooth', 0.2], [112.5, 'square', 0.05], [28, 'sine', 0.35]], 190, 0.12); buzz = loop([[120, 'sawtooth', 0.12], [240, 'square', 0.05]], 1600, 0);
    motor.gain.gain.value = 0; buzz.gain.gain.value = 0.006; A.ready = true;
  };
  function loop(oscs, cut, noise) {
    const g = ac.createGain(), f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = cut; f.connect(g); g.connect(out); g.gain.value = 0.5;
    oscs.forEach(([hz, type, v]) => { const o = ac.createOscillator(), q = ac.createGain(); o.type = type; o.frequency.value = hz; q.gain.value = v; o.connect(q); q.connect(f); o.start(); });
    if (noise) { const n = ac.createBufferSource(); n.buffer = noiseBuf; n.loop = true; const q = ac.createGain(); q.gain.value = noise; n.connect(q); q.connect(f); n.start(); }
    return { gain: g, filter: f };
  }
  const now = () => ac.currentTime;
  function tone(hz, hz2, dur, v, type, at, cut) { if (!ac) return; const t = now() + (at || 0), o = ac.createOscillator(), g = ac.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(hz, t); o.frequency.exponentialRampToValueAtTime(Math.max(1, hz2), t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); let n = g; o.connect(g); if (cut) { n = ac.createBiquadFilter(); n.type = 'lowpass'; n.frequency.value = cut; g.connect(n); } n.connect(out); o.start(t); o.stop(t + dur + 0.05); }
  function noise(type, f1, f2, q, dur, v, at, attack) { if (!ac) return; const t = now() + (at || 0), s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noiseBuf; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f1, t); f.frequency.exponentialRampToValueAtTime(f2, t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + (attack || 0.006)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.connect(f); f.connect(g); g.connect(out); s.start(t, Math.random()); s.stop(t + dur + 0.05); }

  A.mute = m => { A.muted = m; if (ac) out.gain.setTargetAtTime(m ? 0 : 0.9, now(), 0.02); };
  A.suspend = s => { if (ac) (s ? ac.suspend() : ac.resume()).catch(() => {}); };
  A.motor = on => { if (ac) motor.gain.gain.setTargetAtTime(on ? 0.55 : 0, now(), on ? 0.25 : 0.12); };
  A.dread = k => { if (!ac) return; drone.filter.frequency.setTargetAtTime(200 + k * 900, now(), 0.2); drone.gain.gain.setTargetAtTime(0.45 + k * 0.5, now(), 0.2); };
  A.lamp = k => { if (ac) buzz.gain.gain.setTargetAtTime(0.004 + k * 0.03, now(), 0.05); };
  A.ding = () => { tone(987, 985, 1.5, 0.2); tone(1975, 1970, 0.7, 0.05); tone(784, 782, 1.7, 0.16, 'sine', 0.32); };
  A.doors = open => { noise('bandpass', open ? 240 : 420, open ? 420 : 210, 1.2, open ? 0.95 : 0.6, 0.32, 0, 0.09); tone(open ? 88 : 104, open ? 104 : 70, 0.7, 0.08, 'sawtooth', 0, 300); if (!open) { tone(84, 38, 0.24, 0.8, 'sine', 0.56); noise('lowpass', 900, 120, 1, 0.16, 0.5, 0.56); } };
  A.click = () => { noise('highpass', 2400, 1800, 1, 0.035, 0.2); tone(520, 260, 0.05, 0.12, 'square'); };
  A.step = (d, heavy) => { const v = 0.32 / (1 + d * 0.32); noise('lowpass', heavy ? 260 : 620, 90, 1, heavy ? 0.18 : 0.09, v * (heavy ? 1.8 : 1)); if (heavy) tone(62, 34, 0.2, v * 1.4); };
  A.scuttle = d => { for (let i = 0; i < 3; i++) noise('bandpass', 1500 + Math.random() * 1400, 800, 5, 0.03, 0.5 / (1 + d * 0.3), i * 0.045); };
  A.crack = () => { for (let i = 0; i < 7; i++) noise('bandpass', 900 + Math.random() * 2200, 500, 7, 0.045, 0.75, i * 0.055 + Math.random() * 0.03); tone(92, 58, 0.7, 0.28, 'sawtooth', 0, 420); noise('bandpass', 380, 1300, 6, 0.8, 0.3, 0.05, 0.35); };
  A.growl = () => { tone(58, 41, 1.3, 0.34, 'sawtooth', 0, 380); tone(63, 39, 1.3, 0.28, 'sawtooth', 0.03, 300); noise('bandpass', 190, 90, 3, 1.3, 0.5, 0, 0.25); };
  A.cut = () => { tone(140, 40, 0.35, 0.3, 'square', 0, 700); noise('highpass', 3000, 900, 1, 0.09, 0.22); };
  A.bang = n => { for (let i = 0; i < (n || 1); i++) { const at = i * 0.27 + Math.random() * 0.05; tone(96, 30, 0.38, 0.9, 'sine', at); noise('lowpass', 1300, 110, 1.5, 0.28, 0.75, at); tone(311, 292, 0.6, 0.06, 'triangle', at); } };
  A.knock = () => { for (let i = 0; i < 3; i++) { tone(180, 90, 0.12, 0.35, 'sine', i * 0.17); noise('lowpass', 800, 200, 1, 0.08, 0.25, i * 0.17); } };
  A.board = () => { tone(523, 523, 0.18, 0.09, 'triangle'); tone(784, 784, 0.3, 0.09, 'triangle', 0.09); };
  A.whisper = () => { for (let i = 0; i < 6; i++) noise('bandpass', 1500 + Math.random() * 2400, 1100 + Math.random() * 1500, 4, 0.16, 0.05, i * 0.13, 0.05); };
  A.scream = () => { if (!ac) return; [0, 7, 13, 19, 26].forEach((k, i) => { tone(430 * Math.pow(2, k / 12), 1080 * Math.pow(2, k / 13), 1.25, 0.24, 'sawtooth', i * 0.012); }); noise('bandpass', 900, 3400, 0.8, 1.3, 0.95); noise('highpass', 2500, 5000, 0.8, 0.9, 0.4); tone(70, 28, 1.4, 0.95, 'square', 0, 220); };
  A.dawn = () => { [261.6, 329.6, 392, 523.3, 659.3].forEach((f, i) => { tone(f, f, 5.5, 0.075, 'sine', i * 0.35); tone(f / 2, f / 2, 6, 0.05, 'triangle', i * 0.35); }); };
  A.heart = (k, dt) => { beatT -= dt; if (k > 0.05 && beatT <= 0) { beatT = 1.05 - k * 0.6; tone(58, 36, 0.16, 0.25 + k * 0.55); tone(52, 34, 0.18, 0.18 + k * 0.4, 'sine', 0.19); } };
})();
