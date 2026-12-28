// The golden hour. The sun goes down as the lift does: low and gold on floor 50,
// red by 42, blue dusk through the offices, night below. It rises again in the lobby.
(function () {
  const G = window.G, PI = Math.PI, { mesh, grp } = G;
  const VS = 'varying vec2 u;varying vec3 w;void main(){u=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}';
  const FS = `varying vec2 u;varying vec3 w;uniform vec3 sun,sc;uniform float day,glow;
    float h(float n){return fract(sin(n*127.1)*43758.5);}
    float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=h(i.x+i.y*57.),b=h(i.x+1.+i.y*57.),c=h(i.x+i.y*57.+57.),d=h(i.x+i.y*57.+58.);return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
    void main(){vec3 d=normalize(w-cameraPosition);float e=max(d.y,-.05);
      vec3 low=mix(vec3(.035,.05,.10),vec3(1.5,.62,.17),day),high=mix(vec3(.006,.010,.03),vec3(.32,.30,.42),day);
      vec3 c=mix(low,high,smoothstep(-.02,.5,e));float s=max(dot(d,sun),0.);
      c+=sc*(pow(s,6.)*.5+pow(s,60.)*1.4+smoothstep(.9985,.9992,s)*16.)*day;
      float cl=n2(vec2(atan(d.x,-d.z)*9.,e*34.))*.6+n2(vec2(atan(d.x,-d.z)*24.,e*80.))*.4;c=mix(c,c*vec3(1.35,.8,.62)+sc*.12*day,smoothstep(.5,.85,cl)*.7);
      float a=atan(d.x,-d.z)*30.,b=.02+h(floor(a))*.13+h(floor(a*2.7)+9.)*.05;if(d.y<b-.06){float win=step(.72,h(floor(a*9.)+floor(d.y*170.)*31.));c=mix(vec3(.004,.005,.009),vec3(.09,.045,.025),day)+vec3(1.,.62,.25)*win*.35*(1.-day*.75);}
      gl_FragColor=vec4(c*glow,1.);}`;

  G.Sun = function (W, hall, L) {
    const { HW, HH } = L, S = this, U = { sun: { value: new THREE.Vector3() }, sc: { value: new THREE.Color() }, day: { value: 1 }, glow: { value: 1 } };
    const sky = new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS });
    const light = S.light = new THREE.DirectionalLight('#ff9a48', 0); light.castShadow = true; light.shadow.mapSize.set(2048, 2048); light.shadow.bias = -0.0008; light.shadow.normalBias = 0.02; light.shadow.radius = 5; const c = light.shadow.camera; c.left = -7; c.right = 7; c.bottom = -4.5; c.top = 4.5; c.near = 0.5; c.far = 26; W.scene.add(light, light.target);
    const frameM = G.mat('#4a3322', { roughness: 0.45, normalMap: G.grain(1, 1) }), clothM = S.clothM = G.cloth('#8c2f22', { side: THREE.DoubleSide, normalMap: G.weave(8, 14) });
    // two tall windows in the right-hand wall, for the hotel and the offices
    const tall = S.tall = grp(hall), W1 = 1.42, H1 = 1.72, Y = 1.36; S.curtains = [];
    [-5.1, -8.5].forEach(z => {
      const g = grp(tall, HW - 0.012, Y, z); g.rotation.y = -PI / 2; const pane = mesh(new THREE.PlaneGeometry(W1, H1), sky, 0, 0, 0); g.add(pane);
      g.add(G.bake((() => { const f = new THREE.Group(); f.add(G.ring(W1 + 0.16, H1 + 0.16, 0.085, 0.03, frameM, 0, 0, 0.01), G.bev(0.035, H1, 0.03, frameM, 0, 0, 0.015), G.bev(W1, 0.035, 0.03, frameM, 0, 0.28, 0.015), G.bev(W1 + 0.26, 0.045, 0.15, frameM, 0, -H1 / 2 - 0.07, 0.07), G.bev(W1 + 0.5, 0.03, 0.03, W.brass, 0, H1 / 2 + 0.16, 0.08)); return f; })()));
      for (const s of [-1, 1]) { const q = new THREE.PlaneGeometry(0.4, H1 + 0.42, 26, 22), p = q.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, Math.sin(x * 62 + s) * 0.024 * (1 - y * 0.25)); p.setX(i, x * (0.72 + 0.28 * (0.5 - y))); } q.computeVertexNormals(); const m = mesh(q, clothM, s * (W1 / 2 + 0.1), -0.06, 0.085); m.castShadow = m.receiveShadow = true; g.add(m); S.curtains.push(m); }
    });
    // What the sun is blocked by: the wall with its two openings, never drawn itself
    const ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide });
    const sh = new THREE.Shape(); sh.moveTo(-4, -1); sh.lineTo(17, -1); sh.lineTo(17, 6); sh.lineTo(-4, 6); sh.closePath();
    [5.1, 8.5].forEach(z => [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => { const w = W1 / 2 - 0.02, x0 = z + (a < 0 ? -w : 0.018), x1 = z + (a < 0 ? -0.018 : w), y0 = Y + (b < 0 ? -H1 / 2 : 0.3), y1 = Y + (b < 0 ? 0.26 : H1 / 2), h = new THREE.Path(); h.moveTo(x0, y0); h.lineTo(x0, y1); h.lineTo(x1, y1); h.lineTo(x1, y0); h.closePath(); sh.holes.push(h); }));
    const mask = S.mask = mesh(new THREE.ShapeGeometry(sh), ghost, HW + 0.04, 0, 0); mask.rotation.y = PI / 2; mask.castShadow = true; tall.add(mask); const lid = mesh(new THREE.PlaneGeometry(4, 18), ghost, 0, HH + 0.05, -8); lid.rotation.x = PI / 2; lid.castShadow = true; tall.add(lid);
    // the glass front of the lobby
    const lob = S.lobby = grp(hall, 0, 0, -9); lob.add(mesh(new THREE.PlaneGeometry(HW * 2, HH), sky, 0, HH / 2, -0.06)); const bars = new THREE.Group(); for (const x of [-1.3, -0.66, 0, 0.66, 1.3]) bars.add(G.bev(0.055, HH, 0.07, frameM, x, HH / 2, 0)); for (const y of [0.05, 2.0, HH - 0.04]) bars.add(G.bev(HW * 2, 0.06, 0.07, frameM, 0, y, 0)); for (const x of [-0.09, 0.09]) bars.add(G.bev(0.025, 0.5, 0.03, W.brass, x, 1.05, 0.06)); G.bake(bars); bars.children.forEach(m => { m.castShadow = true; }); lob.add(bars);
    const roof = mesh(new THREE.PlaneGeometry(6, 11), ghost, 0, HH + 0.03, 5.5); roof.rotation.x = PI / 2; const wallG = mesh(new THREE.PlaneGeometry(11, 4), ghost, HW + 0.04, 2, 5.5); wallG.rotation.y = PI / 2; roof.castShadow = wallG.castShadow = true; lob.add(roof, wallG);
    const dir = new THREE.Vector3(), warm = new THREE.Color();
    // floor -> where the sun is and how much of it is left
    S.set = floor => {
      const lobby = floor <= 1, hotel = floor > 40, office = !hotel && floor > 30; tall.visible = hotel || office; lob.visible = lobby; const k = hotel ? (floor - 41) / 9 : 0;
      if (lobby) { dir.set(0.34, 0.3, -1); warm.setRGB(1, 0.66, 0.34); light.intensity = 7.5; U.day.value = 1; U.glow.value = 1.25; }
      else if (hotel) { dir.set(1, 0.4 + k * 0.22, -0.5); warm.setRGB(1, 0.32 + k * 0.24, 0.07 + k * 0.13); light.intensity = 5 + k * 11; U.day.value = 0.45 + k * 0.55; U.glow.value = 0.6 + k * 0.35; }
      else { const q = office ? (floor - 31) / 9 : 0; dir.set(1, 0.8, -0.6); warm.setRGB(0.42, 0.55, 1); light.intensity = office ? 0.55 + q * 0.5 : 0; U.day.value = q * 0.22; U.glow.value = 1; }
      dir.normalize(); U.sun.value.copy(dir); U.sc.value.copy(warm); light.color.copy(warm); light.target.position.set(0, 1, lobby ? -4 : -6.4); light.position.copy(dir).multiplyScalar(13).add(light.target.position); light.target.updateMatrixWorld(); light.shadow.autoUpdate = light.intensity > 0; light.shadow.needsUpdate = true; S.day = U.day.value; S.k = k; S.dir = dir; S.base = light.intensity;
      clothM.color.set(office ? '#39424c' : '#8c2f22');
    };
  };
})();
