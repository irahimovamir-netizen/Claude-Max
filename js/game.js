// Rules, pacing and menus.
(function () {
  const G = window.G, A = G.audio, $ = id => document.getElementById(id), PI = Math.PI;
  const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const TOP = 50, TOTAL = G.HUMANS.length;
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const store = { get(k, d) { try { const v = JSON.parse(localStorage.getItem('doors-closing-' + k)); return v == null ? d : v; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('doors-closing-' + k, JSON.stringify(v)); } catch (e) { /* private window */ } } };

  // --- Planning a ride ---------------------------------------------------------
  // Every ride holds all 20 residents and all 20 monsters, dealt into 30 stops.
  G.planRide = function () {
    const people = shuffle(G.HUMANS.slice()), by = r => shuffle(G.MONSTERS.filter(m => m.role === r));
    const take = ok => { const i = people.findIndex(ok || (() => true)); return people.splice(i, 1)[0]; };
    const dis = by('disguised'), open = by('open'), chase = by('chase'), amb = by('ambush'), stops = [];
    const first = take(h => !h.slow && !h.small); const S = (type, base, humans, monsters) => stops.push({ type, humans: humans || [], monsters: monsters || [], key: base + Math.random() * 0.62 });
    chase.forEach(m => S('chase', 0.3, [take(h => !h.slow && h.id !== 'wheelchair')], [m]));
    for (let i = 0; i < 2; i++) S('tail', 0.42, [take(h => !h.slow)], [dis.pop()]);
    for (let i = 0; i < 2; i++) S('late', 0.26, [take()]);
    for (let i = 0; i < 2; i++) S('group', 0.2, [take(), take(), take()]);
    for (let i = 0; i < 2; i++) S('group', 0.08, [take(), take()]);
    while (people.length) S('solo', 0.02, [take()]);
    dis.forEach(m => S('fake', 0.16, [], [m])); open.forEach(m => S('open', 0.02, [], [m])); amb.forEach(m => S('ambush', 0.22, [], [m])); S('empty', 0.2);
    stops.sort((a, b) => a.key - b.key); stops.unshift({ type: 'solo', humans: [first], monsters: [] });
    // spread the stops over floors 49 to 2
    const n = stops.length, floors = new Set([49]); while (floors.size < n) floors.add(2 + (Math.random() * 47 | 0));
    [...floors].sort((a, b) => b - a).forEach((f, i) => { stops[i].floor = f; stops[i].p = i / (n - 1); });
    return stops;
  };

  let W, ready, souls, state = 'boot', prev, t = 0, stT = 0, ride, actors = [], paused = false, sub = 0, seen = new Set(store.get('met', [])), best = store.get('best', null);
  const game = G.game = { get state() { return state; }, get ride() { return ride; }, get actors() { return actors; }, manual: false };
  const set = s => { prev = state; state = s; stT = 0; document.body.dataset.state = s; };

  // --- Actors ---------------------------------------------------------------
  function spawn(kind, spec, o) {
    const fig = ready.take(kind, spec, o.base);
    const a = Object.assign({ kind, spec, fig, x: 0, z: -12, wait: 0, speed: 2, amp: 1, phase: Math.random() * 6, reveal: 0, hop: 0, st: {}, done: false, gone: false, side: Math.random() < 0.5 ? -1 : 1 }, o);
    if (a.door != null) { const d = W.sideDoors[a.door]; a.z = d.z; a.hx = a.x; a.x = d.s * 1.75; a.fromDoor = d; a.turn = -d.s * PI / 2; }
    G.castShadows(fig); fig.root.visible = a.wait <= 0; fig.root.position.set(a.x, 0, a.z); W.scene.add(fig.root); actors.push(a); tick(a, 0.001); return a;
  }
  function clearActors() { actors.forEach(a => G.disposeFigure(a.fig)); actors = []; }
  function tick(a, dt) {
    const s = a.st; s.phase = a.phase; s.amp = a.amp * (a.warm == null ? 1 : a.warm); s.t = t + (a.side > 0 ? 3 : 0); s.dt = dt; s.dist = -a.z; s.reveal = a.reveal; s.speed = a.speed; a.fig.tick(s.t, dt, s);
    a.fig.root.position.set(a.x, 0, a.z); if (a.turn != null) a.fig.root.rotation.y = a.turn;
  }

  function setupStop(s) {
    clearActors(); W.lightCut = -99; W.black = 0; W.sideDoors.forEach(d => d.target = 0); W.setTheme(G.themeFor(s.floor)); W.setSun(s.floor); W.wreck.reset(W.theme, s.p); souls.hush();
    const p = s.p, v = lerp(1.95, 2.55, p), z0 = lerp(-12.4, -11.2, p), H = s.humans, M = s.monsters, rx = () => (Math.random() - 0.5) * 0.5, pick = () => G.plainHumans[Math.random() * G.plainHumans.length | 0];
    const sp = h => v * (h.slow || 1);
    // the shallower side doors would give people away too early, so use the far four
    const farDoor = () => 2 + (Math.random() * 4 | 0);
    if (s.type === 'solo') { const o = { x: rx(), z: z0, speed: sp(H[0]) }; if (p > 0.1 && Math.random() < 0.35) { o.door = farDoor(); o.wait = 0.7; } spawn('human', H[0], o); }
    if (s.type === 'late') spawn('human', H[0], { door: farDoor(), wait: 2.4 + Math.random() * 1.4, speed: sp(H[0]) * 1.12, x: rx() });
    if (s.type === 'group') { const gap = lerp(1.25, 1.0, p); let at = 0; H.slice().sort((a, b) => (b.slow || 1) - (a.slow || 1)).forEach((h, i) => { spawn('human', h, { x: (i % 2 ? 1 : -1) * 0.3, z: z0 - i * gap * v, speed: sp(h), side: i % 2 ? 1 : -1 }); at += gap; }); }
    if (s.type === 'chase') { const h = H[0], vh = lerp(3.0, 3.5, p), zh = -9.2, zm = -13.8, slack = lerp(1.55, 1.05, p); spawn('human', h, { x: 0.12, z: zh, speed: vh, amp: 1.55, run: 1 }); spawn('monster', M[0], { x: -0.12, z: zm, speed: (-zm - 0.25) / (-zh / vh + slack + 0.45), amp: 1.5 }); }
    if (s.type === 'tail') { const gap = lerp(2.0, 1.6, p); spawn('human', H[0], { x: 0.3, z: z0 + 1.5, speed: sp(H[0]), side: 1 }); spawn('monster', M[0], { x: -0.3, z: z0 + 1.5 - gap * v, speed: v, base: pick(), tell: lerp(-5.6, -4.6, p) }); }
    if (s.type === 'fake') spawn('monster', M[0], { x: rx(), z: z0, speed: v, base: pick(), tell: lerp(-6.2, -4.4, p) - Math.random() * 0.8 });
    if (s.type === 'open') spawn('monster', M[0], { x: rx() * 0.4, z: -13, speed: lerp(1.8, 2.5, p) });
    if (s.type === 'ambush') spawn('monster', M[0], { x: 0, z: -13.4, wait: 2 + Math.random() * 1.8, blinkIn: 1, speed: lerp(1.9, 2.4, p) });
    actors.forEach(a => { if (a.kind === 'monster' && a.fig.monster.blink) { a.hopT = 0.7; } });
    ride.linger = 0; ride.lurk = false; actors.forEach(a => { if (a.kind === 'monster') W.breach.prep(a.fig); });
  }

  function met(id) { if (!seen.has(id)) { seen.add(id); store.set('met', [...seen]); } }

  function blackout(sec) { ride.black = W.reduce ? sec * 2 : sec; A.cut(); }

  // Steps sound when a foot lands (see G.walk), wherever the walker is: in the hall, at a side door, in the lift
  function foot(a, was, v) {
    const n = Math.floor(a.phase / PI - 0.5); if (a.spec.gait && a.spec.gait.wheel || n === Math.floor(was / PI - 0.5)) return; a.land = n % 2 ? 2 : 1;
    const m = a.kind === 'monster' && a.fig.monster, s = a.fig.spec || a.spec, side = a.land === 1 ? 1 : -1, o = { side, glass: W.wreck.shards(a.x + side * 0.1, a.z), force: 0.72 + Math.min(0.6, v * 0.2), heavy: m && (m.id === 'glutton' || m.id === 'long'), bare: s.barefoot, size: s.dims && s.dims.scale || 1 };
    if (m && (m.id === 'crawler' || m.id === 'centipede')) A.scuttle(a, o); else if (!m || !['ceiling', 'hair', 'marionette', 'dark'].includes(m.id)) A.step(a, o);
  }

  function moveActor(a, dt) {
    if (a.gone) return; if (a.warm < 1) a.warm = Math.min(1, a.warm + dt * 2.2);
    if (a.wait > 0) { a.wait -= dt; if (a.wait > 0) return; a.fig.root.visible = true; if (a.blinkIn) { blackout(0.16); a.hopT = 0.8; } }
    if (a.fromDoor) { // step out of a side door, then turn down the hall
      a.fromDoor.target = 1; if (!a.creaked) { a.creaked = 1; A.creak(a); }
      if (a.fromDoor.open < 0.5) return; const tx = a.fromDoor.s * 0.55; a.x += (tx > a.x ? 1 : -1) * dt * a.speed * 0.75; if ((a.x - tx) * a.fromDoor.s <= 0) { a.fromDoor = null; }
      { const was = a.phase; a.phase += dt * a.speed * 3; foot(a, was, a.speed); a.land = 0; } tick(a, dt); return;
    }
    if (a.hx != null) { a.x += (a.hx - a.x) * Math.min(1, dt * 1.6); a.turn *= Math.exp(-dt * 5); }
    const m = a.kind === 'monster' && a.fig.monster, open = W.doorK, was = a.phase;
    let v = a.speed;
    if (a.tell != null && a.z > a.tell) { if (!a.told) { a.told = a.fig.spoilt = 1; A.crack(a); met(m.id); W.wreck.tear(a); } a.reveal = Math.min(1, a.reveal + dt / 0.75); v *= 1 + a.reveal * 0.22; a.amp = 1 + a.reveal * 0.2; }
    if (m && !a.tell) { if (!a.heard && a.z > -9.5) { a.heard = 1; met(m.id); if (m.id !== 'ceiling') A.growl(a); else A.whisper(a); if (!m.dark && Math.random() < 0.4) W.wreck.breakLamp(2); } }
    if (m && m.blink) { // moves only in the dark
      v = 0; a.hopT -= dt; if (a.hopT <= 0) { a.hopT = lerp(0.98, 0.72, ride.stop.p); blackout(0.13); a.jump = 0.06; }
      if (a.jump != null) { a.jump -= dt; if (a.jump <= 0) { a.jump = null; a.z += a.speed * 0.92; a.x = (Math.random() - 0.5) * 0.5 * clamp(-a.z / 6, 0, 1); a.fig.pose(); } }
    }
    if (a.state === 'aboard') { // walk past the player to the back of the car
      a.z += dt * 1.7; a.x += (a.side * 0.78 - a.x) * dt * 3.2; a.phase += dt * 6; a.amp = 1; a.reveal = 0; foot(a, was, 1.2); a.land = 0; if (a.z > 2.7) { a.gone = true; G.disposeFigure(a.fig); return; } tick(a, dt); return;
    }
    a.z += v * dt; a.phase += dt * v * 2 * PI / G.stride(a.spec, a.amp);
    if (a.z > -2.4) a.x += (0 - a.x) * dt * 1.4;
    if (v) foot(a, was, v);
    if (a.kind === 'human') { if (a.z >= -0.12) { if (open > 0.36) board(a); else a.z = -0.42; } }
    else if (a.z >= -0.28) { if (open > 0.32 && state !== 'shut') return caught(a); a.z = -0.45; }
    if (m && m.dark) { const cut = a.z + 2.2; W.lamps.forEach((l, i) => { if (l.z < cut && l.z >= W.lightCut) W.wreck.breakLamp(i); }); W.lightCut = Math.max(W.lightCut, cut); }
    tick(a, dt); const K = W.wreck; if (a.land) { K.step(a, a.land === 1); a.land = 0; } K.near(a); K.drips(a, dt);
  }

  // How far something reaches towards the glass: its hands, blades, hair
  const box = new THREE.Box3(), pt = new THREE.Vector3();
  function reach(f) { let z = -99; f.root.updateMatrixWorld(true); for (const k in f.j) { const o = f.j[k]; if (o && o.isObject3D) z = Math.max(z, o.getWorldPosition(pt).z + (k.startsWith('ha') ? 0.17 : 0.09)); }
    f.root.traverseVisible(o => { if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o === f.shadow || o.material.transparent) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); z = Math.max(z, box.copy(g.boundingBox).applyMatrix4(o.matrixWorld).max.z); }); return z - f.root.position.z; }

  // The doors are shut, and it is still out there: everything near comes up to a window. People put their hands on the glass.
  const GLASS = -0.3;
  function press(a, dt) {
    if (a.gone || a.wait > 0 || a.state === 'aboard' || a.fromDoor || !a.fig.root.visible) return; const m = a.kind === 'monster' && a.fig.monster, was = a.phase;
    if (m && m.blink && !a.rush) { tick(a, dt); return; } // these only move in the dark
    if (a.pane == null) { const taken = actors.find(b => b !== a && b.pane != null); a.pane = taken ? -taken.pane : a.x > 0 ? 1 : -1; a.hold0 = a.fig.hold && Object.assign({}, a.fig.hold); a.near = 0; }
    if (a.hx != null) { a.hx = null; a.turn = 0; } if (a.turn) a.turn *= Math.exp(-dt * 8);
    if (m && a.z > -5.5) { if (a.tell != null && !a.told) { a.told = a.fig.spoilt = 1; A.crack(a); met(m.id); W.wreck.tear(a); } a.reveal = Math.min(1, a.reveal + dt / 0.5); }
    const far = Math.max(0, GLASS - a.z - reach(a.fig)), v = a.rush ? Math.min(7.5, far * 12) : Math.min(Math.max(a.speed, 2.6), far * 7), over = GLASS - a.z - reach(a.fig);
    a.z += over < 0 ? over * Math.min(1, dt * 14) : v * dt; a.x += (a.pane * 0.45 - a.x) * Math.min(1, dt * (a.z > -3 ? 5 : 1.5)); a.near += ((far < 0.5 ? 1 : 0) - a.near) * Math.min(1, dt * 6);
    a.amp += ((far < 0.3 ? 0.12 : 1) - a.amp) * Math.min(1, dt * 7); a.phase += dt * v * 2 * PI / G.stride(a.spec, Math.max(0.4, a.amp)); foot(a, was, v); a.land = 0;
    if (!m && a.fig.hold && a.near > 0.05) { const b = Math.max(0, Math.sin(t * 15 + a.pane)) * 0.3 * a.near, up = q => [lerp((q || [0, -0.3])[0], -0.95 + b, a.near), lerp((q || [0, -0.3])[1], -1.65 - b * 0.6, a.near)]; a.fig.hold.L = up(a.hold0.L); a.fig.hold.R = up(a.hold0.R); }
    tick(a, dt);
  }

  function board(a) { a.state = 'aboard'; a.done = true; a.turn = null; a.fig.root.rotation.y = 0; ride.saved.push(a.spec.id); a.fig.talk = 2.2; A.board(); hud(); bump(); say(a.spec.line, a.spec.name, 3.6); souls.line(a.spec.line, a.fig); if (ride.saved.length === 1) hint('Someone is aboard. Close the door before anything else gets here.'); }

  function caught(a) { ride.killer = a.fig.monster; ride.costume = a.fig.base; met(ride.killer.id); a.state = 'lunge'; a.reveal = 1; ride.lunge = a; tick(a, 0.001); a.fig.spoilt = 1; G.feral(a.fig); W.black = 0; ride.black = 0; W.carLight.position.set(0.25, 1.25, 1.75); A.scream(); W.wreck.spray(0, 1.45, 0.9, 60, 1.6, 0, [0, 0.6, 0.6]); A.motor(false); say(''); hint(''); set('caught'); actors.forEach(b => { if (b !== a) b.fig.root.visible = false; }); }

  // --- HUD --------------------------------------------------------------------
  function say(line, who, secs) { const e = $('sub'); e.textContent = ''; if (line) { if (who) { const b = document.createElement('b'); b.textContent = who; e.append(b, ' '); } e.append(line); } e.classList.toggle('on', !!line); sub = secs || 3; }
  function hint(x) { $('hint').textContent = x || ''; $('hint').classList.toggle('on', !!x); }
  function hud() { $('floor').textContent = ride ? ride.floor : TOP; $('count').textContent = ride ? ride.saved.length : 0; }
  function bump() { const e = $('aboard'); e.classList.remove('bump'); void e.offsetWidth; e.classList.add('bump'); }

  // --- Flow -------------------------------------------------------------------
  function start() {
    if (ready.stale()) return load().then(start); ready.freshen(true);
    if (document.activeElement) document.activeElement.blur(); A.start(); clearActors(); W.look.shake = 0; W.look.roll = 0; W.post.red.value = 0; W.post.white.value = 0; W.post.warp.value = 0; W.post.fade.value = 1; W.carLight.position.set(0, 2.3, 1.15); W.carDim = 1; W.flicker = 0; W.lightCut = -99; W.black = 0;
    W.wreck.clean(); ride = { stops: G.planRide(), i: -1, floor: TOP, saved: [], left: [], met: 0, black: 0, killer: null, breakAt: 2 + (Math.random() * 3 | 0) }; W.breach.mend(); W.doorK = 0; W.shaft.set(-1, 6); W.setFloor(TOP, false); hud(); say(''); overlay(null); hint('Let people walk in. Close the door on everything else.'); descend();
  }
  function descend() {
    ride.i++; const s = ride.stop = ride.stops[ride.i] || { type: 'lobby', floor: 1, p: 1 }; ride.f0 = ride.floor; ride.f1 = s.floor; ride.dur = Math.max(ride.i ? 1.9 : 2.6, (ride.f0 - ride.f1) * 0.3); ride.sink = W.shaft.span(ride.f0 - ride.f1); ride.ready = 0; set('descend'); A.motor(true); A.dread(0.1 + s.p * 0.3); $('close').disabled = true;
  }
  function arrive() { A.motor(false); A.ding(); W.setFloor(ride.floor, false); set('open'); A.doors(true); A.dread(0.2 + ride.stop.p * 0.4); W.flicker = 0.12 + ride.stop.p * 0.35; }
  function close() {
    if (state !== 'stop' || paused) return; A.click(); A.doors(false); set('closing'); $('close').disabled = true; $('close').classList.add('hit'); setTimeout(() => $('close').classList.remove('hit'), 220); hint(''); W.setFloor(ride.floor, false, true);
  }
  function shut() {
    let scare = 0; ride.beg = actors.some(a => a.kind === 'human' && !a.done && a.wait <= 0 && a.z > -5); actors.forEach(a => { if (a.done || a.gone) return; a.done = true; const near = a.z > -4.2;
      if (a.kind === 'human') { ride.left.push(a.spec.id); if (a.wait <= 0) { say('Wait! Wait, please', 'Outside:', 2.4); A.plead(); A.knock(); } } else if (near && a.wait <= 0) scare = Math.max(scare, 1); });
    // now and then it does not stop at the glass: about four times a ride
    ride.breach = null; const b = ride.i >= ride.breakAt && actors.filter(a => a.kind === 'monster' && !a.gone && a.wait <= 0 && !a.fromDoor && a.z > -10.5).sort((x, y) => y.z - x.z)[0];
    if (b) { ride.breakAt = ride.i + 5 + (Math.random() * 4 | 0); const L = W.panes[0].broken, R = W.panes[1].broken; b.pane = L === R ? (Math.random() < 0.5 ? -1 : 1) : L ? 1 : -1; const o = actors.find(a => a !== b && a.pane === b.pane); if (o) o.pane = -b.pane; b.near = 0; b.rush = 1; ride.breach = b; scare = 0; if (b.fig.monster.blink) { blackout(0.3); b.z = Math.max(b.z, -1.6); b.fig.pose(); } W.breach.start(b, b.pane); }
    if (scare) { A.bang(2 + (Math.random() * 2 | 0)); W.jolt = 1; ride.jolts = [0.27, 0.54]; W.look.shake = 1.2; W.wreck.slam(1); }
    if (actors.some(a => a.kind === 'human' && !a.gone && a.state !== 'aboard' && a.wait <= 0 && a.z > -7) && actors.some(a => a.kind === 'monster' && a.wait <= 0)) W.wreck.seep();
    set('shut');
  }
  function finish() { clearActors(); A.motor(false); showResult(); }

  function lobby() { clearActors(); W.setTheme('lobby'); W.wreck.reset('lobby', 0); W.setSun(1); W.flicker = 0; W.black = 0; }
  function endingStart() { W.setFloor(1, false); A.ding(); A.dawn(); A.dread(0); A.doors(true); ride.out = 0; ride.outT = 0.9; clearActors(); hint(''); set('ending'); say(ride.saved.length ? 'Ground floor.' : 'Ground floor. Nobody gets out but you.', '', 4); $('skip').hidden = false; }

  function result() {
    const n = ride.saved.length;
    if (ride.killer) return ['It got in', `${ride.killer.name} boarded on floor ${ride.floor}` + (n ? ` with ${n} ${n === 1 ? 'person' : 'people'} behind you.` : '. You were alone.')];
    if (n === TOTAL) return ['Everyone came down', 'All twenty residents walked out into the morning.'];
    if (n >= 15) return ['Almost everyone', `${TOTAL - n} still waiting for an elevator that will not come back.`];
    if (n >= 8) return ['Some of them made it', 'The ones you left are still pressing the button.'];
    if (n > 0) return ['A quiet lobby', 'You closed the door on a lot of people.'];
    return ['You rode alone', 'No monster boarded. Neither did anyone else.'];
  }
  function showResult() {
    set('result'); const n = ride.saved.length, [h, d] = result(), won = !ride.killer; $('r-title').textContent = h; $('r-text').textContent = d; $('r-num').textContent = won ? n : 0; $('r-label').textContent = won ? `of ${TOTAL} brought down` : `of ${TOTAL} brought down. ${n} were aboard.`;
    const score = won ? n : 0; let rec = ''; if (!best || score > best.n || (!won && !best.won && ride.floor < best.floor)) { best = { n: score, won, floor: ride.floor }; store.set('best', best); rec = 'New best ride. '; } $('r-best').textContent = rec + (best.won ? `Best: ${best.n} of ${TOTAL}.` : `Best: reached floor ${best.floor}.`);
    const k = $('r-killer'); k.hidden = !ride.killer; if (ride.killer) { $('k-img').src = W.portrait('m', ride.killer.id); $('k-name').textContent = ride.killer.name; $('k-tell').textContent = ride.killer.tell; }
    grid($('r-grid'), G.HUMANS, 'h', x => ride.saved.includes(x.id) ? (won ? ['Saved', 'saved'] : ['Lost aboard', 'lost']) : ride.left.includes(x.id) ? ['Left behind', 'left'] : ['Never reached', 'none']);
    overlay('result'); $('again').focus({ preventScroll: true });
  }

  // Portrait grids fill in a picture at a time so the page never stalls.
  let fillJob = 0;
  function grid(el, list, kind, status) {
    const job = ++fillJob; el.textContent = ''; const q = [];
    list.forEach(x => { const [label, cls, hide] = status(x), li = document.createElement('li'); li.className = cls; const im = document.createElement('img'); im.alt = hide ? '' : x.name; im.width = 176; im.height = 220; const b = document.createElement('b'), s = document.createElement('span'); b.textContent = hide ? 'Not met yet' : x.name; s.textContent = label; li.append(im, b, s); el.append(li); q.push([im, x.id]); });
    const step = () => { if (job !== fillJob || !q.length) return; const [im, id] = q.shift(); im.src = W.portrait(kind, id); im.classList.add('in'); setTimeout(step, 16); }; step();
  }
  let tab = 'm', all = false;
  function files() {
    $('tab-h').setAttribute('aria-selected', tab === 'h'); $('tab-m').setAttribute('aria-selected', tab === 'm'); $('reveal').hidden = tab === 'h' || seen.size >= G.MONSTERS.length; $('reveal').textContent = all ? 'Hide the ones I have not met' : 'Show all 20';
    $('f-note').textContent = tab === 'h' ? 'Twenty people are waiting. All of them are in every ride.' : `You have met ${seen.size} of ${G.MONSTERS.length}. Seven of them wear a resident's face.`;
    grid($('f-grid'), tab === 'h' ? G.HUMANS : G.MONSTERS, tab, x => tab === 'h' ? [x.role, 'saved'] : all || seen.has(x.id) ? [x.tell, 'mon'] : ['It is waiting on one of the floors.', 'mon hid', 1]);
  }
  function overlay(id) { document.querySelectorAll('.overlay').forEach(o => { o.hidden = o.id !== id; }); $('hudbar').hidden = !!id && id !== 'pause'; const e = id && $(id); if (e) e.scrollTop = 0; }

  function title() { W.breach.mend(); clearActors(); ride = null; paused = false; set('title'); W.setTheme('hotel'); W.wreck.clean(); W.wreck.reset('hotel', 0.5); W.setSun(50); W.setFloor(TOP, false); W.doorK = 1; W.flicker = 0.75; W.lightCut = -99; W.black = 0; W.carDim = 0.55; W.carLight.position.set(0, 2.3, 1.15); W.look.shake = 0; W.look.roll = 0; for (const k of ['red', 'white', 'warp', 'fade']) W.post[k].value = 0; $('skip').hidden = true; say(''); hint(''); A.motor(false); A.dread(0.25);
    $('t-best').textContent = best ? (best.won ? `Best ride: ${best.n} of ${TOTAL} brought down` : `Best ride: reached floor ${best.floor}`) : ''; const m = G.MONSTERS.find(x => x.id === 'long'); spawn('monster', m, { z: -4.4, x: 0.05, amp: 0, speed: 0 }); overlay('title'); }

  function pause(p) { if (!p && paused && ready.stale()) return load().then(() => pause(false)); if (p && !['descend', 'open', 'stop', 'closing', 'shut'].includes(state)) return; if (p === paused) return; paused = p; A.suspend(p); overlay(p ? 'pause' : null); if (p) $('resume').focus(); }
  function mute(m) { A.mute(m); store.set('mute', m); document.querySelectorAll('[data-sound]').forEach(b => { b.setAttribute('aria-pressed', !m); b.querySelector('span').textContent = m ? 'Sound off' : 'Sound on'; }); }
  function calm(c) { W.reduce = c; store.set('calm', c); document.querySelectorAll('[data-calm]').forEach(b => { b.setAttribute('aria-pressed', c); b.querySelector('span').textContent = c ? 'Flashing reduced' : 'Flashing full'; }); }

  const TOPLEVEL = matchMedia('(pointer: coarse)').matches ? 1 : 2; // where auto starts: phones and tablets one step lighter
  const GFX = ['auto', 'low', 'medium', 'high', 'ultra', 'cinematic'];
  function gfx(g) { game.gfx = g; W.shrink = 1; W.lite = 0; perf.step = 0; store.set('gfx', g); W.setQuality(g === 'auto' ? store.get('gfx-level', TOPLEVEL) : G.LEVELS.findIndex(q => q.name === g)); document.querySelectorAll('[data-gfx] span').forEach(e => { e.textContent = 'Graphics ' + g; }); }
  // Sixty frames a second. Late frames are counted; when too many come late the picture gives up
  // a little sharpness, then its costliest effects, and takes them back once there is room again.
  const STEPS = [[1, 0], [0.88, 0], [0.77, 0], [0.77, 1], [0.66, 1], [0.66, 2], [0.56, 2], [0.48, 2]];
  const perf = game.perf = { n: 0, sum: 0, late: 0, skip: 90, step: 0, good: 0, wait: 10, from: 0, base: 0, off: 0, fps: 60 };
  function quality(i) { perf.step = i; [W.shrink, W.lite] = STEPS[i]; W.resize(); perf.skip = 20; perf.good = 0; store.set('gfx-step', i); }
  function watch(ms) {
    if (document.hidden || ready.busy) { perf.skip = 60; return; } if (perf.skip > 0) { perf.skip--; return; } if (ms > 180) return; perf.sum += ms; perf.n++; if (ms > 20.5) perf.late++;
    if (perf.n < 45) return; const avg = perf.sum / perf.n, late = perf.late / perf.n; perf.fps = 1000 / avg; perf.n = perf.sum = perf.late = 0; if (perf.off > 0) { perf.off--; return; }
    if (late > 0.22) {
      if (!perf.base) { perf.base = avg; perf.from = perf.step; } else if (perf.step - perf.from >= 3 && avg > perf.base * 0.93) { quality(perf.from); perf.base = 0; perf.off = 80; return; } // the picture is not what is slow: leave it alone
      if (perf.back) { perf.wait = Math.min(160, perf.wait * 2); perf.back = 0; } if (perf.step < STEPS.length - 1) quality(Math.min(STEPS.length - 1, perf.step + (late > 0.7 && avg > 26 ? 2 : 1)));
    } else { perf.base = 0; perf.back = 0; if (late < 0.03 && perf.step > 0 && ++perf.good > perf.wait) { quality(perf.step - 1); perf.back = 1; } }
  }
  // How long one full frame takes on this machine, in milliseconds
  function measure() { const gl = W.gl.getContext(), px = new Uint8Array(4), go = n => { for (let i = 0; i < n; i++) W.render(t + i / 60); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; go(2); let best = 1e9; for (let k = 0; k < 3; k++) { const a = performance.now(); go(2); best = Math.min(best, (performance.now() - a) / 2); if (best > 120) break; } return best; }
  // The loading screen: everything a ride needs is built, painted and compiled here, so nothing is left to stall it
  async function load() {
    const live = ride && !['title', 'result', 'boot'].includes(state), was = paused; paused = true; overlay('loading'); $('hudbar').hidden = true; const bar = $('l-bar'), pct = $('l-pct');
    await ready.prepare({ live, auto: game.gfx === 'auto' && !live, cap: store.get('gfx-step', 0) ? 0 : TOPLEVEL, measure, step: i => quality(i), show: k => { bar.style.transform = `scaleX(${k})`; pct.textContent = Math.round(k * 100) + '%'; } });
    if (game.gfx === 'auto') store.set('gfx-level', W.level); paused = was; quality(perf.step); perf.skip = 60;
  }

  // --- Every frame ------------------------------------------------------------
  const cam = { mx: 0, my: 0 };
  function update(dt) {
    if (paused) return; t += dt; stT += dt; const L = W.look;
    if (sub > 0 && (sub -= dt) <= 0) say('');
    L.yaw += (-cam.mx * 0.07 + W.breach.off - L.yaw) * Math.min(1, dt * 5); L.pitch += (-cam.my * 0.045 - (state === 'title' ? 0.19 : 0.015) - L.pitch) * Math.min(1, dt * 5); L.y = 1.58 + Math.sin(t * 1.5) * 0.006; W.breach.look(dt); L.shake *= Math.exp(-dt * 5);
    if (ride && ride.black > 0) { ride.black -= dt; W.black = W.reduce ? Math.min(1, W.black + dt * 7) : 1; } else if (state !== 'title') W.black = W.reduce ? Math.max(0, W.black - dt * 7) : 0;
    if (state === 'title') { actors.forEach(a => { a.z = -4.4 + Math.sin(t * 0.21) * 0.5; tick(a, dt); }); }
    if (state === 'descend') {
      W.post.fade.value = Math.max(0, W.post.fade.value - dt * 1.2); if (!ride.ready) stT = Math.min(stT, ride.dur * 0.6); /* never arrive before the floor is made */ const q = clamp(stT / ride.dur, 0, 1), k = q * q * (3 - 2 * q), f = Math.round(lerp(ride.f0, ride.f1, k)); W.shaft.set(k * ride.sink, ride.sink); L.shake = Math.max(L.shake, 0.16 + Math.sin(t * 9) * 0.05); W.carDim = 0.86 + Math.sin(k * (ride.f0 - ride.f1) * PI * 2) * 0.13;
      if (f !== ride.floor) { ride.floor = f; hud(); } W.setFloor(ride.floor, true); const next = G.themeFor(ride.stop.floor);
      if (!W.stageTheme(next) && !ride.ready && W.shaft.covers()) { ride.ready = 1; W.flicker = 0; W.lightCut = -99; if (ride.stop.type !== 'lobby') { setupStop(ride.stop); actors.forEach(a => { a.warm = 0; }); } else lobby(); }
      actors.forEach(a => { if (!ride.ready) press(a, dt); else if (a.wait <= 0 && !a.fromDoor) tick(a, dt); });
      if (q >= 1) { ride.ready = 0; W.carDim = 1; W.shaft.set(-1, 6); if (ride.stop.type === 'lobby') endingStart(); else arrive(); }
    }
    if (state === 'open') { W.doorK = clamp(stT / 0.95, 0, 1); actors.forEach(a => moveActor(a, dt)); if (W.doorK >= 1) { set('stop'); $('close').disabled = false; } }
    else if (state === 'stop') {
      for (const a of actors.slice()) { moveActor(a, dt); if (state !== 'stop') return; }
      const busy = actors.some(a => !a.done); if (!busy) { ride.linger += dt; const max = ride.i === 0 ? 9 : ride.stop.type === 'empty' ? 6.5 : 4.6; if (ride.linger > max * 0.5) W.flicker = 1; if (ride.linger > max && !ride.lurk) { ride.lurk = true; const c = shuffle(G.MONSTERS.filter(m => m.role === 'chase'))[0]; blackout(0.2); A.growl({ x: 0, z: -9 }); spawn('monster', c, { x: 0, z: -14, speed: 3.7, amp: 1.5 }); } }
      if (ride.i === 0 && !busy && stT > 1) hint('They are aboard. Press CLOSE.');
    }
    else if (state === 'closing') { W.doorK = clamp(1 - stT / 0.6, 0, 1); for (const a of actors.slice()) { moveActor(a, dt); if (state !== 'closing') return; } if (W.doorK <= 0) shut(); }
    else if (state === 'shut') { actors.forEach(a => { if (a.state === 'aboard') moveActor(a, dt); else press(a, dt); }); if (ride.breach) { const b = ride.breach, over = W.breach.step(dt, t, GLASS - b.z - reach(b.fig) < 0.16 || stT > 2.4, !actors.some(a => a.state === 'aboard' && !a.gone)); if (!over) stT = Math.min(stT, 3); else { ride.breach = null; b.rush = 0; ride.jolts = null; ride.beg = 0; stT = 9; } } if (ride.jolts && ride.jolts.length && stT > ride.jolts[0]) { ride.jolts.shift(); W.jolt = 1; L.shake = 1; W.wreck.slam(0.5); } if (!ride.breach && stT > (ride.jolts ? 1.25 : ride.beg ? 1.05 : 0.55) && !actors.some(a => a.state === 'aboard' && !a.gone)) { ride.jolts = null; descend(); } }
    else if (state === 'caught') {
      const a = ride.lunge, f = a.fig, r = f.root; a.amp = 1.3; a.st.dist = 0; a.phase += dt * 9; const px = r.position.clone(); tick(a, dt); r.position.copy(px); r.updateMatrixWorld(true);
      const v = new THREE.Vector3(); f.focus.getWorldPosition(v); const near = { glutton: 1.05, hair: 0.62, centipede: 0.66, crawler: 0.62, couple: 0.78, surgeon: 0.52, hinge: 0.6, split: 0.66, long: 0.6, marionette: 0.68, reversed: 0.72, ceiling: 0.66, ember: 0.62, mannequin: 0.62, drowned: 0.6 }[f.monster.id] || 0.54, k = 1 - Math.exp(-dt * (stT < 0.12 ? 9 : 17));
      const tx = L.x + (f.monster.id === 'couple' ? 0.06 : 0), ty = L.y + ({ long: 0.03, reversed: 0.03, crawler: 0.02, couple: 0.05 }[f.monster.id] || 0), tz = L.z - near + Math.max(0, stT - 0.4) * 0.05; r.position.x += (tx - v.x) * k; r.position.y += (ty - v.y) * k; r.position.z += (tz - v.z) * k;
      L.shake = stT < 1.25 ? 3 : 1; L.roll = Math.sin(t * 21) * (W.reduce ? 0.01 : 0.05); L.yaw *= 0.8; L.pitch *= 0.8; W.post.red.value = W.reduce ? 0.12 : clamp(0.2 + Math.sin(t * 34) * 0.22, 0, 1); W.post.warp.value = W.reduce ? 0 : 0.35; W.carDim = W.reduce ? 1 : 0.75 + Math.random() * 0.6;
      if (stT > 1.3) W.post.fade.value = clamp((stT - 1.3) * 5, 0, 1); if (stT > 2.1) { W.post.red.value = W.post.warp.value = 0; L.shake = L.roll = 0; finish(); }
    }
    else if (state === 'ending') {
      W.doorK = clamp(stT / 1.4, 0, 1); ride.outT -= dt; if (ride.out < ride.saved.length && ride.outT <= 0 && stT > 1.6) { ride.outT = 0.62; const id = ride.saved[ride.out++], s = ride.out % 2 ? 1 : -1; spawn('human', G.HUMANS.find(h => h.id === id), { x: s * 0.72, z: 2.5, speed: 2.3, side: s, turn: PI }); const h = G.HUMANS.find(x => x.id === id); say(h.role, h.name, 1.2); }
      actors.forEach(a => { if (a.gone) return; a.z -= dt * a.speed; a.x += ((a.z > 0.4 ? a.side * 0.34 : a.side * 0.5) - a.x) * dt * 2.2; a.phase += dt * a.speed * 2 * PI / G.stride(a.spec, a.amp); tick(a, dt); if (a.z < -8.2) { a.gone = true; G.disposeFigure(a.fig); } });
      if (ride.out >= ride.saved.length && (!actors.some(a => !a.gone && a.z > -3.5)) && stT > 4) ride.white = 1; if (ride.white) { W.post.white.value = Math.min(1, W.post.white.value + dt * 0.8); if (W.post.white.value >= 1) { $('skip').hidden = true; finish(); W.post.white.value = 0; W.post.fade.value = 0.8; } }
    }
    let d = 0; if (state === 'stop' || state === 'open') actors.forEach(a => { if (a.kind === 'monster' && a.wait <= 0 && !a.done) d = Math.max(d, clamp(1 + a.z / 10, 0, 1) * (a.tell != null && !a.told ? 0.25 : 1)); }); A.heart(d, dt); A.lamp(state === 'stop' || state === 'open' ? W.flicker * 0.6 : 0);
    A.room(W.theme); A.tick(dt, { door: W.doorK, wind: W.air.level, live: state === 'stop' || state === 'open' || state === 'closing' || state === 'descend', actors: state === 'stop' ? actors : null }); W.air.step(dt, t, actors); W.focus = actors.reduce((m, q) => q.gone || !q.fig.root.visible ? m : Math.min(m, Math.max(0.5, 1.7 - q.z)), state === 'stop' ? 7 : 3); W.focus = W.breach.focus() || W.focus; W.actors = actors; souls.step(dt, { lost: ride ? ride.left.length : 0, open: state === 'stop' }); W.wreck.step2(dt); W.updateLights(t, dt);
  }
  // The back button of a phone. False means there is nothing left to go back from.
  game.back = () => {
    if (ready.busy) return true; for (const i of ['rules', 'files']) if (!$(i).hidden) { $(i + '-back').click(); return true; }
    if (paused) { pause(false); return true; } if (state === 'title') return false; if (state === 'result') { $('home').click(); return true; } pause(true); return true;
  };
  game.update = update; game.start = start; game.close = close; game.title = title; game.render = () => W.render(t); game.spawn = spawn; game.clear = clearActors; game.setState = set; game.watch = watch; game.setGov = i => { Object.assign(perf, { n: 0, sum: 0, late: 0, good: 0, wait: 10, base: 0, off: 0, back: 0 }); quality(i); perf.skip = 0; };

  function boot() {
    try { W = game.world = new G.World($('view')); } catch (e) { $('boot').textContent = 'This game needs WebGL, and this browser has it turned off. Try another browser, or turn on hardware acceleration.'; return; }
    if (!W.gl.capabilities.isWebGL2) { $('boot').textContent = 'This game needs WebGL 2. Update your browser, or on Android update "Android System WebView" and Chrome in the Play Store.'; return; }
    souls = game.souls = new G.Souls(W); ready = game.ready = new G.Ready(W);
    W.resize(); addEventListener('resize', W.resize); new ResizeObserver(W.resize).observe($('view'));
    mute(store.get('mute', false)); calm(store.get('calm', matchMedia('(prefers-reduced-motion: reduce)').matches));
    const on = (id, fn) => $(id).addEventListener('click', e => { A.start(); A.click(); fn(e); });
    on('start', start); on('again', start); on('restart', () => { paused = false; A.suspend(false); start(); }); on('resume', () => pause(false)); on('pausebtn', () => pause(true));
    ['quit', 'home'].forEach(i => on(i, () => { paused = false; A.suspend(false); title(); }));
    let back = 'title'; on('how', () => { back = 'title'; overlay('rules'); }); on('files-btn', () => { back = 'title'; overlay('files'); files(); }); on('r-files', () => { back = 'result'; overlay('files'); files(); }); on('p-how', () => { back = 'pause'; overlay('rules'); });
    ['rules-back', 'files-back'].forEach(i => on(i, () => { fillJob++; if (back === 'result') { showBack(); } else overlay(back); })); function showBack() { overlay('result'); grid($('r-grid'), G.HUMANS, 'h', x => ride.saved.includes(x.id) ? (!ride.killer ? ['Saved', 'saved'] : ['Lost aboard', 'lost']) : ride.left.includes(x.id) ? ['Left behind', 'left'] : ['Never reached', 'none']); }
    on('tab-h', () => { tab = 'h'; files(); }); on('tab-m', () => { tab = 'm'; files(); }); on('reveal', () => { all = !all; files(); });
    gfx(store.get('gfx', 'auto')); document.querySelectorAll('[data-gfx]').forEach(b => b.addEventListener('click', () => gfx(GFX[(GFX.indexOf(game.gfx) + 1) % GFX.length])));
    document.querySelectorAll('[data-sound]').forEach(b => b.addEventListener('click', () => { A.start(); mute(!A.muted); })); document.querySelectorAll('[data-calm]').forEach(b => b.addEventListener('click', () => calm(!W.reduce)));
    on('skip', () => { ride.out = ride.saved.length; ride.white = 1; });
    on('copy', () => { const n = ride.saved.length, x = ride.killer ? `Doors Closing: ${ride.killer.name} got in on floor ${ride.floor}. ${n} of ${TOTAL} were aboard.` : `Doors Closing: I brought ${n} of ${TOTAL} people down from floor 50.`; const ok = () => { $('copy').textContent = 'Copied'; setTimeout(() => $('copy').textContent = 'Copy result', 1600); }, no = () => { $('r-best').textContent = x; }; try { navigator.clipboard.writeText(x).then(ok, no); } catch (e) { no(); } });
    $('close').addEventListener('pointerdown', e => { e.preventDefault(); close(); }); $('close').addEventListener('click', close);
    addEventListener('keydown', e => { const live = ['descend', 'open', 'stop', 'closing', 'shut'].includes(state) && !paused;
      if (e.code === 'Space' || e.code === 'Enter') { if (live) { e.preventDefault(); if (!e.repeat) close(); } else if (state === 'ending') { e.preventDefault(); if (!e.repeat) $('skip').click(); } }
      if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.code === 'Escape' || e.code === 'KeyP') { if (live) pause(true); else if (paused && !$('pause').hidden) pause(false); else if (!$('rules').hidden) $('rules-back').click(); else if (!$('files').hidden) $('files-back').click(); }
      if (e.code === 'KeyM') { A.start(); mute(!A.muted); } if (e.code === 'KeyR' && state === 'result') start(); });
    addEventListener('pointermove', e => { cam.mx = e.clientX / innerWidth * 2 - 1; cam.my = e.clientY / innerHeight * 2 - 1; });
    document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(true); A.suspend(true); } else if (!paused) A.suspend(false); });
    $('boot').remove(); $('view').addEventListener('webglcontextrestored', () => location.reload()); // a phone may take the graphics card away in the background
    if (/[?&]quick/.test(location.search)) { ready.skip = 1; title(); } else { if (game.gfx === 'auto' && store.get('gfx-step', 0) > 3 && W.level > 0) W.setQuality(W.level - 1); load().then(title); } // ?quick: for tests, builds things as they are needed
    let last = performance.now(), idle = 0; (function frame(n) {
      requestAnimationFrame(frame); if (game.manual || ready.busy) { last = n; return; } if (n - last < 9.5) return; // screens faster than 90 Hz show every second frame
      const dt = Math.min(0.05, Math.max(0, (n - last) / 1000) || 0); watch(n - last); last = n; if ((state === 'title' || state === 'result') && ++idle % 30 === 0) ready.freshen();
      const covered = !$('files').hidden || !$('result').hidden; if (covered) return; update(dt); W.render(t); })(last);
    if (document.fonts && document.fonts.ready) document.fonts.load('700 54px "Barlow Condensed"').then(() => { const f = ride ? ride.floor : TOP; W.setFloor(-1); W.setFloor(f, false); }).catch(() => {});
  }
  boot();
})();
