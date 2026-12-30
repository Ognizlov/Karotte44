// Him (red hood), her (blue), the red thread between them and a few props both love songs use.
import { W, H, C, lerp, haze, circle, poly, at, rng, person } from './lib.js';
import { path, line, spot } from './parts.js';

export const him = (g, o) => person(g, { color: C.red, look: 'hood', ...o });
export const her = (g, o) => person(g, { color: C.ice, look: 'hair', ...o });
/** The red thread from a to b. */
export function thread(g, a, b, T, { sag = 60, lw = 7, amp = 8, pulse = 1, a: al = 1 } = {}) {
  const p = []; for (let i = 0; i <= 40; i++) { const q = i / 40, e = Math.sin(q * Math.PI); p.push([lerp(a[0], b[0], q), lerp(a[1], b[1], q) + sag * e + amp * e * Math.sin(q * 11 - T * 7)]); }
  g.save(); g.globalAlpha *= al; for (let i = 2; i < 40; i += 4) haze(g, ...p[i], 46, C.red, 0.35); line(g, p, C.red, lw); line(g, p, '#ffb3bb', lw * 0.35); if (pulse) { const q = p[Math.floor((T * 1.3 % 1) * 40)]; haze(g, ...q, 80, '#ff8f9b', 0.9); circle(g, ...q, lw * 0.9, { fill: '#fff' }); } g.restore(); return p;
}
export const stars = (g, T, n = 190, seed = 41, y1 = 1250) => { const r = rng(seed); for (let i = 0; i < n; i++) { g.globalAlpha = (0.3 + 0.7 * r()) * (0.6 + 0.4 * Math.sin(T * 4 + i)); const s = 2 + r() * 4; g.fillStyle = i % 8 ? '#fff' : C.gold; g.fillRect(r() * W, 380 + r() * (y1 - 380), s, s); } g.globalAlpha = 1; };
export const heart = (s) => `M0 ${90 * s} C${-140 * s} ${-10 * s} ${-100 * s} ${-120 * s} 0 ${-50 * s} C${100 * s} ${-120 * s} ${140 * s} ${-10 * s} 0 ${90 * s} Z`;
export const hill = (g, col = C.red) => poly(g, [[-60, 1990], [-60, 1760], [260, 1690], [540, 1665], [820, 1690], [1140, 1760], [1140, 1990]], { fill: '#05060a', stroke: col, lw: 8 });
export function skull(g, x, y, s, col = C.red) { at(g, x, y, () => { path(g, 'M-90 10 C-110 -110 110 -110 90 10 C88 40 60 48 56 70 L56 104 L-56 104 L-56 70 C-60 48 -88 40 -90 10 Z', { fill: '#140305', stroke: col, lw: 11 }); for (const q of [-1, 1]) { circle(g, q * 38, 6, 24, { fill: col }); haze(g, q * 38, 6, 80, col, 0.7); } poly(g, [[0, 28], [13, 54], [-13, 54]], { fill: col }); for (const q of [-26, 0, 26]) line(g, [[q, 76], [q, 104]], col, 7); }, { s }); }
export const lamp = (g, x, y, h, on = 1) => { line(g, [[x, y], [x, y - h], [x + 60, y - h - 34], [x + 110, y - h]], '#4a5270', 13); haze(g, x + 110, y - h + 20, 170, '#ffd9a0', 0.9 * on); poly(g, [[x + 80, y - h], [x + 140, y - h], [x + 128, y - h + 26], [x + 92, y - h + 26]], { fill: '#fff0c8' }); spot(g, x + 110, y - h + 20, x + 110, y + 10, 210, '#ffd9a0', 0.32 * on); };
