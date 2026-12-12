// Voo de camera sobre o MAPA UNICO exportado do Blender (blender/exportar_mapa.py): glTF + trilha. Toon aproximado (MeshToonMaterial) com contornos reais (geometria).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

let renderer, scene, camera, W, H, retrato;
function ceu() {
  const c = document.createElement('canvas'); c.width = 8; c.height = 256; const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#5fa0e6'); gr.addColorStop(.5, '#aac7e0'); gr.addColorStop(1, '#fad7aa'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.SphereGeometry(900, 24, 16), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
}
window.init = async function init(o) {
  W = o.w; H = o.h; retrato = H > W;
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setSize(W, H, false); renderer.setPixelRatio(1); document.body.appendChild(renderer.domElement);
  scene = new THREE.Scene(); scene.add(ceu());
  const solo = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshToonMaterial({ color: new THREE.Color().setStyle('#5f9646') })); solo.rotation.x = -Math.PI / 2; solo.position.y = -.13; scene.add(solo);
  scene.add(new THREE.AmbientLight(0xdfe6ff, 1.05)); const sol = new THREE.DirectionalLight(0xfff0d8, 2.2); sol.position.set(-6, 10, 8); scene.add(sol);
  const gm = new THREE.DataTexture(new Uint8Array([150, 215, 255]), 3, 1, THREE.RedFormat); gm.minFilter = gm.magFilter = THREE.NearestFilter; gm.needsUpdate = true;
  const mats = {};
  const gltf = await new GLTFLoader().loadAsync(o.glb);
  gltf.scene.traverse((m) => {
    if (!m.isMesh) return;
    const ms = Array.isArray(m.material) ? m.material : [m.material];
    const nov = ms.map((mm) => {
      const nome = mm.name, k = nome + mm.side; if (mats[k]) return mats[k];
      const tipo = nome[0], hex = '#' + nome.slice(2, 8), cor = new THREE.Color().setStyle(hex);
      const x = tipo === 'E' ? new THREE.MeshBasicMaterial({ color: cor, side: mm.side }) : new THREE.MeshToonMaterial({ color: cor, gradientMap: gm, side: mm.side });
      return (mats[k] = x);
    });
    m.material = Array.isArray(m.material) ? nov : nov[0];
  });
  scene.add(gltf.scene);
  camera = new THREE.PerspectiveCamera(60, W / H, .1, 2500); window.pronto = true;
};
window.renderFrame = function renderFrame(f) {
  const Wm = retrato ? 1080 : 1920, Hm = retrato ? 1920 : 1080, z = f.z, k = 18 / f.lens;
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(retrato ? k : k / (W / H))); camera.aspect = W / H;
  camera.position.set(...f.p); camera.up.set(0, 1, 0); camera.lookAt(new THREE.Vector3(...f.t));
  camera.setViewOffset(W * z, H * z, (f.cx / Wm) * W * z - W / 2, (f.cy / Hm) * H * z - H / 2, W, H); camera.updateProjectionMatrix();
  renderer.render(scene, camera);
  return renderer.domElement.toDataURL('image/jpeg', 0.95).split(',')[1];
};
