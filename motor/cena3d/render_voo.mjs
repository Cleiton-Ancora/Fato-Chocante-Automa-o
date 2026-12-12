// Renderiza um voo (trilha<k>.json de blender/exportar_mapa.py) sobre o mapa glTF. Uso: node render_voo.mjs <pasta_com_mapa.glb> trilha<k>.json <saida_dir>
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const aqui = path.dirname(fileURLToPath(import.meta.url)); const [, , dados, trilha, saida] = process.argv;
const tr = JSON.parse(fs.readFileSync(path.join(dados, trilha), 'utf8')); fs.mkdirSync(saida, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]); const raiz = u.startsWith('/dados/') ? dados : aqui; const arq = path.join(raiz, u.startsWith('/dados/') ? u.slice(7) : u);
  if (!path.resolve(arq).startsWith(path.resolve(raiz)) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(arq)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); fs.createReadStream(arq).pipe(res);
}).listen(0);
const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
const [w, h] = tr.res; const pg = await nav.newPage({ viewport: { width: w, height: h } });
pg.on('pageerror', (e) => console.error('pageerror', e.message)); pg.on('console', (m) => { if (m.type() === 'error') console.error('console', m.text()); });
await pg.goto(`http://127.0.0.1:${srv.address().port}/voo.html`); await pg.waitForFunction(() => typeof window.init === 'function');
await pg.evaluate((o) => window.init(o), { w, h, glb: '/dados/mapa.glb' }); await pg.waitForFunction(() => window.pronto === true, null, { timeout: 120000 });
const t0 = Date.now();
for (let i = 0; i < tr.frames.length; i++) {
  const b64 = await pg.evaluate((f) => window.renderFrame(f), tr.frames[i]); fs.writeFileSync(path.join(saida, `f${String(i).padStart(6, '0')}.jpg`), Buffer.from(b64, 'base64'));
  if (i % 20 === 0) console.log(`${i + 1}/${tr.frames.length} ${((Date.now() - t0) / (i + 1) / 1000).toFixed(2)} s/quadro`);
}
await nav.close(); srv.close(); console.log('ok');
