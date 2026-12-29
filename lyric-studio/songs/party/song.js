// Neon look. The words themselves are in text.js, which is not in the repo.
import {
  W, H, HZ, C, clamp, lerp, out, inn, smooth, back, lin, cue, mix, rng, at, poly, rect, circle, haze, type,
  sky, city, ground, dust, rain, rays, burst, shock, streaks, flash, hud, person, run, walk, bust, wolf, crown,
} from '../../engine/lib.js';
import { shake, path, line, dimmed, markup, fire, note, car, snake, eagle, bolt, smoke, mountain, spot } from '../../engine/parts.js';
import { devil, moon, rock } from '../stahl/song.js';
import words from './text.js';

const FIRE = '#ff5a10';
const walker = (g, t, o) => person(g, { side: true, ...o, pose: { ...walk(t * 1.5), ...o.pose } });

// 1  the world cracks behind him
function world(g, t, c) {
  const hit = c.w(3), k = cue(t, hit - 0.03, 0.5), j = shake(t, hit, 20);
  sky(g, C.red, c.T, { ring: false, power: 0.7 }); haze(g, 540, 930, 620, FIRE, 0.5 * k + 0.15);
  const half = (q) => at(g, 540 + j + q * 40 * k, 930, () => {
    g.beginPath(); g.moveTo(-30, -340); for (const [x, y] of [[26, -220], [-34, -110], [30, 10], [-26, 120], [24, 230], [-14, 340]]) g.lineTo(x * (0.2 + k), y); g.arc(0, 0, 340, Math.PI / 2, -Math.PI / 2, q > 0); g.closePath();
    g.fillStyle = '#08080c'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 9; g.stroke(); g.save(); g.clip();
    g.globalAlpha = 0.65; for (let i = -3; i <= 3; i++) { const y = i * 92, w = Math.sqrt(Math.max(0, 340 ** 2 - y * y)); g.beginPath(); g.ellipse(0, y, w, w * 0.16, 0, 0, 7); g.strokeStyle = dimmed(C.red, 0.6); g.lineWidth = 4; g.stroke(); }
    for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(0, 0, Math.abs(340 * Math.cos(t * 0.5 + i * 0.5236)), 340, 0, 0, 7); g.stroke(); } g.globalAlpha = 1; g.restore();
  }, { r: q * 0.05 * k });
  half(-1); half(1);
  if (k) { haze(g, 540, 930, 260, C.gold, k); burst(g, 540, 930, t - hit, { n: 46, colors: [FIRE, C.gold, C.red], v: 1500, seed: 3 }); flash(g, t - hit, 0.5); shock(g, 540, 930, t - hit, C.red, { r: 1000 }); }
  ground(g, C.red, c.T); person(g, { x: 540, y: HZ + 210, h: 560, color: C.red, back: true, eyes: null });
  dust(g, c.T, FIRE, 70, { up: 260 });
}
// barrel with burning money
function burn(g, t, c) {
  const hit = c.w(7), k = cue(t, hit - 0.1, 0.35);
  sky(g, FIRE, c.T, { ring: false, power: 0.6 }); city(g, { seed: 6, a: 0.5 }); ground(g, FIRE, c.T);
  const o = person(g, { x: 270, h: 660, color: C.red, side: true, pose: { aL: [10, 20], aR: [78, 92], lean: 4, lL: [-6, -8], lR: [6, 2] } });
  fire(g, 720, 1020, 330, 330 + 330 * k, c.T, { n: 9 });
  for (let i = 0; i < 9; i++) { const q = (t * 1.5 + i / 9) % 1; at(g, lerp(o.handR[0] + 30, 720, q) + 30 * Math.sin(i * 3), o.handR[1] - 210 * Math.sin(q * 2.6) + 120 * q, () => note(g, 0.8, q * 5 + i, clamp(q * 2 - 1)), { a: 1 - inn(clamp((q - 0.8) / 0.2)) }); }
  rect(g, 590, 1010, 260, 340, { fill: '#0b0b10', stroke: C.red, lw: 8 }); for (const y of [1110, 1230]) line(g, [[592, y], [848, y]], C.red, 6); for (let i = 0; i < 4; i++) { rect(g, 625 + i * 52, 1262, 26, 48, { fill: FIRE }); haze(g, 638 + i * 52, 1286, 60, FIRE, 0.8); }
  flash(g, t - hit, 0.4, FIRE); burst(g, 720, 980, t - hit, { n: 50, colors: [FIRE, C.gold], v: 1500, grav: -300, seed: 9, s: 0.6 });
  hud(g, t - 0.1, 'KOHLE', `${Math.max(0, Math.round(50000 * (1 - t / c.dur))).toLocaleString('de-DE')} €`, C.red); dust(g, c.T, FIRE, 90, { up: 420 });
}
// 2  hammer on the anvil
function forge(g, t, c) {
  const P = 0.246, q = (t / P / 2) % 1, up = q < 0.6 ? smooth(q / 0.6) : 1 - inn((q - 0.6) / 0.4), since = ((t / P / 2) % 1) * P * 2;
  sky(g, C.red, c.T, { ring: false, power: 0.4 }); for (let i = 0; i < 9; i++) rect(g, -60 + i * 134, 560, 132, HZ - 560, { fill: '#0a0a0e', stroke: '#17171e', lw: 3 }); ground(g, C.red, c.T);
  rect(g, 40, 760, 210, HZ - 760, { fill: '#0b0b10', stroke: C.red, lw: 7 }); path(g, `M80 1240 L80 1010 C80 900 210 900 210 1010 L210 1240 Z`, { fill: '#050506', stroke: FIRE, lw: 6 }); fire(g, 145, 1236, 110, 240, c.T, { n: 4 });
  const a = lerp(62, 168, up), o = person(g, { x: 420, h: 700, color: C.red, side: true, pose: { lean: lerp(20, -2, up), aL: [40, 70], aR: [a, a + 12], lL: [-20, -26], lR: [22, 4] } });
  at(g, ...o.handR, () => { line(g, [[-40, 0], [150, 0]], '#8a6a3a', 18); rect(g, 120, -52, 76, 112, { fill: '#16161c', stroke: C.white, lw: 6 }); }, { r: lerp(0.35, -1.5, up) });
  path(g, 'M620 1110 L900 1110 L1000 1130 C950 1180 880 1190 850 1200 L850 1260 L910 1330 L640 1330 L700 1260 L700 1200 C660 1190 630 1160 620 1110 Z', { fill: '#101016', stroke: C.white, lw: 7 });
  rect(g, 650, 1086, 190, 24, { fill: mix('#ff5a10', '#fff2c0', 1 - since / (P * 2)) }); haze(g, 745, 1096, 260, FIRE, 0.9);
  if (t > P * 2 || since < 0.3) burst(g, 745, 1090, since, { n: 26, colors: [C.gold, FIRE, C.white], v: 1300, seed: Math.floor(t / P / 2) + 3, life: 0.45, s: 0.5 });
  dust(g, c.T, FIRE, 60, { up: 300 });
}
function sleepless(g, t, c) {
  const hit = c.w(7);
  sky(g, C.ice, c.T, { ring: false, power: 0.32 }); rect(g, 110, 620, 330, 430, { fill: '#0a1020', stroke: C.ice, lw: 7 }); g.save(); g.beginPath(); g.rect(114, 624, 322, 422); g.clip(); circle(g, 310, 760, 74, { fill: '#e8edff' }); haze(g, 310, 760, 260, '#8fb2ff', 0.6); city(g, { seed: 12, a: 0.7, light: C.ice }); g.restore(); line(g, [[275, 620], [275, 1050]], C.ice, 6);
  poly(g, [[190, 1050], [430, 1050], [900, H], [360, H]], { fill: 'rgba(90,140,255,.08)' }); ground(g, C.ice, c.T, { grid: false });
  rect(g, 380, 1210, 690, 90, { fill: '#0c0f18', stroke: C.ice, lw: 7 }); rect(g, 1010, 1010, 40, HZ - 1010, { fill: '#0c0f18', stroke: C.ice, lw: 7 }); path(g, 'M800 1206 C800 1150 1000 1150 1000 1206 Z', { fill: '#18203a', stroke: C.ice, lw: 6 }); for (const x of [400, 1040]) line(g, [[x, 1300], [x, HZ]], C.ice, 10);
  person(g, { x: 560, y: HZ + 4, h: 640, color: C.ice, eyes: C.red, dir: -1, side: true, pose: { sit: 28, lean: 22, head: 6 + 6 * cue(t, hit, 0.2), lL: [84, 4], lR: [90, 8], aL: [40, 70], aR: [46, 76] } });
  const m = 3 * 60 + 12 + Math.floor(t * 95), blink = Math.sin(c.T * 14) > 0 ? ':' : ' ';
  g.beginPath(); g.roundRect(560, 680, 400, 180, 20); g.fillStyle = '#050508'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 7; g.stroke(); type(g, `0${Math.floor(m / 60)}${blink}${String(m % 60).padStart(2, '0')}`, 760, 776, 140, C.red, { sp: 6 }); haze(g, 760, 770, 300, C.red, 0.35);
  hud(g, t - 0.12, 'SCHLAF', '0 STD.', C.red); dust(g, c.T, C.ice);
}
// 3  the wall and the summit
function ascent(g, t, c) {
  const y = t * 260, j = 6 * Math.sin(t * 9);
  sky(g, C.ice, c.T, { ring: false, power: 0.45 }); for (const [x, h, k] of [[120, 760, 0.3], [900, 900, 0.35]]) mountain(g, [[x - 420, H], [x, h + y * 0.3], [x + 420, H]], dimmed(C.ice, 0.6), k);
  const r = rng(3), e = []; for (let i = 0; i < 16; i++) e.push([560 + i * -14 + (r() - 0.5) * 130 + (i % 2) * 70, -200 + i * 170 + (y % 340)]);
  poly(g, [...e, [1500, H + 600], [1500, -300]], { fill: '#0a0b11', stroke: C.red, lw: 9 }); for (let i = 1; i < 15; i++) line(g, [e[i], [e[i][0] + 210, e[i][1] + 60], [e[i][0] + 330, e[i][1] + 190]], '#3a1118', 5);
  line(g, [[600, 300], [430, 1000 + j]], C.gold, 5);
  const s = Math.sin(t * 7.6); person(g, { x: 400, y: 1390 + j, h: 620, color: C.gold, side: true, pose: { lean: 10, aL: [130 + 22 * s, 150 + 14 * s], aR: [138 - 22 * s, 158 - 14 * s], lL: [46 + 24 * s, -24], lR: [46 - 24 * s, -24] } });
  for (let i = 0; i < 6; i++) { const q = (t * 0.9 + i / 6) % 1; at(g, 560 - 160 * q - r() * 100, 760 + 1200 * q * q, () => rock(g, 16 + 16 * r(), i), { r: q * 9 }); }
  streaks(g, c.T, '#9db8ff', { v: 2600, a: 0.4, y1: H }); hud(g, t - 0.12, 'HÖHE', `${Math.round(lerp(5200, 8600, t / c.dur)).toLocaleString('de-DE')} M`, C.gold, { bar: 0.6 + 0.36 * (t / c.dur), y: 1660 });
}
function summit(g, t, c) {
  sky(g, C.gold, c.T, { ring: false, power: 0.5 }); moon(g, 900, c.T); rays(g, 540, 900, C.gold, c.T, { a: 0.4, n: 16 });
  mountain(g, [[-300, H], [-20, 1330], [130, H]], dimmed(C.ice, 0.7)); mountain(g, [[900, H], [1080, 1290], [1400, H]], dimmed(C.ice, 0.7)); mountain(g, [[60, H + 100], [540, 1290], [1020, H + 100]], C.red, 0.26);
  const k = cue(t, 0, 0.22, back); person(g, { x: 540, y: 1312, h: 480, color: C.gold, pose: { aL: [lerp(-8, -118, k), lerp(-4, -130, k)], aR: [lerp(8, 118, k), lerp(4, 130, k)], lL: [-10, -4], lR: [10, 4] } });
  flash(g, t, 0.5, C.gold); shock(g, 540, 1100, t, C.gold, { r: 1000 }); for (let i = 0; i < 4; i++) haze(g, ((i * 380 + t * 130) % 1500) - 200, 1560 + i * 60, 420, '#8fa8e0', 0.28); dust(g, c.T, C.white, 60, { up: -160 });
}
// 4  he does not even turn around
function ignore(g, t, c) {
  const hate = c.w(2); sky(g, C.red, c.T, { ring: false, power: 0.5 }); city(g, { seed: 16, a: 0.45 }); ground(g, C.red, c.T, { speed: -0.8 });
  const r = rng(4); for (let i = 0; i < 15; i++) { const b = i < 8, x = b ? -20 + i * 155 : 40 + (i - 8) * 165; person(g, { x, y: HZ + (b ? 0 : 30), h: (b ? 380 : 440) + r() * 40, color: '#5a1720', eyes: t > hate ? C.red : '#7a2a33', lw: 4, look: i % 3 ? 'hood' : 'cap', pose: { aR: [40 + 20 * Math.sin(t * 9 + i), 130], head: (540 - x) / 50 } }); }
  const p = walk(t * 1.5); person(g, { x: 540, y: HZ + 260 + 40 * t, h: 780 + 60 * t, color: C.gold, pose: { lL: [-4, 0], lR: [4, 0], aL: [-10, p.aL[0] / 3], aR: [10, p.aR[0] / 3], lift: 2 * Math.abs(Math.sin(t * 9.4)), head: 2 * Math.sin(t * 4.7) } });
  dust(g, c.T, C.red);
}
function cent(g, t, c) {
  const hit = c.w(5), crack = c.w(7), k = clamp(t / hit), y = lerp(560, 1360, inn(k)), q = t - hit;
  sky(g, C.red, c.T, { ring: false, power: 0.35 }); spot(g, 540, 380, 540, 1500, 360, '#ffe9b0', 0.35); ground(g, C.red, c.T);
  g.beginPath(); g.ellipse(540, 1400, 330, 74, 0, 0, 7); g.strokeStyle = C.gold; g.lineWidth = 5; g.globalAlpha = 0.6; g.stroke(); g.globalAlpha = 1;
  const w = q > 0 ? 1 : Math.abs(Math.cos(t * 13)), Y = q > 0 ? 1120 : y - 260; at(g, 540, Math.min(Y, 1120), () => { g.scale(Math.max(0.08, w), 1); circle(g, 0, 0, 230, { fill: '#2a1408', stroke: '#e08a4a', lw: 12 }); circle(g, 0, 0, 190, { stroke: '#8a4f28', lw: 5 }); type(g, '1', -8, -14, 250, '#ffc79a'); type(g, 'CENT', 0, 142, 56, '#ffc79a', { sp: 6 }); if (t > crack) line(g, [[-40, -228], [10, -120], [-30, -20], [40, 90], [0, 228]], '#050506', 14); });
  flash(g, q, 0.2); flash(g, t - crack, 0.35, C.red); shock(g, 540, 1350, q, C.gold); burst(g, 540, 1340, q, { n: 30, colors: ['#e08a4a', C.white], v: 1000, seed: 4 });
  hud(g, t - 0.1, 'IHR WERT', t > crack ? '0,01 €' : '…', C.red, { y: 1580 }); dust(g, c.T, C.red);
}
// 5  microphone, then the stairs into the light
function mic(g, t, c) {
  const hit = c.w(3), k = cue(t, 0, 0.3, back); sky(g, C.gold, c.T, { ring: false, power: 0.4 }); rays(g, 540, 850, C.gold, c.T, { a: 0.25 + 0.4 * (t > hit), n: 16 }); ground(g, C.gold, c.T);
  fire(g, 540, HZ + 20, 900, 230 + 330 * cue(t, hit, 0.3), c.T, { n: 15 });
  at(g, 540, 1020 + 300 * (1 - k), () => {
    line(g, [[0, 40], [0, 420]], C.red, 150); line(g, [[0, 40], [0, 420]], '#0b0b10', 132); line(g, [[-40, 60], [-40, 400]], dimmed(C.red, 0.4), 6); rect(g, -88, -20, 176, 60, { fill: '#17171e', stroke: C.gold, lw: 7 });
    g.save(); g.beginPath(); g.arc(0, -150, 150, 0, 7); g.fillStyle = '#0d0d12'; g.fill(); g.clip(); for (let i = -9; i < 10; i++) { line(g, [[i * 34 - 160, -310], [i * 34 + 160, 10]], '#66666f', 4); line(g, [[i * 34 + 160, -310], [i * 34 - 160, 10]], '#66666f', 4); } g.restore(); circle(g, 0, -150, 150, { stroke: C.gold, lw: 10 }); rect(g, -154, -166, 308, 32, { fill: '#17171e', stroke: C.gold, lw: 5 });
    for (const [i, y] of [150, 232, 314].entries()) { g.beginPath(); g.roundRect(-94, y, 206, 74, 36); g.fillStyle = C.ink; g.fill(); g.strokeStyle = C.red; g.lineWidth = 7; g.stroke(); void i; }
  }, { r: 0.1 * Math.sin(t * 3) - 0.1, s: 1 + 0.06 * c.bass });
  for (let i = 0; i < 3; i++) shock(g, 540, 850, t - hit - i * 0.12, i ? C.gold : C.white, { r: 900 }); flash(g, t - hit, 0.4); dust(g, c.T, FIRE, 80, { up: 380 });
}
function gate(g, t, c) {
  const hit = c.w(7), k = cue(t, hit - 0.08, 0.3), n = 9; sky(g, C.gold, c.T, { ring: false, power: 0.3 }); rays(g, 540, 850, C.gold, c.T, { a: 0.7 * k, n: 18 }); haze(g, 540, 850, 760, C.gold, 0.3 + 0.6 * k);
  rect(g, 360, 620, 360, 460, { fill: mix('#120d02', '#fff3c4', 0.15 + 0.85 * k), stroke: C.gold, lw: 9 }); for (const q of [-1, 1]) { const w = 180 * (1 - 0.86 * k); poly(g, [[540 + q * 180, 620], [540 + q * (180 - w), 620 - 30 * k], [540 + q * (180 - w), 1080 + 30 * k], [540 + q * 180, 1080]], { fill: '#0e0b04', stroke: C.gold, lw: 6 }); }
  for (let i = 0; i < n; i++) { const f = (i / n) ** 1.35, y = lerp(1080, 1900, f), y2 = lerp(1080, 1900, ((i + 1) / n) ** 1.35), w = lerp(210, 780, f), w2 = lerp(210, 780, ((i + 1) / n) ** 1.35), lit = cue(t, hit * (1 - (i + 1) / n), 0.1); poly(g, [[540 - w2, y2], [540 + w2, y2], [540 + w, y], [540 - w, y]], { fill: mix('#08080b', '#3a2c05', lit), stroke: mix('#3a3110', C.gold, lit), lw: 6 }); }
  const q = clamp(t / (hit + 0.1)); person(g, { x: 540, y: lerp(1800, 1180, q), h: lerp(700, 380, q), color: C.red, back: true, eyes: null, pose: { lL: [-4, 0], lR: [4, 0], lift: 3 * Math.abs(Math.sin(t * 9)), aL: [-10, -4], aR: [10, 4] } }); flash(g, t - hit, 0.6, '#fff3c4'); dust(g, c.T, C.gold, 80, { up: 220 });
}
// 6  the train does not stop
function train(g, t, c) {
  const hit = c.w(5), k = inn(clamp(t / (hit + 0.02))), s = lerp(0.16, 1.05, k) + 0.12 * Math.max(0, t - hit), j = shake(t, hit, 26) + 5 * Math.sin(t * 50) * k; sky(g, C.ice, c.T, { ring: false, power: 0.4 }); city(g, { seed: 26, a: 0.35 }); ground(g, C.red, c.T, { grid: false });
  for (const q of [-1, 1]) line(g, [[540 + q * 16, HZ - 90], [540 + q * 420, H + 60]], '#a9b4cc', 12); for (let i = 0; i < 12; i++) { const f = ((i + t * 5) % 12) / 12, y = lerp(HZ - 80, H + 60, f ** 2), w = lerp(30, 560, f ** 2); line(g, [[540 - w, y], [540 + w, y]], '#2c2c36', 4 + 22 * f * f); }
  at(g, 540 + j, lerp(HZ - 80, 1740, k), () => {
    haze(g, 0, -420, 700, '#fff0c0', 0.5); path(g, 'M-330 0 L-330 -640 C-330 -790 -220 -850 0 -850 C220 -850 330 -790 330 -640 L330 0 Z', { fill: '#0a0a0f', stroke: C.red, lw: 14 }); path(g, 'M-250 -500 L-250 -650 C-240 -720 -170 -760 0 -760 C170 -760 240 -720 250 -650 L250 -500 Z', { fill: '#12141d', stroke: C.red, lw: 8 }); line(g, [[0, -756], [0, -500]], C.red, 7); type(g, '361', 0, -800, 60, C.gold);
    for (const q of [-1, 1]) { circle(g, q * 205, -330, 62, { fill: '#fffbe8' }); haze(g, q * 205, -330, 420, '#fff0c0', 1); } for (let i = 0; i < 4; i++) line(g, [[-240 + i * 14, -180 + i * 34], [240 - i * 14, -180 + i * 34]], C.red, 8); poly(g, [[-300, -40], [300, -40], [230, 70], [-230, 70]], { fill: '#0d0d12', stroke: C.red, lw: 9 });
  }, { s });
  if (t < hit) { for (let i = 0; i < 8; i++) poly(g, [[i * 150 - 60, 1490], [i * 150 + 15, 1490], [i * 150 - 15, 1570], [i * 150 - 90, 1570]], { fill: i % 2 ? '#f3f3f7' : C.red }); line(g, [[-50, 1490], [1130, 1490]], C.white, 6); line(g, [[-50, 1570], [1130, 1570]], C.white, 6); at(g, 200, 1390, () => { poly(g, Array.from({ length: 8 }, (_, i) => [92 * Math.cos(i * 0.785 + 0.39), 92 * Math.sin(i * 0.785 + 0.39)]), { fill: '#a30f1e', stroke: C.white, lw: 7 }); type(g, 'STOP', 0, 4, 66); }); } else { burst(g, 540, 1500, t - hit, { n: 70, colors: [C.red, C.white, '#f3f3f7'], v: 2300, seed: 6, s: 1.7 }); flash(g, t - hit, 0.7); shock(g, 540, 1400, t - hit, C.white, { r: 1200 }); }
  streaks(g, c.T, C.red, { a: 0.4 });
}
// 7  family: out in the rain, light in the window
function home(g, t, c) {
  const k = cue(t, c.w(3) - 0.1, 0.4); sky(g, C.ice, c.T, { ring: false, power: 0.4 }); rect(g, 330, 560, 820, HZ - 560, { fill: '#090b12', stroke: C.ice, lw: 7 });
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const big = j === 1 && i === 1; if (!big && !(j === 1 && i === 2) && !(j === 2 && (i === 1 || i === 2))) rect(g, 380 + i * 185, 610 + j * 180, 110, 120, { fill: '#0f1422', stroke: '#22345f', lw: 5 }); }
  haze(g, 720, 890, 560, C.gold, 0.35 + 0.5 * k); rect(g, 560, 770, 320, 260, { fill: mix('#2a2006', '#ffdf83', 0.35 + 0.5 * k), stroke: C.gold, lw: 9 }); g.save(); g.beginPath(); g.rect(566, 776, 308, 248); g.clip(); person(g, { x: 665, y: 1170, h: 370, color: '#6b4a00', look: 'bun', eyes: null, fill: '#0b0802', pose: { aR: [40, 70] } }); person(g, { x: 775, y: 1150, h: 270, color: '#6b4a00', look: 'none', eyes: null, fill: '#0b0802', pose: { aL: [-30, -60], aR: [150 + 14 * Math.sin(t * 9), 170 + 20 * Math.sin(t * 9)] } }); g.restore(); line(g, [[720, 770], [720, 1030]], '#5c4300', 5);
  ground(g, C.ice, c.T); poly(g, [[560, HZ], [880, HZ], [700, H], [100, H]], { fill: `rgba(255,200,60,${0.1 + 0.12 * k})` }); person(g, { x: 215, y: HZ + 170, h: 640, color: C.ice, side: true, eyes: C.gold, pose: { head: -16, aL: [-6, 10], aR: [8, 20] } }); rain(g, c.T, '#9db8ff', 110, 0.55);
}
function hourglass(g, t, c) {
  const hit = c.w(7), k = clamp(t / c.dur), top = lerp(150, 60, k); sky(g, C.gold, c.T, { ring: false, power: 0.4 }); rays(g, 540, 1000, C.gold, c.T, { a: 0.22, n: 14 }); ground(g, C.gold, c.T);
  const P = 'M-220 -400 C-220 -190 -40 -90 -26 0 C-40 90 -220 190 -220 400 L220 400 C220 190 40 90 26 0 C40 -90 220 -190 220 -400 Z';
  at(g, 540, 990, () => { const p = new Path2D(P); g.fillStyle = '#0a0905'; g.fill(p); g.save(); g.clip(p); const f = '#e0a512'; rect(g, -230, -top - 170 + 90 * k, 460, 700, { fill: f }); rect(g, -230, 0, 460, 420, { fill: '#0a0905' }); g.beginPath(); g.moveTo(-230, 410); g.quadraticCurveTo(0, 290 - 210 * k, 230, 410); g.fillStyle = f; g.fill(); line(g, [[0, 0], [0, 400]], C.gold, 9); g.restore(); path(g, P, { stroke: C.gold, lw: 9 }); for (const q of [-1, 1]) rect(g, -270, q * 420 - 28, 540, 56, { fill: '#120d03', stroke: C.gold, lw: 8 }); });
  for (const [x, h, l] of [[190, 470, 'bun'], [300, 330, 'none'], [790, 560, 'hood'], [905, 450, 'hair']]) person(g, { x, y: HZ + 60, h, color: l === 'hood' ? C.red : C.gold, look: l, eyes: null });
  if (t > hit) { shock(g, 540, 990, t - hit, C.gold); } hud(g, t - 0.1, 'FAMILIE', `${String(Math.floor(c.T * 2.1) % 60).padStart(2, '0')} / 60 MIN`, C.gold, { y: 1580 }); dust(g, c.T, C.gold, 70, { up: 120 });
}
// 8  down, up again, fight
function ringUp(g, t, c) {
  const k = cue(t, c.w(1) - 0.05, 0.6, smooth); sky(g, C.red, c.T, { ring: false, power: 0.4 }); spot(g, 540, 380, 540, 1500, 480, '#ffe9c0', 0.4); const r = rng(11); for (let i = 0; i < 24; i++) { circle(g, i * 48, 1150 - r() * 60, 34, { fill: '#07070a', stroke: '#2a1015', lw: 4 }); if (Math.sin(c.T * 9 + i * 7) > 0.96) haze(g, i * 48, 1110, 160, C.white, 1); }
  rect(g, -50, 1290, 1180, 700, { fill: '#0c0c12', stroke: C.red, lw: 8 }); for (const [i, y] of [900, 1010, 1120].entries()) line(g, [[-50, y], [540, y + 10 + 4 * Math.sin(t * 6 + i)], [1130, y]], i === 1 ? C.white : C.red, 9); for (const x of [70, 1010]) rect(g, x - 26, 840, 52, 460, { fill: '#14141b', stroke: C.red, lw: 7 });
  const o = person(g, { x: 540, y: 1520, h: 680, color: C.gold, side: true, pose: { lean: lerp(62, 8, k), head: lerp(20, 0, k), lL: [lerp(-20, -18, k), lerp(-95, -24, k)], lR: [lerp(95, 20, k), lerp(-10, 6, k)], aL: [lerp(20, 60, k), lerp(-10, 150, k)], aR: [lerp(-6, 66, k), lerp(-4, 156, k)] } }); for (const h of [o.handL, o.handR]) circle(g, ...h, 44, { fill: '#7a0d18', stroke: C.red, lw: 7 });
  type(g, t < c.w(3) ? String(Math.min(9, 6 + Math.floor(t * 5))) : 'WEITER', 540, 770, t < c.w(3) ? 210 : 130, t < c.w(3) ? C.white : C.gold); dust(g, c.T, C.red);
}
function duel(g, t, c) {
  const end = c.w(9), P = 0.246, n = Math.floor(t / P), q = (t / P) % 1, done = t >= end, p = done ? 1 : Math.sin(clamp(q * 1.5) * Math.PI), j = shake(t, end, 26); sky(g, C.red, c.T, { ring: false, power: 0.7 }); rays(g, 760, 900, C.red, c.T, { a: 0.3, n: 12, spin: -0.4 }); ground(g, C.red, c.T);
  const e = Math.max(0, t - end); if (!done) { person(g, { x: 790 + 16 * p, y: HZ + 60, h: 1000, dir: -1, side: true, color: '#8a1220', eyes: C.red, lw: 5, pose: { lean: 8 - 14 * p, aL: [60, 150], aR: [70, 140], lL: [-20, -24], lR: [20, 6] } }); } else { burst(g, 780, 960, e, { n: 90, colors: ['#8a1220', C.red, '#22060a', C.white], v: 2100, seed: 21, s: 2.2, life: 1.4 }); flash(g, e, 0.7); shock(g, 760, 900, e, C.white, { r: 1200 }); }
  const L = n % 2 === 0, o = person(g, { x: 330 + j + (done ? 50 : 0), y: HZ + 60, h: 700, side: true, color: C.gold, pose: { lean: 12 + 10 * p, lL: [-28, -36], lR: [28, 6], aL: L || done ? [lerp(50, 96, p), lerp(150, 98, p)] : [50, 150], aR: !L || done ? [lerp(56, 100, p), lerp(156, 102, p)] : [56, 156] } }); for (const h of [o.handL, o.handR]) circle(g, ...h, 46, { fill: '#7a0d18', stroke: C.red, lw: 7 });
  if (!done && q > 0.3) burst(g, 660, 960, (q - 0.3) * P, { n: 14, colors: [C.white, C.gold], v: 1100, seed: n, life: 0.3, s: 0.6 }); hud(g, t - 0.1, 'RUNDE', String(12 + n), C.gold, { y: 1560 }); dust(g, c.T, C.red);
}
// 9  the rock on his shoulders, then the mountain splits
function atlas(g, t, c) {
  const k = cue(t, c.w(3) - 0.15, 0.35, back), j = 4 * Math.sin(t * 40) * (1 - k); sky(g, C.gold, c.T, { ring: false, power: 0.4 }); rays(g, 540, 800, C.gold, c.T, { a: 0.35 * k, n: 14 }); ground(g, C.gold, c.T);
  at(g, 540 + j, lerp(800, 715, k), () => { poly(g, [[-350, -40], [-300, -190], [-170, -250], [-40, -300], [130, -270], [270, -210], [350, -70], [330, 80], [230, 170], [60, 196], [-140, 184], [-290, 110]], { fill: '#0e0e13', stroke: C.red, lw: 10 }); for (const p of [[[-170, -250], [-120, -60], [-290, 110]], [[-120, -60], [70, -90], [130, -270]], [[70, -90], [40, 60], [60, 196]], [[70, -90], [350, -70]], [[-120, -60], [40, 60], [230, 170]]]) line(g, p, dimmed(C.red, 0.5), 6); });
  person(g, { x: 540, y: HZ + 60, h: 500, color: C.gold, pose: { aL: [lerp(-120, -160, k), lerp(160, -178, k)], aR: [lerp(120, 160, k), lerp(-160, 178, k)], lL: [lerp(-46, -14, k), lerp(26, -2, k)], lR: [lerp(46, 14, k), lerp(-26, 2, k)] } });
  for (let i = 0; i < 7; i++) { const q = (t * 1.3 + i / 7) % 1; at(g, 220 + i * 105, 900 + 480 * q * q, () => rock(g, 12 + (i % 3) * 7, i), { r: q * 6 }); } hud(g, t - 0.1, 'KRAFT', `${Math.round(361 * clamp(t / c.w(3)))} %`, C.gold, { bar: clamp(t / c.w(3)), y: 1570 }); dust(g, c.T, C.gold);
}
function split(g, t, c) {
  const b = c.w(6), v = c.w(7), k = cue(t, v - 0.02, 0.6), hit = t > b - 0.05, j = shake(t, b, 18) + shake(t, v, 28); sky(g, C.red, c.T, { ring: false, power: 0.6 }); haze(g, 540, 1000, 700, C.gold, 0.9 * k); rays(g, 540, 1100, C.gold, c.T, { a: 0.7 * k, n: 18 });
  for (const q of [-1, 1]) at(g, 540 + j + q * 260 * k, 0, () => { poly(g, [[0, HZ], [q * 24, 1180], [q * -14, 1040], [q * 20, 900], [0, 700], [q * 110, 830], [q * 210, 900], [q * 340, 1080], [q * 560, HZ]], { fill: '#0a0a10', stroke: C.red, lw: 9 }); poly(g, [[0, 700], [q * 110, 830], [q * 66, 846], [q * 36, 806], [q * 8, 850]], { fill: '#e6ebfa' }); line(g, [[q * 110, 830], [q * 160, 1050], [q * 120, HZ]], dimmed(C.red, 0.5), 5); }, { r: q * 0.12 * k });
  ground(g, C.red, c.T, { grid: false }); line(g, [[540, HZ], [500 + j, 1420], [560, 1500], [520, 1620]], k ? C.gold : hit ? C.red : '#111', 10 + 16 * k);
  person(g, { x: 540, y: HZ + 330, h: 600, color: C.gold, back: true, eyes: null, pose: t < v - 0.1 ? { aL: [-150, -170], aR: [150, 170] } : { aL: [-94, -100], aR: [94, 100] } }); burst(g, 540, 1000, t - v, { n: 70, colors: ['#33333d', C.red, C.gold], v: 1800, seed: 14, s: 1.8 }); flash(g, t - v, 0.6, C.gold); shock(g, 540, 1100, t - v, C.gold, { r: 1200 }); dust(g, c.T, C.red, 70, { up: 240 });
}
// 10  cell and eagle
function cell(g, t, c) {
  const hit = c.w(2), k = cue(t, hit - 0.1, 0.13, inn), j = shake(t, hit, 16); sky(g, C.ice, c.T, { ring: false, power: 0.2 }); for (let j2 = 0; j2 < 9; j2++) for (let i = -1; i < 7; i++) rect(g, i * 190 + (j2 % 2) * 95, 560 + j2 * 88, 186, 84, { fill: '#0b0c12', stroke: '#171b2a', lw: 3 });
  rect(g, 420, 640, 240, 150, { fill: '#1a2748', stroke: C.ice, lw: 7 }); for (let i = 1; i < 4; i++) line(g, [[420 + i * 60, 640], [420 + i * 60, 790]], C.ice, 8); poly(g, [[420, 790], [660, 790], [860, 1500], [240, 1500]], { fill: 'rgba(120,165,255,.13)' }); ground(g, C.ice, c.T, { grid: false });
  rect(g, 180, 1220, 720, 60, { fill: '#10131c', stroke: C.ice, lw: 7 }); person(g, { x: 430, y: HZ + 20, h: 600, color: C.ice, side: true, eyes: null, pose: { sit: 30, lean: 30, head: 30, lL: [80, 4], lR: [86, 8], aL: [52, 84], aR: [58, 90] } }); person(g, { x: 760, y: HZ + 20, h: 620, color: '#3f5f9f', look: 'cap', eyes: null, pose: { aL: [-24, 30], aR: [24, -30], head: 10 } });
  g.save(); g.translate(j + lerp(-1200, 0, k), 0); for (let i = 0; i < 8; i++) { const x = 40 + i * 143; line(g, [[x, 520], [x, 1700]], '#c3cbe0', 26); line(g, [[x, 520], [x, 1700]], '#12141b', 14); } for (const y of [620, 1580]) { line(g, [[-20, y], [1100, y]], '#c3cbe0', 34); line(g, [[-20, y], [1100, y]], '#12141b', 22); } g.restore(); if (t > hit) { flash(g, t - hit, 0.4); } dust(g, c.T, C.ice, 30, { up: 20 });
}
function free(g, t, c) {
  const hit = c.w(5), k = cue(t, hit - 0.2, 0.9, smooth); sky(g, C.gold, c.T, { ring: false, power: 0.3 + 0.5 * k }); circle(g, 540, lerp(1330, 960, k), 250, { fill: '#ffcf5a' }); haze(g, 540, lerp(1330, 960, k), 700, C.gold, 0.8); rays(g, 540, lerp(1330, 960, k), C.gold, c.T, { a: 0.5 * k, n: 18 });
  rect(g, -40, 1180, 1160, 160, { fill: '#08090d', stroke: C.ice, lw: 7 }); for (let i = 0; i < 16; i++) { g.beginPath(); g.ellipse(i * 74, 1150, 46, 34, 0.3, 0, 7); g.strokeStyle = '#7d8db4'; g.lineWidth = 5; g.stroke(); } poly(g, [[830, 1330], [850, 860], [990, 860], [1010, 1330]], { fill: '#08090d', stroke: C.ice, lw: 7 }); rect(g, 810, 760, 220, 110, { fill: '#0d1220', stroke: C.ice, lw: 7 }); spot(g, 830, 810, 540 + 420 * Math.sin(t * 1.6 + 2), 1700, 150, '#cfe0ff', 0.4 * (1 - 0.6 * k)); ground(g, C.gold, c.T);
  eagle(g, lerp(200, 560, k), lerp(1280, 760, k), lerp(0.45, 1.05, k), c.T, C.gold); person(g, { x: 330, y: HZ + 220, h: 560, color: C.red, back: true, eyes: null, pose: { head: 4, aL: [-14, -4], aR: [14, 4] } }); flash(g, t - hit, 0.35, C.gold); dust(g, c.T, C.gold, 70, { up: 180 });
}
// 11  phones and snakes
function phones(g, t, c) {
  sky(g, C.ice, c.T, { ring: false, power: 0.35 }); city(g, { seed: 44, a: 0.35, light: C.ice }); ground(g, C.ice, c.T); person(g, { x: 540, y: HZ + 100, h: 740, color: C.red, pose: { ...walk(t * 1.5), lean: 0, lL: [-4, 0], lR: [4, 0], lift: 2 * Math.abs(Math.sin(t * 9.4)) } });
  const r = rng(13); for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1, d = 220 + (i >> 1) * 92, x = 540 + s * d, h = 560 + (i >> 1) * 44, o = person(g, { x, y: 1560 + (i >> 1) * 50, h, color: '#24407c', lw: 5, eyes: null, back: true, side: true, dir: -s, pose: { aR: [118 + 5 * Math.sin(t * 5 + i), 140], aL: [20, 60] } }); at(g, ...o.handR, () => { rect(g, -30, -96, 60, 104, { fill: '#cfe0ff', stroke: C.ice, lw: 5 }); circle(g, 0, -44, 12, { fill: C.red }); }); haze(g, o.handR[0], o.handR[1] - 40, 170, C.ice, 0.7); if (Math.sin(c.T * 13 + r() * 40) > 0.95) haze(g, o.handR[0], o.handR[1] - 40, 260, C.white, 0.7); }
  dust(g, c.T, C.ice);
}
function vipers(g, t, c) {
  const a = c.w(5), b = c.w(7), S = '#4ddb6a'; sky(g, S, c.T, { ring: false, power: 0.4 }); ground(g, S, c.T); person(g, { x: 540, y: HZ + 40, h: 640, color: C.red, pose: { aL: [-46, 52], aR: [46, -52] } });
  snake(g, 250, 1520, 1.25, c.T, { color: S, rise: cue(t, 0, 0.35, back), strike: cue(t, a - 0.05, 0.12) * (1 - cue(t, a + 0.15, 0.3)) }); snake(g, 830, 1520, 1.25, c.T + 1, { color: S, dir: -1, rise: cue(t, 0.12, 0.35, back), strike: cue(t, b - 0.05, 0.12) * (1 - cue(t, b + 0.15, 0.3)) }); snake(g, 330, 1760, 0.9, c.T + 2, { color: '#2f8f45', rise: 0.7 }); snake(g, 760, 1760, 0.9, c.T + 3, { color: '#2f8f45', dir: -1, rise: 0.7 }); for (const q of [a, b]) flash(g, t - q, 0.3, S); dust(g, c.T, S);
}
// 12  hands reach up to him
function reach(g, t, c) {
  const a = c.w(4), b = c.w(7), k = cue(t, b - 0.05, 0.3, back); sky(g, C.gold, c.T, { ring: false, power: 0.3 + 0.3 * k }); rays(g, 540, 800, C.gold, c.T, { a: 0.15 + 0.55 * k, n: 18 }); spot(g, 540, 380, 540, 1250, 300, '#ffe9b0', 0.4); ground(g, C.red, c.T);
  poly(g, [[390, 1190], [690, 1190], [730, H], [350, H]], { fill: '#0c0c11', stroke: C.gold, lw: 9 }); rect(g, 350, 1150, 380, 56, { fill: '#14110a', stroke: C.gold, lw: 8 }); const o = person(g, { x: 540, y: 1152, h: 520, color: C.gold, pose: { aL: [lerp(-46, -120, k), lerp(52, -150, k)], aR: [lerp(46, 120, k), lerp(-52, 150, k)] } }); if (k > 0) crown(g, o.head[0], o.head[1] - 74, 0.42 * k);
  const r = rng(19); for (let i = 0; i < 14; i++) { const x = 20 + i * 80, d = Math.abs(x - 540); if (d < 150) continue; const h = 400 + r() * 200 - d * 0.1, up = cue(t, a - 0.3 + r() * 0.4, 0.35, back), y = 1960 - h * (0.45 + 0.55 * up), l = (540 - x) * 0.28; line(g, [[x, 2000], [x + l * 0.3, y + 160], [x + l, y]], '#8a1220', 62); line(g, [[x, 2000], [x + l * 0.3, y + 160], [x + l, y]], '#09090c', 48); for (let f = -2; f <= 2; f++) { const s = 0.35 * f + 0.2 * Math.sin(t * 7 + i); line(g, [[x + l, y], [x + l + 62 * Math.sin(s), y - 62 * Math.cos(s)]], '#8a1220', 21); line(g, [[x + l, y], [x + l + 62 * Math.sin(s), y - 62 * Math.cos(s)]], '#09090c', 11); } }
  flash(g, t - b, 0.45, C.gold); shock(g, 540, 850, t - b, C.gold, { r: 900 }); dust(g, c.T, C.gold, 60, { up: 150 });
}
// 13  the devil behind him
function envy(g, t, c) {
  const n = c.w(3), h = c.w(5); devil(g, t, c); const k = cue(t, n - 0.05, 0.2), z = cue(t, h - 0.05, 0.2), eye = z ? C.red : k ? '#4dff6a' : C.white;
  poly(g, [[-300, HZ], [W + 300, HZ], [W + 300, H + 200], [-300, H + 200]], { fill: '#070305' }); person(g, { x: 540, y: H + 260, h: 900, color: z ? C.red : k ? '#4ddb6a' : '#8a8a98', eyes: eye, pose: { head: 8 * Math.sin(t * 2.4), aL: [-24, 20], aR: [24, -20] } });
  for (const [q, a] of [[-1, n], [1, h]]) { const u = cue(t, a - 0.2, 0.25, back); if (u) at(g, 540 + q * 260, 1590 + 300 * (1 - u), () => { line(g, [[q * 340, 330], [q * 120, 60], [0, 0]], C.red, 90); line(g, [[q * 340, 330], [q * 120, 60], [0, 0]], '#0d0306', 74); for (let f = 0; f < 4; f++) line(g, [[q * 20, -24 + f * 24], [-q * 90, -34 + f * 30], [-q * 124, -14 + f * 30]], C.red, 15); }); }
  flash(g, t - n, 0.3, '#4ddb6a'); flash(g, t - h, 0.45, C.red); dust(g, c.T, '#ff7a18', 90, { up: 520 });
}
// 14  blades, then the crown on fire
function blades(g, t, c) {
  const hit = c.w(4), P = 0.4, q = t >= hit ? 1 : Math.sin(clamp((t % P) / P) * Math.PI) * 0.7; sky(g, C.red, c.T, { ring: false, power: 0.6 }); city(g, { seed: 52, a: 0.4 }); ground(g, C.red, c.T); bolt(g, 760, 420, HZ, t - hit, 5);
  const m = (x, dir, color) => { const o = person(g, { x: x + dir * 40 * q, y: HZ + 60, h: 680, side: true, dir, color, pose: { lean: 8 + 10 * q, lL: [-26, -34], lR: [26, 4], aL: [lerp(90, 74, q), lerp(120, 96, q)], aR: [lerp(100, 80, q), lerp(130, 102, q)] } }); at(g, ...o.handR, () => { poly(g, [[-13, 0], [-10, -400], [0, -450], [10, -400], [13, 0]], { fill: '#1a1e29', stroke: '#dbe5fb', lw: 6 }); line(g, [[-46, 0], [46, 0]], color, 16); line(g, [[0, 0], [0, 60]], color, 14); }, { r: dir * lerp(0.2, 0.86, q) }); }; m(250, 1, C.red); m(830, -1, C.ice);
  if (t >= hit) { burst(g, 540, 850, t - hit, { n: 60, colors: [C.white, C.gold, '#dbe5fb'], v: 1700, seed: 8, s: 0.7 }); flash(g, t - hit, 0.6); shock(g, 540, 850, t - hit, C.white, { r: 1000 }); haze(g, 540, 850, 300, C.gold, 0.9); } dust(g, c.T, C.red, 60, { up: 200 });
}
function power(g, t, c) {
  const hit = c.w(6), k = cue(t, hit - 0.1, 0.13, inn); sky(g, C.gold, c.T, { ring: false, power: 0.5 }); rays(g, 540, 850, C.gold, c.T, { a: 0.5, n: 16 }); fire(g, 540, HZ + 120, 1150, 560, c.T, { n: 15 }); bust(g, 540, 1010, 1, { color: C.gold, eye: C.red, glow: 1 }); crown(g, 540, lerp(300, 742, k), 1.75, {}); if (k >= 1) { flash(g, t - hit, 0.5, C.gold); shock(g, 540, 760, t - hit, C.gold, { r: 1000 }); burst(g, 540, 780, t - hit, { n: 40, colors: [C.gold, C.white], v: 1300, seed: 3 }); } dust(g, c.T, FIRE, 90, { up: 460 });
}
// 15  he speaks, she comes along
function speak(g, t, c) {
  const hit = c.w(4); sky(g, C.red, c.T, { ring: false, power: 0.5 }); for (const q of [-1, 1]) spot(g, 540 + q * 420, 380, 540, 1300, 150, C.white, 0.22); person(g, { x: 540, y: 1560, h: 900, color: C.red, pose: { aL: [-52, 30], aR: [52, -30], head: 3 * Math.sin(t * 6) } }); path(g, 'M250 1300 L830 1300 L780 2000 L300 2000 Z', { fill: '#0b0b10', stroke: C.red, lw: 9 }); type(g, '361', 540, 1500, 170, C.red);
  for (let i = 0; i < 7; i++) { const a = (i - 3) * 0.26; at(g, 540 + (i - 3) * 62, 1290, () => { line(g, [[0, 0], [0, -120]], '#7a7a88', 8); g.beginPath(); g.roundRect(-20, -200, 40, 90, 20); g.fillStyle = '#101016'; g.fill(); g.strokeStyle = i % 2 ? C.gold : C.white; g.lineWidth = 6; g.stroke(); }, { r: a * 0.6 }); } for (let i = 0; i < 4; i++) shock(g, 540, 1010, t - hit - i * 0.09, i % 2 ? C.white : C.red, { r: 820, lw: 14 });
  const r = rng(31); for (let i = 0; i < 9; i++) if (Math.sin(c.T * 11 + r() * 60) > 0.9) haze(g, r() * W, 1500 + r() * 300, 420, C.white, 0.9); dust(g, c.T, C.red);
}
function together(g, t, c) {
  const k = cue(t, c.w(7) - 0.4, 0.8, smooth); sky(g, C.gold, c.T, { ring: false, power: 0.4 }); city(g, { seed: 61 }); ground(g, C.gold, c.T); person(g, { x: 130, h: 420, color: '#33415f', look: 'cap', eyes: null, pose: { head: 16, aL: [-6, -2], aR: [6, 2] } }); car(g, 620, HZ + 60, 1.12, { color: C.red, T: 0, heads: 0 });
  person(g, { x: 660, y: HZ + 180, h: 640, color: C.red, pose: { aL: [-34, 20], aR: [30, -24] } }); const x = lerp(210, 515, k); person(g, { x, y: HZ + 180, h: 580, color: C.gold, look: 'hair', side: k < 1, pose: k < 1 ? walk(t * 1.7) : { aL: [-20, 24], aR: [34, 60], head: 8 } }); dust(g, c.T, C.gold, 60, { up: 90 });
}
// 16  bridge burns, road opens
function bridge(g, t, c) {
  sky(g, FIRE, c.T, { ring: false, power: 0.6 }); city(g, { seed: 70, a: 0.35 }); ground(g, FIRE, c.T, { grid: false }); line(g, [[-40, 1120], [560, 1120]], C.red, 16); for (let i = 0; i < 7; i++) { line(g, [[i * 90, 1120], [i * 90, 820 + 70 * Math.abs(i - 3)]], C.red, 7); } path(g, 'M-20 1030 C150 760 390 760 560 1040', { stroke: C.red, lw: 10 }); for (const x of [80, 460]) rect(g, x - 24, 1120, 48, 220, { fill: '#0c0c11', stroke: C.red, lw: 7 }); fire(g, 270, 1126, 620, 480, c.T, { n: 12 }); const r = rng(5); for (let i = 0; i < 6; i++) { const q = (t * 0.8 + i / 6) % 1; at(g, 60 + r() * 460, 1130 + 260 * q * q, () => rect(g, -36, -8, 72, 16, { fill: '#1a0f0a', stroke: FIRE, lw: 4 }), { r: q * 5, a: 1 - q }); }
  person(g, { x: 700 + 90 * t, y: HZ + 180, h: 760, color: C.gold, side: true, pose: walk(t * 1.6) }); dust(g, c.T, FIRE, 110, { up: 420 });
}
function dawn(g, t, c) {
  const hit = c.w(7), k = cue(t, hit - 0.15, 0.7, smooth), y = lerp(1420, 1120, k); sky(g, C.gold, c.T, { ring: false, power: 0.3 + 0.5 * k }); rays(g, 540, y, C.gold, c.T, { a: 0.15 + 0.6 * k, n: 20 }); circle(g, 540, y, 300, { fill: '#ffd368' }); haze(g, 540, y, 760, C.gold, 0.7); mountain(g, [[-300, HZ], [90, 1050], [420, HZ]], dimmed(C.red, 0.7), 0); mountain(g, [[640, HZ], [960, 1010], [1400, HZ]], dimmed(C.red, 0.7), 0); ground(g, C.gold, c.T, { grid: false }); poly(g, [[525, HZ], [555, HZ], [1000, H + 60], [80, H + 60]], { fill: '#0c0c11', stroke: C.gold, lw: 7 }); for (let i = 0; i < 8; i++) { const f = ((i + t * 3) % 8) / 8, a = HZ + 640 * f ** 2.2, b = a + 6 + 76 * f; poly(g, [[540 - 2 - 9 * f, a], [540 + 2 + 9 * f, a], [540 + 4 + 13 * f, b], [540 - 4 - 13 * f, b]], { fill: C.gold }); }
  person(g, { x: 540, y: lerp(1800, 1660, t / c.dur), h: lerp(700, 600, t / c.dur), color: C.red, back: true, eyes: null, pose: { lL: [-4, 0], lR: [4, 0], lift: 2 * Math.abs(Math.sin(t * 8)) } }); flash(g, t - hit, 0.4, C.gold); dust(g, c.T, C.gold, 80, { up: 160 });
}
// 17  chains
function chains(g, t, c) {
  const hit = c.w(5), done = t >= hit, e = t - hit, k = cue(t, hit - 0.05, 0.15), j = done ? shake(t, hit, 24) : 5 * Math.sin(t * 46) * clamp(t / hit); sky(g, C.red, c.T, { ring: false, power: 0.5 }); rays(g, 540, 950, C.red, c.T, { a: 0.5 * k, n: 14 }); ground(g, C.red, c.T); const o = person(g, { x: 540 + j, y: HZ + 100, h: 800, color: C.red, eyes: done ? C.gold : C.white, pose: { lean: 0, aL: [lerp(-66, -112, k), lerp(-84, -140, k)], aR: [lerp(66, 112, k), lerp(84, 140, k)], lL: [-14, -6], lR: [14, 6] } });
  for (const [q, h] of [[-1, o.handL], [1, o.handR]]) { const ax = 540 + q * 640, ay = 900; circle(g, ...h, 40, { stroke: '#c3cbe0', lw: 16 }); for (let i = 0; i < 9; i++) { const f = (i + 0.7) / 9, a = Math.atan2(ay - h[1], ax - h[0]); const x = lerp(h[0], ax, f), y = lerp(h[1], ay, f) + (done ? 1500 * e * e * (1 - f) : 0); at(g, x + (done ? q * 700 * e * (1 - f) : 0), y, () => { g.beginPath(); g.ellipse(0, 0, 32, i % 2 ? 9 : 19, 0, 0, 7); g.strokeStyle = '#c3cbe0'; g.lineWidth = 10; g.stroke(); }, { r: a + (done ? e * 8 * (1 - f) : 0) }); } burst(g, ...h, e, { n: 30, colors: [C.white, C.gold], v: 1500, seed: 4 + q, s: 0.8 }); }
  flash(g, e, 0.6); shock(g, 540, 900, e, C.white, { r: 1100 }); dust(g, c.T, C.red);
}
// 18  night on the roof
function roof(g, t, c) {
  sky(g, C.ice, c.T, { ring: false, power: 0.4 }); g.save(); g.translate(230, -60); moon(g, 800, c.T); g.restore(); city(g, { seed: 81, h: 1.1 }); rect(g, -40, 1290, 1160, 700, { fill: '#08080c', stroke: C.red, lw: 8 }); for (let i = 0; i < 6; i++) rect(g, 60 + i * 175, 1420 + (i % 2) * 130, 90, 80, { fill: i % 4 ? '#101018' : '#c99a1a' }); const o = person(g, { x: 400, y: 1392, h: 620, color: C.red, side: true, pose: { sit: 14, lean: -8, head: -6, lL: [78, 6], lR: [84, 12], aL: [-24, -20], aR: [52, 128] } });
  const p = 0.6 + 0.4 * Math.sin(t * 3); line(g, [[o.handR[0] + 6, o.handR[1] - 6], [o.handR[0] + 52, o.handR[1] - 24]], '#e9e6da', 9); circle(g, o.handR[0] + 54, o.handR[1] - 25, 7, { fill: FIRE }); haze(g, o.handR[0] + 54, o.handR[1] - 25, 80, FIRE, p); smoke(g, o.handR[0] + 60, o.handR[1] - 34, c.T, { a: 0.3 }); hud(g, t - 0.12, 'UHRZEIT', '04:20', C.ice, { y: 1720 }); dust(g, c.T, C.ice, 30, { up: 30 });
}
function haze2(g, t, c) {
  const hit = c.w(2), k = cue(t, hit - 0.05, 0.3); sky(g, C.red, c.T, { ring: false, power: 0.5 }); rays(g, 540, 900, C.red, c.T, { a: 0.25, n: 12, spin: 0.12 }); smoke(g, 540, 1500, c.T, { n: 30, w: 900, h: 1000, a: 0.22 }); bust(g, 540, 930, 1.1 + 0.02 * t, { color: C.red, eye: mix('#ffffff', C.red, k), glow: 0.4 + 0.8 * k }); smoke(g, 540, 1130, c.T + 3, { n: 24, w: 420, h: 640, a: 0.3 }); flash(g, t - hit, 0.3, C.red); dust(g, c.T, C.red, 40, { up: 60 });
  const e = clamp((t - c.dur + 0.35) / 0.35); if (e) { g.globalAlpha = e; g.fillStyle = '#000'; g.fillRect(-300, -300, W + 600, H + 600); g.globalAlpha = 1; }
}

// layout: words per row ("/" next row, "|" next page), coloured word numbers, shots
const plan = [
  ['2/2|2/2', { r: [0, 7], g: [6], b: [3] }, [[0, world], [4, burn, 'zoom']]],
  ['1/2|3/2', { r: [0], b: [7] }, [[0, forge], [3, sleepless]]],
  ['2/1|3/2', { g: [5], r: [7] }, [[0, ascent], [5, summit, 'zoom']]],
  ['2/1|3/2', { r: [2, 5], g: [7] }, [[0, ignore], [3, cent]]],
  ['3/1|3/1', { r: [3], g: [7] }, [[0, mic], [4, gate, 'zoom']]],
  ['2/2|2', { r: [0, 5] }, [[0, train, 'zoom']]],
  ['3/1|3/1', { g: [3], r: [7] }, [[0, home], [4, hourglass]]],
  ['3/1|4/2', { r: [3, 9] }, [[0, ringUp], [4, duel, 'zoom']]],
  ['3/1|2/2', { g: [3, 6], r: [7] }, [[0, atlas], [4, split, 'zoom']]],
  ['2/1|3/2', { b: [2], g: [5] }, [[0, cell], [4, free, 'zoom']]],
  ['3/1|2/2', { r: [5, 7] }, [[0, phones], [4, vipers]]],
  ['3/2|2/1', { r: [4], g: [7] }, [[0, reach]]],
  ['2/2|2', { g: [3], r: [5] }, [[0, envy, 'zoom']]],
  ['3/2|2', { r: [4], g: [6] }, [[0, blades], [5, power, 'zoom']]],
  ['3/2|3/2', { r: [4], g: [7] }, [[0, speak], [5, together]]],
  ['4/2|1/1', { r: [5], g: [6, 7] }, [[0, bridge], [6, dawn, 'zoom']]],
  ['3/3', { r: [0, 5] }, [[0, chains]]],
  ['3/1', { g: [3] }, [[0, roof]]],
  ['3/3', { r: [2], g: [5] }, [[0, haze2, 'zoom']]],
];
export default { title: 'Party', lead: 0.05, lines: plan.map(([lay, hot, shots], i) => ({ text: markup(words[i], lay, hot), shots })) };
