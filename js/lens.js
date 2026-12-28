// Everything between the 3D scene and the screen: ambient occlusion, reflections in wet
// floors, smoke, anti-aliasing over time, depth of field, soft glow, exposure and grading.
(function () {
  const G = window.G;
  // One row per quality level, low to cinematic. "size" caps the longer side of the picture.
  G.LEVELS = [
    { name: 'low', size: 640, density: 0.25, shadow: 0, msaa: 0, ao: 0, ssr: 0, taa: 0, dof: 0, glow: 4, smoke: [9, 0, 0.3], motes: 140, head: 0 },
    { name: 'medium', size: 960, density: 0.6, shadow: 512, msaa: 2, ao: 7, ssr: 0, taa: 0, dof: 0, glow: 5, smoke: [16, 1, 0.4], motes: 280, head: 1 },
    { name: 'high', size: 1440, density: 1, shadow: 1024, msaa: 4, ao: 10, ssr: 18, taa: 0, dof: 0, glow: 6, smoke: [28, 1, 0.5], motes: 420, head: 2 },
    { name: 'ultra', size: 1920, density: 1, shadow: 1536, msaa: 4, ao: 14, ssr: 28, taa: 1, dof: 0, glow: 6, smoke: [36, 1, 0.5], motes: 420, head: 2 },
    { name: 'cinematic', size: 2560, density: 1, shadow: 2048, msaa: 4, ao: 18, ssr: 40, taa: 1, dof: 20, glow: 7, smoke: [44, 1, 0.6], motes: 420, head: 2 },
  ];
  const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const DEPTH = 'float D(vec2 p){float z=texture2D(depth,p).x;return 2./(40.-z*39.95);}';
  const IGN = 'float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}';

  G.Lens = function (W) {
    const { gl, scene, cam } = W, V2 = () => new THREE.Vector2(), M4 = () => new THREE.Matrix4(), L = this;
    const half = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }, target = o => new THREE.WebGLRenderTarget(4, 4, Object.assign({}, half, o));
    let rt = null; const smokeRT = target(), gRT = target(), mixRT = target(), lensRT = target(), hist = [target(), target()], eye = [target(), target()], glow = Array.from({ length: 7 }, () => target()); let cur = 0, e = 0, level = G.LEVELS[2], fresh = 1, frame = 0;
    const pass = (uniforms, fragmentShader, defines) => new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms, vertexShader: VS, fragmentShader, defines: defines || {} });
    const tan = { value: V2() }, px = { value: V2() }, up = { value: new THREE.Vector3() }, inv = { value: M4() }, vp = { value: M4() }, old = { value: M4() }, time = { value: 0 }, rnd = { value: 0 }, depth = { value: null }, tex = { value: null };

    // Corners and creases gather shadow; wet floor mirrors what stands on it.
    const gather = pass({ depth, tex, tan, up, inv, t: time, rnd, wave: { value: 0 } }, `varying vec2 u;uniform sampler2D depth,tex;uniform vec2 tan;uniform vec3 up;uniform mat4 inv;uniform float t,rnd,wave;${DEPTH}${IGN}
      vec3 P(vec2 p){float d=D(p);return vec3((p*2.-1.)*tan*d,-d);}
      vec2 S(vec3 p){return p.xy/(-p.z*tan)*.5+.5;}
      void main(){vec3 p=P(u);float d=-p.z;gl_FragColor=vec4(0.,0.,0.,1.);if(d>18.)return;
        vec2 e=1./vec2(textureSize(depth,0));vec3 r=P(u+vec2(e.x,0.))-p,l=p-P(u-vec2(e.x,0.)),a=P(u+vec2(0.,e.y))-p,b=p-P(u-vec2(0.,e.y));
        vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(a.z)<abs(b.z)?a:b));float j=ign(gl_FragCoord.xy+rnd*5.588),s=0.;
        for(int i=0;i<AO;i++){float k=(float(i)+j)/float(AO),R=.02+.5*k*k,an=float(i)*2.4+j*6.283;vec2 q=u+vec2(cos(an),sin(an))*R/(tan*d*2.);vec3 v=P(q)-p;float m=length(v)+1e-4;s+=max(0.,dot(v,n)/m-.12-.004*d)*smoothstep(R*1.6+.05,R*.3,m)*(1.-k*.35);}
        float ao=clamp(1.-1.9*s/float(AO),0.,1.);vec3 col=vec3(0.);
        #if SSR>0
        float ro=texture2D(tex,u).a;if(ro<.6){vec4 w=inv*vec4(u*2.-1.,texture2D(depth,u).x*2.-1.,1.);w/=w.w;
          vec2 rp=vec2(sin(w.x*9.+w.z*4.+t*1.3)+sin(w.z*13.-t*1.7+w.x*3.),cos(w.z*7.-t*1.1)+sin(w.x*11.+t))*.008*wave;vec3 N=normalize(up+vec3(rp.x,0.,rp.y)+(j-.5)*ro*.07),v=p/d,R=reflect(v,N);
          float st=.05,far=0.,hit=0.;vec2 h=vec2(0.);for(int i=0;i<SSR;i++){float g=far+st*(.6+.4*j);vec3 q=p+R*g;if(q.z>-.06)break;h=S(q);if(h.x<0.||h.x>1.||h.y<0.||h.y>1.)break;float z=D(h);if(-q.z>z+.015&&-q.z<z+.25+st){float A=far,B=g;for(int k=0;k<4;k++){float m=(A+B)*.5;vec3 y=p+R*m;h=S(y);if(-y.z>D(h)+.01)B=m;else A=m;}hit=1.;break;}far=g;st*=1.19;}
          if(hit>0.){vec2 ed=smoothstep(vec2(0.),vec2(.07),h)*smoothstep(vec2(1.),vec2(.93),h);float f=.03+.97*pow(1.-max(0.,dot(-v,N)),5.);col=min(texture2D(tex,h).rgb,6.)*f*(1.-smoothstep(.1,.58,ro))*ed.x*ed.y*(2.6+2.4*wave);}}
        #endif
        gl_FragColor=vec4(col,ao);}`, { AO: 10, SSR: 18 });

    // Lay shade, reflections and smoke over the scene; they are drawn smaller, so keep them from leaking across edges
    const mix = pass({ tex, smoke: { value: smokeRT.texture }, g: { value: gRT.texture }, depth, px, pg: { value: V2() } }, `varying vec2 u;uniform sampler2D tex,smoke,depth,g;uniform vec2 px,pg;${DEPTH}
      void main(){float d=D(u),W=0.,Q=0.;vec4 s=vec4(0.),a=vec4(0.);for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.),p=u+o*px;float w=exp(-dot(o,o)*.45)/(.02+abs(D(p)-d)/d);s+=texture2D(smoke,p)*w;W+=w;
        #ifdef GATHER
        p=u+o*pg;w=exp(-dot(o,o)*.3)/(.01+abs(D(p)-d)/d);a+=texture2D(g,p)*w;Q+=w;
        #endif
        }s/=W;vec3 c=texture2D(tex,u).rgb;
        #ifdef GATHER
        a/=Q;float l=dot(c,vec3(.3,.59,.11));c=c*mix(a.a*vec3(1.,.98,.96)+(1.-a.a)*c*.25,vec3(1.),smoothstep(.7,2.,l))+a.rgb;
        #endif
        gl_FragColor=vec4(c*s.a+s.rgb,1.);}`);

    const MOVE = 'vec2 moved(vec2 p){vec4 w=inv*vec4(p*2.-1.,texture2D(depth,p).x*2.-1.,1.);vec4 a=vp*w,b=old*w;return (b.xy/b.w-a.xy/a.w)*.5;}';
    // Average each pixel with where it was a frame ago
    const taa = pass({ now: { value: mixRT.texture }, was: { value: null }, depth, inv, vp, old, k: { value: 0.88 } }, `varying vec2 u;uniform sampler2D now,was,depth;uniform mat4 inv,vp,old;uniform float k;${MOVE}
      vec3 T(vec3 c){return c/(1.+max(c.r,max(c.g,c.b)));}vec3 I(vec3 c){return c/max(1e-3,1.-max(c.r,max(c.g,c.b)));}
      void main(){vec2 e=1./vec2(textureSize(now,0));vec3 c=T(texture2D(now,u).rgb),m=c,q=c*c;for(int i=0;i<9;i++){if(i==4)continue;vec3 s=T(texture2D(now,u+e*vec2(float(i%3)-1.,float(i/3)-1.)).rgb);m+=s;q+=s*s;}m/=9.;vec3 d=sqrt(max(vec3(0.),q/9.-m*m))*1.15;
        vec2 h=u+moved(u);vec3 o=clamp(T(texture2D(was,h).rgb),m-d,m+d);float w=any(lessThan(h,vec2(0.)))||any(greaterThan(h,vec2(1.)))?0.:k;gl_FragColor=vec4(I(mix(c,o,w)),1.);}`);

    // A real lens: one distance is sharp, and a moving camera smears
    const dof = pass({ tex: { value: null }, depth, inv, vp, old, focus: { value: 4 }, asp: { value: 1 }, blur: { value: 1 } }, `varying vec2 u;uniform sampler2D tex,depth;uniform mat4 inv,vp,old;uniform float focus,asp,blur;${DEPTH}${IGN}${MOVE}
      float coc(float d){float c=(1./focus-1./d)*.017;return min(c>0.?c:-c*.16,.011);}
      void main(){float d=D(u),c=coc(d),j=ign(gl_FragCoord.xy);vec2 v=moved(u)*blur;float vl=length(v);v*=min(1.,.03/max(vl,1e-5));vec3 s=texture2D(tex,u).rgb;float W=1.;for(int i=0;i<TAPS;i++){float k=(float(i)+j)/float(TAPS),a=float(i)*2.4+j*6.283,r=sqrt(k)*.011;vec2 o=vec2(cos(a),sin(a))*vec2(1./asp,1.)*r,p=u+o*step(r,max(c,.0008))+v*(k-.5);float q=D(p),w=q>d-.12?1.:smoothstep(r*.6,r,coc(q));s+=min(texture2D(tex,p).rgb,12.)*w;W+=w;}gl_FragColor=vec4(s/W,1.);}`, { TAPS: 20 });

    // Glow: only what is brighter than paper, spread wider and wider, then gathered back
    const down = pass({ tex: { value: null }, first: { value: 0 } }, `varying vec2 u;uniform sampler2D tex;uniform float first;vec3 g(vec2 o){vec3 c=texture2D(tex,u+o).rgb;if(first>.5){float l=max(c.r,max(c.g,c.b));c*=max(0.,l-.8)/max(l,1e-3);c/=1.+max(c.r,max(c.g,c.b))*.12;}return c;}
      void main(){vec2 e=1./vec2(textureSize(tex,0));vec3 c=g(vec2(0.))*.125;for(int i=0;i<4;i++){vec2 s=vec2(i<2?-1.:1.,i%2==0?-1.:1.);c+=g(s*e)*.125+g(s*e*2.)*.03125;}c+=(g(vec2(2.,0.)*e)+g(vec2(-2.,0.)*e)+g(vec2(0.,2.)*e)+g(vec2(0.,-2.)*e))*.0625;gl_FragColor=vec4(c,1.);}`);
    const rise = pass({ tex: { value: null }, k: { value: 1 } }, `varying vec2 u;uniform sampler2D tex;uniform float k;void main(){vec2 e=1./vec2(textureSize(tex,0));vec3 c=vec3(0.);for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.);c+=texture2D(tex,u+o*e).rgb*(2.-abs(o.x))*(2.-abs(o.y));}gl_FragColor=vec4(c/16.*k,1.);}`); rise.blending = THREE.CustomBlending; rise.blendSrc = rise.blendDst = THREE.OneFactor; rise.transparent = true;
    // The eye takes a moment to get used to the dark
    const adapt = pass({ tex: { value: null }, was: { value: null }, k: { value: 1 } }, `varying vec2 u;uniform sampler2D tex,was;uniform float k;void main(){float s=0.;for(int i=0;i<48;i++){vec2 p=vec2(.24+.52*fract(float(i)*.618+.1),.1+.8*(float(i)+.5)/48.);s+=log(max(dot(texture2D(tex,p).rgb,vec3(.3,.59,.11)),.0015));}float v=exp(s/48.);float o=texture2D(was,vec2(.5)).r;gl_FragColor=vec4(mix(o,v,k),0.,0.,1.);}`);

    const post = L.post = pass({ tex: { value: null }, glow: { value: glow[0].texture }, eyeT: { value: null }, res: { value: V2() }, t: time, red: { value: 0 }, fade: { value: 0 }, white: { value: 0 }, grain: { value: 1 }, warp: { value: 0 }, bloom: { value: 1 }, cool: { value: new THREE.Vector3(0.93, 1, 1.09) }, warm: { value: new THREE.Vector3(1.05, 1, 0.94) } }, `varying vec2 u;uniform sampler2D tex,glow,eyeT;uniform vec2 res;uniform float t,red,fade,white,grain,warp,bloom;uniform vec3 cool,warm;
      float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      vec3 aces(vec3 c){return clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);}
      vec3 F(vec2 p){vec2 e=1./res;
        #ifdef FXAA
        vec3 w=vec3(.3,.59,.11);vec3 m=texture2D(tex,p).rgb;float M=dot(min(m,2.),w),a=dot(min(texture2D(tex,p+vec2(-e.x,-e.y)).rgb,2.),w),b=dot(min(texture2D(tex,p+vec2(e.x,-e.y)).rgb,2.),w),c=dot(min(texture2D(tex,p+vec2(-e.x,e.y)).rgb,2.),w),d=dot(min(texture2D(tex,p+e).rgb,2.),w),lo=min(M,min(min(a,b),min(c,d))),hi=max(M,max(max(a,b),max(c,d)));
        if(hi-lo<max(.02,hi*.14))return m;vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d));g=clamp(g/(min(abs(g.x),abs(g.y))+max((a+b+c+d)*.03125,.008)),-6.,6.)*e;vec3 A=.5*(texture2D(tex,p+g*(-1./6.)).rgb+texture2D(tex,p+g/6.).rgb),B=A*.5+.25*(texture2D(tex,p-g*.5).rgb+texture2D(tex,p+g*.5).rgb);float l=dot(min(B,2.),w);return l<lo||l>hi?A:B;
        #else
        return texture2D(tex,p).rgb;
        #endif
        }
      void main(){vec2 p=u;p.x+=warp*.02*sin(p.y*38.+t*40.);vec2 d=p-.5;float r=dot(d,d),ca=r*.0022+warp*.012;vec3 c=F(p);if(ca*res.x>.45){c.r=texture2D(tex,p+d*ca).r;c.b=texture2D(tex,p-d*ca).b;}
        c+=texture2D(glow,p).rgb*bloom;float ev=clamp(pow(.043/max(texture2D(eyeT,vec2(.5)).r,.002),.3),.82,1.4);c*=1.25*ev;
        float l=dot(c,vec3(.3,.59,.11));c*=mix(cool,warm,smoothstep(.02,.7,l));c=pow(aces(c),vec3(1./2.2));
        l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.9);c=mix(c,vec3(l*1.5,l*.12,l*.08),red);c*=1.-smoothstep(.12,.62,r)*.8;
        float n=h(u*res+fract(t*7.13)*917.)+h(u*res+fract(t*3.7)*411.+7.)-1.;c+=n*(.008+.03*(1.-l)*l*4.)*grain;c+=n/255.;
        c=mix(c,vec3(0.),fade);c=mix(c,vec3(1.,.97,.9),white);gl_FragColor=vec4(c,1.);}`, { FXAA: 1 });

    const qs = new THREE.Scene(), qc = new THREE.Camera(), qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post); qm.frustumCulled = false; qs.add(qm);
    const run = (m, to) => { qm.material = m; gl.setRenderTarget(to); gl.render(qs, qc); }, P = M4(), PI2 = M4(), halton = (i, b) => { let f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i = i / b | 0; } return r; };
    const def = (m, k, v) => { if (m.defines[k] === v) return; if (v == null) delete m.defines[k]; else m.defines[k] = v; m.needsUpdate = true; };

    L.quality = q => {
      level = q; fresh = 1; if (rt) { rt.depthTexture.dispose(); rt.dispose(); } rt = target({ samples: q.msaa, depthBuffer: true }); rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); tex.value = rt.texture; depth.value = rt.depthTexture;
      if (q.ao) { def(gather, 'AO', q.ao); def(gather, 'SSR', q.ssr); } def(mix, 'GATHER', q.ao ? 1 : null); if (q.dof) def(dof, 'TAPS', q.dof); def(post, 'FXAA', q.taa ? null : 1);
      if (!q.taa) hist.forEach(h => h.setSize(4, 4)); if (!q.dof) lensRT.setSize(4, 4);
    };
    let plain = 0; const cc = new THREE.Color();
    L.resize = (w, h) => {
      fresh = 1; plain = 0; rt.setSize(w, h); mixRT.setSize(w, h); if (level.taa) hist.forEach(x => x.setSize(w, h)); if (level.dof) lensRT.setSize(w, h);
      const s = level.smoke[2], sw = Math.max(2, Math.round(w * s)), sh = Math.max(2, Math.round(h * s)); smokeRT.setSize(sw, sh); px.value.set(1 / sw, 1 / sh); const gw = Math.max(2, Math.round(w / 2)), gh = Math.max(2, Math.round(h / 2)); gRT.setSize(gw, gh); mix.uniforms.pg.value.set(1 / gw, 1 / gh);
      glow.forEach((g, i) => g.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); post.uniforms.res.value.set(w, h); eye.forEach(x => x.setSize(1, 1));
    };
    L.render = (t, still) => {
      time.value = t % 100; frame++; P.copy(cam.projectionMatrix); PI2.copy(cam.projectionMatrixInverse); vp.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse.copy(cam.matrixWorld).invert()); if (fresh) old.value.copy(vp.value);
      const w = mixRT.width, h = mixRT.height; tan.value.set(PI2.elements[0], PI2.elements[5]);
      if (level.taa) { const i = frame % 8 + 1; cam.projectionMatrix.elements[8] += (halton(i, 2) - 0.5) * 2 / w; cam.projectionMatrix.elements[9] += (halton(i, 3) - 0.5) * 2 / h; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
      gl.setRenderTarget(rt); gl.render(scene, cam); inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); W.air.prepare(cam, rt.depthTexture);
      if (level.ao && W.lite) { if (!plain) { plain = 1; gl.getClearColor(cc); const ca = gl.getClearAlpha(); gl.setClearColor(0, 1); gl.setRenderTarget(gRT); gl.clear(); gl.setClearColor(cc, ca); } } // under load the corners go without their soft shade
      else if (level.ao) { plain = 0; up.value.set(0, 1, 0).transformDirection(cam.matrixWorldInverse); rnd.value = level.taa ? frame % 8 : 0; gather.uniforms.wave.value = W.theme === 'flooded' ? 1 : 0; run(gather, gRT); }
      run(W.air.mat, smokeRT); run(mix, mixRT); let out = mixRT;
      if (level.taa) { taa.uniforms.was.value = hist[cur].texture; taa.uniforms.k.value = fresh ? 0 : 0.88; cur ^= 1; run(taa, hist[cur]); out = hist[cur]; }
      const near = W.focus || 5; dof.uniforms.focus.value += (near - dof.uniforms.focus.value) * (fresh ? 1 : 0.14);
      if (level.dof) { dof.uniforms.tex.value = out.texture; dof.uniforms.asp.value = w / h; dof.uniforms.blur.value = W.reduce ? 0 : 0.6; run(dof, lensRT); out = lensRT; }
      let from = out; for (let i = 0; i < level.glow; i++) { down.uniforms.tex.value = from.texture; down.uniforms.first.value = i ? 0 : 1; run(down, glow[i]); from = glow[i]; }
      gl.autoClear = false; for (let i = level.glow - 1; i > 0; i--) { rise.uniforms.tex.value = glow[i].texture; rise.uniforms.k.value = 0.92; run(rise, glow[i - 1]); } gl.autoClear = true;
      adapt.uniforms.tex.value = out.texture; adapt.uniforms.was.value = eye[e].texture; adapt.uniforms.k.value = fresh ? 1 : 0.035; e ^= 1; run(adapt, eye[e]);
      post.uniforms.tex.value = out.texture; post.uniforms.eyeT.value = eye[e].texture; post.uniforms.bloom.value = 0.19; run(post, null);
      cam.projectionMatrix.copy(P); cam.projectionMatrixInverse.copy(PI2); old.value.copy(vp.value); fresh = 0;
    };
    L.debug = n => { post.uniforms.tex.value = n; const g = post.uniforms.glow.value; run(post, null); }; L.parts = { gRT, smokeRT, glow }; L.cut = () => { fresh = 1; }; L.quality(level);
  };
})();
