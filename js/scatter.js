// Thousands of small things on the floor, drawn by the GPU in a few calls.
(function () {
  const G = window.G, PI = Math.PI, HW = 1.35, HALL = 15.5;
  const flat = (o) => G.mat('#ffffff', Object.assign({ side: THREE.DoubleSide, envMapIntensity: 0.2 }, o));
  const chip = (seed, sy) => { const r = G.rng(seed), g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position, m = {}; for (let i = 0; i < p.count; i++) { const k = p.getX(i).toFixed(2) + p.getY(i).toFixed(2) + p.getZ(i).toFixed(2), s = m[k] || (m[k] = 0.55 + r() * 0.7); p.setXYZ(i, p.getX(i) * s, p.getY(i) * s * (sy || 0.5), p.getZ(i) * s); } g.computeVertexNormals(); return g; };
  const sheet = (w, h, curl) => { const g = new THREE.PlaneGeometry(w, h, 3, 3); g.rotateX(-PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / w, z = p.getZ(i) / h; p.setY(i, curl * (x * x + Math.abs(z) * x * 0.7 + 0.05)); } g.computeVertexNormals(); return g; };
  const tuft = () => { const g = new THREE.ConeGeometry(1, 1, 3, 1, true); g.translate(0, 0.5, 0); return g; };
  const leaf = () => { const s = new THREE.Shape(); s.moveTo(0, -0.5); s.quadraticCurveTo(0.42, -0.1, 0, 0.55); s.quadraticCurveTo(-0.42, -0.1, 0, -0.5); const g = new THREE.ShapeGeometry(s, 5); g.rotateX(-PI / 2); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.abs(p.getX(i)) * 0.5 + p.getZ(i) * p.getZ(i) * 0.3); g.computeVertexNormals(); return g; };

  // kind: n, geometry, size [min,max], colours, where. sway = how much air moves it
  const KINDS = {
    hotel: [
      { n: 14000, geo: tuft, size: [0.006, 0.011], tall: 1.5, carpet: 1, where: 'near', sway: 0.15 },
      { n: 900, geo: () => chip(1, 0.35), size: [0.004, 0.013], col: ['#b8a878', '#8e8258', '#d8ccaa'], where: 'edge' },
      { n: 260, geo: () => sheet(1, 1.6, 0.6), size: [0.02, 0.06], col: ['#8b8255', '#736c48'], where: 'edge', sway: 0.5 }],
    office: [
      { n: 240, geo: () => sheet(1, 1.41, 0.12), size: [0.1, 0.21], col: ['#d5d3c8', '#c2c0b6', '#e2dfd2'], where: 'any', sway: 1 },
      { n: 5200, geo: () => sheet(1, 6, 0.8), size: [0.004, 0.011], col: ['#d5d3c8', '#a9a89f', '#9fb0bd'], where: 'edge', sway: 1 },
      { n: 700, geo: () => new THREE.TorusGeometry(1, 0.13, 4, 10, 5), size: [0.006, 0.01], col: ['#9aa3a8', '#b8622a', '#3a6a9a'], where: 'any', lie: 1 },
      { n: 1500, geo: () => chip(2, 0.3), size: [0.004, 0.012], col: ['#9b9a92', '#6f7277'], where: 'edge' }],
    ward: [
      { n: 3600, geo: () => chip(3, 0.28), size: [0.006, 0.026], col: ['#8ba08f', '#5b7665', '#c3c9bb', '#d5d8cc'], where: 'edge' },
      { n: 1300, geo: () => new THREE.CapsuleGeometry(0.42, 0.9, 3, 8), size: [0.005, 0.0085], col: ['#d8d4c4', '#a83a30', '#c9a23a', '#4d7f94'], where: 'any', lie: 1 },
      { n: 300, geo: () => sheet(1, 5, 0.7), size: [0.02, 0.05], col: ['#cfcbbb', '#8f2a22', '#b9b39f'], where: 'any', sway: 0.8 }],
    flooded: [
      { n: 5200, geo: () => chip(4, 0.6), size: [0.006, 0.036], col: ['#4a504c', '#6b716c', '#33403a', '#5b4a38'], where: 'edge' },
      { n: 5000, geo: tuft, size: [0.004, 0.008], tall: 9, col: ['#25402d', '#34553a', '#1d3026'], where: 'wall', sway: 0.7 }],
    burnt: [
      { n: 8000, geo: () => chip(5, 0.6), size: [0.005, 0.03], col: ['#0e0c0b', '#1c1714', '#2c2420', '#443a31'], where: 'any' },
      { n: 3200, geo: () => sheet(1, 1.3, 0.8), size: [0.006, 0.02], col: ['#6b645c', '#8a8279', '#3b3530'], where: 'any', sway: 1 },
      { n: 900, geo: () => chip(6, 0.7), size: [0.003, 0.008], ember: 1, where: 'any' }],
    lobby: [{ n: 2600, geo: leaf, size: [0.03, 0.07], col: ['#c8792a', '#a8481f', '#d9a441', '#8a5a26'], where: 'edge', sway: 1 }],
  };

  G.scatter = function (W, name, surf, floorCanvas) {
    const g = new THREE.Group(), r = G.rng(name.length * 91 + 7), o = new THREE.Object3D(), col = new THREE.Color(), px = G.canvas(512, 512, c => c.drawImage(floorCanvas, 0, 0, 512, 512)).getContext('2d').getImageData(0, 0, 512, 512).data; let total = 0; g.userData.parts = [];
    KINDS[name].forEach(k => {
      const m = k.ember ? W.emberM : flat(k.lie ? { roughness: 0.25, envMapIntensity: 0.9 } : {}), im = new THREE.InstancedMesh(k.geo(), m, k.n); if (k.sway) W.air.loose(m, k.sway); im.frustumCulled = false; im.receiveShadow = !k.ember;
      for (let i = 0; i < k.n; i++) {
        let x = (r() * 2 - 1) * 1.3, z = Math.pow(r(), k.where === 'near' ? 1.9 : 1.4) * (HALL - 0.4);
        if (k.where === 'edge') x = Math.sign(x) * (1.3 - Math.pow(r(), 2.2) * 1.2); if (k.where === 'wall') x = Math.sign(x) * (1.33 - Math.pow(r(), 4) * 0.3);
        const u = (z / HALL * 6) % 1, v = 0.5 - x / (2 * HW), cx = u * 511 | 0, cy = (1 - v) * 511 | 0, h = surf.scale * (surf.h[cy * 512 + cx] - surf.mean), s = k.size[0] + (k.size[1] - k.size[0]) * Math.pow(r(), 2);
        o.position.set(x, h + (k.tall ? -0.002 : s * 0.22 + 0.002), -0.2 - z); o.rotation.set(k.tall ? (r() - 0.5) * 0.7 : (r() - 0.5) * 0.35, r() * 6.3, (k.tall ? 0.7 : 0.35) * (r() - 0.5)); if (k.lie) o.rotation.x = PI / 2 + (r() - 0.5) * 0.2; o.scale.set(s, k.tall ? s * k.tall * (0.7 + r() * 0.6) : s, s); o.updateMatrix(); im.setMatrixAt(i, o.matrix);
        if (k.carpet) { const q = (cy * 512 + cx) * 4; col.setRGB(px[q] / 255, px[q + 1] / 255, px[q + 2] / 255, THREE.SRGBColorSpace).multiplyScalar(0.9 + r() * 0.6); } else if (k.col) col.set(k.col[r() * k.col.length | 0]).multiplyScalar(0.7 + r() * 0.5); else col.set('#fff'); im.setColorAt(i, col);
      }
      im.userData = { full: k.n, sway: k.sway || 0 }; total += k.n; g.add(im); g.userData.parts.push(im);
    });
    g.userData.total = total; return g;
  };
})();
