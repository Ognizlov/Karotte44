// Every line shows what it says: phones, calendar, block, van. The words are in text.js, which is not in the repo.
import {
  W, C, clamp, lerp, out, inn, smooth, back, cue, rng, at, poly, rect, circle, haze, type,
  sky, city, ground, dust, rain, rays, burst, shock, hud, walk,
} from '../../engine/lib.js';
import { shake, path, line, dimmed, markup, glint, trophy } from '../../engine/parts.js';
import { STEEL, FIRE, curve, stadium, ball } from '../../engine/myth.js';
import { him, her, stars, heart, lamp } from '../../engine/pair.js';
import { LILA, PINK, GREEN, box, suv, van, tower, phone, bubble, page, pistol, revolver, sneaker, target, crowd, fireworks, stamp, hearts } from '../../engine/street.js';
import words from './text.js';

const TAU = Math.PI * 2;
const night = (g, c, col = C.red, { seed = 3, light = C.gold, h = 0.9, grid = true, n = 90 } = {}) => { sky(g, col, c.T, { ring: false, power: 0.26 }); stars(g, c.T, n, seed + 9, 1000); city(g, { seed, light, h }); ground(g, col, c.T, { grid }); };
const count = (g, t, times, y = 1800, col = C.red) => times.forEach((x, i) => { const on = t >= x, k = on ? cue(t, x, 0.18, back) : 0; at(g, 380 + i * 160, y, () => { circle(g, 0, 0, 58, { fill: on ? dimmed(col, 0.7) : '#0c0c12', stroke: on ? C.gold : '#34343f', lw: 8 }); type(g, String(i + 1), 0, 5, 74, on ? '#fff' : '#4a4a58'); }, { s: on ? 0.7 + 0.3 * k : 0.85 }); });
const twice = (c, i) => [c.w(i), c.w(i) + 0.21, c.w(i + 1)];

// 0  the secret goes round
function gossip(g, t, c) {
  const T = c.T, hit = c.w(6); sky(g, GREEN, T, { ring: false, power: 0.24 }); ground(g, GREEN, T);
  const P = [[150, 680], [930, 680], [120, 1050], [960, 1050], [140, 1420], [940, 1420], [330, 1690], [750, 1690]];
  P.forEach(([x, y], i) => { const s0 = 0.35 + i * 0.16, k = cue(t, s0, 0.25, back), q = clamp((t - s0 + 0.25) / 0.3); if (q > 0) { line(g, [[540, 1130], [lerp(540, x, q), lerp(1130, y, q)]], dimmed(GREEN, 0.8), 7); const z = (T * 1.3 + i * 0.13) % 1; circle(g, lerp(540, x, z * q), lerp(1130, y, z * q), 13, { fill: GREEN }); } if (k > 0.01) { phone(g, x, y, 0.3 * k, () => { for (let j = 0; j < 4; j++) box(g, j % 2 ? -40 : -160, -250 + j * 150, 200, 100, 26, { fill: dimmed(j % 2 ? GREEN : STEEL, 0.6) }); }, { r: 0.12 * Math.sin(T * 26 + i) * Math.exp(-Math.max(0, t - s0) * 3), color: i % 2 ? GREEN : STEEL }); at(g, x + 62 * k, y - 126 * k, () => { circle(g, 0, 0, 36, { fill: C.red }); type(g, String(1 + Math.floor(Math.max(0, t - s0) * 7)), 0, 3, 42, '#fff'); }, { s: k }); shock(g, x, y, t - s0, GREEN, { r: 200 }); } });
  phone(g, 540, 1130, 0.98 + 0.03 * c.bass, () => { rect(g, -200, -420, 400, 130, { fill: '#10231a' }); circle(g, -132, -335, 32, { fill: dimmed(GREEN), stroke: GREEN, lw: 5 }); type(g, 'GRUPPE', 0, -330, 46, '#fff', { align: 'center' }); bubble(g, -168, -225, 'PSST … GEHEIM!', { side: -1, color: STEEL, size: 38, k: cue(t, 0, 0.2, back) }); bubble(g, 168, -115, 'ECHT JETZT?!', { color: GREEN, size: 38, k: cue(t, 0.4, 0.2, back) }); bubble(g, -168, -5, 'SAG ES KEINEM', { side: -1, color: STEEL, size: 38, k: cue(t, 0.85, 0.2, back) }); bubble(g, 168, 125, 'WEITERSAGEN', { color: C.red, size: 48, k: cue(t, hit - 0.05, 0.2, back) }); for (let i = 0; i < 3; i++) circle(g, -140 + i * 34, 250 + 10 * Math.sin(T * 10 - i), 10, { fill: STEEL }); box(g, -168, 320, 336, 62, 30, { fill: '#141824', stroke: '#3a4260', lw: 4 }); }, { color: GREEN });
  shock(g, 540, 1130, t - hit, C.red, { r: 900 }); hud(g, t, 'WEITERGESAGT', t > hit ? '999 +' : String(Math.floor(1 + 90 * clamp(t / hit) ** 2)), GREEN, { y: 1880, w: 480 }); dust(g, T, GREEN, 30, { up: 90 });
}
// 1  three dates and that is it
function dates(g, t, c) {
  const T = c.T, h = twice(c, 8), gone = cue(t, h[2] + 0.05, 0.5), q = smooth(clamp(t / h[0])); night(g, c, C.red, { seed: 6, h: 0.55 }); lamp(g, 470, 1700, 620); g.save(); g.translate(580, 1720); g.scale(1, 0.24); circle(g, 0, 0, 330, { fill: 'rgba(255,210,150,.10)' }); g.restore();
  him(g, { x: lerp(120, 380, q) - 250 * gone, y: 1720, h: 520, side: true, dir: gone > 0.03 ? -1 : 1, lw: 7, pose: gone > 0.03 || q < 0.98 ? walk(T * 1.6) : { aL: [-8, 4], aR: [18, 60] } }); her(g, { x: lerp(980, 700, q), y: 1720, h: 485, side: true, dir: -1, lw: 7, pose: q < 0.98 ? walk(T * 1.6) : { aL: [-10, 0], aR: [20 + 60 * gone, 40 + 80 * gone] } }); if (t > h[0] && gone < 0.5) hearts(g, 540, 1240, T, 4);
  h.forEach((x, i) => { const on = t >= x, k = cue(t, x, 0.2, back), X = 215 + i * 325; at(g, X, 760, () => page(g, 0, 0, 0.62, `DATE`, String(i + 1), { color: on ? [PINK, PINK, C.gold][i] : '#34343f', r: 0.04 * Math.sin(T * 2 + i) }), { a: on ? 1 : 0.6, s: on ? 0.8 + 0.2 * k : 0.86 }); if (on) at(g, X + 92, 850, () => path(g, heart(0.5), { fill: C.red, stroke: '#ffd0da', lw: 5 }), { s: k }); shock(g, X, 760, t - x, PINK, { r: 300 }); });
  if (t > h[2] + 0.2) stamp(g, 540, 1040, 'DANN IST SCHLUSS', cue(t, h[2] + 0.2, 0.14, inn), { size: 104 });
}
// 2  the name on the chain
function name(g, t, c) {
  const T = c.T, hit = c.w(2), k = cue(t, hit - 0.06, 0.25, back); night(g, c, C.gold, { seed: 8, h: 1.1 }); rays(g, 540, 1150, C.gold, T, { a: 0.4 * clamp((t - hit) * 5), n: 18 });
  const p = him(g, { x: 540, y: 2360, h: 1600, lw: 12, color: C.red, pose: { aL: [-34, 18], aR: [34, -18], head: 3 * Math.sin(T * 3) } }), Y = p.neck[1], sw = 14 * Math.sin(T * 4), P = [];
  for (let i = 0; i <= 26; i++) { const u = i / 26, x = 540 + lerp(-128, 128, u) + sw * Math.sin(u * 3.14), y = Y + 24 + 330 * Math.sin(u * 3.14159) ** 0.8; P.push([x, y]); } for (const [x, y] of P) { haze(g, x, y, 34, C.gold, 0.4); circle(g, x, y, 15, { fill: '#2a1d03', stroke: C.gold, lw: 7 }); }
  at(g, 540 + sw, Y + 440, () => { haze(g, 0, 0, 380, C.gold, 0.45 * k); path(g, 'M-290 -110 L290 -110 L330 0 L290 110 L-290 110 L-330 0 Z', { fill: '#1c1404', stroke: C.gold, lw: 15 }); type(g, 'SLM', 0, 10, 210, C.gold); for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; circle(g, Math.cos(a) * 302, Math.sin(a) * 92, 7, { fill: '#eaf6ff' }); } }, { s: Math.max(0.001, k), r: 0.03 * Math.sin(T * 4) });
  for (let i = 0; i < 5; i++) glint(g, 540 + [-260, 210, 0, 290, -120][i], Y + 440 + [-70, -90, 60, 50, 90][i], 110, ((t - hit) * 1.4 + i * 0.21) % 1 * (t > hit)); burst(g, 540, Y + 440, t - hit, { n: 50, colors: [C.gold, '#fff'], v: 1500, seed: 6 }); shock(g, 540, Y + 440, t - hit, C.gold, { r: 1000 });
}
// 3  she keeps on writing
function ask(g, t, c) {
  const T = c.T, hit = c.w(6), M = ['WO BIST DU?', 'MIT WEM?', 'WARUM?', 'HALLO??', '?????']; night(g, c, C.ice, { seed: 5, light: C.ice, h: 0.8 }); const n = M.length, st = (i) => 0.05 + i * (hit / (n - 1));
  him(g, { x: 855, y: 1860, h: 860, lw: 9, pose: { head: 8 * Math.sin(T * 2), aL: [-38, -128], aR: [38, 128] } });
  phone(g, 350, 1160, 1.2, () => { rect(g, -200, -420, 400, 130, { fill: '#0f1a34' }); circle(g, -130, -335, 34, { fill: '#2a1020', stroke: PINK, lw: 5 }); path(g, 'M-146 -334 q0 -26 16 -26 q16 0 16 26 z', { fill: PINK }); type(g, 'SIE', -40, -330, 52, '#fff'); if (Math.sin(T * 8) > 0) circle(g, 140, -335, 13, { fill: GREEN }); M.forEach((m, i) => bubble(g, -168, -220 + i * 104, m, { side: -1, color: i === n - 1 ? C.red : C.ice, size: 46, k: cue(t, st(i), 0.18, back) })); if (t > hit) type(g, 'GELESEN', 90, 330, 40, STEEL); }, { color: C.ice, r: -0.05 + 0.02 * Math.sin(T * 50) * Math.exp(-((t * 3) % 1) * 5) });
  const r = rng(5); for (let i = 0; i < 9; i++) { const q = t * 0.8 - i * 0.13; if (q <= 0) continue; const x = 640 + 380 * r(), y = 1300 - 700 * q * (0.7 + 0.5 * r()); at(g, x, y, () => type(g, '?', 0, 0, 150, i % 3 ? C.ice : C.red), { r: 0.4 * Math.sin(T * 3 + i), a: clamp(1.5 - q * 1.2), s: 0.6 + 0.6 * q }); } shock(g, 350, 1160, t - hit, C.red, { r: 700 }); hud(g, t, 'NACHRICHTEN', String(Math.floor(5 + 42 * clamp(t / hit))), C.ice, { y: 1880, w: 460 });
}
// 4  laps round the block
function laps(g, t, c) {
  const T = c.T, a0 = c.w(1) - 0.2, h = twice(c, 4), q = clamp((t - a0) / (h[2] + 0.18 - a0)) * 3, X = 540, Y = 1470, P = (u) => [X + 380 * Math.sin(u * TAU), Y + 150 * Math.cos(u * TAU)]; night(g, c, C.red, { seed: 12, h: 0.7 });
  g.save(); g.translate(X, Y); g.scale(1, 0.39); circle(g, 0, 0, 480, { fill: '#0b0b11', stroke: STEEL, lw: 10 }); for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; line(g, [[Math.cos(a) * 385, Math.sin(a) * 385], [Math.cos(a + 0.12) * 385, Math.sin(a + 0.12) * 385]], C.gold, 11); } circle(g, 0, 0, 285, { fill: '#07070b', stroke: STEEL, lw: 10 }); g.restore();
  const trail = (far) => { for (let i = 0; i < 64; i++) { const u = q - 0.05 - i * 0.012, v = u - 0.012; if (v < 0 || (Math.cos(u * TAU) < 0) !== far) continue; const [x, y] = P(u), [x1, y1] = P(v); g.globalAlpha = 1 - i / 64; for (const o of [-26, -58]) line(g, [[x, y + o], [x1, y1 + o]], C.red, 11 * (1 - i / 64) + 2); g.globalAlpha = 1; } };
  const ride = (far) => { if ((Math.cos(q * TAU) < 0) !== far) return; const [x, y] = P(q); suv(g, x, y + 22, 0.42 + 0.15 * (Math.cos(q * TAU) + 1) / 2, { color: C.red, T, roll: 14, dir: Math.cos(q * TAU) > 0 ? 1 : -1 }); };
  trail(true); ride(true); tower(g, X, Y + 40, 330, 800, T, { color: C.gold, seed: 4, lit: 0.5 }); rect(g, X - 42, Y - 60, 84, 100, { fill: '#050507', stroke: C.gold, lw: 7 }); at(g, X, Y - 800, () => { box(g, -120, -46, 240, 92, 14, { fill: '#0c0c12', stroke: C.red, lw: 8 }); type(g, 'BLOCK', 0, 5, 66, C.red); }); trail(false); ride(false);
  count(g, t, h, 1805); h.forEach((x) => shock(g, X, Y, t - x, C.gold, { r: 620 }));
}
// 5a  he falls off his pedestal
function fall(g, t, c) {
  const T = c.T, hit = c.w(3), q = Math.max(0, t - hit), k = clamp(q / 0.42), j = shake(t, hit, 22); night(g, c, C.red, { seed: 2, h: 1 }); const lean = 0.03 * Math.sin(T * 9) * clamp(t / hit); g.save(); g.translate(j, 0);
  at(g, 540, 1700, () => { path(g, 'M-190 0 L-150 -60 L-130 -560 L-190 -620 L190 -620 L130 -560 L150 -60 L190 0 Z', { fill: '#0e0e15', stroke: STEEL, lw: 11 }); for (const x of [-80, -26, 26, 80]) line(g, [[x, -70], [x, -550]], dimmed(STEEL, 0.5), 7); const r = clamp((t + 0.1) / hit); path(g, `M-20 -620 l30 ${90 * r} l-46 ${70 * r} l50 ${110 * r} l-30 ${90 * r}`, { stroke: C.red, lw: 10 }); }, { r: lean + 0.5 * inn(k) });
  at(g, 540 + 330 * k, 1080 + 640 * k * k, () => him(g, { x: 0, y: 0, h: 470, lw: 8, color: STEEL, look: 'plain', eyes: null, pose: k > 0 ? { aL: [-130, -160], aR: [140, 170], lL: [-30, -60], lR: [34, 50] } : { aL: [-30, 26], aR: [30 + 5 * Math.sin(T * 14), -26] } }), { r: lean + 1.8 * k }); at(g, 540 + 120 * k, 570 + 20 - 260 * k + 1100 * k * k, () => path(g, 'M-74 40 L-90 -44 L-40 0 L0 -64 L40 0 L90 -44 L74 40 Z', { fill: '#2a1d03', stroke: C.gold, lw: 10 }), { r: 5 * k }); g.restore();
  burst(g, 600, 1500, q - 0.12, { n: 46, colors: [STEEL, C.red, C.gold], v: 1300, seed: 5 }); shock(g, 540, 1300, t - hit, C.red, { r: 1000 }); dust(g, T, C.red, 40, { up: 80 });
}
// 5b  a red day in the calendar
function holiday(g, t, c) {
  const T = c.T, hit = c.w(7) - 0.02, on = t > hit, k = cue(t, hit, 0.3, back); sky(g, C.gold, T, { ring: false, power: 0.28 }); fireworks(g, t, { from: hit - 0.2, gap: 0.13, n: 24, y0: 600, dy: 480 }); city(g, { seed: 7, h: 0.6 }); ground(g, C.gold, T, { grid: false });
  page(g, 540, 1060, 1.36 * (on ? 0.85 + 0.15 * k + 0.05 * c.bass : 1), 'HEUTE', on ? 'FREI' : 'MO', { color: on ? C.red : '#5a6076', sub: on ? 'FEIERTAG' : 'ARBEIT', r: 0.03 * Math.sin(T * 5) }); if (!on) { const q = clamp((t - hit + 0.2) / 0.2); at(g, 540, 1060, () => rect(g, -312, -180, 624, 540 * (1 - q), { fill: '#0f0f17' }), { a: q }); }
  crowd(g, T, [C.red, C.gold, PINK, C.ice], { y: 2010, n: 9, h: 420, arms: on ? 1 : 0 }); if (on) { const r = rng(12); for (let i = 0; i < 90; i++) { const q = ((t - hit) * (0.4 + 0.35 * r()) + r() * 0.25) % 1.15; at(g, r() * W + 40 * Math.sin(T * 3 + i), 480 + 1400 * q, () => rect(g, -10, -17, 20, 34, { fill: [C.red, C.gold, PINK, C.ice][i % 4] }), { r: T * 4 + i, a: clamp(1.4 - q) }); } } shock(g, 540, 1060, t - hit, C.gold, { r: 1100 });
}
// 6  the neon heart goes out after three
function heartOut(g, t, c) {
  const T = c.T, h = twice(c, 3), off = t > h[2] + 0.28, n = h.filter((x) => t >= x).length, fl = t > h[2] + 0.1 && !off ? +(Math.sin(t * 90) > 0) : 1, p = off ? 0 : fl; night(g, c, PINK, { seed: 14, h: 0.75 }); haze(g, 540, 920, 560, PINK, 0.4 * p);
  at(g, 540, 930, () => { for (const [s, l, col] of [[3.7, 24, PINK], [3.0, 16, C.red], [2.35, 11, '#ffb3c8']]) { path(g, heart(s), { stroke: p ? col : '#33202a', lw: l }); if (p) path(g, heart(s), { stroke: '#fff', lw: l * 0.25 }); } type(g, n ? `${n} ×` : 'WIR', 0, -20, 190, p ? '#fff' : '#4a3440'); }, { s: 1 + 0.05 * c.bass * p });
  for (const x of [240, 840]) line(g, [[x, 420], [x + (540 - x) * 0.25, 700]], '#3a3f52', 8); rect(g, -40, 1660, 1160, 340, { fill: '#0a0a10', stroke: STEEL, lw: 9 }); him(g, { x: 400 - 90 * off, y: 1665, h: 500, back: true, lw: 8, pose: { aL: [-12, -6], aR: [off ? 10 : 40, off ? 4 : 50] } }); her(g, { x: 680 + 60 * off, y: 1665, h: 465, back: true, lw: 8, pose: { aL: [off ? -10 : -40, off ? -4 : -50], aR: [12, 6] } });
  count(g, t, h, 1800, PINK); h.forEach((x) => shock(g, 540, 930, t - x, PINK, { r: 800 })); if (off) burst(g, 540, 930, t - h[2] - 0.28, { n: 40, colors: [PINK, C.gold], v: 900, seed: 9 }); rain(g, T, '#ff9ab8', 34, 0.3);
}
// 7  the shooting range
function range(g, t, c) {
  const T = c.T, h = twice(c, 3), n = h.filter((x) => t >= x).length, last = n ? t - h[n - 1] : 9, k = Math.exp(-last * 11), j = shake(last, 0, 12, 0.2); sky(g, FIRE, T, { ring: false, power: 0.3 }); g.save(); g.translate(j, 0);
  for (let i = 0; i < 7; i++) line(g, [[540 + (i - 3) * 90, 1330], [540 + (i - 3) * 420, 2000]], dimmed(FIRE, 0.6), 6); for (let i = 0; i < 5; i++) { const y = 1330 + 640 * (i / 5) ** 2; line(g, [[-20, y], [1100, y]], dimmed(FIRE, 0.5), 5); } for (const q of [-1, 1]) for (let i = 0; i < 4; i++) { const x = 540 + q * (300 + i * i * 34); line(g, [[x, 1330 + i * 60], [x, 560 - i * 40]], dimmed(STEEL, 0.5), 7); } for (let i = 0; i < 3; i++) { rect(g, 300 + i * 180, 540, 130, 20, { fill: '#fff3d0' }); haze(g, 365 + i * 180, 560, 130, '#ffd9a0', 0.6); }
  const H = [[-26, 60], [34, 96], [0, 124]].slice(0, n); target(g, 610, 950, 1.22, H, 0.05 * Math.sin(T * 3) + 0.06 * Math.sin(last * 40) * Math.exp(-last * 5)); if (n) { const [hx, hy] = H[n - 1]; shock(g, 610 + hx * 1.22, 950 + hy * 1.22, last, FIRE, { r: 320 }); burst(g, 610 + hx * 1.22, 950 + hy * 1.22, last, { n: 24, colors: [C.gold, '#fff', STEEL], v: 900, seed: n, life: 0.6 }); if (last < 0.09) line(g, [[470, 1430], [610 + hx * 1.22, 950 + hy * 1.22]], '#ffe08a', 11); }
  pistol(g, 270 - 34 * k, 1640 + 20 * k, 1.12, { r: -0.62 - 0.24 * k, fire: last < 0.09 ? 1 : 0 }); g.restore(); h.forEach((x, i) => { const q = t - x; if (q > 0 && q < 1) at(g, 270 - 330 * q * (0.6 + 0.3 * i), 1500 - 900 * q + 1700 * q * q, () => rect(g, -16, -40, 32, 80, { fill: '#6a4a08', stroke: C.gold, lw: 7 }), { r: q * 14 }); }); at(g, 240, 0, () => count(g, t, h, 1830, FIRE)); dust(g, T, FIRE, 40, { up: 90 });
}
// 8  what the outfit costs
const tag = (g, x, y, a, b, k, col, side) => { if (k <= 0.01) return; line(g, [[x + side * -150 * k, y], [540 + side * 110, y + 20]], dimmed(col, 0.8), 6); circle(g, 540 + side * 110, y + 20, 11, { fill: col }); at(g, x, y, () => { path(g, `M${side * 150} -62 L${side * -120} -62 L${side * -158} 0 L${side * -120} 62 L${side * 150} 62 Z`, { fill: '#0c0c13', stroke: col, lw: 9 }); type(g, a, side * 14, -28, 36, STEEL); type(g, b, side * 14, 22, 60, col); }, { s: k, r: 0.02 * Math.sin(y) }); };
function outfit(g, t, c) {
  const T = c.T, h = [c.w(0) - 0.05, c.w(1), c.w(2), c.w(3)], n = h.filter((x) => t >= x).length, total = Math.floor(lerp(0, 3000, smooth(clamp((t + 0.05) / (h[3] + 0.05))))); sky(g, C.gold, T, { ring: false, power: 0.28 }); ground(g, C.gold, T, { grid: false }); for (const q of [-1, 1]) { const x = 540 + q * 430; line(g, [[x - 160, 640], [x + 160, 640]], STEEL, 13); for (let i = 0; i < 5; i++) at(g, x - 120 + i * 60, 650, () => { path(g, 'M0 0 L-46 44 L46 44 Z', { stroke: STEEL, lw: 5 }); path(g, 'M-40 44 L40 44 L54 380 L-54 380 Z', { fill: '#0b0b12', stroke: dimmed([C.red, C.ice, LILA, C.gold, STEEL][i], 0.75), lw: 7 }); }, { r: 0.03 * Math.sin(T * 2 + i) }); }
  box(g, 270, 560, 540, 1190, 40, { fill: '#0a0c14', stroke: C.gold, lw: 14 }); for (let i = 0; i < 9; i++) for (const x of [270, 810]) { circle(g, x, 620 + i * 132, 13, { fill: '#fff3c0' }); haze(g, x, 620 + i * 132, 46, '#ffd98a', 0.8); }
  const p = him(g, { x: 540, y: 1700, h: 960, lw: 10, color: n > 2 ? C.gold : C.red, pose: { aL: [-30, 22], aR: [30, -22], lL: [-8, -2], lR: [8, 2], head: 4 * Math.sin(T * 4) } }), Y = p.neck[1]; curve(g, [[486, Y + 14], [510, Y + 120], [540, Y + 150], [570, Y + 120], [594, Y + 14]], C.gold, 13); for (const q of [-1, 1]) sneaker(g, 540 + q * 96, 1722, 0.36, { dir: q });
  tag(g, 190, 1010, 'JACKE', '1.200 €', cue(t, h[0] + 0.1, 0.2, back), C.red, -1); tag(g, 890, 1130, 'KETTE', '700 €', cue(t, h[1], 0.2, back), C.gold, 1); tag(g, 190, 1330, 'HOSE', '450 €', cue(t, h[2], 0.2, back), C.ice, -1); tag(g, 890, 1560, 'SCHUHE', '650 €', cue(t, h[3], 0.2, back), '#fff', 1); h.forEach((x) => shock(g, 540, 1150, t - x, C.gold, { r: 700 })); glint(g, 540, Y + 150, 130, clamp((t - h[1]) / 0.4)); hud(g, t, 'OUTFIT', `${total.toLocaleString('de-DE')} €`, C.gold, { y: 1850, w: 500 });
}
// 9  a team of top scorers
function team(g, t, c) {
  const T = c.T, hit = c.w(2); stadium(g, T, { power: 1, color: C.ice, hop: 1 }); box(g, 250, 560, 580, 190, 22, { fill: '#07070c', stroke: C.gold, lw: 11 }); type(g, 'TORE', 380, 662, 84, STEEL); type(g, String(Math.floor(99 * clamp((t + 0.1) / hit))).padStart(2, '0'), 660, 666, 150, C.gold);
  for (const [x, s, col, no, d] of [[120, 0.8, C.ice, '7', 0.05], [960, 0.8, C.ice, '11', 0.2], [310, 0.92, C.ice, '9', 0.35], [770, 0.92, C.ice, '8', 0.5], [540, 1.12, C.red, '10', 0.62]]) { const k = cue(t, d - 0.05, 0.22, back); if (k <= 0.01) continue; const y = 1640 + 560 * (s - 0.8) + 240 * (1 - k), p = him(g, { x, y, h: 640 * s, lw: 8, color: col, look: s > 1 ? 'hood' : 'cap', pose: { aL: [-26, s > 1 ? 40 : 30], aR: [s > 1 ? 150 : 26, s > 1 ? 172 : -30], lL: [-9, -3], lR: [9, 3] } }); type(g, no, x, p.neck[1] + 120 * s, 118 * s, s > 1 ? C.gold : '#fff'); if (s > 1) at(g, p.handR[0], p.handR[1] - 70, () => trophy(g, 0.62), { r: 0.06 * Math.sin(T * 5) }); else ball(g, x + 74 * s, y - 20, 40 * s, T * 3, T * 2, {}); shock(g, x, y - 260, t - d, col, { r: 330 }); }
  shock(g, 540, 1300, t - hit, C.gold, { r: 1000 }); fireworks(g, t, { from: hit, n: 5, gap: 0.2, y0: 800, dy: 100 }); hud(g, t, 'TOPSCORER', '5 / 5', C.gold, { y: 1880, w: 440 });
}
// 10  spotless on the pitch
function clean(g, t, c) {
  const T = c.T, hit = c.w(4), h = [c.w(0), c.w(2)]; stadium(g, T, { power: 1, color: GREEN, hop: 0.6 }); poly(g, [[-300, 2000], [200, 1290], [880, 1290], [1380, 2000]], { fill: '#062012' }); for (let i = 0; i < 6; i++) if (i % 2) { const y = (k) => 1290 + 710 * (k / 6) ** 1.6; poly(g, [[-300, y(i)], [1380, y(i)], [1380, y(i + 1)], [-300, y(i + 1)]], { fill: '#0a3019' }); } line(g, [[-20, 1760], [1100, 1760]], '#7dffa8', 12);
  const foot = (x, d, s) => { const q = clamp((t - d + 0.3) / 0.3), y = 1700 + 60 * (s - 1.2) - 420 * (1 - inn(q)), X = x - 170 * (1 - q), r = -0.35 * (1 - q); poly(g, [[X - 250 * s * 0.6, 300], [X + 20, 300], [X + 6 * s, y - 175 * s], [X - 180 * s, y - 185 * s]], { fill: '#0a0a10', stroke: C.red, lw: 12 }); at(g, X, y, () => sneaker(g, 0, 0, s, { color: '#fff', accent: C.red }), { r }); if (t > d) { shock(g, X, y, t - d, GREEN, { r: 460 }); burst(g, X, y, t - d, { n: 26, colors: [GREEN, '#0f7a3a'], v: 800, seed: 4 + x, life: 0.6 }); } };
  foot(800, h[1], 1.25); foot(350, h[0], 1.5); { const f = g.createLinearGradient(0, 480, 0, 760); f.addColorStop(0, '#060608'); f.addColorStop(1, 'rgba(6,6,8,0)'); rect(g, 0, -20, W, 780, { fill: f }); } if (t > hit - 0.1) { for (let i = 0; i < 6; i++) glint(g, [260, 520, 800, 960, 380, 700][i], [1540, 1640, 1560, 1660, 1420, 1440][i], 120, clamp((t - hit + 0.1 - i * 0.07) / 0.45)); } hud(g, t, 'FLECKEN', '0', '#fff', { y: 1870, w: 340 }); dust(g, T, GREEN, 34, { up: 70 });
}
// 11  what is in the van
function vito(g, t, c) {
  const T = c.T, hit = c.w(2), d = smooth(clamp((t - hit + 0.25) / 0.35)), z = 1 + 0.3 * smooth(clamp((t - hit + 0.1) / 0.6)); night(g, c, LILA, { seed: 17, h: 1.05 }); lamp(g, 950, 1600, 700); at(g, 500, 1330, () => { g.translate(-500, -1330); van(g, 545, 1620 + 4 * Math.sin(T * 22), 1.04, { color: STEEL, T, door: d, inside: (q) => { for (let i = 0; i < 4; i++) { const y = -384 + i * 78; line(q, [[-190, y + 40], [96, y + 40]], dimmed(C.red, 0.7), 6); for (let j = 0; j < 3; j++) { const k = cue(t, hit + 0.04 * (i * 3 + j), 0.16, back); if (k > 0.02) pistol(q, -146 + j * 96, y + 14, 0.19 * k, { color: (i + j) % 3 ? STEEL : C.gold }); } } } }); him(g, { x: 905, y: 1690, h: 560, lw: 7, pose: { aL: [-30, 30], aR: [30, -30], head: 14 * Math.sin(T * 1.6) } }); }, { s: z });
  shock(g, 500, 1330, t - hit, C.red, { r: 900 }); rain(g, T, '#b9a5ff', 44, 0.35); hud(g, t, 'VITO', t > hit ? 'VOLL' : 'ZU', LILA, { y: 1870, w: 340 });
}
// 12  the three names
function guns(g, t, c) {
  const T = c.T, h = [c.w(0) - 0.05, c.w(1), c.w(2)], n = t >= h[2] ? 2 : t >= h[1] ? 1 : 0, q = t - h[n], k = 0.75 + 0.25 * cue(q, 0, 0.22, back), col = [STEEL, C.gold, FIRE][n], j = shake(q, 0, 16, 0.25); sky(g, col, T, { ring: false, power: 0.34 }); rays(g, 540, 1120, col, T, { a: 0.36, n: 18, spin: 0.4 }); ground(g, col, T); g.save(); g.translate(j, 0);
  if (n === 0) pistol(g, 520, 1130, 1.75 * k, { r: -0.1 + 0.03 * Math.sin(T * 3) }); else if (n === 1) revolver(g, 440, 1160, 1.4 * k, { r: -0.12 + 0.03 * Math.sin(T * 3), spin: q * 3 });
  else at(g, 540, 1130, () => { circle(g, 0, 0, 440, { fill: '#0e0c12', stroke: C.gold, lw: 17 }); const a0 = 6 * (1 - out(clamp(q / 0.6))); for (let i = 0; i < 6; i++) { const a = a0 + i * 1.0472 - 0.5236 * 0, x = Math.sin(a) * 272, y = -Math.cos(a) * 272, l = i % 2 === 0; circle(g, x, y, 112, { fill: l ? '#2a1206' : '#050507', stroke: l ? C.gold : STEEL, lw: 12 }); if (l) { haze(g, x, y, 160, FIRE, 0.4); type(g, '357'[[0, 1, 2][i / 2]], x, y + 9, 160, C.gold); } else circle(g, x, y, 66, { stroke: dimmed(STEEL, 0.6), lw: 6 }); } circle(g, 0, 0, 96, { fill: '#1c1404', stroke: C.gold, lw: 12 }); circle(g, 0, 0, 34, { fill: C.red }); }, { s: k }); g.restore();
  shock(g, 540, 1130, q, col, { r: 1000 }); burst(g, 540, 1130, q, { n: 36, colors: [col, '#fff', C.gold], v: 1300, seed: 3 + n }); hud(g, q, 'KALIBER', ['9 mm', '.44', '.357'][n], col, { y: 1850, w: 420 }); dust(g, T, col, 50, { up: 120 });
}
const L = (i, lay, hot, shots) => ({ text: markup(words[i], lay, hot), shots });
export default { title: 'Sowieso', lead: 0.05, end: 24.2, lines: [
  L(0, '3/2|3', { r: [2, 7] }, [[0, gossip]]),
  L(1, '3|3/2|2', { r: [5], g: [8, 9] }, [[0, dates, 'zoom']]),
  L(2, '2/1', { g: [2] }, [[0, name]]),
  L(3, '3|2/2', { b: [2], r: [6] }, [[0, ask, 'zoom']]),
  L(4, '3/1|2', { r: [3], g: [4, 5] }, [[0, laps]]),
  L(5, '3/1|3/1', { r: [3], g: [7] }, [[0, fall, 'zoom'], [6, holiday]]),
  L(6, '3/2', { r: [0], g: [3, 4] }, [[0, heartOut, 'zoom']]),
  L(7, '3/2', { r: [0], g: [3, 4] }, [[0, range]]),
  L(8, '2/2', { b: [0], g: [2, 3] }, [[0, outfit, 'zoom']]),
  L(9, '3|2', { g: [2], r: [4] }, [[0, team]]),
  L(10, '3/2', { g: [4] }, [[0, clean, 'zoom']]),
  L(11, '3/2', { r: [2], g: [4] }, [[0, vito]]),
  L(12, '2/1', { r: [2], g: [1] }, [[0, guns, 'zoom']]),
] };
