// Style 4. He is only there while the moon and she close their eyes. Words (text.js) and sound are not in the repo.
import { W, H, clamp, lerp, out, inn, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, HEART, night, moon, city, roof, shower, drift, figure, ghost, cloud, fade, eye, moonface, look, zzz } from '../../engine/moonlight.js';
import pages from './text.js';

const BEAT = 0.887, hit = (T) => Math.exp(-4 * ((((T - 0.1) / BEAT) % 1 + 1) % 1)), sway = (T) => Math.sin(Math.PI * (T - 0.1) / BEAT);
const ROSE = '#e01f58', DIM = '#a81a48', DRESS = '#c81b52';
const mixp = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const clouds = (g, T, y, rows) => { for (const [x, dy, s, v] of rows) cloud(g, x + 14 * Math.sin(T * 0.5 + x) + (v ?? 0) * T, y + dy + 6 * Math.sin(T * 0.9 + x), s); };
function ground(g, T, y) { clouds(g, T, y, [[60, 20, 1.0], [330, 46, 1.1], [620, 30, 1.15], [930, 24, 1.05]]); g.fillStyle = '#1a0716'; g.fillRect(-300, y + 62, 1700, 900); clouds(g, T + 4, y + 130, [[190, 20, 1.2], [520, 40, 1.3], [880, 20, 1.2]]); g.fillStyle = '#12050f'; g.fillRect(-300, y + 200, 1700, 900); clouds(g, T + 9, y + 270, [[40, 20, 1.3], [400, 50, 1.4], [800, 30, 1.4]]); g.fillRect(-300, y + 345, 1700, 900); }

// alone on the roof, the moon is tired, both close their eyes
function alone(g, t, c) {
  const T = c.T, k = ease((t - c.at(1.36)) / 1.0), bl = Math.max(0, 1 - Math.abs(t - 0.62) / 0.11), K = Math.max(k, bl), nod = ease((t - c.at(1.4)) / 1.1); night(g, T, { power: 1 - 0.45 * k, stars: 150 });
  cam(g, 540, lerp(1040, 1010, ease(t / 3)), lerp(1.0, 1.13, ease(t / 3.4)), () => {
    moonface(g, 620, 900, 330, K, T, { halo: 1 - 0.5 * k, a: 1 - 0.25 * k }); if (k > 0.9) zzz(g, 800, 810, t - c.at(2.4)); city(g, 1640, T, { seed: 19, h: 0.9, lit: 1 - 0.5 * k }); roof(g, 1640);
    const hd = lerp(-0.26, 0.2, nod), s = 1.42, f = figure(g, 'girl', { x: 330, y: 1642, s, T, wind: 0.42 + 0.08 * Math.sin(T), swing: 0.2, head: hd, hr: [lerp(470, 404, nod), lerp(1320, 1100, nod)], hl: [lerp(270, 330, nod), lerp(1330, 1120, nod)], late: [1] }); look(g, f, 'girl', s, 1, hd, K); f.arms[1](); const h = f.world([8, -395]); heart(g, ...h, 0.34 * nod * (1 + 0.14 * hit(T)), { fill: ROSE, stroke: P.gold, lw: 4, halo: 0.5 * nod });
    const r = rng(4); for (let i = 0; i < 26; i++) { const q = clamp((t - c.at(2.3) - 0.03 * i) / 1.0); if (q > 0 && q < 1) { const a = r() * TAU, d = 90 + 460 * out(q); spark(g, h[0] + Math.cos(a) * d, h[1] + Math.sin(a) * d * 1.1, 20 * (0.5 + r()) * (1 - q), { halo: 0.5 }); } }
  }); drift(g, T, 20, 3);
}
// star dust becomes him, he walks up to her on the clouds
function standing(g, t, c) {
  const T = c.T, up = ease(t / 1.3), on = ease((t - c.at(4.2)) / 0.75), go = ease((t - c.at(5.5)) / 1.0), tch = ease((t - c.at(6.25)) / 0.5); night(g, T, { y: 1000, stars: 150 });
  cam(g, 540, 1020, lerp(1.06, 1.0, up) + 0.14 * ease((t - c.at(5.7)) / 1.6), () => {
    moonface(g, 560, lerp(1260, 980, up), 410, 1, T, { f: 0.75, dy: -70 }); clouds(g, T, 800, [[40, -60, 0.8], [1010, 60, 0.9]]); ground(g, T, 1610);
    const bx = lerp(860, 706, go), by = 1640, ph = go * 2.5, mv = go > 0 && go < 1, s = 1.18, f0 = { x: bx, y: by, s, dir: -1, T, head: 0.06 + 0.04 * Math.sin(T * 1.6), feet: mv ? [0, 1].map((i) => { const a = (ph + i * 0.5) * TAU; return [Math.sin(a) * 40, -Math.max(0, Math.cos(a)) * 24]; }) : undefined, hr: mixp([bx - 90, 1330], [540, 1180], tch), late: [1] };
    glow(g, bx, 1230, 330, P.gold, 0.35 * on); let B; fade(g, on, (x) => { B = figure(x, 'boy', f0); look(x, B, 'boy', s, -1, f0.head, 0); });
    const r = rng(6), q = (t - c.at(3.62)) / 1.35; if (q > 0 && q < 1.25) for (let i = 0; i < 70; i++) { const a = r() * TAU, d = 260 + 620 * r(), px = (r() - 0.5) * 170, py = -700 + 690 * r(), k = ease(clamp(q * 1.25 - 0.3 * r())), x = lerp(bx + Math.cos(a) * d, bx + px, k), y = lerp(1250 + Math.sin(a) * d * 0.8, by + py, k); spark(g, x, y, 10 + 16 * r(), { a: clamp(q * 5) * clamp((1.25 - q) * 4), halo: 0.45, r: T + i }); }
    const hd = -0.13, f = figure(g, 'girl', { x: 300, y: 1642, s: 1.12, T, wind: 0.55, wear: DRESS, swing: 0.3, head: hd, hr: mixp(mixp([350, 1340], [420, 1230], on), [538, 1182], tch), hl: on > 0.5 && tch < 1 ? [lerp(236, 300, on * (1 - tch)), lerp(1340, 1150, on * (1 - tch))] : [236, 1340], late: [1] }); look(g, f, 'girl', 1.12, 1, hd, 0); f.arms[1](); if (on > 0.5) B.arms[1](); // his hand comes last
    const m = [539, 1180]; glow(g, ...m, 190, P.gold, 0.6 * tch); spark(g, ...m, 60 * tch * (1 + 0.3 * hit(T)), { r: T * 0.4 }); shower(g, ...m, t - c.at(6.7), { n: 34, v: 900, hearts: 0.6 });
  }); drift(g, T, 24, 5);
}
// forehead to forehead
function close(g, t, c) {
  const T = c.T, k = ease((t - c.at(8.38)) / 0.95), n = ease((t - 0.1) / 1.5); night(g, T, { y: 1000, stars: 130 });
  cam(g, 540, 1060, lerp(1.0, 1.1, ease(t / 3)), () => {
    moon(g, 540, 1010, 450 + 8 * hit(T)); clouds(g, T, 1400, [[30, 20, 1.0], [1060, -40, 1.1]]);
    const s1 = 2.3, s2 = 2.2, h1 = lerp(-0.1, 0.17, n), h2 = lerp(-0.05, 0.17, n), A = { x: lerp(250, 330, n), y: 1190 + 536 * s1, s: s1, T, r: 0.03 * n, wind: 0.6, wear: DRESS, head: h1, hr: [lerp(470, 548, n), lerp(1700, 1520, n)], late: [1] }, B = { x: lerp(840, 748, n), y: 1150 + 604 * s2, s: s2, dir: -1, T, r: 0.03 * n, head: h2, hr: [lerp(640, 556, n), lerp(1760, 1512, n)], late: [1] };
    const b = figure(g, 'boy', B); look(g, b, 'boy', s2, -1, h2, k); const a = figure(g, 'girl', A); look(g, a, 'girl', s1, 1, h1, k); a.arms[1](); b.arms[1](); glow(g, 552, 1516, 210, P.gold, 0.5 * n); spark(g, 552, 1516, 62 * n * (1 + 0.3 * hit(T)), { r: T * 0.4 }); const top = [540, 800]; heart(g, top[0], top[1] - 10 * Math.sin(T * 2), 0.8 * cue(t, c.at(9.3), 0.5, back) * (1 + 0.13 * hit(T)), { fill: ROSE, stroke: P.gold, lw: 5, halo: 0.5 }); shower(g, ...top, t - c.at(9.36), { n: 40, v: 1100, hearts: 0.6, life: 2 });
    for (let i = 0; i < 24; i++) { const a_ = i * TAU / 24 + T * 0.12; spark(g, 540 + Math.cos(a_) * 480, 1010 + Math.sin(a_) * 480, (14 + 9 * (i % 3)) * (0.4 + 0.6 * k) * (1 + 0.35 * Math.sin(T * 4 + i * 2)), { halo: 0.7 }); }
  }); drift(g, T, 26, 8, { hearts: 0.5 });
}
// pictures in the photos, about 400 wide, 0 is the middle. b: how much of him is there
function photo(g, n, T, b) {
  g.fillStyle = '#25051b'; g.fillRect(-230, -230, 460, 460); moon(g, n === 1 ? 70 : 0, -30, n === 2 ? 170 : 140, { halo: 0.4 }); const S = 0.56, Y = 190;
  if (n === 0) { city(g, Y, T, { seed: 9, h: 0.4, layers: 1, x0: -260, x1: 260 }); } if (n === 2) { for (const [x, y] of [[-170, 176], [170, 176], [0, 196]]) cloud(g, x, y, 0.62); }
  g.fillStyle = '#0a0610'; g.fillRect(-240, Y, 480, 90); line(g, [[-240, Y], [240, Y]], { lw: 4, glow: 8 });
  if (n === 0) { const u = [0, -104 + 3 * Math.sin(T * 2)]; fade(g, b, (x) => figure(x, 'boy', { x: 62, y: Y, s: 0.47, dir: -1, T, hr: [8, -40] })); figure(g, 'girl', { x: -62, y: Y, s: 0.5, T, wear: DRESS, wind: 0.3, head: -0.05, hr: [0, -34] }); at(g, 2, -32, () => { line(g, [[0, 0], [0, -116]], { color: P.gold, lw: 4, glow: 5 }); shape(g, 'M-150 -100 C-130 -142 -60 -156 0 -156 C60 -156 130 -142 150 -100 C125 -124 100 -124 75 -104 C50 -124 25 -124 0 -104 C-25 -124 -50 -124 -75 -104 C-100 -124 -125 -124 -150 -104 Z', { fill: ROSE, stroke: P.gold, lw: 4, glow: 8 }); }); const r = rng(3); for (let i = 0; i < 16; i++) { const x = -220 + 440 * r(), y = ((r() * 420 + T * 260) % 420) - 230; if (Math.abs(x) > 150 || y < -250) line(g, [[x, y], [x - 3, y + 22]], { color: P.rose, lw: 3, glow: 0, a: 0.8 }); } }
  if (n === 1) { const k = 0.5 + 0.5 * Math.sin(T * 2.2); fade(g, b, (x) => figure(x, 'boy', { x: 80, y: Y, s: 0.5, dir: -1, T, hr: [0, 22 - 10 * k], al: [-30, 120] })); figure(g, 'girl', { x: -78, y: Y, s: 0.5, T, wear: DRESS, wind: 0.6, head: -0.15, hr: [0, 22 - 10 * k] }); for (let i = 0; i < 4; i++) { const q = (T * 0.5 + i / 4) % 1; heart(g, 20 * Math.sin(q * 7 + i), -10 - 180 * q, 0.16 + 0.08 * (i % 2), { a: Math.sin(q * Math.PI), fill: i % 2 ? P.hot : P.gold }); } }
  if (n === 2) { let B; const w = 0.04 * sway(T), h = { x: 34, y: Y, s: S, dir: -1, T, r: 0.035 - w, head: 0.12, hr: [-66, 8], late: [1] }; fade(g, b, (x) => { B = figure(x, 'boy', { ...h, late: [] }); }); const A = figure(g, 'girl', { x: -46, y: Y, s: S * 0.97, T, r: 0.06 + w, wind: 0.5, wear: DRESS, head: 0.14, hl: [30, -30], hr: [58, -56], late: [0, 1] }); A.arms[1](); A.arms[0](); for (let i = 0; i < 7; i++) spark(g, -180 + i * 60, -170 + 34 * ((i * 3) % 4), 15 * (0.7 + 0.4 * Math.sin(T * 5 + i * 2)), { halo: 0.6 }); }
}
// photos on a string of lights
function used(g, t, c) {
  const T = c.T, gone = ease((t - c.at(14.05)) / 0.5); night(g, T, { y: 1100, stars: 120 });
  cam(g, 540, lerp(1040, 1070, ease(t / 4)), lerp(1.0, 1.07, ease(t / 4)), () => {
    const rope = (y, d) => (x) => y + d * (1 - ((x - 540) / 640) ** 2), R1 = rope(725, 80), R2 = rope(1222, 70); for (const [R, o] of [[R1, 0], [R2, 3]]) { const L = []; for (let x = -100; x <= 1180; x += 20) L.push([x, R(x)]); line(g, L, { color: P.gold, lw: 4, glow: 4 }); for (let i = 0; i < 11; i++) { const x = -20 + i * 112, y = R(x), on = 0.55 + 0.45 * Math.sin(T * 3.4 + i * 1.7 + o); line(g, [[x, y], [x, y + 16]], { color: P.gold, lw: 5, glow: 0 }); glow(g, x, y + 34, 70, i % 2 ? P.gold : P.hot, 0.55 * on); shape(g, `M${x - 9} ${y + 16} C${x - 22} ${y + 34} ${x - 10} ${y + 54} ${x} ${y + 56} C${x + 10} ${y + 54} ${x + 22} ${y + 34} ${x + 9} ${y + 16} Z`, { fill: i % 2 ? P.gold : P.hot, stroke: null, a: 0.45 + 0.55 * on }); } }
    for (const [x, R, s, r0, n, st] of [[282, R1, 0.98, -0.05, 0, 10.72], [800, R1, 0.98, 0.05, 1, 11.1], [540, R2, 1.12, -0.02, 2, 12.0]]) { const k = cue(t, c.at(st), 0.5, back), ta = t - c.at(st); if (k <= 0) continue; const sw = r0 + 0.03 * Math.sin(T * 1.7 + n * 2) + 0.16 * Math.exp(-Math.max(0, ta) * 2.2) * Math.sin(ta * 7), y = R(x); at(g, x, y, () => { shape(g, 'M-226 30 L226 30 L226 548 L-226 548 Z', { fill: '#ffdfe4', stroke: P.pink, lw: 5, glow: 18 }); g.save(); g.beginPath(); g.rect(-196, 58, 392, 392); g.clip(); g.translate(0, 254); photo(g, n, T, 1 - gone); g.restore(); shape(g, 'M-196 58 L196 58 L196 450 L-196 450 Z', { fill: null, lw: 2.5, glow: 0 }); heart(g, 0, 500, 0.27 * (1 + 0.2 * hit(T)), { fill: ROSE }); heart(g, -58, 502, 0.16, { fill: P.hot }); heart(g, 58, 502, 0.16, { fill: P.hot }); shape(g, 'M-13 -18 L13 -18 L10 56 L-10 56 Z', { fill: '#b9802c', stroke: P.gold, lw: 3, glow: 5 }); }, { s: s * clamp(k, 0.01, 1.2), r: sw }); }
    shower(g, 540, 1500, t - c.at(13.76), { n: 30, v: 900, hearts: 0.6 });
  }); drift(g, T, 20, 11);
}
// the dance, her hand goes through him
function realize(g, t, c) {
  const T = c.T, re = c.at(15.45), q = t - re, d = ease(q / 1.5), wake = cue(t, re, 0.22), sw = sway(T) * (1 - d); night(g, T, { y: 1000, power: 1 - 0.5 * d, stars: 150 });
  cam(g, 540, 1030, 1.06 + 0.08 * ease(q / 1.6) - 0.02 * Math.exp(-Math.max(0, q) * 4) * (q > 0), () => {
    moonface(g, 540, 930, 400, 1 - wake, T, { f: 0.66, dy: -200, mouth: q > 0 ? 'o' : 'smile', a: 1 - 0.3 * d, halo: 1 - 0.6 * d }); ground(g, T, 1610); const m = [548 + 26 * sw, 1170], thru = ease(q / 0.55), bk = ease((q - 0.9) / 0.6);
    const s = 1.18, bh = { x: 716, y: 1640, s, dir: -1, T, r: 0.05 * sw, head: 0.06, hr: q < 0 ? m : [lerp(m[0], 600, d), lerp(m[1], 1330, d)], hl: [790, 1360] }, hd = lerp(-0.08, 0.1, d); glow(g, 720, 1230, 300, P.hot, 0.25 * d);
    const f = figure(g, 'girl', { x: 330, y: 1642, s: 1.14, T, r: 0.05 * sw + 0.05 * thru - 0.06 * bk, wind: 0.5, wear: DRESS, swing: 0.3, head: hd, hr: q < 0 ? m : mixp(m, [lerp(744, 520, bk), lerp(1215, 1250, bk)], thru), hl: [lerp(250, 300, bk), lerp(1330, 1130, bk)], late: [1] }); look(g, f, 'girl', 1.14, 1, hd, 0);
    f.arms[1](); fade(g, q < 0 ? 1 : lerp(1, 0.42, ease(q / 0.5)), (x) => { const B = figure(x, 'boy', bh); look(x, B, 'boy', s, -1, 0.06, 0); }, q < 0 ? undefined : lerp(1760, 1330, d));
    if (q > 0) { const r = rng(14); for (let i = 0; i < 60; i++) { const st = r() * 1.3, l = q - st, x0 = 716 + 190 * (r() - 0.5), y0 = lerp(1640, 1360, st / 1.3) - 40 * r(); if (l > 0 && l < 1.3) spark(g, x0 + 60 * Math.sin(l * 2 + i), y0 - 250 * l, 20 * (1 - l / 1.3), { a: 1 - l / 1.3, halo: 0.5, r: T + i }); } for (let i = 0; i < 3; i++) { const u = clamp((q - 0.1 * i) / 0.8); if (u > 0 && u < 1) heart(g, 726, 1215, 0.3 + 2.4 * out(u), { fill: null, stroke: i % 2 ? P.gold : P.rose, lw: 6, a: 0.6 * (1 - u) }); } }
  }); drift(g, T, 16, 13);
}
// what is left of him is a small ghost
function justghost(g, t, c) {
  const T = c.T, pop = c.at(19.85), q = t - pop, G = cue(t, pop, 0.45, back), near = ease((t - c.at(17.6)) / 1.2), fl = 0.34 + 0.10 * Math.sin(T * 9) * Math.sin(T * 2.3); night(g, T, { y: 1000, power: 0.75, stars: 150 });
  cam(g, 540, 1030, lerp(1.0, 1.1, ease(t / 3.4)), () => {
    moonface(g, 540, 900, 380, 0.3, T, { f: 0.72, dy: -150, mouth: 'o', a: 0.85, halo: 0.6, look: 0.3 }); city(g, 1640, T, { seed: 33, h: 0.8, lit: 0.7 }); roof(g, 1640);
    const bx = 735, s = 1.18; if (q < 0.25) fade(g, fl * (1 - ease(q / 0.25)), (x) => { const B = figure(x, 'boy', { x: bx, y: 1640, s, dir: -1, T, head: 0.08, hr: [lerp(620, 590, near), lerp(1330, 1180, near)] }); look(x, B, 'boy', s, -1, 0.08, 0.35); }, 1610);
    const hd = lerp(0.05, -0.1, near), px = 30 * Math.sin(T * 4.4) * (t > c.at(18.3)) * (q < 0), f = figure(g, 'girl', { x: 300, y: 1642, s: 1.2, T, wind: 0.5, swing: 0.25, head: hd, hr: [lerp(430, 640, near) + px - 90 * ease(q / 0.5), lerp(1320, 1180, near) - 10 * ease(q / 0.5)], hl: [lerp(250, 330, ease(q / 0.5)), lerp(1340, 1130, ease(q / 0.5))], late: [1] }); look(g, f, 'girl', 1.2, 1, hd, 0); f.arms[1]();
    if (q < 0 && near > 0.9) for (let i = 0; i < 8; i++) { const u = (t * 1.6 + i / 8) % 1; spark(g, 655 + px + 90 * Math.cos(i * 2.4) * u, 1180 + 90 * Math.sin(i * 2.4) * u, 20 * (1 - u), { halo: 0.5 }); }
    if (G > 0) { const gh = ghost(g, { x: bx, y: 1560 + 16 * Math.sin(T * 2.3), s: 1.1 * clamp(G, 0.05, 1.2), dir: -1, T, a: 0.94, look: 0.7, mouth: 'o', blink: Math.sin(T * 2.1) > 0.97 ? 1 : 0.12, r: 0.04 * Math.sin(T * 1.8), hand: [lerp(620, 604, G) + 16 * Math.sin(T * 7), 1040 + 20 * Math.sin(T * 3)] }); glow(g, ...gh.chest, 300, P.hot, 0.2); shower(g, bx, 1250, q, { n: 40, v: 1100, hearts: 0.25, life: 1.7 }); }
  }); drift(g, T, 16, 15);
}
function jar(g, x, y, s, lid, fn) { at(g, x, y, () => { const d = 'M-112 -250 C-150 -232 -158 -200 -158 -168 L-158 -44 C-158 -12 -138 0 -108 0 L108 0 C138 0 158 -12 158 -44 L158 -168 C158 -200 150 -232 112 -250 L112 -284 L-112 -284 Z', p = new Path2D(d); g.save(); g.globalAlpha *= 0.55; g.fillStyle = '#2a0a20'; g.fill(p); g.restore(); g.save(); g.clip(p); fn(); g.restore(); shape(g, p, { fill: null, stroke: P.rose, lw: 4, glow: 16 }); line(g, [[-128, -176], [-130, -60]], { color: P.cream, lw: 9, glow: 0, a: 0.75 }); line(g, [[-118, -36], [-106, -26]], { color: P.cream, lw: 8, glow: 0, a: 0.6 }); at(g, 0, -284 - 260 * (1 - lid), () => { shape(g, 'M-128 0 L-128 -40 C-128 -50 -120 -54 -110 -54 L110 -54 C120 -54 128 -50 128 -40 L128 0 Z', { fill: '#b9802c', stroke: P.gold, lw: 5, glow: 12 }); for (let i = -3; i < 4; i++) line(g, [[i * 32, -44], [i * 32, -10]], { color: '#6b430f', lw: 4, glow: 0 }); }, { a: clamp(lid * 4), r: 0.5 * (1 - lid) }); line(g, [[-118, -262], [118, -262]], { color: ROSE, lw: 16, glow: 6 }); heart(g, 0, -262, 0.3, { fill: ROSE, stroke: P.gold, lw: 3 }); }, { s }); }
// he fits into a jar
function most(g, t, c) {
  const T = c.T, fly = ease((t - 0.1) / 1.25), lid = cue(t, c.at(22.7), 0.25, inn), sh = Math.exp(-Math.max(0, t - c.at(22.92)) * 6) * (t > c.at(22.92)), J = [552, 1266 + 5 * Math.sin(T * 1.6)]; night(g, T, { y: 1000, power: 0.85, stars: 170 });
  cam(g, 540, lerp(1030, 1080, ease(t / 3)), lerp(1.0, 1.16, ease(t / 3.6)), () => {
    moonface(g, 690, 900, 340, 0.25, T, { f: 0.8, dy: -130, a: 0.85, halo: 0.7, look: -0.3 }); city(g, 1640, T, { seed: 44, h: 0.8 }); roof(g, 1640); const s = 1.3, hd = lerp(-0.12, 0.12, fly);
    const f = figure(g, 'girl', { x: 282, y: 1642, s, T, wind: 0.4, swing: 0.2, head: hd, hl: [412, J[1] - 14], hr: [500, J[1] + 12], late: [0, 1] }); look(g, f, 'girl', s, 1, hd, 0.1); f.arms[0]();
    const sc = lerp(0.95, 0.39, fly), a = -2.6 * (1 - fly), G = [lerp(760, J[0], fly) + 70 * Math.sin(fly * 9) * (1 - fly), lerp(1260, J[1] - 16, fly) - 380 * Math.sin(fly * Math.PI) + 5 * Math.sin(T * 3)], gh = (x) => ghost(x, { x: G[0], y: G[1], s: sc, dir: -1, T, r: a * 0.16 * Math.sin(fly * 12) + 0.06 * Math.sin(T * 2), look: 0.5, blink: Math.sin(T * 2.1) > 0.97 ? 1 : 0, mouth: fly < 1 ? 'o' : 'smile', hand: fly > 0.95 ? [G[0] - 58, G[1] - 138 + 12 * Math.sin(T * 8) * (t > c.at(23))] : undefined });
    glow(g, J[0], J[1] - 130, 330, P.hot, 0.35 * fly); jar(g, J[0], J[1], 0.96 + 0.02 * sh, lid, () => {}); if (fly < 0.97) { for (let i = 1; i < 14; i++) { const u = clamp(fly - i * 0.018); spark(g, lerp(760, J[0], u) + 70 * Math.sin(u * 9) * (1 - u), lerp(1260, J[1], u) - 380 * Math.sin(u * Math.PI) - 120, 24 - i * 1.5, { a: (1 - i / 14) * clamp(fly * 5), halo: 0.5 }); } } gh(g); if (fly > 0.9) { at(g, ...J, () => { line(g, [[-128, -176], [-130, -60]], { color: P.cream, lw: 9, glow: 0, a: 0.6 }); }, { s: 0.96, a: ease((fly - 0.9) / 0.1) }); } f.arms[1]();
    for (let i = 0; i < 9; i++) { const q = (T * 0.35 + i / 9) % 1; spark(g, J[0] + 120 * Math.sin(i * 2.3 + T * 0.4), J[1] - 20 - 230 * q, 13 * Math.sin(q * Math.PI) * lid, { halo: 0.6 }); } shower(g, J[0], J[1] - 170, t - c.at(22.92), { n: 34, v: 900, hearts: 0.5 });
  }); drift(g, T, 18, 17);
}
/** Jigsaw piece around 0, side w. tabs: top, right, bottom, left, 1 out, -1 in, 0 flat. */
function piece(w, tabs) { const p = new Path2D(), h = w / 2; p.moveTo(-h, -h); tabs.forEach((k, i) => { const a = i * Math.PI / 2, P_ = (x, y) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)], B = (...q) => p.bezierCurveTo(...P_(q[0] * w, q[1] * w), ...P_(q[2] * w, q[3] * w), ...P_(q[4] * w, q[5] * w)); if (k) { const d = -0.5, u = -k; B(-0.2, d, -0.06, d, -0.08, d + 0.05 * u); B(-0.2, d + 0.25 * u, 0.2, d + 0.25 * u, 0.08, d + 0.05 * u); B(0.06, d, 0.2, d, 0.5, d); } else p.lineTo(...P_(h, -h)); }); p.closePath(); return p; }
// one single piece of him in her head
function mind(g, t, c) {
  const T = c.T, land = c.at(26.84), k = clamp((t - c.at(25.1)) / (26.84 - 25.1)), e = ease(k), on = cue(t, land, 0.3), q = t - land; night(g, T, { y: 1100, stars: 150 });
  cam(g, 540, 1040, lerp(1.0, 1.1, ease(t / 3.4)) + 0.015 * hit(T), () => {
    const C = [540, 1120]; moon(g, 540, 1080, 470, { a: 0.9 }); clouds(g, T, 1560, [[20, 40, 1.1], [1060, 10, 1.1]]); const s = 3.9, f = figure(g, 'girl', { x: 520, y: 1140 + 536 * s, s, T, wind: 0.5 + 0.05 * Math.sin(T), wear: DRESS, head: 0 });
    const R = 205; g.save(); g.beginPath(); g.arc(...C, R, 0, 7); g.fillStyle = '#16040f'; g.fill(); g.clip(); const gl = g.createRadialGradient(...C, 20, ...C, R); gl.addColorStop(0, '#5a0d36'); gl.addColorStop(1, '#1c0515'); g.fillStyle = gl; g.globalAlpha = 0.5 + 0.5 * on; g.fillRect(C[0] - R, C[1] - R, 2 * R, 2 * R); g.globalAlpha = 1;
    const w = 132, E = (i, j) => ((i + j) % 2 ? -1 : 1); for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const o = E(i, j), p = piece(w, [o, -o, o, -o]); at(g, C[0] + i * w, C[1] + j * w, () => { if (i || j) shape(g, p, { fill: null, stroke: P.pink, lw: 2.2, glow: 0, a: 0.42 + 0.2 * on }); else shape(g, p, { fill: '#0a0309', stroke: P.gold, lw: 3, glow: 10, a: 0.9 }); }); } g.restore(); g.beginPath(); g.arc(...C, R, 0, 7); g.strokeStyle = P.gold; g.lineWidth = 8; g.shadowColor = P.gold; g.shadowBlur = 16; g.stroke(); g.shadowBlur = 0; for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + T * 0.15; spark(g, C[0] + Math.cos(a) * (R + 4), C[1] + Math.sin(a) * (R + 4), (9 + 9 * (i % 2)) * (1 + 0.5 * on), { halo: 0.5 }); }
    const a0 = -0.6 + 2.6 * (1 - e), d = 430 * (1 - e), px = C[0] + Math.cos(a0) * d * 0.95, py = C[1] + 60 * (1 - e) + Math.sin(a0) * d, z = lerp(1.9, 1, ease((k - 0.55) / 0.45)) * (1 + 0.16 * Math.exp(-Math.max(0, q) * 7) * (q > 0)), show = cue(t, 0.0, 0.4, back); if (k < 1) for (let i = 1; i < 10; i++) spark(g, px + 30 * Math.sin(i * 2 + T * 3), py + 26 * i, 20 - i * 1.6, { a: (1 - i / 10) * 0.8, halo: 0.4 }); glow(g, px, py, 200 * z, P.gold, 0.3 + 0.35 * on);
    at(g, px, py, () => { const p = piece(w, [1, -1, 1, -1]); shape(g, p, { fill: '#7d0e34', stroke: P.gold, lw: 4, glow: 20 }); g.save(); g.clip(p); moon(g, 0, 0, 50, { halo: 0 }); ghost(g, { x: 0, y: 74, s: 0.225, dir: 1, T, look: 0, blink: Math.sin(T * 2.1) > 0.97 ? 1 : 0, hand: [30, -4 + 5 * Math.sin(T * 7)] }); g.restore(); shape(g, p, { fill: null, stroke: P.gold, lw: 2.2, glow: 0 }); }, { s: z * clamp(show, 0.01, 1.2), r: 0.9 * (1 - e) * Math.sin(k * 5 + 0.6) });
    shower(g, ...C, q, { n: 46, v: 1250, hearts: 0.5, life: 1.9 });
  }); drift(g, T, 20, 19);
}
// the moon falls asleep again, and there he is
function again(g, t, c) {
  const T = c.T, k = ease((t - c.at(29.36)) / 0.9), him = ease((t - c.at(29.9)) / 0.8), hold = ease((t - c.at(30.2)) / 0.8); night(g, T, { stars: 160, power: 1 - 0.2 * k });
  cam(g, 540, 1020, lerp(1.0, 1.14, ease(t / 3.3)), () => {
    moonface(g, 540, 930, 390, k, T, { f: 0.72, dy: -170 }); if (k > 0.9) zzz(g, 770, 850, t - c.at(30.25)); city(g, 1640, T, { seed: 19, h: 0.9 }); roof(g, 1640); glow(g, 560, 1230, 400, P.gold, 0.3 * him); const s = 1.2, r = rng(8);
    let B; const hb = 0.13 * hold, bo = { x: lerp(712, 640, hold), y: 1640, s: 1.2, dir: -1, T, r: 0.035 * hold, head: hb, hr: [lerp(590, 420, hold), lerp(1290, 1235, hold)] }; fade(g, 0.92 * him, (x) => { B = figure(x, 'boy', { ...bo, late: [1] }); look(x, B, 'boy', 1.2, -1, hb, k); });
    const hd = lerp(-0.2, 0.14, k), f = figure(g, 'girl', { x: lerp(430, 462, hold), y: 1642, s, T, r: 0.05 * hold, wind: 0.5, wear: him > 0.5 ? DRESS : P.ink, swing: 0.25, head: hd, hl: [lerp(360, 600, hold), lerp(1320, 1180, hold)], hr: [lerp(530, 650, hold), lerp(1320, 1120, hold)], late: [0, 1] }); look(g, f, 'girl', s, 1, hd, k); f.arms[1](); f.arms[0](); fade(g, 0.92 * him, () => B?.arms[1]());
    for (let i = 0; i < 40; i++) { const a = r() * TAU, u = clamp((t - c.at(29.75) - 0.5 * r()) / 0.8), d = 420 * (1 - ease(u)) + 30; if (u > 0 && u < 1) spark(g, 640 + Math.cos(a) * d, 1240 + Math.sin(a) * d * 1.2, 22 * Math.sin(u * Math.PI), { halo: 0.45 }); } shower(g, 540, 1180, t - c.at(30.6), { n: 40, v: 950, hearts: 0.7, life: 2 });
  }); drift(g, T, 26, 21, { hearts: 0.45 });
}

export default { title: 'closed eyes', style: 4, pages, scenes: [[0, alone], [3.55, standing], [7.62, close], [10.62, used], [14.62, realize], [17.3, justghost], [20.9, most], [24.62, mind], [28.3, again]] };
