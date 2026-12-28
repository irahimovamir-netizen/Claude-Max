// Photographed plaster, concrete, char, marble, lino and carpet laid over the drawn
// walls and floors: colour, fine relief and shine all come from the same picture.
(function () {
  const G = window.G, grey = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); grey.needsUpdate = true;
  const T = G.stoneTex = {}; let left = 0; const wait = []; G.whenStone = f => left ? wait.push(f) : f();
  for (const k in G.STONE || {}) { left++; T[k] = { value: grey }; const im = new Image(); G.loads.push(im); im.onload = () => { const n = im.width, x = new THREE.CanvasTexture(G.canvas(n, n, c => c.drawImage(im, 0, 0))); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = 4; x.shared = true; T[k].value = x; T[k].im = im; if (!--left) wait.splice(0).forEach(f => f()); }; im.src = G.STONE[k]; }

  // low photo, high photo, where they meet, tile size (m), strength of colour, relief (mm)
  const LAY = {
    hotel: { wall: ['walnut', 'plaster', 0.35, 0.9, 1.7, 0.75, 1.1, 0.5, 0.9], floor: ['carpet', 'carpet', 2, 0.55, 0.55, 1, 1, 2.2, 2.2] },
    office: { wall: ['plaster', 'plaster', 0.4, 1.9, 1.9, 0.9, 1.2, 0.9, 1.2], floor: ['carpet', 'carpet', 2, 0.5, 0.5, 1, 1, 2, 2] },
    ward: { wall: ['lino', 'plaster', 0.53, 1.3, 1.6, 0.8, 1.5, 0.15, 1.6], floor: ['lino', 'lino', 2, 1.35, 1.35, 1.5, 1.5, 0.35, 0.35] },
    flooded: { wall: ['concrete', 'concrete', 0.3, 1.6, 1.6, 1.3, 1.3, 1.6, 1.6], floor: ['concrete', 'concrete', 2, 1.4, 1.4, 1, 1, 0.5, 0.5] },
    burnt: { wall: ['char', 'char', 0.3, 0.95, 0.95, 0.85, 0.85, 7, 7], floor: ['char', 'char', 2, 0.8, 0.8, 0.7, 0.7, 5, 5] },
    lobby: { wall: ['plaster', 'plaster', 0.4, 2.2, 2.2, 0.35, 0.35, 0.2, 0.2], floor: ['marble', 'marble', 2, 1.15, 1.15, 1.6, 1.6, 0, 0] },
  };
  // m gets a u-by-v metre sheet; its map repeats "rep" times along the hall
  G.masonry = function (m, len, wid, rep, kindA, stains) {
    const U = m.userData.stone = { pA: { value: grey }, pB: { value: grey }, pS: { value: new THREE.Vector3(9, 1, 1) }, pK: { value: new THREE.Vector4() }, pM: { value: new THREE.Vector2(len / rep, wid) }, on: { value: 1 } };
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, U, { stainT: kindA ? stains.floor : stains.wall, prints: stains.prints }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>', '#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
      // the floor tells the reflections how wet it is through the alpha channel
      if (kindA) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a=roughnessFactor;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vW;uniform sampler2D stainT;uniform vec2 prints;vec4 stain;uniform sampler2D pA,pB;uniform vec3 pS;uniform vec4 pK;uniform vec2 pM;uniform float on;vec3 stoneC;float stoneL;
// two copies, one turned and shifted, swapped over by a slow wave so the tile never shows
#ifdef STONE_FINE
vec3 stoneAt(sampler2D t,vec2 q,float k){return mix(texture2D(t,q).rgb,texture2D(t,q*vec2(-1.,1.)+vec2(.37,.61)).rgb,k);}
#else
vec3 stoneAt(sampler2D t,vec2 q,float k){return texture2D(t,q).rgb;}
#endif
float stoneW(vec2 p){return smoothstep(-.25,.25,sin(p.x*1.31+sin(p.y*1.7)*1.2)+sin(p.y*1.13+p.x*.57));}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
vec2 sp=vMapUv*pM;float sw=stoneW(sp),hi=step(pS.x,fract(vMapUv.y));
stoneC=hi>.5?stoneAt(pB,sp/pS.z,sw):stoneAt(pA,sp/pS.y,sw);stoneL=dot(stoneC,vec3(.33));
diffuseColor.rgb*=pow(max(stoneC*1.992,vec3(.02)),vec3(2.1*(hi>.5?pK.y:pK.x)));
// blood and footprints, painted by wreck.js: they follow every bump because they are part of the wall
stain=texture2D(stainT,vec2((-vW.z-.16)/15.5,${kindA ? '(vW.x+1.35)/2.7' : 'clamp(vW.y/2.62,.002,.998)*.5+(vW.x>0.?.5:0.)'}));stain.r=smoothstep(.04,.55,stain.r+(stoneL-.5)*.35*step(.03,stain.r));
diffuseColor.rgb*=1.-stain.g*prints.x;diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.21,.008,.006),vec3(.062,.002,.002),stain.r),min(1.,stain.r*1.5));`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*(1.+(.5-stoneL)*.9),.03,1.);roughnessFactor=mix(mix(roughnessFactor,prints.y,stain.g*.8),.34,min(1.,stain.r*1.3));')
        .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n#ifdef USE_ENVMAP\nradiance*=1.-.88*min(1.,stain.r*1.4);\n#endif') // blood mirrors the hall, not the sky
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nvec3 flatN=normal;')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{float a=hi>.5?pK.w:pK.z;if(a*on>0.){vec2 dx=dFdx(sp),dy=dFdy(sp);float s=hi>.5?pS.z:pS.y,fade=1./(1.+dot(dx,dx)*6e4+dot(dy,dy)*2e4);
float hx=dot((hi>.5?stoneAt(pB,(sp+dx)/s,sw):stoneAt(pA,(sp+dx)/s,sw)),vec3(.33))-stoneL,hy=dot((hi>.5?stoneAt(pB,(sp+dy)/s,sw):stoneAt(pA,(sp+dy)/s,sw)),vec3(.33))-stoneL;
vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),R1=cross(sy,normal),R2=cross(normal,sx);float det=dot(sx,R1)*faceDirection;vec3 gr=sign(det)*(hx*R1+hy*R2)*a*fade;normal=normalize(abs(det)*normal-gr);}normal=normalize(mix(normal,flatN,min(.86,stain.r*1.5)));}`);
    };
    m.customProgramCacheKey = () => 'stone' + (kindA ? 1 : 0);
    m.defines.STONE_FINE = 1; m.userData.relief = v => { U.on.value = v; if (v) m.defines.STONE_FINE = 1; else delete m.defines.STONE_FINE; m.needsUpdate = true; };
    return (theme, kind) => { const [a, b, split, sa, sb, ka, kb, ra, rb] = LAY[theme][kind]; const set = () => { U.pA.value = T[a] ? T[a].value : grey; U.pB.value = T[b] ? T[b].value : grey; }; U.pS.value.set(split, sa, sb); U.pK.value.set(ka, kb, ra * 0.002, rb * 0.002); U.on.value = G.relief === false ? 0 : 1; set(); m.userData.lay = set; G.whenStone(() => m.userData.lay()); };
  };
})();
