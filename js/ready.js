// The waiting room. All forty characters are built, painted, compiled and sent to the graphics
// card behind the loading screen, and kept. During a ride they only step on and off the stage.
(function () {
  const G = window.G, FERAL = ['stretch', 'reversed', 'grin', 'ceiling', 'drowned', 'couple', 'marionette', 'surgeon'];
  const rest = ms => new Promise(r => setTimeout(r, ms || 0));

  G.Ready = function (W) {
    const R = this, gl = W.gl, room = new Map(), key = (kind, spec) => kind[0] + spec.id; let level = -1, job = null; R.busy = false; R.room = room;
    const pick = () => G.plainHumans[Math.random() * G.plainHumans.length | 0];
    const still = { phase: 0, amp: 1, t: 1, dt: 0.016, dist: 5, reveal: 0, speed: 1 };

    function make(kind, spec, base) {
      const f = kind === 'human' ? G.makeHuman(spec) : G.makeMonster(spec, base || pick()); f.rehearsing = true; f.tick(1, 0.016, Object.assign({}, still));
      // go through every face it will ever pull, so each is ready when it is needed
      if (f.paints) { for (let k = 1; k <= 6; k++) f.tick(1, 0.016, Object.assign({}, still, { reveal: k / 6 })); f.tick(1, 0.016, Object.assign({}, still)); }
      if (f.monster && FERAL.includes(f.monster.id) && f.repaint) { const m = f.lastMask, was = Object.assign({}, f.face); G.feral(f); f.lunge = 0; for (const k in f.face) if (!(k in was)) delete f.face[k]; Object.assign(f.face, was); f.repaint(m); }
      f.rehearsing = false; G.castShadows(f); f.pooled = true; f.busy = false; return f;
    }
    const scrap = f => { f.pooled = false; if (!f.busy) G.disposeFigure(f); };

    // A character for the stage. One that is already out, or was never prepared, is built on the spot.
    R.take = (kind, spec, base) => {
      const f = room.get(key(kind, spec)); if (!f || f.busy || f.spoilt || level !== W.level) return kind === 'human' ? G.makeHuman(spec) : G.makeMonster(spec, base);
      f.busy = true; f.talk = 0; f.lunge = 0; f.root.rotation.set(0, 0, 0); f.root.visible = true; return f;
    };
    R.stale = () => !R.skip && level !== W.level;
    // Monsters that dropped their disguise get a new one between rides, one at a time
    R.freshen = all => { if (level !== W.level) return; for (const [k, f] of room) { if (!f.spoilt || f.busy) continue; const n = make('monster', f.monster); room.set(k, n); show(n); scrap(f); if (!all) return; } };

    // Draw one character for real, small, in front of the open doors
    const each = (o, fn) => o.traverse(m => { if (m.isMesh || m.isLine) fn(m); });
    function show(f) {
      const cull = []; each(f.root, m => { cull.push([m, m.frustumCulled]); m.frustumCulled = false; }); f.root.position.set(0, 0, -2.6); f.root.visible = true; W.scene.add(f.root); lit(); W.render(1); W.scene.remove(f.root); cull.forEach(([m, c]) => { m.frustumCulled = c; });
      // its paintings now live on the graphics card. Only the dummy is repainted later
      const drop = t => { if (t && t.image && t.image.getContext && !t.shared && !t.image.keep) t.image.width = t.image.height = 1; }; if (f.shadow) f.shadow.material.map.shared = true;
      if (f.monster && f.monster.id === 'mannequin') return; each(f.root, m => [].concat(m.material).forEach(q => { drop(q.map); drop(q.emissiveMap); })); if (f.looks) for (const k in f.looks) { gl.initTexture(f.looks[k]); drop(f.looks[k]); }
    }
    const lit = () => { W.spots.concat(W.sun.light).forEach(l => { l.shadow.needsUpdate = true; }); };

    // Every shader the given things can ask for, compiled side by side where the browser can
    async function compile(bar) {
      const hid = []; W.scene.traverse(o => { if (!o.visible) { hid.push(o); o.visible = true; } }); gl.compile(W.scene, W.cam); hid.forEach(o => { o.visible = false; });
      const P = gl.info.programs, n = P.length, end = performance.now() + 90000; let done = 0; while (done < n && performance.now() < end) { done = 0; for (const p of P) if (!p.isReady || p.isReady()) done++; bar(done / n); await rest(done < n ? 30 : 0); }
    }

    R.prepare = o => job || (job = work(o).finally(() => { job = null; R.busy = false; }));
    async function work(o) {
      R.busy = true; const show0 = o.show; let from = 0, to = 0; const part = w => { from = to; to = Math.min(1, to + w); }, bar = k => show0(from + (to - from) * k); show0(0); await rest(20);
      part(0.06); const T = G.loads; await Promise.race([Promise.all(T.map(im => im.decode ? im.decode().catch(() => {}) : 0)), rest(15000)]); if (document.fonts) await Promise.race([document.fonts.ready, rest(1500)]); bar(1); await rest();
      part(0.08); for (let i = 0; W.warm(); i++) { bar(i / 6); await rest(); }
      const door = W.doorK, look = [W.look.yaw, W.look.pitch, W.look.shake], theme = W.theme, th = Object.keys(W.themes); W.look.yaw = W.look.pitch = W.look.shake = 0; W.setDoors(1); const tiny = () => { W.shrink = 0.12; W.resize(); };
      // the empty hall first: how fast is this machine?
      let up = 0, step = W.shrink || 1, lite = W.lite; W.lite = 0; part(0.12); W.updateLights(1, 0.016); for (;;) {
        for (const f of room.values()) scrap(f); room.clear(); tiny(); await compile(bar); lit(); W.render(1); if (!o.auto) break;
        const ms = (o.step(0), o.measure()); let k = 0; for (; k < 5 && ms * [1, 0.8, 0.64, 0.55, 0.43, 0.4][k] > 11; k++); R.ms = ms; if (!up && W.level < o.cap && ms < 4.5) { up = 1; W.setQuality(W.level + 1); continue; } if (W.level > 0 && k > 3) { W.setQuality(W.level - 1); continue; } o.step(k); R.first = k; step = W.shrink; lite = W.lite; break;
      } tiny(); W.lite = 0;
      const cast = G.HUMANS.map(s => ['human', s]).concat(G.MONSTERS.map(s => ['monster', s]));
      part(0.36); for (let i = 0; i < cast.length; i++) { const f = make(...cast[i]); room.set(key(...cast[i]), f); f.root.visible = false; W.scene.add(f.root); bar((i + 1) / cast.length); await rest(); }
      part(0.16); await compile(bar); for (const f of room.values()) { W.scene.remove(f.root); f.root.visible = true; }
      part(0.12); let i = 0; for (const f of room.values()) { show(f); bar(++i / room.size); await rest(); }
      // each floor once, with its props, its sun and its broken things
      part(0.05); if (!o.live) for (const n of th) { W.setTheme(n); W.setSun({ hotel: 50, office: 38, ward: 25, flooded: 15, burnt: 5, lobby: 1 }[n]); W.wreck.reset(n, 1); W.wreck.rehearse(); W.updateLights(1, 0.016); lit(); W.render(1); W.wreck.clean(); W.wreck.reset(n, 0); bar(th.indexOf(n) / th.length); await rest(); } if (theme && !o.live) W.setTheme(theme);
      part(0.05); G.audio.start(); while (G.audio.warm()) { bar(G.audio.warmed); if (performance.now() - R.t0 > 24) { await rest(); R.t0 = performance.now(); } }
      W.setDoors(door); [W.look.yaw, W.look.pitch, W.look.shake] = look; W.shrink = step; W.lite = lite; W.resize(); level = W.level; show0(1); await rest(30);
    }
    R.t0 = 0;
  };
})();
