// Voices you can see. Every voice in the hall breathes out light while it sounds: the
// loudness of the recording drives how much, its sharpness how high it climbs, and the
// draught carries it. The living are cold blue, what hunts them is ember red, and whoever
// made it aboard speaks gold. The people you leave behind go on whispering on later floors.
(function () {
  const G = window.G, FPS = 50, rand = (a, b) => a + Math.random() * (b - a), envs = new WeakMap();
  const TONE = { cold: [0.5, 1.25, 2.3], hunt: [3, 0.42, 0.12], gold: [2.6, 1.5, 0.5], lost: [1.1, 1.35, 1.9] };
  const KIND = n => /^(say|wait|gasp|wail|sob)/.test(n) ? 'cold' : /^(growl|roar|laugh|scream)/.test(n) ? 'hunt' : null;
  // loudness and sharpness of a recording, fifty times a second
  function envelope(buf) {
    let e = envs.get(buf); if (e) return e; const d = buf.getChannelData(0), n = Math.floor(buf.sampleRate / FPS), N = Math.ceil(d.length / n), loud = new Float32Array(N), sharp = new Float32Array(N); let top = 1e-4;
    for (let i = 0; i < N; i++) { let s = 0, z = 0, p = 0; for (let k = i * n, q = Math.min(d.length, k + n); k < q; k += 2) { const v = d[k]; s += v * v; if (v * p < 0) z++; p = v || p; } loud[i] = Math.sqrt(s / (n / 2)); sharp[i] = Math.min(1, z / (n / 2) * 5); top = Math.max(top, loud[i]); } for (let i = 0; i < N; i++) loud[i] /= top; e = { loud, sharp }; envs.set(buf, e); return e;
  }
  // a spoken line with no recording: syllables from its letters
  const spoken = line => { const loud = []; for (const w of line.split(' ')) { const n = 3 + Math.min(9, w.length); for (let i = 0; i < n * 1.6; i++) loud.push(Math.sin(i / (n * 1.6) * Math.PI) * (0.6 + 0.4 * Math.random())); loud.push(0, 0, 0); if (/[.,?!]$/.test(w)) for (let i = 0; i < 9; i++) loud.push(0); } return { loud, sharp: loud.map(() => 0.35) }; };

  G.Souls = function (W) {
    const S = this, live = []; let next = 3;
    S.count = 0;
    const speak = (env, at, tone, vol, delay, rate, follow) => { if (live.length < 9) live.push({ env, at, tone, vol, t: -(delay || 0), rate: rate || 1, last: 0, follow, seed: Math.random() * 9 }); };
    G.audio.heard = (name, at, buf, vol, rate, delay) => { const k = KIND(name); if (!k || !at || at.car || at.z > -0.3) return; speak(envelope(buf), at, at.lost ? 'lost' : k, Math.min(1, vol), delay, rate); };
    S.line = (text, fig) => speak(spoken(text), { x: 0, y: 1.5, z: 0 }, 'gold', 0.8, 0.1, 1, fig);
    const drift = (o, dt) => { const t = o.age * 1.7 + o.seed; o.v.x += (Math.sin(o.p.y * 5 + t) + Math.sin(o.p.z * 3.1 - t * 1.3) * 0.7) * dt * 0.55; o.v.y += (Math.cos(o.p.x * 5.3 + t * 0.9) * 0.4 + o.climb) * dt * 0.6; o.v.z += Math.sin(o.p.x * 4.7 + o.p.y * 3.3 - t) * dt * 0.4; if (Math.abs(o.p.x) > 1.2) o.v.x -= o.p.x * dt * 3; if (W.doorK < 0.3 && o.p.z > -0.34 && o.p.z < 0) { o.p.z = -0.34; o.v.z = -Math.abs(o.v.z) * 0.4; } /* shut doors hold them out */ };
    const mote = (p, v, c, s, life, climb) => { S.count++; W.wreck.point({ p, v, c, a: 0, s, grow: s * 0.6, life, drag: 0.9, g: 0, wind: 0.7, move: drift, seed: Math.random() * 6, climb }); };
    S.step = (dt, game) => {
      const few = [0.35, 0.6, 1, 1.2, 1.4][W.level];
      for (let i = live.length - 1; i >= 0; i--) { const q = live[i]; q.t += dt; if (q.t < 0) continue; const f = Math.floor(q.t * FPS * q.rate); if (f >= q.env.loud.length) { live.splice(i, 1); continue; }
        const L = q.env.loud[f] * q.vol, sh = q.env.sharp[f], c = TONE[q.tone], p = q.at; if (q.follow) { if (!q.follow.root.parent) { live.splice(i, 1); continue; } q.follow.focus.getWorldPosition(p.v || (p.v = new THREE.Vector3())); p.x = p.v.x; p.y = p.v.y - 0.05; p.z = p.v.z - 0.1; }
        const n = L * 150 * dt * few, k = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0), dim = 0.35 + L * 0.9;
        for (let j = 0; j < k; j++) mote(new THREE.Vector3((p.x || 0) + rand(-0.03, 0.03), (p.y == null ? 1.5 : p.y) + rand(-0.03, 0.03), p.z + 0.08), new THREE.Vector3(rand(-0.3, 0.3), rand(-0.12, 0.3) + sh * 0.35, rand(0.1, 0.75) * (0.4 + L)), c.map(x => x * dim), rand(0.009, 0.022) * (0.7 + L * 0.6), rand(1.3, 3.2), 0.1 + sh * 0.5);
        // every new syllable opens like a ring
        if (L > 0.42 && q.last < 0.3 && W.level) { const N = 12 + (L * 10 | 0); for (let j = 0; j < N; j++) { const a = j / N * 6.283; mote(new THREE.Vector3((p.x || 0) + Math.cos(a) * 0.05, (p.y == null ? 1.5 : p.y) + Math.sin(a) * 0.05, p.z + 0.1), new THREE.Vector3(Math.cos(a) * 0.42, Math.sin(a) * 0.42, 0.42), c.map(x => x * 0.55), 0.009, 1.5, 0.05); } }
        q.last = L; }
      // the ones left behind
      const n = game.lost; if (n && game.open && (next -= dt) < 0) { next = Math.max(1.1, 6 - n * 0.55) * rand(0.7, 1.4); G.audio.play('say' + (Math.random() * G.WHISPERS.length | 0), { x: rand(-1, 1), y: rand(0.9, 2), z: rand(-9, -3.5), lost: 1 }, Math.min(0.5, 0.18 + n * 0.03), 0.9); }
    };
    S.hush = () => { live.length = 0; };
    S.live = live;
  };
})();
