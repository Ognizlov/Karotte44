// Solid objects for style 2 (see studio.js).
import { clamp, lerp, out, rng, at, circle, poly } from './lib.js';
import { S, ramp, gold, steel, slab, word, glow, rough, sheen } from './studio.js';

const made = {};
/** Picture that is drawn once and then only copied. */
export function sprite(key, w, h, draw) { if (!made[key]) { const c = Object.assign(document.createElement('canvas'), { width: w, height: h }); draw(c.getContext('2d')); made[key] = c; } return made[key]; }
const shape = (g, pts, fill) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fillStyle = fill; g.fill(); };
export const screw = (g, x, y, r = 13, a = 0.6) => { circle(g, x + 1, y + 3, r + 2, { fill: 'rgba(0,0,0,.6)' }); circle(g, x, y, r, { fill: ramp(g, x - r, y - r, x + r, y + r, ['#c9ccd4', '#4c4f58']) }); at(g, x, y, () => { g.fillStyle = '#17181c'; g.fillRect(-r * 0.7, -r * 0.13, r * 1.4, r * 0.26); }, { r: a }); };

/** One flat gold link, 100 long. */
const link = () => sprite('link', 260, 200, (q) => {
  q.translate(130, 100); q.scale(2, 2); q.rotate(-0.42);
  const ring = (w, c) => { q.beginPath(); q.ellipse(0, 0, 37, 22, 0, 0, 7); q.lineWidth = w; q.strokeStyle = c; q.stroke(); };
  ring(23, '#2c1a02'); ring(19, ramp(q, -40, -26, 40, 26, ['#fff0b4', '#e2ae3c', '#8a5a12', '#f3cd6c', '#a06c18'])); 
  q.beginPath(); q.ellipse(0, -1, 40, 25, 0, 3.5, 5.6); q.lineWidth = 4; q.lineCap = 'round'; q.strokeStyle = 'rgba(255,252,232,.9)'; q.stroke();
  q.beginPath(); q.ellipse(0, 0, 34, 18, 0, 0.5, 2.4); q.lineWidth = 3; q.strokeStyle = 'rgba(70,40,2,.55)'; q.stroke();
});
const shade = () => sprite('shade', 260, 200, (q) => { q.filter = 'blur(9px)'; q.globalCompositeOperation = 'source-over'; q.translate(130, 100); q.scale(2, 2); q.rotate(-0.42); q.beginPath(); q.ellipse(0, 0, 37, 22, 0, 0, 7); q.lineWidth = 23; q.strokeStyle = 'rgba(0,0,0,.75)'; q.stroke(); });
/** Gold chain along a curve p(u), u 0..1. */
export function chain(g, p, { s = 1, len = 0, drop = 16, step = 47 } = {}) {
  const N = 220, pts = Array.from({ length: N + 1 }, (_, i) => p(i / N)), acc = [0]; for (let i = 1; i <= N; i++) acc.push(acc[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const n = len || Math.round(acc[N] / (step * s)), put = []; let j = 1;
  for (let i = 0; i <= n; i++) { const d = (acc[N] * i) / n; while (j < N && acc[j] < d) j++; const k = (d - acc[j - 1]) / (acc[j] - acc[j - 1] || 1); put.push([lerp(pts[j - 1][0], pts[j][0], k), lerp(pts[j - 1][1], pts[j][1], k), Math.atan2(pts[j][1] - pts[j - 1][1], pts[j][0] - pts[j - 1][0])]); }
  for (const [im, o] of [[shade(), drop], [link(), 0]]) for (const [x, y, a] of put) { g.save(); g.translate(x, y + o); g.rotate(a); g.scale(s / 2, s / 2); g.drawImage(im, -130, -100); g.restore(); }
}
/** Hanging chain between two points, d deep. */
export const hang = (x0, y0, x1, y1, d) => (u) => [lerp(x0, x1, u), lerp(y0, y1, u) + d * 4 * u * (1 - u)];

/** Gold name plate with a studded rim. */
export function plaque(g, w, h, r = 30) {
  slab(g, -w / 2, -h / 2, w, h, r, { fill: gold(g, w, h), drop: 50, lit: 0.5 });
  slab(g, -w / 2 + 30, -h / 2 + 30, w - 60, h - 60, r * 0.6, { fill: ramp(g, 0, -h / 2, 0, h / 2, ['#1c1305', '#3a270a', '#1a1204']), drop: 0, lit: 0, edge: '#6e480e', lw: 4 });
  const stone = (x, y) => { circle(g, x, y, 8.5, { fill: '#6b4a12' }); circle(g, x, y, 7, { fill: ramp(g, x - 6, y - 6, x + 6, y + 6, ['#ffffff', '#b9c6d8', '#f6fbff']) }); };
  const nx = Math.round((w - 40) / 25), ny = Math.round((h - 40) / 25);
  for (let i = 0; i <= nx; i++) for (const q of [-1, 1]) stone(-w / 2 + 16 + ((w - 32) * i) / nx, q * (h / 2 - 15));
  for (let i = 1; i < ny; i++) for (const q of [-1, 1]) stone(q * (w / 2 - 16), -h / 2 + 15 + ((h - 30) * i) / ny);
}
export function spark(g, x, y, r, k, c = '#fffbe8') {
  if (k <= 0 || k >= 1) return; const s = r * Math.sin(k * Math.PI);
  g.save(); g.translate(x, y); g.fillStyle = c; g.shadowColor = c; g.shadowBlur = 12; g.beginPath(); for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 2; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * s, Math.sin(a) * s); g.quadraticCurveTo(0, 0, Math.cos(a + Math.PI / 2) * s, Math.sin(a + Math.PI / 2) * s); } g.fill(); g.restore();
}

/** Loudspeaker seen from the front, k pumps the cone. */
export function woofer(g, x, y, r, k, col, ring = 0) {
  at(g, x, y, () => {
    g.save(); g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 50; g.shadowOffsetY = 26; circle(g, 0, 0, r, { fill: '#0b0c0e' }); g.restore();
    circle(g, 0, 0, r - 12, { stroke: ramp(g, -r, -r, r, r, ['#f4f5f8', '#5c5f68', '#d9dbe1', '#3b3d45', '#b9bcc5']), lw: 26 });
    for (let i = 0; i < 8; i++) screw(g, Math.cos(i * 0.785 + 0.39) * (r - 12), Math.sin(i * 0.785 + 0.39) * (r - 12), r * 0.026, i);
    for (let i = 0; i < 60; i++) { const a = i * 0.10472 - 1.57, on = ((i + 30) % 60) / 60 < ring; g.save(); g.rotate(a); g.fillStyle = on ? col : '#1b1d22'; if (on) { g.shadowColor = col; g.shadowBlur = 14; } g.beginPath(); g.roundRect(r - 50, -4.5, 18, 9, 4); g.fill(); g.restore(); }
    circle(g, 0, 0, r - 62, { fill: '#08090a' });
    const rr = g.createRadialGradient(0, 0, r * 0.62, 0, 0, r - 62); rr.addColorStop(0, '#050506'); rr.addColorStop(0.5, '#33363d'); rr.addColorStop(1, '#0a0a0c'); circle(g, 0, 0, r - 66, { fill: rr });
    const c = r * (0.655 + 0.035 * k), cg = g.createRadialGradient(0, -r * 0.12, r * 0.1, 0, 0, c); cg.addColorStop(0, '#08090a'); cg.addColorStop(0.55, '#1a1c21'); cg.addColorStop(1, '#3d4048'); circle(g, 0, 0, c, { fill: cg });
    g.save(); g.beginPath(); g.arc(0, 0, c, 0, 7); g.clip(); g.strokeStyle = 'rgba(255,255,255,.035)'; g.lineWidth = 2; for (let q = c * 0.42; q < c; q += 15) { g.beginPath(); g.arc(0, 0, q, 0, 7); g.stroke(); } g.restore();
    const d = r * (0.25 + 0.022 * k), dg = g.createRadialGradient(-d * 0.35, -d * 0.45, d * 0.05, 0, 0, d); dg.addColorStop(0, '#d5d8e0'); dg.addColorStop(0.25, '#5a5d67'); dg.addColorStop(1, '#101115'); g.save(); g.shadowColor = '#000'; g.shadowBlur = 30; g.shadowOffsetY = 14; circle(g, 0, 0, d, { fill: dg }); g.restore();
  });
}
/** Tied bag, foot at y. */
export function sack(g, x, y, s, { r = 0, squash = 0 } = {}) {
  at(g, x, y, () => { g.scale(1 + 0.12 * squash, 1 - 0.14 * squash);
    g.save(); g.scale(1, 0.13); circle(g, 0, 0, 112, { fill: 'rgba(0,0,0,.7)' }); g.restore();
    const p = new Path2D('M-88 -6 C-124 -60 -98 -150 -28 -186 C-34 -204 -52 -226 -44 -238 C-20 -226 -8 -232 0 -244 C10 -230 24 -228 46 -238 C52 -224 34 -204 28 -186 C98 -150 124 -60 88 -6 C40 4 -40 4 -88 -6 Z');
    g.fillStyle = ramp(g, -110, -200, 110, 0, ['#6d717c', '#30333a', '#17181c', '#0b0b0d']); g.fill(p);
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 5; g.lineCap = 'round'; for (const d of ['M-22 -176 C-58 -146 -74 -104 -70 -58', 'M4 -176 C-4 -130 -10 -96 2 -48', 'M22 -174 C54 -140 66 -108 60 -72']) g.stroke(new Path2D(d));
    g.strokeStyle = '#c7a25a'; g.lineWidth = 11; g.beginPath(); g.moveTo(-30, -190); g.quadraticCurveTo(0, -180, 30, -190); g.stroke();
  }, { s, r });
}
/** Lower back on a light box, k lights the bad spot. */
export function spine(g, k, bend = 0) {
  const bone = 'rgba(214,232,250,', X = (y) => bend * Math.sin((y + 420) / 260) ;
  g.lineCap = 'round';
  for (let i = 0; i < 8; i++) for (const q of [-1, 1]) { const y = -400 + i * 58, w = 175 + 62 * Math.sin(0.5 + i * 0.32); g.beginPath(); g.moveTo(X(y) + q * 34, y); g.bezierCurveTo(X(y) + q * w * 0.8, y - 34, X(y) + q * w * 1.25, y + 40, X(y) + q * w * 0.92, y + 112); g.strokeStyle = `${bone}.13)`; g.lineWidth = 26; g.stroke(); g.strokeStyle = `${bone}.34)`; g.lineWidth = 14; g.stroke(); }
  for (const q of [-1, 1]) { const p = new Path2D(`M${q * 40} 250 C${q * 90} 150 ${q * 230} 130 ${q * 262} 210 C${q * 280} 300 ${q * 200} 350 ${q * 150} 420 C${q * 110} 460 ${q * 70} 400 ${q * 40} 340 Z`); g.fillStyle = `${bone}.3)`; g.fill(p); g.strokeStyle = `${bone}.5)`; g.lineWidth = 6; g.stroke(p); circle(g, q * 168, 372, 30, { fill: 'rgba(8,16,28,.55)' }); }
  for (let i = 0; i < 15; i++) { const y = -440 + i * 50, w = 25 + i * 2.1, bad = i === 12; at(g, X(y), y, () => { g.fillStyle = bad ? `rgba(255,${Math.round(lerp(232, 64, k))},${Math.round(lerp(250, 48, k))},.95)` : `${bone}.82)`; if (bad && k > 0) { g.shadowColor = '#ff3b30'; g.shadowBlur = 40 * k; } g.beginPath(); g.roundRect(-w, -18, w * 2, 36, 10); g.fill(); g.beginPath(); g.roundRect(-w - 20, -6, w * 2 + 40, 11, 6); g.fill(); g.shadowBlur = 0; g.fillStyle = 'rgba(20,40,62,.35)'; g.fillRect(-w * 0.35, -12, w * 0.7, 24); }, { r: (bend / 900) * Math.cos((y + 420) / 260) }); }
}
/** Prayer beads on a hook at 0 0. */
export function beads(g, h, w, r, col = ['#e8b765', '#9b5f1c', '#3a1d05']) {
  const n = 34, p = (u) => { const a = u * 6.2832; return [Math.sin(a) * w * Math.abs(Math.sin(a / 2)) ** 0.7, h * (1 - Math.cos(a)) * 0.5]; };
  g.strokeStyle = '#6b4a22'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i <= 90; i++) g.lineTo(...p(i / 90)); g.stroke();
  const ball = (x, y, q) => { g.save(); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 16; g.shadowOffsetY = 12; const f = g.createRadialGradient(x - q * 0.35, y - q * 0.4, q * 0.08, x, y, q); f.addColorStop(0, '#fff3d6'); f.addColorStop(0.22, col[0]); f.addColorStop(0.7, col[1]); f.addColorStop(1, col[2]); circle(g, x, y, q, { fill: f }); g.restore(); };
  // equal gaps along the loop
  const pts = Array.from({ length: 401 }, (_, i) => p(i / 400)), acc = [0]; for (let i = 1; i < 401; i++) acc.push(acc[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  for (let i = 1, j = 0; i < n; i++) { while (acc[j] < (acc[400] * i) / n) j++; if (i !== n / 2) ball(...pts[j], r); }
  ball(0, h, r * 1.25); slab(g, -r * 0.55, h + r, r * 1.1, r * 2.6, 8, { fill: gold(g, r * 1.1, r * 2.6), drop: 10 });
  g.lineCap = 'round'; for (let i = -5; i <= 5; i++) { g.strokeStyle = i % 2 ? '#8f1f1f' : '#c43a34'; g.lineWidth = 6; g.beginPath(); g.moveTo(i * 2, h + r * 3.4); g.quadraticCurveTo(i * 4.4, h + r * 5, i * 5.2, h + r * 7); g.stroke(); }
}
/** Fifty euro note, 460 wide, no real artwork. */
export function note(g, v = '50') {
  slab(g, -230, -118, 460, 236, 10, { fill: ramp(g, -230, -118, 230, 118, ['#d9b98f', '#e9d3ae', '#c7935f']), drop: 26, lit: 0.4 });
  g.strokeStyle = 'rgba(120,66,24,.5)'; g.lineWidth = 3; g.strokeRect(-212, -100, 424, 200); for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(-60, 0, 30 + i * 15, 24 + i * 11, 0, 0, 7); g.stroke(); }
  slab(g, 128, -118, 34, 236, 0, { fill: ramp(g, 128, 0, 162, 0, ['#8d8f98', '#fafbff', '#9d9fa8']), drop: 0, lit: 0 });
  word(g, v, -60, 4, 96, { fill: '#7a3f14', drop: 0 }); word(g, v, -176, -72, 38, { fill: '#7a3f14', drop: 0 }); word(g, 'EURO', 60, 78, 26, { fill: '#7a3f14', drop: 0 });
}
/** Hook and loop strip. */
export function velcro(g, x, y, w, h, r, base = '#1a1c21', hair = 'rgba(200,206,220,.34)') {
  slab(g, x, y, w, h, r, { fill: base, drop: 36, lit: 0.2 });
  const t = sprite(`velcro${hair}`, 320, 320, (q) => { const n = rng(6); q.strokeStyle = hair; q.lineWidth = 1.7; for (let i = 0; i < 2600; i++) { const a = n() * 320, b = n() * 320, z = 3 + n() * 5; q.globalAlpha = 0.35 + n() * 0.65; q.beginPath(); q.arc(a, b, z, n() * 6, n() * 6 + 2.4); q.stroke(); } });
  g.save(); g.beginPath(); g.roundRect(x + 6, y + 6, w - 12, h - 12, Math.max(2, r - 5)); g.clip(); g.translate(x, y); g.fillStyle = g.createPattern(t, 'repeat'); g.fillRect(0, 0, w, h); g.restore();
}
export function stitch(g, x, y, w, h, r, c = 'rgba(255,255,255,.4)') { g.save(); g.setLineDash([17, 11]); g.beginPath(); g.roundRect(x, y, w, h, r); g.strokeStyle = c; g.lineWidth = 4; g.stroke(); g.restore(); }
/** Rubber patch with letters. */
export function patch(g, x, y, w, h, { fill = ['#25272d', '#121316'], r = 18 } = {}) { slab(g, x - w / 2, y - h / 2, w, h, r, { fill: ramp(g, 0, y - h / 2, 0, y + h / 2, fill), drop: 34, lit: 0.4 }); stitch(g, x - w / 2 + 15, y - h / 2 + 15, w - 30, h - 30, r * 0.6); }
/** Seven segment digit, 200 x 340 around 0 0. */
export function digit(g, n, col, on = 1) {
  const m = [[0, -150, 0], [84, -76, 1], [84, 76, 1], [0, 150, 0], [-84, 76, 1], [-84, -76, 1], [0, 0, 0]], lit = { 7: [0, 1, 2], 6: [0, 5, 4, 3, 2, 6], 5: [0, 5, 6, 2, 3], 8: [0, 1, 2, 3, 4, 5, 6] }[n] || [];
  m.forEach(([x, y, v], i) => at(g, x, y, () => { const k = lit.includes(i) ? on : 0; for (const [c, a] of [['#1a1d1c', 1], [col, k]]) { if (!a) continue; g.save(); g.globalAlpha *= a; if (a === k) { g.shadowColor = col; g.shadowBlur = 30; } shape(g, [[-66, 0], [-48, -17], [48, -17], [66, 0], [48, 17], [-48, 17]], c); g.restore(); } }, { r: v ? Math.PI / 2 : 0 }));
}
/** Cracks in glass around one point, k grows them. */
export function crack(g, x, y, s, k, seed) {
  if (k <= 0) return; const r = rng(seed), n = 13, a = Array.from({ length: n }, (_, i) => (i + 0.6 * r()) * (6.283 / n)), L = a.map(() => 0.55 + 0.6 * r());
  at(g, x, y, () => {
    const f = g.createRadialGradient(0, 0, 0, 0, 0, 120); f.addColorStop(0, 'rgba(235,245,255,.85)'); f.addColorStop(0.35, 'rgba(220,235,250,.22)'); f.addColorStop(1, 'rgba(220,235,250,0)'); circle(g, 0, 0, 120, { fill: f });
    const p = (i, d) => [Math.cos(a[i % n]) * d, Math.sin(a[i % n]) * d];
    g.lineCap = 'round'; for (let i = 0; i < n; i++) { const e = 250 * L[i] * k, m = p(i, e * 0.5); g.beginPath(); g.moveTo(...p(i, 22)); g.lineTo(m[0] + 9 * (r() - 0.5), m[1] + 9 * (r() - 0.5)); g.lineTo(...p(i, e)); g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 6; g.stroke(); g.strokeStyle = 'rgba(236,246,255,.85)'; g.lineWidth = 2.4; g.stroke(); }
    for (const d of [46, 86, 134]) for (let i = 0; i < n; i++) if (d < 250 * Math.min(L[i], L[(i + 1) % n]) * k * 0.92) { g.beginPath(); g.moveTo(...p(i, d)); g.lineTo(...p(i + 1, d * (0.94 + 0.1 * r()))); g.strokeStyle = 'rgba(230,242,255,.55)'; g.lineWidth = 2; g.stroke(); }
    circle(g, 0, 0, 23, { fill: '#050607', stroke: 'rgba(240,248,255,.9)', lw: 5 });
  }, { s });
}
/** Toothbrush, head on the left, bristles down; the handle carries the word. 1000 long, origin in the middle of the handle. */
export function brush(g, txt, t) {
  g.save(); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; g.shadowOffsetY = 30;
  const p = new Path2D('M-640 -34 C-660 -34 -664 34 -640 34 L-460 34 C-420 34 -400 26 -370 22 C-340 40 -320 70 -270 72 L300 72 C356 72 356 -72 300 -72 L-270 -72 C-320 -70 -340 -40 -370 -22 C-400 -26 -420 -34 -460 -34 Z');
  g.fillStyle = ramp(g, 0, -72, 0, 72, ['#f9fbf8', '#dfe5e0', '#a9b3ab', '#d5ddd6']); g.fill(p); g.restore();
  const m = new Path2D('M-250 -50 L286 -50 C322 -50 322 50 286 50 L-250 50 C-286 44 -300 24 -310 0 C-300 -24 -286 -44 -250 -50 Z'); g.fillStyle = ramp(g, 0, -50, 0, 50, ['#ff6ab5', '#ee2b87', '#b01260']); g.fill(m);
  g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.roundRect(-262, -64, 550, 9, 5); g.fill(); g.beginPath(); g.roundRect(-634, -27, 170, 7, 4); g.fill();
  word(g, txt, 6, 4, 76, { t, max: 540, fill: '#ffffff', drop: 0.3 });
  for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i + 1) % 3 ? (j % 2 ? '#eef3f0' : '#cfd8d2') : j % 2 ? '#ff5fae' : '#d92378'; g.beginPath(); g.roundRect(-634 + i * 19 + j * 4.4, 32, 4.6, 92 + (i % 2) * 6, 2); g.fill(); }
}
