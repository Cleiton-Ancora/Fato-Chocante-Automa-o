// Render headless da cena 3D (Playwright + Chromium, WebGL por software).
// Uso: node render3d.mjs track.json saida_frames_dir [inicio] [fim]
//   track.json = { "base": "<pasta com os sprites do Lance>", "frames": [ {cam:{pos,alvo,fov,roll}, sprite:"lance/000001.png", t, dof:{abertura,max,foco}, neblina} ] }
// Grava <saida>/f000000.jpg ... (um por quadro). RESUME=1 pula quadros que ja existem.
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const [, , trilha, saida, ini0, fim0] = process.argv;
const track = JSON.parse(fs.readFileSync(trilha, 'utf8'));
fs.mkdirSync(saida, { recursive: true });
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const raiz = u.startsWith('/sprites/') ? track.base : aqui;
  const arq = path.join(raiz, u.startsWith('/sprites/') ? u.slice(9) : u);
  if (!arq.startsWith(raiz) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(arq)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(arq).pipe(res);
}).listen(0);
const porta = srv.address().port;
const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
const opc = track.opcoes || {};
const pg = await nav.newPage({ viewport: { width: opc.w || 1920, height: opc.h || 1080 } });
pg.on('pageerror', (e) => console.error('pageerror', e.message));
pg.on('console', (m) => { if (m.type() === 'error') console.error('console', m.text()); });
await pg.goto(`http://127.0.0.1:${porta}/cena.html`);
await pg.waitForFunction(() => typeof window.init === 'function');
await pg.evaluate((o) => window.init(o), opc);
const a = Number(ini0 ?? 0), b = Math.min(Number(fim0 ?? track.frames.length), track.frames.length);
const t0 = Date.now();
for (let i = a; i < b; i++) {
  const arq = path.join(saida, `f${String(i).padStart(6, '0')}.jpg`);
  if (process.env.RESUME && fs.existsSync(arq)) continue;
  const f = track.frames[i];
  if (f.sprite) f.sprite = '/sprites/' + f.sprite.replace(/^\/+/, '');
  const b64 = await pg.evaluate((fr) => window.renderFrame(fr), f);
  fs.writeFileSync(arq, Buffer.from(b64, 'base64'));
  if ((i - a) % 20 === 0) console.log(`${i - a + 1}/${b - a} ${((Date.now() - t0) / (i - a + 1) / 1000).toFixed(2)} s/quadro`);
}
await nav.close(); srv.close();
console.log('ok', b - a, 'quadros');
