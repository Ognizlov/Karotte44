// Bigger building blocks for the neon look: cars, fire, trophy, watch, snakes ...
import { W, H, HZ, C, clamp, lerp, cue, mix, rng, at, poly, rect, circle, haze, type } from './lib.js';

export const shake = (t, a, amp = 22, dur = 0.3) => (t < a || t > a + dur ? 0 : amp * Math.sin((t - a) * 90) * (1 - (t - a) / dur));
export const path = (g, d, { fill, stroke, lw = 7 } = {}) => { const p = new Path2D(d); g.lineJoin = g.lineCap = 'round'; if (fill) { g.fillStyle = fill; g.fill(p); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(p); } };
export const line = (g, pts, stroke, lw = 6) => poly(g, pts, { stroke, lw, close: false });
export const dimmed = (c, k = 0.45) => mix('#08080b', c, k);

/** Markup for a line: words from text.js, row sizes like "2/2|3", coloured word numbers. */
export function markup(words, lay, hot = {}) {
  let i = 0;
  return lay.split('|').map((p) => p.split('/').map((n) => Array.from({ length: Number(n) }, () => { const k = i++, c = Object.keys(hot).find((q) => hot[q].includes(k)); return (c ? `${c}:` : '') + words[k]; }).join(' ')).join(' / ')).join(' | ');
}

export function fire(g, x, y, w, h, T, { n = 9, seed = 8, a = 1 } = {}) {
  g.save(); g.globalAlpha *= a;
  haze(g, x, y - h * 0.4, Math.max(w, h) * 1.1, '#ff5a10', 0.55);
  for (const [c, q] of [['#b80f1c', 1], ['#ff5a10', 0.72], [C.gold, 0.42]]) {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const u = n > 1 ? i / (n - 1) - 0.5 : 0, cx = x + u * w * 0.86, sp = 6 + r() * 6, ph = r() * 6;
      const hh = h * q * (0.55 + 0.45 * r()) * (0.82 + 0.25 * Math.sin(T * sp + ph)) * (1 - 0.9 * u * u), b = (w / n) * (0.5 + 0.5 * q), s = 0.14 * h * q * Math.sin(T * sp * 0.8 + ph);
      g.beginPath(); g.moveTo(cx - b, y); g.bezierCurveTo(cx - b, y - hh * 0.45, cx - b * 0.1 + s, y - hh * 0.55, cx + s, y - hh); g.bezierCurveTo(cx + b * 0.4 + s, y - hh * 0.5, cx + b, y - hh * 0.4, cx + b, y); g.fillStyle = c; g.fill();
    }
  }
  g.restore();
}
export function note(g, s = 1, r = 0, burn = 0) {
  g.save(); g.rotate(r); g.scale(s, s);
  rect(g, -70, -36, 140, 72, { fill: mix('#12301f', '#1a0a05', burn), stroke: mix('#58e08c', '#ff5a10', burn), lw: 5 });
  circle(g, 0, 0, 20, { stroke: mix('#58e08c', '#ff5a10', burn), lw: 4 }); type(g, '€', 0, 2, 28, mix('#c9ffdc', '#ffd08a', burn));
  for (const q of [-1, 1]) type(g, '100', q * 46, 20 * q, 18, mix('#c9ffdc', '#ffd08a', burn));
  g.restore();
}
/** Long black limousine from the side; x,y is the middle on the ground. */
export function car(g, x, y, s, { color = C.red, T = 0, roll = 6, heads = 3, eyes = C.white, beam = 1, police = 0, dir = 1, r = 0 } = {}) {
  at(g, x, y, () => {
    haze(g, 0, 6, 380, color, 0.25);
    if (beam) { g.save(); const f = g.createLinearGradient(330, 0, 1100, 0); f.addColorStop(0, 'rgba(255,244,205,.6)'); f.addColorStop(1, 'rgba(255,244,205,0)'); poly(g, [[338, -104], [1100, -210], [1100, 30], [338, -80]], { fill: f }); g.restore(); }
    path(g, 'M-350 -58 C-356 -112 -340 -132 -262 -140 L-196 -146 C-140 -204 -92 -222 -10 -222 C74 -222 118 -196 170 -146 C262 -138 332 -122 346 -84 L350 -46 L-346 -42 Z', { fill: '#09090d', stroke: color, lw: 8 });
    path(g, 'M-168 -146 C-122 -190 -84 -204 -14 -204 L-14 -146 Z M4 -204 C66 -204 100 -186 142 -146 L4 -146 Z', { fill: '#11131b', stroke: dimmed(color, 0.6), lw: 4 });
    for (let i = 0; i < heads; i++) { const hx = [-108, -46, 66][i]; g.beginPath(); g.moveTo(hx - 24, -148); g.bezierCurveTo(hx - 26, -196, hx + 26, -196, hx + 24, -148); g.fillStyle = '#020203'; g.fill(); g.strokeStyle = color; g.lineWidth = 3; g.stroke(); poly(g, [[hx + 5, -170], [hx + 17, -174], [hx + 15, -167]], { fill: eyes }); }
    line(g, [[-338, -98], [330, -98]], dimmed(color, 0.6), 3); line(g, [[-6, -146], [-8, -48]], dimmed(color, 0.5), 3);
    if (police) { rect(g, -200, -96, 290, 40, { fill: '#dfe8ff' }); type(g, 'POLIZEI', -55, -74, 34, '#0b1a44', { sp: 4 }); const b = Math.sin(T * 26 + police * 2) > 0; rect(g, -46, -240, 78, 20, { fill: b ? '#9cc2ff' : '#23407f' }); haze(g, -8, -236, b ? 360 : 120, C.ice, b ? 1 : 0.4); }
    rect(g, 318, -108, 24, 24, { fill: '#fff6d8' }); haze(g, 332, -96, 110, '#fff0c0', 0.9); rect(g, -348, -112, 18, 34, { fill: C.red }); haze(g, -342, -96, 110, C.red, 0.9);
    for (const w of [-214, 222]) { circle(g, w, -46, 56, { fill: '#050507', stroke: color, lw: 7 }); circle(g, w, -46, 35, { stroke: '#9a9aac', lw: 4 }); for (let i = 0; i < 5; i++) { const a = T * roll + i * 1.2566; line(g, [[w, -46], [w + 33 * Math.cos(a), -46 + 33 * Math.sin(a)]], '#9a9aac', 5); } }
  }, { s, sx: dir, r });
}
/** Same car head-on; y is the ground. */
export function front(g, x, y, s, { color = C.red, on = 1, heads = 3, plate = '' } = {}) {
  at(g, x, y, () => {
    path(g, 'M-190 -250 C-160 -388 -128 -410 0 -410 C128 -410 160 -388 190 -250 Z', { fill: '#0b0c12', stroke: color, lw: 7 });
    for (let i = 0; i < heads; i++) { const hx = [-88, 88, 0][i], hy = i === 2 ? -262 : -252; g.beginPath(); g.moveTo(hx - 40, hy); g.bezierCurveTo(hx - 42, hy - 104, hx + 42, hy - 104, hx + 40, hy); g.fillStyle = '#010102'; g.fill(); g.strokeStyle = dimmed(color, 0.7); g.lineWidth = 3; g.stroke(); for (const q of [-1, 1]) poly(g, [[hx + q * 6, hy - 42], [hx + q * 22, hy - 49], [hx + q * 20, hy - 39]], { fill: C.white }); }
    path(g, 'M-262 -70 C-276 -190 -250 -240 -196 -252 L196 -252 C250 -240 276 -190 262 -70 Z', { fill: '#08080c', stroke: color, lw: 9 });
    path(g, 'M-96 -190 L96 -190 L80 -104 L-80 -104 Z', { fill: '#030304', stroke: '#8d8d9d', lw: 5 }); for (let i = 1; i < 4; i++) line(g, [[-92 + i * 3, -190 + i * 21], [92 - i * 3, -190 + i * 21]], '#5b5b69', 4);
    if (plate) { rect(g, -74, -92, 148, 34, { fill: '#e9e9ef' }); type(g, plate, 0, -74, 28, '#0a0a0a'); }
    for (const q of [-1, 1]) { rect(g, q * 210 - 46, -40, 92, 42, { fill: '#050507', stroke: dimmed(color), lw: 4 }); poly(g, [[q * 122, -186], [q * 238, -206], [q * 246, -152], [q * 134, -146]], { fill: mix('#30302a', '#fffbe8', on) }); if (on) { haze(g, q * 186, -174, 330, '#fff0c0', 0.75 * on); haze(g, q * 186, -174, 120, '#ffffff', on); } }
  }, { s });
}
export function trophy(g, s = 1, color = C.gold) {
  g.save(); g.scale(s, s);
  for (const q of [-1, 1]) path(g, `M${q * 86} -150 C${q * 176} -160 ${q * 160} -30 ${q * 56} -20`, { stroke: color, lw: 12 });
  path(g, 'M-100 -190 L100 -190 C98 -60 66 -10 22 18 L22 84 L64 100 L64 126 L-64 126 L-64 100 L-22 84 L-22 18 C-66 -10 -98 -60 -100 -190 Z', { fill: '#1c1503', stroke: color, lw: 8 });
  path(g, 'M-64 -166 C-62 -90 -46 -46 -26 -22', { stroke: '#fff3b0', lw: 8 });
  rect(g, -92, 126, 184, 62, { fill: '#0d0d11', stroke: color, lw: 7 }); g.restore();
}
export function watch(g, s = 1, T = 0, color = C.gold) {
  g.save(); g.scale(s, s);
  for (const q of [-1, 1]) for (let i = 0; i < 4; i++) { const w = 74 - i * 7; rect(g, -w, q > 0 ? 146 + i * 46 : -146 - (i + 1) * 46, 2 * w, 42, { fill: '#17130a', stroke: color, lw: 5 }); line(g, [[-w * 0.35, (q > 0 ? 150 : -188) + q * i * 46], [-w * 0.35, (q > 0 ? 184 : -150) + q * i * 46]], dimmed(color), 3); line(g, [[w * 0.35, (q > 0 ? 150 : -188) + q * i * 46], [w * 0.35, (q > 0 ? 184 : -150) + q * i * 46]], dimmed(color), 3); }
  circle(g, 0, 0, 158, { fill: '#17130a', stroke: color, lw: 9 }); rect(g, 154, -16, 24, 32, { fill: color }); circle(g, 0, 0, 126, { fill: '#06070c', stroke: color, lw: 5 });
  for (let i = 0; i < 60; i++) { const a = i * 0.10472, l = i % 5 ? 6 : 20; line(g, [[Math.sin(a) * 118, -Math.cos(a) * 118], [Math.sin(a) * (118 - l), -Math.cos(a) * (118 - l)]], i % 5 ? '#6f6f80' : C.white, i % 5 ? 2 : 5); }
  const hand = (a, l, w, c) => line(g, [[0, 0], [Math.sin(a) * l, -Math.cos(a) * l]], c, w); hand(5.24 + T / 60, 62, 10, C.white); hand(1.05 + T / 8, 92, 7, C.white); hand(T * 2.2, 104, 3, C.red); circle(g, 0, 0, 9, { fill: color }); g.restore();
}
export function gem(g, s = 1, color = '#bfe4ff') { g.save(); g.scale(s, s); poly(g, [[-90, -26], [-50, -74], [50, -74], [90, -26], [0, 90]], { fill: '#0c1826', stroke: color, lw: 6 }); line(g, [[-90, -26], [90, -26]], color, 4); line(g, [[-50, -74], [-28, -26], [0, 90], [28, -26], [50, -74]], color, 4); line(g, [[-28, -26], [0, -74], [28, -26]], color, 4); g.restore(); }
export function glint(g, x, y, r, k, c = C.white) { if (k <= 0 || k >= 1) return; const s = r * Math.sin(k * Math.PI); at(g, x, y, () => { poly(g, [[0, -s], [s * 0.1, -s * 0.1], [s, 0], [s * 0.1, s * 0.1], [0, s], [-s * 0.1, s * 0.1], [-s, 0], [-s * 0.1, -s * 0.1]], { fill: c }); haze(g, 0, 0, s * 1.2, c, 0.7); }, { r: k * 0.8 }); }
export function snake(g, x, y, s, T, { color = '#4ddb6a', dir = 1, rise = 1, strike = 0 } = {}) {
  at(g, x, y, () => {
    const pts = []; for (let i = 0; i <= 46; i++) { const k = i / 46, up = clamp((k - 0.4) / 0.6); pts.push([-330 + 330 * k + strike * 190 * up ** 2 + 54 * Math.sin(up * 5.2 + T * 2.2) * up * (1 - 0.6 * up), -26 * Math.max(0, Math.sin(k * 18 + T * 5)) * (1 - up) - 420 * rise * up ** 1.25]); }
    const seg = (w, c) => { for (let i = 1; i < pts.length; i++) line(g, [pts[i - 1], pts[i]], c, w * (0.35 + 0.65 * Math.min(1, i / 16))); };
    seg(58, color); seg(44, '#071009'); for (let i = 6; i < 44; i += 3) line(g, [[pts[i][0] - 12, pts[i][1] - 5], [pts[i][0] + 12, pts[i][1] + 5]], dimmed(color, 0.5), 4);
    const [hx, hy] = pts[46];
    path(g, `M${hx - 34} ${hy + 12} C${hx - 44} ${hy - 46} ${hx + 20} ${hy - 58} ${hx + 92} ${hy - 18} L${hx + 40} ${hy - 2} L${hx + 84} ${hy + 26 + 16 * strike} C${hx + 30} ${hy + 46} ${hx - 14} ${hy + 42} ${hx - 34} ${hy + 12} Z`, { fill: '#071009', stroke: color, lw: 7 });
    poly(g, [[hx + 8, hy - 26], [hx + 34, hy - 28], [hx + 26, hy - 14]], { fill: C.gold }); haze(g, hx + 22, hy - 22, 60, C.gold, 0.9);
    line(g, [[hx + 72, hy - 14], [hx + 66, hy + 8]], C.white, 5); const f = Math.sin(T * 24) > 0 ? 1 : 0.5; line(g, [[hx + 50, hy + 2], [hx + 50 + 80 * f, hy + 4]], C.red, 4); line(g, [[hx + 50 + 80 * f, hy + 4], [hx + 74 + 80 * f, hy - 10]], C.red, 3); line(g, [[hx + 50 + 80 * f, hy + 4], [hx + 74 + 80 * f, hy + 16]], C.red, 3);
  }, { s, sx: dir });
}
export function eagle(g, x, y, s, T, color = C.gold) {
  const f = Math.sin(T * 7) * 90;
  at(g, x, y, () => { for (const q of [-1, 1]) { path(g, `M${q * 20} -10 C${q * 120} ${-90 - f} ${q * 230} ${-100 - f} ${q * 370} ${-20 - f * 1.3} L${q * 320} ${2 - f} L${q * 300} ${36 - f * 0.8} L${q * 250} ${20 - f * 0.7} L${q * 220} ${60 - f * 0.5} L${q * 160} ${40 - f * 0.3} C${q * 110} 64 ${q * 60} 60 ${q * 20} 50 Z`, { fill: '#0c0a06', stroke: color, lw: 7 }); } path(g, 'M-24 -20 C-26 -66 26 -66 24 -20 L22 60 L44 130 L0 112 L-44 130 L-22 60 Z', { fill: '#0c0a06', stroke: color, lw: 7 }); poly(g, [[-8, -40], [8, -40], [0, -14]], { fill: color }); }, { s });
}
export function bolt(g, x, y0, y1, t, seed = 1, c = '#dfe9ff') { if (t < 0 || t > 0.22) return; const r = rng(seed), p = [[x, y0]]; for (let i = 1; i <= 9; i++) p.push([x + (r() - 0.5) * 190, lerp(y0, y1, i / 9)]); g.globalAlpha = 1 - t / 0.22; line(g, p, c, 10); line(g, [p[4], [p[4][0] + 150, p[4][1] + 130], [p[4][0] + 120, p[4][1] + 250]], c, 5); haze(g, x, (y0 + y1) / 2, 700, C.ice, 0.8); g.globalAlpha = 1; }
export function smoke(g, x, y, T, { n = 16, h = 600, w = 150, a = 0.2, color = '#aab4cc' } = {}) { const r = rng(21); for (let i = 0; i < n; i++) { const q = (T * 0.32 + r()) % 1, s = 26 + 130 * q; haze(g, x + (r() - 0.3) * w * q * 2 + 40 * Math.sin(T * 1.6 + i), y - h * q, s, color, a * (1 - q)); } }
export function mountain(g, pts, color, cap = 0.3) { poly(g, pts, { fill: '#0a0a10', stroke: color, lw: 7 }); const i = pts.reduce((m, p, k) => (p[1] < pts[m][1] ? k : m), 0), [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]]; if (!a || !c) return; const L = [lerp(b[0], a[0], cap), lerp(b[1], a[1], cap)], R = [lerp(b[0], c[0], cap), lerp(b[1], c[1], cap)]; poly(g, [b, R, [lerp(R[0], L[0], 0.28), R[1] - 30], [lerp(R[0], L[0], 0.5), R[1] + 34], [lerp(R[0], L[0], 0.74), R[1] - 20], L], { fill: '#e6ebfa' }); }
export function spot(g, x0, y0, x1, y1, w, color, a = 0.35) { g.save(); const f = g.createLinearGradient(x0, y0, x1, y1); f.addColorStop(0, color); f.addColorStop(1, 'transparent'); g.globalAlpha *= a; poly(g, [[x0 - 12, y0], [x0 + 12, y0], [x1 + w, y1], [x1 - w, y1]], { fill: f }); g.restore(); }
export { W, H, HZ };
