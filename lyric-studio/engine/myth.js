// Big mythic pieces for the neon look: dragon, medusa, judge, justitia, stadium, ball, wheel ...
import { W, H, HZ, C, clamp, lerp, mix, rng, at, poly, rect, circle, haze, type, bust } from './lib.js';
import { path, line, dimmed } from './parts.js';

export const SNAKE = '#4ddb6a', STEEL = '#c3cbe0', FIRE = '#ff5a10', PITCH = '#2fd07a';
const curve = (g, pts, c, lw) => { g.beginPath(); g.moveTo(...pts[0]); for (let i = 1; i < pts.length - 1; i++) g.quadraticCurveTo(...pts[i], (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); g.lineTo(...pts.at(-1)); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = c; g.lineWidth = lw; g.stroke(); };
export { curve };

/** Wet floor: mirrors what is already drawn above the horizon. */
export function wet(g, T, a = 0.4, y = HZ, h = 520) {
  const m = g.getTransform(), y0 = m.f + y * m.d, n = 80, st = h / n;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  for (let i = 0; i < n; i++) { const k = i / n, sy = y0 - (i + 1) * st * 1.25; if (sy < 0) break; g.globalAlpha = a * (1 - k) ** 1.4; g.drawImage(g.canvas, 0, sy, W, st, (3 + 16 * k) * Math.sin(i * 0.55 + T * 5), y0 + 4 + i * st, W, st + 1); }
  g.restore();
}
/** Flat lens streak. */
export function flare(g, x, y, w, color = '#9cc2ff', a = 0.8) { if (a <= 0) return; g.save(); g.globalCompositeOperation = 'lighter'; const f = g.createLinearGradient(x - w, 0, x + w, 0); f.addColorStop(0, 'transparent'); f.addColorStop(0.5, color); f.addColorStop(1, 'transparent'); g.fillStyle = f; for (const [h, b] of [[5, 1], [16, 0.35], [44, 0.12]]) { g.globalAlpha = clamp(a * b); g.fillRect(x - w, y - h / 2, 2 * w, h); } g.restore(); haze(g, x, y, w * 0.2, '#ffffff', a * 0.8); }
/** Turning circle of runes. */
export function runes(g, x, y, r, T, color = C.gold, { a = 0.7, tilt = 1, n = 18, seed = 5 } = {}) {
  g.save(); g.translate(x, y); g.scale(1, tilt); g.globalAlpha *= a;
  circle(g, 0, 0, r, { stroke: color, lw: 5 }); circle(g, 0, 0, r * 0.84, { stroke: color, lw: 3 }); circle(g, 0, 0, r * 0.6, { stroke: dimmed(color), lw: 3 });
  g.save(); g.rotate(T * 0.35); const q = rng(seed);
  for (let i = 0; i < n; i++) { g.save(); g.rotate((i / n) * 6.283); g.translate(0, -r * 0.92); const s = r * 0.05, u = q(), v = q(); line(g, [[0, -s], [0, s]], color, 4); line(g, [[0, -s], [u > 0.5 ? s : -s, -s * v]], color, 4); if (v > 0.35) line(g, [[0, s * (v - 0.4)], [u > 0.3 ? -s : s, s * u]], color, 4); if (u > 0.7) line(g, [[-s, s], [s, s]], color, 4); g.restore(); }
  g.restore(); g.rotate(-T * 0.22); for (const o of [0, 1]) poly(g, [0, 1, 2].map((i) => [Math.sin(i * 2.0944 + o * 1.0472) * r * 0.6, -Math.cos(i * 2.0944 + o * 1.0472) * r * 0.6]), { stroke: dimmed(color, 0.6), lw: 3 });
  for (let i = 0; i < 72; i++) { const p = i * 0.08727, l = i % 6 ? 0.025 : 0.06; line(g, [[Math.sin(p) * r * 0.84, -Math.cos(p) * r * 0.84], [Math.sin(p) * r * (0.84 - l), -Math.cos(p) * r * (0.84 - l)]], color, 2); }
  g.restore();
}

/** Dragon along f(k), k = 0 tail ... 1 head. */
export function dragon(g, f, T, { color = C.ice, w = 64, a = 1, jaw = 0.4, eye = C.gold, fill = '#070a12', n = 70 } = {}) {
  const p = Array.from({ length: n + 1 }, (_, i) => f(i / n)), L = [], R = [], N = [];
  for (let i = 0; i <= n; i++) { const [x0, y0] = p[Math.max(0, i - 1)], [x1, y1] = p[Math.min(n, i + 1)], d = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / d, ny = (x1 - x0) / d, k = i / n, ww = w * Math.min(1, 0.04 + 1.5 * k) * (1 - 0.35 * clamp((k - 0.8) / 0.2)); N.push([nx, ny, ww]); L.push([p[i][0] + nx * ww, p[i][1] + ny * ww]); R.push([p[i][0] - nx * ww, p[i][1] - ny * ww]); }
  const [hx, hy] = p[n], [bx, by] = p[n - 2], ang = Math.atan2(hy - by, hx - bx), flip = Math.cos(ang) < 0 ? -1 : 1, up = flip; // spikes on the upper side near the head
  g.save(); g.globalAlpha *= a;
  for (let i = 0; i <= n; i += 7) haze(g, ...p[i], w * 2.6, color, 0.16);
  for (let i = 3; i < n - 2; i += 2) { const [nx, ny, ww] = N[i], e = up > 0 ? R[i] : L[i], s = -up, o = up > 0 ? R : L; poly(g, [o[i - 1], [e[0] + nx * s * ww * 0.8 - (p[i + 1][0] - p[i][0]) * 1.4, e[1] + ny * s * ww * 0.8 - (p[i + 1][1] - p[i][1]) * 1.4], o[i + 1]], { fill, stroke: color, lw: 4 }); }
  poly(g, [...L, ...R.reverse()], { fill, stroke: color, lw: 7 }); R.reverse();
  for (let i = 4; i < n - 3; i += 2) { const [nx, ny, ww] = N[i], m = up > 0 ? 1 : -1; line(g, [[p[i][0] + nx * m * ww * 0.92, p[i][1] + ny * m * ww * 0.92], [p[i + 1][0] + nx * m * ww * 0.25, p[i + 1][1] + ny * m * ww * 0.25]], dimmed(color, 0.55), 4); if (i % 4 === 0) { g.beginPath(); g.arc(p[i][0] - nx * m * ww * 0.35, p[i][1] - ny * m * ww * 0.35, ww * 0.3, ang - 1.2, ang + 1.2); g.strokeStyle = dimmed(color, 0.4); g.lineWidth = 3; g.stroke(); } }
  for (const k of [0.42, 0.74]) { const i = Math.round(k * n), [nx, ny, ww] = N[i], m = up > 0 ? 1 : -1, q = [p[i][0] + nx * m * ww, p[i][1] + ny * m * ww], e = [q[0] + nx * m * ww * 1.1 + 14 * Math.sin(T * 5 + i), q[1] + ny * m * ww * 1.1]; line(g, [q, e], color, w * 0.36); line(g, [q, e], fill, w * 0.36 - 12); for (const s of [-0.6, 0, 0.6]) line(g, [e, [e[0] + (nx * m + s * ny) * w * 0.5, e[1] + (ny * m - s * nx) * w * 0.5]], color, 5); }
  g.translate(hx, hy); g.rotate(ang); g.scale((w / 52), (w / 52) * flip);
  for (let i = 0; i < 6; i++) { const y = -36 + i * 14; line(g, [[-20, y], [-80 - 8 * i, y - 26 + 14 * Math.sin(T * 7 + i)], [-140 - 12 * (i % 3), y - 10 + 26 * Math.sin(T * 6 + i * 1.3)]], dimmed(color, 0.8), 7); }
  for (const [o, l] of [[0, 1], [22, 0.7]]) path(g, `M${-6 + o} -40 C${-50 * l + o} -92 ${-120 * l + o} -104 ${-172 * l + o} -72 C${-120 * l + o} -84 ${-70 * l + o} -58 ${-28 + o} -26 Z`, { fill, stroke: color, lw: 5 });
  g.save(); g.translate(-6, 14); g.rotate(0.12 + jaw * 0.5); path(g, 'M-24 0 L60 6 L118 -2 L104 20 L30 34 L-26 22 Z', { fill, stroke: color, lw: 6 }); for (let i = 0; i < 5; i++) poly(g, [[36 + i * 15, 5], [42 + i * 15, -11], [48 + i * 15, 4]], { fill: C.white }); g.restore();
  path(g, 'M-34 20 C-52 -30 -14 -58 26 -52 L58 -34 L118 -30 C140 -26 146 -8 134 2 L62 10 L0 16 Z', { fill, stroke: color, lw: 7 }); for (let i = 0; i < 6; i++) poly(g, [[52 + i * 13, 8], [59 + i * 13, 24], [65 + i * 13, 6]], { fill: C.white });
  poly(g, [[14, -22], [52, -28], [40, -10], [20, -12]], { fill: eye }); haze(g, 34, -18, 90, eye, 1); circle(g, 124, -18, 5, { fill: color });
  for (const q of [0, 1]) curve(g, [[122, -2 + q * 14], [160, 30 + q * 20], [130 + 20 * Math.sin(T * 4), 84 + q * 26], [70 + 34 * Math.sin(T * 3 + q), 128 + q * 20]], color, 4);
  g.restore();
  const z = w / 52, m = [78, 26 + 14 * jaw]; // middle of the open mouth, for fire and the like
  return { mouth: [hx + Math.cos(ang) * m[0] * z - Math.sin(ang) * m[1] * z * flip, hy + Math.sin(ang) * m[0] * z + Math.cos(ang) * m[1] * z * flip], ang: ang + flip * 0.2 };
}

/** Woman with snakes for hair and dark glasses. */
export function medusa(g, x, y, s, T, { color = C.ice, glass = '#0b1020', eye = null, power = 1, shine = 0 } = {}) {
  at(g, x, y, () => {
    haze(g, 0, -120, 620, SNAKE, 0.3 * power);
    for (let i = 0; i < 15; i++) { const u = i / 14 - 0.5, a0 = u * 3.5, L = 330 + 90 * Math.cos(i * 2.4), pts = []; for (let k = 0; k <= 9; k++) { const q = k / 9, a = a0 + 0.55 * Math.sin(T * 2.6 + i * 1.9 + q * 4.2) * q + u * 0.7 * q; pts.push([Math.sin(a) * (110 + L * q), -70 - Math.cos(a) * (130 + L * q * 0.92)]); }
      curve(g, pts, SNAKE, 40 - 4 * (i % 3)); curve(g, pts, '#07110a', 27 - 4 * (i % 3)); for (let k = 2; k < 9; k += 1) circle(g, ...pts[k], 4, { fill: dimmed(SNAKE, 0.7) });
      const [e, d] = [pts[9], pts[8]], an = Math.atan2(e[1] - d[1], e[0] - d[0]); at(g, ...e, () => { path(g, 'M-16 -16 C10 -26 40 -14 48 0 C40 14 10 26 -16 16 Z', { fill: '#07110a', stroke: SNAKE, lw: 6 }); for (const q of [-1, 1]) circle(g, 16, q * 8, 4, { fill: C.gold }); haze(g, 16, 0, 40, C.gold, 0.8); const f = Math.sin(T * 13 + i * 2) > 0.1 ? 1 : 0; if (f) { line(g, [[48, 0], [72, 0]], C.red, 3); line(g, [[72, 0], [84, -8]], C.red, 3); line(g, [[72, 0], [84, 8]], C.red, 3); } }, { r: an }); }
    path(g, 'M-430 820 C-390 470 -250 420 -92 380 L-84 240 L84 240 L92 380 C250 420 390 470 430 820 Z', { fill: C.ink, stroke: color, lw: 9 }); path(g, 'M-250 470 L0 700 L250 470', { stroke: dimmed(color), lw: 5 });
    path(g, 'M-168 -90 C-176 60 -120 200 -34 262 C-12 276 12 276 34 262 C120 200 176 60 168 -90 C150 -220 -150 -220 -168 -90 Z', { fill: '#090c14', stroke: color, lw: 9 });
    path(g, 'M-160 -96 C-90 -168 90 -168 160 -96', { stroke: dimmed(SNAKE, 0.8), lw: 12 });
    for (const q of [-1, 1]) { path(g, `M${q * 14} -30 L${q * 160} -48 L${q * 150} 26 C${q * 126} 74 ${q * 44} 70 ${q * 24} 24 Z`, { fill: glass, stroke: C.gold, lw: 7 }); if (eye) { poly(g, [[q * 48, 12], [q * 122, -12], [q * 112, 26], [q * 62, 32]], { fill: eye }); haze(g, q * 84, 10, 130, eye, 1); } line(g, [[q * 40, 0], [q * 78, -24]], 'rgba(255,255,255,.75)', 6); line(g, [[q * 60, 10], [q * 92, -10]], 'rgba(255,255,255,.4)', 4); circle(g, q * 186, 96, 26, { stroke: C.gold, lw: 6 }); }
    line(g, [[-16, -26], [16, -26]], C.gold, 7); line(g, [[-6, 60], [-14, 112], [8, 116]], dimmed(color, 0.7), 5); path(g, 'M-48 172 C-24 154 -10 156 0 164 C10 156 24 154 48 172 C24 200 -24 200 -48 172 Z', { fill: '#3a0711', stroke: C.red, lw: 6 });
    if (shine > 0 && shine < 1) { g.save(); g.beginPath(); g.rect(-162, -50, 324, 120); g.clip(); const u = lerp(-260, 260, shine); poly(g, [[u, -60], [u + 50, -60], [u - 20, 90], [u - 70, 90]], { fill: 'rgba(255,255,255,.7)' }); g.restore(); }
  }, { s });
}

/** Demon with a judge's wig. open: 0..1 mouth. */
export function judge(g, x, y, s, T, { open = 0, color = C.red } = {}) {
  at(g, x, y, () => {
    haze(g, 0, -60, 700, color, 0.35 + 0.3 * open);
    for (const q of [-1, 1]) { path(g, `M${q * 96} -196 C${q * 150} -330 ${q * 300} -330 ${q * 330} -500 C${q * 400} -330 ${q * 330} -190 ${q * 196} -130 Z`, { fill: '#12060a', stroke: color, lw: 9 }); for (let i = 0; i < 4; i++) line(g, [[q * (150 + i * 42), -222 - i * 38], [q * (206 + i * 40), -166 - i * 52]], dimmed(color, 0.7), 5); }
    bust(g, 0, 0, 1, { color, eye: C.gold, glow: 1 + open, open: (h) => { path(h, `M-84 ${88 - 14 * open} L84 ${88 - 14 * open} L${66} ${112 + 62 * open} L-66 ${112 + 62 * open} Z`, { fill: '#2a0206', stroke: color, lw: 5 }); for (let i = 0; i < 7; i++) { poly(h, [[-78 + i * 22, 90 - 14 * open], [-67 + i * 22, 112 + 6 * open], [-56 + i * 22, 90 - 14 * open]], { fill: C.white }); if (open > 0.2) poly(h, [[-62 + i * 18, 111 + 62 * open], [-53 + i * 18, 92 + 50 * open], [-44 + i * 18, 111 + 62 * open]], { fill: C.white }); } } });
    const curl = (cx, cy, r, d) => { circle(g, cx, cy, r, { fill: '#11131c', stroke: '#dfe4f6', lw: 6 }); g.beginPath(); for (let i = 0; i <= 20; i++) { const a = i * 0.45, rr = r * 0.72 * (1 - i / 22); g.lineTo(cx + d * Math.cos(a) * rr, cy + Math.sin(a) * rr); } g.strokeStyle = '#8f97b3'; g.lineWidth = 4; g.stroke(); };
    for (let i = 0; i < 9; i++) { const a = -1.25 + i * 0.3125; curl(Math.sin(a) * 196, -Math.cos(a) * 236, 40, i < 4 ? 1 : -1); } for (const q of [-1, 1]) for (let i = 0; i < 7; i++) { curl(q * (212 + 6 * Math.sin(i * 1.4)), -120 + i * 70 + 5 * Math.sin(T * 9 + i) * open, 42, q); if (i > 2) curl(q * (286 + 4 * i), -70 + i * 70, 36, q); }
    path(g, 'M-60 300 L60 300 L96 560 L0 520 L-96 560 Z', { fill: '#e6ebfa', stroke: '#8f97b3', lw: 6 }); line(g, [[0, 310], [0, 520]], '#8f97b3', 5);
  }, { s });
}
export function gavel(g, x, y, s, r, color = C.gold) { at(g, x, y, () => { rect(g, -26, 60, 52, 560, { fill: '#150c06', stroke: color, lw: 8 }); for (let i = 0; i < 4; i++) line(g, [[-26, 160 + i * 110], [26, 180 + i * 110]], dimmed(color), 5); path(g, 'M-210 -84 L210 -84 L210 84 L-210 84 Z', { fill: '#1c1006', stroke: color, lw: 10 }); for (const q of [-1, 1]) { rect(g, q * 210 - 26, -100, 52, 200, { fill: '#241806', stroke: color, lw: 9 }); rect(g, q * 110 - 14, -84, 28, 168, { fill: dimmed(color, 0.5), stroke: color, lw: 5 }); } type(g, '§', 0, 6, 120, color); }, { s, r }); }

/** Statue of justice, y is the ground, about 1000 high. */
export function themis(g, x, y, s, T, { color = C.gold, tilt = 0, lit = 0 } = {}) {
  at(g, x, y, () => {
    haze(g, 0, -560, 620, color, 0.25 + 0.3 * lit);
    for (const [w, h, b] of [[230, 60, 0], [190, 50, 60], [160, 44, 110]]) rect(g, -w, -b - h, 2 * w, h, { fill: '#0d0b08', stroke: color, lw: 7 });
    const fold = dimmed(color, 0.5); path(g, 'M-120 -154 C-150 -330 -92 -480 -70 -560 L-84 -700 C-60 -730 60 -730 84 -700 L70 -560 C92 -480 150 -330 120 -154 Z', { fill: '#0d0b08', stroke: color, lw: 9 }); for (let i = -3; i <= 3; i++) path(g, `M${i * 18} -560 C${i * 22} -420 ${i * 36} -300 ${i * 32} -160`, { stroke: fold, lw: 5 }); path(g, 'M-74 -566 C-20 -540 30 -540 74 -570', { stroke: color, lw: 7 }); path(g, 'M-78 -690 C-20 -620 20 -600 72 -590', { stroke: fold, lw: 6 });
    const limb = (p, w = 40) => { line(g, p, color, w); line(g, p, '#0d0b08', w - 15); };
    limb([[82, -684], [176, -720], [214, -850]]); limb([[-82, -684], [-160, -590], [-150, -480]]);
    at(g, -150, -470, () => { poly(g, [[-9, 0], [9, 0], [12, 300], [0, 336], [-12, 300]], { fill: '#20242e', stroke: STEEL, lw: 5 }); rect(g, -44, -14, 88, 18, { fill: color }); circle(g, 0, -34, 13, { fill: color }); }, { r: 0.05 });
    path(g, 'M-58 -800 C-66 -900 66 -900 58 -800 C54 -740 24 -716 0 -714 C-24 -716 -54 -740 -58 -800 Z', { fill: '#0d0b08', stroke: color, lw: 8 }); circle(g, 0, -892, 32, { fill: '#0d0b08', stroke: color, lw: 7 }); rect(g, -62, -826, 124, 32, { fill: '#e6ebfa' }); path(g, `M-60 -810 C-110 -800 -130 ${-770 + 14 * Math.sin(T * 4)} -170 ${-780 + 20 * Math.sin(T * 4 + 1)}`, { stroke: '#e6ebfa', lw: 14 });
    at(g, 214, -866, () => { line(g, [[-150, 0], [150, 0]], color, 11); circle(g, 0, 0, 15, { fill: color }); for (const q of [-1, 1]) at(g, q * 150, 0, () => { for (const e of [-1, 1]) line(g, [[0, 0], [e * 56, 150]], fold, 4); path(g, 'M-68 150 C-56 196 56 196 68 150 Z', { fill: '#1c1503', stroke: color, lw: 7 }); }, { r: -tilt }); }, { r: tilt });
  }, { s });
}

/** Football stadium at night; the pitch starts at the horizon. */
export function stadium(g, T, { power = 1, color = C.ice, hop = 0, seed = 2, beams = 1 } = {}) {
  g.fillStyle = '#04050a'; g.fillRect(-300, -300, W + 600, H + 600); haze(g, 540, 1000, 900, color, 0.35 * power); const st = rng(seed + 9); for (let i = 0; i < 60; i++) { g.globalAlpha = 0.3 + 0.7 * Math.abs(Math.sin(T * 2 + i)); g.fillStyle = '#fff'; g.fillRect(st() * W, 400 + st() * 300, 3, 3); } g.globalAlpha = 1;
  const top = (j, x) => 760 + j * 150 + 90 * (1 - ((x - 540) / 720) ** 2) - (j === 0 ? 20 : 0), r = rng(seed);
  for (let j = 0; j < 4; j++) { const p = []; for (let i = 0; i <= 24; i++) { const x = -120 + i * 55; p.push([x, top(j, x)]); } poly(g, [...p, [1250, HZ], [-150, HZ]], { fill: ['#080a12', '#0a0d17', '#0c101c', '#0d1220'][j] }); curve(g, p, j ? dimmed(color, 0.75) : color, j ? 5 : 8);
    for (let i = 0; i < 230; i++) { const x = -40 + r() * 1160, d = 24 + r() * 118, y = top(j, x) + d, q = r(), b = hop * 9 * Math.abs(Math.sin(T * 9 + i)); if (y > HZ - 8) continue; g.fillStyle = q > 0.8 ? C.gold : q > 0.66 ? C.red : q > 0.5 ? '#6f8fd6' : '#27304d'; g.globalAlpha = 0.35 + 0.5 * r(); g.beginPath(); g.arc(x, y - b, 5.5, Math.PI, 0); g.fillRect(x - 5.5, y - b, 11, 7); g.fill(); if (Math.sin(T * 7 + i * 5.3 + j) > 0.985) { g.globalAlpha = 1; haze(g, x, y - b, 46, '#dfe9ff', 1); g.fillStyle = '#fff'; g.fillRect(x - 3, y - b - 3, 6, 6); } } g.globalAlpha = 1; }
  for (let i = 0; i < 9; i++) { const x = 20 + i * 130; rect(g, x - 56, HZ - 50, 112, 44, { fill: '#0c0f18', stroke: i % 2 ? C.gold : color, lw: 4 }); type(g, i % 2 ? '★ 10 ★' : 'TOR TOR', x, HZ - 27, 24, i % 2 ? C.gold : '#9cc2ff'); }
  for (const [x, q] of [[90, 1], [990, -1]]) { line(g, [[x, 640], [x, 900]], '#3a4260', 12); for (let i = 0; i < 6; i++) line(g, [[x - 14, 660 + i * 40], [x + 14, 700 + i * 40]], '#3a4260', 4); rect(g, x - 96, 520, 192, 124, { fill: '#0a0d16', stroke: '#6b769c', lw: 6 }); for (let i = 0; i < 5; i++) for (let k = 0; k < 3; k++) circle(g, x - 72 + i * 36, 545 + k * 37, 13, { fill: mix('#20263a', '#ffffff', power) }); haze(g, x, 582, 330, '#dbe7ff', 0.75 * power); if (beams) { g.save(); g.globalCompositeOperation = 'lighter'; for (const o of [0, 1]) { const f = g.createLinearGradient(x, 582, x + q * 520, 1500); f.addColorStop(0, `rgba(190,214,255,${0.24 * power})`); f.addColorStop(1, 'rgba(190,214,255,0)'); const sw = 60 * Math.sin(T * 1.4 + o * 2); poly(g, [[x - 30, 600], [x + 30, 600], [x + q * (420 + o * 380) + sw + 120, 1650], [x + q * (420 + o * 380) + sw - 120, 1650]], { fill: f }); } g.restore(); } }
  for (let i = 0; i < 12; i++) { const a = HZ + 620 * (i / 12) ** 1.7, b = HZ + 620 * ((i + 1) / 12) ** 1.7; g.fillStyle = i % 2 ? '#04150d' : '#062014'; g.fillRect(-300, a, W + 600, b - a + 1); } haze(g, 540, HZ + 90, 620, PITCH, 0.2 * power); line(g, [[-300, HZ], [W + 300, HZ]], PITCH, 6);
  g.save(); g.globalAlpha = 0.55; g.strokeStyle = '#d9ffe9'; g.lineWidth = 5; g.beginPath(); g.ellipse(540, HZ + 210, 420, 96, 0, 0, 7); g.stroke(); line(g, [[-300, HZ + 210], [W + 300, HZ + 210]], '#d9ffe9', 5); g.restore();
}

const ICO = []; for (const a of [-1, 1]) for (const b of [-1.618, 1.618]) ICO.push([0, a, b], [a, b, 0], [b, 0, a]);
/** Football, turned by rx, ry. */
export function ball(g, x, y, r, rx, ry, { color = C.white, glow = 0.5 } = {}) {
  const nrm = (v) => { const d = Math.hypot(...v); return v.map((q) => q / d); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const rot = ([a, b, c]) => { const y1 = b * Math.cos(rx) - c * Math.sin(rx), z1 = b * Math.sin(rx) + c * Math.cos(rx); return [a * Math.cos(ry) + z1 * Math.sin(ry), y1, -a * Math.sin(ry) + z1 * Math.cos(ry)]; };
  if (glow) haze(g, x, y, r * 2.4, color === C.white ? '#9cc2ff' : color, glow);
  g.save(); g.translate(x, y); circle(g, 0, 0, r, { fill: '#0e111b' }); g.save(); g.beginPath(); g.arc(0, 0, r, 0, 7); g.clip();
  for (const v0 of ICO) { const v = nrm(v0), u = nrm(cr(v, Math.abs(v[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), w = cr(v, u), near = nrm(ICO.filter((o) => o !== v0).map((o) => nrm(o)).sort((p, q) => q[0] * v[0] + q[1] * v[1] + q[2] * v[2] - p[0] * v[0] - p[1] * v[1] - p[2] * v[2])[0].map((q, i) => q - v[i])), a0 = Math.atan2(near.reduce((s, q, i) => s + q * w[i], 0), near.reduce((s, q, i) => s + q * u[i], 0));
    const P = (k, d) => rot(nrm(v.map((q, i) => q + d * (Math.cos(a0 + k * 1.2566) * u[i] + Math.sin(a0 + k * 1.2566) * w[i])))), pent = [0, 1, 2, 3, 4].map((k) => P(k, 0.36)); if (rot(v)[2] < -0.1) continue;
    poly(g, pent.map((q) => [q[0] * r, q[1] * r]), { fill: mix('#2a3147', '#f2f5ff', color === C.white ? 0.9 : 0.55), stroke: color, lw: r * 0.035 }); for (let k = 0; k < 5; k++) { const e = P(k, 0.62); line(g, [[pent[k][0] * r, pent[k][1] * r], [e[0] * r, e[1] * r]], color, r * 0.035); } }
  const sh = g.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r); sh.addColorStop(0, 'rgba(255,255,255,.14)'); sh.addColorStop(0.6, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,.7)'); g.fillStyle = sh; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); circle(g, 0, 0, r, { stroke: color, lw: Math.max(3, r * 0.06) }); g.restore();
}
/** Goal, y is the ground. hit bulges the net at bx,by; tear rips it open. */
export function goal(g, x, y, s, { hit = 0, bx = 0, by = -200, tear = 0 } = {}) {
  at(g, x, y, () => {
    const nx = 24, ny = 12, P = (i, j) => { let a = -430 + (i * 860) / nx, b = -400 + (j * 400) / ny; const dx = a - bx, dy = b - by, d = Math.hypot(dx, dy) || 1, p = hit * 95 * Math.exp(-((d / 170) ** 2)) + tear * 210 * Math.exp(-((d / 210) ** 2)); return [a + (dx / d) * p, b + (dy / d) * p + 14 * Math.sin((i / nx) * Math.PI), d]; };
    for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) { const a = P(i, j); for (const [u, v] of [[1, 0], [0, 1]]) { if (i + u > nx || j + v > ny) continue; const b = P(i + u, j + v); if (tear && (a[2] < 120 * tear || b[2] < 120 * tear)) continue; line(g, [a, b], 'rgba(205,220,255,.55)', 3.5); } }
    line(g, [[-430, 0], [-430, -400], [430, -400], [430, 0]], C.white, 22); line(g, [[-430, 0], [-430, -400], [430, -400], [430, 0]], '#c9d6ff', 8); haze(g, 0, -400, 460, '#9cc2ff', 0.25);
  }, { s });
}
/** Alloy wheel. hot: glowing brake disc. */
export function wheel(g, x, y, r, a, { color = C.gold, hot = 0, blur = 0, label = '22' } = {}) {
  g.save(); g.translate(x, y); haze(g, 0, 0, r * 1.7, color, 0.35); circle(g, 0, 0, r, { fill: '#07070a', stroke: '#4a4c5c', lw: r * 0.03 });
  for (let i = 0; i < 60; i++) { const q = i * 0.10472 + a; line(g, [[Math.cos(q) * r * 0.985, Math.sin(q) * r * 0.985], [Math.cos(q + 0.05) * r * 0.9, Math.sin(q + 0.05) * r * 0.9]], '#33343f', r * 0.012); }
  circle(g, 0, 0, r * 0.8, { fill: '#050507', stroke: color, lw: r * 0.035 }); circle(g, 0, 0, r * 0.75, { stroke: dimmed(color), lw: r * 0.012 });
  circle(g, 0, 0, r * 0.56, { fill: mix('#15161d', '#b02a08', hot), stroke: mix('#5b5f73', '#ff9a30', hot), lw: r * 0.015 }); if (hot) haze(g, 0, 0, r * 0.8, FIRE, 0.8 * hot); for (let i = 0; i < 24; i++) { const q = i * 0.2618 + a; circle(g, Math.cos(q) * r * (0.4 + 0.1 * (i % 2)), Math.sin(q) * r * (0.4 + 0.1 * (i % 2)), r * 0.013, { fill: '#050507' }); }
  g.beginPath(); g.arc(0, 0, r * 0.52, -0.55, 0.55); g.lineWidth = r * 0.16; g.strokeStyle = C.red; g.stroke(); g.lineWidth = r * 0.12; g.strokeStyle = '#4a0710'; g.stroke();
  const copies = blur ? 5 : 1; for (let c = 0; c < copies; c++) { g.save(); g.globalAlpha *= blur ? 0.42 : 1; g.rotate(a - c * 0.05 * blur); for (let i = 0; i < 10; i++) { g.save(); g.rotate(i * 0.62832); poly(g, [[r * 0.13, -r * 0.05], [r * 0.5, -r * 0.028], [r * 0.78, -r * 0.1], [r * 0.78, -r * 0.045], [r * 0.56, 0], [r * 0.78, r * 0.045], [r * 0.78, r * 0.1], [r * 0.5, r * 0.028], [r * 0.13, r * 0.05]], { fill: '#1b1c25', stroke: i % 2 ? STEEL : color, lw: r * 0.012 }); g.restore(); } g.restore(); }
  g.save(); g.rotate(a); circle(g, 0, 0, r * 0.17, { fill: '#0b0b10', stroke: color, lw: r * 0.02 }); for (let i = 0; i < 5; i++) circle(g, Math.cos(i * 1.2566) * r * 0.115, Math.sin(i * 1.2566) * r * 0.115, r * 0.018, { fill: STEEL }); g.restore(); type(g, label, 0, r * 0.012, r * 0.13, color);
  for (const [t, q] of [['22 ZOLL', -1.5708], ['XXL · 22 ZOLL', 1.5708]]) { g.save(); g.rotate(q); g.translate(r * 0.865, 0); g.rotate(1.5708); type(g, t, 0, 0, r * 0.075, '#8d91a8', { sp: 6 }); g.restore(); }
  g.restore();
}
export function bill(g, s, r, value, color, flip = 1) { g.save(); g.rotate(r); g.scale(s * flip, s); rect(g, -92, -48, 184, 96, { fill: mix('#0a0a0e', color, 0.22), stroke: color, lw: 6 }); rect(g, -80, -37, 160, 74, { stroke: mix('#0a0a0e', color, 0.6), lw: 3 }); g.beginPath(); g.arc(18, 22, 26, Math.PI, 0); g.strokeStyle = color; g.lineWidth = 6; g.stroke(); line(g, [[-14, 24], [50, 24]], color, 4); type(g, value, -46, -10, 38, C.white); type(g, '€', 62, -20, 24, color); for (let i = 0; i < 5; i++) circle(g, -66 + i * 11, 24, 2.5, { fill: color }); g.restore(); }
export function coin(g, x, y, r, a, color = C.gold) { const w = Math.abs(Math.cos(a)); g.save(); g.translate(x, y); g.scale(Math.max(0.12, w), 1); circle(g, 0, 0, r, { fill: '#2a1d03', stroke: color, lw: r * 0.16 }); if (w > 0.4) { circle(g, 0, 0, r * 0.68, { stroke: dimmed(color, 0.7), lw: r * 0.07 }); type(g, '€', 0, r * 0.06, r, color); } g.restore(); }
export function padlock(g, x, y, s, shut = 1, color = C.gold) { at(g, x, y, () => { path(g, `M-66 -20 L-66 ${-90 - 40 * (1 - shut)} C-66 ${-190 - 40 * (1 - shut)} 66 ${-190 - 40 * (1 - shut)} 66 ${-90 - 40 * (1 - shut)} L66 ${shut > 0.9 ? -20 : -70}`, { stroke: STEEL, lw: 26 }); rect(g, -110, -24, 220, 180, { fill: '#1c1503', stroke: color, lw: 11 }); for (const q of [-1, 1]) for (const e of [0, 1]) circle(g, q * 88, 0 + e * 132, 7, { fill: color }); circle(g, 0, 50, 24, { fill: color }); poly(g, [[-9, 56], [9, 56], [17, 112], [-17, 112]], { fill: color }); }, { s }); }
/** Chain between two points. */
export function chain(g, x0, y0, x1, y1, { color = STEEL, s = 1, sag = 0 } = {}) { const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.round(L / (52 * s))), a = Math.atan2(y1 - y0, x1 - x0); for (let i = 0; i <= n; i++) { const k = i / n; at(g, lerp(x0, x1, k), lerp(y0, y1, k) + sag * Math.sin(k * Math.PI), () => { g.beginPath(); g.ellipse(0, 0, 36 * s, (i % 2 ? 8 : 20) * s, 0, 0, 7); g.strokeStyle = '#05060a'; g.lineWidth = 18 * s; g.stroke(); g.strokeStyle = color; g.lineWidth = 10 * s; g.stroke(); }, { r: a }); } }
