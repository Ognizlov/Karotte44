// Style 2. Traffic light, jerseys on a rail, two cards, a flap board, a cup, a record, door bells, a vault and a ticket machine. The words are in text.js, which is not in the repo.
import { W, H, clamp, lerp, out, back, smooth, at, circle, poly, rng } from '../../engine/lib.js';
import { S, ramp, gold, steel, slab, word, row, glow, tube, studio, cone, rough, sheen } from '../../engine/studio.js';
import { screw, spark } from '../../engine/objects.js';
import text from './text.js';

const words = text.map((l) => l.map(([w]) => w)), GREEN = '#25d366', PINE = '#0d3b22', RED = '#ff3b30', AMBER = '#ffb52e';
const say = (g, c, t, ids, x, y, size, o) => row(g, ids.map((i) => [c.s(i), t - c.w(i)]), x, y, size, o);
const shadow = (g, x, y, w, a = 0.75) => { g.save(); g.translate(x, y); g.scale(1, 0.1); circle(g, 0, 0, w, { fill: `rgba(0,0,0,${a})` }); g.restore(); };
const ring = (g, x, y, r, w, cols) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.strokeStyle = ramp(g, x - r, y - r, x + r, y + r, cols); g.lineWidth = w; g.stroke(); };
const STEEL = ['#f4f5f8', '#5c5f68', '#d9dbe1', '#3b3d45', '#b9bcc5'], GOLD = ['#fff0b8', '#a87420', '#f7d984', '#7a4e10', '#e9b949'], DARK = ['#2b2d34', '#131418', '#0a0b0d'];
const clip = (g, p, f) => { g.save(); p(); g.clip(); f(); g.restore(); };
/** Steel name plate with four screws; words go on top. */
const board = (g, x, y, w, h, { fill = DARK, edge = '#474a54', r = 20, s = 1 } = {}) => { slab(g, x, y, w, h, r, { fill: ramp(g, 0, y, 0, y + h, fill), edge, lw: 4 }); if (s) for (const [a, b] of [[x + 26, y + 26], [x + w - 26, y + 26], [x + 26, y + h - 26], [x + w - 26, y + h - 26]]) screw(g, a, b, 10, a + b); };

// 0  red, amber, green: go
function ampel(g, t, c) {
  const k = c.d.k, sw = 0.02 * Math.sin(c.T * 4); studio(g, { tint: '#22303a', floor: 3000 });
  slab(g, -60, 196, 1200, 40, 18, { fill: ramp(g, 0, 196, 0, 236, ['#8b8e97', '#2b2d34']), drop: 30 });
  at(g, 540, 216, () => {
    slab(g, -26, 0, 52, 110, 8, { fill: steel(g, 52), drop: 14 }); slab(g, -262, 84, 524, 1270, 92, { fill: ramp(g, -262, 0, 262, 0, ['#0e1013', '#2c3038', '#1a1d22', '#0b0c0e']), edge: '#4a4e58', lw: 6, drop: 70 });
    for (const q of [-1, 1]) for (const y of [190, 1250]) screw(g, q * 218, y - 20 + (y > 999 ? 40 : 0), 12, y);
    [[0, RED, '#3a0d0a'], [1, AMBER, '#3a2608'], [2, GREEN, '#0a2e18']].forEach(([i, col, off]) => {
      const y = 300 + i * 420, on = t >= c.w(i) - 0.02 ? 1 : 0, a = on * (0.82 + 0.18 * k);
      if (on) glow(g, 0, y, 330, 330, col, 0.5 * a); circle(g, 0, y, 196, { fill: '#050607' }); ring(g, 0, y, 190, 12, ['#5d616c', '#111317', '#3a3e47']);
      const f = g.createRadialGradient(-40, y - 128, 6, 0, y, 180); f.addColorStop(0, on ? '#ffffff' : '#3c4048'); f.addColorStop(0.16, on ? col : off); f.addColorStop(0.75, on ? col : off); f.addColorStop(1, on ? `${col}aa` : '#08090a'); circle(g, 0, y, 178, { fill: f });
      clip(g, () => { g.beginPath(); g.arc(0, y, 178, 0, 7); }, () => { g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 2; for (let q = -178; q < 180; q += 18) { g.beginPath(); g.moveTo(-180, y + q); g.lineTo(180, y + q); g.moveTo(q, y - 180); g.lineTo(q, y + 180); g.stroke(); } });
      g.beginPath(); g.moveTo(-214, y + 30); g.arc(0, y, 214, Math.PI - 0.14, 0.14); g.lineTo(190, y - 2); g.arc(0, y, 194, 0, Math.PI, true); g.closePath(); g.fillStyle = ramp(g, 0, y - 214, 0, y + 30, ['#454a54', '#0c0d10']); g.fill();
      word(g, c.s(i), 0, y + 6, 124, { t: t - c.w(i), max: 296, fill: '#ffffff', drop: 0.9 });
    });
  }, { r: sw, s: 1 + 0.012 * k });
}

// 1  the team on one rail
const JERSEY = 'M-92 -232 L-58 -246 C-40 -206 40 -206 58 -246 L92 -232 L196 -190 L252 -52 L168 -16 L146 -62 L150 250 C90 266 -90 266 -150 250 L-146 -62 L-168 -16 L-252 -52 L-196 -190 Z';
function jersey(g, x, y, s, r, cols, band, draw) {
  at(g, x, y, () => {
    g.strokeStyle = '#c9ccd4'; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, -268); g.lineTo(0, -322); g.arc(-16, -330, 18, 0.4, -3.4, true); g.stroke(); g.strokeStyle = '#8b5a2b'; g.lineWidth = 18; g.beginPath(); g.moveTo(-88, -218); g.quadraticCurveTo(0, -292, 88, -218); g.stroke();
    const p = new Path2D(JERSEY); g.save(); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 46; g.shadowOffsetY = 30; g.fillStyle = ramp(g, 0, -240, 0, 260, cols); g.fill(p); g.restore();
    g.save(); g.clip(p); for (const q of [-1, 1]) { g.fillStyle = band; g.beginPath(); g.moveTo(q * 262, -60); g.lineTo(q * 156, -14); g.lineTo(q * 148, -46); g.lineTo(q * 252, -92); g.fill(); g.fillRect(q * 134 - 8, -60, 16, 340); }
    g.strokeStyle = 'rgba(0,0,0,.28)'; g.lineWidth = 15; for (const d of ['M-120 -60 C-96 30 -110 130 -92 260', 'M116 -40 C92 60 112 140 88 260', 'M-30 210 C-20 226 -22 240 -26 262']) g.stroke(new Path2D(d)); g.strokeStyle = 'rgba(255,255,255,.1)'; g.lineWidth = 8; g.stroke(new Path2D('M-84 -40 C-66 40 -76 130 -62 256')); rough(g, -260, -250, 520, 520, 0.35); g.restore();
    g.strokeStyle = band; g.lineWidth = 13; g.beginPath(); g.moveTo(-64, -240); g.bezierCurveTo(-42, -196, 42, -196, 64, -240); g.stroke(); draw?.();
  }, { s, r });
}
function trikots(g, t, c) {
  const k = c.d.k, b = c.w(2), u = out(clamp((t - b + 0.14) / 0.24)), sw = (q) => 0.05 * Math.sin((t - b) * 11 + q) * Math.exp(-Math.max(0, t - b) * 3.4) * (t > b - 0.14) + 0.012 * k * Math.sin(q * 3); studio(g, { tint: '#1f3a2c', floor: 1470 }); tube(g, 540, 150, 700, 0.9);
  slab(g, -60, 318, 1200, 30, 15, { fill: ramp(g, 0, 318, 0, 348, ['#f4f5f8', '#8b8e97', '#43464f']), drop: 30 });
  for (const q of [-2, 2, -1, 1]) { const x = 540 + Math.sign(q) * lerp(1000, Math.abs(q) === 1 ? 292 : 452, u), d = Math.abs(q) === 1; if (u > 0) jersey(g, x, d ? 668 : 640, d ? 1 : 0.9, sw(q) + Math.sign(q) * 0.02, d ? ['#1b7a42', '#0d3b22'] : ['#f6f4f1', '#b9b4aa'], d ? '#f6f4f1' : GREEN, () => word(g, ['8', '7', '', '9', '11'][q + 2], Math.sign(q) * 54, 70, 150, { fill: d ? '#f6f4f1' : '#123f26', drop: 0 })); }
  jersey(g, 540, 772, 1.34, 0.02 * Math.sin(c.T * 5), ['#26282f', '#0c0d10'], GREEN, () => { word(g, c.s(0), 0, -84, 104, { t: t - c.w(0), max: 240 }); word(g, '10', 0, 78, 170, { fill: GREEN, drop: 0.5, max: 196 }); });
  board(g, 176, 1176, 728, 260, {}); say(g, c, t, [1, 2], 540, 1254, 96, { max: 640 }); say(g, c, t, [3, 4], 540, 1364, 92, { max: 600, fill: GREEN });
  slab(g, -40, 1498, 1160, 60, 12, { fill: ramp(g, 0, 1498, 0, 1558, ['#a8703a', '#5f3a18']) }); for (const q of [150, 930]) slab(g, q - 26, 1556, 52, 260, 6, { fill: steel(g, 52) });
  ballon(g, 92, 1438, 60, 0.5 + 0.3 * k); ballon(g, 988, 1438, 60, 2);
}
/** Football, a real solid one. */
function ballon(g, x, y, r, a = 0, glowing = 0) {
  g.save(); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = r * 0.4; g.shadowOffsetY = r * 0.16; circle(g, x, y, r, { fill: '#e9ebef' }); g.restore();
  clip(g, () => { g.beginPath(); g.arc(x, y, r, 0, 7); }, () => { at(g, x, y, () => { const pent = (R, o) => Array.from({ length: 5 }, (_, i) => [Math.cos(o + i * 1.2566) * R, Math.sin(o + i * 1.2566) * R]); poly(g, pent(r * 0.34, 0), { fill: '#15171c' }); for (let i = 0; i < 5; i++) { const q = i * 1.2566; poly(g, [[Math.cos(q) * r * 0.34, Math.sin(q) * r * 0.34], [Math.cos(q) * r * 0.66, Math.sin(q) * r * 0.66]], { stroke: '#4a4e58', lw: r * 0.035, close: false }); const m = [Math.cos(q + 0.628) * r * 0.92, Math.sin(q + 0.628) * r * 0.92]; poly(g, pent(r * 0.3, q + 0.628 + Math.PI).map(([X, Y]) => [X + m[0], Y + m[1]]), { fill: '#15171c' }); } }, { r: a }); const f = g.createRadialGradient(x - r * 0.35, y - r * 0.45, r * 0.1, x, y, r * 1.05); f.addColorStop(0, 'rgba(255,255,255,.45)'); f.addColorStop(0.45, 'rgba(255,255,255,0)'); f.addColorStop(1, 'rgba(0,0,0,.72)'); g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r); });
}

// 2  first the black card, then the gold one
function karte(g, t, c) {
  const k = c.d.k; studio(g, { tint: '#3a3226', floor: 3000 }); rough(g, -60, -60, W + 120, H + 120, 0.5); cone(g, 540, -40, 160, 620, 1700, '#6a5a3a', 0.45);
  board(g, 170, 226, 740, 190, { edge: '#6b5526' }); const two = t >= c.w(3) - 0.03; say(g, c, t, two ? [3, 4] : [0, 1], 540, 324, 132, { max: 560 });
  const card = (kk, r, x, y, f, ink, id, rim) => at(g, x, y, () => {
    slab(g, -452, -286, 904, 572, 46, { fill: f, edge: rim, lw: 5, drop: 90, lit: 0.55 }); clip(g, () => { g.beginPath(); g.roundRect(-452, -286, 904, 572, 46); }, () => { rough(g, -452, -286, 904, 572, id === 5 ? 0.14 : 0.4); g.strokeStyle = 'rgba(255,255,255,.07)'; g.lineWidth = 3; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(470, 300, 190 + i * 74, 0, 7); g.stroke(); } sheen(g, -452, -286, 904, 572, clamp((t - c.w(id)) / 0.45), id === 5 ? 0.5 : 0.28); });
    slab(g, -396, -150, 126, 96, 16, { fill: ramp(g, -396, -150, -270, -54, ['#fff0b8', '#c08a2a', '#f7d984']), drop: 8, edge: '#7a4e10', lw: 3 }); g.strokeStyle = '#7a4e10'; g.lineWidth = 4; for (const [a, b, d, e] of [[-396, -118, -354, -118], [-396, -86, -354, -86], [-312, -118, -270, -118], [-312, -86, -270, -86], [-354, -150, -354, -54], [-312, -150, -312, -54]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(d, e); g.stroke(); }
    g.strokeStyle = ink; g.lineWidth = 10; g.lineCap = 'round'; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(-234, -102, 20 + i * 20, -0.72, 0.72); g.stroke(); } word(g, 'VIP', 352, -216, 66, { fill: ink, emboss: true });
    word(g, c.s(id), 0, 60, 214, { fill: ink, t: t - c.w(id) + 0.03, max: 780, emboss: true }); word(g, '1900  0061  4100  0010', -392, 214, 46, { fill: ink, align: 'left', max: 620, emboss: true });
  }, { s: 0.93 * lerp(1.9, 1, out(kk)) * (1 + 0.012 * k), r, a: clamp(kk * 4) });
  const a = clamp((t + 0.09) / 0.16), b = clamp((t - c.w(5) + 0.14) / 0.16), push = Math.exp(-Math.max(0, t - c.w(5)) * 8) * (b >= 1);
  if (a > 0) card(a, -0.1 - 0.05 * out(b), 540 - 18 * out(b), 800 - 60 * out(b) - 10 * push, ramp(g, -452, -286, 452, 286, ['#33353d', '#0b0c0f', '#1d1f25']), '#f0d9a0', 2, '#6b5526');
  if (b > 0) card(b, 0.07, 550, 1130, ramp(g, -452, -286, 452, 286, ['#a87420', '#ffe9a6', '#d8a63c', '#fff3c4', '#b07f26']), '#3a2406', 5, '#fff0b8'); spark(g, 180, 940, 130, clamp((t - c.w(5)) / 0.4)); spark(g, 934, 1330, 110, clamp((t - c.w(5) - 0.08) / 0.4));
}

// 3  the flaps turn until the town stands there
const ABC = 'ABCDEFGHIKLMNOPRSTUVZ';
function tafel(g, t, c) {
  studio(g, { tint: '#1e2c3c', floor: 1500 }); tube(g, 540, 150, 760, 0.9); for (const q of [200, 880]) slab(g, q - 17, -60, 34, 470, 6, { fill: steel(g, 34), drop: 20 });
  slab(g, 34, 392, 1012, 800, 36, { fill: ramp(g, 0, 392, 0, 1192, ['#3b3e47', '#1b1d22', '#0e0f12']), edge: '#6d7078', lw: 6, drop: 90 }); slab(g, 70, 430, 940, 92, 14, { fill: '#08090a', drop: 0, lit: 0 }); word(g, 'ABFAHRT', 92, 477, 50, { fill: AMBER, align: 'left', drop: 0 }); word(g, 'GLEIS 1', 988, 477, 50, { fill: AMBER, align: 'right', drop: 0 });
  const cell = (x, y, w, h, ch, f, col) => { slab(g, x, y, w, h, 12, { fill: ramp(g, 0, y, 0, y + h, ['#24262c', '#16171b', '#0c0d0f']), drop: 10, lit: 0.3 }); const txt = (s, sy) => at(g, x + w / 2, y + h / 2, () => { const Z = 168; g.font = `900 expanded ${Z}px Archivo`; const m = g.measureText(s).width || 1; g.scale(Math.min(1, (w * 0.86) / m), Math.max(0.02, sy)); word(g, s, 0, 8, Z, { fill: col, drop: 0 }); }); clip(g, () => { g.beginPath(); g.rect(x, y, w, h); }, () => txt(ch, f < 1 ? Math.abs(Math.cos(f * Math.PI)) : 1)); g.fillStyle = 'rgba(0,0,0,.75)'; g.fillRect(x, y + h / 2 - 2.5, w, 5); g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(x, y + h / 2 + 3, w, 1.5); for (const q of [x - 1, x + w - 7]) slab(g, q, y + h / 2 - 16, 8, 32, 2, { fill: '#8b8e97', drop: 0, lit: 0 }); };
  [[c.s(0), 556, c.w(0)], [c.s(1), 872, c.w(1)]].forEach(([s, y, a]) => { const n = 8, w = 110, x0 = 540 - (n * 116 - 6) / 2; for (let i = 0; i < n; i++) { const e = a + 0.02 + i * 0.028, r = t < e, q = Math.floor((t + 1) * 20), ch = r ? ABC[(q * 7 + i * 5) % ABC.length] : s[i] ?? ''; cell(x0 + i * 116, y, w, 280, ch, r ? 0.3 * (((t + 1) * 20) % 1) : 1, r ? '#8b8e97' : s === c.s(1) ? GREEN : S.white); } });
  board(g, 250, 1262, 580, 130, { s: 0, edge: '#3b6b4c' }); const bl = Math.floor(c.T * 5) % 2; circle(g, 316, 1327, 20, { fill: bl ? GREEN : '#123f26' }); if (bl) glow(g, 316, 1327, 70, 70, GREEN, 0.6); word(g, 'JETZT', 566, 1330, 78, { fill: GREEN, drop: 0, max: 400 });
}

// 4  the cup
function pokal(g, t, c) {
  const k = c.d.k, e = out(clamp((t + 0.05) / 0.35)), h = t - c.w(2); studio(g, { tint: '#3b3320', floor: 1500 }); tube(g, 540, 120, 560, 1, '#fff2d2'); cone(g, 540, 130, 260, 560, 1500, '#8a7440', 0.55);
  for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const y = 360 + i * 300, on = k * (i === c.d.n % 3 ? 1 : 0.4); slab(g, 540 + q * 486 - 22, y, 44, 240, 22, { fill: '#0b0c0e', edge: '#3b3e47', drop: 16 }); slab(g, 540 + q * 486 - 8, y + 20, 16, 200, 8, { fill: GREEN, drop: 0, lit: 0 }); glow(g, 540 + q * 486, y + 120, 90, 170, GREEN, 0.2 + 0.6 * on); }
  shadow(g, 540, 1560, 430);
  at(g, 540, 1560, () => {
    slab(g, -400, -200, 800, 200, 22, { fill: ramp(g, -400, 0, 400, 0, ['#08090b', '#2c2f37', '#15171b', '#33363f', '#08090b']), edge: '#6b5526', lw: 5, drop: 60 }); word(g, c.s(2), 0, -98, 128, { t: t - c.w(2), max: 700, fill: gold(g, 700, 120), emboss: true });
    slab(g, -340, -374, 680, 176, 18, { fill: ramp(g, -340, 0, 340, 0, ['#08090b', '#2c2f37', '#15171b', '#33363f', '#08090b']), edge: '#6b5526', lw: 5, drop: 20 }); word(g, c.s(1), 0, -284, 112, { t: t - c.w(1), max: 590, fill: gold(g, 600, 110), emboss: true });
    const body = new Path2D('M-270 -1060 C-262 -780 -190 -640 -70 -590 C-52 -540 -58 -500 -96 -462 L-170 -424 L-170 -374 L170 -374 L170 -424 L96 -462 C58 -500 52 -540 70 -590 C190 -640 262 -780 270 -1060 Z');
    for (const q of [-1, 1]) for (const [lw, cols] of [[46, ['#5a3808', '#5a3808']], [36, GOLD]]) { g.strokeStyle = ramp(g, q * 240, -1000, q * 420, -700, cols); g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.moveTo(q * 262, -985); g.bezierCurveTo(q * 440, -1010, q * 430, -760, q * 176, -700); g.stroke(); }
    g.save(); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50; g.shadowOffsetY = 20; g.fillStyle = ramp(g, -270, 0, 270, 0, ['#7a4e10', '#f7d984', '#b87f22', '#fff3c4', '#d8a63c', '#8a5a14', '#e9b949', '#6a430c']); g.fill(body); g.restore();
    clip(g, () => { g.beginPath(); g.rect(-272, -1060, 544, 690); }, () => { g.save(); g.clip(body); g.fillStyle = ramp(g, 0, -1060, 0, -374, ['rgba(255,250,220,.25)', 'rgba(0,0,0,0)', 'rgba(50,25,0,.45)']); g.fillRect(-280, -1060, 560, 700); sheen(g, -280, -1060, 560, 700, clamp(h / 0.55), 0.55); g.restore(); });
    g.beginPath(); g.ellipse(0, -1060, 270, 40, 0, 0, 7); g.fillStyle = '#3d2605'; g.fill(); g.beginPath(); g.ellipse(0, -1060, 270, 40, 0, 0, 7); g.strokeStyle = ramp(g, -270, 0, 270, 0, GOLD); g.lineWidth = 15; g.stroke();
    g.fillStyle = ramp(g, -96, 0, 96, 0, GOLD); g.beginPath(); g.ellipse(0, -520, 78, 24, 0, 0, 7); g.fill(); g.strokeStyle = '#5a3808'; g.lineWidth = 4; g.stroke();
    word(g, c.s(0), 0, -850, 230, { t: t - c.w(0) + 0.06, max: 360, fill: '#4a2c06', emboss: true });
  }, { s: lerp(0.86, 0.94, e) * (1 + 0.014 * k) });
  spark(g, 330, 640, 120, clamp(h / 0.4)); spark(g, 770, 800, 100, clamp((h - 0.1) / 0.4)); if (h > 0) { const r = rng(4); for (let i = 0; i < 46; i++) { const x = r() * W, v = 520 + 420 * r(), y = -120 + v * h + 260 * r(), a = r() * 6 + h * (4 + 6 * r()), s = 12 + 12 * r(); if (y < 1900) at(g, x + 20 * Math.sin(h * 5 + i), y, () => { g.fillStyle = [GREEN, '#f6f4f1', S.gold][i % 3]; g.scale(1, 0.25 + 0.75 * Math.abs(Math.cos(a * 1.4))); g.fillRect(-s / 2, -s, s, s * 1.9); }, { r: a }); } }
}

// 5  the record
function platte(g, t, c) {
  const k = c.d.k, X = 500, Y = 800, R = 440; studio(g, { tint: '#1f2b26', floor: 3000 }); slab(g, -40, 250, 1160, 1390, 40, { fill: ramp(g, 0, 250, 0, 1460, ['#33363f', '#1d1f24', '#111216']), edge: '#565a65', lw: 5, drop: 80 }); rough(g, 0, 254, 1080, 1382, 0.3);
  circle(g, X, Y + 12, R + 22, { fill: 'rgba(0,0,0,.6)' }); circle(g, X, Y, R + 12, { fill: '#0a0b0d' }); ring(g, X, Y, R + 6, 14, STEEL); circle(g, X, Y, R - 4, { fill: '#08080a' });
  for (let q = 176; q < R - 14; q += 6) circle(g, X, Y, q, { stroke: q % 54 < 6 ? 'rgba(0,0,0,.9)' : 'rgba(255,255,255,.055)', lw: 2.4 }); clip(g, () => { g.beginPath(); g.arc(X, Y, R - 6, 0, 7); g.arc(X, Y, 172, 0, 7, true); }, () => { const f = g.createConicGradient(0.5 + 0.06 * Math.sin(c.T * 9), X, Y); for (let i = 0; i < 4; i++) { const a = i / 4; f.addColorStop(a, 'rgba(255,255,255,0)'); f.addColorStop(a + 0.06, `rgba(255,255,255,${i % 2 ? 0.1 : 0.26 + 0.12 * k})`); f.addColorStop(a + 0.13, 'rgba(255,255,255,0)'); } f.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = f; g.fillRect(X - R, Y - R, 2 * R, 2 * R); });
  circle(g, X, Y, 170, { fill: ramp(g, X - 170, Y - 170, X + 170, Y + 170, ['#1fae55', '#0f6b34', '#25d366']) }); circle(g, X, Y, 158, { stroke: 'rgba(255,255,255,.5)', lw: 3 }); at(g, X, Y, () => { word(g, c.s(0), 0, -66, 104, { t: t - c.w(0) + 0.05, max: 236 }); for (let i = 0; i < 3; i++) { g.fillStyle = 'rgba(255,255,255,.65)'; g.beginPath(); g.roundRect(-70 + i * 14, 56 + i * 22, 140 - i * 28, 8, 4); g.fill(); } }, { r: 0.13 * Math.sin(c.T * 7.02) }); circle(g, X, Y, 15, { fill: ramp(g, X - 15, Y - 15, X + 15, Y + 15, ['#fff', '#5c5f68']) });
  for (let i = 0; i < 64; i++) { const a = i * 0.09817 + c.T * 3.4; circle(g, X + Math.cos(a) * (R + 6), Y + Math.sin(a) * (R + 6), 3.4, { fill: '#1b1d22' }); }
  const ax = 952, ay = 420, ar = 0.42 + 0.02 * k + 0.02 * t; circle(g, ax, ay + 8, 84, { fill: 'rgba(0,0,0,.5)' }); circle(g, ax, ay, 78, { fill: ramp(g, ax - 78, ay - 78, ax + 78, ay + 78, ['#c9ccd4', '#3b3d45']) }); circle(g, ax, ay, 52, { fill: '#17181c' });
  at(g, ax, ay, () => { slab(g, -32, -132, 64, 84, 10, { fill: steel(g, 64), drop: 20 }); slab(g, -12, -60, 24, 520, 12, { fill: steel(g, 24), drop: 24 }); slab(g, -30, 446, 60, 112, 12, { fill: ramp(g, -30, 0, 30, 0, ['#0e0f12', '#3b3e47', '#0e0f12']), edge: '#6d7078', lw: 3, drop: 20 }); slab(g, -5, 556, 10, 16, 2, { fill: GREEN, drop: 0, lit: 0 }); }, { r: ar }); circle(g, ax, ay, 26, { fill: ramp(g, ax - 26, ay - 26, ax + 26, ay + 26, ['#fff', '#6d7078']) });
  board(g, 60, 1300, 960, 196, { edge: '#3b6b4c' }); say(g, c, t, [1, 2], 540, 1400, 110, { max: 840 }); for (let i = 0; i < 24; i++) { const e = Math.abs(Math.sin(i * 1.7 + c.d.n * 2.1)) * k; slab(g, 84 + i * 38.6, 1560 - 8 - 70 * e, 24, 16 + 70 * e, 6, { fill: e > 0.7 ? S.red : GREEN, drop: 0, lit: 0 }); }
}

// 6  ringing at every door
function klingel(g, t, c) {
  const k = c.d.k; studio(g, { tint: '#26323c', floor: 3000, tiles: 150 }); rough(g, -60, -60, W + 120, H + 120, 0.5); slab(g, 120, 214, 840, 1290, 34, { fill: ramp(g, 120, 0, 960, 0, ['#8b8e97', '#e6e8ec', '#a9acb5', '#f4f5f8', '#7b7e87']), edge: '#4a4d57', lw: 5, drop: 90 }); clip(g, () => { g.beginPath(); g.roundRect(120, 214, 840, 1290, 34); }, () => { g.strokeStyle = 'rgba(255,255,255,.2)'; g.lineWidth = 1.5; for (let y = 218; y < 1504; y += 7) { g.beginPath(); g.moveTo(120, y); g.lineTo(960, y); g.stroke(); } }); for (const [x, y] of [[156, 250], [924, 250], [156, 1468], [924, 1468]]) screw(g, x, y, 14, x + y);
  slab(g, 210, 268, 300, 168, 18, { fill: '#17181c', drop: 0, lit: 0 }); for (let j = 0; j < 6; j++) for (let i = 0; i < 11; i++) circle(g, 235 + i * 25, 290 + j * 25, 7, { fill: '#050506' }); slab(g, 560, 268, 310, 168, 18, { fill: '#0b0c0f', edge: '#3b3e47', drop: 0 }); circle(g, 715, 352, 58, { fill: '#15171b' }); ring(g, 715, 352, 56, 8, STEEL); circle(g, 715, 352, 30, { fill: ramp(g, 685, 322, 745, 382, ['#5f7fa8', '#0b1220']) }); circle(g, 704, 340, 8, { fill: '#dfeaf8' }); const live = t > c.w(0); circle(g, 840, 296, 9, { fill: live ? S.red : '#3a0d0a' });
  for (let i = 0; i < 3; i++) { const y = 478 + i * 332, a = c.w(i), on = t >= a - 0.02, p = on ? 9 * Math.exp(-(t - a) * 12) : 0; slab(g, 176, y, 728, 300, 22, { fill: ramp(g, 0, y, 0, y + 300, ['#17181c', '#24262c']), drop: 0, lit: 0, edge: '#4a4d57', lw: 4 });
    slab(g, 202, y + 28, 486, 244, 14, { fill: on ? ramp(g, 0, y, 0, y + 300, ['#fffdf4', '#ffe9ae']) : ramp(g, 0, y, 0, y + 300, ['#7f7c74', '#5c5a54']), drop: 0, lit: 0.3 }); if (on) { glow(g, 445, y + 150, 330, 200, '#ffd98a', 0.18 + 0.12 * k); word(g, c.s(i), 445, y + 156, 142, { t: t - a, max: 424, fill: '#15171b', drop: 0 }); }
    const bx = 796, by = y + 150; circle(g, bx, by, 82, { fill: '#08090a' }); ring(g, bx, by, 78, 10, STEEL); if (on) { glow(g, bx, by, 150, 150, GREEN, 0.55); ring(g, bx, by, 64, 7, [GREEN, GREEN]); } circle(g, bx, by + 2, 56 - p * 0.4, { fill: ramp(g, bx - 56, by - 56, bx + 56, by + 56, on ? ['#e8fff0', '#57d98a', '#1b9c4f'] : ['#f4f5f8', '#8b8e97']) }); const q = clamp((t - a) / 0.35); if (q > 0 && q < 1) circle(g, bx, by, 84 + 70 * out(q), { stroke: `rgba(37,211,102,${0.8 * (1 - q)})`, lw: 7 }); }
}

// 7  nobody opens this door
function tresor(g, t, c) {
  const k = c.d.k, n = c.d.n, X = 540, Y = 860, R = 470, turn = -0.9 * out(clamp((t + 0.1) / 0.5)) - 0.1 * (1 - k); studio(g, { tint: '#2c2f38', floor: 3000 }); slab(g, -40, 170, 1160, 1390, 20, { fill: ramp(g, 0, 170, 1080, 1560, ['#3b3e47', '#22242a', '#33363f', '#17181c']), edge: '#5b5e66', lw: 6, drop: 60 }); rough(g, 0, 176, 1080, 1380, 0.4); for (let i = 0; i < 7; i++) for (const y of [212, 1518]) screw(g, 60 + i * 160, y, 16, i);
  const lock = out(clamp((t - 0.02) / 0.14)); for (let i = 0; i < 16; i++) { const a = i * 0.3927 + 0.196; at(g, X, Y, () => slab(g, R - 70 + 62 * lock + 4 * k, -25, 92, 50, 10, { fill: ramp(g, 0, -25, 0, 25, ['#f4f5f8', '#8b8e97', '#3b3d45']), drop: 12 }), { r: a }); }
  g.save(); g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 60; g.shadowOffsetY = 24; circle(g, X, Y, R, { fill: '#17181c' }); g.restore(); ring(g, X, Y, R - 26, 52, STEEL); ring(g, X, Y, R - 70, 20, ['#0a0b0d', '#3b3e47', '#0a0b0d']); circle(g, X, Y, R - 84, { fill: ramp(g, X - R, Y - R, X + R, Y + R, ['#6d7078', '#2b2d34', '#50545e', '#1b1d22']) }); for (let i = 0; i < 24; i++) { const a = i * 0.2618; circle(g, X + Math.cos(a) * (R - 26), Y + Math.sin(a) * (R - 26), 10, { fill: '#3b3d45' }); circle(g, X + Math.cos(a) * (R - 26) - 2, Y + Math.sin(a) * (R - 26) - 3, 6, { fill: '#e6e8ec' }); } for (let q = 90; q < R - 90; q += 9) circle(g, X, Y, q, { stroke: 'rgba(255,255,255,.035)', lw: 2 });
  at(g, X, Y, () => { for (let i = 0; i < 5; i++) at(g, 0, 0, () => { slab(g, -17, -300, 34, 300, 15, { fill: steel(g, 34), drop: 26 }); g.save(); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 20; g.shadowOffsetY = 10; circle(g, 0, -306, 40, { fill: ramp(g, -40, -346, 40, -266, GOLD) }); g.restore(); circle(g, -12, -320, 9, { fill: 'rgba(255,255,255,.85)' }); }, { r: i * 1.2566 }); circle(g, 0, 0, 92, { fill: ramp(g, -92, -92, 92, 92, GOLD) }); ring(g, 0, 0, 70, 6, ['#6a430c', '#fff0b8', '#6a430c']); }, { r: turn });
  const z = t - c.w(0); at(g, X, Y + 6, () => { slab(g, -506, -128, 1012, 256, 24, { fill: ramp(g, 0, -128, 0, 128, ['#1b1d22', '#0c0d0f', '#17191d']), edge: S.gold, lw: 7, drop: 80 }); for (const y of [-116, 84]) clip(g, () => { g.beginPath(); g.roundRect(-494, y, 988, 32, 8); }, () => { g.fillStyle = S.gold; g.fillRect(-500, y, 1000, 32); g.fillStyle = '#0c0d0f'; for (let i = -15; i < 16; i++) poly(g, [[i * 72, y + 32], [i * 72 + 36, y + 32], [i * 72 + 68, y], [i * 72 + 32, y]], { fill: '#0c0d0f' }); }); word(g, c.s(0), 0, 2, 150, { t: z + 0.03, max: 920 }); }, { s: 0.95 * lerp(1.5, 1, out(clamp((z + 0.1) / 0.14))) * (1 + 0.014 * k), a: clamp((z + 0.1) / 0.05) });
  for (const q of [-1, 1]) { const on = n % 2 === (q > 0 ? 1 : 0); slab(g, 540 + q * 420 - 62, 1380, 124, 84, 20, { fill: on ? '#ff5a4e' : '#4a120e', edge: '#17181c', lw: 6, drop: 20, lit: 0.5 }); if (on) glow(g, 540 + q * 420, 1420, 190, 150, S.red, 0.35 + 0.4 * k); } slab(g, 340, 1376, 400, 92, 14, { fill: '#08090a', edge: '#4a4d57', drop: 0 }); word(g, 'GESPERRT', 540, 1424, 54, { fill: S.red, drop: 0, max: 350 });
}

// 8  take a number
function nummer(g, t, c) {
  const k = c.d.k, a = c.w(1), p = back(clamp((t - a + 0.08) / 0.22)), tear = smooth(clamp((t - a - 0.14) / 0.14)), lit = t >= c.w(2) - 0.02; studio(g, { tint: '#3a2a28', floor: 3000 }); tube(g, 540, 130, 640, 0.9);
  // ticket hangs out of the mouth and comes off
  at(g, 540, 884, () => { const y = lerp(-250, 0, p); clip(g, () => { g.beginPath(); g.rect(-400, 0, 800, 900); }, () => at(g, 0, y + 40 * tear, () => { g.save(); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 34; g.shadowOffsetY = 20; g.beginPath(); g.moveTo(-190, -60); g.lineTo(190, -60); g.lineTo(190, 300); for (let i = 0; i <= 18; i++) g.lineTo(190 - (i * 380) / 18, 300 + (i % 2 ? 14 : 0)); g.closePath(); g.fillStyle = ramp(g, 0, -60, 0, 314, ['#cfc9bd', '#fbf8f1', '#efeae0']); g.fill(); g.restore(); word(g, 'NR.', 0, 62, 44, { fill: '#8d8678', drop: 0 }); word(g, c.s(1), 0, 196, 210, { t: t - a, max: 330, fill: '#d3261c', drop: 0 }); g.setLineDash([10, 9]); g.strokeStyle = 'rgba(80,70,60,.55)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-180, 20); g.lineTo(180, 20); g.stroke(); g.setLineDash([]); }, { r: 0.07 * tear + 0.012 * k })); });
  // housing
  const b = new Path2D('M-330 260 L-330 -40 C-330 -250 -180 -360 0 -360 C180 -360 330 -250 330 -40 L330 260 C330 300 300 322 262 322 L-262 322 C-300 322 -330 300 -330 260 Z');
  at(g, 540, 580, () => { g.save(); g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 70; g.shadowOffsetY = 34; g.fillStyle = ramp(g, -330, -360, 330, 322, ['#ff5a4e', '#d3261c', '#8f130c']); g.fill(b); g.restore(); g.save(); g.clip(b); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 10; g.stroke(new Path2D('M-312 60 L-312 -40 C-312 -240 -170 -342 0 -342 C60 -342 120 -330 170 -304')); sheen(g, -330, -360, 660, 690, clamp(t / 0.5), 0.3); g.restore();
    circle(g, 0, -232, 62, { fill: '#8f130c' }); circle(g, 0, -232, 54, { fill: '#f6f4f1' }); g.fillStyle = '#d3261c'; g.beginPath(); g.moveTo(-14, -266); g.lineTo(14, -266); g.lineTo(14, -232); g.lineTo(34, -232); g.lineTo(0, -194); g.lineTo(-34, -232); g.lineTo(-14, -232); g.fill();
    slab(g, -290, -130, 580, 236, 22, { fill: ramp(g, 0, -130, 0, 106, ['#ffffff', '#e4e0d8']), drop: 16, lit: 0 }); word(g, c.s(0), 0, -8, 190, { t: t - c.w(0) + 0.04, max: 510, fill: '#15171b', drop: 0 });
    slab(g, -232, 214, 464, 74, 20, { fill: '#0a0b0d', drop: 0, lit: 0, edge: '#6a0e08', lw: 6 }); slab(g, -196, 268, 392, 36, 10, { fill: steel(g, 392), drop: 10 }); for (const q of [-1, 1]) screw(g, q * 276, 262, 15, q); }, { s: 1 + 0.012 * k + 0.02 * Math.exp(-Math.max(0, t - a) * 10) * (t > a) });
  slab(g, 90, 1270, 900, 236, 30, { fill: ramp(g, 0, 1270, 0, 1506, ['#33363f', '#0e0f12']), edge: '#565a65', lw: 5, drop: 60 }); slab(g, 122, 1302, 836, 172, 14, { fill: '#060807', drop: 0, lit: 0 }); if (lit) { glow(g, 540, 1390, 430, 130, GREEN, 0.16 + 0.1 * k); say(g, c, t, [2, 3], 540, 1394, 132, { max: 740, fill: GREEN, drop: 0 }); } clip(g, () => { g.beginPath(); g.rect(122, 1302, 836, 172); }, () => { g.strokeStyle = 'rgba(0,0,0,.42)'; g.lineWidth = 2; for (let x = 122; x < 960; x += 9) { g.beginPath(); g.moveTo(x, 1302); g.lineTo(x, 1474); g.stroke(); } for (let y = 1302; y < 1476; y += 9) { g.beginPath(); g.moveTo(122, y); g.lineTo(958, y); g.stroke(); } });
}

const L = (i, fn, move) => ({ text: words[i].join(' '), shots: [[0, fn, move]] });
const K = Array.from({ length: 24 }, (_, i) => 0.38 + 0.4478 * i);
export default { title: 'Gladbach', style: 2, lead: 0.05, end: 11, drums: { k: K, s: K.filter((_, i) => i % 2), h: K.flatMap((x) => [x, x + 0.224]) }, fix: text.flatMap((l, i) => l.map(([, s], j) => [i, j, Math.max(0, s - 0.03)])), lines: [
  L(0, ampel, 'zoom'), L(1, trikots, 'zoom'), L(2, karte), L(3, tafel, 'zoom'), L(4, pokal, 'zoom'), L(5, platte), L(6, klingel, 'zoom'), L(7, tresor, 'zoom'), L(8, nummer),
] };
