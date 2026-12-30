// node avatar.mjs <folder>  -> profile pictures (1080x1080 png)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = process.argv[2] || 'out', root = import.meta.dirname; fs.mkdirSync(dir, { recursive: true });
const srv = http.createServer((q, r) => { const f = path.join(root, path.normalize(decodeURI(q.url.split('?')[0]))); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html' }); r.end(fs.readFileSync(f)); }).listen(0, '127.0.0.1');
await new Promise((r) => srv.once('listening', r));
const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', (e) => console.log(e.stack)); p.on('requestfailed', (q) => console.log(q.url()));
await p.goto(`http://127.0.0.1:${srv.address().port}/engine/avatar.html`); await p.waitForFunction(() => window.names, null, { timeout: 15000 });
for (const n of await p.evaluate(() => window.names)) fs.writeFileSync(path.join(dir, `profil-${n}.png`), Buffer.from((await p.evaluate((x) => window.draw(x), n)).split(',')[1], 'base64'));
await b.close(); srv.close();
