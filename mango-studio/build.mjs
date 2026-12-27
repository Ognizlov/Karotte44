// node build.mjs [story ...]      -> out/mango-<story>.mp4
// node build.mjs --audio [story]  -> only voices, mix and timeline
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const audioOnly = args.includes('--audio');
const names = args.filter((a) => !a.startsWith('--'));
const stories = names.length ? names : fs.readdirSync(`${root}/stories`).filter((f) => f.endsWith('.js')).map((f) => f.slice(0, -3));
const work = (s) => path.join(root, 'work', s);

for (const s of stories) {
  const mod = (await import(`./stories/${s}.js`)).default;
  fs.mkdirSync(work(s), { recursive: true });
  fs.writeFileSync(`${work(s)}/story.json`, JSON.stringify({ beats: mod.beats }));
}
const py = spawnSync(process.env.PYTHON || 'python3', ['-W', 'ignore', `${root}/audio.py`, ...stories.map((s) => `${work(s)}/story.json`)], { stdio: 'inherit' });
if (py.status) process.exit(py.status || 1);
if (audioOnly) process.exit(0);

let chromium;
try {
  ({ chromium } = await import('playwright'));
} catch {
  ({ chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright'));
}
const types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const f = path.join(root, path.normalize(decodeURI(q.url.split('?')[0])));
  if (!f.startsWith(root) || !fs.existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' });
  r.end(fs.readFileSync(f));
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const url = `http://127.0.0.1:${server.address().port}/scene/index.html`;
const pages = Number(process.env.WORKERS) || Math.max(1, Math.min(4, os.cpus().length));
fs.mkdirSync(`${root}/out`, { recursive: true });

for (const s of stories) {
  const tl = JSON.parse(fs.readFileSync(`${work(s)}/timeline.json`));
  const dir = `${work(s)}/frames`;
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir);
  const t0 = Date.now();
  let next = 0;
  await Promise.all(Array.from({ length: pages }, async () => {
    // One browser per worker: software GL is single-process otherwise.
    const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
    const page = await browser.newPage();
    page.on('pageerror', (e) => { console.error(s, e); process.exit(1); });
    await page.goto(url);
    await page.waitForFunction('window.ready');
    await page.evaluate(([a, b]) => window.boot(a, b), [s, tl]);
    while (next < tl.frames) {
      const n = next++;
      const data = await page.evaluate((i) => window.grab(i), n);
      fs.writeFileSync(`${dir}/${String(n).padStart(5, '0')}.jpg`, Buffer.from(data.slice(23), 'base64'));
      if (n % 150 === 0) console.log(`${s} ${n}/${tl.frames} ${Math.round((Date.now() - t0) / 1000)}s`);
    }
    await browser.close();
  }));
  const out = `${root}/out/mango-${s}.mp4`;
  await new Promise((ok, no) => {
    spawn('ffmpeg', ['-v', 'error', '-y', '-framerate', String(tl.fps), '-i', `${dir}/%05d.jpg`, '-i', `${work(s)}/audio.wav`,
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k',
      '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], { stdio: 'inherit' })
      .on('exit', (c) => (c ? no(new Error(`ffmpeg ${c}`)) : ok()));
  });
  fs.rmSync(dir, { recursive: true });
  console.log(`${out} (${Math.round((Date.now() - t0) / 1000)}s)`);
}
server.close();
