// Look "print": paper collage, printed dots, ransom-note words, stop motion.
import { W, H, at, clamp, out, back, rng, cue } from './lib.js';
import { P, use, cut, poly, box, txt } from './kit.js';

export const FPS = 15; // figures move like stop motion
const T6 = 6.283;
let grain;
export function init(r) {
  grain = Object.assign(document.createElement('canvas'), { width: 540, height: 960 });
  const n = grain.getContext('2d'), im = n.createImageData(540, 960);
  for (let i = 0; i < im.data.length; i += 4) { const v = 205 + r() * 50; im.data.set([v, v, v - 6, 255], i); }
  n.putImageData(im, 0, 0);
  n.globalAlpha = 0.16; n.strokeStyle = '#7a6a50';
  for (let i = 0; i < 240; i++) { const x = r() * 540, y = r() * 960; n.lineWidth = r(); n.beginPath(); n.moveTo(x, y); n.lineTo(x + (r() - 0.5) * 34, y + (r() - 0.5) * 34); n.stroke(); }
}

/** Backdrops: flat colour with rays and a dot gradient. */
export function bg(g, a, b, T, { x = W / 2, y = 1000, rays = 16, dots = P.ink, from = 1, spin = 0.12 } = {}) {
  g.fillStyle = a; g.fillRect(-200, -200, W + 400, H + 400);
  if (rays) {
    g.fillStyle = b; g.beginPath();
    for (let i = 0; i < rays; i++) { const m = (i / rays) * T6 + T * spin, w = T6 / rays / 4; g.moveTo(x, y); g.lineTo(x + 2200 * Math.cos(m - w), y + 2200 * Math.sin(m - w)); g.lineTo(x + 2200 * Math.cos(m + w), y + 2200 * Math.sin(m + w)); }
    g.fill();
  }
  if (dots) {
    g.fillStyle = dots; g.globalAlpha = 0.2; g.beginPath();
    for (let j = 0; j < 26; j++) { const yy = from > 0 ? H - j * 34 : j * 34, r = 16 * (1 - j / 26); for (let i = 0; i < 33; i++) { const xx = i * 34 + (j % 2) * 17; g.moveTo(xx + r, yy); g.arc(xx, yy, r, 0, 7); } }
    g.fill(); g.globalAlpha = 1;
  }
}
/** Torn strip of paper as the ground. */
export function floor(y, c, seed = 1, amp = 16) {
  const r = rng(seed), e = [];
  for (let x = -60; x <= W + 60; x += 34) e.push([x, y + (r() - 0.5) * amp * 2]);
  poly([...e.map(([x, v]) => [x, v - 16]), [W + 60, H + 80], [-60, H + 80]], P.white, 0);
  poly([...e, [W + 60, H + 80], [-60, H + 80]], c, 0);
}
export function houses(y, c, seed = 2, win = P.yellow, off = 0) {
  const r = rng(seed);
  for (let x = -120 - off; x < W + 160;) {
    const w = 130 + r() * 120, h = 220 + r() * 360, k = r();
    cut(() => { box(x, y - h, w, h + 40, c, 0, 6); for (let j = 0; j < h / 70 - 1; j++) for (let i = 0; i < 3; i++) if ((i * 3 + j * 5 + Math.floor(k * 9)) % 4) box(x + w * (0.16 + i * 0.26), y - h + 28 + j * 66, w * 0.15, 34, win, 0, 3); });
    x += w + 14;
  }
}

const TILES = [[P.white, P.ink], [P.red, P.white], [P.yellow, P.ink], [P.ink, P.white], [P.blue, P.white], [P.paper, P.red], [P.mint, P.ink]];
/** Words like a ransom note. */
export function word(g, s, t, left, seed) {
  use(g, 'print');
  const n = s.length, w = Math.min(196, 960 / n), r = rng(seed + 3), bye = clamp(1 - left / 0.12), beat = Math.floor(t * 8);
  let last = -1;
  for (let i = 0; i < n; i++) {
    let c; do c = Math.floor(r() * TILES.length); while (c === last); last = c;
    const rot = (r() - 0.5) * 0.24, dy = (r() - 0.5) * 34, hh = w * (1.22 + r() * 0.2), tq = t - i * 0.028;
    if (s[i] === ' ' || tq < 0) continue;
    const k = clamp(tq / 0.12), z = 1 + 1.3 * (1 - out(k));
    cut(() => at(g, W / 2 + (i - (n - 1) / 2) * w, 330 + dy + bye * bye * 260 * (0.6 + r()), () => { box(-w * 0.47, -hh / 2, w * 0.94, hh, TILES[c][0], 3, 5); txt(s[i], 0, w * 0.03, w * 1.02, TILES[c][1]); }, { s: z * (1 - bye * 0.5), r: rot + 0.02 * Math.sin(beat * 2.4 + i) + bye * rot * 6, a: clamp(k * 3) * (1 - bye) }));
  }
}

/** New shot is slapped on top like a sheet of paper. */
export function join(g, prev, next, k, i) {
  if (prev) g.drawImage(prev, 0, 0);
  const d = i % 2 ? 1 : -1, q = 1 - back(k);
  at(g, W / 2 + d * q * 1250, H / 2 + q * 240, () => {
    g.fillStyle = 'rgba(23,18,14,.45)'; g.fillRect(-W / 2 + 26, -H / 2 + 34, W, H);
    g.fillStyle = P.white; g.fillRect(-W / 2 - 24, -H / 2 - 24, W + 48, H + 48);
    g.drawImage(next, -W / 2, -H / 2);
  }, { r: d * q * 0.32 });
}
export function finish(g, n) {
  g.globalCompositeOperation = 'multiply';
  const f = Math.floor(n / 5);
  g.drawImage(grain, -((f * 97) % 120), -((f * 61) % 120), W + 130, H + 130);
  const v = g.createRadialGradient(W / 2, H / 2, 700, W / 2, H / 2, 1250);
  v.addColorStop(0, '#ffffff'); v.addColorStop(1, '#b9a78a');
  g.fillStyle = v; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'source-over';
}
export { cue };
