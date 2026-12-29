import { W, H, C, clamp, lerp, out, back, rng, at } from './lib.js';

const canvas = document.getElementById('c');
const g = canvas.getContext('2d', { alpha: false });
const layer = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const scene = layer(W, H), sg = scene.getContext('2d');
const b1 = layer(W / 4, H / 4), b2 = layer(W / 10, H / 10);
const COLORS = { r: C.red, g: C.gold, b: C.ice };
let song, tl, shots, pages, grain, vignette;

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
  await Promise.all([document.fonts.load('100px Anton'), document.fonts.load('700 30px Inter')]);
  await document.fonts.ready;
  shots = [];
  pages = [];
  song.lines.forEach((line, i) => {
    const ws = tl.lines[i];
    pages.push(...parse(line, ws));
    line.shots.forEach(([word, fn, cut = 'whip'], k) => shots.push({ from: k || i ? ws[word].start - 0.07 : 0, fn, cut, ws }));
  });
  if (song.outro) shots.push({ from: tl.end, fn: song.outro, cut: 'zoom', ws: [] });
  shots.forEach((s, i) => { s.to = shots[i + 1]?.from ?? tl.frames / tl.fps; });
  pages.forEach((p, i) => { p.to = pages[i + 1]?.from ?? tl.end; });

  if (song.outro) {
    g.font = '250px Anton';
    const s = song.title.toUpperCase();
    pages.push({ size: 250, from: tl.end + 0.35, to: Infinity, rows: [[{ s, color: C.white, hot: true, t: tl.end + 0.35, w: g.measureText(s).width }]] });
  }

  const r = rng(77);
  grain = layer(270, 480);
  const n = grain.getContext('2d'), im = n.createImageData(270, 480);
  for (let i = 0; i < im.data.length; i += 4) { const v = r() * 255; im.data.set([v, v, v, 255], i); }
  n.putImageData(im, 0, 0);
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
          g.shadowBlur = (w.hot ? 38 : 24) + 26 * bass(t);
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

const bass = (t) => tl.bass[Math.min(tl.bass.length - 1, Math.max(0, Math.round(t * tl.fps)))] || 0;

window.draw = (n) => {
  const t = n / tl.fps;
  const i = Math.max(0, shots.findLastIndex((s) => t >= s.from)), s = shots[i], local = t - s.from;
  const kick = bass(t);
  sg.setTransform(1, 0, 0, 1, 0, 0);
  sg.globalAlpha = 1;
  sg.globalCompositeOperation = 'source-over';
  const punch = 1 + 0.02 * kick + 0.012 * local;
  sg.translate(W / 2, 1000);
  sg.scale(punch, punch);
  sg.translate(-W / 2, -1000);
  s.fn(sg, local, { w: (k) => (s.ws[k]?.start ?? 0) - s.from, dur: s.to - s.from, T: t, bass: kick });

  // whip pans and zoom cuts between shots
  const IN = 0.15, OUT = 0.085, next = shots[i + 1], left = s.to - t;
  const a = i && local < IN ? 1 - out(local / IN) : 0, b = next && left < OUT ? (1 - left / OUT) ** 2 : 0;
  const k = a || b, cut = a ? s.cut : next?.cut, dir = (a ? i : i + 1) % 2 ? 1 : -1;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
  g.fillStyle = '#050507';
  g.fillRect(0, 0, W, H);
  const N = k > 0.02 ? 24 : 1;
  for (let q = 0; q < N; q++) {
    g.globalAlpha = 1 / (q + 1);
    const f = N > 1 ? q / (N - 1) - 0.5 : 0;
    if (cut === 'zoom') {
      const z = 1 + k * (a ? 0.5 : 0.35) + f * k * 0.5;
      g.drawImage(scene, W / 2 - (W * z) / 2, 1000 - 1000 * z, W * z, H * z);
    } else g.drawImage(scene, dir * ((a ? 1 : -1) * k * 260 + f * k * 420), 0);
  }
  g.globalAlpha = 1;

  // bloom
  for (const [c, blur, amt] of [[b1, 5, 0.5], [b2, 7, 0.42 + 0.25 * kick]]) {
    const x = c.getContext('2d');
    x.filter = `blur(${blur}px) brightness(1.15)`;
    x.drawImage(canvas, 0, 0, c.width, c.height);
    x.filter = 'none';
    g.globalCompositeOperation = 'screen';
    g.globalAlpha = amt;
    g.drawImage(c, 0, 0, W, H);
  }
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
  g.fillStyle = vignette;
  g.fillRect(0, 0, W, H);
  const top = g.createLinearGradient(0, 0, 0, 640);
  top.addColorStop(0, 'rgba(4,4,6,.92)'); top.addColorStop(0.62, 'rgba(4,4,6,.72)'); top.addColorStop(1, 'rgba(4,4,6,0)');
  g.fillStyle = top;
  g.fillRect(0, 0, W, 640);
  text(t);
  g.globalCompositeOperation = 'overlay';
  g.globalAlpha = 0.07;
  g.drawImage(grain, -((n * 97) % 200), -((n * 61) % 200), W + 200, H + 200);
  g.globalCompositeOperation = 'source-over';
  g.globalAlpha = 1;
};
window.grab = (n) => { window.draw(n); return canvas.toDataURL('image/jpeg', 0.94); };
window.shots = () => shots.map((s) => [s.from, s.to]);
window.ready = true;
