// Demo song. Every line lists its shots: [word index the shot starts on, drawing, cut].
import {
  W, H, HZ, C, clamp, lerp, out, inn, smooth, back, lin, cue, mix, rng, at, poly, rect, circle, haze, type,
  sky, city, ground, dust, rain, rays, burst, shock, streaks, flash, hud, person, run, walk, bust, wolf, crown,
} from '../../engine/lib.js';

const shake = (t, at0, amp = 22, dur = 0.3) => (t < at0 || t > at0 + dur ? 0 : amp * Math.sin((t - at0) * 90) * (1 - (t - at0) / dur));

// ------------------------------------------------ 1  Block / Fahrstuhl
function block(g, t, c) {
  const hit = c.w(3), k = cue(t, hit - 0.12, 0.14, inn), j = shake(t, hit);
  sky(g, C.red, c.T, { ring: false });
  haze(g, W / 2, 760, 620, C.red, 0.35 + 0.3 * c.bass);
  city(g, { seed: 4, h: 0.6, a: 0.8 });
  ground(g, C.red, c.T);
  const r = rng(12);
  for (const [cx, w, w2, top, fl, land] of [[215, 150, 185, 700, 12, c.w(0)], [865, 150, 185, 660, 12, c.w(1)], [540, 210, 262, 545, 15, hit]]) {
    g.save();
    g.translate(j, lerp(-1100, 0, cue(t, land - 0.12, 0.14, inn)) + Math.abs(j) * 0.5);
    poly(g, [[cx - w, top], [cx + w, top], [cx + w2, HZ], [cx - w2, HZ]], { fill: '#0b0b10', stroke: C.red, lw: 7 });
    const n = w > 200 ? 7 : 5;
    for (let y = 0; y < fl; y++) for (let x = 0; x < n; x++) {
      const v = (y + 0.5) / (fl + 0.3), ww = lerp(w, w2, v), px = cx + ((x + 0.5) / n - 0.5) * 2 * ww * 0.9, py = lerp(top + 14, HZ, v);
      const on = r() > 0.55, when = hit + 0.05 + r() * 0.5, lit = on && t > (land < hit ? land : when);
      g.globalAlpha = lit ? 0.65 + 0.35 * Math.sin(c.T * 9 + x * y) ** 2 : 1;
      rect(g, px - ww / n * 0.55, py - 17, ww / n * 1.1, 30, { fill: lit ? C.gold : '#16161d' });
      g.globalAlpha = 1;
    }
    poly(g, [[cx, top], [cx, top - 70]], { stroke: C.red, lw: 5, close: false });
    if (Math.sin(c.T * 8) > 0) haze(g, cx, top - 72, 46, C.red, 1);
    g.restore();
    if (land < hit) { shock(g, cx, HZ, t - land, C.red, { r: 420 }); burst(g, cx, HZ, t - land, { n: 18, colors: ['#3a3a46', C.red], v: 900, seed: cx }); }
  }
  if (k >= 1) { shock(g, W / 2, HZ, t - hit, C.red, { r: 900 }); burst(g, W / 2, HZ, t - hit, { n: 46, colors: ['#3a3a46', C.red, C.gold], v: 1500, seed: 3 }); flash(g, t - hit, 0.35); }
  person(g, { x: 540, h: 360, color: C.gold, y: HZ + 150, back: true, pose: { aL: [-13, 6], aR: [13, -6], lL: [-7, -3], lR: [7, 3] } });
  dust(g, c.T, C.red);
}
function lift(g, t, c) {
  const nie = c.w(7), geht = c.w(8);
  sky(g, C.gold, c.T, { ring: false, power: 0.25 });
  for (let i = 0; i < 9; i++) rect(g, -60 + i * 134, 560, 132, HZ - 560, { fill: '#0b0b0f', stroke: '#17171e', lw: 3 });
  ground(g, C.gold, c.T);
  const f = Math.sin(c.T * 31) * Math.sin(c.T * 13) > 0.25 ? 0.35 : 1;
  haze(g, W / 2, 640, 520, C.gold, 0.35 * f);
  const gap = 34 * Math.abs(Math.sin(Math.min(t, nie) * 7)) * (t < nie ? 1 : 0), j = shake(t, nie, 14);
  rect(g, 290, 690, 500, HZ - 690, { fill: '#030304', stroke: C.gold, lw: 9 });
  haze(g, W / 2, 1000, 260, C.red, gap / 40);
  for (const q of [-1, 1]) {
    const x = q < 0 ? 300 - gap + j : 542 + gap + j;
    rect(g, x, 700, 238, HZ - 702, { fill: '#15151b', stroke: '#6b5a14', lw: 4 });
    for (let i = 1; i < 4; i++) poly(g, [[x + i * 60, 720], [x + i * 60, HZ - 20]], { stroke: '#1f1f28', lw: 4, close: false });
  }
  g.beginPath(); g.roundRect(440, 588, 200, 82, 12); g.fillStyle = '#050505'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 4; g.stroke();
  if (f === 1) type(g, t < nie ? '−1' : 'E', 540, 632, 58, C.red);
  const s = cue(t, nie, 0.16, back);
  person(g, { x: 540, y: HZ + 40, h: 520, color: C.red, back: true, pose: { aL: [-12, 8], aR: [12, -8], head: 5 * Math.sin(t * 4) } });
  at(g, 540, 930, () => {
    g.fillStyle = C.gold; g.fillRect(-340, -78, 680, 156);
    g.save(); g.beginPath(); g.rect(-340, -78, 680, 156); g.clip();
    for (let i = -8; i < 16; i++) for (const y of [-78, 54]) poly(g, [[i * 56, y + 24], [i * 56 + 28, y + 24], [i * 56 + 52, y], [i * 56 + 24, y]], { fill: '#0a0a0a' });
    g.restore();
    type(g, 'AUSSER BETRIEB', 0, 2, 84, '#0a0a0a', { sp: 2 });
  }, { s: lerp(2.6, 1, s), a: s, r: -0.09 });
  flash(g, t - nie, 0.4); shock(g, 540, 930, t - nie, C.gold);
  burst(g, 540, 700, t - geht, { n: 30, colors: [C.gold, C.white], v: 900, seed: 8 });
  hud(g, t - 0.12, 'STOCKWERK', t < geht ? '−1' : 'KEINS', C.red);
  dust(g, c.T);
}

// ------------------------------------------------ 2  Mama
function mama(g, t, c) {
  const cry = c.w(2), k = cue(t, cry - 0.05, 0.9, smooth);
  sky(g, C.ice, c.T, { ring: false, power: 0.4 });
  rect(g, 560, 620, 380, 420, { fill: '#0a1020', stroke: C.ice, lw: 7 });
  g.save(); g.beginPath(); g.rect(562, 622, 376, 416); g.clip();
  circle(g, 800, 745, 62, { fill: '#e8edff' }); rain(g, c.T, '#9db8ff', 80, 0.7);
  g.restore();
  poly(g, [[750, 620], [750, 1040]], { stroke: C.ice, lw: 6, close: false }); poly(g, [[560, 830], [940, 830]], { stroke: C.ice, lw: 6, close: false });
  ground(g, C.ice, c.T);
  // table, bills and a candle
  poly(g, [[470, 1130], [1010, 1130]], { stroke: C.ice, lw: 14, close: false });
  for (const x of [510, 970]) poly(g, [[x, 1135], [x, HZ]], { stroke: C.ice, lw: 8, close: false });
  for (const [x, r, s] of [[640, -0.12, 'MAHNUNG'], [800, 0.1, 'MIETE']]) at(g, x, 1088, () => { rect(g, -62, -42, 124, 76, { fill: '#e9e6da' }); type(g, s, 0, -16, 26, '#b01525'); for (const y of [6, 20]) rect(g, -46, y, 92, 4, { fill: '#8d8a80' }); }, { r });
  const fl = 1 + 0.15 * Math.sin(c.T * 22);
  rect(g, 908, 1052, 30, 74, { fill: '#efe6cf' }); haze(g, 923, 1026, 170, C.gold, 0.8 * fl);
  poly(g, [[923, 1000 - 8 * fl], [935, 1034], [923, 1048], [911, 1034]], { fill: C.gold });
  const m = person(g, { x: 330, h: 620, color: C.gold, look: 'bun', side: true, eyes: null, pose: { lean: 24 * k + 3 * Math.sin(t * 9) * k, head: 28 * k, aL: [40, 118], aR: [62 * k + 10, 150 * k + 14], lL: [2, -2], lR: [-6, -8] } });
  const r = rng(6);
  for (let i = 0; i < 26; i++) {
    const age = t - cry - i * 0.055;
    if (age < 0) continue;
    const q = (age * 1.3) % 1, x = m.head[0] + 45 + r() * 60 + 40 * q, y = m.head[1] + 10 + 560 * q * q;
    at(g, x, y, () => { g.beginPath(); g.moveTo(0, -20); g.bezierCurveTo(16, 4, 12, 18, 0, 18); g.bezierCurveTo(-12, 18, -16, 4, 0, -20); g.fillStyle = '#79aaff'; g.fill(); });
  }
  water(g, HZ + 40 - 230 * k, c.T);
  hud(g, t - 0.25, 'TRÄNEN', `${Math.round(97 * k)} %`, C.ice, { bar: 0.97 * k });
}
function water(g, y, T, a = 0.8) {
  g.save();
  const f = g.createLinearGradient(0, y, 0, y + 620);
  f.addColorStop(0, '#2c6cf0'); f.addColorStop(1, '#030a1e');
  g.beginPath(); g.moveTo(-200, H + 200);
  for (let x = -200; x <= W + 200; x += 30) g.lineTo(x, y + 13 * Math.sin(x / 90 + T * 5) + 7 * Math.sin(x / 41 - T * 7));
  g.lineTo(W + 200, H + 200); g.closePath();
  g.globalAlpha = a; g.fillStyle = f; g.fill(); g.globalAlpha = 1; g.strokeStyle = '#bcd5ff'; g.lineWidth = 6; g.stroke();
  g.restore();
}
function stand(g, t, c) {
  const nie = c.w(6), k = cue(t, nie - 0.1, 0.28, back);
  sky(g, C.gold, c.T, { ring: false, power: 0.3 + 0.4 * k });
  rays(g, W / 2, 900, C.gold, c.T, { a: 0.5 * k, n: 16 });
  city(g, { seed: 9, a: 0.6 });
  ground(g, C.gold, c.T);
  const big = lerp(500, 690, k);
  person(g, { x: 540, h: big, color: C.gold, look: 'bun', eyes: null, pose: { lean: 0, head: lerp(24, 0, k), aL: [lerp(-10, -52, k), lerp(0, 38, k)], aR: [lerp(10, 52, k), lerp(0, -38, k)], lL: [-7, -3], lR: [7, 3] } });
  water(g, lerp(HZ - 190, HZ + 210, cue(t, nie - 0.1, 0.4)), c.T, 0.75);
  shock(g, 540, 930, t - nie, C.gold, { r: 900 }); flash(g, t - nie, 0.45, C.gold);
  burst(g, 540, HZ, t - nie, { n: 50, colors: ['#79aaff', C.white, C.ice], v: 1600, seed: 4 });
  hud(g, t - 0.12, 'AUF KNIEN', '0×', C.gold);
  dust(g, c.T, C.gold, 60, { up: 160 });
}

// ------------------------------------------------ 3  Taschen / Gold
function pockets(g, t, c) {
  const k = cue(t, c.w(0) + 0.02, 0.22, back), v = c.w(2);
  sky(g, C.red, c.T); city(g, { seed: 21 }); ground(g, C.red, c.T);
  person(g, { x: 540, h: 720, color: C.red, look: 'cap', pose: { aL: [-34 * k - 6, 14 * k], aR: [34 * k + 6, -14 * k], lL: [-8, -4], lR: [8, 4], head: 10 * Math.sin(t * 5) } });
  for (const q of [-1, 1]) at(g, 540 + q * 92, 965, () => {
    poly(g, [[-24, 0], [24, 0], [34, 96 * k], [12, 122 * k], [-12, 112 * k], [-34, 92 * k]], { fill: '#e9e6da', stroke: C.white, lw: 4 });
    poly(g, [[-16, 30 * k], [14, 38 * k]], { stroke: '#a9a698', lw: 4, close: false });
  }, { r: q * -0.5 * k + 0.05 * Math.sin(t * 12) });
  for (const [i, x] of [[0, 390], [1, 700], [2, 760]]) {
    const q = clamp((t - 0.15 - i * 0.12) / 1.3); if (!q) continue;
    const f = Math.abs(Math.sin(t * 34 + i));
    at(g, x + (i ? 1 : -1) * 170 * q + 40 * Math.sin(t * 9 + i), 1000 - 360 * q, () => { for (const s of [-1, 1]) g.beginPath(), g.ellipse(s * 17 * f, -4, 18 * f + 2, 24, s * 0.5, 0, 7), g.fillStyle = '#cfc9b4', g.fill(); rect(g, -3, -14, 6, 32, { fill: '#7d7867' }); }, { a: 1 - q ** 3 });
  }
  hud(g, t - 0.12, 'KONTOSTAND', t < v ? '3,17 €' : '0,00 €', C.red);
  dust(g, c.T, C.red);
}
function mind(g, t, c) {
  const gold = c.w(7), open = cue(t, c.w(5) + 0.05, 0.3, back), k = cue(t, gold - 0.05, 0.25);
  sky(g, C.gold, c.T, { ring: false, power: 0.35 + 0.5 * k });
  rays(g, 540, 900, C.gold, c.T, { a: 0.2 + 0.55 * k, n: 18, spin: 0.6 });
  ground(g, C.gold, c.T, { grid: false });
  const r = rng(31), hx = 520, hy = 1130;
  for (let i = 0; i < 34; i++) {
    const age = t - gold + 0.2 - i * 0.022; if (age < 0) continue;
    const vx = (r() - 0.5) * 1100, vy = -900 - r() * 900, x = hx + vx * age, y = hy - 240 + vy * age + 1500 * age * age;
    at(g, x, y, () => (i % 3 ? coin(g, 34, c.T * 8 + i) : bar(g)), { r: age * (r() - 0.5) * 9, s: 0.8 + r() * 0.7 });
  }
  // head in profile, the skull flips open
  const cap = (fn) => at(g, hx + 190, hy - 215, () => { g.translate(-hx - 190, -hy + 215); fn(); }, { r: 0.95 * open });
  haze(g, hx, hy - 230, 420, C.gold, open * 0.9);
  const face = [[0, 420], [-150, 420], [-150, 250], [-196, 120], [-216, 0], [-204, -110], [-172, -200], [190, -215], [226, -130], [222, -76], [262, 20], [222, 42], [232, 78], [214, 100], [226, 128], [200, 196], [80, 214], [92, 300], [150, 420]];
  poly(g, face.map(([x, y]) => [hx + x, hy + y]), { fill: C.ink, stroke: C.gold, lw: 9 });
  poly(g, [[118, -58], [184, -76], [178, -46], [136, -38]].map(([x, y]) => [hx + x, hy + y]), { fill: C.white });
  cap(() => { g.beginPath(); g.moveTo(hx - 172, hy - 208); g.bezierCurveTo(hx - 130, hy - 400, hx + 160, hy - 400, hx + 190, hy - 222); g.closePath(); g.fillStyle = C.ink; g.fill(); g.strokeStyle = C.gold; g.lineWidth = 9; g.stroke(); });
  shock(g, hx, hy - 230, t - gold, C.gold, { r: 900 }); flash(g, t - gold, 0.5, C.gold);
  dust(g, c.T, C.gold, 80, { up: 220 });
}
const coin = (g, r, a) => { const w = Math.abs(Math.cos(a)); g.beginPath(); g.ellipse(0, 0, r * w + 5, r, 0, 0, 7); g.fillStyle = '#b8860b'; g.fill(); g.strokeStyle = C.gold; g.lineWidth = 6; g.stroke(); if (w > 0.5) type(g, '€', 0, 2, r * 1.1, '#fff3b0'); };
const bar = (g) => { poly(g, [[-58, 22], [-44, -20], [44, -20], [58, 22]], { fill: '#c9930c', stroke: C.gold, lw: 6 }); type(g, '999,9', 0, 4, 24, '#fff3b0'); };

// ------------------------------------------------ 4  Teufel / Sechsen
function devil(g, t, c, fear = 0) {
  sky(g, C.red, c.T, { ring: false, power: 0.85 });
  rays(g, 540, 850, C.red, c.T, { a: 0.35, n: 12, spin: -0.3 });
  const r = rng(8);
  for (let i = 0; i < 26; i++) {
    const x = -40 + i * 46, h = (130 + r() * 200) * (0.75 + 0.35 * Math.sin(c.T * (7 + r() * 6) + i)) * (1 - 0.75 * fear);
    poly(g, [[x - 36, HZ], [x - 12, HZ - h * 0.55], [x + 6 * Math.sin(c.T * 9 + i), HZ - h], [x + 16, HZ - h * 0.5], [x + 38, HZ]], { fill: i % 3 ? '#c0101f' : '#ff7a18' });
  }
  at(g, 540, 905 + 60 * fear + 6 * Math.sin(t * 5), () => {
    for (const q of [-1, 1]) { // horns behind the hood
      g.beginPath(); g.moveTo(q * 95, -170); g.bezierCurveTo(q * 290, -190, q * 290, -330, q * 215, -420); g.bezierCurveTo(q * 225, -310, q * 160, -270, q * 40, -235); g.closePath();
      g.fillStyle = '#16060a'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 9; g.stroke();
    }
    bust(g, 0, 0, 1, { color: C.red, eye: fear ? C.white : C.gold, glow: 1 - 0.5 * fear });
    g.beginPath(); g.moveTo(-72, 78 + 14 * fear); g.quadraticCurveTo(0, lerp(142, 48, fear), 72, 78 + 14 * fear); g.strokeStyle = C.gold; g.lineWidth = 8; g.stroke();
    if (!fear) for (let i = -2; i <= 2; i++) poly(g, [[i * 24 - 8, 104 - i * i * 5], [i * 24 + 8, 104 - i * i * 5], [i * 24, 124 - i * i * 5]], { fill: C.gold });
  }, { s: lerp(1, 0.86, fear) });
}
function deal(g, t, c) {
  devil(g, t, c);
  poly(g, [[-300, HZ - 40], [W + 300, HZ - 40], [W + 300, H + 200], [-300, H + 200]], { fill: '#0a0406', stroke: C.red, lw: 8 });
  const k = cue(t, c.w(1), 0.3, back);
  for (const [i, s] of ['DEINE', 'SEELE'].entries()) at(g, 540 + (i ? 1 : -1) * 150 * k, 1560, () => {
    g.beginPath(); g.roundRect(-118, -165, 236, 330, 18); g.fillStyle = '#efe9dc'; g.fill(); g.strokeStyle = C.red; g.lineWidth = 7; g.stroke();
    type(g, s, 0, 6, 82, '#c0101f'); type(g, i ? '♠' : '♣', -80, -118, 46, '#111'); type(g, i ? '♠' : '♣', 80, 120, 46, '#111');
  }, { r: (i ? 1 : -1) * 0.13 * k, s: k });
  dust(g, c.T, '#ff7a18', 90, { up: 520 });
}
function dice(g, t, c) {
  const hit = c.w(5), roll = c.w(6), fear = cue(t, hit, 0.25);
  devil(g, t, c, fear);
  poly(g, [[-300, HZ - 40], [W + 300, HZ - 40], [W + 300, H + 200], [-300, H + 200]], { fill: '#0a0805', stroke: C.gold, lw: 8 });
  const j = shake(t, hit, 18);
  for (const q of [-1, 1]) {
    const k = clamp(t / hit), b = Math.abs(Math.sin(k * Math.PI * 2.5)) * (1 - k) * 420;
    die(g, 540 + q * lerp(620, 178, out(k)), 1520 - b + j, 138, t < hit ? 1 + (Math.floor(t * 26 + (q > 0 ? 3 : 0)) % 5) : 6, (1 - k) * 9 * q + q * 0.08, t >= hit);
  }
  if (t >= hit) { flash(g, t - hit, 0.6, C.gold); shock(g, 540, 1520, t - hit, C.gold, { r: 1000 }); burst(g, 540, 1500, t - hit, { n: 60, colors: [C.gold, C.white, '#ff7a18'], v: 1900, seed: 5 }); }
  const k = cue(t, roll, 0.2, back);
  at(g, 540, 1790, () => type(g, 'TEUFEL 0 : 1 ICH', 0, 0, 92, C.gold, { sp: 3 }), { s: lerp(1.7, 1, k), a: k });
  dust(g, c.T, C.gold, 50, { up: 260 });
}
function die(g, x, y, s, n, r, gold) {
  at(g, x, y, () => {
    g.beginPath(); g.roundRect(-s, -s, 2 * s, 2 * s, s * 0.26); g.fillStyle = gold ? '#1b1402' : '#101014'; g.fill(); g.strokeStyle = gold ? C.gold : C.white; g.lineWidth = 11; g.stroke();
    const d = s * 0.5, P = { 1: [[0, 0]], 2: [[-d, -d], [d, d]], 3: [[-d, -d], [0, 0], [d, d]], 4: [[-d, -d], [d, d], [d, -d], [-d, d]], 5: [[-d, -d], [d, d], [d, -d], [-d, d], [0, 0]], 6: [[-d, -d], [-d, 0], [-d, d], [d, -d], [d, 0], [d, d]] };
    for (const [a, b] of P[n]) circle(g, a, b, s * 0.17, { fill: gold ? C.gold : C.white });
  }, { r });
}

// ------------------------------------------------ 5  Wölfe
function moon(g, y, T) { haze(g, 540, y, 760, '#8fb2ff', 0.4); circle(g, 540, y, 330, { fill: '#dfe8ff' }); const r = rng(14); for (let i = 0; i < 13; i++) { const a = r() * 7, d = r() * 260; g.globalAlpha = 0.5; circle(g, 540 + Math.cos(a) * d, y + Math.sin(a) * d, 14 + r() * 44, { fill: '#b9c8ec' }); g.globalAlpha = 1; } }
function trees(g, off, seed = 2) { const r = rng(seed); for (let i = 0; i < 16; i++) { const x = ((((i * 130 + r() * 60 - off) % 2080) + 2080) % 2080) - 500, h = 330 + r() * 320; poly(g, [[x - 9, HZ], [x, HZ - h], [x + 9, HZ]], { fill: '#060609' }); for (let k = 1; k < 5; k++) poly(g, [[x, HZ - h + k * 62 - 60], [x - 28 - k * 15, HZ - h + k * 74], [x + 28 + k * 15, HZ - h + k * 74]], { fill: '#060609' }); } }
function wolves(g, t, c) {
  const n = c.w(3), k = cue(t, n - 0.05, 0.35);
  sky(g, C.ice, c.T, { ring: false, power: 0.35 }); moon(g, 900, c.T); trees(g, 0);
  ground(g, C.red, c.T, { grid: false });
  for (const [x, s, d, e] of [[215, 1.25, 1, 0.1], [865, 1.25, -1, 0.2], [540, 1.75, 1, 0]]) {
    const q = cue(t, e, 0.35, back);
    wolf(g, { x: x + (s > 1.5 ? -30 : 0), y: HZ + 40 * (s - 1), s: s * q, ph: 0.08 + 0.02 * Math.sin(t * 5), color: s > 1.5 ? C.red : mix('#08080b', C.red, 0.75), dir: d, eye: s > 1.5 ? C.gold : C.red });
  }
  const r = rng(40);
  for (let i = 0; i < 9; i++) { const x = 60 + i * 122 + r() * 40, y = HZ + 90 + r() * 330, b = Math.sin(c.T * 3 + i * 2) > -0.85 ? 1 : 0; for (const q of [-1, 1]) { poly(g, [[x + q * 9, y], [x + q * 30, y - 11], [x + q * 25, y + 6]], { fill: C.gold }); } haze(g, x, y, 70, C.gold, 0.55 * k * b); }
  dust(g, c.T, C.ice);
}
function chase(g, t, c) {
  const k = cue(t, c.w(6) - 0.2, 0.75, smooth), v = 1500;
  sky(g, C.ice, c.T, { ring: false, power: 0.4 }); moon(g, 860, c.T); trees(g, t * 700, 2); trees(g, t * 1300, 7);
  ground(g, C.red, c.T, { speed: 5 }); streaks(g, c.T, C.ice, { v: 3200, a: 0.55 });
  for (const [i, x] of [[0, 330], [1, 130], [2, -60]]) wolf(g, { x: x - 330 * k, y: HZ + i * 14, s: 1.05, ph: t * 2.6 + i * 0.27, color: C.red });
  const x = lerp(640, 790, k);
  for (let i = 4; i > 0; i--) person(g, { x: x - i * 46 * k, h: 520, side: true, color: '#7a640e', eyes: null, fill: '#050507', lw: 2, a: 0.22, pose: run(t * 2.7 - i * 0.03) });
  person(g, { x, h: 520, side: true, color: C.gold, pose: run(t * 2.7) });
  hud(g, t - 0.1, 'VORSPRUNG', `${Math.round(lerp(4, 88, k))} m`, C.gold, { bar: lerp(0.05, 1, k) });
}

// ------------------------------------------------ 6  Steine / Stufen
const rock = (g, s, seed, color = C.red, fill = '#15151a') => { const r = rng(seed), p = Array.from({ length: 8 }, (_, i) => { const a = (i / 8) * 6.283, d = s * (0.75 + r() * 0.4); return [Math.cos(a) * d, Math.sin(a) * d]; }); poly(g, p, { fill, stroke: color, lw: 6 }); poly(g, [p[1], [s * 0.1, 0], p[4]], { stroke: mix('#08080b', color, 0.5), lw: 4, close: false }); };
function stones(g, t, c) {
  sky(g, C.red, c.T); city(g, { seed: 33 }); ground(g, C.red, c.T);
  const m = Math.sin(t * 11);
  for (const [x, i] of [[120, 0], [265, 1]]) person(g, { x, h: 480 - i * 40, color: C.red, look: i ? 'cap' : 'hood', side: true, eyes: C.red, pose: { lean: 8 + 8 * m, aR: [lerp(150, 70, (m + 1) / 2 * (i ? 1 : 0.8)), lerp(200, 80, (m + 1) / 2)], aL: [-20, 10], lL: [-16, -22], lR: [18, 8] } });
  person(g, { x: 830, h: 560, color: C.gold, dir: -1, side: true, pose: { lean: -4, aL: [70, 150], aR: [76, 158], lL: [-14, -20], lR: [12, 4] } });
  const r = rng(17);
  for (let i = 0; i < 15; i++) {
    const age = t - i * 0.075; if (age < 0) continue;
    const y0 = 880 + r() * 120, x = 330 + age * (1150 + r() * 400), y = y0 - 380 * age + 700 * age * age, s = 24 + r() * 30;
    if (x < 770) at(g, x, y, () => rock(g, s, i, '#ff8a94'), { r: age * 12 });
    else burst(g, 770, 930 + r() * 130, age - 440 / 1350, { n: 7, colors: [C.gold, '#55555f'], v: 700, seed: i, life: 0.5, s: 0.7 });
  }
  dust(g, c.T, C.red);
}
function stairs(g, t, c) {
  const st = c.w(6), N = 7, sx = (i) => 130 + i * 136, sy = (i) => HZ - 40 - i * 60;
  sky(g, C.gold, c.T, { power: 0.5 }); rays(g, 900, 700, C.gold, c.T, { a: 0.3, n: 14 }); city(g, { seed: 33, a: 0.7 }); ground(g, C.gold, c.T);
  const r = rng(23);
  for (let i = 0; i < N; i++) {
    const k = cue(t, i * (st / N) * 0.95, 0.2, back), land = i * (st / N) * 0.95 + 0.12;
    at(g, sx(i) + (r() - 0.5) * 500 * (1 - k), lerp(400, sy(i), k), () => {
      poly(g, [[-70, -28], [66, -31], [72, 28], [-66, 32]], { fill: '#17171c', stroke: C.gold, lw: 7 });
      poly(g, [[-30, -28], [-8, 4], [-26, 30]], { stroke: '#6b5a14', lw: 4, close: false });
    }, { r: (1 - k) * 5 * (r() - 0.5), a: clamp(k * 2) });
    for (let y = sy(i) + 60; y < HZ && k >= 1; y += 60) poly(g, [[sx(i) - 68, y - 28], [sx(i) + 68, y - 28], [sx(i) + 68, y + 28], [sx(i) - 68, y + 28]], { fill: '#0d0d11', stroke: '#3d340f', lw: 4 });
    burst(g, sx(i), sy(i) + 30, t - land, { n: 8, colors: [C.gold, '#55555f'], v: 500, seed: i + 60, life: 0.45, s: 0.6 });
  }
  const f = clamp((t - 0.12) / (c.dur - 0.2)) * (N - 1), i = Math.floor(f), q = smooth(f - i);
  person(g, { x: lerp(sx(i), sx(Math.min(N - 1, i + 1)), q), y: lerp(sy(i), sy(Math.min(N - 1, i + 1)), q) - 32 - 26 * Math.sin(q * Math.PI), h: 350, side: true, color: C.gold, pose: { ...walk(f / 2), lean: 10 } });
  hud(g, t - 0.1, 'LEVEL', `${i + 1}`, C.gold, { bar: (f + 1) / N });
  dust(g, c.T, C.gold, 60, { up: 200 });
}

// ------------------------------------------------ 7  Krone / Thron
function ash(g, t, c) {
  const k = cue(t, 0, c.w(2) + 0.25, smooth), r = rng(51);
  sky(g, C.red, c.T, { ring: false, power: 0.45 }); city(g, { seed: 40, a: 0.5, light: '#ff7a18' }); ground(g, C.red, c.T);
  haze(g, 540, 900, 460, '#ff7a18', 0.5 * k);
  const P = [[-110, 50], [-135, -62], [-66, -8], [0, -100], [66, -8], [135, -62], [110, 50]];
  for (let i = 0; i < 420; i++) {
    const e = r() * 7, a = Math.floor(e), A = P[a], B = P[(a + 1) % 7], f = e - a, s = 2.7;
    const X = 540 + lerp(A[0], B[0], f) * s + (r() - 0.5) * 26, Y = 930 + lerp(A[1], B[1], f) * s + (r() - 0.5) * 26;
    const q = smooth(clamp(k * 1.7 - r() * 0.7)), sx = r() * W, sy = 520 + r() * 1000 + t * 90;
    g.globalAlpha = 0.5 + 0.5 * r();
    g.fillStyle = ['#8a8a94', '#ff7a18', C.gold, '#d8d8e0'][i % 4];
    const z = 5 + r() * 9;
    g.fillRect(lerp(sx, X, q) + 6 * Math.sin(c.T * 3 + i) * (1.2 - q), lerp(sy, Y, q), z, z);
  }
  g.globalAlpha = 1;
  crown(g, 540, 930, 2.7, { a: cue(t, c.w(2) + 0.1, 0.3), fill: '#140c04' });
  person(g, { x: 540, y: HZ + 330, h: 560, color: C.red, back: true, pose: { aL: [-150, -168], aR: [150, 168], head: 0 } });
  dust(g, c.T, '#ff7a18', 90, { up: 300 });
}
function throne(g, t, c) {
  const hit = c.w(4), steel = c.w(7), k = cue(t, hit - 0.1, 0.12, inn), j = shake(t, hit, 24);
  sky(g, C.red, c.T, { ring: false, power: 0.5 }); rays(g, 540, 900, C.red, c.T, { a: 0.35, n: 14 });
  ground(g, C.red, c.T);
  const s = cue(t, steel, 0.35, lin), edge = '#c9d6ee';
  g.save(); g.translate(j, lerp(-900, 0, k));
  for (let i = 0; i < 11; i++) { // blades
    const a = (i - 5) * 0.155, L = 640 - Math.abs(i - 5) * 42;
    at(g, 540, 1130, () => { poly(g, [[-19, 0], [-19, -L + 60], [0, -L], [19, -L + 60], [19, 0]], { fill: '#12151c', stroke: mix('#5b6a86', '#ffffff', 0.4 * s), lw: 5 }); poly(g, [[0, 0], [0, -L + 20]], { stroke: '#39435a', lw: 3, close: false }); }, { r: a });
  }
  poly(g, [[330, 760], [750, 760], [770, 1190], [310, 1190]], { fill: '#0f1219', stroke: edge, lw: 7 });
  poly(g, [[270, 1080], [810, 1080], [830, HZ], [250, HZ]], { fill: '#141822', stroke: edge, lw: 8 });
  for (const q of [-1, 1]) { rect(g, q < 0 ? 236 : 744, 985, 100, 110, { fill: '#1a1f2b', stroke: edge, lw: 7 }); }
  for (let i = 0; i < 6; i++) circle(g, 300 + i * 96, 1290, 9, { fill: '#7c8aa8' });
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = 0.75 * Math.sin(s * Math.PI); poly(g, [[-100 + 1300 * s, 500], [60 + 1300 * s, 500], [-240 + 1300 * s, HZ], [-400 + 1300 * s, HZ]], { fill: '#b9ccf5' }); g.restore();
  const m = person(g, { x: 540, y: HZ + 6, h: 720, color: C.gold, eyes: C.red, pose: { lL: [-62, -4], lR: [62, 4], sit: 34, aL: [-42, -78], aR: [42, 78], head: 0 } });
  crown(g, m.head[0], m.head[1] - 104, 0.62);
  g.restore();
  if (k >= 1) { flash(g, t - hit, 0.45); shock(g, 540, HZ, t - hit, C.white, { r: 950 }); burst(g, 540, HZ, t - hit, { n: 56, colors: ['#8ea0c4', C.white, C.red], v: 1700, seed: 12 }); }
  burst(g, 700, 800, t - steel, { n: 40, colors: [C.white, C.gold], v: 1300, seed: 15, s: 0.5 });
  hud(g, t - hit - 0.15, 'MATERIAL', 'STAHL', '#c9d6ee');
  dust(g, c.T, C.red);
}

// ------------------------------------------------ 8  Chance / Wahl
function chance(g, t, c) {
  const hit = c.w(3), shut = hit + 0.22, k = cue(t, shut - 0.1, 0.12, inn);
  sky(g, C.gold, c.T, { ring: false, power: 0.4 * (1 - k) + 0.08 }); ground(g, C.gold, c.T);
  haze(g, 540, 960, 700, C.gold, 0.8 * (1 - k));
  poly(g, [[320, HZ], [760, HZ], [1100, H + 100], [-20, H + 100]], { fill: `rgba(255,207,26,${0.32 * (1 - k)})` });
  rect(g, 320, 740, 440, HZ - 740, { fill: mix('#08080b', '#fff0a8', 1 - k), stroke: C.gold, lw: 10 });
  const w = 440 * k + 26 * (1 - k);
  poly(g, [[320, 740], [320 + w, lerp(700, 740, k)], [320 + w, lerp(HZ + 60, HZ, k)], [320, HZ]], { fill: '#17130a', stroke: C.gold, lw: 7 });
  if (k > 0.9) { circle(g, 710, 1010, 17, { fill: C.gold }); }
  at(g, 540, 668, () => { rect(g, -170, -46, 340, 92, { fill: '#050505', stroke: k > 0.9 ? C.red : C.gold, lw: 6 }); type(g, k > 0.9 ? 'ZU SPÄT' : 'CHANCE', 0, 4, 62, k > 0.9 ? C.red : C.gold, { sp: 3 }); });
  for (const [i, x] of [130, 300, 790, 950].entries()) person(g, { x, y: HZ + 150 + (i % 2) * 40, h: 470, color: k > 0.9 ? C.red : '#8f7a1a', look: ['cap', 'hood', 'none', 'cap'][i], back: true, eyes: null, pose: k > 0.9 ? { aL: [-140, -190], aR: [140, 190], head: 0 } : { aL: [-20, 30], aR: [20, -30], head: 6 * Math.sin(t * 6 + i) } });
  if (k >= 1) { flash(g, t - shut, 0.4); shock(g, 540, 1000, t - shut, C.red, { r: 900 }); burst(g, 540, 1000, t - shut, { n: 40, colors: [C.gold, C.white], v: 1500, seed: 19 }); }
  dust(g, c.T, C.gold);
}
function face(g, t, c, final = 0) {
  const nie = final ? -1 : c.w(6), wahl = final ? -1 : c.w(8), k = final ? 1 : cue(t, nie - 0.02, 0.2, back), e = final ? 1 : cue(t, wahl, 0.2);
  sky(g, C.red, c.T, { ring: false, power: 0.5 + 0.4 * e });
  rays(g, 540, 1000, C.red, c.T, { a: 0.3 + 0.4 * e, n: 18, spin: 0.5 });
  const n = 26;
  g.save(); g.translate(540, 985);
  for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + c.T * 0.25, L = (380 + (i % 2) * 110 + 70 * c.bass) * k; poly(g, [[Math.cos(a - 0.09) * 230, Math.sin(a - 0.09) * 230], [Math.cos(a) * L, Math.sin(a) * L], [Math.cos(a + 0.09) * 230, Math.sin(a + 0.09) * 230]], { fill: i % 2 ? C.gold : '#ff7a18' }); }
  g.restore();
  bust(g, 540 + (final ? 0 : shake(t, wahl, 20)), 1040, lerp(1, 1.16, e) + 0.03 * c.bass, { color: C.red, eye: e > 0.5 ? C.gold : C.red, glow: 0.6 + 0.4 * e + 0.4 * c.bass });
  if (!final) { flash(g, t - wahl, 0.5, C.red); shock(g, 540, 1000, t - wahl, C.gold, { r: 1100 }); burst(g, 540, 1000, t - wahl, { n: 60, colors: [C.red, C.gold, C.white], v: 1900, seed: 28 }); }
  dust(g, c.T, C.gold, 90, { up: 420 });
}
function outro(g, t, c) {
  face(g, t, c, 1);
  crown(g, 540, lerp(420, 745, cue(t, 0.05, 0.3, inn)), 1.5);
  const hit = 0.35;
  flash(g, t - hit, 0.6); shock(g, 540, 800, t - hit, C.gold, { r: 1100 }); burst(g, 540, 780, t - hit, { n: 70, colors: [C.gold, C.white, C.red], v: 2000, seed: 33 });
}

export default {
  title: 'Stahl',
  lines: [
    { text: 'Kam aus dem / r:Block, | wo der Fahrstuhl / r:nie r:geht', shots: [[0, block], [4, lift]] },
    { text: 'Mama hat / b:geweint, | doch sie hat / g:nie g:gefleht', shots: [[0, mama], [3, stand, 'zoom']] },
    { text: 'Taschen voller / r:Nichts, | doch mein Kopf / voller g:Gold', shots: [[0, pockets], [3, mind, 'zoom']] },
    { text: 'r:Teufel wollte / spielen, | ich hab’ / g:Sechsen gerollt', shots: [[0, deal], [3, dice]] },
    { text: 'r:Wölfe in / der Nacht, | doch sie halten / g:nicht g:Schritt', shots: [[0, wolves], [4, chase]] },
    { text: 'Werfen sie / mit r:Steinen, | bau’ ich / g:Stufen damit', shots: [[0, stones], [4, stairs]] },
    { text: 'g:Krone / aus Asche, | mein r:Thron / ist aus b:Stahl', shots: [[0, ash], [3, throne, 'zoom']] },
    { text: 'Ihr hattet / ’ne g:Chance, | ich hatt’ r:nie / eine r:Wahl', shots: [[0, chance], [4, face, 'zoom']] },
  ],
  outro,
};

export { devil, water, rock, moon };
