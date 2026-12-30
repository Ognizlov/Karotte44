// Soft, licking fire and a jet of dragon breath.
import { clamp, lerp, haze, at, rng } from './lib.js';

const LAYERS = [['#a80f0a', 1], ['#e8330a', 0.82], ['#ff7a12', 0.62], ['#ffc02a', 0.42], ['#fff3b8', 0.2]];
/** Closed smooth shape through points. */
const blob = (g, p) => { g.beginPath(); const n = p.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; g.moveTo(...m(p[n - 1], p[0])); for (let i = 0; i < n; i++) g.quadraticCurveTo(...p[i], ...m(p[i], p[(i + 1) % n])); g.closePath(); };
/** One tongue with a swaying tip, foot at x y. */
function tongue(g, x, y, w, h, T, ph, layers) {
  for (const [col, s] of layers) {
    const L = [], R = [], hh = h * (0.35 + 0.65 * s), ww = w * s;
    for (let i = 0; i <= 8; i++) { const q = i / 8, sway = w * 0.3 * q * q * Math.sin(T * 7 + ph - q * 3.2) + w * 0.1 * q * Math.sin(T * 13 + ph * 2 - q * 6), b = ww * 0.5 * (q < 0.25 ? 0.8 + 0.8 * q : (1 - q) ** 0.8 * 1.259); L.push([x - b + sway, y - hh * q]); R.unshift([x + b + sway, y - hh * q]); }
    blob(g, [...L, ...R]); g.fillStyle = col; g.fill();
  }
}
/** A bed of flames, x = middle, y = foot. */
export function flames(g, x, y, w, h, T, { n = 7, seed = 8, a = 1 } = {}) {
  const r = rng(seed), all = Array.from({ length: n }, (_, i) => { const u = n > 1 ? i / (n - 1) - 0.5 : 0; return { x: x + u * w * 0.86, w: w / n * (1.7 + 0.6 * r()), h: h * (1 - 1.5 * u * u) * (i % 2 ? 0.55 + 0.2 * r() : 0.85 + 0.25 * r()) * (0.86 + 0.14 * Math.sin(T * 9 + i * 2.3)), p: r() * 7 }; });
  g.save(); g.globalAlpha *= a; haze(g, x, y - h * 0.3, Math.max(w, h) * 0.8, '#ff4a10', 0.5);
  for (const l of LAYERS) for (const f of all) tongue(g, f.x, y, f.w, f.h, T, f.p, [l]);
  if (h > 60) for (let i = 0; i < n; i++) { const q = (T * 1.3 + r()) % 1, s = Math.min(20, w * 0.05) * (1 - q); at(g, x + (r() - 0.5) * w * 0.8 + 16 * Math.sin(q * 9 + i), y - h * (0.75 + 0.7 * q), () => { blob(g, [[0, s * 1.4], [s, 0], [0, -s * 2.4], [-s, 0]]); g.fillStyle = i % 2 ? '#ff7a12' : '#ffc02a'; g.fill(); }); }
  g.restore();
}
/** Dragon breath from a to b. k 0..1 = how far it has come, w = width at the far end. */
export function breath(g, a, b, k, T, { w = 230, on = 1 } = {}) {
  if (k <= 0) return; const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx), n = 22;
  g.save(); g.translate(...a); g.rotate(ang); g.globalAlpha *= on; const X = len * k;
  haze(g, X * 0.6, 0, len * 0.7, '#ff4a10', 0.7);
  const half = (q, s, m, sd) => { const base = (20 + (w * 0.5 - 20) * q ** 1.15) * s, wob = q * w * 0.13 * (Math.sin(q * 15 - T * 34 + m * 1.7 + sd) + 0.6 * Math.sin(q * 31 - T * 52 + m * 2.9 + sd * 2)); return base + wob * (0.55 + 0.45 * s); };
  LAYERS.forEach(([col, s], m) => { const U = [], D = [], l = X * (0.82 + 0.2 * s); for (let i = 0; i <= n; i++) { const q = i / n, cut = Math.sqrt(clamp((1 - q) * 5)); U.push([l * q, -half(q, s, m, 0) * cut]); D.unshift([l * q, half(q, s, m, 3) * cut]); } blob(g, [...U, ...D]); g.fillStyle = col; g.fill(); });
  // tongues that peel off the sides and are carried along
  const r = rng(5); for (let i = 0; i < 20; i++) { const q = (T * 2.6 + r()) % 1, s = i % 2 ? 1 : -1, x = X * (0.12 + 0.88 * q), y = s * (half(q, 1, 0, 0) + 10 * q), L = (24 + 74 * q) * (0.6 + 0.6 * r()), h = 9 + 20 * q; at(g, x, y, () => { g.beginPath(); g.moveTo(-L * 0.6, 0); g.bezierCurveTo(-L * 0.1, -h * s * 0.3, L * 0.3, h * s * 0.2, L, h * 2.1 * s); g.bezierCurveTo(L * 0.4, h * 1.7 * s, -L * 0.1, h * 1.2 * s, -L * 0.6, 0); g.fillStyle = i % 3 ? '#e8330a' : '#ff7a12'; g.fill(); }); }
  // bright streams inside
  g.lineCap = 'round'; for (let i = 0; i < 9; i++) { const u = (i - 4) / 4.6, f = (T * 3.4 + i * 0.37) % 1, q0 = f * 0.8, q1 = Math.min(1, q0 + 0.22); g.beginPath(); for (let j = 0; j <= 6; j++) { const q = lerp(q0, q1, j / 6); g.lineTo(X * q, u * half(q, 0.72, 0, 0)); } g.strokeStyle = Math.abs(u) < 0.4 ? '#fffbe0' : '#ffd860'; g.lineWidth = 4 + 5 * q0; g.stroke(); }
  g.restore();
}
/** Flames thrown to both sides where the breath lands. */
export function splash(g, x, y, k, T, s = 1) {
  if (k <= 0) return; haze(g, x, y, 420 * s, '#ff7a12', 0.8 * k);
  for (const l of LAYERS) for (let i = 0; i < 11; i++) { const u = i / 10 - 0.5; at(g, x + u * 330 * s, y + Math.abs(u) * 150 * s, () => tongue(g, 0, 30 * s, 100 * s, ((i % 2 ? 150 : 235) - 120 * Math.abs(u) + 30 * Math.sin(T * 15 + i * 2)) * s * k, T * 1.5, i * 1.9, [l]), { r: u * 2.3 }); }
  haze(g, x, y - 10 * s, 130 * s * k, '#fff3b8', 1);
}
