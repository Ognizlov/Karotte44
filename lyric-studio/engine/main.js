import { W, H, C, clamp, lerp, out, back, rng, at } from './lib.js';
import { use } from './kit.js';
import * as print from './print.js';
import * as pixel from './pixel.js';
import * as moonlight from './moonlight.js';

const canvas = document.getElementById('c');
const g = canvas.getContext('2d', { alpha: false });
const layer = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const scene = layer(W, H), sg = scene.getContext('2d');
const b1 = layer(W / 4, H / 4), b2 = layer(W / 10, H / 10);
const COLORS = { r: C.red, g: C.gold, b: C.ice };
let song, tl, shots, pages, vignette;

/** "Kam aus dem r:Block, | wo er / g:steht" -> pages > rows > words with times. */
function parse(line, words) {
  let i = 0;
  return line.text.split('|').map((page) => {
    const rows = page.split('/').map((row) => row.trim().split(/\s+/).filter(Boolean).map((raw) => {
      const m = raw.match(/^([rgb]):(.+)$/);
      const w = words[i++];
      return { s: (m ? m[2] : raw).toUpperCase(), color: m ? COLORS[m[1]] : C.white, hot: !!m, t: w.start };
    }));
    let size = rows.length > 1 ? 172 : 186;
    g.font = `100px Anton`;
    for (const r of rows) size = Math.min(size, (925 / g.measureText(r.map((w) => w.s).join(' ')).width) * 100);
    g.font = `${size}px Anton`;
    for (const r of rows) for (const w of r) w.w = g.measureText(w.s).width;
    return { rows, size, from: rows[0][0].t };
  });
}

window.boot = async (name, timeline) => {
  tl = timeline;
  song = (await import(`../songs/${name}/song.js`)).default;
  if (song.look) return collage();
  if (song.style === 4) { await document.fonts.load('700 100px Oswald'); return moonlight.boot(g, song); }
  if (song.style === 2) await document.fonts.load('900 expanded 100px Archivo');
  await Promise.all([document.fonts.load('100px Anton'), document.fonts.load('700 30px Inter')]);
  await document.fonts.ready;
  if (song.lead) for (const l of tl.lines) for (const w of l) w.start = Math.max(0, w.start - song.lead); // words a touch early feel tighter
  if (song.end) tl.end = song.end; // the last picture may start before the last word has faded
  for (const [l, w, at0] of song.fix || []) tl.lines[l][w].start = at0; // words the alignment got wrong
  shots = song.intro ? [{ from: 0, fn: song.intro, cut: 'zoom', ws: [] }] : [];
  pages = [];
  song.lines.forEach((line, i) => {
    const ws = tl.lines[i];
    pages.push(...parse(line, ws));
    line.shots.forEach(([word, fn, cut = 'whip'], k) => shots.push({ from: k || i || song.intro ? ws[word].start - 0.07 : song.start || 0, fn, cut, ws, say: line.text.replace(/[|/]/g, ' ').replace(/\b[rgb]:/g, '').split(/\s+/).filter(Boolean) }));
  });
  if (Array.isArray(song.outro)) song.outro.forEach(([from, fn, cut = 'zoom']) => shots.push({ from, fn, cut, ws: [] }));
  else if (song.outro) shots.push({ from: tl.end, fn: song.outro, cut: 'zoom', ws: [] });
  shots.forEach((s, i) => { s.to = shots[i + 1]?.from ?? tl.frames / tl.fps; });
  pages.forEach((p, i) => { p.to = pages[i + 1]?.from ?? tl.end; });

  if (song.outro && song.style !== 2) {
    g.font = '250px Anton';
    const s = song.title.toUpperCase();
    const at0 = tl.end + (song.titleAfter ?? 0.35);
    const wide = g.measureText(s).width, fit = Math.min(1, 940 / wide);
    pages.push({ size: 250 * fit, from: at0, to: Infinity, rows: [[{ s, color: C.white, hot: true, t: at0, w: wide * fit }]] });
  }

  vignette = g.createRadialGradient(W / 2, 1000, 500, W / 2, 1000, 1250);
  vignette.addColorStop(0, 'rgba(0,0,0,0)');
  vignette.addColorStop(1, 'rgba(0,0,0,.85)');
};

function text(t) {
  const p = pages.findLast((q) => t >= q.from - 0.001);
  if (!p || t > p.to + 0.12) return;
  const bye = clamp((t - p.to + 0.1) / 0.1);
  if (bye >= 1) return;
  const { size, rows } = p, gap = size * 0.2;
  let y = 290 - (rows.length - 1) * size * 0.1;
  for (const row of rows) {
    const show = row.map((w) => out(clamp((t - w.t) / 0.1)));
    const total = row.reduce((s, w, i) => s + (w.w + (i ? gap : 0)) * show[i], 0);
    let x = W / 2 - total / 2;
    row.forEach((w, i) => {
      const k = show[i];
      if (i) x += gap * k;
      if (t >= w.t) {
        const age = t - w.t, pop = w.hot ? 1 + 0.28 * (1 - back(clamp(age / 0.18))) : lerp(1.18, 1, k);
        const jig = w.hot && age < 0.22 ? 9 * Math.sin(age * 95) * (1 - age / 0.22) : 0;
        at(g, x + (w.w * k) / 2 + jig, y - bye * 46, () => {
          g.font = `${size}px Anton`;
          g.textAlign = 'center';
          g.textBaseline = 'middle';
          // short vertical smear while the word lands
          for (let q = k < 0.98 || bye ? 5 : 0; q > 0; q--) { g.globalAlpha = 0.13 * (1 - bye); g.fillStyle = w.color; g.fillText(w.s, 0, -q * 16 * (1 - k + bye)); }
          g.globalAlpha = clamp(k * 1.6) * (1 - bye);
          g.shadowColor = w.color;
          g.shadowBlur = (w.hot ? 16 : 7) + 8 * bass(t);
          g.fillStyle = w.color;
          g.fillText(w.s, 0, 0);
          g.shadowBlur = 0;
        }, { s: pop });
      }
      x += w.w * k;
    });
    y += size * 1.12;
  }
}

/** Drums a song lists by hand: k kick, h hat, s snare fall from 1 to 0 after each hit; n counts the kicks, kt is the time since the last one. */
function drums(t) {
  const d = song.drums || {}, last = (l = []) => { const i = l.findLastIndex((x) => t >= x - 0.012); return [i, i < 0 ? 9 : t - l[i]]; };
  const [n, kt] = last(d.k), [, st] = last(d.s), [hn, ht] = last(d.h), fall = (x, v) => Math.exp(-Math.max(0, x) * v);
  return { k: fall(kt, 8), s: fall(st, 11), h: fall(ht, 18), n: n + 1, hn: hn + 1, kt };
}
const bass = (t) => tl.bass[Math.min(tl.bass.length - 1, Math.max(0, Math.round(t * tl.fps)))] || 0;

// ---- looks "print" and "pixel": shots by time instead of by lyric line
const L = { print, pixel };
let sheetA, sheetB, small, soft;
async function collage() {
  await Promise.all([document.fonts.load('100px Anton'), document.fonts.load('32px "Press Start 2P"')]);
  const [w, h] = song.look === 'pixel' ? [W / 4, H / 4] : [W, H];
  sheetA = layer(w, h); sheetB = layer(w, h); small = layer(w, h); soft = layer(W / 8, H / 8);
  L[song.look].init(rng(3));
  shots = song.shots.map(([from, fn], i) => ({ from, fn, to: song.shots[i + 1]?.[0] ?? tl.frames / tl.fps }));
}
function sheet(c, i, t) {
  const s = shots[i], x = c.getContext('2d', { willReadFrequently: song.look === 'pixel' }), q = L[song.look].FPS;
  const k = c.width / W, slow = Math.floor((t - s.from) * q + 1e-6) / q, kick = bass(t);
  x.setTransform(k, 0, 0, k, 0, 0);
  x.globalAlpha = 1;
  use(x, song.look);
  const z = 1 + 0.018 * kick;
  if (song.look === 'print') { x.translate(W / 2, 1000); x.scale(z, z); x.translate(-W / 2, -1000); }
  s.fn(x, Math.max(0, slow), { at: (abs) => abs - s.from, dur: s.to - s.from, T: Math.floor(t * q) / q, bass: kick, t: t - s.from });
}
function drawLook(n) {
  const t = n / tl.fps, i = Math.max(0, shots.findLastIndex((s) => t >= s.from - 1e-6)), look = L[song.look], IN = song.look === 'print' ? 0.2 : 0.22;
  const k = i ? clamp((t - shots[i].from) / IN) : 1, goal = song.look === 'pixel' ? small.getContext('2d', { willReadFrequently: true }) : g;
  sheet(sheetB, i, t);
  g.globalAlpha = 1;
  if (k < 1) { sheet(sheetA, i - 1, shots[i].from - 0.001); look.join(goal, sheetA, sheetB, k, i); } else goal.drawImage(sheetB, 0, 0);
  if (song.look === 'pixel') { look.snap(goal); look.finish(g, small, soft, bass(t)); return; }
  (song.words || []).forEach(([from, s, to], j) => { if (t >= from && t < to) print.word(g, s, t - from, to - t, j * 11); });
  look.finish(g, n);
}

window.draw = (n) => {
  if (song.look) return drawLook(n);
  const t = n / tl.fps;
  if (song.style === 4) return moonlight.draw(g, scene, song, t, tl.frames / tl.fps);
  const i = Math.max(0, shots.findLastIndex((s) => t >= s.from)), s = shots[i], local = t - s.from;
  const kick = bass(t);
  sg.setTransform(1, 0, 0, 1, 0, 0);
  sg.globalAlpha = 1;
  sg.globalCompositeOperation = 'source-over';
  const drum = song.style === 2 ? drums(t) : null;
  const punch = drum ? 1.012 + 0.034 * drum.k + 0.014 * local : 1 + 0.02 * kick + 0.012 * local;
  sg.translate(W / 2, 1000);
  sg.scale(punch, punch);
  if (drum) sg.rotate((drum.n % 2 ? 1 : -1) * 0.0045 * drum.k); // the camera takes every kick
  sg.translate(-W / 2, -1000);
  s.fn(sg, local, { n: s.ws.length, w: (k) => (s.ws[k]?.start ?? 0) - s.from, s: (k) => (s.say?.[k] ?? '').toUpperCase(), dur: s.to - s.from, T: t, bass: kick, d: drum });

  // whip pans and zoom cuts between shots
  const IN = 0.11, OUT = 0.05, next = shots[i + 1], left = s.to - t;
  const a = i && local < IN ? 1 - out(local / IN) : 0, b = next && left < OUT ? (1 - left / OUT) ** 2 : 0;
  const k = a || b, cut = a ? s.cut : next?.cut, dir = (a ? i : i + 1) % 2 ? 1 : -1;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
  g.fillStyle = '#050507';
  g.fillRect(0, 0, W, H);
  const N = k > 0.12 ? 12 : 1; // a hint of motion blur, gone after a few frames
  g.filter = song.style === 2 ? 'contrast(1.04)' : 'contrast(1.12) saturate(1.15)'; // deep blacks, clear colours
  for (let q = 0; q < N; q++) {
    g.globalAlpha = 1 / (q + 1);
    const f = N > 1 ? q / (N - 1) - 0.5 : 0;
    if (cut === 'zoom') {
      const z = 1 + k * (a ? 0.5 : 0.35) + f * k * 0.14;
      g.drawImage(scene, W / 2 - (W * z) / 2, 1000 - 1000 * z, W * z, H * z);
    } else {
      const x = dir * ((a ? 1 : -1) * k * 300 + f * k * 110);
      g.drawImage(scene, x, 0);
      if (song.style === 2 && x) { g.save(); g.translate(x > 0 ? x : x + 2 * W, 0); g.scale(-1, 1); g.drawImage(scene, 0, 0); g.restore(); } // coloured rooms go on past the edge
    }
  }
  g.globalAlpha = 1;
  g.filter = 'none';

  // bloom: only what is really bright, close to the line
  for (const [c, blur, amt] of [[b1, 3, 0.3], [b2, 4, 0.1 + 0.08 * kick]]) {
    const x = c.getContext('2d');
    x.filter = `brightness(.8) contrast(1.9) blur(${blur}px)`;
    x.drawImage(canvas, 0, 0, c.width, c.height);
    x.filter = 'none';
    g.globalCompositeOperation = 'screen';
    g.globalAlpha = amt;
    g.drawImage(c, 0, 0, W, H);
  }
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
  g.globalAlpha = song.style === 2 ? 0.45 : 1;
  g.fillStyle = vignette;
  g.fillRect(0, 0, W, H);
  g.globalAlpha = 1;
  if (song.style === 2) return; // the words are part of the scene
  const top = g.createLinearGradient(0, 0, 0, 640);
  top.addColorStop(0, 'rgba(4,4,6,.92)'); top.addColorStop(0.62, 'rgba(4,4,6,.72)'); top.addColorStop(1, 'rgba(4,4,6,0)');
  g.fillStyle = top;
  g.fillRect(0, 0, W, 640);
  text(t);
};
window.grab = (n) => { window.draw(n); return canvas.toDataURL('image/jpeg', 0.94); };
window.shots = () => shots.map((s) => [s.from, s.to]);
window.ready = true;
