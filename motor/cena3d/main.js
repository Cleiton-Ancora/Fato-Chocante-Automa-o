// Cena 3D REAL da cabine de transmissao do Lance (three.js), em metros, y para cima.
// Lance 3D riggado e toon (lance3d.js) sentado atras da bancada; pela janela, o estadio noturno completo (estadio.js).
// A camera navega de verdade (drone pela janela, orbita, grua, mergulho) com paralaxe, oclusao, sombras e DOF por profundidade.
import * as THREE from 'three';
import { criarEstadio, TELAO, MARCA_CFG } from './estadio.js';
import { criarPaineis } from './paineis.js';

let W = 1920, H = 1080;
let renderer, scene, camera, lance, estadio, rtScene, dofMat, dofQuad, dofCam, paineis = null;
const LANCE_FOCO = new THREE.Vector3(0, 1.3, 0);
let telaMat, telaoMat, padraoTex; const telaUrl = { pc: { A: null, B: null }, telao: { A: null, B: null } };
const TELA = { c: [-0.95, 1.50, 0.95], yaw: 0.30, w: 0.96, h: 0.54 };   // w muda com o aspecto (opcoes.w/h)   // mesmo valor em scripts/camera3d.py
const rnd = (() => { let s = 4242; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; })();

function canvasTex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  return t;
}

function makeTelaMat(padrao) {
  return new THREE.ShaderMaterial({
    uniforms: { mapA: { value: padrao }, mapB: { value: padrao }, mixv: { value: 0 }, tt: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `precision highp float; varying vec2 vUv; uniform sampler2D mapA, mapB; uniform float mixv, tt;
      void main(){ float g = sin(3.14159*mixv);                              // glitch so durante a troca (zero nos extremos: tela cheia = quadro do clipe)
        vec2 o = vec2(sin(vUv.y*90.0+tt*55.0)*0.018*g, 0.0);
        vec4 a = texture2D(mapA, vUv+o), b = texture2D(mapB, vUv+o); vec4 c = mix(a, b, smoothstep(0.35,0.65,mixv));
        c.rgb += g*0.10*sin(vUv.y*600.0);                                      // linhas de varredura
        c.rgb = mix(c.rgb, vec3(1.0), g*g*0.18);
        gl_FragColor = linearToOutputTexel(vec4(c.rgb,1.0)); }`,
    fog: false });
}

function mkCabine(root) {
  const parede = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#34406a'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 64) for (let y = 0; y < h; y += 64) {
      const t = Math.floor(rnd() * 14 - 7); g.fillStyle = `rgb(${62 + t},${76 + t},${120 + t})`; g.fillRect(x + 2, y + 2, 60, 60);
      const gr = g.createLinearGradient(x, y, x + 64, y + 64); gr.addColorStop(0, 'rgba(255,255,255,.10)'); gr.addColorStop(1, 'rgba(0,0,0,.22)'); g.fillStyle = gr; g.fillRect(x + 2, y + 2, 60, 60);
    }
  }, [6, 2]);
  const mP = new THREE.MeshLambertMaterial({ map: parede }), mDark = new THREE.MeshLambertMaterial({ color: 0x191c2b });
  const box = (w, h, d, x, y, z, mat, sombra = true) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.receiveShadow = sombra; root.add(m); return m; };
  box(1.65, 3.7, .3, -3.525, 1.85, -2.2, mP); box(1.65, 3.7, .3, 3.525, 1.85, -2.2, mP);
  box(5.4, .25, .3, 0, .125, -2.2, mP); box(5.4, .6, .3, 0, 3.4, -2.2, mP);
  box(5.6, .1, .4, 0, .27, -2.2, mDark); box(5.6, .1, .4, 0, 3.1, -2.2, mDark); box(.1, 2.85, .4, -2.7, 1.675, -2.2, mDark); box(.1, 2.85, .4, 2.7, 1.675, -2.2, mDark);
  box(.08, 2.85, .3, 0, 1.675, -2.2, mDark);
  const vidro = new THREE.Mesh(new THREE.PlaneGeometry(5.3, 2.85), new THREE.MeshBasicMaterial({ color: 0x9fc0ff, transparent: true, opacity: .045, depthWrite: false })); vidro.position.set(0, 1.675, -2.17); root.add(vidro);
  box(.3, 3.7, 5.2, -4.3, 1.85, .4, mP); box(.3, 3.7, 5.2, 4.3, 1.85, .4, mP);
  box(8.9, .2, 5.4, 0, 3.75, .4, new THREE.MeshLambertMaterial({ color: 0x2a3050 }));
  box(8.9, .1, 5.4, 0, -.05, .4, new THREE.MeshLambertMaterial({ color: 0x2c3558 }));
  const tapete = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.4), new THREE.MeshLambertMaterial({ color: 0x0d1430 })); tapete.rotation.x = -Math.PI / 2; tapete.position.set(0, .01, .3); tapete.receiveShadow = true; root.add(tapete);
  for (const x of [-2.4, 0, 2.4]) box(1.4, .06, .5, x, 3.62, .6, new THREE.MeshBasicMaterial({ color: 0xfff0cd }), false);
  const noar = canvasTex(256, 96, (g, w, h) => { g.fillStyle = '#c01820'; g.fillRect(0, 0, w, h); g.strokeStyle = '#ff8088'; g.lineWidth = 4; g.strokeRect(5, 5, w - 10, h - 10); g.fillStyle = '#fff0f0'; g.font = 'bold 54px Poppins, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('NO AR', w / 2, h / 2 + 3); });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(.8, .3), new THREE.MeshBasicMaterial({ map: noar })); sign.position.set(4.14, 2.7, -.6); sign.rotation.y = -Math.PI / 2; root.add(sign);
  const desk = new THREE.MeshLambertMaterial({ color: 0x2a3250 }), wood = new THREE.MeshLambertMaterial({ color: 0x6a5038 });
  box(3.4, .95, .9, 0, .475, .85, desk); box(3.5, .07, 1.0, 0, .985, .85, wood).castShadow = true;
  const nome = canvasTex(1024, 192, (g, w, h) => { g.fillStyle = '#2a3250'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffdd00'; g.font = 'bold 120px Poppins, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(MARCA_CFG.txt, w / 2, h / 2); g.fillStyle = '#009c3b'; g.fillRect(100, h - 18, w - 200, 8); });
  const plac = new THREE.Mesh(new THREE.PlaneGeometry(2.4, .45), new THREE.MeshBasicMaterial({ map: nome })); plac.position.set(0, .5, 1.305); root.add(plac);
  const metal = new THREE.MeshLambertMaterial({ color: 0x5a607a });
  const base = new THREE.Vector3(1.35, 1.02, .8), ponta = new THREE.Vector3(.7, 1.38, .6);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(.014, .014, base.distanceTo(ponta), 8), metal); arm.position.copy(base).lerp(ponta, .5);
  arm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), ponta.clone().sub(base).normalize()); arm.castShadow = true; root.add(arm);
  const cap = new THREE.Mesh(new THREE.CapsuleGeometry(.05, .12, 4, 10), new THREE.MeshLambertMaterial({ color: 0x8a90a8 })); cap.position.copy(ponta); cap.rotation.z = Math.PI / 2 - .55; cap.castShadow = true; root.add(cap);
  const gradeM = new THREE.Mesh(new THREE.SphereGeometry(.058, 12, 8), new THREE.MeshLambertMaterial({ color: 0x20242f })); gradeM.position.copy(ponta).add(new THREE.Vector3(-.075, .04, .02)); gradeM.scale.set(.6, 1.2, 1); root.add(gradeM);
  const fone = new THREE.Mesh(new THREE.TorusGeometry(.16, .028, 8, 18, Math.PI), metal); fone.position.set(.2, 1.08, 1.05); root.add(fone);
  box(.7, .06, .32, .9, 1.04, .98, new THREE.MeshLambertMaterial({ color: 0x20243a }));
  for (let i = 0; i < 8; i++) box(.018, .012, .09, .62 + i * .08, 1.08, .98, new THREE.MeshBasicMaterial({ color: i % 3 ? 0x7dffb0 : 0xffd24a }), false);
  const garrafa = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .22, 10), new THREE.MeshLambertMaterial({ color: 0x7fc4ff, transparent: true, opacity: .8 })); garrafa.position.set(-1.45, 1.1, .95); root.add(garrafa);
  box(.3, .008, .22, -1.0, 1.025, 1.05, new THREE.MeshLambertMaterial({ color: 0xf2f2ee }));
  // COMPUTADOR na mesa (tela 16:9 recebe o 1o quadro do proximo clipe; a camera mergulha nela na volta aos clipes)
  const pc = new THREE.Group(); pc.position.set(TELA.c[0], TELA.c[1], TELA.c[2]); pc.rotation.y = TELA.yaw; root.add(pc);
  const bez = new THREE.Mesh(new THREE.BoxGeometry(TELA.w + .07, TELA.h + .07, .04), new THREE.MeshLambertMaterial({ color: 0x0e1018 })); bez.position.z = -.025; bez.castShadow = true; pc.add(bez);
  const pesc = new THREE.Mesh(new THREE.BoxGeometry(.07, .3, .04), metal); pesc.position.set(0, -TELA.h / 2 - .14, -.05); pc.add(pesc);
  const basePc = new THREE.Mesh(new THREE.BoxGeometry(.36, .02, .22), metal); basePc.position.set(0, -TELA.h / 2 - .29 + (TELA.c[1] - TELA.c[1]), -.05); pc.add(basePc);
  const padrao = canvasTex(1024, 576, (g, w, h) => { g.fillStyle = '#07102c'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffdd00'; g.font = 'bold 110px Poppins, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(MARCA_CFG.txt, w / 2, h / 2 - 30); g.fillStyle = '#fff'; g.font = 'bold 54px Poppins, Arial'; g.fillText('AO VIVO', w / 2, h / 2 + 70); });
  telaMat = makeTelaMat(padrao);
  const telaPc = new THREE.Mesh(new THREE.PlaneGeometry(TELA.w, TELA.h), telaMat); telaPc.position.z = 0; pc.add(telaPc);
  const tecl = new THREE.Mesh(new THREE.BoxGeometry(.5, .02, .17), new THREE.MeshLambertMaterial({ color: 0x1a1e30 })); tecl.position.set(TELA.c[0] + .05, 1.02, 1.28); tecl.rotation.y = TELA.yaw * .6; root.add(tecl);
  const mouse = new THREE.Mesh(new THREE.CapsuleGeometry(.028, .03, 4, 8), new THREE.MeshLambertMaterial({ color: 0x1a1e30 })); mouse.position.set(TELA.c[0] + .48, 1.03, 1.28); mouse.rotation.x = Math.PI / 2; root.add(mouse);
  const enc = new THREE.Mesh(new THREE.BoxGeometry(.62, .9, .1), new THREE.MeshLambertMaterial({ color: 0x14182c })); enc.position.set(0, 1.0, -.38); enc.castShadow = true; root.add(enc);
}

const DOF_FRAG = `
precision highp float; varying vec2 vUv;
uniform sampler2D tColor, tDepth; uniform float foco, abertura, near, far, aspect, maxBlur;
float lin(float d){ float z=d*2.0-1.0; return (2.0*near*far)/(far+near-z*(far-near)); }
void main(){
  float d = lin(texture2D(tDepth, vUv).x);
  float coc = clamp(abs(d-foco)/d*abertura, 0.0, maxBlur);
  vec4 c = texture2D(tColor, vUv); float w = 1.0; vec4 acc = c;
  if(coc>0.0006){
    for(int i=0;i<24;i++){
      float a = float(i)*2.39996; float r = sqrt((float(i)+.5)/24.0)*coc;
      vec2 o = vec2(cos(a)*r/aspect, sin(a)*r);
      float d2 = lin(texture2D(tDepth, vUv+o).x);
      float coc2 = clamp(abs(d2-foco)/d2*abertura, 0.0, maxBlur);
      float k = (d2>=foco || coc2>=length(o)*aspect*0.7) ? 1.0 : 0.0;
      acc += texture2D(tColor, vUv+o)*k; w += k;
    }
  }
  gl_FragColor = linearToOutputTexel(acc/w);
}`;

window.init = async function init(opts = {}) {
  W = opts.w || 1920; H = opts.h || 1080; MARCA_CFG.txt = opts.marca || 'ÚLTIMO LANCE'; if (opts.placas) MARCA_CFG.placas = opts.placas;
  TELA.w = TELA.h * (W / H); TELAO.w = TELAO.h * (W / H);
  renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setSize(W, H, false); renderer.setPixelRatio(1); document.body.appendChild(renderer.domElement);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0x1a2a60, 0.0021);
  scene.background = new THREE.Color(0x070b20);
  if (opts.modo === 'paineis') { paineis = criarPaineis(scene, { w: W, h: H, dir: opts.dir || 1 }); }
  else {
  scene.add(new THREE.AmbientLight(0xdfe6ff, .75));
  scene.add(new THREE.HemisphereLight(0xaab8ff, 0x303a60, .6));
  const key = new THREE.SpotLight(0xfff0d8, 38, 14, .62, .6, 2); key.position.set(1.7, 3.3, 3.4); key.target.position.set(0, 1.1, 0);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -.0004; key.shadow.radius = 4; scene.add(key, key.target);
  const rim = new THREE.PointLight(0x8fb0ff, 10, 8, 2); rim.position.set(-1.8, 2.4, -1.4); scene.add(rim);
  const luzCab = new THREE.PointLight(0xfff0d0, 14, 14, 2); luzCab.position.set(0, 3.3, 1.2); scene.add(luzCab);
  padraoTex = canvasTex(1024, 576, (g, w, h) => { g.fillStyle = '#07102c'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffdd00'; g.font = 'bold 110px Poppins, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(MARCA_CFG.txt, w / 2, h / 2 - 30); g.fillStyle = '#fff'; g.font = 'bold 54px Poppins, Arial'; g.fillText('AO VIVO', w / 2, h / 2 + 70); });
  telaoMat = makeTelaMat(padraoTex);
  const cab = new THREE.Group(); scene.add(cab); mkCabine(cab);
  estadio = criarEstadio(scene, telaoMat);
  if (!opts.semLance) { const { criarLance } = await import('./lance3d.js'); lance = criarLance(); lance.root.position.set(0, .7, 0); scene.add(lance.root);
    lance.root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); }
  }
  camera = new THREE.PerspectiveCamera(40, W / H, .1, 1800);
  rtScene = new THREE.WebGLRenderTarget(W, H, { depthTexture: new THREE.DepthTexture(W, H), samples: 4 });
  rtScene.depthTexture.type = THREE.UnsignedIntType;
  dofMat = new THREE.ShaderMaterial({ uniforms: { tColor: { value: rtScene.texture }, tDepth: { value: rtScene.depthTexture }, foco: { value: 3 }, abertura: { value: .03 }, near: { value: .1 }, far: { value: 1800 }, aspect: { value: W / H }, maxBlur: { value: .02 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: DOF_FRAG, depthTest: false, depthWrite: false });
  dofQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), dofMat); dofCam = new THREE.Camera();
  window.pronto = true;
};

window.renderFrame = async function renderFrame(f) {
  const c = f.cam, t = f.t || 0;
  camera.fov = c.fov; camera.updateProjectionMatrix();
  camera.position.set(...c.pos); camera.up.set(0, 1, 0); camera.lookAt(new THREE.Vector3(...c.alvo));
  if (c.roll) camera.rotateZ(THREE.MathUtils.degToRad(c.roll));
  if (paineis) { await paineis.atualizar(f, t); }
  const alvo = f.telaAlvo || 'pc', mat = alvo === 'telao' ? telaoMat : telaMat, outra = alvo === 'telao' ? telaMat : telaoMat;
  if (!paineis) {
  for (const k of ['A', 'B']) {
    const u = f['tela' + k];
    if (u && u !== telaUrl[alvo][k]) { telaUrl[alvo][k] = u; const t = await new Promise((ok, err) => new THREE.TextureLoader().load(u, ok, undefined, err)); t.colorSpace = THREE.SRGBColorSpace; mat.uniforms['map' + k].value = t; if (k === 'A' && !f.telaB) mat.uniforms.mapB.value = t; }
  }
  mat.uniforms.mixv.value = f.telaMix ?? 0; mat.uniforms.tt.value = t; outra.uniforms.mixv.value = 0; outra.uniforms.tt.value = t;
  }
  if (!paineis) for (const alvoImg of ['pc', 'telao']) { const u = f[alvoImg + 'Img']; if (u && u !== telaUrl[alvoImg].A) { telaUrl[alvoImg].A = u; const mm = alvoImg === 'pc' ? telaMat : telaoMat; const tt = await new Promise((ok, err) => new THREE.TextureLoader().load(u, ok, undefined, err)); tt.colorSpace = THREE.SRGBColorSpace; mm.uniforms.mapA.value = tt; mm.uniforms.mapB.value = tt; mm.uniforms.mixv.value = 0; } }
  if (f.rig && lance) lance.aplicar(f.rig);
  if (estadio) estadio.update(t);
  if (f.dof && f.dof.abertura > 0) {
    renderer.setRenderTarget(rtScene); renderer.render(scene, camera);
    dofMat.uniforms.foco.value = f.dof.foco ?? camera.position.distanceTo(LANCE_FOCO); dofMat.uniforms.abertura.value = f.dof.abertura; dofMat.uniforms.maxBlur.value = f.dof.max ?? .02;
    renderer.setRenderTarget(null); renderer.render(dofQuad, dofCam);
  } else { renderer.setRenderTarget(null); renderer.render(scene, camera); }
  return renderer.domElement.toDataURL('image/jpeg', 0.97).split(',')[1];
};
