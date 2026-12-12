// Estadio noturno 3D visto da cabine do Lance: gramado com listras e ruido, linhas oficiais, placas de LED, 4 arquibancadas em degraus com
// torcida animada em INSTANCIAS (ola), cobertura com trelicas e luminarias, 4 torres de refletores com brilho e feixes, 22 jogadores
// com perna/braco animados, arbitro, bola, placar de LED, horizonte da cidade e ceu estrelado. Metros; campo 105x68 com o comprimento em x.
import * as THREE from 'three';

export const PY = -6, PZ = -46;
export const MARCA_CFG = { txt: 'ÚLTIMO LANCE', placas: null };
export const TELAO = { c: [0, PY + 16, PZ - 37.5], w: 28, h: 15.75 };   // telao de LED 16:9 (mesmo valor em scripts/camera3d.py)                  // altura do gramado e centro do campo
const rnd = (() => { let s = 987654; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; })();

function canvasTex(w, h, draw, opts = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (opts.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...opts.repeat); }
  return { t, c, g };
}

function pitch() {
  const { t } = canvasTex(3072, 2016, (g, w, h) => {
    const m = 75, X = (v) => m + v * (w - 2 * m) / 105, Y = (v) => m + v * (h - 2 * m) / 68;
    for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#2a9a4e' : '#218443'; g.fillRect(i * w / 16, 0, w / 16 + 1, h); }
    for (let i = 0; i < 38000; i++) { g.fillStyle = `rgba(${rnd() < .5 ? '10,60,25' : '120,200,110'},${(.03 + rnd() * .05).toFixed(3)})`; g.fillRect(rnd() * w, rnd() * h, 3 + rnd() * 5, 1 + rnd() * 2); }   // grao do gramado
    g.strokeStyle = 'rgba(250,250,245,.96)'; g.lineWidth = 9; g.fillStyle = 'rgba(250,250,245,.96)';
    g.strokeRect(X(0), Y(0), X(105) - X(0), Y(68) - Y(0));
    g.beginPath(); g.moveTo(X(52.5), Y(0)); g.lineTo(X(52.5), Y(68)); g.stroke();
    g.beginPath(); g.arc(X(52.5), Y(34), 9.15 * (w - 2 * m) / 105, 0, 7); g.stroke(); g.beginPath(); g.arc(X(52.5), Y(34), 9, 0, 7); g.fill();
    for (const [a, b, d] of [[0, 16.5, 1], [88.5, 105, -1]]) {
      g.strokeRect(X(a), Y(13.84), X(b) - X(a), Y(54.16) - Y(13.84)); const x6 = d > 0 ? 0 : 99.5; g.strokeRect(X(x6), Y(24.84), X(x6 + 5.5) - X(x6), Y(43.16) - Y(24.84));
      const px = d > 0 ? 11 : 94; g.beginPath(); g.arc(X(px), Y(34), 9, 0, 7); g.fill();
      g.beginPath(); g.arc(X(px), Y(34), 9.15 * (w - 2 * m) / 105, d > 0 ? -.93 : Math.PI - .93, d > 0 ? .93 : Math.PI + .93); g.stroke();
    }
    for (const [cx, cy] of [[0, 0], [105, 0], [0, 68], [105, 68]]) { g.beginPath(); g.arc(X(cx), Y(cy), 22, 0, 7); g.stroke(); }
    const gr = g.createRadialGradient(w / 2, h / 2, h * .2, w / 2, h / 2, w * .62); gr.addColorStop(0, 'rgba(255,255,220,.10)'); gr.addColorStop(1, 'rgba(0,0,0,.34)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);   // luz dos refletores
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(105, 68), new THREE.MeshBasicMaterial({ map: t })); m.rotation.x = -Math.PI / 2; m.position.set(0, PY, PZ);
  return m;
}

function goal(x) {
  const g = new THREE.Group(), mat = new THREE.MeshBasicMaterial({ color: 0xf6f6f6 });
  for (const z of [-3.66, 3.66]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, 2.44, 8), mat); p.position.set(0, 1.22, z); g.add(p); }
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, 7.32, 8), mat); bar.rotation.x = Math.PI / 2; bar.position.y = 2.44; g.add(bar);
  const rede = canvasTex(128, 128, (c, w, h) => { c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 2; for (let i = 0; i < w; i += 8) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); } }, { repeat: [8, 3] });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(7.32, 2.44), new THREE.MeshBasicMaterial({ map: rede.t, transparent: true, side: THREE.DoubleSide })); back.position.set(Math.sign(x) * 1.6, 1.22, 0); back.rotation.y = Math.PI / 2; back.scale.x = 1; g.add(back);
  g.position.set(x, PY, PZ); return g;
}

function placasLED(scene) {
  const T = canvasTex(2048, 128, (g, w, h) => {
    const cores = ['#e11d2e', '#0b5ed7', '#ffd400', '#00a859', '#ffffff'], txt = MARCA_CFG.placas || [MARCA_CFG.txt, 'FUTEBOL', 'GOL', MARCA_CFG.txt, 'TORCIDA'];
    for (let i = 0; i < 5; i++) { g.fillStyle = cores[i]; g.fillRect(i * w / 5, 0, w / 5, h); g.fillStyle = i === 2 || i === 4 ? '#111' : '#fff'; g.font = 'bold 78px Poppins, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt[i], i * w / 5 + w / 10, h / 2 + 4); }
  }, { repeat: [3, 1] });
  const mat = new THREE.MeshBasicMaterial({ map: T.t }), add = (w, x, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 1.0), mat); m.position.set(x, PY + .55, z); m.rotation.y = ry; scene.add(m); };
  add(108, 0, PZ + 35.5, Math.PI); add(108, 0, PZ - 35.5, 0); add(70, -55, PZ, -Math.PI / 2); add(70, 55, PZ, Math.PI / 2);
}

// arquibancada em degraus + torcida instanciada
const CORES = [0xe23a3a, 0x3a6ee2, 0xf2c82a, 0xf0f0f0, 0x2a2f4a, 0x39a85a, 0xcc5de0, 0xff8a2a];
const PELES = [0xc48e6c, 0x8d5a3c, 0xe8b894, 0x6a3f2a, 0xf0c8a8];
function arquibancada(scene, o) {   // o: {largura, degraus, pos(x,z), ry (frente olha para o campo), recuo}
  const g = new THREE.Group(); g.position.set(o.x, PY, o.z); g.rotation.y = o.ry; scene.add(g);
  const conc = new THREE.MeshLambertMaterial({ color: 0x3c4568 });
  const lugares = []; const passoX = .62, rise = o.rise || .62, run = .8;
  for (let d = 0; d < o.degraus; d++) {
    const y = 1 + d * rise, z = -d * run;                      // z negativo = para tras (longe do campo)
    const degrau = new THREE.Mesh(new THREE.BoxGeometry(o.largura, rise, run + .02), conc); degrau.position.set(0, y - rise / 2, z - run / 2 + .4); g.add(degrau);
    for (let x = -o.largura / 2 + .5; x < o.largura / 2 - .3; x += passoX) if (rnd() < .93) lugares.push([x + (rnd() - .5) * .1, y, z - .1 + (rnd() - .5) * .1, rnd() * 6.28]);
  }
  const n = lugares.length;
  const tor = new THREE.InstancedMesh(new THREE.BoxGeometry(.44, .5, .3), new THREE.MeshLambertMaterial({ color: 0xffffff }), n);
  const cab = new THREE.InstancedMesh(new THREE.SphereGeometry(.14, 7, 5), new THREE.MeshLambertMaterial({ color: 0xffffff }), n);
  const M = new THREE.Matrix4(), C = new THREE.Color();
  lugares.forEach((l, i) => { M.makeTranslation(l[0], l[1] + .3, l[2]); tor.setMatrixAt(i, M); C.setHex(CORES[Math.floor(rnd() * CORES.length)]); tor.setColorAt(i, C); M.makeTranslation(l[0], l[1] + .72, l[2]); cab.setMatrixAt(i, M); C.setHex(PELES[Math.floor(rnd() * PELES.length)]); cab.setColorAt(i, C); });
  tor.instanceMatrix.setUsage(THREE.DynamicDrawUsage); cab.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  g.add(tor, cab);
  if (o.semTeto) return { tor, cab, lugares, g, M };
  // cobertura com trelicas e luminarias
  const yTopo = 1 + o.degraus * rise + 3.2, teto = new THREE.Mesh(new THREE.BoxGeometry(o.largura + 4, .5, o.degraus * run + 8), new THREE.MeshLambertMaterial({ color: 0x1b2038 }));
  teto.position.set(0, yTopo, -o.degraus * run / 2 + 1); teto.rotation.x = -.10; g.add(teto);
  for (let x = -o.largura / 2; x <= o.largura / 2; x += 8) { const t = new THREE.Mesh(new THREE.BoxGeometry(.35, 2.6, o.degraus * run + 6), new THREE.MeshLambertMaterial({ color: 0x2c3354 })); t.position.set(x, yTopo - 1.4, -o.degraus * run / 2 + 1); g.add(t); }
  const lum = new THREE.InstancedMesh(new THREE.BoxGeometry(1.4, .15, .5), new THREE.MeshBasicMaterial({ color: 0xfff1cf }), Math.floor(o.largura / 5));
  for (let i = 0; i < Math.floor(o.largura / 5); i++) { M.makeTranslation(-o.largura / 2 + 3 + i * 5, yTopo - .45, .6); lum.setMatrixAt(i, M); } g.add(lum);
  return { tor, cab, lugares, g, M };
}

function torre(scene, x, z) {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.6, 1.0, 46, 10), new THREE.MeshLambertMaterial({ color: 0x4a5272 })); pole.position.y = 23; g.add(pole);
  const painel = new THREE.Mesh(new THREE.BoxGeometry(11, 6, 1), new THREE.MeshBasicMaterial({ color: 0xfff6dc })); painel.position.y = 47; g.add(painel);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo(), color: 0xfff1c8, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); glow.scale.set(60, 60, 1); glow.position.y = 47; g.add(glow);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(22, 70, 28, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff1c8, transparent: true, opacity: .045, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
  cone.position.y = 47 - 35; cone.rotation.x = Math.PI; g.add(cone);
  g.position.set(x, PY, z); scene.add(g);
}
let _halo; function halo() { if (!_halo) _halo = canvasTex(128, 128, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.25, 'rgba(255,240,200,.55)'); r.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }).t; return _halo; }

function jogador(cor, shortsCor) {
  const g = new THREE.Group(), pele = new THREE.MeshLambertMaterial({ color: 0xc08a6a });
  const tronco = new THREE.Mesh(new THREE.CapsuleGeometry(.24, .5, 4, 8), new THREE.MeshLambertMaterial({ color: cor })); tronco.position.y = 1.25; g.add(tronco);
  const cab = new THREE.Mesh(new THREE.SphereGeometry(.17, 10, 8), pele); cab.position.y = 1.85; g.add(cab);
  const mkPerna = (x) => { const p = new THREE.Group(); p.position.set(x, .95, 0); const coxa = new THREE.Mesh(new THREE.CapsuleGeometry(.1, .35, 3, 6), new THREE.MeshLambertMaterial({ color: shortsCor })); coxa.position.y = -.25; p.add(coxa); const canela = new THREE.Mesh(new THREE.CapsuleGeometry(.075, .4, 3, 6), pele); canela.position.y = -.68; p.add(canela); g.add(p); return p; };
  const mkBraco = (x) => { const p = new THREE.Group(); p.position.set(x, 1.5, 0); const b = new THREE.Mesh(new THREE.CapsuleGeometry(.065, .4, 3, 6), pele); b.position.y = -.25; p.add(b); g.add(p); return p; };
  g.userData = { pL: mkPerna(-.13), pR: mkPerna(.13), bL: mkBraco(-.3), bR: mkBraco(.3), tronco };
  return g;
}

function horizonte(scene) {
  const tex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#0a0e22'; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { g.fillStyle = rnd() < .5 ? '#ffd98a' : '#9fc4ff'; g.fillRect(rnd() * w, rnd() * h, 3, 4); } });
  const mat = new THREE.MeshBasicMaterial({ map: tex.t, fog: false });
  for (let i = 0; i < 70; i++) {
    const a = rnd() * Math.PI * 2, r = 420 + rnd() * 120, h = 20 + rnd() * 90, w = 14 + rnd() * 26;
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), mat); m.position.set(Math.cos(a) * r, PY + h / 2 - 4, PZ + Math.sin(a) * r); scene.add(m);
  }
  const star = new THREE.BufferGeometry(); const pos = []; for (let i = 0; i < 700; i++) { const a = rnd() * Math.PI * 2, e = .12 + rnd() * 1.2, r = 800; pos.push(Math.cos(a) * Math.cos(e) * r, Math.sin(e) * r, Math.sin(a) * Math.cos(e) * r); }
  star.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  scene.add(new THREE.Points(star, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, fog: false })));
  const lua = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo(), color: 0xdfe8ff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); lua.scale.set(120, 120, 1); lua.position.set(-300, 330, -700); scene.add(lua);
}

export function criarEstadio(scene, telaoMat) {
  scene.add(pitch()); scene.add(goal(-52.5)); scene.add(goal(52.5)); placasLED(scene); horizonte(scene);
  const A = [
    arquibancada(scene, { x: 0, z: PZ - 36.5, ry: 0, largura: 118, degraus: 24, semTeto: true }),   // fundo (olha para +z); sem cobertura para o telao ficar livre
    arquibancada(scene, { x: -56.5, z: PZ, ry: Math.PI / 2, largura: 72, degraus: 22 }),             // cabeceira esquerda
    arquibancada(scene, { x: 56.5, z: PZ, ry: -Math.PI / 2, largura: 72, degraus: 22 }),             // cabeceira direita
    arquibancada(scene, { x: 0, z: PZ + 39.5, ry: Math.PI, largura: 118, degraus: 3, rise: .45, semTeto: true }),   // baixa, sob a cabine
  ];
  for (const [x, z] of [[-62, PZ - 40], [62, PZ - 40], [-62, PZ + 40], [62, PZ + 40]]) torre(scene, x, z);
  // TELAO de LED 16:9 sobre a arquibancada do fundo, de frente para a cabine (recebe os clipes quando a camera chega ao campo)
  const mold = new THREE.MeshLambertMaterial({ color: 0x0c0e18 });
  const moldura = new THREE.Mesh(new THREE.BoxGeometry(TELAO.w + 1.4, TELAO.h + 1.4, .8), mold); moldura.position.set(TELAO.c[0], TELAO.c[1], TELAO.c[2] - .45); scene.add(moldura);
  const painel = new THREE.Mesh(new THREE.PlaneGeometry(TELAO.w, TELAO.h), telaoMat); painel.position.set(...TELAO.c); scene.add(painel);
  for (const x of [-11, 11]) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.0, TELAO.c[1] - PY + 4, 1.0), mold); p.position.set(x, (TELAO.c[1] + PY - 4) / 2 - .5, TELAO.c[2] - .6); scene.add(p); }
  // jogadores, arbitro e bola
  const cores = [[0xf0f0f0, 0x2a2a60], [0xf2c82a, 0x1f6b3a]], jog = [];
  for (let i = 0; i < 22; i++) { const [c, s] = cores[i < 11 ? 0 : 1]; const p = jogador(c, s); const x = (rnd() - .5) * 80, z = PZ + (rnd() - .5) * 52; p.position.set(x, PY, z); p.userData.u = { x0: x, z0: z, f: .25 + rnd() * .45, a: 3 + rnd() * 9, p: rnd() * 6.28 }; scene.add(p); jog.push(p); }
  const arb = jogador(0x111111, 0x111111); arb.position.set(5, PY, PZ + 6); arb.userData.u = { x0: 5, z0: PZ + 6, f: .3, a: 8, p: 1 }; scene.add(arb); jog.push(arb);
  const bola = new THREE.Mesh(new THREE.SphereGeometry(.22, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(bola);
  const M = new THREE.Matrix4();
  function update(t) {
    for (const a of A) {   // ola da torcida
      const { tor, cab, lugares } = a;
      for (let i = 0; i < lugares.length; i++) {
        const l = lugares[i], w = Math.max(0, Math.sin(l[0] * .09 - t * 2.4 + l[2] * .05)), pulo = w * w * .22 + Math.max(0, Math.sin(t * 5 + l[3])) * .03;
        M.makeTranslation(l[0], l[1] + .3 + pulo, l[2]); tor.setMatrixAt(i, M); M.makeTranslation(l[0], l[1] + .72 + pulo, l[2]); cab.setMatrixAt(i, M);
      }
      tor.instanceMatrix.needsUpdate = true; cab.instanceMatrix.needsUpdate = true;
    }
    jog.forEach((p) => {
      const u = p.userData.u, ph = t * u.f + u.p, x = u.x0 + Math.sin(ph) * u.a, z = u.z0 + Math.cos(ph * .8) * u.a * .7;
      const dx = Math.cos(ph) * u.a * u.f, dz = -Math.sin(ph * .8) * u.a * .7 * u.f * .8; p.position.set(x, PY, z); p.rotation.y = Math.atan2(dx, dz);
      const c = Math.sin(t * 9 + u.p) * .7, d = p.userData; d.pL.rotation.x = c; d.pR.rotation.x = -c; d.bL.rotation.x = -c * .8; d.bR.rotation.x = c * .8; d.tronco.position.y = 1.25 + Math.abs(Math.sin(t * 9 + u.p)) * .04;
    });
    const j0 = jog[3], j1 = jog[14], k = (Math.sin(t * .9) + 1) / 2;
    bola.position.set(THREE.MathUtils.lerp(j0.position.x, j1.position.x, k), PY + .22 + Math.abs(Math.sin(t * 6)) * .15, THREE.MathUtils.lerp(j0.position.z, j1.position.z, k));

  }
  return { update };
}
