// Heaven and hell: wings, angel, gargoyle, church, hourglass, claws.
import { C, lerp, clamp, at, poly, rect, circle, haze } from './lib.js';
import { path, line, dimmed } from './parts.js';
import { STEEL, curve } from './myth.js';
import { him } from './pair.js';

/** Feathered wings around x y. k = how far they are open. */
export function wings(g, x, y, s, k, T, { color = C.gold, fill = '#0b0b12', back = 1 } = {}) {
  if (k <= 0.02) return; for (const q of [-1, 1]) { g.save(); g.translate(x, y); g.scale(q * s, s); const beat = 0.07 * Math.sin(T * 3.2), a0 = lerp(2.7, 0.55, k) + beat;
    const bone = [[14, 0], [14 + Math.sin(a0 + 0.5) * 120 * k, -Math.cos(a0 + 0.5) * 120 * k], [14 + Math.sin(a0) * 260 * k + 60 * k, -Math.cos(a0) * 230 * k]];
    for (const [n, l, w, d] of [[11, 390, 44, 0], [9, 250, 38, 1], [7, 130, 30, 2]]) for (let i = 0; i < n; i++) { const u = i / (n - 1), p = u < 0.5 ? [lerp(bone[2][0], bone[1][0], u * 2), lerp(bone[2][1], bone[1][1], u * 2)] : [lerp(bone[1][0], bone[0][0], u * 2 - 1), lerp(bone[1][1], bone[0][1], u * 2 - 1)], L = l * (1 - 0.42 * u) * (0.35 + 0.65 * k), r = lerp(a0 + 0.35, 2.75, u ** 0.8) + 0.03 * Math.sin(T * 5 + i);
      at(g, ...p, () => path(g, `M0 0 C${w * 0.7} ${-L * 0.3} ${w * 0.55} ${-L * 0.85} 0 ${-L} C${-w * 0.45} ${-L * 0.8} ${-w * 0.5} ${-L * 0.3} 0 0 Z M0 ${-L * 0.12} L0 ${-L * 0.8}`, { fill, stroke: dimmed(color, [0.95, 0.75, 0.6][d] * back), lw: 5 }), { r }); }
    curve(g, bone, color, 16); curve(g, bone, fill, 6); g.restore(); }
}
/** Leather wings. */
export function batwings(g, x, y, s, k, T, { color = C.red, fill = '#12040a' } = {}) {
  if (k <= 0.02) return; for (const q of [-1, 1]) { g.save(); g.translate(x, y); g.scale(q * s * k, s * (0.7 + 0.3 * k)); const b = 26 * Math.sin(T * 3); path(g, `M10 0 C60 -120 150 ${-210 - b} 250 ${-250 - b} C330 ${-200 - b} 400 ${-90 - b} 430 ${60 - b} C380 10 330 20 306 80 C260 20 220 40 200 110 C160 50 110 60 90 130 C70 80 40 60 10 70 Z`, { fill, stroke: color, lw: 8 }); for (const [e, f] of [[430, 60 - b], [306, 80], [200, 110], [90, 130]]) line(g, [[250, -250 - b], [e, f]], dimmed(color, 0.6), 5); poly(g, [[240, -250 - b], [250, -300 - b], [264, -246 - b]], { fill: color }); g.restore(); }
}
/** Angel: figure with halo and wings. */
export function angel(g, o, T, { k = 1, color = C.gold, halo = 1, s = 1 } = {}) {
  const u = o.h / 100, y0 = o.y - o.h * 0.66; haze(g, o.x, y0, o.h * 0.9, color, 0.35 * k); wings(g, o.x, y0, u * 0.17 * s, k, T, { color }); const p = him(g, { color, eyes: '#fffbe0', ...o }); if (halo) { const [hx, hy] = p.head; g.save(); g.translate(hx, hy - 21 * u); g.scale(1, 0.32); circle(g, 0, 0, 11 * u, { stroke: '#fff3b8', lw: 2.2 * u }); g.restore(); haze(g, hx, hy - 21 * u, 24 * u, color, 0.8); } return p;
}
export function horns(g, x, y, s, color = C.red, r = 0) { at(g, x, y, () => { for (const q of [-1, 1]) path(g, `M${q * 95} 60 C${q * 290} 40 ${q * 290} -100 ${q * 215} -190 C${q * 225} -80 ${q * 160} -40 ${q * 40} -5 Z`, { fill: '#16060a', stroke: color, lw: 9 }); }, { s, r }); }
/** Demon: figure with horns, leather wings. */
export function demon(g, o, T, { k = 1, color = C.red, s = 1 } = {}) { const u = o.h / 100, y0 = o.y - o.h * 0.66; haze(g, o.x, y0, o.h * 0.9, color, 0.35); batwings(g, o.x, y0, u * 0.17 * s, k, T, { color }); const hy = o.y - o.h * 0.94; horns(g, o.x + (o.pose?.lean || 0) * u * 0.9, hy, u * 0.056, color); return him(g, { color, eyes: C.gold, ...o }); }
export function gargoyle(g, x, y, s, T, { color = STEEL, dir = 1, eye = C.red } = {}) {
  g.save(); g.translate(x, y); g.scale(s * dir, s); const F = '#0b0c13', o = { fill: F, stroke: color, lw: 7 };
  path(g, 'M-40 -120 C-90 -260 -190 -300 -250 -250 C-220 -230 -214 -190 -222 -150 C-190 -170 -160 -150 -156 -100 C-120 -130 -90 -110 -70 -50 Z', o);
  path(g, 'M-110 0 C-130 -110 -70 -190 20 -190 C70 -186 96 -150 92 -90 L104 0 L60 0 L46 -60 L20 0 Z', o); path(g, 'M-110 0 C-150 0 -180 -30 -210 10 C-190 6 -176 20 -196 34', { stroke: color, lw: 9 });
  path(g, 'M20 -190 C10 -240 40 -280 90 -276 C140 -270 170 -240 184 -214 L150 -196 L176 -180 C150 -160 100 -160 80 -168 Z', o); path(g, 'M50 -270 C40 -310 10 -330 -20 -330 C0 -300 0 -280 26 -250 Z', o); path(g, 'M92 -276 C96 -310 76 -336 54 -344 C62 -316 58 -300 66 -276 Z', o);
  poly(g, [[106, -236], [138, -228], [112, -220]], { fill: eye }); haze(g, 120, -228, 70, eye, 0.7 + 0.3 * Math.sin(T * 5)); for (let i = 0; i < 3; i++) poly(g, [[118 + i * 14, -192], [124 + i * 14, -178], [130 + i * 14, -192]], { fill: C.white }); rect(g, -140, 0, 280, 34, { fill: '#10121b', stroke: color, lw: 7 }); g.restore();
}
/** Church hall: pointed windows left and right, big rose window. */
export function church(g, T, lit, { color = C.gold, y = 1330 } = {}) {
  for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const x = 540 + q * (300 + i * 130), w = 46 + i * 12, t = 820 - i * 90; path(g, `M${x - w} ${y} L${x - w} ${t} Q${x - w} ${t - 90} ${x} ${t - 150} Q${x + w} ${t - 90} ${x + w} ${t} L${x + w} ${y} Z`, { fill: ['#14204a', '#3a1030', '#103030'][i], stroke: STEEL, lw: 7 }); for (let j = 0; j < 6; j++) line(g, [[x - w, t + j * 90], [x + w, t + j * 90 - 40]], dimmed(STEEL, 0.5), 4); line(g, [[x, t - 150], [x, y]], dimmed(STEEL, 0.6), 4); }
  at(g, 540, 800, () => { circle(g, 0, 0, 212, { fill: '#0c0e18', stroke: STEEL, lw: 14 }); for (let i = 0; i < 12; i++) at(g, 0, 0, () => { path(g, 'M0 -60 C44 -100 44 -170 0 -194 C-44 -170 -44 -100 0 -60 Z', { fill: [C.red, C.ice, C.gold][i % 3], stroke: STEEL, lw: 5 }); }, { r: i * 0.5236, a: 0.25 + 0.75 * lit }); circle(g, 0, 0, 50, { fill: lit > 0.5 ? '#fff3b8' : '#2a2436', stroke: STEEL, lw: 7 }); });
  if (lit) haze(g, 540, 800, 420, color, 0.35 * lit);
}
/** Hourglass, k = share that has run through. */
export function hourglass(g, x, y, s, k, T, { color = C.gold, sand = C.red } = {}) {
  at(g, x, y, () => { for (const q of [-1, 1]) { rect(g, -190, q * 330 - 24, 380, 48, { fill: '#1d1404', stroke: color, lw: 9 }); for (const e of [-1, 1]) line(g, [[e * 168, 306 * q], [e * 168, 0]], color, 14); }
    path(g, 'M-140 -300 C-140 -120 -20 -60 -14 0 C-20 60 -140 120 -140 300 L140 300 C140 120 20 60 14 0 C20 -60 140 -120 140 -300 Z', { fill: '#0a0d18', stroke: '#cfe0ff', lw: 8 }); g.save(); g.clip(new Path2D('M-134 -296 C-134 -120 -16 -60 -10 0 C-16 60 -134 120 -134 296 L134 296 C134 120 16 60 10 0 C16 -60 134 -120 134 -296 Z'));
    const a = lerp(-260, -10, k); poly(g, [[-140, a], [0, a + 26], [140, a], [140, 0], [-140, 0]], { fill: sand }); const b = lerp(296, 110, k); poly(g, [[-150, 300], [-150, b + 70], [0, b], [150, b + 70], [150, 300]], { fill: sand }); if (k < 1) { line(g, [[0, 0], [0, b]], '#ffd0a0', 7); for (let i = 0; i < 8; i++) circle(g, 8 * Math.sin(i * 3 + T * 20), ((T * 900 + i * 40) % 300) * (b / 300), 5, { fill: C.gold }); } g.restore(); path(g, 'M-104 -270 C-104 -190 -70 -130 -50 -100', { stroke: '#ffffff', lw: 7 }); }, { s });
}
/** Clawed hand, palm up, fingers to the top. */
export function claw(g, x, y, s, { color = C.red, dir = 1, grip = 0 } = {}) { g.save(); g.translate(x, y); g.scale(s * dir, s); const F = '#14060a', o = { fill: F, stroke: color, lw: 8 }; path(g, 'M-60 420 L-70 90 C-90 30 -60 0 0 0 C70 0 100 40 80 110 L64 420 Z', o); for (let i = 0; i < 4; i++) { const a = -0.55 + i * 0.32 + 0.35 * grip, x0 = -58 + i * 40, m = [x0 + Math.sin(a) * 110, 16 - Math.cos(a) * 110], e = [m[0] + Math.sin(a + 0.7 * grip + 0.15) * 90, m[1] - Math.cos(a + 0.7 * grip + 0.15) * 90], n = [e[0] + Math.sin(a + 1.1 * grip + 0.3) * 70, e[1] - Math.cos(a + 1.1 * grip + 0.3) * 70]; line(g, [[x0, 16], m, e], color, 46); line(g, [[x0, 16], m, e], F, 30); const p = Math.atan2(e[1] - n[1], e[0] - n[0]) + 1.5708; poly(g, [[e[0] + Math.cos(p) * 17, e[1] + Math.sin(p) * 17], n, [e[0] - Math.cos(p) * 17, e[1] - Math.sin(p) * 17]], { fill: STEEL, stroke: color, lw: 4 }); } g.restore(); }
export const crack = (g, pts, k, color, lw = 9) => { const n = Math.max(0, clamp(k) * (pts.length - 1)), p = pts.slice(0, Math.floor(n) + 1), i = Math.floor(n); if (i < pts.length - 1 && n > i) p.push([lerp(pts[i][0], pts[i + 1][0], n - i), lerp(pts[i][1], pts[i + 1][1], n - i)]); if (p.length > 1) { line(g, p, color, lw * 2.2); line(g, p, '#fff3b8', lw * 0.7); } };
