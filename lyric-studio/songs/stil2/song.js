// Short sample of style 2. The words are in text.js, which is not in the repo.
import { W, C, clamp, lerp, out, back, smooth, at, circle, rng } from '../../engine/lib.js';
import { S, ramp, gold, steel, slab, word, row, glow, tube, studio, cone, rough, sheen, eagle } from '../../engine/studio.js';
import words from './text.js';

// passport under a lamp
function pass(g, t, c) {
  const k = out(clamp((t + 0.05) / 0.5)), hit = t - c.w(5), open = back(clamp(hit / 0.35));
  studio(g, { tint: '#3a3036' }); tube(g, 540, 120, 620); cone(g, 540, 128, 300, 560, 1400, '#59616f', 0.5);
  slab(g, 130, 232, 820, 150, 22, { fill: ramp(g, 0, 232, 0, 382, ['#16171b', '#08080a']), edge: '#3b3e47' }); circle(g, 918, 262, 6, { fill: S.red });
  row(g, [0, 1, 2].map((i) => [c.s(i), t - c.w(i)]), 540, 309, 74, { max: 740 });
  g.save(); g.translate(540, 1530); g.scale(1, 0.09); circle(g, 0, 0, 430, { fill: `rgba(0,0,0,${0.75 * k})` }); g.restore();
  at(g, 540, lerp(2100, 1012, k), () => {
    slab(g, -318, -486, 664, 992, 26, { fill: ramp(g, 0, 0, 346, 0, ['#8d8678', '#f2ecdf']), drop: 80, lit: 0 });
    g.fillStyle = 'rgba(80,70,60,.45)'; for (let i = 0; i < 4; i++) g.fillRect(330 + i * 4, -470, 1.5, 960);
    slab(g, -330, -500, 660, 992, 26, { fill: ramp(g, -330, -500, 330, 500, ['#7d1220', '#5a0a16', '#36060d']), drop: 0, lit: 0.3 });
    g.save(); g.beginPath(); g.roundRect(-330, -500, 660, 992, 26); g.clip(); rough(g, -330, -500, 660, 992, 0.55);
    g.fillStyle = ramp(g, -330, 0, -270, 0, ['rgba(0,0,0,.5)', 'rgba(0,0,0,0)', 'rgba(255,255,255,.08)', 'rgba(0,0,0,0)']); g.fillRect(-330, -500, 60, 992);
    const f = gold(g, 560, 420);
    word(g, c.s(3), 10, -360, 176, { fill: f, t: t - c.w(3), max: 540, emboss: true });
    const wing = lerp(0.62, 1, clamp(open, 0, 1.06)); eagle(g, 10, -30, 1.34, wing, '#7d3420'); if (hit > 0) at(g, 0, 0, () => eagle(g, 10, -30, 1.34, wing, f), { a: clamp(hit / 0.12) });
    row(g, [4, 5].map((i) => [c.s(i), t - c.w(i)]), 10, 290, 112, { fill: f, max: 540, emboss: true });
    slab(g, -28, 398, 76, 48, 8, { fill: 'transparent', edge: '#d9a441', lw: 6, drop: 0, lit: 0 }); circle(g, 10, 422, 11, { stroke: '#d9a441', lw: 6 });
    sheen(g, -330, -500, 660, 992, clamp((hit + 0.05) / 0.6), 0.34); g.restore();
  }, { r: lerp(0.16, -0.035, k), s: 1 + 0.03 * Math.exp(-Math.max(0, hit) * 7) * (hit > 0) });
}

// car in a garage, seen from the front, wheels on y = 0
function wagon(g, on, plate) {
  for (const q of [-1, 1]) slab(g, q * 345 - 62, -150, 124, 150, 26, { fill: ramp(g, q * 345 - 62, 0, q * 345 + 62, 0, ['#050506', '#1d1e22', '#050506']), drop: 0, lit: 0 });
  g.beginPath(); g.moveTo(-300, -400); g.quadraticCurveTo(-240, -640, -200, -652); g.quadraticCurveTo(0, -684, 200, -652); g.quadraticCurveTo(240, -640, 300, -400); g.fillStyle = ramp(g, 0, -670, 0, -400, ['#4a4d57', '#1c1d22']); g.fill();
  g.beginPath(); g.moveTo(-262, -412); g.quadraticCurveTo(-215, -606, -182, -618); g.quadraticCurveTo(0, -640, 182, -618); g.quadraticCurveTo(215, -606, 262, -412); g.closePath(); g.fillStyle = ramp(g, -200, -620, 200, -400, ['#0a0b0f', '#2f3541', '#0b0c10', '#1a1d25']); g.fill();
  for (const q of [-1, 1]) { g.beginPath(); g.moveTo(q * 296, -430); g.lineTo(q * 372, -470); g.quadraticCurveTo(q * 408, -470, q * 404, -430); g.lineTo(q * 300, -402); g.fillStyle = ramp(g, 0, -470, 0, -402, ['#565a65', '#17181c']); g.fill(); }
  g.beginPath(); g.moveTo(-318, -414); g.quadraticCurveTo(0, -450, 318, -414); g.quadraticCurveTo(420, -390, 428, -290); g.lineTo(430, -120); g.quadraticCurveTo(426, -70, 380, -64); g.lineTo(-380, -64); g.quadraticCurveTo(-426, -70, -430, -120); g.lineTo(-428, -290); g.quadraticCurveTo(-420, -390, -318, -414); g.closePath();
  g.fillStyle = ramp(g, 0, -440, 0, -64, [[0, '#7c808c'], [0.12, '#3d4049'], [0.36, '#22242a'], [0.7, '#2b2d34'], [1, '#0a0a0c']]); g.fill();
  g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 3; for (const q of [-1, 1]) { g.beginPath(); g.moveTo(q * 150, -424); g.quadraticCurveTo(q * 190, -370, q * 206, -318); g.stroke(); }
  g.beginPath(); g.moveTo(-190, -312); g.lineTo(190, -312); g.lineTo(222, -230); g.lineTo(176, -108); g.lineTo(-176, -108); g.lineTo(-222, -230); g.closePath(); g.fillStyle = '#060608'; g.fill(); g.save(); g.clip(); g.fillStyle = '#3a3d46'; for (let y = -298; y < -108; y += 22) g.fillRect(-230, y, 460, 6); g.restore(); g.strokeStyle = steel(g, 460); g.lineWidth = 10; g.lineJoin = 'round'; g.stroke();
  for (const q of [-1, 1]) {
    g.beginPath(); g.moveTo(q * 240, -300); g.lineTo(q * 400, -330); g.quadraticCurveTo(q * 416, -290, q * 396, -262); g.lineTo(q * 262, -244); g.closePath(); g.fillStyle = '#0c0d11'; g.fill(); g.strokeStyle = '#5b5f6a'; g.lineWidth = 4; g.stroke();
    g.save(); g.globalAlpha *= 0.18 + 0.82 * on; g.strokeStyle = '#f4f8ff'; g.lineWidth = 11; g.lineCap = 'round'; g.beginPath(); g.moveTo(q * 258, -284); g.lineTo(q * 386, -308); g.stroke(); for (let i = 0; i < 3; i++) circle(g, q * (292 + i * 40), -272 - i * 5, 11, { fill: '#f4f8ff' }); g.restore();
    slab(g, q * 330 - 66, -176, 132, 62, 14, { fill: '#08080a', edge: '#3a3d46', drop: 0, lit: 0 });
  }
  slab(g, -150, -206, 300, 104, 12, { fill: '#f3f1ec', edge: '#0b0b0d', lw: 6, drop: 12, lit: 0 }); g.fillStyle = '#1f49b6'; g.beginPath(); g.roundRect(-147, -203, 40, 98, [9, 0, 0, 9]); g.fill(); plate();
}
function a8(g, t, c) {
  const hit = t - c.w(2), on = hit < 0 ? 0 : hit < 0.05 ? 1 : hit < 0.09 ? 0.3 : 1, z = 1 + 0.17 * smooth(clamp((hit + 0.12) / 0.5)), F = 1450;
  at(g, 540, lerp(960, 1010, clamp((z - 1) / 0.17)), () => { g.translate(-540, -960);
    studio(g, { floor: 1230, tiles: 96, tint: '#262b36' });
    for (let i = 0; i < 4; i++) tube(g, 540, 560 + i * 92, 640 - i * 128, 1 - i * 0.12, i % 2 ? '#ff4a3d' : '#eef3ff', 14 - i * 2);
    g.fillStyle = '#7c808c'; g.fillRect(268, -200, 8, 420); g.fillRect(804, -200, 8, 420);
    slab(g, 120, 214, 840, 270, 26, { fill: ramp(g, 0, 214, 0, 484, ['#1b1c21', '#08080a']), edge: '#4a4d57' });
    word(g, c.s(0), 540, 278, 70, { t: t - c.w(0) }); word(g, c.s(1), 540, 390, 134, { t: t - c.w(1), max: 760, fill: S.red });
    const text = () => word(g, c.s(2), 20, -152, 88, { t: hit, fill: S.ink, drop: 0 });
    g.save(); g.beginPath(); g.rect(-200, F, 1500, 600); g.clip(); at(g, 540, F, () => { g.scale(1, -0.7); wagon(g, on, () => {}); }, { a: 0.34 }); g.fillStyle = ramp(g, 0, F, 0, F + 330, ['rgba(6,6,8,0)', 'rgba(6,6,8,1)']); g.fillRect(-200, F, 1500, 600); g.restore();
    at(g, 540, F, () => { g.save(); g.scale(1, 0.12); circle(g, 0, 0, 470, { fill: 'rgba(0,0,0,.8)' }); g.restore(); wagon(g, on, text); });
    for (const q of [-1, 1]) { glow(g, 540 + q * 326, F - 288, 210, 130, '#cfe0ff', 0.62 * on); glow(g, 540 + q * 330, F + 70, 250, 60, '#8fa6cf', 0.45 * on); }
  }, { s: z });
}

// evidence markers on wet asphalt, then the tape
function marker(g, x, y, s, n, txt, t) {
  if (t < -0.12) return;
  const k = clamp((t + 0.12) / 0.14);
  g.save(); g.translate(x, y + 6); g.scale(1, 0.14); circle(g, 0, 0, 185 * s * k, { fill: 'rgba(0,0,0,.6)' }); g.restore();
  at(g, x, y - 260 * (1 - k * k), () => {
    g.beginPath(); g.moveTo(-122, -236); g.lineTo(-152, 0); g.lineTo(152, 0); g.lineTo(122, -236); g.closePath(); g.lineJoin = 'round'; g.fillStyle = g.strokeStyle = ramp(g, 0, -236, 0, 0, ['#ffdc4a', '#f3b912', '#c98c06']); g.lineWidth = 12; g.fill(); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.45)'; g.fillRect(-122, -241, 244, 5);
    word(g, String(n), 0, -166, 104, { fill: S.ink, drop: 0 }); word(g, txt, 0, -58, 66, { fill: S.ink, drop: 0, max: 252 });
  }, { s, a: clamp(k * 3) });
}
function ribbon(g, x, y, r, h, k, txt, step, size, dir) {
  if (k <= 0) return;
  at(g, x, y, () => {
    g.save(); g.beginPath(); g.rect(dir > 0 ? -900 : 900 - 1800 * k, -h, 1800 * k, h * 2); g.clip();
    g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 34; g.shadowOffsetY = 26; g.fillStyle = ramp(g, 0, -h / 2, 0, h / 2, ['#ffe25e', '#ffd021', '#f0ac0a', '#d99306']); g.fillRect(-900, -h / 2, 1800, h); g.shadowColor = 'transparent';
    g.fillStyle = S.ink; for (const q of [-1, 1]) g.fillRect(-900, q * (h / 2 - 9) - 5, 1800, 10);
    for (let i = -2; i <= 2; i++) { word(g, txt, i * step, 4, size, { fill: S.ink, drop: 0 }); g.save(); g.translate((i + 0.5) * step - 22, 0); g.beginPath(); g.moveTo(-6, h * 0.28); g.lineTo(22, -h * 0.28); g.lineTo(50, -h * 0.28); g.lineTo(22, h * 0.28); g.fillStyle = S.ink; g.fill(); g.restore(); }
    sheen(g, -900, -h / 2, 1800, h, k < 1 ? 0 : 0.5, 0.18); g.restore();
  }, { r });
}
function tatnacht(g, t, c) {
  const hit = t - c.w(5), b = Math.sin(c.T * 13) > 0;
  studio(g, { floor: 640, tiles: 110, tint: '#1d2740', pool: 0.7 }); rough(g, -200, 642, 1500, 1400, 0.8);
  glow(g, b ? 20 : 1060, 560, 520, 560, b ? '#2f6bff' : '#ff3326', 0.42); glow(g, b ? 160 : 920, 1180, 520, 170, b ? '#2f6bff' : '#ff3326', 0.22);
  tube(g, 540, 130, 460, 0.9); cone(g, 540, 138, 210, 620, 1300, '#5d6675', 0.42);
  [[330, 900, 0.95], [750, 900, 0.95], [196, 1235, 1.02], [540, 1235, 1.02], [884, 1235, 1.02]].forEach(([x, y, z], i) => marker(g, x, y, z, i + 1, c.s(i), t - c.w(i)));
  ribbon(g, 540, 440, 0.07, 108, out(clamp((hit + 0.02) / 0.3)), c.s(5), 620, 66, -1);
  ribbon(g, 540, 1460, -0.055, 200, out(clamp((hit + 0.07) / 0.26)), c.s(5), 1130, 128, 1);
}

const L = (i, fn, cut) => ({ text: words[i].join(' '), shots: [[0, fn, cut]] });
export default { title: 'Stil 2', style: 2, lead: 0.05, end: 5.6, lines: [L(0, pass, 'zoom'), L(1, a8, 'zoom'), L(2, tatnacht, 'whip')] };
