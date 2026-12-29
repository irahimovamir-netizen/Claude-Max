// The cast: 20 residents to bring down, 20 things to leave behind.
(function () {
  const G = window.G, PI = Math.PI, { mat, mesh, grp, add, box, cyl, ball, cone } = G;
  const S = G.shade, sin = Math.sin, cos = Math.cos, clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  // --- 20 humans ------------------------------------------------------------
  G.HUMANS = [
    { id: 'nurse', name: 'Mara', role: 'Night nurse', line: 'The ward is empty. All the beds are empty.', female: 1, hair: { style: 'bun', color: '#3a2416' }, hat: 'nurse', face: { skin: '#d0a285', iris: '#3f5f4e', lashes: 1, tired: 1, lips: '#8e4b42' }, top: { style: 'scrubs', color: '#5f93a0', sleeves: 'short' }, legs: { type: 'pants', color: '#1c7f92', match: 1 }, shoes: '#d8d5cc' },
    { id: 'grandfather', name: 'Otis', role: 'Grandfather', line: 'Slow legs. Thank you for waiting.', dims: { scale: 0.95, belly: 0.2 }, hair: { style: 'balding', color: '#b9b4a8' }, glasses: 1, face: { skin: '#cfa38a', age: 1, iris: '#61707a', brow: '#b5afa2', moustache: '#b9b4a8' }, top: { style: 'cardigan', color: '#7b5a3a' }, legs: { type: 'pants', color: '#4a4238' }, props: ['cane'], gait: { stoop: 0.24, limp: 1, stride: 0.34 }, slow: 0.82 },
    { id: 'boy', name: 'Theo', role: 'Boy with a balloon', line: 'It told me to say I was alone.', small: 1, dims: { scale: 0.68, head: 1.1, leg: 0.8, torso: 0.46 }, hair: { style: 'short', color: '#5b371c' }, face: { skin: '#dcb093', iris: '#5a4226', eyeW: 54, eyeH: 21, browW: 5, age: 0 }, top: { style: 'tee', color: '#c9a63c', accent: '#9a3b2b', sleeves: 'short' }, legs: { type: 'pants', color: '#3f5674', cloth: 'denim' }, props: ['balloon'] },
    { id: 'mother', name: 'Ines', role: 'Expectant mother', line: 'Please. Both of us.', female: 1, pregnant: 1, hair: { style: 'long', color: '#1d1310' }, face: { skin: '#b67f5e', iris: '#2e1c12', lashes: 1, lips: '#7f3a32', tears: 1 }, top: { style: 'plain', color: '#a9604f', sleeves: 'short' }, legs: { type: 'skirt', color: '#a9604f', len: 0.5, match: 1 }, shoes: '#3a2b24', gait: { stoop: -0.08 } },
    { id: 'broker', name: 'Mr. Vance', role: 'Stockbroker', line: 'I will pay you. Whatever you want. Go.', hair: { style: 'short', color: '#241a14' }, face: { skin: '#d3a88b', iris: '#4b6272', stubble: '#3a2a20', frown: 1 }, top: { style: 'suit', color: '#2c313c' }, legs: { type: 'pants', color: '#35363a', match: 1 }, props: ['briefcase'] },
    { id: 'janitor', name: 'Walt', role: 'Janitor', line: 'That was not water I was mopping.', dims: { belly: 0.25 }, hair: { style: 'balding', color: '#5b5148' }, hat: 'cap', hatColor: '#3e4b3a', face: { skin: '#c08f70', age: 0.7, iris: '#3c4a30', stubble: '#4a4038', moustache: '#5b5148' }, top: { style: 'jacket', color: '#56694f' }, legs: { type: 'pants', color: '#4a5a45', match: 1 }, props: ['mop'] },
    { id: 'chef', name: 'Bruno', role: 'Chef', line: 'Do not ask what was in the freezer.', dims: { belly: 0.55, w: 1.1 }, hair: { style: 'short', color: '#17100c' }, hat: 'chef', face: { skin: '#cc9878', iris: '#2f1f14', moustache: '#17100c', blush: '#b8432f' }, top: { style: 'chef', color: '#e4dfd2' }, legs: { type: 'pants', color: '#3a3b40' }, apron: '#d6d0c0' },
    { id: 'guard', name: 'Dale', role: 'Security guard', line: 'Cameras went dark one floor at a time.', dims: { w: 1.08 }, hair: { style: 'short', color: '#2b1c12' }, hat: 'guard', hatColor: '#1e2838', face: { skin: '#8a5a3d', iris: '#20130b', age: 0.45 }, top: { style: 'guard', color: '#34465f' }, legs: { type: 'pants', color: '#1c2234', cloth: 'cotton' }, props: ['torch'] },
    { id: 'bride', name: 'Celeste', role: 'Bride', line: 'I am not a ghost. I was in the ballroom.', female: 1, hair: { style: 'bun', color: '#6b3f1f' }, hat: 'veil', face: { skin: '#dcb79d', iris: '#50695c', lashes: 1, tears: 1, lips: '#97322f' }, top: { style: 'bride', color: '#e9e5da', sleeves: 'none' }, legs: { type: 'gown', color: '#e9e5da', flare: 0.42, match: 1 }, props: ['bouquet'], shoes: '#ddd' },
    { id: 'courier', name: 'Jun', role: 'Courier', line: 'Somebody signed for this. Nobody was there.', hair: { style: 'short', color: '#0f0c0b' }, hat: 'cap', hatColor: '#8a3a1e', face: { skin: '#d6ac86', iris: '#21150e', eyeH: 14 }, top: { style: 'courier', color: '#a1472a' }, legs: { type: 'pants', color: '#33425a', cloth: 'denim' }, props: ['parcel'] },
    { id: 'widow', name: 'Mrs. Halloran', role: 'Widow from 31C', line: 'My husband was at the door. He died in May.', female: 1, dims: { scale: 0.88, belly: 0.15 }, hair: { style: 'balding', color: '#cfcac0' }, hat: 'scarf', hatColor: '#6f2f3a', glasses: 1, face: { skin: '#d6b39c', age: 1, iris: '#5d7683', brow: '#bcb6aa', lips: '#96625a' }, top: { style: 'cardigan', color: '#4b4a63', accent: '#b9aebc' }, legs: { type: 'skirt', color: '#3a3340', len: 0.56, cloth: 'wool' }, props: [['bag', '#7a5b34']], gait: { stoop: 0.3, stride: 0.32 }, slow: 0.85 },
    { id: 'student', name: 'Priya', role: 'Student', line: 'I had my headphones on. I did not hear them scream.', female: 1, dims: { scale: 0.95 }, hair: { style: 'pony', color: '#120d0c' }, face: { skin: '#a8734f', iris: '#1f130c', lashes: 1, eyeW: 50 }, top: { style: 'hoodie', color: '#5d4a78', mark: '#ddd', text: 'B–12' }, legs: { type: 'pants', color: '#34486a', cloth: 'denim' }, props: ['phones', ['backpack', '#35544a']], shoes: '#c9c4ba' },
    { id: 'firefighter', name: 'Sgt. Cole', role: 'Firefighter', line: 'It was never a fire.', dims: { w: 1.14 }, hair: { style: 'short', color: '#4a2f1b' }, hat: 'fire', face: { skin: '#c9977a', soot: 1, iris: '#41606e', stubble: '#2d2019' }, top: { style: 'fire', color: '#3b3224' }, legs: { type: 'pants', color: '#5b4526', match: 1 }, props: ['axe'], shoes: '#111' },
    { id: 'violinist', name: 'Anselm', role: 'Violinist', line: 'It was humming the piece I was practising.', dims: { w: 0.92, scale: 1.04 }, hair: { style: 'bob', color: '#7d776c' }, face: { skin: '#d9b7a0', age: 0.5, gaunt: 1, iris: '#50616b' }, top: { style: 'suit', color: '#17161a', accent: '#0c0b0e' }, legs: { type: 'pants', color: '#17161a', match: 1 }, props: ['violin'] },
    { id: 'wheelchair', name: 'Ruth', role: 'Woman in a wheelchair', line: 'Every ramp. They blocked every ramp.', small: 1, female: 1, hair: { style: 'curly', color: '#46261a' }, face: { skin: '#8f5d41', iris: '#24140c', lashes: 1, lips: '#7d3a34' }, top: { style: 'jacket', color: '#3f7a72' }, legs: { type: 'pants', color: '#2f3a4e', cloth: 'denim' }, props: ['chair'], gait: { wheel: 1 } },
    { id: 'priest', name: 'Father Emil', role: 'Priest', line: 'I said the words. They said them with me.', hair: { style: 'balding', color: '#8b857a' }, face: { skin: '#cda087', age: 0.8, iris: '#3d4f52', tired: 1 }, top: { style: 'priest', color: '#1b1a1f' }, legs: { type: 'gown', color: '#1b1a1f', flare: 0.27, match: 1 }, props: ['book'] },
    { id: 'builder', name: 'Kofi', role: 'Construction worker', line: 'There is no fiftieth floor on the plans.', dims: { w: 1.1 }, hair: { style: 'short', color: '#0c0908' }, hat: 'hard', hatColor: '#d8a51e', face: { skin: '#6a432c', iris: '#170d08', stubble: '#120b08' }, top: { style: 'hivis', color: '#c2601c' }, legs: { type: 'pants', color: '#454c58', cloth: 'denim' }, props: ['wrench'], shoes: '#5a3c1e' },
    { id: 'bather', name: 'Leon', role: 'Man in a bathrobe', line: 'Something came up through the drain.', dims: { belly: 0.3 }, hair: { style: 'none' }, hat: 'towel', hatColor: '#c7bfae', barefoot: 1, face: { skin: '#dcb095', iris: '#54442c', stubble: '#6a4a34', mouthOpen: 10 }, top: { style: 'robe', color: '#8fa3a6' }, legs: { type: 'gown', color: '#8fa3a6', len: 0.55, flare: 0.23, match: 1 }, gait: { shiver: 1 } },
    { id: 'clown', name: 'Pip', role: 'Party clown', line: 'I know how I look. Please.', dims: { belly: 0.2 }, hair: { style: 'curly', color: '#a8401c' }, hat: 'party', face: { skin: '#d9d2c4', clown: 1, iris: '#3a5a3a', tears: 1, hairline: '#a8401c' }, top: { style: 'clown', color: '#b32a2a' }, legs: { type: 'pants', color: '#d6b23c', match: 1 }, gloves: '#e8e4da', shoes: '#8a1d1d', gait: { shiver: 1 } },
    { id: 'patient', name: 'Bed 9', role: 'Bandaged patient', line: 'They kept calling it a visitor.', barefoot: 1, hair: { style: 'none' }, noNose: 0, face: { skin: '#d2ab93', bandage: 1, iris: '#4a5f6a', tired: 1 }, top: { style: 'gown', color: '#a9c0bd', sleeves: 'short' }, legs: { type: 'gown', color: '#a9c0bd', len: 0.6, flare: 0.24, match: 1 }, props: ['iv'], gait: { limp: 1, stride: 0.34 }, slow: 0.88 },
  ];
  G.HUMANS.forEach((h, i) => { h.seed = i * 17 + 5; h.face.seed = h.seed; if (G.PHOTO && G.PHOTO[h.id]) { h.face.photo = h.id; h.face.skin = G.PHOTO[h.id].tone; } });
  const H = G.HUMANS;
  const plainHumans = H.filter(h => !h.small && !h.face.bandage && !(h.gait && h.gait.wheel));

  // --- Disguises ------------------------------------------------------------
  // A copy of a resident. reveal(f, r, st) runs with r 0..1 as the disguise fails.
  // Every impostor walks without swinging its arms: the first, quiet tell.
  function impostor(setup, reveal) {
    return base => {
      const f = G.person(base); f.base = base;
      const ctx = setup ? setup(f, base) : {};
      let step = -1;
      f.tick = (t, dt, st) => {
        st.stiff = 0.85; G.walk(f, st); G.live(f, st);
        const r = st.reveal || 0;
        if (ctx && ctx.paint) { f.paints = 1; const k = Math.round(r * 6); if (k !== step) { step = k; f.repaint(ctx.paint(k / 6)); if (f.nose) f.nose.forEach(n => n.visible = !ctx.hideNose || k < 1); } }
        f.rot(ctx && ctx.rot != null ? r * ctx.rot : r); reveal && reveal(f, r, st, ctx);
      };
      return f;
    };
  }
  const jit = (t, a) => sin(t * 47) * a + sin(t * 31 + 1) * a;

  // Rigs for creatures that are not built from the person rig.
  function rig(focus) { const f = { root: new THREE.Group(), j: {} }; f.body = grp(f.root); f.focus = focus || f.body; f.shadow = G.blobShadow(0.55); f.root.add(f.shadow); return f; }
  function creatureArm(m, a, b, r, handO) { const s = new THREE.Group(); s.add(cyl(r, r * 0.8, a, m, 0, -a / 2, 0, 8), ball(r * 1.15, m)); const e = grp(s, 0, -a, 0); e.add(ball(r * 0.95, m), cyl(r * 0.8, r * 0.5, b, m, 0, -b / 2, 0, 8)); const h = grp(e, 0, -b, 0); h.add(G.hand(m, handO)); s.elbow = e; s.hand = h; return s; }
  const skin = (kind, c, v, s) => G.hideMat(kind, c, v, s, { tile: 4 }), tone = (id, d) => G.PHOTO && G.PHOTO[id] ? G.PHOTO[id].tone : d;
  // wounds on a joint: [joint, what, radius under it, size, [x, y, z], turn, options]
  const hurt = (f, list) => list.forEach(([on, kind, R, size, at, turn, o]) => { const w = G.wound(kind, R, size, Object.assign({ at, turn }, o)); (on.isObject3D ? on : f.j[on]).add(w); });

  // --- 20 monsters ------------------------------------------------------------
  // role: disguised | open (walks the hall) | chase (hunts a resident) | ambush (the hall looks empty)
  G.MONSTERS = [
    { id: 'hinge', name: 'The Hinge', role: 'disguised', tell: 'The jaw drops, and keeps dropping, to the chest.', note: 'Wears a resident until it is hungry.',
      make: impostor(f => { const m = G.maw(0.062, 0.21, { teeth: 20, len: 0.055, tongue: 1, at: 0 }); m.position.set(0, -0.055, 0.112); f.j.head.add(m); return { m, rot: 0.8 }; }, (f, r, st, c) => { c.m.open(r); c.m.position.y = -0.05 - r * 0.17; f.j.head.rotation.x = -r * 0.42; f.j.head.rotation.z += jit(st.t, r * 0.03); f.j.shL.rotation.z = r * 0.7; f.j.shR.rotation.z = -r * 0.7; }) },
    { id: 'grin', name: 'The Grin', role: 'disguised', tell: 'The smile passes the ears.', note: 'It practised in the mirror for years.',
      make: impostor(f => { f.face0 = f.face.eyeH || 17; return { rot: 0.6, paint: k => { f.face.eyeH = f.face0 + k * 15; f.face.pupil = 0.5 - k * 0.3; return { grin: k }; } }; }, (f, r, st) => { f.j.head.rotation.z = r * 0.38 + jit(st.t, r * 0.012); f.j.head.rotation.x = r * 0.16; }) },
    { id: 'stretch', name: 'The Stretch', role: 'disguised', tell: 'The neck rises out of the collar.', note: 'Its head arrives before it does.', portrait: { d: 1.9, drop: 0.3 },
      make: impostor(f => { const W = [['torn', 0.066, 0.12, [0, 0.07, -0.005], 0.5], ['gash', 0.063, 0.13, [0, 0.03, -0.005], -0.7], ['claws', 0.064, 0.13, [0, 0.05, -0.005], 2.6]].map(([k, R, z, at, turn]) => { const w = G.wound(k, R, z, { at, turn }); f.neckMesh.add(w); return w; }); return { W }; }, (f, r, st, c) => { const L = r * 0.62, n = f.j.neck; c.W.forEach((w, i) => { w.visible = r > 0.25 + i * 0.15; w.scale.y = 1 / (1 + L / 0.13); w.position.y = -0.03 + i * 0.03; }); f.neckMesh.scale.y = 1 + L / 0.13; f.neckMesh.position.y = 0.03 + L / 2; f.j.head.position.y = f.headY + L; n.rotation.x = r * 0.55 + sin(st.t * 3) * 0.08 * r; n.rotation.z = sin(st.t * 2.1) * 0.34 * r; f.j.head.rotation.x = -r * 0.5; f.j.head.rotation.z = -n.rotation.z * 1.5; }) },
    { id: 'slip', name: 'The Slipping Face', role: 'disguised', tell: 'Eyes, nose and mouth slide down the skull.', note: 'The face was never attached.',
      make: impostor(() => ({ hideNose: 1, rot: 0.55, paint: k => ({ slip: k }) }), (f, r, st) => { f.j.head.rotation.x = r * 0.2; f.j.head.rotation.z = -r * 0.26 + jit(st.t, r * 0.01); }) },
    { id: 'witness', name: 'The Witness', role: 'disguised', tell: 'More eyes open. Then more.', note: 'It has seen every floor.',
      make: impostor(f => { const E = []; const r = G.rng(12); for (let i = 0; i < 9; i++) { const a = (r() - 0.5) * 2.2, e = (r() - 0.4) * 1.5, b = G.eyeball(0.011 + r() * 0.0125); b.position.set(sin(a) * cos(e) * 0.092, sin(e) * 0.118, cos(a) * cos(e) * 0.106); b.rotation.set(-e, a, 0); b.scale.setScalar(0.001); f.j.head.add(b); E.push(b); } return { E, paint: k => ({ eyes: k }) }; }, (f, r, st, c) => { c.E.forEach((e, i) => { e.scale.setScalar(clamp(r * 2.2 - i * 0.12, 0.001, 1)); e.rotation.z = sin(st.t * 5 + i) * 0.5; }); f.j.head.rotation.z += jit(st.t, r * 0.02); f.j.head.scale.setScalar((f.spec.dims && f.spec.dims.head || G.HEAD) * (1 + r * 0.22)); }) },
    { id: 'split', name: 'The Split', role: 'disguised', tell: 'A line runs down the face, and opens.', note: 'Both halves are looking at you.',
      make: impostor(f => { const h = G.splitHead(f); return { h }; }, (f, r, st, c) => { const k = r * (0.85 + sin(st.t * 9) * 0.12); c.h[0].rotation.z = -k * 0.72; c.h[1].rotation.z = k * 0.72; c.h[0].rotation.y = -k * 0.3; c.h[1].rotation.y = k * 0.3; }) },
    { id: 'reversed', name: 'The Reversed', role: 'disguised', tell: 'The body turns away. The head does not.', note: 'It is walking to you backwards.', portrait: { d: 2.3, drop: 0.4, turn: 0.5 },
      make: impostor(() => ({}), (f, r, st) => { const j = f.j; j.hips.rotation.y = PI * r; j.head.rotation.y = -PI * r; j.neck.rotation.x *= 1 - r; j.head.rotation.z = r * 0.3 + jit(st.t, r * 0.015); for (const n of ['L', 'R']) { j['sh' + n].rotation.x = j['sh' + n].rotation.x * (1 - r) + r * (1.25 + sin(st.t * 6) * 0.15); j['el' + n].rotation.x = j['el' + n].rotation.x * (1 - r) + r * 0.55; } }) },

    { id: 'long', name: 'The Long Man', role: 'open', tell: 'Too tall for the hallway. Knuckles on the carpet.', note: 'He folds himself through doors.', portrait: { y: 1.95, d: 2.1 },
      make() {
        const tx = G.hide('mummy', '#a9a08f', '#5d5a66', 4);
        const f = G.person({ seed: 4, dims: { leg: 1.28, torso: 0.72, arm: 1.5, neck: 0.2, w: 0.84, limb: 0.72, head: 1.05 }, jaw: 1.7, skinTex: tx, barefoot: 1, noEars: 1, noNose: 1, face: { skin: '#b0a694', blank: 0.95, veins: '#6c6672', gaunt: 1, seed: 4, tile: ['mummy', 256, 1], wounds: [['stitch', 200, 246, 120, 0.5], ['stitch', 312, 246, 120, -1.9], ['bruise', 330, 170, 150, 1, 0.6]] }, hair: { style: 'none' }, top: { style: 'suit', look: 'burial', color: '#1a1a1c', accent: '#0a0a0a', dirt: '#3a2c1c', gore: [['bite', 300, 150, 90, 0.4]] }, legs: { type: 'pants', color: '#161618', match: 1 }, hand: { finger: 0.15, spread: 0.13, claw: 0.05 } });
        const m = G.maw(0.03, 0.062, { teeth: 12, len: 0.022, at: 0.7 }); m.position.set(0, -0.066, 0.116); f.j.head.add(m);
        f.tick = (t, dt, st) => { const s2 = Object.assign({}, st, { amp: st.amp * 0.8, phase: st.phase * 0.62 }); f.spec.gait = { stride: 0.5, stoop: 0.62 }; G.walk(f, s2); f.j.head.rotation.x = -0.3; f.j.head.rotation.z = sin(t * 0.9) * 0.3; f.j.shL.rotation.x -= 0.62; f.j.shR.rotation.x -= 0.62; m.open(0.6 + sin(t * 4) * 0.3); };
        return f;
      } },
    { id: 'hair', name: 'Mother of Hair', role: 'open', tell: 'Hair from ceiling to floor, and two hands.', note: 'Do not look for the person inside.', portrait: { y: 1.2, d: 2.2 },
      make() {
        const f = rig(), m = mat('#0b0908'), r = G.rng(5), pts = [];
        for (let k = 0; k < 3; k++) for (let i = 0; i < 74; i++) { const a = i / 74 * PI * 2 + k, q = 0.1 + k * 0.045; pts.push([sin(a) * q, 1.86 - k * 0.06, cos(a) * q, 1.7 + r() * 0.16, cos(a) * 0.17, sin(a) * 0.17]); }
        const h = G.strands(pts, m, 0.024); f.body.add(ball(0.19, m, 0, 1.78, 0, 1, 1.1, 1), h, cyl(0.12, 0.36, 1.7, mat('#050404'), 0, 0.88, 0, 16));
        const pale = skin('dead', '#b7ab9a', '#4e4a5c', 8), A = [];
        for (const s of [-1, 1]) { const a = creatureArm(pale, 0.36, 0.42, 0.03, { finger: 0.12, claw: 0.05, spread: 0.15 }); a.position.set(s * 0.16, 1.32, 0.2); f.body.add(a); A.push(a); hurt(f, s > 0 ? [[a.elbow, 'claws', 0.0245, 0.13, [0, -0.17, 0], 0.4], [a, 'rot', 0.031, 0.09, [0, -0.24, 0], 1]] : [[a.elbow, 'stitch', 0.0245, 0.12, [0, -0.2, 0], 0], [a, 'bite', 0.031, 0.09, [0, -0.22, 0], 0.2]]); }
        const e = G.eyeball(0.055, '#8c1a12'); e.position.set(0.03, 1.62, 0.225); f.body.add(e);
        f.focus = e; f.tick = (t, dt, st) => { h.rotation.y = sin(t * 0.8) * 0.16; h.scale.x = 1 + sin(t * 2.3) * 0.05; f.body.position.y = 0.03 + sin(t * 1.7) * 0.03; A.forEach((a, i) => { a.rotation.x = -1.35 + sin(t * 2 + i * 2) * 0.22; a.rotation.z = (i ? 1 : -1) * 0.12; a.elbow.rotation.x = -0.15 + sin(t * 2.6 + i) * 0.2; }); e.rotation.y = sin(t * 3) * 0.3; };
        return f;
      } },
    { id: 'glutton', name: 'The Glutton', role: 'open', tell: 'The mouth is in the stomach.', note: 'The last tenant of 44 is still talking in there.', portrait: { y: 1.25, d: 2.5 },
      make() {
        const flesh = tone('glutton', '#a87a70'), tx = G.hide('bloat', flesh, '#7a3440', 9), bt = tx.clone(); bt.repeat.set(4, 3); bt.shared = false; const tm = G.skinMat({ map: bt }, { tile: 14, bump: 0.8, px: 512, wet: 0.25 });
        const f = G.person({ seed: 9, dims: { w: 1.55, belly: 0.95, leg: 0.72, torso: 0.68, limb: 1.7, neck: 0.0, head: 0.84 }, torsoMat: tm, skinTex: tx, barefoot: 1, face: { photo: 'glutton', skin: '#83655f', eyeW: 24, eyeH: 11, eyeGap: 48, veins: '#7a3440', blush: '#7a2a22', socket: '#3a1512', lips: '#5c1f1c', seed: 9 }, hair: { style: 'balding', color: '#2a1b14' }, top: { style: 'plain', color: flesh }, legs: { type: 'pants', color: '#4a4437', cloth: 'linen' }, hand: { finger: 0.07 } });
        hurt(f, [['spine', 'burn', 0.33, 0.2, [0.1, 0.45, 0.0], 0.5], ['spine', 'rot', 0.34, 0.2, [-0.05, 0.42, 0.0], -0.62], ['spine', 'stitch', 0.4, 0.3, [0, 0.06, 0.0], 1.15, { rot: 0.7 }], ['spine', 'stitch', 0.4, 0.3, [0, 0.06, 0.0], -1.15, { rot: 0.9 }], ['elL', 'burn', 0.072, 0.13, [0, -0.1, 0], 0.5], ['shR', 'claws', 0.088, 0.17, [0, -0.15, 0], -0.3], ['elR', 'rot', 0.072, 0.12, [0, -0.12, 0], 0.2]]);
        const m = G.maw(0.3, 0.2, { teeth: 26, len: 0.12, tongue: 1 }); m.position.set(0, 0.22, 0.4); m.rotation.x = -0.05; f.j.spine.add(m);
        f.tick = (t, dt, st) => { f.spec.gait = { stride: 0.34 }; G.walk(f, st); f.j.hips.rotation.z = sin(st.phase) * 0.13; m.open(0.42 + Math.abs(sin(t * 2.6)) * 0.58); f.j.shL.rotation.z = 0.55; f.j.shR.rotation.z = -0.55; f.j.head.rotation.z = jit(t, 0.02); };
        f.focus = m; return f;
      } },
    { id: 'surgeon', name: 'Doctor Tines', role: 'open', tell: 'Ten fingers. Ten blades.', note: 'No one remembers hiring him.', portrait: { d: 2.0, drop: 0.32 },
      make() {
        const steel = G.metal('#dfe6e8', { roughness: 0.16, emissive: '#23292b' });
        const f = G.person({ seed: 6, dims: { scale: 1.08, w: 0.96, arm: 0.66 }, mask: '#a9b8a6', noNose: 1, face: { photo: 'mummy', skin: '#644f40', gaunt: 1, tired: 1, socket: '#1a1211', white: '#d9c9a0', iris: '#0a0808', eyeH: 21, seed: 6 }, hair: { style: 'none' }, hat: 'beanie', hatColor: '#3f7f5e', top: { style: 'gown', look: 'blood', color: '#86a39a', blood: 1, dirt: '#2a1a14' }, legs: { type: 'gown', color: '#7f9c93', len: 0.62, flare: 0.24, match: 1 }, gloves: '#7a2b26', hand: { finger: 0.05, spread: 0.2, claw: 0.3, clawMat: steel } });
        const l = mesh(new THREE.CircleGeometry(0.03, 16), new THREE.MeshBasicMaterial({ color: '#f4ffe9' }), 0, 0.1, 0.125); f.j.head.add(l);
        f.tick = (t, dt, st) => { G.walk(f, st); for (const [n, s] of [['L', 1], ['R', -1]]) { f.j['sh' + n].rotation.x = -0.55 + sin(t * 1.3 + s) * 0.12; f.j['sh' + n].rotation.z = s * 0.42; f.j['el' + n].rotation.x = -1.15 + sin(t * 2 + s) * 0.2; f.j['ha' + n].rotation.x = 0.5 + sin(t * 9 + s) * 0.08; if (f.lunge) { f.j['sh' + n].rotation.x = -1.25; f.j['sh' + n].rotation.z = s * 0.25; f.j['el' + n].rotation.x = -1.2; f.j['ha' + n].rotation.x = -0.35 + sin(t * 24 + s) * 0.3; } } f.j.head.rotation.z = sin(t * 1.1) * 0.22; };
        return f;
      } },
    { id: 'mannequin', name: 'Window Dummy', role: 'open', tell: 'Moves only when the light goes out.', note: 'Someone keeps changing its pose.', portrait: { d: 1.9, drop: 0.2 }, blink: 1,
      make() {
        const wax = '#c9bfae', wx = G.hide('wax', wax, null, 3), wt = wx.clone(); wt.repeat.set(3, 2); wt.shared = false; const f = G.person({ seed: 7, face: { skin: wax, blank: 0.32, seed: 7, tile: ['wax', 256, 1], wounds: [['stitch', 316, 300, 110, 0.4, 0.8]] }, noNose: 0, noEars: 1, hair: { style: 'none' }, torsoMat: G.skinMat({ map: wt, roughness: 0.42 }, { tile: 10, pore: 0.12, bump: 0.9, px: 512, sss: 0.5 }), top: { style: 'plain', color: wax }, legs: { type: 'pants', color: wax, bare: 1 }, barefoot: 1, skinTex: wx });
        const dark = mat('#2a2520'); for (const n of ['shL', 'shR', 'elL', 'elR', 'knL', 'knR']) f.j[n].add(mesh(new THREE.TorusGeometry(0.048, 0.006, 6, 16), dark).rotateX(PI / 2));
        f.j.head.add(box(0.004, 0.26, 0.004, dark, 0.03, 0, 0.108));
        const poses = [[-0.2, -0.3, 0.1, 0.2], [-1.5, -0.2, -0.2, 0.35], [-2.6, -0.5, -1.4, -0.4], [-1.6, -0.1, -1.6, 0], [-1.1, -1.4, -2.3, 0.6]]; let k = 0;
        f.pose = () => { k = (k + 1) % poses.length; const p = poses[k], j = f.j; j.shL.rotation.x = p[0]; j.elL.rotation.x = p[1]; j.shR.rotation.x = p[2]; j.head.rotation.z = p[3]; j.head.rotation.y = -p[3]; j.thL.rotation.x = k % 2 ? -0.4 : 0.3; j.thR.rotation.x = k % 2 ? 0.35 : -0.4; j.knR.rotation.x = 0.2; j.spine.rotation.x = 0.1 * k; };
        f.pose(); f.tick = () => {}; return f;
      } },
    { id: 'couple', name: 'The Newlyweds', role: 'open', tell: 'Two heads. One body. Four arms.', note: 'Till nothing did them part.', portrait: { d: 1.75, drop: 0.12, x: 0.02 },
      make() {
        const f = G.person({ seed: 31, dims: { w: 1.3, limb: 1.1 }, face: { photo: 'groom', skin: '#9e9291', gaunt: 1, tired: 1, veins: '#4d4558', white: '#d8d2c4', iris: '#cfc9bb', pupil: 0.25, seed: 31, wounds: [['gash', 336, 300, 74, 0.2], ['rot', 172, 190, 66, 0]] }, hair: { style: 'short', color: '#1b1512' }, top: { style: 'suit', look: 'burial', color: '#25222a', dirt: '#43301d', gore: [['claws', 306, 110, 84, 0]] }, legs: { type: 'gown', color: '#a39c90', flare: 0.36, cloth: 'lace' } });
        const f2 = G.person({ seed: 32, female: 1, face: { photo: 'deadbride', skin: '#b5aaa6', gaunt: 1, tired: 1, veins: '#4d4558', white: '#d8d2c4', iris: '#cfc9bb', pupil: 0.25, lips: '#5e1512', lashes: 1, seed: 32, wounds: [['torn', 178, 306, 76, 0.5]] }, hair: { style: 'long', color: '#2a1a12' }, hat: 'veil', top: { style: 'plain', color: '#c9c0ad' }, legs: { type: 'pants', color: '#fff' } });
        f.j.neck.position.x = -0.12; f.j.neck.rotation.z = 0.2; const n2 = f2.j.neck; n2.position.x = 0.13; f.j.spine.add(n2);
        const A = []; for (const s of [-1, 1]) { const a = creatureArm(skin('dead', tone('deadbride', '#b0a094'), '#4d4558', 3), 0.27, 0.27, 0.034, { claw: 0.03 }); hurt(f, [[a.elbow, s > 0 ? 'claws' : 'stitch', 0.0275, 0.12, [0, -0.1, 0], 0.3]]); a.position.set(s * 0.2, 0.3, 0.06); f.j.spine.add(a); A.push(a); }
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.neck.rotation.z = 0.3 + sin(t * 1.3) * 0.15; n2.rotation.z = -0.32 + sin(t * 1.7) * 0.14; f2.j.head.rotation.x = 0.1; f2.j.head.rotation.y = -0.35 + jit(t, 0.03); f.j.head.rotation.y = 0.3 + jit(t + 2, 0.03); A.forEach((a, i) => { a.rotation.x = -1.2 + sin(t * 3 + i * 2) * 0.25; a.rotation.z = (i ? 1 : -1) * 0.25; a.elbow.rotation.x = -0.35; }); };
        return f;
      } },
    { id: 'marionette', name: 'The Marionette', role: 'open', tell: 'Its feet never touch the floor.', note: 'Whatever holds the strings is on the floor above.', portrait: { d: 1.9, drop: 0.25 },
      make() {
        const wood = '#c49a74', tx = G.hide('paint', wood, null, 14);
        const f = G.person({ seed: 14, jointed: 1, jaw: 0.3, skinTex: tx, face: { skin: wood, eyeW: 58, eyeH: 27, iris: '#111', pupil: 0.95, white: '#ece5d2', brow: '#3a1f10', blush: '#b01f1a', lips: '#8a1512', seed: 14, worry: -0.6, tile: ['paint', 256, 0.95] }, hair: { style: 'bob', color: '#5b1d14' }, top: { style: 'clown', look: 'clown', color: '#7a2020', tint: '#b09a80', dirt: '#1f140c' }, legs: { type: 'pants', color: '#2e2a45', match: 1 }, dims: { limb: 0.8 } });
        const jaw = box(0.075, 0.05, 0.04, G.skinMat({ map: tx }, { bump: 0.7, px: 512, pore: 0.05 }), 0, -0.1, 0.105), gap = box(0.07, 0.05, 0.02, mat('#0a0404'), 0, -0.075, 0.105); f.j.head.add(gap, jaw, G.fangs(Array.from({ length: 6 }, (_, i) => [(i - 2.5) * 0.0115, -0.05, 0.116, -PI / 2, 0.016, 0.0065, 0]), null, 3)); jaw.add(G.fangs(Array.from({ length: 6 }, (_, i) => [(i - 2.5) * 0.0112, 0.024, 0.012, PI / 2, 0.015, 0.0062, 0]), null, 4));
        const sm = new THREE.LineBasicMaterial({ color: '#8b8577', transparent: true, opacity: 0.55 }), lines = ['haL', 'haR', 'head', 'knL', 'knR'].map(n => { const g = new THREE.BufferGeometry().setFromPoints([G.V(0, 0, 0), G.V(0, 3, 0)]); const l = new THREE.Line(g, sm); l.frustumCulled = false; f.root.add(l); return [n, l]; });
        const v = G.V(0, 0, 0);
        f.tick = (t, dt, st) => {
          const j = f.j, k = Math.floor(t * 7), q = a => sin(k * a) * 0.5; f.body.position.y = 0.16 + Math.abs(sin(t * 4.2)) * 0.12; f.body.rotation.z = sin(t * 2.1) * 0.12;
          j.shL.rotation.z = 1.7 + q(1.7) * 0.7; j.shR.rotation.z = -1.7 + q(2.3) * 0.7; j.elL.rotation.x = -0.9 + q(3.1); j.elR.rotation.x = -0.9 + q(1.1); j.thL.rotation.x = -0.5 + q(2.9); j.thR.rotation.x = -0.4 + q(1.3); j.knL.rotation.x = 0.8 + q(2.2); j.knR.rotation.x = 0.7 + q(3.7); j.head.rotation.z = q(1.9) * 1.0; j.head.rotation.x = q(2.7) * 0.4; jaw.position.y = -0.1 - (k % 2) * 0.035;
          f.root.updateMatrixWorld(); lines.forEach(([n, l]) => { j[n].getWorldPosition(v); f.root.worldToLocal(v); l.position.copy(v); });
        };
        return f;
      } },

    { id: 'ember', name: 'The Ember', role: 'chase', tell: 'Burnt black, and still glowing inside.', note: 'It wants to be let out. It will not say of what.', portrait: { d: 1.8, drop: 0.2 }, runs: 1,
      make() {
        const im = G.pic('ember'), draw = hot => G.canvas(512, 512, c => { if (im) { c.drawImage(im, 0, 0, 512, 512); if (hot) { const q = c.getImageData(0, 0, 512, 512), d = q.data; for (let i = 0; i < d.length; i += 4) { const k = clamp((d[i] - d[i + 2] - 60) / 90, 0, 1); d[i] *= k; d[i + 1] *= k; d[i + 2] *= k; } c.putImageData(q, 0, 0); } return; } c.fillStyle = hot ? '#000' : '#0c0908'; c.fillRect(0, 0, 512, 512); const r = G.rng(3); for (let i = 0; i < 26; i++) { let x = r() * 512, y = r() * 512; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (r() - 0.5) * 100; y += (r() - 0.5) * 100; c.lineTo(x, y); } c.strokeStyle = '#a22c06'; c.lineWidth = 10; c.stroke(); c.strokeStyle = '#ffb347'; c.lineWidth = 3; c.stroke(); } });
        const t0 = G.tex(draw(0), 1, 1), t1 = G.tex(draw(1), 1, 1), h0 = t0.clone(), h1 = t1.clone(); h0.repeat.set(5, 2.5); h1.repeat.set(5, 2.5); const burnt = (a, b) => new THREE.MeshLambertMaterial({ map: a, emissive: '#ffffff', emissiveMap: b, emissiveIntensity: 1 }), m = burnt(t0, t1), mh = burnt(h0, h1);
        const f = G.person({ seed: 13, dims: { limb: 0.78, w: 0.94 }, noEars: 1, noNose: 1, face: { skin: '#14100e', seed: 13 }, hair: { style: 'none' }, top: { style: 'plain', color: '#111' }, legs: { type: 'pants', color: '#111' }, barefoot: 1, hand: { claw: 0.06 } });
        f.root.traverse(o => { if (o.isMesh && o !== f.shadow) o.material = o === f.headMesh ? mh : m; }); f.skins = [];
        const glow = new THREE.MeshBasicMaterial({ color: '#ffcf70' }); for (const x of [-1, 1]) f.j.head.add(ball(0.016, glow, x * 0.04, 0.012, 0.104));
        const w = G.maw(0.042, 0.066, { teeth: 14, len: 0.032 }); w.position.set(0, -0.07, 0.105); w.children[0].children[0].material.color.set('#c8400a'); f.j.head.add(w);
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.shL.rotation.x = -1.5 + sin(st.phase) * 0.35; f.j.shR.rotation.x = -1.5 - sin(st.phase) * 0.35; f.j.elL.rotation.x = f.j.elR.rotation.x = -0.25; m.emissiveIntensity = mh.emissiveIntensity = 1.5 + G.drift(t * 5, 1) * 0.6 + sin(t * 13) * 0.2; w.open(0.7 + sin(t * 11) * 0.3); f.j.head.rotation.z = jit(t, 0.06); };
        return f;
      } },
    { id: 'crawler', name: 'Bent Agnes', role: 'chase', tell: 'On all fours, belly up, head upside down.', note: 'She used to feed the pigeons on 38.', runs: 1, portrait: { y: 0.72, d: 1.9 },
      make() {
        const m = skin('dead', tone('crone', '#a69a8c'), '#54404e', 16), f = rig(), rag = G.wearTile('shroud', '#9a9482'), dr = rag && rag.clone(); if (dr) { dr.repeat.set(4, 3); dr.shared = false; } const dress = G.cloth(dr ? '#ffffff' : '#4c4a3d', { map: dr || null });
        const b = grp(f.body, 0, 0.66, 0), t0 = ball(0.2, dress, 0, 0, -0.18, 0.95, 0.7, 1.7); b.add(t0, ball(0.17, dress, 0, -0.03, -0.46, 1.1, 0.9, 1));
        const src = G.person({ seed: 16, female: 1, face: { photo: 'crone', skin: '#9d7a66', age: 1, gaunt: 1, white: '#e2dac5', iris: '#ddd', pupil: 0.2, socket: '#1a1010', veins: '#54404e', brow: '#aaa', seed: 16 }, hair: { style: 'long', color: '#a7a297' }, top: { style: 'plain', color: '#555' }, legs: { type: 'pants', color: '#555' } });
        const neck = grp(b, 0, 0.0, 0.14); neck.add(cyl(0.045, 0.055, 0.2, m, 0, 0, 0.07).rotateX(PI / 2)); const h = src.j.head; h.position.set(0, 0, 0.24); neck.add(h);
        const w = G.maw(0.05, 0.075, { teeth: 16, len: 0.035 }); w.position.set(0, -0.075, 0.108); h.add(w);
        const L = []; [[1, 0.06], [-1, 0.06], [1, -0.42], [-1, -0.42]].forEach(([s, z], i) => { const a = creatureArm(m, 0.5, 0.72, 0.042, { finger: 0.09, claw: 0.04, spread: 0.22 }); a.position.set(s * 0.13, 0.02, z); a.rotation.order = 'YXZ'; b.add(a); L.push([a, s, i]); hurt(f, [[a, ['rot', 'claws', 'bruise', 'torn'][i], 0.0435, 0.14, [0, -0.28, 0], i * 1.3], [a.elbow, ['stitch', 'burn', 'gash', 'bite'][i], 0.0335, 0.13, [0, -0.3, 0], i * 2 + 0.5]]); });
        f.focus = h; f.tick = (t, dt, st) => { const p = st.phase * 1.35; b.position.y = 0.62 + sin(p * 2) * 0.05; b.rotation.z = sin(p) * 0.12; h.rotation.z = PI + jit(t, 0.07); h.rotation.x = 0.15; w.open(0.55 + sin(t * 14) * 0.4); L.forEach(([a, s, i]) => { const o = p + (i % 3 ? PI : 0); a.rotation.z = s * (2.05 + sin(o) * 0.16); a.rotation.y = s * -0.2 + sin(o) * 0.55; a.elbow.rotation.z = -s * (1.72 + cos(o) * 0.22); }); };
        return f;
      } },
    { id: 'centipede', name: 'The Procession', role: 'chase', tell: 'A chain of torsos, walking on hands.', note: 'Each floor makes it longer.', runs: 1, portrait: { y: 1.0, d: 2.5 },
      make() {
        const f = rig(), m = skin('sewn', tone('feral', '#b3917f'), '#6d2a30', 18), bt = m.map.clone(), raw = G.gumMat(), seg = [], n = 8; bt.repeat.set(3, 2); bt.shared = false; const mb = G.skinMat({ map: bt }, { tile: 8, bump: 0.8, px: 512 });
        for (let i = 0; i < n; i++) { const g = grp(f.body); const bd = mesh(new THREE.SphereGeometry(0.2 - i * 0.008, 24, 18), mb); bd.scale.set(1.05, 0.72, 1.05); g.add(bd, mesh(new THREE.TorusGeometry(0.15, 0.022, 8, 22), raw, 0, 0, -0.14)); if (i < 5) hurt(f, [[g, ['bite', 'stitch', 'torn', 'claws', 'rot'][i], 0.212 - i * 0.008, 0.2, [0, 0.01, 0], [0.5, -0.4, 0.2, -0.7, 0.6][i], { sy: 0.72 }]]); const arms = []; for (const s of [-1, 1]) { const a = creatureArm(m, 0.3, 0.42, 0.032, { finger: 0.06 }); a.position.set(s * 0.15, 0.02, 0); g.add(a); arms.push([a, s]); } seg.push([g, arms]); }
        const src = G.person({ seed: 18, face: { photo: 'feral', skin: '#83655f', gaunt: 1, white: '#e8d9b0', iris: '#5d0f0c', veins: '#6d2a30', socket: '#1a0808', seed: 18, worry: -0.8, wounds: [['stitch', 330, 262, 110, 1.4]] }, hair: { style: 'none' }, top: { style: 'plain', color: '#555' }, legs: { type: 'pants', color: '#555' } }); src.repaint({ grin: 0.85 });
        const h = src.j.head; h.position.set(0, 0.16, 0.2); h.scale.setScalar(1.25); seg[0][0].add(h); f.focus = h;
        f.tick = (t, dt, st) => { seg.forEach(([g, arms], i) => { const o = st.phase * 0.9 - i * 0.75; g.position.set(sin(o * 0.55) * 0.16 * Math.min(1, i * 0.4), 0.52 + Math.max(0, 2 - i) * 0.17 + sin(o) * 0.03, -i * 0.3); g.rotation.x = i < 2 ? -0.5 + i * 0.2 : 0; g.rotation.y = cos(o * 0.55) * 0.12; arms.forEach(([a, s]) => { const q = o + (s > 0 ? PI : 0); if (i < 1) { a.rotation.x = -1.5 + sin(t * 9 + s) * 0.35; a.rotation.z = s * 0.35; a.elbow.rotation.x = -0.4; } else { a.rotation.z = s * (1.0 + sin(q) * 0.12); a.rotation.x = sin(q) * 0.55; a.elbow.rotation.z = -s * (1.0 + cos(q) * 0.2); } }); }); h.rotation.z = jit(t, 0.05); };
        return f;
      } },

    { id: 'ceiling', name: 'The Upstairs Neighbour', role: 'ambush', tell: 'Check the ceiling, not the floor.', note: 'You have heard her walking for years.', portrait: { y: 1.05, d: 1.9, flip: 1 },
      make() {
        const f = G.person({ seed: 19, female: 1, skinTex: G.hide('dead', '#a39d9c', '#46465c', 19), barefoot: 1, dims: { limb: 0.85, arm: 0.72 }, face: { photo: 'starved', skin: '#7a6c63', gaunt: 1, tired: 1, white: '#0a0808', iris: '#0a0808', socket: '#000', veins: '#46465c', lips: '#2a1518', mouthOpen: 24, mouthW: 26, seed: 19 }, hair: { style: 'none' }, top: { style: 'gown', look: 'shroud', cloth: 'grave', color: '#8b8a80', dirt: '#2a2018', sleeves: 'none', gore: [['torn', 214, 96, 90, 0.4]] }, legs: { type: 'gown', color: '#8b8a80', flare: 0.3, len: 0.7, match: 1 }, hand: { finger: 0.1, claw: 0.03, spread: 0.14 } }); hurt(f, [['elL', 'claws', 0.0275, 0.13, [0, -0.15, 0], 0.4], ['elR', 'rot', 0.0275, 0.11, [0, -0.14, 0], -0.2], ['shR', 'stitch', 0.034, 0.13, [0, -0.2, 0], 0.2]]);
        G.hair(f.j.head, { style: 'long', color: '#0d0a0a' }, 4); f.j.head.children[f.j.head.children.length - 1].visible = false; f.j.head.children[f.j.head.children.length - 1].geometry.dispose();
        const r = G.rng(7), long = G.strands(Array.from({ length: 60 }, (_, i) => { const a = 0.6 + i / 59 * (PI * 2 - 1.2); return [sin(a) * 0.1, -0.1, cos(a) * 0.1 - 0.01, 0.62 + r() * 0.2, 0, 0]; }), mat('#0d0a0a'), 0.013);
        long.scale.y = -1; f.j.head.add(long);
        const pivot = grp(f.root, 0, 2.56, 0); f.root.remove(f.body); pivot.add(f.body); f.body.rotation.z = PI; f.flip = 1;
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.shL.rotation.x = -2.2 + sin(t * 2) * 0.3; f.j.shR.rotation.x = -2.5 + sin(t * 2.3) * 0.3; f.j.head.rotation.z = sin(t * 1.4) * 0.5; f.j.head.rotation.x = 0.15; };
        return f;
      } },
    { id: 'drowned', name: 'The Drowned Guest', role: 'ambush', tell: 'The lights blink. She is closer.', note: 'Room 21 was never drained.', blink: 1,
      make() {
        const f = G.person({ seed: 20, female: 1, skinTex: G.hide('soaked', '#7f9196', '#33414e', 20), barefoot: 1, dims: { limb: 0.88 }, face: { photo: 'drowned', skin: '#665f57', gaunt: 1, tired: 1, white: '#cfd6d2', iris: '#b9c4c4', pupil: 0.2, veins: '#33414e', lips: '#2c3b46', mouthOpen: 16, seed: 20 }, hair: { style: 'long', color: '#0c0f10' }, top: { style: 'gown', look: 'silt', cloth: 'grave', color: '#8f9f99', dirt: '#26332c', sleeves: 'none' }, legs: { type: 'gown', color: '#84948e', flare: 0.27, match: 1 }, hand: { finger: 0.08 } }); hurt(f, [['elL', 'torn', 0.028, 0.13, [0, -0.13, 0], 0.4], ['elR', 'bite', 0.028, 0.11, [0, -0.12, 0], -0.3], ['shL', 'bruise', 0.036, 0.16, [0, -0.16, 0], 0.4]]);
        const r = G.rng(2); f.j.head.add(G.strands(Array.from({ length: 22 }, (_, i) => { const u = i / 21 * 2 - 1; return [u * 0.085, 0.085, 0.098 - u * u * 0.03, 0.42 + r() * 0.16, 0.04, u * 0.05 + (u > 0 ? 0.05 : -0.05)]; }), mat('#0c0f10'), 0.011));
        const pud = mesh(new THREE.CircleGeometry(0.6, 24), new THREE.MeshBasicMaterial({ color: '#0a1416', transparent: true, opacity: 0.6, depthWrite: false }), 0, 0.014, 0); pud.rotation.x = -PI / 2; f.root.add(pud);
        let k = 0; f.pose = () => { k++; const j = f.j; j.head.rotation.z = [0.3, -0.38, 0.12, -0.25][k % 4]; j.shL.rotation.x = [-0.1, -1.2, -0.3, -1.6][k % 4]; j.shR.rotation.x = [-0.9, -0.2, -1.5, -1.5][k % 4]; j.spine.rotation.x = 0.12 + (k % 3) * 0.12; j.thL.rotation.x = k % 2 ? -0.4 : 0.2; j.thR.rotation.x = k % 2 ? 0.2 : -0.4; };
        f.pose(); f.tick = (t) => { f.j.head.rotation.x = 0.25 + jit(t, 0.012); }; return f;
      } },
    { id: 'dark', name: 'The Dark', role: 'ambush', tell: 'The hall lights die, one by one, towards you.', note: 'Eyes first. Then the teeth.', dark: 1,
      make() {
        const k = G.skinMat({ color: '#050506', roughness: 0.42, envMapIntensity: 0.22, normalMap: G.pores(3, 3), normalScale: new THREE.Vector2(0.9, 0.9) }, { sss: 0, pore: 0.8, tile: 4, wet: 0.6 }), w = new THREE.MeshBasicMaterial({ color: '#f2efe2' });
        const f = G.person({ seed: 2, dims: { scale: 1.22, arm: 0.86, limb: 0.9, w: 1.05 }, noNose: 1, face: { skin: '#000000', blank: 1 }, hair: { style: 'none' }, top: { style: 'plain', color: '#000000' }, legs: { type: 'pants', color: '#000000' }, hand: { finger: 0.13, claw: 0.06, spread: 0.18 } });
        f.root.traverse(o => { if (o.isMesh && o !== f.shadow) o.material = k; });
        for (const x of [-1, 1]) f.j.head.add(ball(0.019, w, x * 0.043, 0.02, 0.106, 1, 1, 0.5));
        // two rows of teeth that part as it comes closer
        const tm = G.toothMat({ side: THREE.DoubleSide, emissive: '#6d6856' }), rows = [-1, 1].map(s => { const r = G.rng(s + 5), L = [], g = grp(f.j.head); for (let i = 0; i < 15; i++) { const u = i / 14 * 2 - 1; L.push([u * 0.07, -0.05 + u * u * 0.032 + s * 0.012, 0.107 - u * u * 0.026, -s * PI / 2 + (r() - 0.5) * 0.25, 0.026 + r() * 0.016, 0.0058, 0.1]); } g.add(G.fangs(L, tm, s + 8)); return [g, s]; });
        f.tick = (t, dt, st) => { G.walk(f, st); const o = clamp(1 - (st.dist - 2) / 7, 0, 1); rows.forEach(([g, s]) => { g.scale.y = 0.1 + o * 0.9; g.position.y = -0.05 * (0.9 - o * 0.9) + s * 0.017 * o; }); f.j.shL.rotation.z = 0.3; f.j.shR.rotation.z = -0.3; f.j.head.rotation.z = sin(t * 0.7) * 0.25; };
        return f;
      } },
  ];

  G.makeHuman = h => G.person(h);
  // Impostors copy a resident; the others have one fixed body.
  G.makeMonster = (m, base) => { const f = m.role === 'disguised' ? m.make(base || plainHumans[0]) : m.make(); f.monster = m; return f; };
  // At arm's length the last of the human face goes.
  G.feral = f => {
    const id = f.monster.id, c = f.face; if (!f.repaint) return; if (f.monster.role === 'disguised') f.rot(1);
    if (['stretch', 'reversed', 'grin', 'ceiling', 'drowned', 'couple', 'marionette'].includes(id)) { Object.assign(c, { white: '#efe6cf', iris: '#120606', pupil: 0.5, eyeH: 34, eyeW: 58, socket: '#120202', tired: 1, gaunt: 1, blush: '#5a0f0c', worry: -1.6, veins: '#5a1a1c' }); f.repaint({ grin: id === 'grin' ? 1 : 0.72 }); }
    if (id === 'mannequin') { c.blank = 1; c.veins = '#3a2a20'; f.repaint(); const m = G.maw(0.05, 0.075, { teeth: 18, len: 0.036 }); m.position.set(0, -0.06, 0.112); f.j.head.add(m); }
    if (id === 'surgeon') { f.lunge = 1; Object.assign(c, { eyeH: 34, eyeW: 58, pupil: 0.3, iris: '#7a1410', white: '#efe6cf' }); f.repaint(); }
  };
  G.plainHumans = plainHumans;
  // Fixed costumes for the case files, so each impostor always looks the same there.
  G.fileCostume = { hinge: 'broker', grin: 'student', stretch: 'violinist', slip: 'chef', witness: 'guard', split: 'nurse', reversed: 'courier' };
})();
