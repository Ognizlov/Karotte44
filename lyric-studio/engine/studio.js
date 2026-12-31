// Style 2: dark studio with solid, lit objects (metal, paper, leather). The words sit on the objects.
import { W, H, clamp, lerp, out, back, rng, at, circle } from './lib.js';

export const S = { red: '#ff3b30', white: '#f6f4f1', paper: '#ece8e1', ink: '#0d0d10', gold: '#e9b949' };
const GOLD = ['#8a5a14', '#f7d984', '#c08a2a', '#fff0b8', '#a87420'], STEEL = ['#6d7078', '#f1f2f5', '#8b8e97', '#fdfdff', '#5b5e66'];
export const ramp = (g, x0, y0, x1, y1, cols) => { const f = g.createLinearGradient(x0, y0, x1, y1); cols.forEach((c, i) => (Array.isArray(c) ? f.addColorStop(c[0], c[1]) : f.addColorStop(i / (cols.length - 1), c))); return f; };
export const gold = (g, w, h) => ramp(g, -w / 2, -h / 2, w / 2, h / 2, GOLD);
export const steel = (g, w) => ramp(g, -w / 2, 0, w / 2, 0, STEEL);

/** Round box with a soft shadow, a lit top edge and an optional rim. */
export function slab(g, x, y, w, h, r, { fill = '#17181d', edge, lw = 3, drop = 40, lit = 0.25 } = {}) {
  const p = () => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  g.save();
  if (drop) { g.shadowColor = 'rgba(0,0,0,.75)'; g.shadowBlur = drop; g.shadowOffsetY = drop * 0.6; }
  p(); g.fillStyle = fill; g.fill();
  g.shadowColor = 'transparent';
  if (lit) { p(); g.clip(); p(); g.strokeStyle = ramp(g, 0, y, 0, y + h, [[0, `rgba(255,255,255,${lit})`], [0.35, 'rgba(255,255,255,0)'], [1, 'rgba(0,0,0,.35)']]); g.lineWidth = 7; g.stroke(); }
  g.restore();
  if (edge) { p(); g.strokeStyle = edge; g.lineWidth = lw; g.stroke(); }
}
/** Wide heavy lettering, x y is the middle. `max` shrinks it to a width. */
export function word(g, s, x, y, size, { fill = S.white, t = 9, max = 0, drop = 0.6, align = 'center', emboss = false } = {}) {
  if (t < 0) return 0;
  const f = (q) => { g.font = `900 expanded ${q}px Archivo`; };
  f(size); let w = g.measureText(s).width;
  if (max && w > max) { size *= max / w; f(size); w = max; }
  const k = clamp(t / 0.16);
  at(g, x, y, () => {
    f(size); g.textAlign = align; g.textBaseline = 'middle';
    if (emboss) { g.fillStyle = 'rgba(0,0,0,.6)'; g.fillText(s, 3, 4); g.fillStyle = 'rgba(255,240,200,.35)'; g.fillText(s, -1.5, -2); }
    else if (drop) { g.shadowColor = `rgba(0,0,0,${drop})`; g.shadowBlur = 14; g.shadowOffsetY = 7; }
    g.fillStyle = fill; g.fillText(s, 0, 0);
  }, { s: lerp(1.32, 1, back(k)), a: out(k) });
  return w;
}
/** A row of words that appear one after the other but keep their places. */
export function row(g, list, x, y, size, o = {}) {
  g.font = `900 expanded ${size}px Archivo`;
  const gap = size * 0.34, w = list.map(([s]) => g.measureText(s).width), sum = w.reduce((a, b) => a + b, 0) + gap * (w.length - 1);
  const z = o.max && sum > o.max ? o.max / sum : 1; let px = x - (sum * z) / 2;
  list.forEach(([s, t], i) => { word(g, s, px + (w[i] * z) / 2, y, size * z, { ...o, max: 0, t }); px += (w[i] + gap) * z; });
}
/** Soft glow, kept close to its source so that it never reads as fog. */
export function glow(g, x, y, rx, ry, color, a) {
  at(g, x, y, () => { const f = g.createRadialGradient(0, 0, 0, 0, 0, 100); f.addColorStop(0, color); f.addColorStop(0.4, `${color}55`); f.addColorStop(1, `${color}00`); g.globalCompositeOperation = 'lighter'; g.fillStyle = f; g.scale(rx / 100, ry / 100); g.fillRect(-100, -100, 200, 200); }, { a });
}
/** Lit tube on the ceiling. */
export function tube(g, x, y, w, k = 1, color = '#eef3ff', h = 16) {
  glow(g, x, y, w * 0.75, 90, color, 0.3 * k);
  g.beginPath(); g.roundRect(x - w / 2, y - h / 2, w, h, h / 2); g.fillStyle = '#26282f'; g.fill();
  g.save(); g.globalAlpha *= k; g.fillStyle = color; g.shadowColor = color; g.shadowBlur = 22; g.fill(); g.restore();
}
/** Dark tiled wall, floor edge and light pool. */
export function studio(g, { floor = 1520, tint = '#2b2e38', tiles = 118, pool = 0.8 } = {}) {
  g.fillStyle = ramp(g, 0, 0, 0, floor, ['#08090b', '#17191f', '#0c0d10']); g.fillRect(-300, -300, W + 600, floor + 300);
  glow(g, W / 2, 640, 760, 820, tint, pool);
  g.strokeStyle = 'rgba(255,255,255,.035)'; g.lineWidth = 2; g.beginPath();
  for (let x = W / 2 - tiles * 8; x < W + 300; x += tiles) { g.moveTo(x, -300); g.lineTo(x, floor); }
  for (let y = floor; y > -300; y -= tiles) { g.moveTo(-300, y); g.lineTo(W + 300, y); }
  g.stroke();
  g.fillStyle = ramp(g, 0, floor, 0, H, ['#1d1f25', '#0b0c0f', '#050506']); g.fillRect(-300, floor, W + 600, H);
  g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(-300, floor, W + 600, 2);
}
/** Light cone from a lamp, brightest at the top. */
export function cone(g, x, y, w0, w1, h, color, a) {
  g.save(); g.globalAlpha *= a; g.globalCompositeOperation = 'lighter'; g.fillStyle = ramp(g, 0, y, 0, y + h, [color, `${color}22`, `${color}00`]);
  g.beginPath(); g.moveTo(x - w0, y); g.lineTo(x + w0, y); g.lineTo(x + w1, y + h); g.lineTo(x - w1, y + h); g.fill(); g.restore();
}
let grain;
/** Fine leather or asphalt grain over the current clip. */
export function rough(g, x, y, w, h, a = 0.5) {
  if (!grain) { grain = Object.assign(document.createElement('canvas'), { width: 256, height: 256 }); const q = grain.getContext('2d'), r = rng(4); for (let i = 0; i < 5200; i++) { q.fillStyle = r() > 0.5 ? 'rgba(255,255,255,.1)' : 'rgba(0,0,0,.28)'; q.beginPath(); q.arc(r() * 256, r() * 256, 0.6 + r() * 1.5, 0, 7); q.fill(); } }
  g.save(); g.globalAlpha *= a; g.fillStyle = g.createPattern(grain, 'repeat'); g.fillRect(x, y, w, h); g.restore();
}
/** Bright band that runs across the current clip, k 0..1. */
export function sheen(g, x, y, w, h, k, a = 0.4) {
  if (k <= 0 || k >= 1) return;
  g.save(); g.globalCompositeOperation = 'lighter'; const p = x + lerp(-0.5, 1.5, k) * w;
  g.fillStyle = ramp(g, p - 130, y, p + 130, y + 120, ['rgba(255,255,255,0)', `rgba(255,255,255,${a})`, 'rgba(255,255,255,0)']); g.fillRect(x, y, w, h); g.restore();
}
/** Eagle, wings open with k 0..1. */
export function eagle(g, x, y, s, k, fill) {
  at(g, x, y, () => {
    g.fillStyle = fill;
    for (const q of [-1, 1]) {
      g.save(); g.scale(q, 1);
      for (let i = 5; i >= 0; i--) {
        const a = lerp(1.35, -0.62 + i * 0.34, k), L = lerp(110, 190 - i * 13, k), y0 = -46 + i * 14, ex = 16 + Math.cos(a) * L, ey = y0 + Math.sin(a) * L, nx = -Math.sin(a) * 17, ny = Math.cos(a) * 17;
        g.beginPath(); g.moveTo(10, y0 - 12); g.quadraticCurveTo(16 + Math.cos(a) * L * 0.5 - nx * 1.6, y0 + Math.sin(a) * L * 0.5 - ny * 1.6, ex, ey); g.quadraticCurveTo(16 + Math.cos(a) * L * 0.6 + nx, y0 + Math.sin(a) * L * 0.6 + ny, 10, y0 + 16); g.fill();
      }
      for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(0, 66); g.lineTo(i * 26 - 2, 152 - i * 13); g.lineTo(i * 26 + 20, 138 - i * 15); g.lineTo(18, 60); g.fill(); }
      g.beginPath(); g.moveTo(14, 56); g.lineTo(58, 92); g.lineTo(84, 88); g.lineTo(66, 102); g.lineTo(72, 122); g.lineTo(54, 106); g.lineTo(38, 116); g.lineTo(44, 98); g.lineTo(8, 74); g.fill();
      g.restore();
    }
    g.beginPath(); g.ellipse(0, 6, 31, 78, 0, 0, 7); g.fill(); circle(g, 0, -84, 25, { fill }); g.beginPath(); g.ellipse(0, -62, 17, 26, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(-14, -104); g.quadraticCurveTo(-46, -104, -52, -76); g.quadraticCurveTo(-38, -84, -16, -76); g.fill();
    circle(g, -9, -90, 4.5, { fill: '#2a0508' });
  }, { s });
}
