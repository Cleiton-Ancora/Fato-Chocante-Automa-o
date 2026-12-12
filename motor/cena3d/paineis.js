// MODO PAINEIS: navegacao 3D de camera ENTRE CENAS quaisquer (usado pelo Fato Chocante). Sem cabine, sem estadio, sem personagem.
// Cada cena (um quadro de video) e um PAINEL 16:9 (ou 9:16) flutuando num espaco neutro e escuro, com piso reflexivo, feixes de luz, poeira/bokeh
// e paineis-fantasma ao redor para dar profundidade. A camera (drone) sai do painel A (que enche o quadro), recua, cruza o espaco em arco com
// paralaxe e DOF, e MERGULHA no painel B ate ele encher o quadro. Nos extremos o quadro e IDENTICO as cenas A e B (MeshBasic, sem tom).
import * as THREE from 'three';

export const PAINEL_H = 4.0;
export function layoutB(dir) { return { c: [dir * 13, 0.8, -9], yaw: -dir * 0.55 }; }

function halo(cor) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.3, cor); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const rnd = (() => { let s = 31337; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; })();

export function criarPaineis(scene, opts) {
  const aspecto = opts.w / opts.h, PH = PAINEL_H, PW = PH * aspecto, dir = opts.dir || 1, lb = layoutB(dir);
  // ceu / fundo
  const bgc = document.createElement('canvas'); bgc.width = 32; bgc.height = 512; const bg = bgc.getContext('2d'); const gr = bg.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#05081c'); gr.addColorStop(.55, '#101a44'); gr.addColorStop(1, '#232a66'); bg.fillStyle = gr; bg.fillRect(0, 0, 32, 512);
  const bgt = new THREE.CanvasTexture(bgc); bgt.colorSpace = THREE.SRGBColorSpace;
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(300, 24, 16), new THREE.MeshBasicMaterial({ map: bgt, side: THREE.BackSide, fog: false })));
  scene.fog = new THREE.FogExp2(0x141c4a, 0.012);
  // piso reflexivo (circulo com degrade + grade fina)
  const fc = document.createElement('canvas'); fc.width = fc.height = 1024; const fg = fc.getContext('2d'); const rg = fg.createRadialGradient(512, 512, 40, 512, 512, 512);
  rg.addColorStop(0, 'rgba(60,80,170,.55)'); rg.addColorStop(.5, 'rgba(25,34,90,.55)'); rg.addColorStop(1, 'rgba(8,10,30,0)'); fg.fillStyle = rg; fg.fillRect(0, 0, 1024, 1024);
  fg.strokeStyle = 'rgba(140,170,255,.14)'; fg.lineWidth = 2; for (let i = 0; i <= 32; i++) { fg.beginPath(); fg.moveTo(i * 32, 0); fg.lineTo(i * 32, 1024); fg.stroke(); fg.beginPath(); fg.moveTo(0, i * 32); fg.lineTo(1024, i * 32); fg.stroke(); }
  const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace;
  const piso = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshBasicMaterial({ map: ft, transparent: true, depthWrite: false })); piso.rotation.x = -Math.PI / 2; piso.position.y = -PH * .62; scene.add(piso);
  // paineis (A em 0, B no layout) + reflexo + fantasmas
  const dummy = new THREE.Texture();
  const mk = (opac = 1, tone = 1) => new THREE.MeshBasicMaterial({ map: dummy, toneMapped: false, fog: false, transparent: opac < 1, opacity: opac, color: new THREE.Color(tone, tone, tone) });
  const moldura = new THREE.MeshBasicMaterial({ color: 0x0b0e1c, fog: false });
  function painel(mat, c, yaw, refl = true) {
    const g = new THREE.Group(); g.position.set(...c); g.rotation.y = yaw; scene.add(g);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), mat); g.add(m);
    const f = new THREE.Mesh(new THREE.BoxGeometry(PW + .22, PH + .22, .1), moldura); f.position.z = -.07; g.add(f);
    const brilho = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo('rgba(120,150,255,.45)'), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); brilho.scale.set(PW * 1.9, PH * 1.9, 1); brilho.position.z = -.3; g.add(brilho);
    if (refl) { const rm = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), mat.clone()); rm.material.transparent = true; rm.material.opacity = .16; rm.scale.y = -1; rm.position.y = 2 * (-PH * .62) - 2 * c[1]; g.add(rm); }
    return m;
  }
  const matA = mk(), matB = mk();
  painel(matA, [0, 0, 0], 0); painel(matB, lb.c, lb.yaw);
  // fantasmas: mesmas imagens escurecidas, em profundidades variadas, para paralaxe
  const ghosts = [];
  const gp = [[-dir * 9, 0.4, -16, .35], [dir * 5, 1.6, -22, -.3], [-dir * 3, -0.2, -34, .15], [dir * 22, 1.0, -24, -.6], [-dir * 17, 0.6, -8, .8]];
  gp.forEach(([x, y, z, yaw], i) => { const m = mk(.55, .3); painel(m, [x, y, z], yaw, false); ghosts.push([m, i % 2]); });
  // feixes de luz
  for (const [x, z] of [[-6, -4], [dir * 8, -12], [-dir * 14, -20], [dir * 22, -6]]) {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(4.5, 34, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0x8fa8ff, transparent: true, opacity: .05, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false }));
    cone.position.set(x, 14, z); cone.rotation.x = Math.PI; scene.add(cone);
  }
  // poeira / bokeh (a camera passa por entre eles: paralaxe)
  const N = 700, pos = new Float32Array(N * 3), tam = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos[i * 3] = (rnd() - .5) * 60 + dir * 6; pos[i * 3 + 1] = rnd() * 16 - 3; pos[i * 3 + 2] = rnd() * 50 - 36; tam[i] = 4 + rnd() * 14; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: halo('rgba(170,195,255,.6)'), size: .32, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true, fog: false }));
  scene.add(pts);
  const base = pos.slice();
  const url = { A: null, B: null };
  async function tex(u) { const t = await new Promise((ok, err) => new THREE.TextureLoader().load(u, ok, undefined, err)); t.colorSpace = THREE.SRGBColorSpace; return t; }
  return {
    async atualizar(f, t) {
      if (f.pcImg && f.pcImg !== url.A) { url.A = f.pcImg; const tt = await tex(url.A); matA.map = tt; matA.needsUpdate = true; for (const [m, k] of ghosts) if (k === 0) { m.map = tt; m.needsUpdate = true; } }
      if (f.telaoImg && f.telaoImg !== url.B) { url.B = f.telaoImg; const tt = await tex(url.B); matB.map = tt; matB.needsUpdate = true; for (const [m, k] of ghosts) if (k === 1) { m.map = tt; m.needsUpdate = true; } }
      const p = geo.attributes.position.array; for (let i = 0; i < N; i++) { p[i * 3 + 1] = base[i * 3 + 1] + Math.sin(t * .6 + i) * .25; p[i * 3] = base[i * 3] + Math.cos(t * .4 + i * 1.3) * .2; }
      geo.attributes.position.needsUpdate = true;
    },
  };
}
