// Style 1. Brothers, a dish with a trick, the road sign, a goal and a wall full of paint. The words are in text.js, which is not in the repo.
import { C, clamp, lerp, out, inn, smooth, back, cue, at, poly, rect, circle, haze, type, sky, city, ground, dust, rays, shock, burst, crown, rng, run } from '../../engine/lib.js';
import { shake, path, line, dimmed, markup, spot, front, watch } from '../../engine/parts.js';
import { STEEL, stadium, goal, ball } from '../../engine/myth.js';
import { him, stars } from '../../engine/pair.js';
import { GREEN, box, suv, tower, crowd, fireworks } from '../../engine/street.js';
import { suit, bundle, twinkle } from '../../engine/style.js';
import text from './text.js';

const words = text.map((l) => l.map(([w]) => w)), BEAT = 0.4478, DEG = 180 / Math.PI;
const kick = (T, v = 8) => Math.exp(-((((T - 0.38) % BEAT) + BEAT) % BEAT) * v);
const cross = { aL: [-26, 74], aR: [26, -74] };
/** Arm angles that put a hand of a standing figure (front view) on a point. side 0 left, 1 right; up: which way the elbow points. */
function reach({ x, y, h, dir = 1, side: sv = false }, i, [tx, ty], up = 1) {
  const u = h / 100, sx = (i ? 9.5 : -9.5) * (sv ? 0.45 : 1), sy = -(49.4 + 32), a = 17, b = 16, px = ((tx - x) / u) * dir - sx, py = (ty - y) / u - sy, d = clamp(Math.hypot(px, py), 2, a + b - 0.05), th = Math.atan2(px, py), q = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * up, m = th + q, ex = a * Math.sin(m), ey = a * Math.cos(m), k = d / Math.hypot(px, py || 1e-6);
  return [m * DEG, Math.atan2(px * k - ex, py * k - ey) * DEG];
}
const room = (g, c, col, { floor = 1500 } = {}) => { sky(g, col, c.T, { ring: false, power: 0.2 }); for (let i = 0; i < 5; i++) rect(g, i * 232 - 30, 520, 200, floor - 600, { stroke: dimmed(col, 0.24), lw: 5 }); rect(g, -40, floor, 1160, 620, { fill: '#07070b' }); line(g, [[-40, floor], [1120, floor]], col, 10); };

// 0  walls of speakers, he waves everybody in
function boxen(g, t, c) {
  const T = c.T, k = kick(T), w = Math.sin(T * 15); sky(g, C.red, T, { ring: false, power: 0.24 }); rays(g, 540, 1150, C.red, T, { a: 0.2 + 0.25 * k, n: 18 });
  for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const x = 540 + q * 372, y = 790 + i * 322, col = [GREEN, C.gold, GREEN][i]; box(g, x - 150, y - 155, 300, 310, 20, { fill: '#0b0c12', stroke: STEEL, lw: 10 }); for (const [a, b] of [[-122, -127], [122, -127], [-122, 127], [122, 127]]) circle(g, x + a, y + b, 8, { fill: STEEL }); circle(g, x, y, 112 + 5 * k, { fill: '#07070a', stroke: col, lw: 11 + 5 * k }); circle(g, x, y, 82 + 12 * k, { stroke: dimmed(col, 0.55), lw: 5 }); circle(g, x, y, 36 + 9 * k, { fill: '#10121b', stroke: col, lw: 9 }); haze(g, x, y, 170, col, 0.35 * k); }
  for (let i = 0; i < 2; i++) { const a = ((T - 0.38 + BEAT) % BEAT) + i * 0.1; for (const q of [-1, 1]) { g.save(); g.globalAlpha = clamp(0.7 - a * 2); circle(g, 540 + q * 372, 1112, 130 + a * 560, { stroke: C.gold, lw: 7 }); g.restore(); } }
  rect(g, -40, 1610, 1160, 400, { fill: '#0c0c14', stroke: C.red, lw: 13 }); for (let i = 0; i < 14; i++) circle(g, 26 + i * 79, 1664, 12, { fill: (i + Math.floor(T / BEAT * 2)) % 2 ? C.gold : '#4a3a08' });
  const y = 1604 - 62 * Math.sin(Math.PI * clamp(((T - 0.38 + BEAT) % BEAT) / BEAT)), up = t > c.w(1) - 0.1, o = { x: 540, y, h: 700 }; him(g, { ...o, lw: 12, look: 'cap', pose: { aL: [-38 - 10 * k, -6], aR: up ? [118, 158 + 40 * w] : [60, 130 + 30 * w], lL: [-14, -4], lR: [14, 4], head: 6 * w } });
  crowd(g, T, [GREEN, C.ice, C.gold], { y: 2090, n: 10, h: 520 }); shock(g, 540, 1150, t - c.w(1), C.gold, { r: 900 });
}
// 1  one of them, then all of them
function brueder(g, t, c) {
  const T = c.T, hit = c.w(2), k = kick(T); sky(g, C.red, T, { ring: false, power: 0.24 }); stars(g, T, 70, 12, 900); city(g, { seed: 21, h: 0.8 }); ground(g, C.red, T, {}); rays(g, 540, 1180, C.red, T, { a: 0.26 * cue(t, hit - 0.05, 0.2), n: 20 });
  const u = cue(t, hit - 0.12, 0.26, back), ch = (p, h, col) => { const s = h / 100; path(g, `M${p.neck[0] - 7.4 * s} ${p.neck[1] + 1.5 * s} C${p.neck[0] - 7 * s} ${p.neck[1] + 15 * s} ${p.neck[0] + 7 * s} ${p.neck[1] + 15 * s} ${p.neck[0] + 7.4 * s} ${p.neck[1] + 1.5 * s}`, { stroke: col, lw: 1.5 * s }); circle(g, p.neck[0], p.neck[1] + 13 * s, 2.3 * s, { fill: '#1a1404', stroke: col, lw: 0.9 * s }); };
  const dy = -14 * k; for (const [q, x, h, y, col] of [[2, 400, 700, 1610, C.ice], [1, 222, 830, 1700, C.gold]]) for (const d of [-1, 1]) { const o = { x: 540 + d * x * u, y: y + dy * 0.6, h }; if (u > 0.02) { const p = him(g, { ...o, lw: 10, color: col, look: q === 1 ? 'hood' : 'cap', dir: d, pose: { ...cross, head: 3 * Math.sin(T * 7 + q + d) } }); if (q === 1) ch(p, h, C.gold); } }
  const h = 1010, p = him(g, { x: 540, y: 1850 + dy, h, lw: 14, pose: { ...cross, head: 4 * Math.sin(T * 7) } }); ch(p, h, C.gold); shock(g, 540, 1200, t - hit, C.red, { r: 1000 }); dust(g, T, C.red, 26, { up: 120 });
}
// 2  the waiter lifts the lid twice, and never the same dish
function carte(g, t, c) {
  const T = c.T, h1 = c.w(2), h2 = c.w(5), shut = smooth(clamp((t - h1 - 0.42) / 0.2)), up = clamp(cue(t, h1 - 0.1, 0.2, back) * (1 - shut) + cue(t, h2 - 0.1, 0.2, back), 0, 1.06), two = t > h1 + 0.66; room(g, c, C.gold, { floor: 1780 });
  line(g, [[700, 480], [700, 570]], STEEL, 9); path(g, 'M600 640 C600 590 650 566 700 566 C750 566 800 590 800 640 Z', { fill: '#1c1503', stroke: C.gold, lw: 10 }); poly(g, [[606, 646], [794, 646], [1010, 1560], [390, 1560]], { fill: 'rgba(255,214,120,.07)' });
  const T0 = 1560, X = 690, dome = [lerp(X, 742, up), lerp(T0 - 34, 1122, up)], r = -0.55 * up, knob = [dome[0] + 246 * Math.sin(r), dome[1] - 246 * Math.cos(r)], o = { x: 300, y: 1950, h: 1010 }, glint = (x, y, a) => twinkle(g, x, y, 130, clamp((t - a) / 0.4));
  const p = him(g, { ...o, lw: 13, color: C.red, look: 'plain', pose: { aR: reach(o, 1, [knob[0], knob[1] - 30], 1), aL: [-24, 66], head: 5 + 4 * Math.sin(T * 6) } }); const u = o.h / 100; suit(g, p.neck, u, C.red, '#0b0b10'); at(g, p.neck[0], p.neck[1] + 3.6 * u, () => { for (const q of [-1, 1]) poly(g, [[0, 0], [q * 4.4, -2.5], [q * 4.4, 2.5]], { fill: C.gold, stroke: C.gold, lw: 0.6 }); circle(g, 0, 0, 1.1, { fill: '#fff' }); }, { s: u });
  path(g, `M-40 ${T0} L1120 ${T0} L1120 2010 L-40 2010 Z`, { fill: '#0e0b06', stroke: C.gold, lw: 13 }); for (let i = 0; i < 8; i++) path(g, `M${-20 + i * 150} ${T0 + 8} C${20 + i * 150} ${T0 + 110} ${90 + i * 150} ${T0 + 110} ${130 + i * 150} ${T0 + 8}`, { stroke: dimmed(C.gold, 0.5), lw: 6 });
  if (up > 0.04) { rays(g, X, T0 - 150, C.gold, T, { a: 0.3 * Math.min(1, up), n: 16, r: 620 }); if (two) { g.save(); g.beginPath(); g.rect(0, 0, 1080, T0 - 8); g.clip(); at(g, X, T0 - 176, () => watch(g, 0.56, T, C.gold)); g.restore(); } else { bundle(g, X - 104, T0 - 26, 0.5, '100', GREEN, 3); bundle(g, X + 104, T0 - 26, 0.5, '100', GREEN, 3); bundle(g, X, T0 - 110, 0.5, '100', GREEN, 2); } }
  g.beginPath(); g.ellipse(X, T0 - 20, 318, 28, 0, 0, 7); g.fillStyle = up > 0.04 ? 'rgba(16,18,27,.0)' : '#10121b'; g.fill(); path(g, `M${X - 318} ${T0 - 26} C${X - 250} ${T0 + 24} ${X + 250} ${T0 + 24} ${X + 318} ${T0 - 26}`, { fill: '#10121b', stroke: STEEL, lw: 12 });
  at(g, ...dome, () => { path(g, 'M-262 0 C-262 -270 262 -270 262 0 Z', { fill: '#10121b', stroke: STEEL, lw: 14 }); path(g, 'M-262 0 L262 0', { stroke: '#fff', lw: 9 }); path(g, 'M-196 -52 C-186 -116 -140 -158 -84 -176', { stroke: '#fff', lw: 9 }); circle(g, 0, -222, 23, { fill: C.gold }); }, { r });
  const q = p.handR; circle(g, ...q, 40, { fill: C.ink, stroke: C.red, lw: 12 }); for (const a of [h1, h2]) { shock(g, X, T0 - 160, t - a, C.gold, { r: 700 }); glint(X - 196, T0 - 210, a); glint(X + 236, T0 - 230, a + 0.08); }
}
// 3  the sign over the motorway
function schild(g, t, c) {
  const T = c.T, k = out(clamp((t + 0.1) / 1.1)), s = lerp(0.5, 1, k), hit = c.w(1); sky(g, C.ice, T, { ring: false, power: 0.22 }); stars(g, T, 110, 8, 1200); city(g, { seed: 44, h: 0.55 });
  poly(g, [[430, 1330], [650, 1330], [1560, 2010], [-480, 2010]], { fill: '#08080d' }); for (const q of [-1, 1]) line(g, [[540 + q * 112, 1332], [540 + q * 1000, 2010]], '#e9e9ef', 11); line(g, [[-40, 1330], [1120, 1330]], dimmed(C.ice, 0.8), 7);
  for (const q of [-1, 1]) for (let i = 0; i < 6; i++) { const a = ((i / 6 + T * 1.3) % 1) ** 2.2, x = 540 + q * lerp(128, 1180, a), y = lerp(1326, 1900, a); line(g, [[x, y], [x, y - 40 - 150 * a]], STEEL, 4 + 14 * a); rect(g, x - 5 - 14 * a, y - 40 - 150 * a, 10 + 28 * a, 12 + 34 * a, { fill: q < 0 ? '#fff' : C.gold }); }
  for (let i = 0; i < 7; i++) { const a = ((i / 7 + T * 1.3) % 1) ** 2.2, b = Math.min(1, a + 0.04 + a * 0.14); poly(g, [[540 - 3 - 15 * a, lerp(1332, 2010, a)], [540 + 3 + 15 * a, lerp(1332, 2010, a)], [540 + 3 + 15 * b, lerp(1332, 2010, b)], [540 - 3 - 15 * b, lerp(1332, 2010, b)]], { fill: '#fff' }); }
  at(g, 540, lerp(1240, 960, k), () => { const on = t > hit ? 1 : 0.9; for (const q of [-1, 1]) { line(g, [[q * 500, -250], [q * 500, 420]], STEEL, 22); } for (const y of [-250, -206]) line(g, [[-512, y], [512, y]], STEEL, 13); for (let i = 0; i < 16; i++) line(g, [[-500 + i * 62.5, i % 2 ? -250 : -206], [-437 + i * 62.5, i % 2 ? -206 : -250]], dimmed(STEEL, 0.7), 6);
    for (const q of [-300, 300]) line(g, [[q, -206], [q, -170]], STEEL, 14); box(g, -450, -176, 900, 350, 30, { fill: '#0a2a7c', stroke: '#fff', lw: 13 }); haze(g, 0, 0, 190, C.ice, 0.4 * (t > hit ? kick(T) : 0)); type(g, 'MÖNCHEN-', -400, -60, 116, '#fff', { align: 'left' }); type(g, 'GLADBACH', -400, 84, 116, '#fff', { align: 'left' }); g.globalAlpha *= on;
    path(g, 'M330 120 L330 -84 M252 -14 L330 -104 L408 -14', { stroke: '#fff', lw: 27 }); box(g, 130, -136, 118, 74, 14, { fill: '#0a2a7c', stroke: '#fff', lw: 7 }); type(g, '61', 189, -97, 56, '#fff'); for (const q of [-250, 0, 250]) { poly(g, [[q - 34, 196], [q + 34, 196], [q + 24, 178], [q - 24, 178]], { fill: '#fff6d8' }); } }, { s });
  const z = lerp(0.62, 1.1, k), y = lerp(1560, 1850, k) + 3 * Math.sin(T * 30); g.beginPath(); g.ellipse(540, y + 4, 290 * z, 22 * z, 0, 0, 7); g.fillStyle = '#000'; g.fill(); at(g, 540, y, () => { for (const q of [-1, 1]) box(g, q * 210 - 46, -100, 92, 102, 14, { fill: '#050507', stroke: dimmed(GREEN), lw: 4 }); box(g, -252, -84, 504, 50, 18, { fill: '#08080c', stroke: GREEN, lw: 7 }); }, { s: z }); front(g, 540, y, z, { color: GREEN, on: 1, heads: 3, plate: 'MG · 1900' }); shock(g, 540, 960, t - hit, '#fff', { r: 900 });
}
// 4  run up, shot, goal
function tor(g, t, c) {
  const T = c.T, sh = c.w(1), hit = c.w(2), f = clamp((t - sh) / (hit - sh)), after = t - hit, n = after > 0 ? Math.exp(-after * 3.4) * (after < 0.5 ? 1 : 0.6 + 0.4 * Math.cos(after * 14)) : 0, GX = 560, GY = 1400, gs = 1.06, bx = 190, by = -270; stadium(g, T, { color: GREEN, power: 1, hop: after > 0 ? 1 : 0.2 });
  rect(g, -40, 1332, 1160, 700, { fill: '#05140b' }); for (let i = 0; i < 4; i++) poly(g, [[540 - 900 + i * 450, 1332], [540 - 675 + i * 450, 1332], [540 - 1180 + i * 640 + 260, 2010], [540 - 1500 + i * 640 + 260, 2010]], { fill: 'rgba(37,211,102,.07)' }); line(g, [[-40, 1400], [1120, 1400]], dimmed('#ffffff', 0.7), 8); path(g, 'M150 1404 L40 1620 L1080 1620 L970 1404', { stroke: dimmed('#ffffff', 0.55), lw: 8 });
  goal(g, GX, GY, gs, { hit: n, bx, by }); const S0 = [500, 1782], tgt = [GX + bx * gs, GY + by * gs]; let B, br;
  if (after <= 0) { const q = out(f) * 0.35 + f * 0.65; B = [lerp(S0[0], tgt[0], q), lerp(S0[1], tgt[1], q) - 190 * Math.sin(Math.PI * q) * 0.7]; br = lerp(70, 36, q); } else { const L0 = Math.sqrt((GY - 36 - tgt[1]) / 1200), d = after - L0; B = [tgt[0] - 30 * after, d < 0 ? tgt[1] + 1200 * after * after : GY - 36 - 70 * Math.abs(Math.sin(d * 8)) * Math.exp(-d * 4)]; br = 36; }
  const draw = () => { if (f > 0 && f < 1) for (let i = 1; i < 7; i++) { const a = Math.max(0, f - i * 0.045), q = out(a) * 0.35 + a * 0.65; g.globalAlpha = 0.28 - i * 0.04; circle(g, lerp(S0[0], tgt[0], q), lerp(S0[1], tgt[1], q) - 133 * Math.sin(Math.PI * q), lerp(70, 36, q) * 0.9, { fill: C.gold }); g.globalAlpha = 1; } ball(g, ...B, br, T * 9 * (after > 0.6 ? 0.1 : 1), T * 5 * (after > 0.6 ? 0.1 : 1), { glow: 0.35 }); };
  const pre = clamp(t / sh), x = lerp(60, 330, pre), joy = ease(after, 0.02, 0.22), swing = clamp((t - sh + 0.12) / 0.12), fo = clamp((t - sh) / 0.2); let pose = run(T * 2.3, 0.8), side = true, y = 1850;
  if (swing > 0) pose = { lean: lerp(6, -14, fo), lL: [-8, -14], lR: [lerp(-52, 74, fo), lerp(-112, 60, fo)], aL: [60, 100], aR: [-60, -30], head: 0 };
  if (joy > 0.3) { side = false; pose = { aL: [-148, -164], aR: [148, 164], lL: [-16, -6], lR: [16, 6], head: 4 * Math.sin(T * 9) }; y -= 90 * Math.abs(Math.sin((after) * 7)); }
  if (after > 0) draw(); him(g, { x: x - 30 * joy, y, h: 760, lw: 12, color: C.red, look: 'cap', side, pose }); if (after <= 0) draw(); if (after > 0) { burst(g, tgt[0], tgt[1], after, { n: 44, colors: [GREEN, '#fff', C.gold], v: 1300 }); shock(g, ...tgt, after, GREEN, { r: 800 }); }
}
const ease = (t, a, b) => smooth(clamp((t - a) / (b - a)));
// 5  three letters on the wall
function spray(g, t, c) {
  const T = c.T, k = clamp((t + 0.08) / (c.w(2) + 0.02)), X0 = 90, X1 = 990, px = lerp(X0, X1, smooth(k)), py = 1000 + 150 * Math.sin(k * 21) * (k < 1 ? 1 : 0), done = t > c.w(2); sky(g, GREEN, T, { ring: false, power: 0.16 });
  const r = rng(5); for (let j = 0; j < 14; j++) for (let i = -1; i < 8; i++) rect(g, i * 160 + (j % 2 ? 80 : 0) + 5, 560 + j * 82 + 5, 150, 72, { fill: r() > 0.5 ? '#0e0f16' : '#0b0c12', stroke: '#1c1e2a', lw: 4 }); rect(g, -40, 1708, 1160, 320, { fill: '#07070b' }); line(g, [[-40, 1708], [1120, 1708]], STEEL, 9);
  const letters = (col, o) => { g.font = '620px Anton'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; if (o) { g.strokeStyle = col; g.lineWidth = o; g.strokeText('RPT', 540, 1030); } else { g.fillStyle = col; g.fillText('RPT', 540, 1030); } };
  g.save(); g.beginPath(); g.moveTo(0, 560); for (let y = 560; y <= 1700; y += 12) g.lineTo(k < 1 ? px + 46 * Math.sin(y / 46 + T * 9) + 14 * Math.sin(y / 13) : 1200, y); g.lineTo(0, 1700); g.clip(); haze(g, 540, 1020, 190, GREEN, 0.25); letters('#04160b', 62); letters('#fff', 40); letters('#0b2414', 24); const f = g.createLinearGradient(0, 760, 0, 1290); f.addColorStop(0, '#b6ffcf'); f.addColorStop(0.45, GREEN); f.addColorStop(1, '#0a7a36'); letters(f); g.restore();
  for (const [x, y, l] of [[198, 1226, 150], [352, 1226, 90], [492, 1226, 190], [744, 1226, 130]]) { const q = clamp((t - (x - X0) / 900 * c.w(2) * 1.0 - 0.1) / 0.7); if (q > 0 && px > x) { line(g, [[x, y], [x, y + l * q]], GREEN, 13); circle(g, x, y + l * q, 10, { fill: GREEN }); } }
  if (done) { shock(g, 540, 1030, t - c.w(2), GREEN, { r: 1000 }); for (const [x, y, d] of [[190, 760, 0], [900, 820, 0.08], [520, 1270, 0.16]]) twinkle(g, x, y, 130, clamp((t - c.w(2) - d) / 0.4)); }
  const X = lerp(30, 800, smooth(k)) + 90 * smooth(clamp((t - c.w(2)) / 0.3)), o = { x: X, y: 1880, h: 620, side: true }, hand = [X + 104, lerp(1262, 1236, k)], tip = [hand[0] - 4, hand[1] - 92]; if (k < 1) { const a = Math.atan2(py - tip[1], px + 30 - tip[0]); g.save(); g.globalAlpha = 0.5; poly(g, [tip, [px + 30 - 70 * Math.sin(a), py + 70 * Math.cos(a)], [px + 30 + 70 * Math.sin(a), py - 70 * Math.cos(a)]], { fill: 'rgba(110,255,160,.35)' }); g.restore(); const q = rng(Math.floor(T * 60)); for (let i = 0; i < 26; i++) circle(g, px + 30 + 90 * (q() - 0.5), py + 120 * (q() - 0.5), 2 + 4 * q(), { fill: GREEN }); }
  const p = him(g, { ...o, lw: 12, pose: { ...(k < 1 ? { lL: [-14 * Math.sin(T * 14), -18], lR: [14 * Math.sin(T * 14), 4] } : {}), aR: reach(o, 1, hand, -1), aL: [-14, 10], head: k < 1 ? -14 : -18 } }); at(g, ...p.handR, () => { box(g, -23, -74, 46, 110, 9, { fill: '#0b2414', stroke: GREEN, lw: 8 }); rect(g, -23, -34, 46, 18, { fill: '#fff' }); box(g, -12, -96, 24, 22, 5, { fill: '#fff' }); circle(g, 0, 10, 27, { fill: C.ink, stroke: C.red, lw: 9 }); });
}
// 6  the car rolls in between the towers
function block(g, t, c) {
  const T = c.T, hit = c.w(2), on = t > hit ? 0.92 : 0.14 + 0.3 * clamp(t / hit), k = out(clamp((t + 0.08) / 0.62)); sky(g, C.gold, T, { ring: false, power: 0.2 }); stars(g, T, 80, 4, 900); path(g, 'M560 640 A62 62 0 1 0 622 724 A50 50 0 0 1 560 640 Z', { fill: '#fff6d8' });
  at(g, 540, 1560, () => { g.translate(-540, -1560); tower(g, 540, 1560, 320, 640, T, { color: dimmed(C.gold, 0.8), seed: 3, lit: on }); tower(g, 170, 1560, 380, 900, T, { color: C.gold, seed: 6, lit: on }); tower(g, 922, 1560, 380, 830, T, { color: C.gold, seed: 9, lit: on }); }, { s: lerp(0.92, 1.04, k) });
  rect(g, -40, 1560, 1160, 460, { fill: '#07070b' }); line(g, [[-40, 1560], [1120, 1560]], C.gold, 10); for (let i = 0; i < 5; i++) { const x = ((i * 290 - T * 260) % 1450 + 1450) % 1450 - 180; rect(g, x, 1850, 150, 14, { fill: '#3a3b49' }); } suv(g, lerp(-420, 520, k), 1790, 1.06, { color: C.red, T, roll: 9 * (1 - 0.7 * k) }); shock(g, 540, 1160, t - hit, C.gold, { r: 1000 });
}
// 7  nobody gets a hand on him
const hands = (g, x, y, r, s, col) => at(g, x, y, () => { const o = [[[-760, 0], [-40, 0]]]; for (const [w, cc] of [[92, col], [66, C.ink]]) { line(g, o[0], cc, w); circle(g, 0, 0, w === 92 ? 66 : 53, { fill: cc }); for (const [a, l] of [[-0.62, 104], [-0.24, 138], [0.06, 146], [0.36, 132]]) line(g, [[Math.cos(a) * 36, Math.sin(a) * 50], [Math.cos(a) * l, Math.sin(a) * l * 0.92]], cc, w === 92 ? 40 : 17); line(g, [[-10, 34], [44, 96]], cc, w === 92 ? 42 : 18); } }, { s, r });
function tabu(g, t, c) {
  const T = c.T, k = kick(T, 6), since = (((T - 0.38) % BEAT) + BEAT) % BEAT, push = since < 0.13 ? out(since / 0.13) : 1 - smooth((since - 0.13) / (BEAT - 0.13)), R = 372 + 12 * k, O = [540, 1190]; sky(g, C.gold, T, { ring: false, power: 0.24 }); rays(g, ...O, C.gold, T, { a: 0.3 + 0.2 * k, n: 20 }); rect(g, -40, 1700, 1160, 320, { fill: '#07070b' }); line(g, [[-40, 1700], [1120, 1700]], C.gold, 10);
  const o = him(g, { x: 540, y: 1690, h: 700, lw: 13, pose: { ...cross, head: 3 * Math.sin(T * 5) } }); crown(g, o.head[0], o.head[1] - 112 - 6 * k, 0.7, { r: 0.03 * Math.sin(T * 5) });
  g.save(); g.beginPath(); g.rect(-100, 0, 1300, 1700); g.clip(); g.save(); g.globalAlpha = 0.1 + 0.1 * k; circle(g, ...O, R, { fill: C.gold }); g.restore(); circle(g, ...O, R, { stroke: C.gold, lw: 9 + 9 * k }); circle(g, ...O, R - 24, { stroke: dimmed(C.gold, 0.5), lw: 4 }); g.restore();
  for (const [a, s, d] of [[Math.PI + 0.42, 0.9, 0], [-0.42, 0.9, 0], [Math.PI - 0.42, 0.86, 0], [0.42, 0.86, 0]]) { const D = R + 122 * s + 10 + 170 * push + d, x = O[0] + Math.cos(a) * D, y = O[1] + Math.sin(a) * D; hands(g, x, y, a + Math.PI, s, C.ice); if (since < 0.22) { const e = [O[0] + Math.cos(a) * (R + 8), O[1] + Math.sin(a) * (R + 8)]; for (let i = 0; i < 7; i++) { const b = a + (i - 3) * 0.42, q = since / 0.22; line(g, [[e[0] + Math.cos(b) * (20 + 90 * q), e[1] + Math.sin(b) * (20 + 90 * q)], [e[0] + Math.cos(b) * (20 + 90 * q + 46 * (1 - q)), e[1] + Math.sin(b) * (20 + 90 * q + 46 * (1 - q))]], '#fff6d8', 9 * (1 - q) + 1); } } }
  shock(g, ...O, t - c.w(0), C.gold, { r: 1000 });
}
// 8  he pulls the cord, the sign goes on
function ziehen(g, t, c) {
  const T = c.T, p0 = c.w(1), h = c.w(3), pull = smooth(clamp((t - p0 + 0.14) / 0.14)) * (1 - 0.75 * smooth(clamp((t - p0 - 0.1) / 0.2))), lit = t < p0 ? 0 : t < p0 + 0.04 ? 0.5 : t < p0 + 0.08 ? 0.15 : 1, on = t < h - 0.02 ? 0 : t < h + 0.04 ? 1 : t < h + 0.08 ? 0.3 : 1; room(g, c, lit ? C.gold : dimmed(C.red, 0.7), { floor: 1690 });
  if (lit) { poly(g, [[196, 802], [464, 802], [700, 1690], [-40, 1690]], { fill: `rgba(255,214,120,${0.11 * lit})` }); g.beginPath(); g.ellipse(330, 1700, 370, 34, 0, 0, 7); g.fillStyle = `rgba(255,214,120,${0.24 * lit})`; g.fill(); }
  box(g, 560, 830, 450, 330, 26, { fill: '#0b0b10', stroke: STEEL, lw: 11 }); for (const q of [650, 920]) line(g, [[q, 560], [q, 826]], STEEL, 8); if (on) haze(g, 785, 1000, 190, GREEN, 0.5 * on); type(g, 'IBA', 785, 1000, 246, on ? dimmed(GREEN, 0.25 + 0.75 * on) : '#1b1e27'); g.font = '246px Anton'; g.strokeStyle = on ? (on > 0.5 ? '#d9ffe6' : GREEN) : '#333746'; g.lineWidth = 5; g.strokeText('IBA', 785, 1000);
  line(g, [[330, 480], [330, 690]], STEEL, 11); const cordY = 1110 + 90 * pull, o = { x: 570, y: 1850, h: 640, dir: -1 }; line(g, [[418, 800], [418, cordY]], C.gold, 7); for (let y = 820; y < cordY; y += 34) circle(g, 418, y, 8, { fill: C.gold });
  const H = [418, cordY + 20], m = him(g, { ...o, lw: 13, pose: { aR: reach(o, 1, H, -1), aL: [-16, -4], head: 6, lean: 0 } }); circle(g, ...m.handR, 36, { fill: C.ink, stroke: C.red, lw: 12 }); poly(g, [[m.handR[0] - 15, m.handR[1] + 36], [m.handR[0] + 15, m.handR[1] + 36], [m.handR[0] + 24, m.handR[1] + 84], [m.handR[0] - 24, m.handR[1] + 84]], { fill: C.gold });
  path(g, 'M180 800 C180 700 250 674 330 674 C410 674 480 700 480 800 Z', { fill: '#1c1503', stroke: C.gold, lw: 13 }); if (lit) { haze(g, 330, 815, 170, '#ffe9b0', lit); circle(g, 330, 812, 34, { fill: '#fff6d8' }); } else circle(g, 330, 812, 34, { fill: '#1b1e27', stroke: '#4a4f63', lw: 6 }); line(g, [[186, 800], [474, 800]], C.gold, 12); shock(g, 785, 1000, t - h, GREEN, { r: 800 });
}

const L = (i, lay, hot, shots) => ({ text: markup(words[i], lay, hot), shots });
export default { title: 'Gladbach', end: 11, fix: text.flatMap((l, i) => l.map(([, s], j) => [i, j, Math.max(0, s - 0.03)])), lines: [
  L(0, '1/2', { r: [0], g: [1, 2] }, [[0, boxen, 'zoom']]),
  L(1, '2/1|2', { r: [2] }, [[0, brueder, 'zoom']]),
  L(2, '2/1|2/1', { g: [2, 5] }, [[0, carte]]),
  L(3, '1/1', { b: [1] }, [[0, schild, 'zoom']]),
  L(4, '2/1', { g: [2] }, [[0, tor]]),
  L(5, '1/2', { r: [0] }, [[0, spray]]),
  L(6, '2/1', { g: [2] }, [[0, block, 'zoom']]),
  L(7, '1', { g: [0] }, [[0, tabu, 'zoom']]),
  L(8, '2/2', { r: [1], g: [3] }, [[0, ziehen]]),
] };
