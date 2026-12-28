// The cast: 20 residents to bring down, 20 things to leave behind.
(function () {
  const G = window.G, PI = Math.PI, { mat, mesh, grp, add, box, cyl, ball, cone } = G;
  const S = G.shade, sin = Math.sin, cos = Math.cos, clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  // --- 20 humans ------------------------------------------------------------
  G.HUMANS = [
    { id: 'nurse', name: 'Mara', role: 'Night nurse', line: 'The ward is empty. All the beds are empty.', female: 1, hair: { style: 'bun', color: '#3a2416' }, hat: 'nurse', face: { skin: '#d0a285', iris: '#3f5f4e', lashes: 1, tired: 1, lips: '#8e4b42' }, top: { style: 'scrubs', color: '#5f93a0', sleeves: 'short' }, legs: { type: 'pants', color: '#557f8a' }, shoes: '#d8d5cc' },
    { id: 'grandfather', name: 'Otis', role: 'Grandfather', line: 'Slow legs. Thank you for waiting.', dims: { scale: 0.95, belly: 0.2 }, hair: { style: 'balding', color: '#b9b4a8' }, glasses: 1, face: { skin: '#cfa38a', age: 1, iris: '#61707a', brow: '#b5afa2', moustache: '#b9b4a8' }, top: { style: 'cardigan', color: '#7b5a3a' }, legs: { type: 'pants', color: '#4a4238' }, props: ['cane'], gait: { stoop: 0.24, limp: 1, stride: 0.34 }, slow: 0.82 },
    { id: 'boy', name: 'Theo', role: 'Boy with a balloon', line: 'It told me to say I was alone.', small: 1, dims: { scale: 0.68, head: 1.1, leg: 0.8, torso: 0.46 }, hair: { style: 'short', color: '#5b371c' }, face: { skin: '#dcb093', iris: '#5a4226', eyeW: 54, eyeH: 21, browW: 5, age: 0 }, top: { style: 'tee', color: '#c9a63c', accent: '#9a3b2b', sleeves: 'short' }, legs: { type: 'pants', color: '#33455d' }, props: ['balloon'] },
    { id: 'mother', name: 'Ines', role: 'Expectant mother', line: 'Please. Both of us.', female: 1, pregnant: 1, hair: { style: 'long', color: '#1d1310' }, face: { skin: '#b67f5e', iris: '#2e1c12', lashes: 1, lips: '#7f3a32', tears: 1 }, top: { style: 'plain', color: '#a9604f', sleeves: 'short' }, legs: { type: 'skirt', color: '#a9604f', len: 0.5, tex: 1 }, shoes: '#3a2b24', gait: { stoop: -0.08 } },
    { id: 'broker', name: 'Mr. Vance', role: 'Stockbroker', line: 'I will pay you. Whatever you want. Go.', hair: { style: 'short', color: '#241a14' }, face: { skin: '#d3a88b', iris: '#4b6272', stubble: '#3a2a20', frown: 1 }, top: { style: 'suit', color: '#2c313c' }, legs: { type: 'pants', color: '#262a34' }, props: ['briefcase'] },
    { id: 'janitor', name: 'Walt', role: 'Janitor', line: 'That was not water I was mopping.', dims: { belly: 0.25 }, hair: { style: 'balding', color: '#5b5148' }, hat: 'cap', hatColor: '#3e4b3a', face: { skin: '#c08f70', age: 0.7, iris: '#3c4a30', stubble: '#4a4038', moustache: '#5b5148' }, top: { style: 'jacket', color: '#56694f' }, legs: { type: 'pants', color: '#4a5a45' }, props: ['mop'] },
    { id: 'chef', name: 'Bruno', role: 'Chef', line: 'Do not ask what was in the freezer.', dims: { belly: 0.55, w: 1.1 }, hair: { style: 'short', color: '#17100c' }, hat: 'chef', face: { skin: '#cc9878', iris: '#2f1f14', moustache: '#17100c', blush: '#b8432f' }, top: { style: 'chef', color: '#e4dfd2' }, legs: { type: 'pants', color: '#3a3b40' }, apron: '#d6d0c0' },
    { id: 'guard', name: 'Dale', role: 'Security guard', line: 'Cameras went dark one floor at a time.', dims: { w: 1.08 }, hair: { style: 'short', color: '#2b1c12' }, hat: 'guard', hatColor: '#1e2838', face: { skin: '#8a5a3d', iris: '#20130b', age: 0.45 }, top: { style: 'guard', color: '#34465f' }, legs: { type: 'pants', color: '#1e2430' }, props: ['torch'] },
    { id: 'bride', name: 'Celeste', role: 'Bride', line: 'I am not a ghost. I was in the ballroom.', female: 1, hair: { style: 'bun', color: '#6b3f1f' }, hat: 'veil', face: { skin: '#dcb79d', iris: '#50695c', lashes: 1, tears: 1, lips: '#97322f' }, top: { style: 'bride', color: '#e9e5da', sleeves: 'none' }, legs: { type: 'gown', color: '#e9e5da', flare: 0.42, tex: 1 }, props: ['bouquet'], shoes: '#ddd' },
    { id: 'courier', name: 'Jun', role: 'Courier', line: 'Somebody signed for this. Nobody was there.', hair: { style: 'short', color: '#0f0c0b' }, hat: 'cap', hatColor: '#8a3a1e', face: { skin: '#d6ac86', iris: '#21150e', eyeH: 14 }, top: { style: 'courier', color: '#a1472a' }, legs: { type: 'pants', color: '#3d3a36' }, props: ['parcel'] },
    { id: 'widow', name: 'Mrs. Halloran', role: 'Widow from 31C', line: 'My husband was at the door. He died in May.', female: 1, dims: { scale: 0.88, belly: 0.15 }, hair: { style: 'balding', color: '#cfcac0' }, hat: 'scarf', hatColor: '#6f2f3a', glasses: 1, face: { skin: '#d6b39c', age: 1, iris: '#5d7683', brow: '#bcb6aa', lips: '#96625a' }, top: { style: 'cardigan', color: '#4b4a63', accent: '#b9aebc' }, legs: { type: 'skirt', color: '#3a3340', len: 0.56 }, props: [['bag', '#7a5b34']], gait: { stoop: 0.3, stride: 0.32 }, slow: 0.85 },
    { id: 'student', name: 'Priya', role: 'Student', line: 'I had my headphones on. I did not hear them scream.', female: 1, dims: { scale: 0.95 }, hair: { style: 'pony', color: '#120d0c' }, face: { skin: '#a8734f', iris: '#1f130c', lashes: 1, eyeW: 50 }, top: { style: 'hoodie', color: '#5d4a78', mark: '#ddd', text: 'B–12' }, legs: { type: 'pants', color: '#2f3d55' }, props: ['phones', ['backpack', '#35544a']], shoes: '#c9c4ba' },
    { id: 'firefighter', name: 'Sgt. Cole', role: 'Firefighter', line: 'It was never a fire.', dims: { w: 1.14 }, hair: { style: 'short', color: '#4a2f1b' }, hat: 'fire', face: { skin: '#c9977a', soot: 1, iris: '#41606e', stubble: '#2d2019' }, top: { style: 'fire', color: '#3b3224' }, legs: { type: 'pants', color: '#352d20' }, props: ['axe'], shoes: '#111' },
    { id: 'violinist', name: 'Anselm', role: 'Violinist', line: 'It was humming the piece I was practising.', dims: { w: 0.92, scale: 1.04 }, hair: { style: 'bob', color: '#7d776c' }, face: { skin: '#d9b7a0', age: 0.5, gaunt: 1, iris: '#50616b' }, top: { style: 'suit', color: '#17161a', accent: '#0c0b0e' }, legs: { type: 'pants', color: '#17161a' }, props: ['violin'] },
    { id: 'wheelchair', name: 'Ruth', role: 'Woman in a wheelchair', line: 'Every ramp. They blocked every ramp.', small: 1, female: 1, hair: { style: 'curly', color: '#46261a' }, face: { skin: '#8f5d41', iris: '#24140c', lashes: 1, lips: '#7d3a34' }, top: { style: 'jacket', color: '#3f7a72' }, legs: { type: 'pants', color: '#3b3346' }, props: ['chair'], gait: { wheel: 1 } },
    { id: 'priest', name: 'Father Emil', role: 'Priest', line: 'I said the words. They said them with me.', hair: { style: 'balding', color: '#8b857a' }, face: { skin: '#cda087', age: 0.8, iris: '#3d4f52', tired: 1 }, top: { style: 'priest', color: '#1b1a1f' }, legs: { type: 'gown', color: '#1b1a1f', flare: 0.27 }, props: ['book'] },
    { id: 'builder', name: 'Kofi', role: 'Construction worker', line: 'There is no fiftieth floor on the plans.', dims: { w: 1.1 }, hair: { style: 'short', color: '#0c0908' }, hat: 'hard', hatColor: '#d8a51e', face: { skin: '#6a432c', iris: '#170d08', stubble: '#120b08' }, top: { style: 'hivis', color: '#c2601c' }, legs: { type: 'pants', color: '#54585c' }, props: ['wrench'], shoes: '#5a3c1e' },
    { id: 'bather', name: 'Leon', role: 'Man in a bathrobe', line: 'Something came up through the drain.', dims: { belly: 0.3 }, hair: { style: 'none' }, hat: 'towel', hatColor: '#c7bfae', barefoot: 1, face: { skin: '#dcb095', iris: '#54442c', stubble: '#6a4a34', mouthOpen: 10 }, top: { style: 'robe', color: '#8fa3a6' }, legs: { type: 'gown', color: '#8fa3a6', len: 0.55, flare: 0.23 }, gait: { shiver: 1 } },
    { id: 'clown', name: 'Pip', role: 'Party clown', line: 'I know how I look. Please.', dims: { belly: 0.2 }, hair: { style: 'curly', color: '#a8401c' }, hat: 'party', face: { skin: '#d9d2c4', clown: 1, iris: '#3a5a3a', tears: 1, hairline: '#a8401c' }, top: { style: 'clown', color: '#b32a2a' }, legs: { type: 'pants', color: '#d6b23c' }, gloves: '#e8e4da', shoes: '#8a1d1d', gait: { shiver: 1 } },
    { id: 'patient', name: 'Bed 9', role: 'Bandaged patient', line: 'They kept calling it a visitor.', barefoot: 1, hair: { style: 'none' }, noNose: 0, face: { skin: '#d2ab93', bandage: 1, iris: '#4a5f6a', tired: 1 }, top: { style: 'gown', color: '#a9c0bd', sleeves: 'short' }, legs: { type: 'gown', color: '#a9c0bd', len: 0.6, flare: 0.24 }, props: ['iv'], gait: { limp: 1, stride: 0.34 }, slow: 0.88 },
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
        reveal && reveal(f, r, st, ctx);
      };
      return f;
    };
  }
  const jit = (t, a) => sin(t * 47) * a + sin(t * 31 + 1) * a;

  // Rigs for creatures that are not built from the person rig.
  function rig(focus) { const f = { root: new THREE.Group(), j: {} }; f.body = grp(f.root); f.focus = focus || f.body; f.shadow = G.blobShadow(0.55); f.root.add(f.shadow); return f; }
  function creatureArm(m, a, b, r, handO) { const s = new THREE.Group(); s.add(cyl(r, r * 0.8, a, m, 0, -a / 2, 0, 8), ball(r * 1.15, m)); const e = grp(s, 0, -a, 0); e.add(ball(r * 0.95, m), cyl(r * 0.8, r * 0.5, b, m, 0, -b / 2, 0, 8)); const h = grp(e, 0, -b, 0); h.add(G.hand(m, handO)); s.elbow = e; s.hand = h; return s; }
  const skin = (c, v, s) => G.skinMat({ map: G.tex(G.paintSkin(c, v, s)) });

  // --- 20 monsters ------------------------------------------------------------
  // role: disguised | open (walks the hall) | chase (hunts a resident) | ambush (the hall looks empty)
  G.MONSTERS = [
    { id: 'hinge', name: 'The Hinge', role: 'disguised', tell: 'The jaw drops, and keeps dropping, to the chest.', note: 'Wears a resident until it is hungry.',
      make: impostor(f => { const m = G.maw(0.062, 0.21, { teeth: 20, len: 0.055, tongue: 1, at: 0 }); m.position.set(0, -0.055, 0.112); f.j.head.add(m); return { m }; }, (f, r, st, c) => { c.m.open(r); c.m.position.y = -0.05 - r * 0.17; f.j.head.rotation.x = -r * 0.42; f.j.head.rotation.z += jit(st.t, r * 0.03); f.j.shL.rotation.z = r * 0.7; f.j.shR.rotation.z = -r * 0.7; }) },
    { id: 'grin', name: 'The Grin', role: 'disguised', tell: 'The smile passes the ears.', note: 'It practised in the mirror for years.',
      make: impostor(f => { f.face0 = f.face.eyeH || 17; return { paint: k => { f.face.eyeH = f.face0 + k * 15; f.face.pupil = 0.5 - k * 0.3; return { grin: k }; } }; }, (f, r, st) => { f.j.head.rotation.z = r * 0.38 + jit(st.t, r * 0.012); f.j.head.rotation.x = r * 0.16; }) },
    { id: 'stretch', name: 'The Stretch', role: 'disguised', tell: 'The neck rises out of the collar.', note: 'Its head arrives before it does.', portrait: { d: 1.9, drop: 0.3 },
      make: impostor(() => ({}), (f, r, st) => { const L = r * 0.62, n = f.j.neck; f.neckMesh.scale.y = 1 + L / 0.13; f.neckMesh.position.y = 0.03 + L / 2; f.j.head.position.y = f.headY + L; n.rotation.x = r * 0.55 + sin(st.t * 3) * 0.08 * r; n.rotation.z = sin(st.t * 2.1) * 0.34 * r; f.j.head.rotation.x = -r * 0.5; f.j.head.rotation.z = -n.rotation.z * 1.5; }) },
    { id: 'slip', name: 'The Slipping Face', role: 'disguised', tell: 'Eyes, nose and mouth slide down the skull.', note: 'The face was never attached.',
      make: impostor(() => ({ hideNose: 1, paint: k => ({ slip: k }) }), (f, r, st) => { f.j.head.rotation.x = r * 0.2; f.j.head.rotation.z = -r * 0.26 + jit(st.t, r * 0.01); }) },
    { id: 'witness', name: 'The Witness', role: 'disguised', tell: 'More eyes open. Then more.', note: 'It has seen every floor.',
      make: impostor(f => { const E = []; const r = G.rng(12); for (let i = 0; i < 9; i++) { const a = (r() - 0.5) * 2.2, e = (r() - 0.4) * 1.5, b = G.eyeball(0.014 + r() * 0.016); b.position.set(sin(a) * cos(e) * 0.1, sin(e) * 0.125, cos(a) * cos(e) * 0.112); b.rotation.set(-e, a, 0); b.scale.setScalar(0.001); f.j.head.add(b); E.push(b); } return { E, paint: k => ({ eyes: k }) }; }, (f, r, st, c) => { c.E.forEach((e, i) => { e.scale.setScalar(clamp(r * 2.2 - i * 0.12, 0.001, 1)); e.rotation.z = sin(st.t * 5 + i) * 0.5; }); f.j.head.rotation.z += jit(st.t, r * 0.02); f.j.head.scale.setScalar((f.spec.dims && f.spec.dims.head || G.HEAD) * (1 + r * 0.22)); }) },
    { id: 'split', name: 'The Split', role: 'disguised', tell: 'A line runs down the face, and opens.', note: 'Both halves are looking at you.',
      make: impostor(f => { const h = G.splitHead(f); return { h }; }, (f, r, st, c) => { const k = r * (0.85 + sin(st.t * 9) * 0.12); c.h[0].rotation.z = -k * 0.72; c.h[1].rotation.z = k * 0.72; c.h[0].rotation.y = -k * 0.3; c.h[1].rotation.y = k * 0.3; }) },
    { id: 'reversed', name: 'The Reversed', role: 'disguised', tell: 'The body turns away. The head does not.', note: 'It is walking to you backwards.', portrait: { d: 2.3, drop: 0.4, turn: 0.5 },
      make: impostor(() => ({}), (f, r, st) => { const j = f.j; j.hips.rotation.y = PI * r; j.head.rotation.y = -PI * r; j.neck.rotation.x *= 1 - r; j.head.rotation.z = r * 0.3 + jit(st.t, r * 0.015); for (const n of ['L', 'R']) { j['sh' + n].rotation.x = j['sh' + n].rotation.x * (1 - r) + r * (1.25 + sin(st.t * 6) * 0.15); j['el' + n].rotation.x = j['el' + n].rotation.x * (1 - r) + r * 0.55; } }) },

    { id: 'long', name: 'The Long Man', role: 'open', tell: 'Too tall for the hallway. Knuckles on the carpet.', note: 'He folds himself through doors.', portrait: { y: 1.95, d: 2.1 },
      make() {
        const tx = G.paintSkin('#a9a08f', '#5d5a66', 4);
        const f = G.person({ seed: 4, dims: { leg: 1.28, torso: 0.72, arm: 1.5, neck: 0.2, w: 0.84, limb: 0.72, head: 1.05 }, jaw: 1.7, skinTex: tx, barefoot: 1, noEars: 1, noNose: 1, face: { skin: '#b0a694', blank: 0.95, veins: '#6c6672', gaunt: 1, seed: 4 }, hair: { style: 'none' }, top: { style: 'suit', color: '#1a1a1c', accent: '#0a0a0a', dirt: '#3a2c1c' }, legs: { type: 'pants', color: '#161618' }, hand: { finger: 0.15, spread: 0.13, claw: 0.05 } });
        const m = G.maw(0.028, 0.06, { teeth: 9, len: 0.02, at: 0.7 }); m.position.set(0, -0.066, 0.116); f.j.head.add(m);
        f.tick = (t, dt, st) => { const s2 = Object.assign({}, st, { amp: st.amp * 0.8, phase: st.phase * 0.62 }); f.spec.gait = { stride: 0.5, stoop: 0.62 }; G.walk(f, s2); f.j.head.rotation.x = -0.3; f.j.head.rotation.z = sin(t * 0.9) * 0.3; f.j.shL.rotation.x -= 0.62; f.j.shR.rotation.x -= 0.62; m.open(0.6 + sin(t * 4) * 0.3); };
        return f;
      } },
    { id: 'hair', name: 'Mother of Hair', role: 'open', tell: 'Hair from ceiling to floor, and two hands.', note: 'Do not look for the person inside.', portrait: { y: 1.2, d: 2.2 },
      make() {
        const f = rig(), m = mat('#0b0908'), r = G.rng(5), pts = [];
        for (let k = 0; k < 3; k++) for (let i = 0; i < 74; i++) { const a = i / 74 * PI * 2 + k, q = 0.1 + k * 0.045; pts.push([sin(a) * q, 1.86 - k * 0.06, cos(a) * q, 1.7 + r() * 0.16, cos(a) * 0.17, sin(a) * 0.17]); }
        const h = G.strands(pts, m, 0.024); f.body.add(ball(0.19, m, 0, 1.78, 0, 1, 1.1, 1), h, cyl(0.12, 0.36, 1.7, mat('#050404'), 0, 0.88, 0, 16));
        const pale = skin('#b7ab9a', '#4e4a5c', 8), A = [];
        for (const s of [-1, 1]) { const a = creatureArm(pale, 0.36, 0.42, 0.03, { finger: 0.12, claw: 0.05, spread: 0.15 }); a.position.set(s * 0.16, 1.32, 0.2); f.body.add(a); A.push(a); }
        const e = G.eyeball(0.045, '#8c1a12'); e.position.set(0.03, 1.62, 0.225); f.body.add(e);
        f.focus = e; f.tick = (t, dt, st) => { h.rotation.y = sin(t * 0.8) * 0.16; h.scale.x = 1 + sin(t * 2.3) * 0.05; f.body.position.y = 0.03 + sin(t * 1.7) * 0.03; A.forEach((a, i) => { a.rotation.x = -1.35 + sin(t * 2 + i * 2) * 0.22; a.rotation.z = (i ? 1 : -1) * 0.12; a.elbow.rotation.x = -0.15 + sin(t * 2.6 + i) * 0.2; }); e.rotation.y = sin(t * 3) * 0.3; };
        return f;
      } },
    { id: 'glutton', name: 'The Glutton', role: 'open', tell: 'The mouth is in the stomach.', note: 'The last tenant of 44 is still talking in there.', portrait: { y: 1.25, d: 2.5 },
      make() {
        const tx = G.paintSkin('#b58a78', '#7a3440', 9), tm = G.skinMat({ map: G.tex(tx) });
        const f = G.person({ seed: 9, dims: { w: 1.55, belly: 0.95, leg: 0.72, torso: 0.68, limb: 1.7, neck: 0.0, head: 0.84 }, torsoMat: tm, skinTex: tx, barefoot: 1, face: { photo: 'feral', skin: '#83655f', eyeW: 24, eyeH: 9, eyeGap: 48, veins: '#7a3440', blush: '#7a2a22', socket: '#3a1512', lips: '#5c1f1c', seed: 9 }, hair: { style: 'balding', color: '#2a1b14' }, top: { style: 'plain', color: '#b58a78' }, legs: { type: 'pants', color: '#3c3a30' }, hand: { finger: 0.07 } });
        const m = G.maw(0.3, 0.2, { teeth: 24, len: 0.12, tongue: 1 }); m.position.set(0, 0.22, 0.4); m.rotation.x = -0.05; f.j.spine.add(m);
        f.tick = (t, dt, st) => { f.spec.gait = { stride: 0.34 }; G.walk(f, st); f.j.hips.rotation.z = sin(st.phase) * 0.13; m.open(0.42 + Math.abs(sin(t * 2.6)) * 0.58); f.j.shL.rotation.z = 0.55; f.j.shR.rotation.z = -0.55; f.j.head.rotation.z = jit(t, 0.02); };
        f.focus = m; return f;
      } },
    { id: 'surgeon', name: 'Doctor Tines', role: 'open', tell: 'Ten fingers. Ten blades.', note: 'No one remembers hiring him.', portrait: { d: 2.0, drop: 0.32 },
      make() {
        const steel = G.metal('#dfe6e8', { roughness: 0.16, emissive: '#23292b' });
        const f = G.person({ seed: 6, dims: { scale: 1.08, w: 0.96, arm: 0.66 }, mask: '#c2ccc2', noNose: 1, face: { photo: 'mummy', skin: '#644f40', gaunt: 1, tired: 1, socket: '#1a1211', white: '#d9c9a0', iris: '#0a0808', eyeH: 21, seed: 6 }, hair: { style: 'none' }, hat: 'beanie', hatColor: '#6c8a80', top: { style: 'gown', color: '#86a39a', blood: 1 }, legs: { type: 'gown', color: '#7f9c93', len: 0.62, flare: 0.24 }, gloves: '#7a2b26', hand: { finger: 0.05, spread: 0.2, claw: 0.3, clawMat: steel } });
        const l = mesh(new THREE.CircleGeometry(0.03, 16), new THREE.MeshBasicMaterial({ color: '#f4ffe9' }), 0, 0.1, 0.125); f.j.head.add(l);
        f.tick = (t, dt, st) => { G.walk(f, st); for (const [n, s] of [['L', 1], ['R', -1]]) { f.j['sh' + n].rotation.x = -0.55 + sin(t * 1.3 + s) * 0.12; f.j['sh' + n].rotation.z = s * 0.42; f.j['el' + n].rotation.x = -1.15 + sin(t * 2 + s) * 0.2; f.j['ha' + n].rotation.x = 0.5 + sin(t * 9 + s) * 0.08; if (f.lunge) { f.j['sh' + n].rotation.x = -1.25; f.j['sh' + n].rotation.z = s * 0.25; f.j['el' + n].rotation.x = -1.2; f.j['ha' + n].rotation.x = -0.35 + sin(t * 24 + s) * 0.3; } } f.j.head.rotation.z = sin(t * 1.1) * 0.22; };
        return f;
      } },
    { id: 'mannequin', name: 'Window Dummy', role: 'open', tell: 'Moves only when the light goes out.', note: 'Someone keeps changing its pose.', portrait: { d: 1.9, drop: 0.2 }, blink: 1,
      make() {
        const wax = '#c9bfae', f = G.person({ seed: 7, face: { skin: wax, blank: 0.32, seed: 7 }, noNose: 0, noEars: 1, hair: { style: 'none' }, torsoMat: mat(wax), top: { style: 'plain', color: wax }, legs: { type: 'pants', color: wax }, barefoot: 1, skinTex: G.paintSkin(wax, null, 3) });
        const dark = mat('#2a2520'); for (const n of ['shL', 'shR', 'elL', 'elR', 'knL', 'knR']) f.j[n].add(mesh(new THREE.TorusGeometry(0.048, 0.006, 6, 16), dark).rotateX(PI / 2));
        f.j.head.add(box(0.004, 0.26, 0.004, dark, 0.03, 0, 0.108));
        const poses = [[-0.2, -0.3, 0.1, 0.2], [-1.5, -0.2, -0.2, 0.35], [-2.6, -0.5, -1.4, -0.4], [-1.6, -0.1, -1.6, 0], [-1.1, -1.4, -2.3, 0.6]]; let k = 0;
        f.pose = () => { k = (k + 1) % poses.length; const p = poses[k], j = f.j; j.shL.rotation.x = p[0]; j.elL.rotation.x = p[1]; j.shR.rotation.x = p[2]; j.head.rotation.z = p[3]; j.head.rotation.y = -p[3]; j.thL.rotation.x = k % 2 ? -0.4 : 0.3; j.thR.rotation.x = k % 2 ? 0.35 : -0.4; j.knR.rotation.x = 0.2; j.spine.rotation.x = 0.1 * k; };
        f.pose(); f.tick = () => {}; return f;
      } },
    { id: 'couple', name: 'The Newlyweds', role: 'open', tell: 'Two heads. One body. Four arms.', note: 'Till nothing did them part.', portrait: { d: 1.75, drop: 0.12, x: 0.02 },
      make() {
        const f = G.person({ seed: 31, dims: { w: 1.3, limb: 1.1 }, face: { photo: 'mummy', skin: '#644f40', gaunt: 1, tired: 1, veins: '#4d4558', white: '#d8d2c4', iris: '#cfc9bb', pupil: 0.25, seed: 31 }, hair: { style: 'short', color: '#1b1512' }, top: { style: 'suit', color: '#25222a', dirt: '#43301d' }, legs: { type: 'gown', color: '#c9c0ad', flare: 0.36 } });
        const f2 = G.person({ seed: 32, female: 1, face: { photo: 'starved', skin: '#7a6c63', gaunt: 1, tired: 1, veins: '#4d4558', white: '#d8d2c4', iris: '#cfc9bb', pupil: 0.25, lips: '#5e1512', lashes: 1, seed: 32 }, hair: { style: 'long', color: '#2a1a12' }, hat: 'veil', top: { style: 'plain', color: '#c9c0ad' }, legs: { type: 'pants', color: '#fff' } });
        f.j.neck.position.x = -0.12; f.j.neck.rotation.z = 0.2; const n2 = f2.j.neck; n2.position.x = 0.13; f.j.spine.add(n2);
        const A = []; for (const s of [-1, 1]) { const a = creatureArm(skin('#b0a094', '#4d4558', 3), 0.27, 0.27, 0.034, { claw: 0.03 }); a.position.set(s * 0.2, 0.3, 0.06); f.j.spine.add(a); A.push(a); }
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.neck.rotation.z = 0.3 + sin(t * 1.3) * 0.15; n2.rotation.z = -0.32 + sin(t * 1.7) * 0.14; f2.j.head.rotation.x = 0.1; f2.j.head.rotation.y = -0.35 + jit(t, 0.03); f.j.head.rotation.y = 0.3 + jit(t + 2, 0.03); A.forEach((a, i) => { a.rotation.x = -1.2 + sin(t * 3 + i * 2) * 0.25; a.rotation.z = (i ? 1 : -1) * 0.25; a.elbow.rotation.x = -0.35; }); };
        return f;
      } },
    { id: 'marionette', name: 'The Marionette', role: 'open', tell: 'Its feet never touch the floor.', note: 'Whatever holds the strings is on the floor above.', portrait: { d: 1.9, drop: 0.25 },
      make() {
        const wood = '#a8784c', tx = G.paintSkin(wood, null, 14);
        const f = G.person({ seed: 14, jointed: 1, jaw: 0.3, skinTex: tx, face: { skin: wood, eyeW: 58, eyeH: 27, iris: '#111', pupil: 0.95, white: '#ece5d2', brow: '#3a1f10', blush: '#b01f1a', lips: '#8a1512', seed: 14, worry: -0.6 }, hair: { style: 'bob', color: '#5b1d14' }, top: { style: 'clown', color: '#7a2020', dirt: '#1f140c' }, legs: { type: 'pants', color: '#2e2a45' }, dims: { limb: 0.8 } });
        const jaw = box(0.075, 0.05, 0.04, mat(wood), 0, -0.1, 0.105), gap = box(0.07, 0.05, 0.02, mat('#0a0404'), 0, -0.075, 0.105); f.j.head.add(gap, jaw);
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
        const tx = G.canvas(256, 256, c => { c.fillStyle = '#0c0908'; c.fillRect(0, 0, 256, 256); const r = G.rng(3); G.speckle(c, 256, 256, 700, ['#332822', '#000'], 6, 2); for (let i = 0; i < 26; i++) { let x = r() * 256, y = r() * 256; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 7; k++) { x += (r() - 0.5) * 50; y += (r() - 0.5) * 50; c.lineTo(x, y); } c.strokeStyle = '#a22c06'; c.lineWidth = 5; c.stroke(); c.strokeStyle = '#ffb347'; c.lineWidth = 1.6; c.stroke(); } });
        const t0 = G.tex(tx), m = new THREE.MeshLambertMaterial({ map: t0, emissive: '#ffffff', emissiveMap: t0, emissiveIntensity: 1 });
        const f = G.person({ seed: 13, dims: { limb: 0.78, w: 0.94 }, noEars: 1, noNose: 1, face: { skin: '#14100e', seed: 13 }, hair: { style: 'none' }, top: { style: 'plain', color: '#111' }, legs: { type: 'pants', color: '#111' }, barefoot: 1, hand: { claw: 0.06 } });
        f.root.traverse(o => { if (o.isMesh && o !== f.shadow) o.material = m; });
        const glow = new THREE.MeshBasicMaterial({ color: '#ffcf70' }); for (const x of [-1, 1]) f.j.head.add(ball(0.016, glow, x * 0.04, 0.012, 0.104));
        const w = G.maw(0.04, 0.065, { teeth: 11, len: 0.03 }); w.position.set(0, -0.07, 0.105); w.children[0].children[0].material.color.set('#ff7a1a'); f.j.head.add(w);
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.shL.rotation.x = -1.5 + sin(st.phase) * 0.35; f.j.shR.rotation.x = -1.5 - sin(st.phase) * 0.35; f.j.elL.rotation.x = f.j.elR.rotation.x = -0.25; m.emissiveIntensity = 0.75 + sin(t * 13) * 0.25; w.open(0.7 + sin(t * 11) * 0.3); f.j.head.rotation.z = jit(t, 0.06); };
        return f;
      } },
    { id: 'crawler', name: 'Bent Agnes', role: 'chase', tell: 'On all fours, belly up, head upside down.', note: 'She used to feed the pigeons on 38.', runs: 1, portrait: { y: 0.72, d: 1.9 },
      make() {
        const m = skin('#a69a8c', '#54404e', 16), f = rig(), dress = mat('#4c4a3d');
        const b = grp(f.body, 0, 0.66, 0), t0 = ball(0.2, dress, 0, 0, -0.18, 0.95, 0.7, 1.7); b.add(t0, ball(0.17, dress, 0, -0.03, -0.46, 1.1, 0.9, 1));
        const src = G.person({ seed: 16, female: 1, face: { photo: 'starved', skin: '#7a6c63', age: 1, gaunt: 1, white: '#e2dac5', iris: '#ddd', pupil: 0.2, socket: '#1a1010', veins: '#54404e', brow: '#aaa', seed: 16 }, hair: { style: 'long', color: '#a7a297' }, top: { style: 'plain', color: '#555' }, legs: { type: 'pants', color: '#555' } });
        const neck = grp(b, 0, 0.0, 0.14); neck.add(cyl(0.045, 0.055, 0.2, m, 0, 0, 0.07).rotateX(PI / 2)); const h = src.j.head; h.position.set(0, 0, 0.24); neck.add(h);
        const w = G.maw(0.05, 0.075, { teeth: 14, len: 0.035 }); w.position.set(0, -0.075, 0.108); h.add(w);
        const L = []; [[1, 0.06], [-1, 0.06], [1, -0.42], [-1, -0.42]].forEach(([s, z], i) => { const a = creatureArm(m, 0.5, 0.72, 0.042, { finger: 0.09, claw: 0.04, spread: 0.22 }); a.position.set(s * 0.13, 0.02, z); a.rotation.order = 'YXZ'; b.add(a); L.push([a, s, i]); });
        f.focus = h; f.tick = (t, dt, st) => { const p = st.phase * 1.35; b.position.y = 0.62 + sin(p * 2) * 0.05; b.rotation.z = sin(p) * 0.12; h.rotation.z = PI + jit(t, 0.07); h.rotation.x = 0.15; w.open(0.55 + sin(t * 14) * 0.4); L.forEach(([a, s, i]) => { const o = p + (i % 3 ? PI : 0); a.rotation.z = s * (2.05 + sin(o) * 0.16); a.rotation.y = s * -0.2 + sin(o) * 0.55; a.elbow.rotation.z = -s * (1.72 + cos(o) * 0.22); }); };
        return f;
      } },
    { id: 'centipede', name: 'The Procession', role: 'chase', tell: 'A chain of torsos, walking on hands.', note: 'Each floor makes it longer.', runs: 1, portrait: { y: 1.0, d: 2.5 },
      make() {
        const f = rig(), m = skin('#b3917f', '#6d2a30', 18), seg = [], n = 8;
        for (let i = 0; i < n; i++) { const g = grp(f.body); g.add(ball(0.2 - i * 0.008, m, 0, 0, 0, 1.05, 0.72, 1.05), mesh(new THREE.TorusGeometry(0.165, 0.012, 6, 18), mat('#3a0f10'), 0, 0, -0.14)); const arms = []; for (const s of [-1, 1]) { const a = creatureArm(m, 0.3, 0.42, 0.032, { finger: 0.06 }); a.position.set(s * 0.15, 0.02, 0); g.add(a); arms.push([a, s]); } seg.push([g, arms]); }
        const src = G.person({ seed: 18, face: { photo: 'feral', skin: '#83655f', gaunt: 1, white: '#e8d9b0', iris: '#5d0f0c', veins: '#6d2a30', socket: '#1a0808', seed: 18, worry: -0.8 }, hair: { style: 'none' }, top: { style: 'plain', color: '#555' }, legs: { type: 'pants', color: '#555' } }); src.repaint({ grin: 0.85 });
        const h = src.j.head; h.position.set(0, 0.16, 0.2); h.scale.setScalar(1.25); seg[0][0].add(h); f.focus = h;
        f.tick = (t, dt, st) => { seg.forEach(([g, arms], i) => { const o = st.phase * 0.9 - i * 0.75; g.position.set(sin(o * 0.55) * 0.16 * Math.min(1, i * 0.4), 0.52 + Math.max(0, 2 - i) * 0.17 + sin(o) * 0.03, -i * 0.3); g.rotation.x = i < 2 ? -0.5 + i * 0.2 : 0; g.rotation.y = cos(o * 0.55) * 0.12; arms.forEach(([a, s]) => { const q = o + (s > 0 ? PI : 0); if (i < 1) { a.rotation.x = -1.5 + sin(t * 9 + s) * 0.35; a.rotation.z = s * 0.35; a.elbow.rotation.x = -0.4; } else { a.rotation.z = s * (1.0 + sin(q) * 0.12); a.rotation.x = sin(q) * 0.55; a.elbow.rotation.z = -s * (1.0 + cos(q) * 0.2); } }); }); h.rotation.z = jit(t, 0.05); };
        return f;
      } },

    { id: 'ceiling', name: 'The Upstairs Neighbour', role: 'ambush', tell: 'Check the ceiling, not the floor.', note: 'You have heard her walking for years.', portrait: { y: 1.05, d: 1.9, flip: 1 },
      make() {
        const f = G.person({ seed: 19, female: 1, skinTex: G.paintSkin('#a39d9c', '#46465c', 19), barefoot: 1, dims: { limb: 0.85, arm: 0.72 }, face: { photo: 'starved', skin: '#7a6c63', gaunt: 1, tired: 1, white: '#0a0808', iris: '#0a0808', socket: '#000', veins: '#46465c', lips: '#2a1518', mouthOpen: 24, mouthW: 26, seed: 19 }, hair: { style: 'none' }, top: { style: 'gown', color: '#8b8a80', dirt: '#2a2018', sleeves: 'none' }, legs: { type: 'gown', color: '#8b8a80', flare: 0.3, len: 0.7 }, hand: { finger: 0.1, claw: 0.03, spread: 0.14 } });
        G.hair(f.j.head, { style: 'long', color: '#0d0a0a' }, 4); f.j.head.children[f.j.head.children.length - 1].visible = false; f.j.head.children[f.j.head.children.length - 1].geometry.dispose();
        const r = G.rng(7), long = G.strands(Array.from({ length: 60 }, (_, i) => { const a = 0.6 + i / 59 * (PI * 2 - 1.2); return [sin(a) * 0.1, -0.1, cos(a) * 0.1 - 0.01, 0.62 + r() * 0.2, 0, 0]; }), mat('#0d0a0a'), 0.013);
        long.scale.y = -1; f.j.head.add(long);
        const pivot = grp(f.root, 0, 2.56, 0); f.root.remove(f.body); pivot.add(f.body); f.body.rotation.z = PI; f.flip = 1;
        f.tick = (t, dt, st) => { G.walk(f, st); f.j.shL.rotation.x = -2.2 + sin(t * 2) * 0.3; f.j.shR.rotation.x = -2.5 + sin(t * 2.3) * 0.3; f.j.head.rotation.z = sin(t * 1.4) * 0.5; f.j.head.rotation.x = 0.15; };
        return f;
      } },
    { id: 'drowned', name: 'The Drowned Guest', role: 'ambush', tell: 'The lights blink. She is closer.', note: 'Room 21 was never drained.', blink: 1,
      make() {
        const f = G.person({ seed: 20, female: 1, skinTex: G.paintSkin('#7f9196', '#33414e', 20), barefoot: 1, dims: { limb: 0.88 }, face: { photo: 'drowned', skin: '#665f57', gaunt: 1, tired: 1, white: '#cfd6d2', iris: '#b9c4c4', pupil: 0.2, veins: '#33414e', lips: '#2c3b46', mouthOpen: 16, seed: 20 }, hair: { style: 'long', color: '#0c0f10' }, top: { style: 'gown', color: '#8f9f99', dirt: '#26332c', sleeves: 'none' }, legs: { type: 'gown', color: '#84948e', flare: 0.27 }, hand: { finger: 0.08 } });
        const r = G.rng(2); f.j.head.add(G.strands(Array.from({ length: 22 }, (_, i) => { const u = i / 21 * 2 - 1; return [u * 0.085, 0.085, 0.098 - u * u * 0.03, 0.42 + r() * 0.16, 0.04, u * 0.05 + (u > 0 ? 0.05 : -0.05)]; }), mat('#0c0f10'), 0.011));
        const pud = mesh(new THREE.CircleGeometry(0.6, 24), new THREE.MeshBasicMaterial({ color: '#0a1416', transparent: true, opacity: 0.6, depthWrite: false }), 0, 0.014, 0); pud.rotation.x = -PI / 2; f.root.add(pud);
        let k = 0; f.pose = () => { k++; const j = f.j; j.head.rotation.z = [0.3, -0.38, 0.12, -0.25][k % 4]; j.shL.rotation.x = [-0.1, -1.2, -0.3, -1.6][k % 4]; j.shR.rotation.x = [-0.9, -0.2, -1.5, -1.5][k % 4]; j.spine.rotation.x = 0.12 + (k % 3) * 0.12; j.thL.rotation.x = k % 2 ? -0.4 : 0.2; j.thR.rotation.x = k % 2 ? 0.2 : -0.4; };
        f.pose(); f.tick = (t) => { f.j.head.rotation.x = 0.25 + jit(t, 0.012); }; return f;
      } },
    { id: 'dark', name: 'The Dark', role: 'ambush', tell: 'The hall lights die, one by one, towards you.', note: 'Eyes first. Then the teeth.', dark: 1,
      make() {
        const k = new THREE.MeshBasicMaterial({ color: '#010101' }), w = new THREE.MeshBasicMaterial({ color: '#f2efe2' });
        const f = G.person({ seed: 2, dims: { scale: 1.22, arm: 0.86, limb: 0.9, w: 1.05 }, noNose: 1, face: { skin: '#000000', blank: 1 }, hair: { style: 'none' }, top: { style: 'plain', color: '#000000' }, legs: { type: 'pants', color: '#000000' }, hand: { finger: 0.13, claw: 0.06, spread: 0.18 } });
        f.root.traverse(o => { if (o.isMesh && o !== f.shadow) o.material = k; });
        for (const x of [-1, 1]) f.j.head.add(ball(0.019, w, x * 0.043, 0.02, 0.106, 1, 1, 0.5));
        const T = []; for (let i = 0; i < 13; i++) { const u = i / 12 * 2 - 1; for (const s of [-1, 1]) { const c = cone(0.0075, 0.034, w, u * 0.066, -0.052 + u * u * 0.03 + s * 0.012, 0.108 - u * u * 0.024, 4); if (s > 0) c.rotation.x = PI; f.j.head.add(c); T.push([c, s, c.position.y]); } }
        f.tick = (t, dt, st) => { G.walk(f, st); const o = clamp(1 - (st.dist - 2) / 7, 0, 1); T.forEach(([c, s, y]) => { c.scale.y = 0.05 + o; c.position.y = y + s * 0.014 * o; }); f.j.shL.rotation.z = 0.3; f.j.shR.rotation.z = -0.3; f.j.head.rotation.z = sin(t * 0.7) * 0.25; };
        return f;
      } },
  ];

  G.makeHuman = h => G.person(h);
  // Impostors copy a resident; the others have one fixed body.
  G.makeMonster = (m, base) => { const f = m.role === 'disguised' ? m.make(base || plainHumans[0]) : m.make(); f.monster = m; return f; };
  // At arm's length the last of the human face goes.
  G.feral = f => {
    const id = f.monster.id, c = f.face; if (!f.repaint) return;
    if (['stretch', 'reversed', 'grin', 'ceiling', 'drowned', 'couple', 'marionette'].includes(id)) { Object.assign(c, { white: '#efe6cf', iris: '#120606', pupil: 0.5, eyeH: 34, eyeW: 58, socket: '#120202', tired: 1, gaunt: 1, blush: '#5a0f0c', worry: -1.6, veins: '#5a1a1c' }); f.repaint({ grin: id === 'grin' ? 1 : 0.72 }); }
    if (id === 'mannequin') { c.blank = 1; c.veins = '#3a2a20'; f.repaint(); const m = G.maw(0.05, 0.075, { teeth: 16, len: 0.035 }); m.position.set(0, -0.06, 0.112); f.j.head.add(m); }
    if (id === 'surgeon') { f.lunge = 1; Object.assign(c, { eyeH: 34, eyeW: 58, pupil: 0.3, iris: '#7a1410', white: '#efe6cf' }); f.repaint(); }
  };
  G.plainHumans = plainHumans;
  // Fixed costumes for the case files, so each impostor always looks the same there.
  G.fileCostume = { hinge: 'broker', grin: 'student', stretch: 'violinist', slip: 'chef', witness: 'guard', split: 'nurse', reversed: 'courier' };
})();
