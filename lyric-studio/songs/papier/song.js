// Paper collage, 35.4 s. Shots and words sit on fixed times of the sound.
import { W, H, clamp, lerp, out, inn, smooth, back, lin, cue, rng, run, walk } from '../../engine/lib.js';
import { P, cut, shape, poly, box, ball, oval, limb, line, flat, txt, put, star, tv, guy, bill, crown, trophy, flame, pow } from '../../engine/kit.js';
import { bg, floor, houses } from '../../engine/print.js';

const F = 1400;
const wob = (t, a = 4, hz = 2) => a * Math.sin(t * hz * 6.283);
const hop = (t, hz = 2) => Math.abs(Math.sin(t * hz * 3.1416));

function globe(r, T) {
  ball(0, 0, r, P.blue);
  G2(r, () => { for (const [x, y, a, b] of [[-0.5, -0.35, 0.42, 0.3], [-0.25, 0.4, 0.22, 0.36], [0.45, -0.2, 0.36, 0.42], [0.55, 0.45, 0.2, 0.16]]) { const q = ((x + T * 0.5 + 1.4) % 2.8) - 1.4; oval(q * r, y * r, a * r, b * r, P.mint, 5); } });
  ball(0, 0, r, null);
}
let ctx;
function G2(r, fn) { ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.clip(); fn(); ctx.restore(); }
const scene = (fn) => (g, t, c) => { ctx = g; fn(g, t, c); };

// 1  the world as a basketball, straight into the bin
const world = scene((g, t, c) => {
  bg(g, P.red, '#d92e22', c.T); floor(F, P.paper, 1);
  const k = clamp((t - 0.22) / 0.42), land = t > 0.64;
  const x = lerp(400, 830, k), y = lerp(820, 1130, k) - 420 * Math.sin(k * Math.PI);
  cut(() => oval(830, 1130, 128, 30, P.ink));
  if (!land || t < 0.7) cut(() => put(x, y, () => globe(130, c.T), { r: k * 5 }));
  cut(() => { poly([[700, 1130], [960, 1130], [925, 1430], [735, 1430]], P.grey); for (const q of [0.25, 0.5, 0.75]) line([[lerp(700, 960, q), 1140], [lerp(735, 925, q), 1424]], 5); txt('MÜLL', 830, 1290, 74, P.white); });
  cut(() => guy({ x: 300, y: F + 30, h: 700, face: land ? 'cool' : 'angry', pose: t < 0.22 ? { aL: [150, 170], aR: [150, 178], lean: -4 } : { aL: [120, 100], aR: [128, 108], lift: 16 * Math.sin(k * Math.PI), lL: [-12, -20], lR: [10, 2] } }));
  if (t < 0.22) cut(() => put(400, 790, () => globe(130, c.T)));
  pow(830, 1010, t - 0.64, 'ZACK!', { r: 220 });
});

// 2  money on the barbecue
const grill = scene((g, t, c) => {
  bg(g, P.yellow, '#ffb300', c.T, { y: 1150 }); floor(F, P.red, 4);
  cut(() => guy({ x: 270, y: F + 40, h: 700, top: P.blue, legs: P.ink, face: 'happy', pose: { aL: [-30, 20], aR: [74 + wob(t, 14, 3), 92], lean: 4 }, hold: () => { limb([[0, 0], [16, 8]], 2.4, P.grey, 5); box(15, 4, 10, 8, P.grey, 1, 5); } }));
  cut(() => { for (const x of [650, 890]) limb([[x + (x < 770 ? 40 : -40), 1230], [x, F + 40]], 16, P.ink, 5); });
  cut(() => flame(770, 1120, 330, 330, c.T, 6));
  cut(() => { shape((q) => { q.moveTo(560, 1110); q.lineTo(980, 1110); q.bezierCurveTo(970, 1290, 570, 1290, 560, 1110); q.closePath(); }, P.ink); line([[600, 1150], [940, 1150]], 6, P.grey); });
  for (let i = 0; i < 4; i++) { const j = hop(t + i * 0.13, 1.6); cut(() => put(620 + i * 100, 1080 - 130 * j, () => bill(0.95), { r: j * 3 * (i % 2 ? 1 : -1) })); }
  const r = rng(4);
  for (let i = 0; i < 12; i++) { const q = (t * 0.9 + r()) % 1; put(560 + r() * 420, 1000 - 520 * q, () => flat((z) => z.rect(-9, -9, 18, 18), i % 2 ? P.red : P.ink), { r: q * 9, a: 1 - q }); }
});

// 3  ploughing all night, sun and moon spin around
const plough = scene((g, t, c) => {
  const a = t * 3.3, night = Math.cos(a) < 0;
  bg(g, night ? P.night : '#7fc4ea', night ? '#252a60' : '#93d1f2', c.T, { rays: 14 });
  cut(() => put(540 + 420 * Math.sin(a), 1150 - 560 * Math.cos(a), () => { poly(Array.from({ length: 24 }, (_, i) => { const m = (i / 24) * 6.283, d = i % 2 ? 105 : 140; return [Math.cos(m) * d, Math.sin(m) * d]; }), P.yellow); }));
  cut(() => put(540 - 420 * Math.sin(a), 1150 + 560 * Math.cos(a), () => shape((q) => { q.arc(0, 0, 110, 0.6, 5.1); q.bezierCurveTo(-10, -60, 0, 60, 90, 62); q.closePath(); }, P.white)));
  floor(1360, P.brown, 7, 10);
  for (let i = 0; i < 6; i++) line([[-50, 1470 + i * 80], [1130, 1450 + i * 88]], 12, '#6e3d17');
  const j = 8 * hop(t, 3);
  cut(() => { limb([[330, 1130 - j], [520, 1240], [640, 1260]], 20, P.grey); poly([[600, 1240], [740, 1250], [650, 1420], [590, 1400]], P.red); ball(530, 1350, 62, P.ink); ball(530, 1350, 24, P.yellow, 5); });
  const r = rng(2); for (let i = 0; i < 10; i++) { const q = (t * 1.6 + r()) % 1; put(700 + 240 * q * r(), 1380 - 330 * Math.sin(q * 3.1) * r(), () => ball(0, 0, 14 + r() * 18, P.brown, 5)); }
  cut(() => guy({ x: 240, y: 1390 - j * 0.6, h: 640, side: true, face: t > 1.3 ? 'dead' : 'angry', pose: { ...walk(t * 2.2), lean: 20, head: -12, aL: [62, 78], aR: [66, 82] } }));
  cut(() => put(780, 700, () => { box(-190, -84, 380, 168, P.white, 14); txt('SCHLAF', 0, -40, 50, P.grey); txt('0 STUNDEN', 0, 32, 84, P.red); }, { r: 0.06 + wob(t, 0.02, 3) }));
});

// 4  rocket to the summit
const summit = scene((g, t, c) => {
  const hit = c.at(5.08), k = cue(t, 0, hit, smooth);
  bg(g, P.blue, '#2a63e6', c.T, { dots: P.white, from: -1 });
  const sc = lerp(900, 0, k);
  for (const [x, w, y, f] of [[160, 420, 980, '#0f3da6'], [930, 460, 900, '#0f3da6']]) cut(() => poly([[x - w, F + 500], [x, y + sc * 0.4], [x + w, F + 500]], f));
  cut(() => { poly([[540 - 560, F + 700 + sc], [540, 1010 + sc], [540 + 560, F + 700 + sc]], P.grey); poly([[540 - 150, 1230 + sc], [540, 1010 + sc], [540 + 150, 1230 + sc], [600, 1190 + sc], [540, 1270 + sc], [480, 1190 + sc]], P.white); });
  for (const [x, y] of [[120, 700], [900, 860], [300, 1250]]) cut(() => { const yy = ((y + t * 900 * (1 - k * 0.9)) % 1700); oval(x, yy, 120, 46, P.white, 5); oval(x + 70, yy - 28, 70, 46, P.white, 5); });
  if (t < hit) {
    const y = lerp(1500, 900, k);
    cut(() => { put(540 + wob(t, 9, 9), y, () => { put(0, 225, () => flame(0, 0, 130, 260 + wob(t, 40, 8), c.T, 3), { r: Math.PI }); poly([[-70, 180], [-130, 240], [-70, 70]], P.blue); poly([[70, 180], [130, 240], [70, 70]], P.blue); shape((q) => { q.moveTo(-80, 210); q.bezierCurveTo(-110, -80, -40, -210, 0, -260); q.bezierCurveTo(40, -210, 110, -80, 80, 210); q.closePath(); }, P.red); ball(0, 90, 40, P.yellow); }, { r: 0.05 }); });
    cut(() => guy({ x: 540 + wob(t, 9, 9), y: y + 110, h: 440, top: P.yellow, face: 'happy', pose: { lL: [-52, 20], lR: [52, -20], aL: [-150, -170], aR: [150, 170] } }));
  } else {
    const q = t - hit;
    cut(() => { limb([[660, 1040], [660, 660]], 12, P.white); shape((z) => { z.moveTo(666, 660); z.quadraticCurveTo(740, 630 + wob(t, 14, 3), 880, 672); z.lineTo(880, 800); z.quadraticCurveTo(760, 770 + wob(t, 14, 3), 666, 800); z.closePath(); }, P.yellow); txt('1', 770, 730, 100, P.ink); });
    cut(() => guy({ x: 540, y: 1050, h: 470, top: P.yellow, face: 'star', pose: { aL: [-140, -165], aR: [96, 100], lift: 7 * hop(q, 2) } }));
    pow(540, 1080, q, '', { r: 330, c: P.white, c2: P.yellow, dur: 0.25 });
  }
});

// 5  a sea of thumbs down, he relaxes in a deck chair
const haters = scene((g, t, c) => {
  const tag = c.at(7.52);
  bg(g, P.mint, '#27a583', c.T, { y: 900 });
  const thumb = (s, f) => put(0, 0, () => { limb([[170, 330], [120, 40], [60, 10]], 60, f); limb([[-22, 30], [-30, 150]], 44, P.white); box(-60, -56, 140, 116, P.white, 30); for (const y of [-26, 2, 30]) line([[-54, y], [-6, y]], 7); }, { s });
  for (const [n, y, s, f] of [[6, 960, 0.75, P.night], [6, 1090, 0.95, P.blue]]) for (let i = 0; i < n; i++) cut(() => put(90 + i * 182 + (s > 0.8 ? -30 : 40), y + 300 * (1 - cue(t, i * 0.05, 0.3, back)) + wob(t + i * 0.21, 26, 2), () => thumb(s, f), { r: wob(t + i * 0.3, 0.12, 2) }));
  floor(1330, P.yellow, 9);
  cut(() => { limb([[300, 1520], [470, 1270]], 18, P.brown); limb([[760, 1520], [600, 1330]], 18, P.brown); limb([[330, 1200], [470, 1400], [760, 1400]], 44, P.red); });
  cut(() => guy({ x: 470, y: 1432, h: 620, top: P.white, legs: P.red, face: 'cool', pose: { sit: 12, lean: -30, head: 20, lL: [84, 78], lR: [88, 80], aL: [-46, -150], aR: [62, 132] }, side: true, hold: () => { poly([[-7, -13], [7, -13], [5, 4], [-5, 4]], P.pink, 5); line([[2, -12], [7, -22]], 1.6, P.red); } }));
  if (t > tag) cut(() => put(800, 800, () => { poly([[-200, -90], [150, -90], [220, 0], [150, 90], [-200, 90]], P.red); ball(158, 0, 18, P.white); txt('0,99 €', -36, 8, 124, P.white); }, { s: lerp(2.4, 1, cue(t, tag, 0.12)), r: -0.14 }));
});

// 6  boombox smashes through the ceilings
const levels = scene((g, t, c) => {
  const top = c.at(9.3), k = cue(t, 0.1, top - 0.1, lin), y0 = k * 1700;
  bg(g, P.pink, '#ff7aa2', c.T, { rays: 0 });
  for (let i = -1; i < 5; i++) {
    const y = 1420 - i * 640 + y0; if (y < -200 || y > 2300) continue;
    const broke = 900 > y - 60 && i > 0, col = [P.yellow, P.mint, P.blue, P.orange, P.red][(i + 5) % 5];
    g.fillStyle = col; g.globalAlpha = 0.9; g.fillRect(-60, y - 640, 1200, 640); g.globalAlpha = 1;
    cut(() => { box(90, y - 420, 150, 190, P.white, 6); line([[165, y - 420], [165, y - 230]], 6); txt(`LVL ${i + 1}`, 900, y - 330, 96, P.ink); });
    if (!broke) cut(() => box(-80, y, 1240, 64, P.white));
    else { cut(() => { poly([[-80, y], [300, y], [260, y + 30], [330, y + 64], [-80, y + 64]], P.white); poly([[1160, y], [790, y], [840, y + 26], [760, y + 64], [1160, y + 64]], P.white); }); const q = (y - 960) / 900, r = rng(i + 3); for (let m = 0; m < 9; m++) put(540 + (r() - 0.5) * 900 * q, y - 200 * Math.sin(clamp(q) * 3) * r() + 400 * q * q, () => poly([[-24, -18], [22, -24], [28, 16], [-16, 24]], P.white, 5), { r: q * 12 * r() }); }
  }
  const j = wob(t, 8, 8), done = t >= top;
  if (done) pow(540, 830, t - top, '', { r: 480, dur: 0.6 });
  cut(() => guy({ x: 540 + j, y: 1500, h: 600, top: P.ink, legs: P.grey, face: done ? 'star' : 'angry', pose: { aL: [-160, -178], aR: [160, 178], lL: [-16, 24], lR: [14, 34] } }));
  cut(() => put(540 + j, 830, () => { limb([[-120, -120], [-90, -190], [90, -190], [120, -120]], 18, P.grey); box(-250, -120, 500, 240, P.red, 22); for (const x of [-150, 150]) { const p = 82 + 14 * c.bass; ball(x, 10, p, P.ink); ball(x, 10, p * 0.62, P.grey, 5); ball(x, 10, 18, P.white, 5); } box(-46, -84, 92, 60, P.yellow, 6); for (const x of [-30, 0, 30]) box(x - 11, 30, 22, 34, P.white, 4, 5); }, { s: 1 + 0.04 * c.bass, r: wob(t, 0.03, 4) }));
});

// 7  shopping trolley, no brakes
const trolley = scene((g, t, c) => {
  bg(g, P.orange, '#ff6a00', c.T, { rays: 20, x: 1080, y: 700, spin: 0.6 });
  houses(1100, P.night, 5, P.yellow, (t * 900) % 700);
  poly([[-60, 1080], [1140, 1480], [1140, 2100], [-60, 2100]], P.white, 0); poly([[-60, 1110], [1140, 1510], [1140, 2100], [-60, 2100]], P.ink, 0);
  for (let i = -1; i < 6; i++) { const x = ((i * 260 - t * 2100) % 1560 + 1560) % 1560 - 200; put(x, 1200 + (x + 60) * 0.3333 + 190, () => poly([[-70, -14], [70, 32], [70, 56], [-70, 10]], P.yellow, 0)); }
  put(520 + wob(t, 14, 5), 1260 + wob(t, 7, 9), () => {
    cut(() => put(-330, 30, () => flame(0, 0, 150, 340 + wob(t, 60, 9), c.T, 3), { r: -Math.PI / 2 - 0.1 }));
    cut(() => guy({ x: -10, y: 60, h: 560, face: 'wide', top: P.blue, legs: P.red, pose: { sit: 14, lean: -8, aL: [-160 + wob(t, 14, 4), -178], aR: [160 + wob(t, 14, 5), 178], lL: [70, 70], lR: [80, 80] }, side: true }));
    cut(() => { poly([[-230, -150], [250, -110], [190, 80], [-170, 80]], '#cfd3dc'); for (let i = 1; i < 7; i++) line([[-230 + i * 68, -150 + i * 5.7], [-170 + i * 51, 80]], 5); for (const y of [0.33, 0.66]) line([[-230 + 60 * y, -150 + 230 * y], [250 - 60 * y, -110 + 190 * y]], 5); limb([[-230, -150], [-310, -190]], 18, P.red); limb([[-170, 80], [-150, 130], [190, 130]], 12, P.grey); for (const x of [-120, 160]) ball(x, 158, 36, P.ink); });
  }, { r: 0.32 });
  const off = c.at(10.94), q = t - off;
  if (q > 0) cut(() => put(700 - 700 * q, 900 - 700 * q + 900 * q * q, () => { box(-120, -52, 240, 104, P.red, 14); txt('STOP', 0, 4, 90, P.white); }, { r: -q * 9 }));
});

// 8  family dinner
const family = scene((g, t, c) => {
  bg(g, P.yellow, '#ffb52e', c.T, { y: 900 }); floor(1480, P.brown, 12);
  cut(() => { ball(860, 700, 130, P.white); for (let i = 0; i < 12; i++) line([[860 + 104 * Math.cos(i * 0.5236), 700 + 104 * Math.sin(i * 0.5236)], [860 + 118 * Math.cos(i * 0.5236), 700 + 118 * Math.sin(i * 0.5236)]], 7); line([[860, 700], [860 + 90 * Math.cos(t * 9), 700 + 90 * Math.sin(t * 9)]], 9, P.red); line([[860, 700], [860 + 56 * Math.cos(t * 0.8), 700 + 56 * Math.sin(t * 0.8)]], 12); });
  const M = [[170, 560, { top: P.mint, shell: P.pink, bow: true, face: 'happy' }], [420, 690, { top: P.red, face: 'heart' }], [680, 620, { top: P.blue, shell: P.white, face: 'happy' }], [915, 430, { top: P.yellow, shell: P.mint, face: 'star' }]];
  M.forEach(([x, h, o], i) => cut(() => guy({ x, y: 1500 - 16 * hop(t + i * 0.13, 2) * (i === 3 ? 3 : 1), h, ...o, pose: { aL: [-34, 40 + wob(t + i, 20)], aR: [34, -40 - wob(t + i, 20)], head: wob(t + i * 0.2, 6, 1) } })));
  cut(() => { box(20, 1290, 1040, 54, P.white, 10); poly([[60, 1344], [1020, 1344], [980, 1640], [100, 1640]], P.red); for (let i = 0; i < 6; i++) line([[150 + i * 156, 1350], [160 + i * 152, 1630]], 14, P.white); });
  for (const [x, f] of [[210, P.mint], [540, P.orange], [840, P.mint]]) cut(() => { oval(x, 1284, 110, 28, P.white); shape((q) => { q.arc(x, 1278, 66, Math.PI, 0); q.closePath(); }, f); const s = wob(t, 8, 1); line([[x - 16, 1190], [x - 16 + s, 1160], [x - 16 - s, 1130]], 7, P.white); line([[x + 20, 1190], [x + 20 - s, 1160], [x + 20 + s, 1130]], 7, P.white); });
});

// 9  boxing through a wall
const fight = scene((g, t, c) => {
  const end = c.at(14.86), hit = 0.246, n = Math.floor(t / hit), q = (t / hit) % 1, done = t >= end;
  bg(g, P.blue, '#184bc0', c.T, { x: 760, rays: 18 }); floor(F, P.paper, 15);
  const wall = (i, j) => [600 + i * 130 + (j % 2) * -60, 620 + j * 98];
  const r = rng(8);
  for (let j = 0; j < 8; j++) for (let i = 0; i < 4; i++) {
    const [x, y] = wall(i, j), e = done ? t - end : 0, vx = 300 + r() * 1100, vy = -900 * r() - 100, s = (r() - 0.5) * 14;
    cut(() => put(x + 65 + vx * e + (done ? 0 : 9 * (1 - q) * r()), y + 48 + vy * e + 1500 * e * e, () => box(-62, -46, 124, 92, (i + j) % 3 ? P.red : P.orange, 5), { r: s * e }));
  }
  if (!done) { g.save(); line([[640, 930], [720, 880], [780, 960], [860, 900]].slice(0, 2 + (n % 3)), 11); if (n > 3) line([[650, 940], [700, 1050], [800, 1080], [840, 1190]], 11); if (n > 5) line([[660, 900], [690, 780], [790, 740], [830, 640]], 11); g.restore(); }
  const L = n % 2 === 0, p = done ? 1 : Math.sin(clamp(q * 1.4) * Math.PI), glove = (s) => ball(0, 0, 10, P.red, 6);
  const m = { x: 330 + (done ? 30 : 0), y: F + 40, h: 720, side: true, top: P.white, legs: P.ink, face: done ? 'star' : 'angry', pose: { lean: 12 + 8 * p, lL: [-30, -40], lR: [28, 6], aL: L || done ? [lerp(40, 92, p), lerp(150, 94, p)] : [40, 150], aR: !L || done ? [lerp(48, 94, p), lerp(158, 96, p)] : [48, 158] } };
  let o; cut(() => { o = guy(m); }); for (const [x, y] of [o.handL, o.handR]) cut(() => put(x, y, () => ball(0, 0, 58, P.red)));
  if (!done) pow(660, 860 + (L ? 0 : 110), q * hit, '', { r: 150, dur: 0.12, seed: n }); else pow(760, 900, t - end, 'BÄMM!', { r: 340, dur: 0.6 });
});

// 10  moving a mountain with a hand truck
const mountain = scene((g, t, c) => {
  bg(g, '#7fc4ea', '#93d1f2', c.T, { y: 1100 }); floor(F, P.mint, 18);
  const lift = cue(t, 0.35, 0.5, back), go = clamp((t - 0.95) / 1.2), x = 40 * lift + 330 * go, tilt = -0.34 * lift, b = 10 * hop(t, 4) * (go > 0 ? 1 : 0);
  for (const [px, py] of [[760, 760], [180, 690]]) cut(() => { oval(px - t * 90, py, 110, 42, P.white, 5); oval(px + 60 - t * 90, py - 26, 66, 44, P.white, 5); });
  put(400 + x, F - 10 - b, () => {
    cut(() => { poly([[-10, -30], [70, -330], [150, -520], [210, -440], [290, -640], [400, -380], [470, -300], [560, -30]], P.grey); poly([[290, -640], [222, -478], [262, -506], [292, -452], [326, -510], [362, -470]], P.white); poly([[150, -520], [112, -434], [150, -456], [186, -472]], P.white); });
    cut(() => put(270, -210, () => { ball(-60, -16, 30, P.white, 5); ball(60, -16, 30, P.white, 5); ball(-60 + wob(t, 6, 2), -10, 12, P.ink, 0); ball(60 + wob(t, 6, 2), -10, 12, P.ink, 0); oval(0, 60, 24, 30, P.ink, 0); }));
    cut(() => { limb([[-20, -10], [-20, -560], [-110, -600]], 20, P.red); limb([[-20, -10], [300, -10]], 20, P.red); ball(-4, 14, 50, P.ink); ball(-4, 14, 18, P.yellow, 5); });
  }, { r: tilt });
  cut(() => guy({ x: 190 + x, y: F + 40, h: 640, side: true, face: go > 0 ? 'happy' : 'angry', pose: { ...(go > 0 ? walk(t * 2) : { lL: [-26, -34], lR: [20, 6] }), lean: go > 0 ? 6 : 14, aL: [70, 104], aR: [74, 110] } }));
  cut(() => put(880, 1500, () => { box(-150, -60, 300, 120, P.yellow, 8); txt('UMZUG', 0, 4, 100, P.ink); }, { r: 0.05 }));
});

// 11  bird cage opens
const cage = scene((g, t, c) => {
  const o = c.at(18.86), k = cue(t, o, 0.25, back), free = t > o;
  bg(g, free ? P.yellow : P.night, free ? '#ffb52e' : '#252a60', c.T, { y: 950 });
  if (!free) floor(1560, '#0f1230', 20);
  const sw = free ? 0.02 : wob(t, 0.06, 0.8);
  put(540, 520, () => {
    cut(() => { limb([[0, -700], [0, -40]], 10, P.grey); ball(0, -30, 30, null, 12); });
    const a = free ? t - o : 0;
    cut(() => { oval(0, 760, 300, 48, P.brown); });
    if (!free) for (const [x, h, f] of [[-160, 400, 'dead'], [10, 500, 'sleep'], [175, 390, 'dead']]) cut(() => guy({ x, y: 770, h, top: P.white, legs: P.white, shell: x === 20 ? P.orange : P.mint, face: f, pose: { aL: [-20, -160], aR: [20, 160] } }));
    cut(() => { for (let i = -4; i <= 4; i++) { if ((free && Math.abs(i) < 3) || (i && i % 2 === 0 && Math.abs(i) < 4)) continue; const x = i * 72; shape((q) => { q.moveTo(0, 0); q.bezierCurveTo(x * 0.9, 20, x, 120, x, 260); q.lineTo(x, 750); }, null, 14, P.yellow); } shape((q) => q.ellipse(0, 270, 290, 34, 0, 0, 7), null, 12, P.yellow); });
    if (free) cut(() => put(288, 480, () => { box(0, -210, lerp(20, 250, k), 480, null, 4, 12, P.yellow); for (let i = 1; i < 4; i++) line([[(i * lerp(20, 250, k)) / 4, -205], [(i * lerp(20, 250, k)) / 4, 265]], 11, P.yellow); }));
  }, { r: sw });
  if (free) {
    const a = t - o;
    [[-1, P.white, P.mint], [0, P.red, P.orange], [1, P.blue, P.mint]].forEach(([i, f, s]) => cut(() => { const x = 540 + i * 300 * out(clamp(a * 2)), y = 1230 - 170 * Math.sin(clamp(a * 1.1) * 3.1) - (i ? 40 : 190) * clamp(a * 2), w = wob(t + i, 34, 5); guy({ x, y: y + 270, h: 470, top: f, shell: s, face: 'happy', pose: { aL: [-104 - w, -112 - w], aR: [104 + w, 112 + w], lL: [-24, 18], lR: [24, -18], lean: i * 8 } }); }));
    const r = rng(3); for (let i = 0; i < 9; i++) { const x = 540 + (r() - 0.5) * 1500 * a, y = 1000 - 1100 * a * (0.4 + r()), f = Math.sin(t * 26 + i) * 26; cut(() => { shape((q) => { q.moveTo(x - 52, y - f); q.quadraticCurveTo(x - 20, y - 14, x, y + 8); q.quadraticCurveTo(x + 20, y - 14, x + 52, y - f); q.quadraticCurveTo(x + 16, y + 4, x, y + 26); q.quadraticCurveTo(x - 16, y + 4, x - 52, y - f); }, P.white, 5); }); }
  }
});

// 12  umbrella against the blah
const blah = scene((g, t, c) => {
  bg(g, P.red, '#d92e22', c.T, { x: -100, y: 700, rays: 22 }); floor(F, P.yellow, 22);
  const m = (x, y, s, r) => cut(() => put(x, y, () => { poly([[-90, -30], [70, -100], [70, 100], [-90, 30]], P.white); box(-140, -34, 54, 68, P.ink, 10); poly([[-40, 40], [0, 50], [-14, 120], [-54, 110]], P.ink); oval(70, 0, 26, 104, P.grey); }, { s, r }));
  m(140 + wob(t, 10, 8), 700, 1.15, 0.5); m(90, 1010 + wob(t, 8, 7), 1, 0.12); m(330 + wob(t, 8, 9), 590, 0.9, 0.85);
  const r = rng(6), U = [735, 960];
  for (let i = 0; i < 13; i++) {
    const q = (t * 1.1 + i / 13) % 1, a = r() * 0.8 - 0.2, sx = 180, sy = 640 + r() * 380;
    let x, y, s = 0.75 + r() * 0.4, rot = 0;
    if (q < 0.55) { const z = q / 0.55; x = lerp(sx, U[0] - 210, z); y = lerp(sy, U[1] - 60 + a * 200, z); } else { const z = (q - 0.55) / 0.45; x = U[0] - 210 - 260 * z; y = U[1] - 60 + a * 200 - 260 * z + 900 * z * z; rot = -z * 5; }
    cut(() => put(x, y, () => { shape((p) => { p.ellipse(0, 0, 84, 50, 0, 0, 7); }, [P.white, P.paper, P.mint][i % 3], 6); txt(['BLA', 'BUH', '#!?'][i % 3], 0, 3, 54, P.ink); }, { s, r: rot }));
  }
  cut(() => guy({ x: 810, y: F + 40, h: 660, dir: -1, side: true, top: P.blue, legs: P.ink, face: 'cool', pose: { aL: [10, 20], aR: [84, 128], ...{ lL: [-10, -14], lR: [10, 4] }, head: wob(t, 5, 2) } }));
  cut(() => put(U[0], U[1], () => { limb([[40, 40], [-10, -10]], 12, P.grey); shape((q) => { q.moveTo(-20, -290); q.bezierCurveTo(-250, -200, -270, 70, -150, 250); q.quadraticCurveTo(-130, 150, -60, 130); q.quadraticCurveTo(-50, 20, 10, -10); q.quadraticCurveTo(10, -90, 90, -120); q.quadraticCurveTo(70, -230, -20, -290); q.closePath(); }, P.yellow); line([[-20, -290], [-60, 130]], 6); line([[-20, -290], [10, -10]], 6); }, { r: 0.05 + wob(t, 0.03, 8), s: 1.1 }));
});

// 13  jealous eyes behind the fence
const best = scene((g, t, c) => {
  const top = c.at(23.24), k = cue(t, top - 0.08, 0.2, back);
  bg(g, P.yellow, '#ffb52e', c.T, { y: 900, spin: 0.35 }); houses(1240, P.blue, 11, P.white);
  floor(1300, P.mint, 24);
  cut(() => { box(360, lerp(1290, 1200, k), 360, 400, P.white, 6); txt('1', 540, lerp(1290, 1200, k) + 130, 200, P.red); });
  let o; cut(() => { o = guy({ x: 540, y: lerp(1310, 1220, k), h: 500, face: t > top ? 'star' : 'cool', pose: t > top ? { aL: [-150, -172], aR: [150, 172], lift: 6 * hop(t, 2) } : { aL: [-40, 40], aR: [40, -40] } }); });
  if (t > top) { cut(() => put((o.handL[0] + o.handR[0]) / 2, o.handL[1] - 128, () => trophy(0.9), { r: wob(t, 0.05, 1.5) })); }
  [[110, P.mint], [300, P.grey], [780, P.mint], [970, P.grey]].forEach(([x, s], i) => cut(() => guy({ x, y: 1800 - 130 * cue(t, 0.25 + i * 0.22, 0.25, back) + wob(t + i, 5, 3), h: 560, top: '#2c7a3f', shell: '#5fbf4a', face: 'envy', glow: '#7dff5a', pose: { aL: [-30, -150], aR: [30, 150], head: (540 - x) / 40 } })));
  cut(() => { for (let i = 0; i < 9; i++) poly([[i * 128 - 30, 1480], [i * 128 + 22, 1430], [i * 128 + 74, 1480], [i * 128 + 74, 1960], [i * 128 - 30, 1960]], P.brown); box(-40, 1560, 1200, 44, P.brown); });
});

// 14  puppet on strings
const puppet = scene((g, t, c) => {
  const h2 = c.at(25.2), hate = t > h2;
  bg(g, hate ? P.red : '#2c7a3f', hate ? '#c4261b' : '#256a36', c.T, { y: 700, rays: 18 }); floor(1500, P.ink, 26);
  const s = wob(t, 60, 1), hx = 540 + s, y = 660;
  const j = wob(t, 40, 2), body = { x: 540 + s * 0.5, y: 1500 - 40 * hop(t, 2), h: 600, face: hate ? 'angry' : 'envy', glow: hate ? P.red : '#7dff5a', top: P.grey, legs: P.grey, shell: hate ? P.orange : '#5fbf4a', pose: { aL: [-110 - j, -160 + j], aR: [110 - j, 160 + j], lL: [-20 - j * 0.6, 10], lR: [20 - j * 0.6, -10], head: wob(t, 14, 1.4) } };
  let o; cut(() => { o = guy(body); });
  for (const [a, b] of [[-190, o.handL], [0, [o.head[0], o.head[1] - 90]], [190, o.handR]]) line([[hx + a, y + 10], b], 6, P.white);
  cut(() => put(hx, y, () => { limb([[-230, 0], [230, 0]], 26, P.brown); limb([[0, -70], [0, 60]], 26, P.brown); limb([[190, -430], [60, -190]], 170, P.ink); box(-150, -230, 270, 190, P.white, 60); for (let i = 0; i < 4; i++) limb([[-110 + i * 64, -60], [-120 + i * 70, 10]], 46, P.white); limb([[110, -150], [170, -50]], 48, P.white); }, { r: wob(t, 0.1, 1) }));
});

// 15  king topples king
const chess = scene((g, t, c) => {
  const win = c.at(27.18), q = Math.max(0, t - win), fall = clamp(q / 0.35);
  bg(g, P.blue, '#184bc0', c.T, { y: 1000 });
  for (let j = 0; j < 7; j++) for (let i = -6; i < 7; i++) { const y0 = 1300 + 700 * (j / 7) ** 1.3, y1 = 1300 + 700 * ((j + 1) / 7) ** 1.3, f = (y, n) => 540 + n * (110 + (y - 1300) * 0.22); g.fillStyle = (i + j) % 2 ? P.ink : P.paper; g.beginPath(); g.moveTo(f(y0, i), y0); g.lineTo(f(y0, i + 1), y0); g.lineTo(f(y1, i + 1), y1 + 1); g.lineTo(f(y1, i), y1 + 1); g.fill(); }
  const king = (x, y, f, r, face, s, dir) => cut(() => put(x, y, () => { poly([[-150, 0], [150, 0], [120, -70], [70, -110], [54, -330], [-54, -330], [-70, -110], [-120, -70]], f); box(-86, -360, 172, 40, f, 12); put(0, -430, () => tv(face, { shell: f === P.white ? P.white : P.grey }), { s: 5.2 }); put(0, -570, () => crown(0.7)); }, { r, s }));
  const cl = Math.floor(t * 4.06) % 2 ? 1 : 0, push = t < win ? 34 * Math.sin(t * 25.5) : 0;
  king(770 + 120 * fall, 1560, P.ink, 1.45 * inn(fall), fall ? 'dead' : 'angry', 1);
  king(310 + push + 160 * cue(t, win - 0.1, 0.15), 1560, P.white, 0.12 * (t < win ? Math.sin(t * 25.5) : 1 - fall), fall > 0.6 ? 'cool' : 'angry', 1);
  if (t < win && Math.sin(t * 25.5) > 0.6) pow(545, 1130, 0.12, '', { r: 105, seed: Math.floor(t * 4) });
  pow(860, 1240, t - win, 'MATT!', { r: 260, dur: 0.8 });
});

// 16  scooter for two
const scooter = scene((g, t, c) => {
  const in2 = c.at(28.6), k = cue(t, in2, 0.25, back);
  bg(g, P.pink, '#ff7aa2', c.T, { rays: 14, y: 1000 }); cut(() => ball(780, 900, 190, P.yellow)); houses(1290, P.red, 7, P.white, (t * 420) % 600);
  floor(1290, P.ink, 28, 6);
  for (let i = 0; i < 7; i++) { const x = ((i * 220 - t * 1300) % 1540 + 1540) % 1540 - 200; box(x, 1520, 120, 22, P.white, 0, 0); }
  const b = 7 * hop(t, 6);
  put(510, 1440 - b, () => {
    if (t > in2) cut(() => guy({ x: -215, y: 10 - 500 * (1 - k), h: 520, side: true, top: P.yellow, legs: P.white, shell: P.pink, bow: true, face: 'heart', pose: { sit: 36, lL: [70, 10], lR: [76, 14], aL: [80, 88], aR: [84, 92], lean: 4 } }));
    cut(() => guy({ x: 30, y: 20, h: 540, side: true, face: t > in2 ? 'happy' : 'cool', pose: { sit: 38, lL: [66, 2], lR: [72, 6], aL: [70, 84], aR: [72, 86], lean: 6 } }));
    cut(() => { ball(-230, 30, 74, P.ink); ball(-230, 30, 30, P.white, 5); ball(250, 30, 74, P.ink); ball(250, 30, 30, P.white, 5); shape((q) => { q.moveTo(-310, 0); q.bezierCurveTo(-330, -150, -120, -170, -60, -120); q.lineTo(20, 10); q.lineTo(140, 10); q.lineTo(180, -220); q.lineTo(230, -220); q.lineTo(250, -40); q.lineTo(180, 60); q.lineTo(-110, 60); q.bezierCurveTo(-130, -20, -260, -40, -310, 0); q.closePath(); }, P.mint); box(-250, -160, 250, 36, P.brown, 16); limb([[200, -220], [160, -270]], 16, P.grey); ball(238, -190, 28, P.yellow); });
  }, { r: -0.02 * b });
  const r = rng(12); if (t > in2) for (let i = 0; i < 8; i++) { const q = ((t - in2) * 1.1 + i / 8) % 1; cut(() => put(400 - 460 * q + 60 * r(), 860 - 260 * q * r(), () => shape((z) => { z.moveTo(0, 34); z.bezierCurveTo(-56, -10, -26, -50, 0, -20); z.bezierCurveTo(26, -50, 56, -10, 0, 34); }, P.red, 6), { s: 0.5 + q, a: 1 - q })); }
});

// 17  grey page is ripped open, colour behind it
const fresh = scene((g, t, c) => {
  const n = c.at(30.46), k = cue(t, n, 0.45, smooth);
  bg(g, P.mint, '#3fd3a8', c.T, { y: 1000, spin: 0.4 }); cut(() => { const a = c.T; poly(Array.from({ length: 28 }, (_, i) => { const m = (i / 28) * 6.283 + a * 0.4, d = i % 2 ? 250 : 320; return [540 + Math.cos(m) * d, 900 + Math.sin(m) * d]; }), P.yellow); });
  floor(1340, P.pink, 30);
  for (const [x, f] of [[130, P.red], [960, P.blue], [250, P.yellow], [860, P.white]]) cut(() => { limb([[x, 1560], [x, 1420]], 12, '#2c7a3f'); for (let i = 0; i < 6; i++) ball(x + 34 * Math.cos(i * 1.05), 1400 + 34 * Math.sin(i * 1.05), 24, f, 5); ball(x, 1400, 20, P.ink, 0); });
  cut(() => guy({ x: 540, y: 1480, h: 700, face: 'happy', pose: { aL: [-130 + wob(t, 14, 2), -160], aR: [130 - wob(t, 14, 2), 160], lift: 14 * hop(t, 2) } }));
  if (k < 1) {
    const r = rng(9), z = Array.from({ length: 22 }, (_, i) => 540 + (r() - 0.5) * 130);
    for (const d of [-1, 1]) put(d * 900 * k, 260 * k, () => {
      const e = z.map((x, i) => [x, i * 96 - 30]);
      if (k > 0) poly([...e.map(([x, y]) => [x - d * 26, y]), [d < 0 ? -120 : 1200, 2100], [d < 0 ? -120 : 1200, -60]], P.white, 0);
      poly([...e, [d < 0 ? -120 : 1200, 2100], [d < 0 ? -120 : 1200, -60]], '#a5a29a', 0);
      g.save(); g.beginPath(); e.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.lineTo(d < 0 ? -120 : 1200, 2100); g.lineTo(d < 0 ? -120 : 1200, -60); g.clip();
      g.filter = 'grayscale(1)'; for (let i = 0; i < 40; i++) line([[-60, i * 52], [1140, i * 52]], 3, '#8f8c84');
      guy({ x: 540, y: 1480, h: 700, top: '#77756e', legs: '#4c4b47', shell: '#bdbab0', glow: '#ddd', face: 'sleep', pose: { head: 12, lean: 4 } });
      box(330, 1230, 420, 60, '#77756e'); box(400, 1290, 280, 200, '#8f8c84'); txt('MONTAG', 540, 1392, 90, '#4c4b47');
      g.restore();
    }, { r: d * 0.35 * k });
  }
});

// 18  spraying over the rules
const rules = scene((g, t, c) => {
  bg(g, P.paper, '#eadfc6', c.T, { rays: 0 });
  for (let j = 0; j < 20; j++) for (let i = -1; i < 8; i++) box(i * 156 + (j % 2) * 78, 520 + j * 62, 150, 56, j * i % 3 ? '#e2b28e' : '#d9a37b', 3, 3, '#b98360');
  floor(1500, P.grey, 33);
  cut(() => { box(280, 700, 640, 520, P.white, 16); txt('REGELN', 600, 790, 130, P.ink); for (let i = 0; i < 4; i++) { box(330, 880 + i * 76, 46, 46, P.white, 4, 6); box(400, 894 + i * 76, 460 - (i % 2) * 90, 18, P.grey, 4, 0); } });
  const S = [[300, 1190], [900, 730], [860, 1210], [310, 740], [560, 1230], [940, 980]], k = clamp(t / 0.95) * (S.length - 1), n = Math.floor(k), pts = S.slice(0, n + 1);
  if (n < S.length - 1) pts.push([lerp(S[n][0], S[n + 1][0], k - n), lerp(S[n][1], S[n + 1][1], k - n)]);
  line(pts, 74, P.red); line(pts, 40, '#ff6a5a');
  const e = pts[pts.length - 1], r = rng(5); for (const [x, y] of S.slice(0, n + 1)) line([[x, y], [x, y + 40 + 160 * clamp(t * 1.2 - 0.3) * r()]], 15, P.red);
  for (let i = 0; i < 16; i++) flat((q) => q.arc(e[0] + (r() - 0.5) * 170, e[1] + (r() - 0.5) * 170, 4 + r() * 9, 0, 7), P.red);
  cut(() => guy({ x: 180, y: 1620, h: 760, side: true, face: 'angry', top: P.ink, legs: P.blue, pose: { lean: 8, aL: [-20, 10], aR: [96 + (900 - e[1]) * 0.09, 100 + (900 - e[1]) * 0.12], lL: [-12, -18], lR: [14, 4] }, hold: () => { box(-5, -19, 10, 18, P.yellow, 2, 5); box(-3, -23, 6, 4, P.white, 1, 4); } }));
});

// 19  chilling on a cloud
const chill = scene((g, t, c) => {
  bg(g, '#ff9a5a', '#ffab70', c.T, { y: 860, rays: 18, dots: P.red }); cut(() => ball(540, 860, 270, P.yellow));
  const y = 1330 + wob(t, 22, 0.6);
  for (const [x, v, s] of [[100, 640, 0.8], [950, 1120, 0.9], [240, 1690, 1]]) cut(() => put(x + t * 40, v, () => { oval(0, 0, 150, 54, P.white, 5); oval(60, -40, 80, 58, P.white, 5); }, { s }));
  cut(() => { oval(540, y + 130, 380, 90, P.white); for (const [x, v, r] of [[250, 90, 90], [400, 60, 110], [680, 60, 116], [830, 90, 88]]) ball(x, y + v, r, P.white); });
  cut(() => { oval(540, y + 6, 300, 82, P.red); for (let i = 0; i < 5; i++) poly([[300 + i * 110, y - 66 + Math.abs(i - 2) * 14], [350 + i * 110, y - 70 + Math.abs(i - 2) * 14], [340 + i * 110, y + 76 - Math.abs(i - 2) * 10], [290 + i * 110, y + 80 - Math.abs(i - 2) * 10]], P.white, 0); oval(540, y - 22, 170, 34, P.ink); });
  cut(() => guy({ x: 540, y: y + 22, h: 600, side: true, top: P.yellow, legs: P.blue, face: 'cool', pose: { sit: 10, lean: -34, head: 26, lL: [72, 60], lR: [84, 72], aL: [-130, -230], aR: [58, 126] }, hold: () => { poly([[-9, -15], [9, -15], [1.5, -3], [1.5, 5], [6, 7], [-6, 7], [-1.5, 5], [-1.5, -3]], P.mint, 5); ball(8, -15, 4, P.orange, 4); } }));
});

export default {
  title: 'Papier', look: 'print',
  shots: [[0, world], [0.98, grill], [1.93, plough], [3.82, summit], [5.86, haters], [7.7, levels], [9.68, trolley], [11.3, family], [13.12, fight], [15.54, mountain], [17.62, cage], [19.62, blah], [21.62, best], [24.1, puppet], [26.06, chess], [27.42, scooter], [29.42, fresh], [31.68, rules], [32.98, chill]],
  // single key words only, the song text itself stays in the sound
  words: [[0.62, 'WELT', 0.98], [1.16, 'KOHLE', 1.93], [2.0, 'ACKERN', 3.82], [5.08, 'SPITZE', 5.86], [6.44, 'HATER', 7.7], [9.3, 'STUFE', 9.68], [10.9, 'BREMSE?', 11.3], [11.96, 'FAMILIE', 13.12], [14.86, 'KÄMPFEN', 15.54], [16.94, 'BERGE', 17.62], [18.86, 'FREIHEIT', 19.62], [20.4, 'BLA BLA', 21.62], [23.24, 'BESTEN', 24.1], [24.72, 'NEID', 25.2], [25.2, 'HASS', 26.06], [27.18, 'MACHT', 27.42], [28.74, 'ZU ZWEIT', 29.42], [30.46, 'NEU', 31.68], [33.3, 'CHILLEN', 35.5]],
};
