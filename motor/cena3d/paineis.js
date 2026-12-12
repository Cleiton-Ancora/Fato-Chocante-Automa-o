// MODO PAINEIS (mundo continuo): navegacao 3D de camera ENTRE CENAS quaisquer (usado pelo Fato Chocante). Sem cabine, sem estadio, sem personagem.
// Referencia de movimento: voo de drone por um mundo 3D continuo. A cena A e a cena B sao "cenarios" em pe sobre o MESMO chao, sob o MESMO ceu
// (cores tiradas das proprias placas: topo = ceu, base = chao), com neblina de distancia e blocos baixos ao redor para dar escala/paralaxe.
// Sem fundo neutro, sem moldura, sem reflexo, sem brilho. A camera sobe, cruza em arco e MERGULHA na B ate ela encher o quadro.
// Nos extremos o quadro e IDENTICO as cenas A e B (MeshBasic, sem tom, sem neblina nos cenarios).
import * as THREE from 'three';

export const PAINEL_H = 4.0;
export function layoutB(dir) { return { c: [dir * 13, 0, -9], yaw: -dir * 0.55 }; }
const rnd = (() => { let s = 31337; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; })();

export function criarPaineis(scene, opts) {
  const aspecto = opts.w / opts.h, PH = PAINEL_H, PW = PH * aspecto, dir = opts.dir || 1, lb = layoutB(dir), CH = -PH / 2;   // CH = chao (base dos cenarios)
  const cor = new THREE.Color(0x8fb4e0), corCeuA = new THREE.Color(0x8fb4e0), corCeuB = new THREE.Color(0x8fb4e0), corChaoA = new THREE.Color(0x6f7f70), corChaoB = new THREE.Color(0x6f7f70);
  scene.background = new THREE.Color(0x8fb4e0); scene.fog = new THREE.FogExp2(0x8fb4e0, 0.014);
  // ceu: esfera com degrade vertical (topo mais escuro, horizonte = cor da neblina)
  const skc = document.createElement('canvas'); skc.width = 8; skc.height = 256; const skg = skc.getContext('2d'); const skt = new THREE.CanvasTexture(skc); skt.colorSpace = THREE.SRGBColorSpace;
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(400, 24, 16), new THREE.MeshBasicMaterial({ map: skt, side: THREE.BackSide, fog: false })); scene.add(ceu);
  // chao: plano subdividido com cor por vertice (A -> B)
  const SEG = 48, chaoG = new THREE.PlaneGeometry(400, 400, SEG, SEG); chaoG.rotateX(-Math.PI / 2);
  chaoG.setAttribute('color', new THREE.BufferAttribute(new Float32Array(chaoG.attributes.position.count * 3), 3));
  const chao = new THREE.Mesh(chaoG, new THREE.MeshBasicMaterial({ vertexColors: true })); chao.position.set(lb.c[0] / 2, CH - 0.02, lb.c[2] / 2); scene.add(chao);
  // blocos baixos (predios/caixas) ao redor, com cor derivada do chao/ceu; nao invadem o corredor A-B
  const blocos = [];
  const bm = new THREE.MeshBasicMaterial({ color: 0xffffff, vertexColors: false });
  for (let i = 0; i < 70; i++) {
    const x = (rnd() - .5) * 90 + lb.c[0] / 2, z = (rnd() - .5) * 80 + lb.c[2] / 2 - 4;
    const ax = x / 1, dA = Math.hypot(x, z), dB = Math.hypot(x - lb.c[0], z - lb.c[2]);
    if (dA < 9 || dB < 9 || (Math.abs(z - (lb.c[2] / lb.c[0]) * x) < 4 && x * dir > -4 && x * dir < 17)) continue;
    const w = 2 + rnd() * 4, h = 1.5 + rnd() * 7, d = 2 + rnd() * 4;
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: 0xffffff })); m.position.set(x, CH + h / 2, z); m.rotation.y = rnd() * 1.2; m.userData.t = rnd(); scene.add(m); blocos.push(m);
  }
  const dummy = new THREE.Texture();
  const mk = () => new THREE.MeshBasicMaterial({ map: dummy, toneMapped: false, fog: false });
  const matA = mk(), matB = mk();
  function painel(mat, c, yaw) { const m = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), mat); m.position.set(...c); m.rotation.y = yaw; scene.add(m); return m; }
  painel(matA, [0, 0, 0], 0); painel(matB, lb.c, lb.yaw);
  const url = { A: null, B: null };
  async function tex(u) { const t = await new Promise((ok, err) => new THREE.TextureLoader().load(u, ok, undefined, err)); t.colorSpace = THREE.SRGBColorSpace; return t; }
  function amostra(img) {                                                   // cor media da faixa superior (ceu) e da inferior (chao) da placa
    const c = document.createElement('canvas'); c.width = 16; c.height = 16; const g = c.getContext('2d'); g.drawImage(img, 0, 0, 16, 16); const d = g.getImageData(0, 0, 16, 16).data;
    const med = (y0, y1) => { let r = 0, gg = 0, b = 0, n = 0; for (let y = y0; y < y1; y++) for (let x = 0; x < 16; x++) { const i = (y * 16 + x) * 4; r += d[i]; gg += d[i + 1]; b += d[i + 2]; n++; } const c = new THREE.Color(r / n / 255, gg / n / 255, b / n / 255), l = c.r * .3 + c.g * .59 + c.b * .11; return c.lerp(new THREE.Color(l, l, l), .65); };
    return { ceu: med(0, 3), chao: med(12, 16) };
  }
  function pintar() {
    const topo = corCeuA.clone().lerp(corCeuB, .5), hor = topo.clone().lerp(new THREE.Color(0xffffff), .35), alto = topo.clone().multiplyScalar(.75);
    const gr = skg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#' + alto.getHexString()); gr.addColorStop(.5, '#' + hor.getHexString()); gr.addColorStop(1, '#' + hor.getHexString()); skg.fillStyle = gr; skg.fillRect(0, 0, 8, 256); skt.needsUpdate = true;
    scene.fog.color.copy(hor); scene.background.copy(hor);
    const p = chaoG.attributes.position, col = chaoG.attributes.color, ex = lb.c[0], ez = lb.c[2], L2 = ex * ex + ez * ez;
    for (let i = 0; i < p.count; i++) {                                     // t = projecao do ponto no eixo A->B (0..1)
      const wx = p.getX(i) + chao.position.x, wz = p.getZ(i) + chao.position.z, t = Math.max(0, Math.min(1, (wx * ex + wz * ez) / L2));
      const c = corChaoA.clone().lerp(corChaoB, t).lerp(hor, Math.min(.6, Math.hypot(p.getX(i), p.getZ(i)) / 260));
      col.setXYZ(i, c.r, c.g, c.b);
    }
    col.needsUpdate = true;
    for (const m of blocos) m.material.color.copy(corChaoA.clone().lerp(corChaoB, m.userData.t).multiplyScalar(.55 + .5 * m.userData.t)).lerp(hor, .12);
  }
  pintar();
  return {
    async atualizar(f, t) {
      let mudou = false;
      if (f.pcImg && f.pcImg !== url.A) { url.A = f.pcImg; const tt = await tex(url.A); matA.map = tt; matA.needsUpdate = true; const s = amostra(tt.image); corCeuA.copy(s.ceu); corChaoA.copy(s.chao); mudou = true; }
      if (f.telaoImg && f.telaoImg !== url.B) { url.B = f.telaoImg; const tt = await tex(url.B); matB.map = tt; matB.needsUpdate = true; const s = amostra(tt.image); corCeuB.copy(s.ceu); corChaoB.copy(s.chao); mudou = true; }
      if (mudou && !f.fixo) { /* cores ficam as do 1o quadro: A->B constantes na ponte */ }
      if (mudou && !this._pintou) { this._pintou = true; pintar(); }
    },
  };
}
