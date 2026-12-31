// Stairs, prison door, velcro, a hiding place and a gold chain; everything moves with the kick. The words are in text.js, which is not in the repo.
import { W, H, clamp, lerp, out, back, smooth, at, circle, rng } from '../../engine/lib.js';
import { S, ramp, gold, steel, slab, word, row, glow, tube, studio, cone, rough, sheen, eagle } from '../../engine/studio.js';
import { screw, sprite, chain, hang, plaque, spark, woofer, sack, spine, beads, note, velcro, patch, digit, crack, brush } from '../../engine/objects.js';
import words from './text.js';

const G = '#35e06a', GOLD = '#ffc64a';
const PINK = '#ff3f9e', SUN = '#ffe14a', RISE = ['#ff3f7f', '#ff8a1f', '#12cfe0', '#1fd17a', '#1fb4ff', '#7a4dff'];
/** Coloured backdrop, brightest behind the object, with a floor in the same colour. */
function stage(g, [edge, mid], { floor = 1640, y = 800, r = 1050 } = {}) {
  g.fillStyle = edge; g.fillRect(-300, -300, W + 600, H + 600); const f = g.createRadialGradient(W / 2, y, 40, W / 2, y, r); f.addColorStop(0, mid); f.addColorStop(0.35, `${mid}cc`); f.addColorStop(1, `${mid}00`); g.fillStyle = f; g.fillRect(-300, -300, W + 600, H + 600);
  if (floor < H) { g.fillStyle = ramp(g, 0, floor, 0, H, [`${mid}66`, edge]); g.fillRect(-300, floor, W + 600, H); g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(-300, floor, W + 600, H); g.fillStyle = 'rgba(255,255,255,.3)'; g.fillRect(-300, floor, W + 600, 3); }
}
const land = (t, a, d = 0.13) => { const k = clamp((t - a + d) / d); return { on: t > a - d, up: 1 - k * k, hit: Math.exp(-Math.max(0, t - a) * 9) * (t >= a) }; };
const panel = (g, x, y, w, h, r = 22) => { slab(g, x, y, w, h, r, { fill: ramp(g, 0, y, 0, y + h, ['#1a1b20', '#08080a']), edge: '#474a54' }); circle(g, x + w - 26, y + 26, 5, { fill: G }); };
const say = (g, c, t, ids, x, y, size, o) => row(g, ids.map((i) => [c.s(i), t - c.w(i)]), x, y, size, o);

// speaker with the chain lying on it, drums only
function sub(g, t, c) {
  const { k, s, h, n, hn } = c.d, col = '#ffffff', hue = RISE[n % 6];
  stage(g, ['#0d0a1c', hue], { floor: 3000, y: 860, r: 1250 }); g.fillStyle = `rgba(6,5,16,${0.3 - 0.3 * k})`; g.fillRect(-100, -100, W + 200, H + 200); rough(g, -100, -100, W + 200, H + 200, 0.6);
  for (const q of [-1, 1]) { tube(g, 540 + q * 330, 178, 250, 0.25 + 0.75 * s, '#eef3ff', 14); slab(g, 540 + q * 250 - 170, 1548, 340, 74, 37, { fill: '#050506', edge: '#33363e', lit: 0 }); }
  glow(g, 540, 860, 620, 620, col, 0.34 * k); woofer(g, 540, 860, 470, k, col, 0.16 + 0.84 * k);
  const r = rng(12), a0 = -1.1 + 0.05 * Math.sin(c.T);
  chain(g, (u) => { const a = a0 + u * 6.2832, R = (266 + 14 * Math.sin(a * 2 + 0.6)) * (1 + 0.05 * k * Math.sin(a * 5 + n * 1.9)); return [540 + Math.cos(a) * R * 1.04, 852 - 16 * k + Math.sin(a) * R]; }, { s: 1.12, drop: 16 + 30 * k });
  for (let i = 0; i < 34; i++) { const a = r() * 6.28, R = 130 + r() * 290, v = r(), z = 3 + r() * 5, u = k * (0.4 + 0.6 * v); circle(g, 540 + Math.cos(a) * (R + 60 * u), 860 + Math.sin(a) * (R + 60 * u) - 90 * u, z * (1 + 0.8 * u), { fill: i % 3 ? '#e9c069' : '#f6f4f1' }); }
  for (let i = 0; i < 17; i++) { const e = Math.abs(Math.sin(i * 1.7 + n * 2.1)) * k * 0.9 + 0.35 * h * Math.abs(Math.sin(i * 2.9 + hn)) + 0.05, m = Math.round(clamp(e) * 7); for (let q = 0; q < 7; q++) { g.fillStyle = q < m ? '#ffffff' : 'rgba(0,0,0,.35)'; g.beginPath(); g.roundRect(121 + i * 50, 1492 - q * 22, 38, 13, 4); g.fill(); } }
}

// one word on every step
const STEP = Array.from({ length: 9 }, (_, i) => { const q = 0.925, y = 1470 - (178 * (1 - q ** i)) / (1 - q); return { y, h: 134 * q ** i, d: 44 * q ** i, w: 1010 * q ** i }; });
function stairs(g, t, c) {
  const n = [0, 1, 2, 3, 4, 5, 6].findLast((i) => t >= c.w(i)) ?? -1, sk = c.w(4);
  g.fillStyle = ramp(g, 0, 0, 0, H, ['#1a0b4a', '#4a1fb0', '#1a0b4a']); g.fillRect(-200, -200, W + 400, H + 400);
  at(g, 540, 1000, () => { g.translate(-540, -1000);
    slab(g, -300, 1603, W + 600, 800, 0, { fill: ramp(g, 0, 1603, 0, 1860, ['#4a24a8', '#180a42']), drop: 0, lit: 0 });
    const T0 = STEP[7]; // landing with a lit door
    slab(g, 540 - 150, T0.y - 296, 300, 296, 6, { fill: ramp(g, 0, T0.y - 296, 0, T0.y, ['#fff6cf', '#ffc13d', '#ff7a2b']), drop: 0, lit: 0 }); glow(g, 540, T0.y - 150, 420, 360, '#ff9a2b', 0.55 + 0.2 * c.d.k); slab(g, 540 - 172, T0.y - 320, 344, 24, 4, { fill: '#33363e', drop: 0 }); for (const q of [-1, 1]) slab(g, 540 + q * 161 - 11, T0.y - 320, 22, 320, 2, { fill: '#2a2c33', drop: 0 });
    for (const q of [-1, 1]) { // walls with a handrail light
      g.beginPath(); g.moveTo(540 + q * 505, 1605); g.lineTo(540 + q * (T0.w / 2), T0.y); g.lineTo(540 + q * (T0.w / 2), -200); g.lineTo(540 + q * 1000, -200); g.lineTo(540 + q * 1000, 1605); g.fillStyle = ramp(g, 540 + q * 280, 0, 540 + q * 560, 0, ['#6a37e0', '#2a1272']); g.fill();
      g.lineCap = 'round'; g.strokeStyle = '#050506'; g.lineWidth = 30; g.beginPath(); g.moveTo(540 + q * 560, 1290); g.lineTo(540 + q * (T0.w / 2 + 26), T0.y - 200); g.stroke(); g.save(); g.strokeStyle = '#ffd9ee'; g.shadowColor = PINK; g.shadowBlur = 26; g.globalAlpha = 0.55 + 0.45 * c.d.k; g.lineWidth = 9; g.stroke(); g.restore();
    }
    for (let i = 7; i >= 0; i--) { const { y, h, d, w } = STEP[i], up = STEP[i + 1], now = i === n, run = Math.exp(-(((t - 0.02) * 24 - i) ** 2) / 1.6), on = i <= n || run > 0.12;
      if (i < 7) { g.beginPath(); g.moveTo(540 - w / 2, y); g.lineTo(540 + w / 2, y); g.lineTo(540 + up.w / 2, up.y + up.h); g.lineTo(540 - up.w / 2, up.y + up.h); g.fillStyle = ramp(g, 0, up.y + up.h, 0, y, ['#3c1d94', on ? '#c08bff' : '#7a4be0']); g.fill(); }
      g.fillStyle = ramp(g, 0, y, 0, y + h, ['#5a2fc4', '#3f1d96', '#2a126c']); g.fillRect(540 - w / 2, y, w, h); g.save(); g.beginPath(); g.rect(540 - w / 2, y, w, h); g.clip(); rough(g, 540 - w / 2, y, w, h, 0.5); g.restore();
      g.save(); g.fillStyle = on ? '#ffe3f3' : '#8a5cf0'; if (on) { g.shadowColor = PINK; g.shadowBlur = now ? 34 : 14; if (i > n) g.globalAlpha = clamp(run * 1.3); } g.fillRect(540 - w / 2, y, w, 7); g.restore();
      if (i < 7) word(g, c.s(i), 540, y + h * 0.55, 104 * 0.95 ** i, { t: t - c.w(i), max: w * 0.6, fill: now ? SUN : '#ffffff' });
    }
    [[1, -1, 0.9], [2, 1, 1.02], [4, -1, 0.92], [5, 1, 0.84]].forEach(([i, q, z], m) => { const p = STEP[i], l = land(t, sk + m * 0.07); if (l.on) sack(g, 540 + q * (p.w / 2 - 104 * z * 0.97 ** i), p.y - p.d * 0.45 - l.up * 420, z * 0.97 ** i, { squash: l.hit }); });
  }, { s: 1 + 0.02 * t + 0.5 * (1 - out(clamp((t + 0.03) / 0.3))) });
}

// the back on a light box
function xray(g, t, c) {
  const a = c.w(7), k = clamp((t - a - 0.12) / 0.12), p = k * (0.65 + 0.35 * c.d.k);
  stage(g, ['#033a4c', '#12b5cc']); panel(g, 70, 190, 940, 178); word(g, c.s(7), 540, 282, 120, { t: t - a, max: 860, fill: S.red });
  slab(g, 150, 424, 780, 1130, 26, { fill: ramp(g, 150, 0, 930, 0, ['#8c9098', '#e9ebf0', '#9da0a8', '#f3f4f7', '#7d8088']), drop: 70 }); slab(g, 184, 458, 712, 1062, 10, { fill: ramp(g, 0, 458, 0, 1520, ['#173450', '#0d2136', '#081524']), drop: 0, lit: 0 });
  glow(g, 540, 980, 400, 560, '#5fa6dc', 0.28); g.save(); g.beginPath(); g.rect(184, 458, 712, 1062); g.clip();
  at(g, 540, 990, () => { spine(g, p, 46 * k); if (k > 0) { glow(g, 30, 160, 190, 190, '#ff3b30', 0.7 * p); for (let i = 0; i < 3; i++) circle(g, 34, 160, 74 + i * 46 + 26 * ((c.T * 2) % 1), { stroke: `rgba(255,90,76,${(0.75 - i * 0.22) * k})`, lw: 5 }); } }, { s: 1.04 });
  word(g, 'L 4 / L 5', 300, 1474, 34, { fill: '#a9c9e4', drop: 0 }); g.restore(); for (const q of [-1, 1]) slab(g, 540 + q * 250 - 46, 408, 92, 74, 10, { fill: steel(g, 92), drop: 14 });
  if (c.T > 5.48) word(g, words[1][0], 700, 1440, 96, { t: c.T - 5.48, fill: '#e9f4ff' });
}

// prayer beads in the light of a barred window
function pray(g, t, c) {
  const wall = sprite('wall', 540, 960, (q) => { q.scale(0.5, 0.5); q.fillStyle = ramp(q, 0, 0, 0, H, ['#3a3fb0', '#2a2e8c', '#171a58']); q.fillRect(0, 0, W, H); const r = rng(8); for (let y = 0, j = 0; y < H; y += 128, j++) for (let x = j % 2 ? -140 : 0; x < W; x += 280) { q.fillStyle = `rgba(255,255,255,${0.012 + 0.03 * r()})`; q.fillRect(x + 4, y + 4, 272, 120); q.fillStyle = 'rgba(0,0,0,.5)'; q.fillRect(x, y, 280, 4); q.fillRect(x, y, 4, 128); } rough(q, 0, 0, W, H, 0.8); });
  g.drawImage(wall, -40, -60, W + 80, H + 120);
  g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 4; i++) { const x = 190 + i * 185; g.beginPath(); g.moveTo(x, 240); g.lineTo(x + 128, 240); g.lineTo(x + 258, 1560); g.lineTo(x + 88, 1560); g.fillStyle = ramp(g, 0, 240, 0, 1560, ['rgba(255,150,50,.72)', 'rgba(255,110,60,.42)', 'rgba(255,90,90,.16)']); g.fill(); } g.restore();
  const w = 0.05 * Math.sin(t * 5 + 0.6) * Math.exp(-t * 0.5) + 0.008 * c.d.k;
  slab(g, 300, 226, 480, 34, 17, { fill: ramp(g, 0, 226, 0, 260, ['#d6d9e0', '#5d6069']), drop: 26 }); 
  at(g, 540, 258, () => { beads(g, 930, 400, 25); word(g, c.s(1), 0, 560, 168, { t: t - c.w(1), max: 560 }); }, { r: w });
  circle(g, 540, 252, 17, { fill: steel(g, 34) }); g.strokeStyle = '#b9bcc5'; g.lineWidth = 9; g.beginPath(); g.arc(540, 262, 16, -0.3, 3.4); g.stroke();
  say(g, c, t, [2, 3, 4], 540, 1520, 104, { max: 900 });
}

// cell door, the hatch opens
function door(g, t, c) {
  const o = out(clamp((t - c.w(6) + 0.04) / 0.16)), T = c.T, j = c.d.k * 5 * Math.sin(T * 80);
  stage(g, ['#5c0616', '#ff2f45'], { floor: 1700 }); rough(g, -100, -100, W + 200, H + 200, 0.6);
  slab(g, 92, 150, 896, 1560, 14, { fill: ramp(g, 92, 0, 988, 0, ['#4d6296', '#22305a', '#3c4f80']), drop: 60 });
  g.save(); g.translate(j, 0); slab(g, 132, 190, 816, 1500, 8, { fill: ramp(g, 132, 190, 948, 1690, ['#7c94cc', '#4a609c', '#5d74b2', '#2f4070']), drop: 30, lit: 0.4 }); g.save(); g.beginPath(); g.rect(132, 190, 816, 1500); g.clip(); rough(g, 132, 190, 816, 1500, 0.7); g.restore();
  for (let i = 0; i < 10; i++) for (const x of [168, 912]) screw(g, x, 236 + i * 156, 14, i * 0.8 + x);
  panel(g, 220, 250, 640, 190); word(g, c.s(5), 540, 300, 56, { t: t - c.w(5) }); word(g, c.s(6), 540, 376, 92, { t: t - c.w(6), max: 560, fill: S.red });
  slab(g, 226, 500, 628, 330, 14, { fill: '#17181c', drop: 24, lit: 0.3 }); g.save(); g.beginPath(); g.rect(256, 530, 568, 270); g.clip(); g.fillStyle = ramp(g, 0, 530, 0, 800, ['#fff3cf', '#ffd982', '#d18f2a']); g.fillRect(256, 530, 568, 270);
  const m = new Path2D('M300 830 C320 716 414 706 440 690 L440 640 L640 640 L640 690 C666 706 760 716 780 830 Z M428 640 C426 560 654 560 652 640 Z M404 636 L676 636 C690 650 676 664 540 664 C404 664 390 650 404 636 Z'); g.fillStyle = '#08080a'; g.fill(m); g.beginPath(); g.ellipse(540, 664, 92, 74, 0, 0, 7); g.fill(); slab(g, 512, 586, 56, 34, 6, { fill: gold(g, 1200, 1300), drop: 0, lit: 0 }); for (const q of [-1, 1]) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(540 + q * 36, 684, 15, 7, 0, 0, 7); g.fill(); }
  slab(g, 256 + 572 * o, 526, 568, 278, 4, { fill: ramp(g, 0, 526, 0, 804, ['#666b76', '#3b3e47', '#2a2c33']), drop: 26, lit: 0.4 }); g.restore(); g.fillStyle = '#33363e'; for (let i = 1; i < 5; i++) g.fillRect(256 + i * 113.6 - 9, 530, 18, 270);
  const st = { fill: '#e9ebef', max: 640, drop: 0.35 }; word(g, c.s(7), 540, 970, 150, { ...st, t: t - c.w(7) }); word(g, c.s(8), 540, 1130, 150, { ...st, t: t - c.w(8) });
  g.translate(0, -70); slab(g, 690, 1320, 190, 250, 14, { fill: ramp(g, 690, 0, 880, 0, ['#8a8e98', '#e3e5ea', '#80848e']), drop: 26 }); circle(g, 785, 1400, 24, { fill: '#08080a' }); g.fillStyle = '#08080a'; g.fillRect(774, 1405, 22, 56);
  at(g, 785, 1424, () => { slab(g, -9, -16, 18, 96, 6, { fill: gold(g, 18, 90), drop: 10 }); circle(g, 0, 128, 52, { stroke: '#caa04a', lw: 11 }); for (let i = 0; i < 3; i++) at(g, 0, 178, () => { slab(g, -8, 0, 16, 116, 5, { fill: steel(g, 16), drop: 10 }); slab(g, 6, 84, 24, 12, 2, { fill: '#aeb2bb', drop: 0 }); slab(g, 6, 62, 18, 12, 2, { fill: '#aeb2bb', drop: 0 }); }, { r: -0.42 + i * 0.4 + 0.12 * Math.sin(T * 9 + i) }); }, { r: 0.1 * Math.sin(T * 7) });
  g.restore();
}

// money on hook and loop tape
function klett(g, t, c) {
  const cloth = sprite('cloth', 540, 960, (q) => { q.fillStyle = ramp(q, 0, 0, 0, 960, ['#0c8f4c', '#14b862', '#087a3e']); q.fillRect(0, 0, 540, 960); for (let y = 0; y < 960; y += 9) for (let x = 0; x < 540; x += 9) { q.fillStyle = ((x + y) / 9) % 2 ? 'rgba(255,255,255,.07)' : 'rgba(0,50,22,.32)'; q.beginPath(); q.roundRect(x + 0.7, y + 0.7, 7.6, 7.6, 2); q.fill(); } });
  g.drawImage(cloth, -40, -60, W + 80, H + 120); g.fillStyle = ramp(g, 0, 0, 0, H, ['rgba(0,30,14,.3)', 'rgba(0,30,14,0)', 'rgba(0,30,14,.45)']); g.fillRect(-60, -60, W + 120, H + 120);
  for (const y of [560, 1050]) { slab(g, -60, y, W + 120, 64, 0, { fill: ramp(g, 0, y, 0, y + 64, ['#0a6a38', '#064a26']), drop: 16 }); g.save(); g.setLineDash([16, 11]); g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 3; for (const q of [9, 55]) { g.beginPath(); g.moveTo(-60, y + q); g.lineTo(W + 60, y + q); g.stroke(); } g.restore(); }
  patch(g, 540, 330, 880, 270); word(g, c.s(0), 540, 262, 74, { t: t - c.w(0) }); word(g, c.s(1), 540, 372, 146, { t: t - c.w(1), max: 780, fill: SUN });
  velcro(g, 190, 620, 700, 400, 20); [[c.w(1), -0.17, -96, 14], [c.w(1) + 0.1, 0.11, 92, -14], [c.w(3), -0.03, 0, 6]].forEach(([a, r, x, y]) => { const l = land(t, a, 0.1); if (l.on) at(g, 540 + x, 820 + y - 60 * l.up, () => note(g), { r: r + 0.02 * c.d.k * Math.sin(c.T * 60), s: 1.12 + 0.25 * l.up, a: clamp(1.6 - l.up * 1.6) }); });
  patch(g, 540, 1180, 760, 150); say(g, c, t, [2, 3], 540, 1184, 92, { max: 660 }); say(g, c, t, [4, 5, 6], 540, 1318, 66, {});
  velcro(g, -40, 1400, W + 80, 210, 6, '#101114', 'rgba(190,196,210,.26)'); const L = out(clamp((t - c.w(7) + 0.1) / 0.14)), R = out(clamp((t - c.w(8) + 0.1) / 0.14)), p = c.d.k * 3;
  slab(g, -620 + 580 * L, 1416 - p, 460, 178, 20, { fill: ramp(g, 0, 1416, 0, 1594, ['#3a3e47', '#1c1e23']), drop: 34, lit: 0.4 }); if (L > 0.5) word(g, c.s(7), 224, 1508 - p, 96, { t: t - c.w(7), max: 318 });
  slab(g, 1180 - 762 * R, 1416 - p, 740, 178, 20, { fill: ramp(g, 0, 1416, 0, 1594, ['#ff9a2b', '#f0600c']), drop: 34, lit: 0.5 }); if (R > 0.5) word(g, c.s(8), 742, 1508 - p, 96, { t: t - c.w(8), max: 570 });
}

// door bells
function bell(g, t, c) {
  g.fillStyle = ramp(g, 0, 0, 0, H, ['#ffb02e', '#ff8412', '#c44a04']); g.fillRect(-200, -200, W + 400, H + 400); rough(g, -100, -100, W + 200, H + 200, 0.6);
  slab(g, 130, 170, 820, 1440, 34, { fill: ramp(g, 130, 170, 950, 1610, ['#8a8e97', '#d9dce2', '#9a9ea8', '#c3c6cf', '#6e727c']), drop: 70, lit: 0.5 }); const brushd = sprite('brushd', 410, 720, (q) => { const r = rng(5); for (let y = 0; y < 720; y++) { q.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '0,0,0'},${0.09 * r()})`; q.fillRect(0, y, 410, 1); } }); g.save(); g.beginPath(); g.roundRect(130, 170, 820, 1440, 34); g.clip(); g.drawImage(brushd, 130, 170, 820, 1440); g.restore();
  for (const x of [172, 908]) for (const y of [212, 1568]) screw(g, x, y, 17, x + y);
  for (let j = 0; j < 5; j++) for (let i = 0; i < 13; i++) circle(g, 300 + i * 40, 262 + j * 34, 9, { fill: '#1a1b1f' }); circle(g, 850, 330, 34, { fill: '#08080a', stroke: '#5a5e68', lw: 7 }); circle(g, 842, 321, 9, { fill: '#6f8fb8' });
  const lines = [[0], [1], [2, 3], [4], []]; lines.forEach((ids, i) => { const y = 560 + i * 214, on = ids.length && t >= c.w(ids[0]) - 0.02, hot = on;
    slab(g, 192, y - 78, 566, 156, 16, { fill: '#131418', drop: 16, lit: 0.2 }); slab(g, 208, y - 62, 534, 124, 8, { fill: on ? ramp(g, 0, y - 62, 0, y + 62, i === 3 ? ['#ffeec2', '#f1cf83'] : ['#fdfcf6', '#dfe0dc']) : '#5e5f60', drop: 0, lit: 0 }); if (on) glow(g, 475, y, 330, 120, i === 3 ? '#ffc861' : '#cfe6d6', 0.22);
    say(g, c, t, ids, 475, y + 4, 92, { max: 490, fill: '#111215', drop: 0 }); circle(g, 846, y, 50, { fill: '#33363d' }); circle(g, 846, y - (on ? 0 : 3), 40, { fill: ramp(g, 806, y - 40, 886, y + 40, ['#f4f5f8', '#8a8e98']) }); g.save(); if (hot) { g.shadowColor = G; g.shadowBlur = 26; } circle(g, 846, y, 45, { stroke: hot ? G : '#5b5f69', lw: 7 }); g.restore(); });
}

// the picture swings open, gold behind it
function safe(g, t, c) {
  const o = smooth(clamp((t - c.w(8) + 0.12) / 0.24));
  const paper = sprite('paper', 540, 960, (q) => { q.fillStyle = '#b3125f'; q.fillRect(0, 0, 540, 960); for (let j = -1; j < 10; j++) for (let i = -1; i < 6; i++) { q.save(); q.translate(i * 108 + (j % 2 ? 54 : 0) + 20, j * 112 + 40); q.fillStyle = 'rgba(255,170,205,.3)'; for (let a = 0; a < 8; a++) { q.rotate(0.7854); q.beginPath(); q.ellipse(0, -22, 7, 20, 0, 0, 7); q.fill(); } q.beginPath(); q.arc(0, 0, 6, 0, 7); q.fill(); q.restore(); } });
  g.drawImage(paper, -40, -60, W + 80, H + 120); glow(g, 540, 700, 760, 760, '#ffdf9a', 0.2); g.fillStyle = ramp(g, 0, 0, 0, H, ['rgba(60,0,30,.35)', 'rgba(60,0,30,0)', 'rgba(60,0,30,.5)']); g.fillRect(-60, -60, W + 120, H + 120);
  slab(g, -60, 1580, W + 120, 500, 0, { fill: ramp(g, 0, 1580, 0, 1900, ['#5a3a20', '#2c1b0e', '#120a05']), drop: 30, lit: 0.4 });
  slab(g, 200, 210, 680, 142, 14, { fill: ramp(g, 200, 0, 880, 0, ['#8a6526', '#f0d08a', '#a87b30', '#e6c071']), drop: 30, lit: 0.5 }); say(g, c, t, [5, 6, 7], 540, 284, 86, { max: 600, fill: '#1c1305', drop: 0 }); for (const x of [226, 854]) screw(g, x, 282, 11, x);
  const X = 190, Y = 420, w = 700, h = 700; slab(g, X, Y, w, h, 18, { fill: ramp(g, X, 0, X + w, 0, ['#777b85', '#d3d6dd', '#7f838d']), drop: 50 }); slab(g, X + 46, Y + 46, w - 92, h - 92, 6, { fill: ramp(g, 0, Y, 0, Y + h, ['#050506', '#17130b']), drop: 0, lit: 0 });
  g.save(); g.beginPath(); g.rect(X + 46, Y + 46, w - 92, h - 92); g.clip(); glow(g, 540, 1000, 420, 330, '#ffb52e', 0.5 + 0.25 * c.d.k); for (const [n, y] of [[4, 984], [3, 900], [2, 816]]) for (let i = 0; i < n; i++) { const x = 540 + (i - (n - 1) / 2) * 146; g.beginPath(); g.moveTo(x - 68, y + 82); g.lineTo(x - 54, y); g.lineTo(x + 54, y); g.lineTo(x + 68, y + 82); g.closePath(); g.fillStyle = ramp(g, x - 60, y, x + 60, y + 82, ['#fff0b4', '#e3a92f', '#a8741a', '#f2cc66']); g.fill(); g.strokeStyle = 'rgba(70,40,0,.6)'; g.lineWidth = 3; g.stroke(); g.strokeStyle = 'rgba(255,250,220,.75)'; g.beginPath(); g.moveTo(x - 50, y + 5); g.lineTo(x + 50, y + 5); g.stroke(); } g.restore();
  slab(g, X, 1066, w, 128, 12, { fill: ramp(g, X, 0, X + w, 0, ['#8b8f99', '#f0f1f5', '#9a9ea8']), drop: 26, lit: 0.5 }); word(g, c.s(8), 540, 1134, 104, { t: t - c.w(8), max: 620, fill: '#101114', drop: 0 }); word(g, c.s(9), 540, 1330, 168, { t: t - c.w(9), max: 820 });
  // painting, hinged on the left
  const z = lerp(1, 0.11, o); g.save(); g.translate(X - 40 - 62 * o, 0); g.transform(z, -0.1 * o, 0, 1, 0, 0); const pw = w + 80, py = Y - 40, ph = h + 170;
  slab(g, 0, py, pw, ph, 10, { fill: ramp(g, 0, py, pw, py + ph, ['#f2d38a', '#9a6b22', '#e9c46e', '#7f5516', '#dcb25a']), drop: 50, lit: 0.6 }); slab(g, 54, py + 54, pw - 108, ph - 108, 4, { fill: '#3a2609', drop: 0, lit: 0 }); g.beginPath(); g.rect(68, py + 68, pw - 136, ph - 136); g.clip(); g.fillStyle = ramp(g, 0, py, 0, py + ph, ['#36506a', '#c98f62', '#e8c48a', '#3c4a36']); g.fillRect(0, py, pw, ph); circle(g, 540, py + 330, 62, { fill: '#ffe9b8' });
  for (const [yy, a, f, cc] of [[470, 60, 0.006, '#4d6256'], [560, 46, 0.009, '#31463a'], [660, 30, 0.012, '#1d2c23']]) { g.beginPath(); g.moveTo(0, py + ph); for (let x = 0; x <= pw; x += 20) g.lineTo(x, py + yy + a * Math.sin(x * f + yy)); g.lineTo(pw, py + ph); g.fillStyle = cc; g.fill(); } g.fillStyle = '#23180f'; g.fillRect(228, py + 520, 96, 78); g.beginPath(); g.moveTo(212, py + 524); g.lineTo(276, py + 470); g.lineTo(340, py + 524); g.fill(); g.fillStyle = '#ffd68a'; g.fillRect(262, py + 546, 26, 26); g.fillStyle = `rgba(0,0,0,${0.5 * o})`; g.fillRect(0, py, pw, ph); g.restore();
}

// chain with a name plate
function kette(g, t, c) {
  const h = t - c.w(4), sw = 0.05 * Math.sin(t * 7) * Math.exp(-t * 1.5) + 0.012 * c.d.k * (c.d.n % 2 ? 1 : -1);
  stage(g, ['#0a1766', '#2f66ff'], { floor: 1700, y: 900 }); tube(g, 540, 120, 520); cone(g, 540, 128, 250, 560, 1300, '#9fc0ff', 0.4);
  say(g, c, t, [0, 1, 2], 540, 300, 96, { max: 660 });
  at(g, 540, 60, () => { chain(g, (u) => [lerp(-560, -286, u), 1010 * u ** 0.86 + 6], { s: 1.35 }); chain(g, (u) => [lerp(286, 560, u), 1010 * (1 - u) ** 0.86 + 6], { s: 1.35 });
    at(g, 0, 1090, () => { plaque(g, 720, 300, 44); word(g, c.s(3), 0, 6, 158, { t: t - c.w(3), max: 580, fill: gold(g, 560, 220), emboss: true }); g.save(); g.beginPath(); g.roundRect(-360, -150, 720, 300, 44); g.clip(); sheen(g, -360, -150, 720, 300, clamp((h + 0.05) / 0.4), 0.5); g.restore(); spark(g, -330, -126, 90, clamp(h / 0.32)); spark(g, 318, 118, 76, clamp((h - 0.1) / 0.3)); });
  }, { r: sw });
  word(g, c.s(4), 540, 1480, 190, { t: h, max: 760 });
}

// brushing the links
function putzen(g, t, c) {
  const b = Math.sin((c.T - 12.29) * 25.3), X = 40 * b, r = rng(3);
  g.fillStyle = ramp(g, 0, 0, W, H, ['#12b9b5', '#0a8f95', '#13c4bc', '#077078']); g.fillRect(-200, -200, W + 400, H + 400); for (let y = -60; y < H + 100; y += 180) for (let x = -90; x < W + 100; x += 180) slab(g, x + 4, y + 4, 172, 172, 12, { fill: ramp(g, x, y, x + 180, y + 180, ['rgba(255,255,255,.17)', 'rgba(255,255,255,.03)', 'rgba(0,40,50,.12)']), drop: 0, lit: 0.22 }); g.lineWidth = 2; for (let i = 0; i < 0; i++) { g.strokeStyle = `rgba(210,220,235,${0.03 + 0.05 * r()})`; g.beginPath(); let x = r() * 1200 - 60, y = -20; g.moveTo(x, y); while (y < 1950) { const nx = x + (r() - 0.45) * 190, ny = y + 130 + r() * 150; g.quadraticCurveTo(x + 40, y + 70, nx, ny); x = nx; y = ny; } g.stroke(); }
  glow(g, 540, 700, 700, 620, '#8ffff2', 0.22);
  panel(g, 180, 200, 720, 330, 30); word(g, '03:41', 540, 300, 118, { fill: SUN, drop: 0 }); word(g, c.s(5), 540, 446, 104, { t: t - c.w(5), max: 620 });
  word(g, c.s(6), 540, 730, 130, { t: t - c.w(6) });
  chain(g, (u) => [lerp(-90, 1170, u), 1322 + 26 * Math.sin(u * 5 + 0.4) + 2.5 * c.d.k * Math.sin(u * 40)], { s: 2.1, step: 48 });
  at(g, 656 + X, 1114, () => brush(g, c.s(7), t - c.w(7)), { r: -0.09, s: 0.88 });
  for (let i = 0; i < 46; i++) { const a = r() * 6.28, R = r() ** 0.6 * 190, ph = (c.T * (0.7 + r()) + r()) % 1, z = (8 + r() * 26) * Math.sin(ph * 3.14), x = 168 + X * 0.9 + Math.cos(a) * R * 1.1, y = 1296 + Math.sin(a) * R * 0.5 - 46 * ph; if (z < 2) continue; const f = g.createRadialGradient(x - z * 0.3, y - z * 0.4, z * 0.1, x, y, z); f.addColorStop(0, '#ffffff'); f.addColorStop(0.5, 'rgba(225,245,235,.5)'); f.addColorStop(1, 'rgba(190,230,210,.75)'); circle(g, x, y, z, { fill: f }); }
  for (let i = 0; i < 4; i++) spark(g, 470 + i * 170, 1286 + 22 * (i % 2), 74, ((c.T * 2.02 + i * 0.27) % 1) * 1.6);
}

// three digits, then an arrow
function count(g, t, c) {
  stage(g, ['#4c0740', '#f0268c'], { floor: 1560 }); g.fillStyle = '#7c808c'; for (const x of [250, 822]) g.fillRect(x, -200, 9, 620);
  slab(g, 70, 400, 940, 560, 36, { fill: ramp(g, 70, 400, 1010, 960, ['#565a64', '#24262c', '#3d4048']), drop: 70, lit: 0.5 }); for (const x of [104, 976]) for (const y of [434, 926]) screw(g, x, y, 15, x * y);
  [0, 1, 2].forEach((i) => { const x = 540 + (i - 1) * 290, a = t - c.w(i), on = a >= 0 ? 0.82 + 0.18 * c.d.k : 0; slab(g, x - 134, 462, 268, 436, 18, { fill: '#070908', drop: 0, lit: 0.12, edge: '#0a0a0c', lw: 6 }); if (on) glow(g, x, 680, 200, 280, '#ffb400', 0.35 * on); at(g, x, 680, () => digit(g, Number(c.s(i)), SUN, on), { s: a >= 0 ? 1.12 + 0.12 * Math.exp(-a * 12) : 1.12 }); });
  const k = out(clamp((t - c.w(3) + 0.12) / 0.3)), y = 1220, turn = Math.cos((1 - k) * 1.5 * Math.PI); word(g, c.s(3), 540, 1066, 112, { t: t - c.w(3) });
  g.save(); g.translate(540, 1606); g.scale(1, 0.16); circle(g, 0, 0, 190, { fill: 'rgba(0,0,0,.6)' }); g.restore(); slab(g, 440, 1580, 200, 26, 8, { fill: steel(g, 1080), drop: 14 }); slab(g, 520, y - 84, 40, 464, 8, { fill: steel(g, 1080), drop: 20 });
  at(g, 540, y + 60, () => { if (Math.abs(turn) < 0.03) return; g.scale(turn, 1);  g.save(); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 40; g.shadowOffsetY = 26; g.beginPath(); g.moveTo(-440, -120); g.lineTo(290, -120); g.lineTo(450, 0); g.lineTo(290, 120); g.lineTo(-440, 120); g.closePath(); g.lineJoin = 'round'; g.fillStyle = g.strokeStyle = ramp(g, 0, -120, 0, 120, ['#ffe95e', '#ffb300']); g.lineWidth = 24; g.stroke(); g.fill(); g.restore(); g.beginPath(); g.moveTo(-420, -100); g.lineTo(282, -100); g.lineTo(416, 0); g.lineTo(282, 100); g.lineTo(-420, 100); g.closePath(); g.strokeStyle = '#2a0a24'; g.lineWidth = 7; g.stroke(); word(g, c.s(4), -40, 6, 150, { t: t - c.w(4), max: 640, drop: 0, fill: '#2a0a24' }); });
}

// warning board behind armoured glass
function glass(g, t, c) {
  const hits = [[c.w(5) + 0.02, 250, 590, 1.1], [c.w(6), 872, 594, 0.95], [c.w(7), 330, 1400, 1.3]], j = hits.reduce((m, [a]) => m + (t >= a ? Math.exp(-(t - a) * 16) * Math.sin((t - a) * 110) : 0), 0) * 7;
  stage(g, ['#0a2a66', '#1f8dff'], { floor: 1700 }); g.save(); g.translate(j, j * 0.6);
  slab(g, 60, 170, 960, 1470, 24, { fill: ramp(g, 60, 170, 1020, 1640, ['#8a8e98', '#3b3e46', '#767a85', '#2b2d34']), drop: 70, lit: 0.5 }); slab(g, 104, 214, 872, 1382, 8, { fill: ramp(g, 104, 214, 976, 1596, ['#12305c', '#0a1c3a', '#10294e']), drop: 0, lit: 0 }); for (const x of [82, 998]) for (let i = 0; i < 6; i++) screw(g, x, 260 + i * 258, 12, i + x);
  panel(g, 210, 290, 660, 190); word(g, c.s(5), 540, 388, 132, { t: t - c.w(5), max: 560 });
  slab(g, 170, 700, 740, 520, 22, { fill: ramp(g, 0, 700, 0, 1220, ['#ffd84a', '#f1b512']), drop: 40, lit: 0.4 }); g.save(); g.beginPath(); g.roundRect(170, 700, 740, 520, 22); g.clip(); g.fillStyle = '#121214'; for (const y of [700, 1148]) for (let i = -1; i < 12; i++) { g.beginPath(); g.moveTo(170 + i * 74, y + 72); g.lineTo(214 + i * 74, y); g.lineTo(251 + i * 74, y); g.lineTo(207 + i * 74, y + 72); g.fill(); } g.restore();
  word(g, c.s(6), 540, 876, 178, { t: t - c.w(6), max: 640, fill: '#121214', drop: 0 }); word(g, c.s(7), 540, 1050, 178, { t: t - c.w(7), max: 640, fill: '#121214', drop: 0 });
  g.save(); g.beginPath(); g.rect(104, 214, 872, 1382); g.clip(); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(190,225,235,.045)'; for (const x of [150, 620]) { g.beginPath(); g.moveTo(x + 300, 214); g.lineTo(x + 460, 214); g.lineTo(x - 40, 1596); g.lineTo(x - 200, 1596); g.fill(); } g.globalCompositeOperation = 'source-over';
  hits.forEach(([a, x, y, s], i) => crack(g, x, y, s, t < a ? 0 : out(clamp((t - a) / 0.09)), 7 + i * 4)); g.restore(); g.restore();
}

// chain and medal in front of a light wall that plays the drums
function wall(g, t, c) {
  const { k, h, n, hn, s } = c.d; g.fillStyle = '#120a2e'; g.fillRect(-200, -200, W + 400, H + 400);
  for (let i = 0; i < 9; i++) { const e = 0.12 + 0.88 * k * (0.35 + 0.65 * Math.abs(Math.sin(i * 2.3 + n * 1.7))) + 0.22 * h * ((i + hn) % 2), m = Math.round(clamp(e) * 15); for (let q = 0; q < 15; q++) { const x = 54 + i * 109, y = 1640 - q * 104, on = q < m, col = `hsl(${(i * 34 + n * 55 - q * 5 + 720) % 360},96%,${56 + q * 0.6}%)`; slab(g, x, y, 98, 92, 12, { fill: on ? col : '#1f1546', drop: 0, lit: on ? 0.4 : 0.1 }); if (on) { g.fillStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.roundRect(x + 14, y + 12, 70, 20, 8); g.fill(); } } }
  g.fillStyle = ramp(g, 0, 0, 0, H, ['rgba(10,5,30,.35)', 'rgba(10,5,30,.05)', 'rgba(10,5,30,.35)']); g.fillRect(-200, -200, W + 400, H + 400);
  const f = gold(g, 620, 620), sw = 0.09 * Math.sin((c.T - 15.51) * 3.16); at(g, 540, -260, () => {
    chain(g, (u) => [lerp(-520, -96, u), 990 * u ** 0.9], { s: 1.7 }); chain(g, (u) => [lerp(96, 520, u), 990 * (1 - u) ** 0.9], { s: 1.7 }); slab(g, -112, 948, 224, 66, 30, { fill: gold(g, 224, 66), drop: 24 });
    at(g, 0, 1290, () => { g.save(); g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 70; g.shadowOffsetY = 40; circle(g, 0, 0, 312, { fill: f }); g.restore(); circle(g, 0, 0, 262, { fill: ramp(g, -200, -240, 200, 240, ['#120c03', '#3b280b', '#120c03']), stroke: '#6b480f', lw: 5 }); for (let i = 0; i < 52; i++) { const a = i * 0.12083; circle(g, Math.cos(a) * 287, Math.sin(a) * 287, 14, { fill: '#6b4a12' }); circle(g, Math.cos(a) * 287, Math.sin(a) * 287, 11.5, { fill: ramp(g, Math.cos(a) * 287 - 9, Math.sin(a) * 287 - 9, Math.cos(a) * 287 + 9, Math.sin(a) * 287 + 9, ['#ffffff', (i + n) % 4 ? '#a9bdd6' : '#ffffff', '#eef4ff']) }); }
      eagle(g, 0, -14, 1.2, lerp(0.82, 1.04, k), f); g.save(); g.beginPath(); g.arc(0, 0, 312, 0, 7); g.clip(); sheen(g, -312, -312, 624, 624, clamp(c.d.kt / 0.5), 0.36); g.restore(); spark(g, -212, -206, 100, clamp(c.d.kt / 0.3)); spark(g, 236, 176, 84, clamp((c.d.kt - 0.08) / 0.3)); }, { s: 1 + 0.035 * k });
  }, { r: sw });
}

const L = (i, shots) => ({ text: words[i].join(' '), shots });
const pattern = [0, 0.744, 1.24, 1.984, 3.224], K = [0, 1, 2, 3, 4].flatMap((b) => pattern.map((p) => 3.59 + b * 3.974 + p)).filter((x) => x < 20.4);
export default {
  title: 'Weste', style: 2, lead: 0.05, start: 3.55, end: 15.44, // the drum intro is skipped, the first line comes at once
  drums: { k: [0.13, 0.43, 0.62, 1.09, 1.42, 1.6, 1.95, 2.11, 2.42, 2.58, 2.9, ...K], s: [0.12, 0.6, 1.05, 1.59, 2.08, 2.58, 3.42, 8.94, 9.4, 11.93, 12.8, 14.65, 16.18, 17.22, 18.56],
    h: [0.11, 0.6, 2.1, 2.58, 2.96, 3.58, 3.71, 4.03, 4.45, 5.99, 6.56, 6.88, 7.18, 8.29, 8.45, 8.94, 9.04, 9.54, 9.65, 11.27, 11.77, 11.93, 12.88, 13.62, 14.24, 14.64, 14.99, 16.18, 16.36, 16.48, 16.77, 17.22, 17.55, 17.96, 18.21, 18.46, 18.55, 18.84, 18.96, 19.11, 19.57, 19.9, 20.39] },
  fix: [[5, 6, 14.93], [5, 7, 15.16]],
  outro: [[15.47, wall, 'zoom'], [17.47, sub, 'zoom'], [18.7, wall, 'whip'], [19.45, sub, 'zoom']],
  lines: [
    L(0, [[0, stairs, 'zoom'], [7, xray, 'zoom']]), L(1, [[1, pray], [5, door, 'zoom']]), L(2, [[0, klett]]),
    L(3, [[0, bell, 'zoom'], [5, safe]]), L(4, [[0, kette, 'zoom'], [5, putzen]]), L(5, [[0, count, 'zoom'], [5, glass, 'zoom']]),
  ],
};
