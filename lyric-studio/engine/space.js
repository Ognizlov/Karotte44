// Space: planets, helmets, rockets, comets and star signs.
import { C, clamp, lerp, out, haze, circle, poly, at, rng, mix } from './lib.js';
import { path, line, dimmed, fire } from './parts.js';
import { him } from './pair.js';

const TAU = Math.PI * 2;
/** Him in a space suit: the figure plus a glass helmet and a back pack. */
export function astro(g, o) {
  const u = o.h / 100; let p;
  if (!o.back) { p = him(g, o); }
  else { p = him(g, o); const [x, y] = p.neck; at(g, x, y + 15 * u, () => { g.beginPath(); g.roundRect(-8 * u, -11 * u, 16 * u, 23 * u, 3 * u); g.fillStyle = '#12050a'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 0.9 * u; g.stroke(); for (const q of [-1, 1]) circle(g, q * 4 * u, 4 * u, 1.6 * u, { fill: C.gold }); }, { r: (o.pose?.lean || 0) / 57.3 }); }
  const [hx, hy] = p.head; circle(g, hx, hy, 16.5 * u, { fill: 'rgba(120,170,255,.07)', stroke: '#cfe0ff', lw: 1.3 * u }); g.beginPath(); g.arc(hx, hy, 13.4 * u, 3.5, 4.5); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 1.5 * u; g.stroke();
  return p;
}
/** Planet with bands, craters or land, and an optional ring in front and behind. */
export function planet(g, x, y, r, col, T, { kind = 'band', ring = 0, dark = '#07080f', seed = 3, tilt = -0.35 } = {}) {
  const half = (a0, a1) => { if (!ring) return; g.save(); g.translate(x, y); g.rotate(tilt); for (const [q, w, c] of [[1.55, 0.13, dimmed(ring)], [1.75, 0.07, ring], [1.95, 0.03, ring]]) { g.beginPath(); g.ellipse(0, 0, r * q, r * q * 0.24, 0, a0, a1); g.strokeStyle = c; g.lineWidth = r * w; g.stroke(); } g.restore(); };
  half(Math.PI, TAU); circle(g, x, y, r, { fill: dark }); g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); g.translate(x, y); g.rotate(tilt); const s = rng(seed);
  if (kind === 'band') for (let i = 0; i < 7; i++) { const b = -r + (i + 0.4) * r * 0.29, p = []; for (let k = -10; k <= 10; k++) p.push([k * r / 10, b + r * 0.04 * Math.sin(k * 0.9 + i * 2 + T * 0.8)]); line(g, p, dimmed(col, 0.25 + 0.5 * s()), r * (0.05 + 0.09 * s())); }
  if (kind === 'rock') for (let i = 0; i < 13; i++) { const a = s() * TAU, d = r * Math.sqrt(s()) * 0.92, q = r * (0.05 + 0.12 * s()); circle(g, Math.cos(a) * d, Math.sin(a) * d, q, { fill: '#04050a', stroke: dimmed(col, 0.65), lw: Math.max(3, r * 0.018) }); }
  if (kind === 'land') for (let i = 0; i < 9; i++) { const bx = ((s() * 3.2 * r + T * r * 0.06) % (3.2 * r)) - 1.6 * r, by = (s() * 1.7 - 0.85) * r; g.beginPath(); for (let k = 0; k < 11; k++) { const a = k / 11 * TAU, q = r * (0.16 + 0.17 * s()); g.lineTo(bx + Math.cos(a) * q * 1.35, by + Math.sin(a) * q); } g.closePath(); g.fillStyle = '#0c2c1c'; g.fill(); g.strokeStyle = '#38b56a'; g.lineWidth = Math.max(3, r * 0.013); g.stroke(); }
  g.restore(); g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); const f = g.createRadialGradient(x - r * 0.45, y - r * 0.5, r * 0.3, x - r * 0.2, y - r * 0.2, r * 1.35); f.addColorStop(0, 'transparent'); f.addColorStop(1, 'rgba(0,0,0,.88)'); g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); circle(g, x, y, r, { stroke: col, lw: Math.max(4, r * 0.03) }); half(0, Math.PI);
}
/** Jagged rock, centre x y. */
export function asteroid(g, x, y, r, seed = 1, col = '#7c86a8', rot = 0) { const s = rng(seed), P = Array.from({ length: 11 }, (_, i) => { const a = i / 11 * TAU, q = r * (0.78 + 0.32 * s()); return [Math.cos(a) * q, Math.sin(a) * q]; }); at(g, x, y, () => { poly(g, P, { fill: '#0b0d16', stroke: col, lw: Math.max(3, r * 0.05) }); for (let i = 0; i < 4; i++) circle(g, (s() - 0.5) * r, (s() - 0.5) * r, r * (0.07 + 0.1 * s()), { stroke: dimmed(col, 0.7), lw: Math.max(2, r * 0.03) }); }, { r: rot }); }
/** Rocket, x y = tail, nose up. */
export function rocket(g, x, y, s, T, { r = 0, burn = 1, color = C.ice, inside = null } = {}) {
  at(g, x, y, () => { if (burn > 0.02) { for (const [q, w, h] of [[0, 120, 330], [-1, 60, 190], [1, 60, 190]]) at(g, q * 78, 0, () => fire(g, 0, -10, w * burn, h * burn, T + q, { n: 5 }), { r: Math.PI }); } for (const q of [-1, 1]) path(g, `M${q * 84} -190 C${q * 170} -130 ${q * 180} -60 ${q * 168} 20 L${q * 84} -30 Z`, { fill: '#2a0509', stroke: C.red, lw: 9 }); path(g, 'M-86 0 C-128 -200 -110 -440 0 -590 C110 -440 128 -200 86 0 Z', { fill: '#0b1020', stroke: color, lw: 12 }); path(g, 'M-72 -470 C-50 -520 -26 -558 0 -590 C26 -558 50 -520 72 -470 Z', { fill: '#2a0509', stroke: C.red, lw: 9 }); line(g, [[-104, -90], [104, -90]], color, 7); line(g, [[-112, -150], [112, -150]], dimmed(color), 5); circle(g, 0, -320, 74, { fill: '#ffd27a' }); if (inside) { g.save(); g.beginPath(); g.arc(0, -320, 70, 0, 7); g.clip(); inside(0, -320); g.restore(); } circle(g, 0, -320, 74, { stroke: C.gold, lw: 13 }); for (let i = 0; i < 8; i++) circle(g, Math.cos(i * 0.785) * 74, -320 + Math.sin(i * 0.785) * 74, 5, { fill: '#2a1d03' }); }, { s, r });
}
/** Star sign: joins points with lines, k 0..1 = how much is drawn. links = [[a,b],...]. */
export function sign(g, pts, links, k, col, T, { lw = 5, r = 9 } = {}) {
  links.forEach(([a, b], i) => { const q = clamp(k * links.length - i); if (q > 0) line(g, [pts[a], [lerp(pts[a][0], pts[b][0], q), lerp(pts[a][1], pts[b][1], q)]], col, lw); });
  pts.forEach(([x, y], i) => { const s = r * (0.8 + 0.4 * Math.sin(T * 5 + i * 2)); haze(g, x, y, r * 5, col, 0.7); poly(g, [[x, y - s * 2], [x + s * 0.5, y - s * 0.5], [x + s * 2, y], [x + s * 0.5, y + s * 0.5], [x, y + s * 2], [x - s * 0.5, y + s * 0.5], [x - s * 2, y], [x - s * 0.5, y - s * 0.5]], { fill: '#fff' }); });
}
/** Black hole with a turning disc of light. */
export function hole(g, x, y, r, T, { a = '#ff8a2a', b = C.red } = {}) {
  const ring = (f, t) => { g.save(); g.translate(x, y); g.rotate(-0.22); for (let i = 0; i < 13; i++) { const q = 1.35 + i * 0.13; g.beginPath(); g.ellipse(0, 0, r * q, r * q * 0.25, 0, f, t); g.strokeStyle = mix(i < 3 ? '#fff0c0' : a, b, i / 13); g.lineWidth = r * 0.055; g.setLineDash([r * (0.5 + (i * 7 % 5) * 0.2), r * 0.12]); g.lineDashOffset = -T * r * (3.4 - i * 0.16); g.stroke(); } g.setLineDash([]); g.restore(); };
  ring(Math.PI, TAU); for (const [q, w, c] of [[1.2, 0.05, b], [1.1, 0.07, a], [1.02, 0.05, '#fff0c0']]) circle(g, x, y, r * q, { stroke: c, lw: r * w }); circle(g, x, y, r, { fill: '#000' }); ring(0, Math.PI);
}
/** A giant eye, k = how far open. */
export function eye(g, x, y, w, k, col, T, { look = [0, 0] } = {}) {
  const h = w * 0.56 * k, lid = `M${x - w} ${y} C${x - w * 0.5} ${y - h * 1.35} ${x + w * 0.5} ${y - h * 1.35} ${x + w} ${y} C${x + w * 0.5} ${y + h * 1.25} ${x - w * 0.5} ${y + h * 1.25} ${x - w} ${y} Z`; g.save(); g.clip(new Path2D(lid)); g.fillStyle = '#0a0306'; g.fillRect(x - w, y - w, 2 * w, 2 * w); const cx = x + look[0], cy = y + look[1], r = w * 0.47; circle(g, cx, cy, r, { fill: '#1c0406', stroke: col, lw: w * 0.03 }); for (let i = 0; i < 44; i++) { const a = i / 44 * TAU, q = 0.55 + 0.35 * Math.abs(Math.sin(i * 2.7)); line(g, [[cx + Math.cos(a) * r * 0.3, cy + Math.sin(a) * r * 0.3], [cx + Math.cos(a + 0.05) * r * q, cy + Math.sin(a + 0.05) * r * q]], i % 3 ? col : C.gold, w * 0.011); } path(g, `M${cx} ${cy - r * 0.86} C${cx + r * 0.3} ${cy - r * 0.3} ${cx + r * 0.3} ${cy + r * 0.3} ${cx} ${cy + r * 0.86} C${cx - r * 0.3} ${cy + r * 0.3} ${cx - r * 0.3} ${cy - r * 0.3} ${cx} ${cy - r * 0.86} Z`, { fill: '#000', stroke: C.gold, lw: w * 0.014 }); circle(g, cx - r * 0.42, cy - r * 0.42, r * 0.13, { fill: '#fff' }); g.restore(); path(g, lid, { stroke: col, lw: w * 0.035 });
}
export const orbit = (g, x, y, rx, ry, r, col, lw = 4) => { g.save(); g.translate(x, y); g.rotate(r); g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); g.restore(); };
export const ease = (t, a, b) => out(clamp((t - a) / (b - a)));
