// node build.mjs <song>                 -> out/<song>.mp4
// node build.mjs <song> --stills 1.2,5  -> single pictures in work/<song>/stills
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const name = args[0], dir = `${root}/songs/${name}`, work = `${root}/work/${name}`;
if (!name || !fs.existsSync(`${dir}/song.js`)) throw new Error('usage: node build.mjs <song>');
const stills = args.includes('--stills') ? args[args.indexOf('--stills') + 1].split(',').map(Number) : null;
const run = (cmd, a) => { const r = spawnSync(cmd, a, { stdio: 'inherit' }); if (r.status) process.exit(r.status || 1); };

fs.mkdirSync(work, { recursive: true });
const song = (await import(`${dir}/song.js`)).default;
const text = JSON.stringify(song.lines?.map((l) => l.text) ?? []), age = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);
if (!age(`${work}/song.json`) || fs.readFileSync(`${work}/song.json`, 'utf8') !== text) fs.writeFileSync(`${work}/song.json`, text);
const sounds = fs.readdirSync(dir).filter((f) => /^(audio|vocals)\./.test(f)).map((f) => age(`${dir}/${f}`));
// the timing only has to be measured again when the text or the sound changed
if (age(`${work}/timeline.json`) < Math.max(age(`${work}/song.json`), age(`${root}/align.py`), ...sounds)) run(process.env.PYTHON || 'python3', ['-W', 'ignore', `${root}/align.py`, name]);
const tl = JSON.parse(fs.readFileSync(`${work}/timeline.json`));

let chromium;
try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright')); }
const types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const f = path.join(root, path.normalize(decodeURI(q.url.split('?')[0])));
  if (!f.startsWith(root) || !fs.existsSync(f)) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' });
  r.end(fs.readFileSync(f));
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));

const skip = Math.round((song.start || 0) * tl.fps); // a song may start later than its sound file
const frames = stills ? stills.map((t) => Math.round(t * tl.fps)) : Array.from({ length: tl.frames - skip }, (_, i) => i + skip);
const to = `${work}/${stills ? 'stills' : 'frames'}`;
fs.rmSync(to, { recursive: true, force: true });
fs.mkdirSync(to);
const t0 = Date.now();
let next = 0;
await Promise.all(Array.from({ length: Math.min(frames.length, Number(process.env.WORKERS) || Math.min(4, os.cpus().length)) }, async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  page.on('pageerror', (e) => { console.error(e); process.exit(1); });
  await page.goto(`http://127.0.0.1:${server.address().port}/engine/index.html`);
  await page.waitForFunction('window.ready');
  await page.evaluate(([a, b]) => window.boot(a, b), [name, tl]);
  while (next < frames.length) {
    const i = next++;
    const data = await page.evaluate((n) => window.grab(n), frames[i]);
    fs.writeFileSync(`${to}/${String(i).padStart(5, '0')}.jpg`, Buffer.from(data.slice(23), 'base64'));
    if (!stills && i % 200 === 0) console.log(`${i}/${frames.length} ${Math.round((Date.now() - t0) / 1000)}s`);
  }
  await browser.close();
}));
server.close();
if (!stills) {
  fs.mkdirSync(`${root}/out`, { recursive: true });
  const audio = fs.readdirSync(dir).find((f) => f.startsWith('audio.'));
  run('ffmpeg', ['-v', 'error', '-y', '-framerate', String(tl.fps), '-i', `${to}/%05d.jpg`, '-ss', String(skip / tl.fps), '-i', `${dir}/${audio}`,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', song.look === 'print' ? '27' : '18' /* paper grain is costly */, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k',
    '-af', `${skip ? 'afade=in:d=0.008,' : ''}loudnorm=I=-14:TP=-1.5:LRA=11`, '-ar', '48000', '-movflags', '+faststart', '-shortest', `${root}/out/${name}.mp4`]);
  fs.rmSync(to, { recursive: true });
}
console.log(`done in ${Math.round((Date.now() - t0) / 1000)}s`);
