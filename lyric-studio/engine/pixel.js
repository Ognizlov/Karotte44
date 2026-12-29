// Look "pixel": everything is drawn at 270 x 480 and snapped to a small palette.
import { W, H, rng, clamp } from './lib.js';
import { use, txt, P } from './kit.js';

export const FPS = 20;
export const X = { bg: '#0b0a1f', night: '#1a1546', violet: '#4a2a8a', pink: '#ff3f8e', cyan: '#35e0ff', green: '#3cf07a', lime: '#b6ff3d' };
const PAL = ['#0b0a1f', '#1a1546', '#2c2470', '#4a2a8a', '#8a35b8', '#ff3f8e', '#ff8fb1', '#ef3b2d', '#ff7a1a', '#ffc21f', '#fff27a', '#fffdf6', '#c9c6e0', '#8d86b0', '#4b4670', '#35e0ff', '#1f7be8', '#1f3fa8', '#3cf07a', '#1a9a5a', '#0f4f3c', '#9a5a2c', '#17120e', '#b6ff3d'].map((c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)));
const lut = new Uint8Array(32768);
export function init() {
  for (let i = 0; i < 32768; i++) {
    const r = ((i >> 10) & 31) * 8 + 4, g = ((i >> 5) & 31) * 8 + 4, b = (i & 31) * 8 + 4;
    let best = 1e9;
    PAL.forEach((c, k) => { const d = 0.3 * (r - c[0]) ** 2 + 0.55 * (g - c[1]) ** 2 + 0.2 * (b - c[2]) ** 2; if (d < best) { best = d; lut[i] = k; } });
  }
}
const cells = (() => { const r = rng(5); return Array.from({ length: 15 * 27 }, r); })();
export function join(g, prev, next, k) {
  if (prev) g.drawImage(prev, 0, 0);
  for (let i = 0; i < cells.length; i++) if (cells[i] < k) { const x = (i % 15) * 18, y = Math.floor(i / 15) * 18; g.drawImage(next, x, y, 18, 18, x, y, 18, 18); }
}
export function snap(g) {
  const im = g.getImageData(0, 0, W / 4, H / 4), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const c = PAL[lut[((d[i] >> 3) << 10) | ((d[i + 1] >> 3) << 5) | (d[i + 2] >> 3)]]; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; }
  g.putImageData(im, 0, 0);
}
let lines;
export function finish(g, small, soft, kick) {
  g.imageSmoothingEnabled = false;
  g.drawImage(small, 0, 0, W, H);
  g.imageSmoothingEnabled = true;
  const x = soft.getContext('2d');
  x.filter = 'blur(4px)'; x.drawImage(small, 0, 0, soft.width, soft.height); x.filter = 'none';
  g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.32 + 0.2 * kick; g.drawImage(soft, 0, 0, W, H);
  g.globalAlpha = 1; g.globalCompositeOperation = 'multiply';
  if (!lines) { lines = Object.assign(document.createElement('canvas'), { width: 4, height: 4 }); const l = lines.getContext('2d'); l.fillStyle = '#fff'; l.fillRect(0, 0, 4, 4); l.fillStyle = '#b9b6cc'; l.fillRect(0, 3, 4, 1); l.fillStyle = '#e6e3f2'; l.fillRect(3, 0, 1, 3); }
  g.fillStyle = g.createPattern(lines, 'repeat'); g.fillRect(0, 0, W, H);
  const v = g.createRadialGradient(W / 2, H / 2, 650, W / 2, H / 2, 1200);
  v.addColorStop(0, '#fff'); v.addColorStop(1, '#6a6488');
  g.fillStyle = v; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'source-over';
}
/** Text with a hard shadow. Sizes are multiples of 32. */
export function label(s, x, y, size = 32, c = P.white, align = 'center', sh = P.ink) { txt(s, x + size / 8, y + size / 8, size, sh, align); txt(s, x, y, size, c, align); }
export const blink = (t, hz = 3) => (t * hz) % 1 < 0.6;
export const bar = (g, x, y, w, k, c) => { g.fillStyle = P.white; g.fillRect(x - 8, y - 8, w + 16, 40); g.fillStyle = X.bg; g.fillRect(x - 4, y - 4, w + 8, 32); g.fillStyle = c; g.fillRect(x, y, Math.round((w * clamp(k)) / 16) * 16, 24); };
export { use };
