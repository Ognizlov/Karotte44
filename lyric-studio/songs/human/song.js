// Style 4. Her look knocks him out, he turns into a small ghost, and she loves him back to life. Words (text.js) and sound are not in the repo.
import { W, H, clamp, lerp, out, inn, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, HEART, night, moon, city, roof, shower, drift, figure, ghost, cloud, butterfly } from '../../engine/moonlight.js';
import pages from './text.js';

const mixp = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const label = (g, s, x, y, size, color, glow_ = 0) => { g.save(); g.font = `700 ${size}px Oswald`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = color; if (glow_) { g.shadowColor = color; g.shadowBlur = glow_; } g.fillText(s, x, y); g.restore(); };
/** Heart shaped sun glasses on a girl of size s at her head. */
function glasses(g, [x, y], s, { dy = 0, shine = 0, r = 0 } = {}) { at(g, x + 2 * s, y + (8 + dy) * s, () => { line(g, [[-58, -6], [-30, -4]], { color: P.gold, lw: 4, glow: 6 }); line(g, [[-8, -4], [12, -4]], { color: P.gold, lw: 5, glow: 6 }); for (const q of [-1, 1]) at(g, q * 30 + 2, 0, () => { shape(g, HEART, { fill: '#e01f58', stroke: P.gold, lw: 11, glow: 12 }); line(g, [[-58, -38], [-44, -62]], { color: P.cream, lw: 11, glow: 0, a: 0.9 }); if (shine) spark(g, 34, -48, 150 * shine, {}); }, { s: 0.27 }); }, { s, r }); }
/** Golden arrow with a heart as its tip, pointing to +x, tip at 0. */
const arrow = (g, x, y, s, r) => at(g, x, y, () => { line(g, [[-330, 0], [-40, 0]], { color: P.gold, lw: 9, glow: 16 }); at(g, -40, 0, () => shape(g, HEART, { fill: '#e01f58', stroke: P.gold, lw: 9, glow: 14 }), { s: 0.48, r: -Math.PI / 2 }); for (let i = 0; i < 4; i++) for (const q of [-1, 1]) line(g, [[-250 - i * 24, 0], [-284 - i * 24, q * 30]], { color: i % 2 ? P.hot : P.gold, lw: 7, glow: 8 }); }, { s, r });
const rose = (g, x, y, s, T = 0, r = 0) => at(g, x, y, () => { for (const [n, d, z, col, e] of [[5, 27, 1.15, '#a3123f', 0.3], [5, 15, 0.9, '#c0184c', 0.95], [3, 6, 0.66, '#e01f58', 0.2]]) for (let i = 0; i < n; i++) { const a = i * TAU / n + e; at(g, Math.cos(a) * d, Math.sin(a) * d, () => shape(g, 'M0 16 C-30 12 -32 -20 -12 -22 C-6 -24 -2 -20 0 -17 C2 -20 6 -24 12 -22 C32 -20 30 12 0 16 Z', { fill: col, stroke: '#ff6f9a', lw: 2.6, glow: 3 }), { r: a + 1.57, s: z }); } g.fillStyle = P.gold; for (let i = 0; i < 6; i++) { const a = i * TAU / 6; g.beginPath(); g.arc(Math.cos(a) * 5, Math.sin(a) * 5, 2.6, 0, 7); g.fill(); } }, { s, r });
const leaf = (g, x, y, s, r) => at(g, x, y, () => shape(g, 'M0 0 C14 -24 46 -28 64 -14 C50 8 20 16 0 0 Z', { fill: '#2a0719', lw: 3, glow: 6 }), { s, r });

// she calls him darling
function said(g, t, c) {
  const T = c.T, d = cue(t, c.at(1.6), 0.45, back), b = cue(t, -0.3, 0.4, back), z = lerp(1.16, 1.03, ease(t / 1.2)) + 0.1 * ease((t - 1.6) / 0.9); night(g, T);
  cam(g, 540, 1030, z, () => {
    moon(g, 560, 1010, 350); city(g, 1610, T, { seed: 61, drift: -5 * t }); roof(g, 1610);
    const him = figure(g, 'boy', { x: 800, y: 1610, s: 1.12, dir: -1, T, r: -0.03 * d, head: 0.06 - 0.14 * d, bob: 2 * Math.sin(T * 2), al: [-26, 168], ar: [lerp(26, 60, d), lerp(168, 78, d)] });
    figure(g, 'girl', { x: 285, y: 1610, s: 1.12, T, wind: 0.7, head: -0.1 - 0.05 * Math.sin(T * 5), ar: [lerp(70, 104, d), lerp(60, -6, d)], al: [-14, 160], bob: 3 * Math.sin(T * 5) });
    at(g, 500, 742, () => { shape(g, 'M-150 -150 C-210 -150 -214 -110 -214 -70 L-214 30 C-214 74 -196 96 -150 96 L-116 96 C-118 130 -134 156 -164 180 C-112 174 -66 140 -48 96 L150 96 C196 96 214 74 214 30 L214 -70 C214 -110 206 -150 150 -150 Z', { fill: '#1d0716', stroke: P.hot, lw: 6, glow: 18 }); const e = d > 0.02; if (!e) for (let i = 0; i < 3; i++) { g.fillStyle = P.cream; g.beginPath(); g.arc(-70 + i * 70, -28 - 20 * Math.max(0, Math.sin(T * 7 - i * 0.9)), 19, 0, 7); g.fill(); } else heart(g, 0, -24, 1.0 * d * (1 + 0.07 * Math.sin(T * 8)), { fill: '#e01f58', stroke: P.gold, lw: 5, halo: 0.6 }); }, { s: 1.12 * b, r: 0.03 * Math.sin(T * 2.4) });
    if (d > 0) for (let i = 0; i < 9; i++) { const q = ((t - c.at(1.6)) * 0.9 + i / 9) % 1; if (t - c.at(1.6) > i * 0.05) heart(g, lerp(600, 770, q), 800 + 150 * q + 46 * Math.sin(q * 6 + i) - 70 * Math.sin(q * Math.PI), 0.22 + 0.08 * (i % 3), { fill: i % 3 ? P.hot : P.gold, a: Math.sin(q * Math.PI), r: 0.4 * Math.sin(i + T * 3) }); }
    glow(g, ...him.chest, 200, P.gold, 0.6 * d);
  }); drift(g, T, 18, 3);
}
// one look over the glasses
function looks(g, t, c) {
  const T = c.T, low = cue(t, c.at(2.95), 0.4), kill = c.at(3.95), q = t - kill, z = lerp(1.0, 1.12, ease(t / 1.4)) + 0.05 * (q > 0) * Math.exp(-q * 5); night(g, T, { y: 1000 });
  cam(g, 540, 1040, z, () => {
    moon(g, 560, 1050, 440); city(g, 1980, T, { seed: 15, h: 1.5 });
    const S = 2.75, tilt = 0.03 + 0.10 * low, f = figure(g, 'girl', { x: 500, y: 2560, s: S, T, wind: 0.6 + 0.12 * Math.sin(T * 1.4), head: tilt, necklace: 1, hr: [lerp(720, 676, low), lerp(1560, 1120, low)], late: [1] });
    const hx = [f.head[0], f.head[1]], sh = Math.max(0, 1 - Math.abs(t - kill + 0.12) / 0.3); glasses(g, hx, S, { dy: 20 * low, shine: sh, r: tilt }); // a wink of light where her eyes are
    const ey = [hx[0] + 8, hx[1] - 46]; if (low > 0.5) for (const k of [-1, 1]) spark(g, ey[0] + k * 72, ey[1] + 26, 42 * ease((low - 0.5) * 2) * (1 + 0.5 * sh + 0.12 * Math.sin(T * 9)), { r: 0.2 * Math.sin(T * 3) }); f.arms[1]();
    if (q > 0) { const k = clamp(q / 0.5), x = lerp(745, 1800, inn(k, 1.6)); for (let i = 1; i < 14; i++) spark(g, Math.max(650, x - 120 - i * 46), 1100 + 10 * Math.sin(i * 2), 34 - i * 2.2, { a: (1 - i / 14) * clamp(q * 6) * (1 - ease((q - 0.5) / 0.3)) }); g.save(); g.beginPath(); g.rect(640, 900, 1600, 500); g.clip(); arrow(g, x, 1100, 1.25, 0); g.restore(); }
  }); drift(g, T, 20, 8);
}
// the arrow hits, he tips over into the roses
function hit(g, t, c) {
  const T = c.T, h = 0.16, fallen = inn(clamp((t - c.at(5.35)) / 0.72), 1.8), land = c.at(6.07), lay = t > land, up = ease((t - c.at(6.72)) / 1.1), imp = Math.exp(-Math.max(0, t - h) * 6) * (t > h); night(g, T);
  cam(g, lerp(540, 560, fallen), lerp(1040, 1060, fallen), lerp(1.1, 1.02, ease(t / 0.8)) + 0.05 * up, () => {
    moon(g, 540, 960, 370); city(g, 1610, T, { seed: 33 }); roof(g, 1610, { rail: 0 }); const r = rng(5);
    const sprout = (i) => cue(t, land - 0.05 + i * 0.03, 0.4, back), beds = []; for (let i = 0; i < 15; i++) beds.push([130 + i * 62 + 22 * r(), 1596 + 30 * r(), 0.8 + 0.5 * r(), i]);
    beds.filter((_, i) => i % 2).forEach(([x, y, s, i]) => { const k = sprout(i); if (k <= 0) return; line(g, [[x, y + 10], [x, y - 64 * s * k]], { lw: 5 }); rose(g, x, y - 72 * s * k, s * k, T, 0.1 * Math.sin(T * 2 + i)); });
    const rot = -1.5 * fallen + 0.05 * (lay ? Math.exp(-(t - land) * 6) * Math.sin((t - land) * 30) : 0), bx = 590, by = 1610 - 46 * fallen; const f = figure(g, 'boy', { x: lerp(bx, 130, fallen), y: by, s: 1.15, dir: -1, T, r: rot - 0.06 * imp, head: -0.16 * clamp((t - h) / 0.2) * (1 - fallen), al: [lerp(lerp(-40, -84, ease(t / 0.3)), 46, fallen), lerp(lerp(160, -56, ease(t / 0.35)), 96, fallen)], ar: [lerp(40, 92, ease(t / 0.3)), lerp(160, -40, ease(t / 0.35)) * (1 - 0.3 * fallen)] });
    const ch = f.world([8, -395]); glow(g, ...ch, 260, '#ff3d78', 0.5 + 0.5 * imp); const k = clamp(t / h), w = (1 - k) * 760; arrow(g, ch[0] - (w - 30) * Math.cos(rot), ch[1] + (w - 30) * Math.sin(rot), 0.86, -rot + (t > h ? 0.06 * Math.exp(-(t - h) * 5) * Math.sin(t * 46) : 0)); shower(g, ...ch, t - h, { n: 32, v: 1100, hearts: 0.7 });
    beds.filter((_, i) => !(i % 2)).forEach(([x, y, s, i]) => { const e = sprout(i); if (e <= 0) return; line(g, [[x, y + 40], [x, y - 20 * s * e]], { lw: 5 }); leaf(g, x, y + 10, 0.8 * e, -0.4); rose(g, x, y - 24 * s * e, s * 1.1 * e, T, 0.1 * Math.sin(T * 2 + i)); });
    if (lay) { const d = rng(9), q = t - land; for (let i = 0; i < 18; i++) { const a = d(), v = 240 + 320 * d(); at(g, 180 + 720 * a + 40 * Math.sin(T * 2 + i), 1560 - v * out(clamp(q / 1.1)) + 120 * q * q * 0.5, () => shape(g, 'M0 -14 C14 -12 14 10 0 16 C-14 10 -14 -12 0 -14 Z', { fill: '#e01f58', stroke: null }), { r: T * 2 + i, a: clamp(2 - q) }); } }
    if (up > 0) ghost(g, { x: 500, y: lerp(1560, 1330, up), s: 0.86, T, a: 0.95 * ease(up * 1.3), mouth: 'o', blink: up < 0.55 ? 1 : 0, look: 0, r: 0.05 * Math.sin(T * 2) });
  }); drift(g, T, 18, 5);
}
function stone(g, x, y, s) { at(g, x, y, () => { shape(g, 'M-170 0 L-170 -270 C-170 -400 170 -400 170 -270 L170 0 Z', { fill: '#1d1020', lw: 6, glow: 16 }); shape(g, 'M-138 -6 L-138 -262 C-138 -364 138 -364 138 -262 L138 -6', { fill: null, lw: 3, a: 0.5, glow: 4 }); shape(g, 'M-204 0 L-196 -34 L196 -34 L204 0 Z', { fill: '#140a18', lw: 5 }); label(g, 'R.I.P.', 0, -230, 84, P.rose, 10); heart(g, 0, -126, 0.58, { fill: '#e01f58', stroke: P.gold, lw: 4 }); line(g, [[0, -172], [-14, -140], [10, -118], [-4, -84]], { color: P.ink, lw: 6, glow: 0 }); }, { s }); }
// a small ghost pops up behind the stone
function dead(g, t, c) {
  const T = c.T, pop = cue(t, c.at(8.12), 0.5, back), wave = Math.max(0, Math.sin((t - 0.9) * 7)) * ease((t - 0.8) / 0.3); night(g, T);
  cam(g, 540, 1040, lerp(1.0, 1.1, ease(t / 2.2)), () => {
    moon(g, 540, 900, 400 + 10 * Math.exp(-Math.max(0, t - 0.1) * 5)); city(g, 1640, T, { seed: 71, h: 0.5 }); const hill = 'M-200 1640 C100 1560 380 1530 560 1532 C760 1530 1000 1570 1300 1640 L1300 2300 L-200 2300 Z';
    for (const [x, h, q] of [[90, 300, 1], [985, 340, -1]]) { const br = (px, py, a, l, n) => { if (!n) return; const e = [px + Math.sin(a) * l, py - Math.cos(a) * l]; line(g, [[px, py], e], { lw: 3 + n * 4, glow: 8, color: '#a81a48' }); br(...e, a - 0.5, l * 0.68, n - 1); br(...e, a + 0.42 + 0.02 * Math.sin(T * 2), l * 0.72, n - 1); }; br(x, 1620, 0.12 * q, h * 0.5, 5); }
    const bob = 14 * Math.sin(T * 2.6), gh = ghost(g, { x: 540 + 10 * Math.sin(T * 1.7), y: lerp(1620, 1290, pop) + bob, s: 1.12, T, r: 0.04 * Math.sin(T * 2), look: 0.0, blink: Math.sin(T * 2.3) > 0.985 ? 1 : 0, hand: [770, lerp(1180, 980, ease((t - 0.7) / 0.35)) + bob + 46 * wave], hand2: [335, 1190 + bob] }); glow(g, ...gh.chest, 340, '#ff5c8e', 0.22);
    shape(g, hill, { fill: '#0c0612', lw: 6 }); stone(g, 540, 1610, 0.98); for (let i = 0; i < 46; i++) { const x = -40 + i * 26, y = 1640 - 92 * Math.exp(-(((x - 540) / 420) ** 2)) + 12; if (Math.abs(x - 540) > 205) line(g, [[x, y], [x + 7 * Math.sin(T * 2 + i), y - 26 - 12 * (i % 3)]], { lw: 3.5, glow: 5, color: '#a81a48' }); } for (const [x, y, s] of [[300, 1572, 0.85], [350, 1596, 0.65], [764, 1584, 0.8]]) rose(g, x, y, s, T);
    for (let i = 0; i < 3; i++) butterfly(g, 540 + 390 * Math.cos(T * 0.8 + i * 2.1), 960 + 190 * Math.sin(T * 1.1 + i * 2), 0.8, T + i, { color: i % 2 ? P.gold : P.hot, r: 0.4 * Math.sin(T + i) });
  }); shower(g, 540, 1020, t - c.at(8.12), { n: 26, v: 1100, hearts: 0.5 }); drift(g, T, 22, 6);
}
// finger to finger, and off they float
function touch(g, t, c) {
  const T = c.T, a = c.at(10.3), b = c.at(11.72), fly = ease((t - c.at(12.1)) / 2.3), Y = -900 * fly ** 1.25, near = ease((t + 0.2) / 0.5), m = [560, 1210 + Y + 10 * Math.sin(T * 2)]; night(g, T);
  cam(g, 540, 1020 + Y * 0.86, lerp(1.02, 1.12, near) - 0.1 * fly, () => {
    moon(g, 540, 960 - 640 * fly, 390); city(g, 1640, T, { seed: 71, h: 0.5 + 0.1 }); g.fillStyle = '#0c0612'; g.fillRect(-300, 1610, 1700, 900); line(g, [[-300, 1610], [1400, 1610]], { lw: 6 }); for (let i = 0; i < 60; i++) { const x = -260 + i * 26; line(g, [[x, 1612], [x + 7 * Math.sin(T * 2 + i), 1590 - 12 * (i % 3)]], { lw: 3.5, glow: 5, color: '#a81a48' }); } stone(g, 930, 1612, 0.62); for (const [x, s] of [[60, 0.8], [120, 0.6], [790, 0.7]]) rose(g, x, 1590, s, T);
    cloud(g, 130 + 20 * t, 820 - 120, 0.8); cloud(g, 960 - 16 * t, 420, 1.0); cloud(g, 200, 120, 0.9);
    const on = cue(t, a, 0.3), gh = ghost(g, { x: 800 - 10 * near, y: 1500 + Y + 14 * Math.sin(T * 2.4), s: 1.02, dir: -1, T, hand: mixp([690, 1290 + Y], m, near), r: -0.05 * fly + 0.03 * Math.sin(T * 2), look: 0.9, late: true, blink: on > 0.5 && t < a + 0.35 ? 0.9 : 0, mouth: t < b ? 'o' : 'smile' });
    const dang = fly > 0.02 ? [[-16 + 12 * Math.sin(T * 3), -4], [14 + 12 * Math.sin(T * 3 + 1), 8]] : undefined, f = figure(g, 'girl', { x: 300, y: 1610 + Y, s: 1.1, T, wind: 0.55 + 0.2 * fly, swing: 0.25 + 0.3 * fly, head: -0.16, hr: m, r: 0.05 * fly, feet: dang, late: [1], al: fly > 0.02 ? [-70 * fly - 20, lerp(160, 110, fly)] : [-20, 162] }); gh.arm(); f.arms[1]();
    for (let i = 0; i < 2; i++) for (const s of [a, c.at(11.0), b]) { const q = clamp((t - s - i * 0.16) / 0.9); if (q > 0 && q < 1) heart(g, ...m, 0.4 + 3.6 * out(q), { fill: null, stroke: i ? P.gold : P.hot, lw: 6, a: 0.75 * (1 - q) ** 1.5 }); }
    glow(g, ...m, 230, P.gold, 0.8 * on); spark(g, ...m, (72 + 12 * Math.sin(T * 8)) * on * (1 + 0.5 * Math.exp(-Math.max(0, t - b) * 5) * (t > b)), { r: T * 0.5 }); shower(g, ...m, t - a, { n: 26, v: 760, hearts: 0.5 }); shower(g, ...m, t - b, { n: 34, v: 980, hearts: 0.6, seed: 7 });
    if (fly > 0) for (let i = 0; i < 22; i++) { const r = rng(i + 3), q = (t * 0.7 + r()) % 1; spark(g, 300 + 560 * r(), 1640 + Y + 420 * q, 20 * (1 - q), { a: (1 - q) * fly }); }
  }); drift(g, T, 18, 9);
}
function clouds(g, t, rows) { for (const [x, y, s, v] of rows) cloud(g, x + v * t, y, s); }
// on a cloud she holds out her heart
function want(g, t, c) {
  const T = c.T, tap = c.at(16.1), off = ease((t - c.at(14.58)) / 0.7), on = cue(t, tap, 0.3), beat = Math.exp(-Math.max(0, t - tap) * 3) * (t > tap), hp = [lerp(430, 506, off), lerp(1290, 1232, off) + 6 * Math.sin(T * 2.4)]; night(g, T, { y: 900, stars: 150 });
  cam(g, 530, 1030, lerp(1.0, 1.16, ease(t / 2.9)), () => {
    moon(g, 600, 930, 360); clouds(g, t, [[80, 1120, 0.7, 10], [1010, 1240, 0.85, -12], [-60, 1400, 1.0, 9]]); clouds(g, t, [[300, 1690, 1.55, 0], [800, 1712, 1.5, 0]]);
    const gh = ghost(g, { x: 800, y: 1592 + 10 * Math.sin(T * 2.4), s: 1.05, dir: -1, T, look: 0.9, hand: mixp([690, 1330], [hp[0] + 88, hp[1] + 4], ease((t - tap + 0.45) / 0.45)), late: true, mouth: t > tap ? 'smile' : 'o', blink: t > tap + 0.15 && t < tap + 0.5 ? 0.9 : 0 });
    const f = figure(g, 'girl', { x: 300, y: 1634, s: 1.12, T, wind: 0.5, head: -0.14, hl: [hp[0] - 50, hp[1] + 84], hr: [hp[0] + 22, hp[1] + 90], late: [0, 1] }); f.arms[0]();
    glow(g, ...hp, 300, '#ff3d78', 0.7); for (let i = 0; i < 3; i++) { const q = clamp((t - tap - i * 0.15) / 0.9); if (q > 0 && q < 1) heart(g, ...hp, 1 + 4.5 * out(q), { fill: null, stroke: i % 2 ? P.gold : P.hot, lw: 6, a: 0.7 * (1 - q) ** 1.5 }); } heart(g, ...hp, 0.95 * (1 + 0.05 * Math.sin(T * 6.4) + 0.2 * beat), { fill: '#e01f58', stroke: P.gold, lw: 5, halo: 0.4 }); f.arms[1](); gh.arm(); shower(g, ...hp, t - tap, { n: 34, v: 900, hearts: 0.5 });
    clouds(g, t, [[60, 1790, 1.5, 8], [560, 1850, 1.9, -6], [1080, 1800, 1.5, 7]]); if (on) glow(g, ...hp, 200, P.gold, 0.5 * on);
  }); drift(g, T, 26, 13);
}
// the light runs up his arm and fills the empty heart
function there(g, t, c) {
  const T = c.T, go = clamp((t - 0.05) / 0.8), fill = ease((t - 0.55) / 1.3), full = c.at(19.35), b = Math.max(0, Math.sin((t - 0.5) * TAU / 0.67)) ** 6 * ease((t - 1) / 0.5); night(g, T, { y: 1100, stars: 150 });
  cam(g, 540, 1060, lerp(1.18, 1.0, ease(t / 1)) + 0.03 * b, () => {
    moon(g, 540, 1060, 470); clouds(g, t, [[60, 1500, 1.3, 9], [1040, 1540, 1.4, -9]]); const src = [250, 1470], S = 2.15, gh = ghost(g, { x: 590, y: 1910 + 10 * Math.sin(T * 2.4), s: S, dir: -1, T, look: 0.35, hand: src, hand2: [940, 1290 + 20 * Math.sin(T * 2)], late: true, mouth: t > 0.5 ? 'smile' : 'o', blink: t > 0.9 && t < 1.6 ? 0.9 : 0 });
    const ch = [gh.chest[0], gh.chest[1] + 20]; glow(g, ...ch, 430, '#ff2f6c', 0.55 * fill + 0.3 * b); gh.arm(); const path = (q) => { const a = [src[0], src[1]], m = [330, 1440], e = ch; return [(1 - q) ** 2 * a[0] + 2 * q * (1 - q) * m[0] + q * q * e[0], (1 - q) ** 2 * a[1] + 2 * q * (1 - q) * m[1] + q * q * e[1]]; };
    for (let i = 0; i < 26; i++) { const q = (T * 0.75 + i / 26) % 1; if (q < go) { const p = path(q); spark(g, p[0] + 18 * Math.sin(i * 3 + T * 3), p[1] + 18 * Math.cos(i * 2.3 + T * 3), 30 + 12 * Math.sin(i), { a: 0.95 * (1 - 0.4 * q) }); } }
    const k = 1.75 * (1 + 0.1 * b); at(g, ...ch, () => { shape(g, HEART, { fill: '#a5305a', stroke: null, a: 0.35 }); g.save(); g.clip(new Path2D(HEART)); const y = lerp(100, -110, fill), p = new Path2D(); p.moveTo(-130, 130); for (let i = 0; i <= 20; i++) p.lineTo(-130 + i * 13, y + 7 * Math.sin(i * 0.9 + T * 6)); p.lineTo(130, 130); p.closePath(); g.fillStyle = '#e01f58'; g.fill(p); g.restore(); shape(g, HEART, { fill: null, stroke: P.pink, lw: 4, glow: 12 }); g.save(); g.setLineDash([]); line(g, [[-64, -36], [-52, -60], [-38, -68]], { color: P.cream, lw: 6, glow: 0, a: 0.5 + 0.5 * fill }); g.restore(); }, { s: k });
    for (const [w, col] of [[84, P.pink], [72, P.ink]]) line(g, [[-80, 1830], [60, 1720], [150, 1610]], { lw: w, color: col, glow: w > 80 ? 14 : 0 }); at(g, 178, 1510, () => { glow(g, 0, 0, 240, P.gold, 0.5); heart(g, 0, 0, 1.25 * (1 + 0.06 * Math.sin(T * 6.4)), { fill: '#e01f58', stroke: P.gold, lw: 5 }); }); shower(g, ...ch, t - 1.55, { n: 36, v: 1000, hearts: 0.7 });
  }); drift(g, T, 26, 17, { hearts: 0.5 });
}
// she blows up a heart, breath by breath
function balloon(g, t, c) {
  const T = c.T, puffs = [20.12, 20.86, 21.28, 22.02].map(c.at), k = puffs.reduce((a, p) => a + cue(t, p, 0.4, back), 0) / 4, blow = puffs.some((p) => t > p - 0.05 && t < p + 0.28), S = lerp(0.35, 2.35, k) * (1 + 0.015 * Math.sin(T * 9)), m = [422, 1118], r = 0.95, cx = m[0] + Math.sin(r) * 92 * S, cy = m[1] - Math.cos(r) * 92 * S; night(g, T, { y: 1000, stars: 150 });
  cam(g, 560, 1020, lerp(1.1, 1.0, k), () => {
    moon(g, 620, 1000, 380); clouds(g, t, [[60, 1260, 0.8, 9], [1000, 1340, 0.9, -10]]); clouds(g, t, [[320, 1690, 1.6, 0], [800, 1720, 1.5, 0]]);
    ghost(g, { x: 860, y: 1640 + 10 * Math.sin(T * 2.6), s: 0.86, dir: -1, T, look: 0.8, mouth: 'o', hand: [760, 1400], hand2: [965, 1400 - 30 * k], r: 0.05 * k });
    const f = figure(g, 'girl', { x: 300, y: 1634, s: 1.2, T, wind: 0.5, head: 0.02 - 0.08 * blow, hl: [392, 1210], hr: [m[0] + 14, m[1] + 30], late: [0, 1] }); glow(g, cx, cy, 200 * S, '#ff3d78', 0.45);
    at(g, cx, cy, () => { shape(g, HEART, { fill: '#e01f58', stroke: P.hot, lw: 7 / S, glow: 20 }); g.save(); g.clip(new Path2D(HEART)); const q = g.createRadialGradient(-34, -44, 4, -10, -20, 130); q.addColorStop(0, 'rgba(255,170,185,.75)'); q.addColorStop(0.45, 'rgba(255,92,142,.25)'); q.addColorStop(1, 'rgba(90,5,40,.55)'); g.fillStyle = q; g.fillRect(-130, -130, 260, 260); g.restore(); line(g, [[-70, -28], [-62, -54], [-44, -68]], { color: P.cream, lw: 6, glow: 0, a: 0.9 }); shape(g, 'M0 86 L-11 104 L11 104 Z', { fill: '#b3174e', stroke: P.hot, lw: 3, glow: 4 }); }, { s: S, r });
    f.arms[0](); f.arms[1](); if (blow) for (const q of [-1, 1]) line(g, [[m[0] - 52, m[1] - 20 + q * 34], [m[0] - 78, m[1] - 26 + q * 50]], { color: P.cream, lw: 5, glow: 6, a: 0.8 }); for (const p of puffs) shower(g, cx, cy, t - p, { n: 10, v: 620 + 200 * S, hearts: 0.3, seed: Math.round(p * 9) });
    clouds(g, t, [[40, 1800, 1.5, 8], [560, 1860, 1.9, -6], [1080, 1810, 1.5, 7]]);
  }); drift(g, T, 24, 19);
}
// flowers open in his chest with every breath
function breathing(g, t, c) {
  const T = c.T, bl = c.at(24.0), grow = ease(t / 1.5), br = 0.5 - 0.5 * Math.cos(Math.max(0, t - 0.1) * TAU / 1.36), open = (i) => cue(t, bl - 0.3 + i * 0.07, 0.5, back), ex = clamp((t - c.at(24.7)) / 1.9); night(g, T, { y: 1100, stars: 150 });
  cam(g, 540, 1060, lerp(1.12, 1.0, ease(t / 1.4)) + 0.025 * br, () => {
    moon(g, 540, 1040, 470); clouds(g, t, [[60, 1560, 1.3, 9], [1040, 1600, 1.4, -9]]); const S = 2.15 * (1 + 0.02 * br), gh = ghost(g, { x: 540, y: 1930, s: S, T, look: -0.8, puff: br, mouth: br > 0.5 ? 'smile' : 'o', blink: br > 0.75 ? 0.9 : 0, hand: [870, 1330 - 30 * br], hand2: [210, 1330 - 30 * br] }); const o = [540, 1265 - 6 * br], w = 1 + 0.09 * br;
    for (const q of [-1, 1]) { const X = (v) => 540 + q * v * w; shape(g, `M${X(16)} ${o[1] + 130} C${X(30)} ${o[1] + 10} ${X(130)} ${o[1] - 10} ${X(176)} ${o[1] + 130} C${X(226)} ${o[1] + 290} ${X(216)} ${o[1] + 410} ${X(130)} ${o[1] + 400} C${X(60)} ${o[1] + 396} ${X(20)} ${o[1] + 350} ${X(16)} ${o[1] + 250} Z`, { fill: '#3a0722', stroke: P.hot, lw: 5, glow: 16 }); } line(g, [[540, o[1] - 62], [540, o[1] + 50]], { lw: 26, color: P.hot }); line(g, [[540, o[1] - 62], [540, o[1] + 50]], { lw: 16, color: '#3a0722', glow: 0 }); glow(g, 540, 1450, 330, '#ff2f6c', 0.35 + 0.35 * br);
    const stem = (P0, k) => line(g, P0.slice(0, Math.max(2, Math.round(P0.length * k))), { lw: 8, color: P.rose, glow: 10 }), curve = (a, b, d, n = 16) => Array.from({ length: n + 1 }, (_, i) => { const q = i / n; return [(1 - q) ** 2 * a[0] + 2 * q * (1 - q) * b[0] + q * q * d[0], (1 - q) ** 2 * a[1] + 2 * q * (1 - q) * b[1] + q * q * d[1]]; }); stem([[540, 1215], [540, 1290], [540, 1330]], 1);
    let n = 0; for (const q of [-1, 1]) { const X = (x) => 540 + q * x * w, main = curve([540, 1325], [X(70), 1380], [X(92), 1590]); stem(main, grow); for (const [i, x, y] of [[3, 120, 1345], [6, 160, 1430], [9, 158, 1520], [12, 46, 1560], [16, 104, 1610], [7, 44, 1455]]) { const a = main[i], k = clamp(grow * 1.5 - i / 24), e = [X(x), y]; if (k > 0.05) { const L = curve(a, [(a[0] + e[0]) / 2, a[1] + 6], e, 8); line(g, L.slice(0, Math.max(2, Math.round(9 * k))), { lw: 5, color: P.rose, glow: 6 }); leaf(g, lerp(a[0], e[0], 0.5), lerp(a[1], e[1], 0.5), 0.5 * k, q > 0 ? 0.5 : 2.4); } const u = open(n++); rose(g, ...e, (0.95 + 0.14 * br) * u, T, i); spark(g, e[0], e[1] - 30, 16 * u * (1 + 0.3 * Math.sin(T * 6 + n)), {}); } }
    if (ex > 0) { const r = rng(21); for (let i = 0; i < 34; i++) { const d = r() * 0.5, q = clamp((ex - d) / 0.55); if (q > 0 && q < 1) { const e = i % 2 ? 1 : -1, x = 540 + e * (200 + 420 * q * (0.5 + 0.6 * r())), y = 1200 - 60 * q - 420 * q * q * (0.2 + r()); i % 4 ? spark(g, x + 30 * Math.sin(T * 3 + i), y, 24 * (1 - q * 0.5), { a: Math.sin(q * Math.PI) }) : butterfly(g, x, y, 0.6 + 0.3 * r(), T + i, { a: Math.sin(q * Math.PI), color: i % 8 ? P.hot : P.gold, r: -0.5 }); } } }
  }); drift(g, T, 24, 23);
}
// the sheet flies off and he stands there again
function back_(g, t, c) {
  const T = c.T, lift = ease((t - c.at(28.16)) / 1.15), land = clamp(t / 1.2), legs = ease((t - c.at(27.3)) / 0.7), y = lerp(1470, 1610, ease(land)); night(g, T);
  cam(g, 540, 1030, lerp(1.02, 1.12, ease(t / 2.6)), () => {
    moon(g, 540, 960, 380); city(g, 1610, T, { seed: 61 }); roof(g, 1610); const gy = lerp(0, -1150, lift ** 1.6), s = 1.15;
    const her = figure(g, 'girl', { x: 225, y: 1610, s: 1.1, T, wind: 0.6, head: -0.12 - 0.05 * lift, hl: lift > 0.2 ? [lerp(190, 300, lift), lerp(1290, 1120, lift)] : undefined, hr: lift > 0.2 ? [lerp(290, 345, lift), lerp(1290, 1115, lift)] : undefined });
    if (legs > 0) { g.save(); g.beginPath(); const edge = lerp(y - 20, y - 850, lift); g.rect(-400, lift > 0 ? edge : y - 130 * legs, 2000, 2400); g.clip(); const f = figure(g, 'boy', { x: 690, y, s, dir: -1, T, head: -0.06, al: [-30 - 50 * lift, lerp(166, 60, lift)], ar: [30 + 50 * lift, lerp(166, 60, lift)] }); glow(g, ...f.chest, 260, P.gold, 0.5 * lift); heart(g, f.chest[0], f.chest[1] + 30, 0.55 * lift * (1 + 0.08 * Math.sin(T * 7)), { fill: '#e01f58', stroke: P.gold, lw: 4 }); g.restore(); }
    const q = 1 - lift; ghost(g, { x: 690 + 60 * Math.sin(lift * 5), y: y - 30 * (1 - land) - 120 * legs * (1 - lift) * 0.55 + gy, s: s * lerp(1, 0.8, lift), dir: -1, T: T * (1 + lift), look: 0.9, a: clamp(q * 2.2), r: 0.25 * Math.sin(lift * 6), blink: lift > 0 ? 0.9 : 0, mouth: 'smile', hand: lift > 0 ? undefined : [560, y - 260] });
    const e = [690, lerp(y - 60, y - 900, lift)]; if (lift > 0 && lift < 1) { for (let i = 0; i < 18; i++) spark(g, e[0] - 170 + i * 20, e[1] + 26 * Math.sin(i * 1.7 + T * 6), 24 + 10 * Math.sin(i * 3), { a: 0.85 * clamp((1 - lift) * 2.5), halo: 0.35 }); } for (let i = 0; i < 24; i++) { const r = rng(i + 40), k = (t * 0.8 + r()) % 1; spark(g, 540 + 300 * r(), 1610 - 640 * k, 18 * (1 - k), { a: Math.sin(k * Math.PI) * legs }); } shower(g, 690, 1180, t - c.at(28.95), { n: 30, v: 900, hearts: 0.5 });
  }); drift(g, T, 20, 27);
}
// human: they hold each other
function human(g, t, c) {
  const T = c.T, k = ease((t - 0.02) / 0.5), b = Math.max(0, Math.sin((t - 0.1) * TAU / 0.67)) ** 6; night(g, T);
  cam(g, 540, lerp(1030, 1010, k), lerp(1.06, 1.2, ease(t / 2.4)), () => {
    moon(g, 540, 1000, 410 + 6 * b); city(g, 1610, T, { seed: 61 }); roof(g, 1610); for (let i = 0; i < 3; i++) { const q = ((t * 0.62 + i / 3) % 1); if (t > q / 0.62) heart(g, 540, 1130, 1 + 6.5 * out(q, 2), { fill: null, stroke: i % 2 ? P.gold : P.rose, lw: 7, a: 0.55 * (1 - q) }); } shower(g, 540, 1180, t - 0.1, { n: 60, v: 1500, hearts: 0.7, life: 2.2 });
    const him = { x: lerp(690, 606, k), y: 1610, s: 1.17, dir: -1, T, r: 0.035 * k, head: 0.12 * k, hr: [lerp(560, 408, k), lerp(1250, 1232, k)], late: [1] }, B = figure(g, 'boy', him); const A = figure(g, 'girl', { x: lerp(330, 446, k), y: 1610 - 20 * k, s: 1.12, T, r: 0.06 * k, wind: 0.75, head: -0.02 + 0.16 * k, feet: [[0, 0], [-34 * k, -40 * k]], hl: [lerp(430, 598, k), lerp(1260, 1150, k)], hr: [lerp(450, 664, k), lerp(1260, 1104, k)], late: [0, 1] }); A.arms[1](); B.arms[1](); A.arms[0]();
    glow(g, 530, 1210, 330, P.gold, 0.28 + 0.3 * b); heart(g, 540, 735 - 10 * Math.sin(T * 2), 0.85 * cue(t, 0.35, 0.45, back) * (1 + 0.14 * b), { fill: '#e01f58', stroke: P.gold, lw: 5, halo: 0.6 });
    for (let i = 0; i < 20; i++) { const a = i * TAU / 20 + T * 0.1; spark(g, 540 + Math.cos(a) * 420, 1000 + Math.sin(a) * 420, (16 + 9 * (i % 3)) * k * (1 + 0.35 * Math.sin(T * 5 + i * 2))); }
  }); drift(g, T, 30, 31, { hearts: 0.5 });
}

export default { title: 'human', style: 4, pages, scenes: [[0, said], [2.5, looks], [4.72, hit], [8.02, dead], [10.18, touch], [14.45, want], [17.4, there], [19.95, balloon], [22.62, breathing], [26.7, back_], [29.42, human]] };
