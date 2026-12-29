// Arcade machine, 28.5 s. Every shot is its own little game.
import { W, H, clamp, lerp, out, inn, smooth, back, lin, cue, rng, run, walk } from '../../engine/lib.js';
import { P, shape, poly, box, ball, oval, limb, line, flat, txt, put, star, tv, guy, trophy, watch, gem, flame, pow } from '../../engine/kit.js';
import { X, label, blink, bar } from '../../engine/pixel.js';

const wob = (t, a = 4, hz = 2) => a * Math.sin(t * hz * 6.283);
const hop = (t, hz = 2) => Math.abs(Math.sin(t * hz * 3.1416));
const px = (g, x, y, w, h, c) => { g.fillStyle = c; g.fillRect(Math.round(x / 4) * 4, Math.round(y / 4) * 4, Math.round(w / 4) * 4, Math.round(h / 4) * 4); };
const fill = (g, c) => px(g, 0, 0, W, H, c);
function stars(g, T, n = 70, v = 60, c = P.white) { const r = rng(4); for (let i = 0; i < n; i++) { const z = 0.3 + r(); px(g, r() * W, (r() * H + T * v * z) % H, z > 1 ? 12 : 8, z > 1 ? 12 : 8, z > 0.8 ? c : '#8d86b0'); } }
/** Score line on top, like on an old machine. */
function top(g, a, b, c = P.yellow) { label(a, 60, 230, 32, P.white, 'left'); label(b, 60, 284, 32, c, 'left'); }
const topR = (a, b, c = P.yellow) => { label(a, 1020, 230, 32, P.white, 'right'); label(b, 1020, 284, 32, c, 'right'); };
const CREW = [{ shell: P.orange }, { shell: P.pink, bow: true }, { shell: P.mint }];

/** Convertible from the side with three TV heads in it. */
function car(x, y, s, t, { faces = ['cool', 'happy', 'angry'], flameOn = 0, r = 0, wheels = true, c = P.red } = {}) {
  put(x, y + (Math.floor(t * 12) % 2) * 6, () => {
    if (flameOn) put(-300, 10, () => flame(0, 0, 90, 240 * flameOn + wob(t, 40, 9), t, 2), { r: -Math.PI / 2 });
    CREW.forEach((o, i) => put(-150 + i * 118, -130 - 8 * hop(t + i * 0.2, 2), () => { box(-7, 10, 14, 16, [P.blue, P.yellow, P.white][i], 2); tv(faces[i], o); }, { s: 3.1, r: -0.12 }));
    poly([[150, -60], [120, -170], [150, -170], [200, -60]], X.cyan);
    shape((q) => { q.moveTo(-300, -66); q.lineTo(-230, -84); q.lineTo(190, -70); q.lineTo(300, -30); q.lineTo(316, 40); q.lineTo(-306, 40); q.closePath(); }, c);
    flat((q) => q.rect(-296, -20, 600, 16), P.white);
    box(268, -30, 40, 30, P.yellow, 4); box(-306, -50, 26, 30, P.orange, 2);
    if (wheels) for (const w of [-190, 190]) { ball(w, 44, 58, P.ink); ball(w, 44, 30, '#c9c6e0', 6); put(w, 44, () => line([[-26, 0], [26, 0]], 10), { r: t * 20 }); }
  }, { s, r });
}
const cop = (x, y, s, t, face = 'angry') => put(x, y, () => { // ghost with a blue light on top
  box(-30, -124, 28, 30, Math.floor(t * 10) % 2 ? P.blue : '#8a35b8', 4); box(2, -124, 28, 30, Math.floor(t * 10) % 2 ? P.red : '#fff27a', 4);
  shape((q) => { q.moveTo(-80, 80); q.lineTo(-80, -20); q.quadraticCurveTo(-76, -96, 0, -96); q.quadraticCurveTo(76, -96, 80, -20); q.lineTo(80, 80); const o = Math.floor(t * 8) % 2 ? 16 : 0; for (let i = 5; i >= 0; i--) q.lineTo(-80 + i * 32 - (i ? o : 0), i % 2 ? 52 : 80); q.closePath(); }, '#1f7be8');
  for (const e of [-34, 34]) { ball(e, -24, 24, P.white, 0); ball(e + 10, -20, 12, P.ink, 0); }
  line([[-58, -62], [-16, -44]], 10); line([[58, -62], [16, -44]], 10); box(-44, 16, 88, 28, P.white, 2, 0); txt('POL', 2, 32, 32, P.ink);
}, { s });

// ---- 1  title screen
const title = (g, t, c) => {
  fill(g, X.bg); stars(g, c.T); 
  for (let i = 0; i < 9; i++) px(g, 0, 1290 + ((i * 70 + t * 160) % 630) ** 1.0, W, 8, X.violet);
  g.save(); g.strokeStyle = X.pink; g.lineWidth = 8; for (let i = -8; i <= 8; i++) { g.beginPath(); g.moveTo(540 + i * 60, 1290); g.lineTo(540 + i * 260, 1920); g.stroke(); } g.restore();
  px(g, 0, 1282, W, 12, X.pink);
  put(540, 560, () => { label('TV', 0, -80, 256, P.yellow, 'center', P.red); label('GANG', 0, 140, 224, X.cyan, 'center', P.blue); }, { s: lerp(1.4, 1, cue(t, 0, 0.25)) });
  CREW.forEach((o, i) => guy({ x: 540 + (i - 1) * 270, y: 1330 - 40 * hop(t + i * 0.14, 2.28), h: i === 1 ? 420 : 380, ...o, top: [P.red, P.yellow, P.blue][[0, 1, 2][i]], face: ['cool', 'happy', 'angry'][i] }));
  if (blink(t, 4.5)) label('PRESS START', 540, 1560, 64);
  label('3 SPIELER', 540, 1680, 32, X.lime);
};

// ---- 2  racer: three in the car, wind blows against them
const race = (g, t, c) => {
  const v = Math.min(300, Math.floor(cue(t, 0.1, c.at(2.58) - 0.1, lin) * 300)), wind = c.at(3.24), sp = 500 + v * 6;
  fill(g, '#4a2a8a'); px(g, 0, 700, W, 500, '#8a35b8'); px(g, 0, 900, W, 300, X.pink); 
  ball(760, 900, 230, P.yellow, 0); for (let i = 0; i < 6; i++) px(g, 500, 900 + i * 40, 520, 8 + i * 4, X.pink);
  const r = rng(3); for (let i = 0; i < 14; i++) { const w = 90 + r() * 90, h = 160 + r() * 330, x = ((i * 140 - t * sp * 0.18) % 1960 + 1960) % 1960 - 200; px(g, x, 1200 - h, w, h, X.night); for (let k = 0; k < h / 60 - 1; k++) for (let m = 0; m < 2; m++) if ((k * 3 + m + i) % 3) px(g, x + 20 + m * 40, 1200 - h + 24 + k * 56, 20, 24, P.yellow); }
  px(g, 0, 1200, W, 720, '#2c2470'); px(g, 0, 1200, W, 16, P.white); for (let i = 0; i < 7; i++) px(g, ((i * 260 - t * sp) % 1820 + 1820) % 1820 - 260, 1530, 150, 24, P.yellow);
  for (let i = 0; i < 12; i++) px(g, ((r() * 1500 - t * sp * 1.4) % 1500 + 1500) % 1500 - 200, 1240 + r() * 600, 160, 8, '#4a2a8a');
  const w = t > wind ? out(clamp((t - wind) / 0.2)) : 0;
  car(470 + 40 * cue(t, 0, 1) - 70 * w, 1420, 1.25, c.T, { flameOn: v > 200 ? 1 : 0.3, faces: w ? ['wide', 'wide', 'wide'] : ['cool', 'happy', 'angry'] });
  if (w) {
    put(900 + 320 * (1 - w), 800, () => { ball(-90, 20, 90, P.white); ball(80, 20, 100, P.white); ball(0, -50, 110, P.white); flat((q) => q.rect(-150, -30, 300, 130), P.white); for (const e of [-50, 40]) line([[e - 24, -40], [e + 20, -20]], 14); ball(-86, 50, 34, P.ink, 0); });
    for (let i = 0; i < 12; i++) { const q = (t * 1.8 + i * 0.37) % 1; px(g, 780 - 1000 * q, 700 + i * 58 + 40 * q, 220, 12, i % 3 ? P.white : X.cyan); }
  }
  top(g, 'TEMPO', `${v} KM/H`, v >= 300 ? X.lime : P.yellow); topR('CREW', '3/3', X.cyan);
  bar(g, 60, 340, 400, v / 300, v >= 300 ? P.red : X.green);
};

// ---- 3  maze: ghosts with blue lights
const maze = (g, t, c) => {
  fill(g, X.bg);
  const S = 120, M = ['#########', '#.......#', '#.##.##.#', '#.#...#.#', '#...#...#', '###.#.###', '#...#...#', '#.#...#.#', '#.##.##.#', '#.......#', '#########'], oy = 420;
  const path = [[1, 9], [1, 6], [3, 6], [3, 4], [1, 4], [1, 1], [7, 1], [7, 4], [5, 4], [5, 7], [7, 9]];
  const L = []; for (let i = 0; i < path.length - 1; i++) { const [a, b] = path[i], [d, e] = path[i + 1], n = Math.max(Math.abs(d - a), Math.abs(e - b)); for (let q = 0; q < n; q++) L.push([a + ((d - a) * q) / n, b + ((e - b) * q) / n]); }
  const pos = (s) => { s = clamp(s, 0, L.length - 1.01); const i = Math.floor(s), f = s - i; return [lerp(L[i][0], L[i + 1][0], f) * S + 60, lerp(L[i][1], L[i + 1][1], f) * S + oy + 60, Math.atan2(L[i + 1][1] - L[i][1], L[i + 1][0] - L[i][0])]; };
  const s = 5 + t * 11, on = new Set(L.slice(0, Math.floor(s)).map(([a, b]) => `${Math.round(a)},${Math.round(b)}`));
  M.forEach((row, j) => [...row].forEach((q, i) => { const x = i * S, y = oy + j * S; if (q === '#') { px(g, x + 6, y + 6, S - 12, S - 12, '#1f3fa8'); px(g, x + 18, y + 18, S - 36, S - 36, X.bg); px(g, x + 34, y + 34, S - 68, S - 68, Math.floor(c.T * 6 + i + j) % 7 ? '#1a1546' : '#1f7be8'); } else if (!on.has(`${i},${j}`)) px(g, x + 50, y + 50, 20, 20, P.yellow); }));
  const [x, y, a] = pos(s);
  put(x, y, () => { box(-62, -40, 124, 80, P.red, 10); box(24, -30, 22, 60, X.cyan, 2, 0); CREW.forEach((o, i) => box(-48 + i * 24, -18 + (i % 2) * 14, 20, 20, o.shell, 2, 0)); }, { r: a, s: 0.95 });
  for (let i = 0; i < 3; i++) { const [gx, gy] = pos(s - 1.7 - i * 1.25); cop(gx, gy + 4, 0.62, c.T + i * 0.1); }
  top(g, 'LEVEL 1', 'WEG HIER!', blink(t, 6) ? P.red : P.white); topR('PUNKTE', String(3065 + Math.floor(t * 40) * 50).padStart(6, '0'));
};

// ---- 4  button masher: stomp the pedal
const pedal = (g, t, c) => {
  const hit = 0.219, q = (t / hit) % 1, d = Math.sin(clamp(q * 1.6) * Math.PI), k = clamp(t / 0.9);
  fill(g, P.orange); for (let i = 0; i < 24; i++) { g.save(); g.translate(540, 1200); g.rotate(i * 0.2618 + t); px(g, 0, -60, 1700, 120, i % 2 ? P.yellow : P.orange); g.restore(); }
  px(g, 0, 1560, W, 400, X.night); px(g, 0, 1560, W, 16, P.white);
  put(560, 1560, () => { box(-60, -60, 420, 60, '#8d86b0', 6); put(330, -40, () => { box(-420, -80, 440, 80, P.ink, 10); for (let i = 0; i < 6; i++) flat((z) => z.rect(-390 + i * 66, -72, 26, 60), P.red); }, { r: 0.5 - 0.44 * d }); });
  put(480, 1330 - 330 + 210 * d, () => { limb([[-60, -900], [-60, -40]], 190, P.blue); shape((z) => { z.moveTo(-180, -60); z.lineTo(40, -60); z.quadraticCurveTo(80, 20, 230, 50); z.quadraticCurveTo(290, 80, 270, 130); z.lineTo(-180, 130); z.closePath(); }, P.white); box(-190, 116, 470, 40, P.red, 6); for (let i = 0; i < 3; i++) line([[20 + i * 46, -10 + i * 20], [-16 + i * 46, 26 + i * 18]], 12); });
  if (q > 0.25) pow(820, 1300, (q - 0.25) * hit, '', { r: 170, dur: 0.12, seed: Math.floor(t / hit) });
  label('GIB GAS', 540, 470, 128, P.white, 'center', P.red); bar(g, 140, 580, 800, k, k > 0.9 ? P.red : X.green); label(`x${1 + Math.floor(t / hit)}`, 900, 1720, 96, P.yellow);
};

// ---- 5  rain: jump over the puddles
const rainRun = (g, t, c) => {
  fill(g, '#1a1546'); px(g, 0, 900, W, 400, '#2c2470');
  const r = rng(7); for (let i = 0; i < 10; i++) { const x = ((i * 190 - t * 260) % 1900 + 1900) % 1900 - 200, h = 200 + r() * 340; px(g, x, 1300 - h, 150, h, X.bg); for (let k = 0; k < h / 70 - 1; k++) px(g, x + 30 + (k % 2) * 50, 1300 - h + 30 + k * 60, 24, 24, X.cyan); }
  for (const [x, y] of [[180, 560], [620, 480], [980, 600]]) { px(g, x - 170, y, 340, 90, '#4b4670'); px(g, x - 110, y - 60, 200, 70, '#4b4670'); px(g, x - 170, y + 70, 340, 20, '#8d86b0'); }
  px(g, 0, 1300, W, 620, '#4b4670'); px(g, 0, 1300, W, 20, X.cyan);
  const bx = (o) => ((o - t * 1500) % 1700 + 1700) % 1700 - 200;
  for (const o of [900, 1750]) { const x = bx(o); px(g, x - 110, 1470, 220, 20, X.cyan); px(g, x - 80, 1490, 160, 16, '#1f7be8'); }
  const near = [900, 1750].map(bx).reduce((m, x) => Math.min(m, Math.abs(x - 430)), 999), up = near < 420 ? 210 * Math.cos((near / 420) * 1.57) : 0;
  car(430, 1400 - up, 1.05, c.T, { faces: ['wide', 'happy', 'cool'], r: up ? -0.12 : 0 });
  for (let i = 0; i < 60; i++) { const q = (t * 2.4 + r()) % 1; px(g, (r() * 1300 - 200 * q + 1300) % 1300 - 100, q * 1950 - 60, 8, 60, i % 3 ? X.cyan : P.white); }
  if (t < 0.1) fill(g, P.white);
  top(g, 'WETTER', 'REGEN', X.cyan); topR('JUMPS', `${Math.floor(t / 0.55)}`);
};

// ---- 6  platforms: up the charts
const climb = (g, t, c) => {
  const n = 5, step = c.dur / 5.6, i = Math.min(n - 1, Math.floor(t / step)), q = clamp((t - i * step) / step), Y = (m) => 1500 - m * 250, Xp = (m) => (m % 2 ? 760 : 320);
  fill(g, '#1f7be8'); px(g, 0, 1300, W, 620, '#35e0ff'); for (const [x, y] of [[160, 640], [840, 520], [600, 1180], [100, 1040]]) { px(g, x - 90 + (t * 30) % 40, y, 200, 40, P.white); px(g, x - 40 + (t * 30) % 40, y - 40, 110, 40, P.white); }
  for (let m = 0; m < n; m++) { const x = Xp(m), y = Y(m), hot = m <= i; for (let k = -2; k < 2; k++) { px(g, x + k * 80, y, 76, 76, hot ? P.orange : P.brown); px(g, x + k * 80 + 8, y + 8, 60, 12, hot ? P.yellow : P.orange); } label(`#${n - m}`, x + (m % 2 ? -260 : 270), y + 40, 64, m === n - 1 ? P.yellow : P.white); }
  label('TOP 5', 540, 380, 96, P.white, 'center', P.red);
  const j = i < n - 1 ? smooth(clamp((q - 0.25) / 0.75)) : 0, x = lerp(Xp(i), Xp(Math.min(n - 1, i + 1)), j), y = lerp(Y(i), Y(Math.min(n - 1, i + 1)), j) - 170 * Math.sin(j * Math.PI);
  guy({ x, y, h: 300, dir: i % 2 ? -1 : 1, face: i === n - 1 ? 'star' : 'happy', pose: j ? { aL: [-140, -170], aR: [140, 170], lL: [-40, -80], lR: [40, -20] } : i === n - 1 ? { aL: [-150, -175], aR: [150, 175] } : {} });
  for (let m = i + 1; m < n; m++) put(Xp(m), Y(m) - 90, () => { ball(0, 0, 36, P.yellow); flat((z) => z.rect(-6, -18, 12, 36), P.ink); }, { sx: Math.cos(t * 8 + m) });
  px(g, 0, 1720, W, 200, '#1a9a5a'); px(g, 0, 1720, W, 24, X.green);
};

// ---- 7  shop from a role-playing game
const shop = (g, t, c) => {
  fill(g, '#4a2a8a'); for (let j = 0; j < 12; j++) for (let i = 0; i < 9; i++) if ((i + j) % 2) px(g, i * 120, 400 + j * 80, 120, 80, '#5a3594');
  box(120, 520, 840, 130, P.red, 6); label('JUWELIER', 540, 590, 96, P.yellow);
  guy({ x: 540, y: 1330, h: 560, shell: '#c9c6e0', top: P.ink, face: t > 1.2 ? 'dollar' : 'happy', pose: { aL: [-50, -130 + wob(t, 10, 2)], aR: [50, 130 + wob(t, 10, 2)] } });
  box(-20, 1130, 1120, 260, P.brown, 0); px(g, 0, 1150, W, 20, P.orange);
  const s = Math.min(2, Math.floor(t / 0.45));
  [[210, () => gem(1)], [540, () => watch(0.9, c.T)], [870, () => gem(1, P.pink)]].forEach(([x, f], i) => { box(x - 120, 1010, 240, 210, i === s ? P.yellow : X.night, 8); put(x, 1112 - (i === s ? 18 * hop(t, 4) : 0), f, { s: 0.95 }); });
  box(40, 1430, 1000, 330, X.bg, 10, 12, P.white);
  const say = 'WAS DARF ES SEIN?'; label(say.slice(0, Math.floor(t * 30)), 90, 1500, 32, P.white, 'left');
  ['DIAMANT  999', 'UHR     3065', 'RUBIN   1361'].forEach((q, i) => label(q, 190, 1575 + i * 60, 32, i === s ? P.yellow : '#c9c6e0', 'left'));
  if (blink(t, 5)) poly([[100, 1555 + s * 60], [140, 1575 + s * 60], [100, 1595 + s * 60]], P.red, 0);
};

// ---- 8  star power
const RB = [P.red, P.orange, P.yellow, X.green, X.cyan, '#8a35b8'];
const power = (g, t, c) => {
  const f = Math.floor(t * 16), got = c.at(12.12), on = t > got;
  fill(g, X.bg); if (on) for (let i = 0; i < 16; i++) px(g, 0, ((i * 128 - f * 32) % 2048 + 2048) % 2048 - 128, W, 64, RB[(i + 0) % 6]); else stars(g, c.T, 80, 200);
  px(g, 0, 1420, W, 500, X.night); for (let i = 0; i < 9; i++) { px(g, ((i * 160 - t * 900) % 1440 + 1440) % 1440 - 160, 1420, 150, 70, P.orange); }
  const y = 1420 - 180 * hop(t, 2.28);
  if (!on) put(lerp(1000, 560, clamp(t / got)), 900 - 120 * hop(t, 3), () => shape((q) => star(q, 0, 0, 120), P.yellow));
  guy({ x: 540, y, h: 640, side: !on, face: on ? 'star' : 'wide', top: on ? RB[f % 6] : P.red, shell: on ? RB[(f + 2) % 6] : P.orange, legs: on ? RB[(f + 4) % 6] : P.blue, pose: on ? { aL: [-140, -170], aR: [140, 170], lL: [-30, 10], lR: [30, -10] } : { ...run(t * 3), lean: 10 } });
  if (on) { const q = t - got; for (let i = 0; i < 8; i++) { const a = i * 0.785 + q * 3; put(540 + 430 * Math.cos(a), 1050 + 430 * Math.sin(a), () => shape((z) => star(z, 0, 0, 56), P.yellow), { r: q * 6 }); } label('STAR!', 540, 430, 160, P.yellow, 'center', P.red); }
};

// ---- 9  pick one
const pick = (g, t, c) => {
  const b = c.at(13.88), q = c.at(14.52), n = t < b ? 0 : t < q ? 1 : Math.floor((t - q) * 11) % 2;
  fill(g, X.bg); px(g, 0, 0, 540, H, n === 0 ? P.red : '#4a2a8a'); px(g, 540, 0, 540, H, n === 1 ? P.blue : '#1a1546'); for (let j = 0; j < 24; j++) px(g, 528 + (j % 2) * 12, j * 80, 16, 80, P.white);
  label('WAS NUN?', 540, 440, 128, P.yellow);
  [[270, 'AWARD', () => trophy(1.5)], [810, 'UHR', () => watch(1.35, c.T)]].forEach(([x, s, f], i) => { const h = i === n; box(x - 210, 640, 420, 520, h ? P.white : '#4b4670', 10, 12, h ? P.yellow : P.ink); put(x, 900 - (h ? 26 * hop(t, 4) : 0), f, { s: h ? 1.05 : 0.8 }); label(s, x, 1230, 64, h ? P.yellow : '#8d86b0'); });
  guy({ x: 540, y: 1790, h: 470, face: t > q ? 'wide' : 'dollar', pose: { aL: n === 0 ? [-120, -140] : [-20, -10], aR: n === 1 ? [120, 140] : [20, 10], head: n ? 10 : -10 } });
  const hx = n ? 810 : 270; if (blink(t, 6)) poly([[hx - 50, 1360], [hx, 1290], [hx + 50, 1360]], P.white);
};

// ---- 10  level 2: the car flies through space
const space = (g, t, c) => {
  const w = c.at(17.28), v = Math.min(300, Math.floor(cue(t, 0, c.at(16.58), lin) * 300)), storm = t > w;
  fill(g, X.bg); const r = rng(9);
  for (let i = 0; i < 90; i++) { const z = 0.3 + r(), x = ((r() * 1300 - t * 1400 * z) % 1300 + 1300) % 1300 - 100; px(g, x, r() * H, 30 * z + v * 0.3 * z, 8, z > 0.9 ? P.white : '#8d86b0'); }
  ball(840 - t * 60, 700, 190, P.pink, 0); for (const [a, b, d] of [[-60, -40, 40], [70, 50, 56], [-20, 100, 30]]) ball(840 - t * 60 + a, 700 + b, d, X.pink, 0); g.save(); g.translate(840 - t * 60, 700); g.rotate(-0.3); px(g, -290, -16, 580, 32, P.yellow); g.restore();
  const x = 430 + wob(t, 30, 0.7) - (storm ? 50 : 0), y = 1200 + wob(t, 90, 0.8);
  for (let i = 0; i < 6; i++) { const q = (t * 1.1 + i / 6) % 1, ay = 900 + ((i * 397) % 760), ax = 1250 - 1500 * q, hit = Math.abs(ay - 1200) < 180 && ax < 860; if (!hit) put(ax, ay, () => poly([[-70, -20], [-30, -66], [40, -56], [74, 6], [30, 60], [-44, 54]], '#8d86b0'), { r: q * 8 }); else pow(860, ay, (860 - ax) / 1650, '', { r: 170, dur: 0.24, seed: i }); }
  for (let i = 0; i < 4; i++) px(g, x + 380 + ((t * 2600 + i * 220) % 880), y - 10, 70, 16, X.lime);
  car(x, y, 1.15, c.T, { flameOn: 1.3, wheels: false, faces: storm ? ['wide', 'dead', 'happy'] : ['angry', 'happy', 'cool'], r: wob(t, 0.06, 0.8), c: '#8a35b8' });
  if (storm) for (let i = 0; i < 14; i++) { const q = (t * 2 + i * 0.29) % 1; px(g, 1100 - 1500 * q, 480 + i * 96 + wob(q, 40, 1), 260, 16, i % 2 ? X.cyan : P.white); }
  if (t < 0.7) { label('LEVEL 2', 540, 460, 128, P.yellow, 'center', P.red); } else { top(g, 'TEMPO', `${v} KM/H`, X.lime); topR('CREW', '3/3', X.cyan); }
};

// ---- 11  boss fight
const boss = (g, t, c) => {
  fill(g, '#2c2470'); for (let i = 0; i < 12; i++) px(g, 0, 700 + i * 60, W, 8 + i * 3, '#4a2a8a'); stars(g, c.T, 40, 0);
  const n = Math.floor(t / 0.22), q = (t / 0.22) % 1, hp = 1 - (n + 1) / 7;
  const bx = 700 + wob(t, 60, 1.2), by = 820 + wob(t, 40, 2);
  put(bx, by, () => { limb([[90, 10], [300, -20]], 34, '#1f3fa8'); poly([[270, -90], [340, -90], [320, 20], [280, 20]], P.white); shape((z) => z.ellipse(0, 20, 190, 130, 0, 0, 7), q < 0.3 ? P.white : '#1f7be8'); shape((z) => z.ellipse(-70, 0, 90, 74, 0, 0, 7), X.cyan); line([[-130, -40], [-80, -14]], 14); line([[-20, -40], [-50, -14]], 14); ball(-100, 14, 14, P.ink, 0); ball(-40, 14, 14, P.ink, 0); label('POLIZEI', 60, 90, 32); limb([[0, -110], [0, -150]], 16, P.grey); const l = 300 * Math.abs(Math.cos(t * 40)); line([[-l, -156], [l, -156]], 20, P.white); limb([[-140, 180], [140, 180]], 16, P.grey); });
  px(g, 0, 1560, W, 360, X.night); px(g, 0, 1560, W, 16, X.pink);
  car(360, 1480, 0.95, c.T, { faces: ['angry', 'angry', 'angry'] });
  const ax = lerp(420, bx, q), ay = lerp(1290, by + 60, q); put(ax, ay, () => shape((z) => star(z, 0, 0, 50), P.yellow), { r: q * 6 });
  const mx = lerp(bx - 60, 260, (t * 1.5) % 1), my = lerp(by + 150, 1520, (t * 1.5) % 1); ball(mx, my, 26, P.red); 
  if (q < 0.4 && n) pow(bx - 20, by + 40, q * 0.22, '', { r: 150, dur: 0.1, seed: n });
  label('ENDGEGNER', 540, 380, 96, P.red, 'center', P.white); bar(g, 140, 480, 800, hp, hp < 0.4 ? P.red : X.green);
};

// ---- 12  dance machine
const dance = (g, t, c) => {
  fill(g, X.night); for (let i = 0; i < 4; i++) { px(g, 60 + i * 130, 400, 110, 1180, '#2c2470'); }
  const beat = 0.219, arrow = (x, y, d, col, s = 1) => put(x, y, () => poly([[0, -50], [50, 4], [20, 4], [20, 48], [-20, 48], [-20, 4], [-50, 4]], col), { r: d * 1.5708, s }), D = [3, 2, 0, 1], C = [X.pink, X.cyan, P.yellow, X.green];
  for (let i = 0; i < 4; i++) arrow(115 + i * 130, 500, D[i], '#4b4670');
  for (let k = 0; k < 14; k++) { const lane = [0, 2, 1, 3, 2, 0, 3, 1][k % 8], y = 500 + (k * beat - t) * 1100; if (y > 470 && y < 1560) arrow(115 + lane * 130, y, D[lane], C[lane]); else if (y > 300 && y <= 470) { const q = (470 - y) / 170; put(115 + lane * 130, 500, () => shape((z) => z.arc(0, 0, 60 + 60 * q, 0, 7), null, 12, C[lane]), { a: 1 - q }); } }
  const n = Math.floor(t / beat) % 4, Q = [{ aL: [-150, -170], aR: [60, 20], lL: [-30, -10], lR: [14, 0] }, { aL: [-60, -20], aR: [150, 170], lL: [-14, 0], lR: [30, 10] }, { aL: [-90, -90], aR: [90, 90], lL: [-40, 20], lR: [40, -20] }, { aL: [-40, 40], aR: [40, -40], lift: 14 }][n];
  for (let i = 0; i < 6; i++) px(g, 600 + (i % 3) * 145, 1580 + Math.floor(i / 3) * 120, 135, 110, (i + Math.floor(t / beat)) % 3 ? '#4a2a8a' : C[i % 4]);
  guy({ x: 815, y: 1690, h: 620, face: 'cool', pose: Q, dir: n % 2 ? -1 : 1 });
  label(['GUT!', 'SUPER!', 'MEGA!', 'GAS!!'][Math.min(3, Math.floor(t / 0.24))], 540, 300, 96, P.yellow, 'center', P.red); label(`COMBO ${12 + Math.floor(t / beat)}`, 815, 840, 32);
};

// ---- 13  flood: the car becomes a submarine
const flood = (g, t, c) => {
  const k = cue(t, 0.1, 0.6, smooth), wl = lerp(1700, 640, k);
  fill(g, '#4b4670'); const r = rng(5); for (let i = 0; i < 50; i++) { const q = (t * 2.2 + r()) % 1; px(g, r() * W, q * 1900, 8, 70, i % 3 ? X.cyan : P.white); }
  px(g, 0, wl, W, H, '#1f7be8'); px(g, 0, wl + 420, W, H, '#1f3fa8'); px(g, 0, wl + 800, W, H, X.night); for (let i = 0; i < 14; i++) px(g, i * 80, wl - (Math.floor(t * 8 + i) % 2 ? 20 : 8), 80, 28, X.cyan);
  for (let i = 0; i < 5; i++) { const x = ((i * 300 + t * (i % 2 ? -260 : 200)) % 1400 + 1400) % 1400 - 160, y = 860 + i * 190; if (y > wl + 40) put(x, y, () => { poly([[-80, 0], [-120, -36], [-120, 36]], [P.orange, P.yellow, P.pink][i % 3]); oval(0, 0, 80, 44, [P.orange, P.yellow, P.pink][i % 3]); ball(40, -8, 10, P.ink, 0); }, { sx: i % 2 ? -1 : 1 }); }
  const y = Math.min(1420, Math.max(wl + 320, 1240)) + wob(t, 16, 1);
  car(540, y, 1.2, c.T, { faces: ['cool', 'happy', 'wide'], wheels: k < 0.4, c: k > 0.4 ? P.yellow : P.red });
  if (k > 0.4) { limb([[300, y - 330], [300, y - 460], [380, y - 460]], 34, P.yellow); box(376, y - 490, 30, 60, X.cyan, 2); put(170, y, () => { box(-24, -14, 40, 28, P.grey, 2); box(-40, -80 * Math.abs(Math.cos(t * 26)), 20, 160 * Math.abs(Math.cos(t * 26)), P.white, 2); }); g.save(); g.globalAlpha = 0.45; shape((z) => z.ellipse(520, y - 180, 300, 230, 0, Math.PI, 0), X.cyan, 12, P.white); g.restore(); for (let i = 0; i < 8; i++) { const q = (t * 1.2 + i / 8) % 1; ball(140 - 60 * q + 40 * r(), y - 60 - 500 * q, 10 + 16 * r(), null, 8, P.white); } }
  top(g, 'WETTER', 'LAND UNTER', X.cyan); topR('TIEFE', `${Math.floor(k * 65)} M`);
};

// ---- 14  brick breaker: smash the chart places
const breaker = (g, t, c) => {
  fill(g, X.bg); px(g, 20, 380, 1040, 16, '#8d86b0'); px(g, 20, 380, 16, 1300, '#8d86b0'); px(g, 1044, 380, 16, 1300, '#8d86b0');
  const step = c.dur / 6, k = Math.min(4, Math.floor(t / step)), q = (t / step) % 1, rows = [['#1', P.yellow], ['#5', P.orange], ['#10', P.red], ['#50', X.pink], ['#99', '#8a35b8']], alive = 4 - k;
  const hx = [300, 700, 440, 760, 540];
  rows.forEach(([s, col], j) => { const gone = j > alive || (j === alive && q > 0.5), y = 620 + j * 120; for (let i = 0; i < 6; i++) { const x = 60 + i * 162; if (!gone) { px(g, x, y, 150, 104, col); px(g, x, y, 150, 12, P.white); px(g, x, y + 92, 150, 12, P.ink); if (i % 2 === 0) label(s, x + 75, y + 56, 32); } else if (j === alive) { const e = (q - 0.5) * step, r = rng(i + j * 9); for (let m = 0; m < 4; m++) px(g, x + 40 + (r() - 0.5) * 1700 * e, y + 40 - 700 * e * r() + 2600 * e * e, 36, 28, col); } } });
  const y0 = 1480, yt = 620 + alive * 120 + 110, up = q < 0.5 ? q * 2 : 2 - q * 2, bx = q < 0.5 ? lerp(hx[(k + 4) % 5], hx[k], q * 2) : lerp(hx[k], hx[(k + 1) % 5], q * 2 - 1);
  put(bx, lerp(y0, yt, up), () => tv(k > 3 ? 'star' : 'angry', {}), { s: 2.9, r: t * 9 });
  const pxx = lerp(540, bx, 0.8); box(pxx - 150, 1540, 300, 50, X.cyan, 20); box(pxx - 110, 1540, 220, 50, P.white, 4); label('CHARTS', pxx, 1650, 32);
  if (k === 4 && q > 0.5) { label('PLATZ 1', 540, 1060, 128, P.yellow, 'center', P.red); }
  top(g, 'NOCH', `${Math.max(0, alive + (q > 0.5 ? 0 : 1))} REIHEN`); topR('BALL', '1');
};

// ---- 15  claw machine
const claw = (g, t, c) => {
  const a = 0.55, b = 0.95, e = c.dur - 0.25;
  fill(g, X.pink); for (let i = 0; i < 20; i++) px(g, ((i * 120 + t * 80) % 1200) - 120, 0, 56, H, '#ff8fb1');
  box(80, 400, 920, 1360, P.red, 20); box(140, 600, 800, 780, '#1a1546', 6); label('JUWELIER', 540, 510, 96, P.yellow); for (let i = 0; i < 11; i++) ball(120 + i * 84, 430, 12, (i + Math.floor(t * 8)) % 2 ? P.yellow : P.white, 0);
  const x = lerp(280, 610, cue(t, 0.05, a - 0.05, smooth)), d = t < b ? cue(t, a, b - a, smooth) : 1 - cue(t, b + 0.1, e - b, smooth), y = 720 + 380 * d, grab = t > b;
  const r = rng(6); for (let i = 0; i < 15; i++) { const gx = 200 + (i % 7) * 113 + r() * 20, gy = 1320 - Math.floor(i / 7) * 80 - r() * 20; if (i === 10) continue; put(gx, gy, () => (i % 4 === 2 ? watch(0.55, c.T) : gem(0.9, [X.cyan, P.pink, P.yellow, X.green][i % 4])), { r: (r() - 0.5) * 1.2 }); }
  put(x + (grab ? wob(t, 10, 2) : 0), grab ? y + 150 : 1190, () => gem(1.3, P.white));
  px(g, x - 8, 610, 16, y - 610, '#c9c6e0'); box(x - 60, y - 30, 120, 50, P.grey, 6); const o = grab ? 34 : 74; for (const s of [-1, 1]) limb([[x + s * 30, y + 20], [x + s * (o + 40), y + 80], [x + s * o, y + 150]], 20, '#c9c6e0');
  box(80, 1380, 920, 380, P.red, 0); limb([[300, 1560], [300 + 60 * Math.sin(t * 6), 1450]], 26, P.grey); ball(300 + 60 * Math.sin(t * 6), 1440, 42, P.yellow); box(240, 1560, 120, 36, P.ink, 4); ball(700, 1540, 60, t > a && t < b ? P.white : X.green); label('GREIF!', 700, 1660, 64); 
  if (t > b + 0.1 && blink(t, 7)) label('GLITZER!', 540, 680, 64, X.lime);
};

// ---- 16  on stage
const stage = (g, t, c) => {
  fill(g, X.bg); const n = Math.floor(t * 9.1);
  for (let i = 0; i < 4; i++) { g.globalAlpha = 0.6; const x = 180 + i * 240, d = wob(t + i * 0.3, 200, 1); poly([[x - 20, 380], [x + 20, 380], [x + d + 170, 1500], [x + d - 170, 1500]], RB[(i + n) % 6], 0); g.globalAlpha = 1; }
  shape((q) => star(q, 540, 900, 470 + 30 * c.bass), n % 2 ? P.yellow : P.orange); shape((q) => star(q, 540, 900, 330), P.red, 0);
  px(g, 0, 1420, W, 100, '#4a2a8a'); px(g, 0, 1420, W, 20, P.yellow); for (let i = 0; i < 12; i++) ball(45 + i * 90, 1476, 18, (i + n) % 2 ? P.yellow : P.white, 0);
  guy({ x: 540, y: 1430 - 30 * hop(t, 2.28), h: 700, face: 'star', pose: { aL: [-140, -165], aR: [60, 150], lL: [-20, 0], lR: [20, 0] }, hold: () => { limb([[0, 0], [-5, -9]], 3, P.ink, 4); ball(-6, -11, 4.4, P.grey, 5); } });
  px(g, 0, 1520, W, 400, X.night); const r = rng(8); for (let i = 0; i < 9; i++) put(60 + i * 120, 1700 - 50 * hop(t + r(), 2.28), () => { limb([[-24, 20], [-32, -28 - 8 * r()]], 7, X.violet); tv('heart', { shell: [P.mint, P.pink, P.blue, P.yellow][i % 4] }); }, { s: 3 });
  label('STAR', 540, 330, 160, P.yellow, 'center', P.red);
};

// ---- 17  slot machine, jackpot
const slot = (g, t, c) => {
  const S = [c.at(26.9), c.at(27.56), c.at(27.9)], win = c.at(27.92), n = Math.floor(t * 9.1);
  fill(g, t > win && n % 2 ? P.yellow : '#4a2a8a'); for (let i = 0; i < 24; i++) { g.save(); g.translate(540, 960); g.rotate(i * 0.2618 + t * 0.8); px(g, 0, -40, 1700, 80, t > win ? P.red : '#8a35b8'); g.restore(); }
  limb([[990, 1180], [1010, 820 + 260 * Math.sin(clamp(t / 0.3) * 3.14)]], 30, P.grey); ball(1010, 800 + 260 * Math.sin(clamp(t / 0.3) * 3.14), 56, P.red);
  box(80, 560, 880, 1120, P.red, 30); box(130, 760, 780, 470, P.ink, 10); label(t > win ? 'JACKPOT' : 'AWARD/UHR', 520, 670, t > win ? 96 : 64, P.yellow);
  const sym = [() => trophy(1), () => watch(0.95, 0), () => gem(1.1)];
  S.forEach((s, i) => { const x = 262 + i * 258; box(x - 118, 785, 236, 420, P.white, 6); g.save(); g.beginPath(); g.rect(x - 110, 793, 220, 404); g.clip(); if (t < s) { const o = (t * 5 + i * 0.4) % 3; for (let k = -1; k < 4; k++) put(x, 995 + (((k + o) % 3) - 1) * 300, sym[(k + 3) % 3]); } else put(x, 995 + 30 * Math.sin((t - s) * 40) * Math.exp(-(t - s) * 14), sym[[0, 1, 0][i]], { s: t > win ? 1 + 0.08 * Math.sin(t * 30) : 1 }); g.restore(); });
  px(g, 130, 988, 780, 12, P.red); box(230, 1300, 580, 130, P.ink, 10); label(t > win ? 'NIMM BEIDES' : 'NIMM ICH ...', 520, 1368, 32, X.lime); box(230, 1500, 580, 120, X.night, 10);
  const r = rng(4); if (t > win) for (let i = 0; i < 40; i++) { const q = (t - win) * (1.2 + r()), a = r() * 6.28; put(520 + Math.cos(a) * 900 * q, 1560 - 1100 * q * r() + 1400 * q * q, () => ball(0, 0, 30, P.yellow, 8), { sx: Math.cos(t * 16 + i) }); }
};

export default {
  title: 'Arcade', look: 'pixel',
  shots: [[0, title], [1.16, race], [4.16, maze], [5.54, pedal], [6.54, rainRun], [7.82, climb], [9.5, shop], [11.64, power], [12.62, pick], [15.26, space], [18.2, boss], [19.58, dance], [20.52, flood], [21.82, breaker], [23.5, claw], [25.62, stage], [26.64, slot]],
};
