// Style 4. She sleeps on his chest, on the moon. Later he only has that night in a snow globe. Words (text.js) and sound are not in the repo.
import { clamp, lerp, out, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, night, moon, city, roof, shower, drift, figure, cloud, butterfly, fade, look, zzz } from '../../engine/moonlight.js';
import pages from './text.js';

const BEAT = 1.288, beat = (T) => ((T - 0.09) / BEAT % 1 + 1) % 1, hit = (T) => Math.exp(-5 * beat(T)) + 0.55 * Math.exp(-7 * ((beat(T) - 0.22 + 1) % 1)); // ba-dum
const ROSE = '#e01f58', DRESS = '#c81b52', M = [540, 1180], CH = [612, 1150];
// where the camera looks in the bed: [x, y, zoom]
const mixc = (a, b, k) => a.map((v, i) => (i === 2 ? Math.exp(lerp(Math.log(v), Math.log(b[i]), k)) : lerp(v, b[i], k)));
const WIDE = [540, 1110, 1.0], START = [560, 1040, 1.27], NEAR = [575, 985, 1.66], FACE = [585, 965, 1.7];

/** The two seen from above, the moon is their bed. lift: her head is still up; hold 0..1: he holds his breath; stop: everything stands still. */
function bed(g, T, { lift = 0, hold = 0, br = Math.sin(T * 1.62), wide = 0, pet = 0, K = 0, back: under } = {}) {
  for (const [x, y, s] of [[60, 930, 1.0], [1030, 1010, 1.05], [70, 1560, 1.1], [1010, 1600, 1.1]]) cloud(g, x + 10 * Math.sin(T * 0.5 + x), y, s);
  moon(g, ...M, 500 + 5 * hit(T) * (1 - hold)); for (const [x, y, s] of [[150, 1700, 1.05], [520, 1745, 1.3], [900, 1715, 1.1]]) cloud(g, x + 8 * Math.sin(T * 0.6 + x), y, s);
  at(g, 606, 880, () => { shape(g, 'M-196 -112 C-226 -138 -256 -112 -236 -82 C-216 -30 -216 30 -236 84 C-254 116 -226 140 -194 114 C-70 92 70 92 194 114 C226 140 254 116 236 84 C216 30 216 -30 236 -82 C256 -112 226 -138 196 -112 C70 -92 -70 -92 -196 -112 Z', { fill: '#ffccd7', stroke: P.pink, lw: 5, glow: 16 }); line(g, [[-186, -96], [-150, -66]], { lw: 4, glow: 0, a: 0.6 }); line(g, [[186, -96], [150, -66]], { lw: 4, glow: 0, a: 0.6 }); line(g, [[-186, 98], [-152, 70]], { lw: 4, glow: 0, a: 0.6 }); line(g, [[186, 98], [152, 70]], { lw: 4, glow: 0, a: 0.6 }); }, { r: 0.03 });
  under?.();
  const up = 7 * br * (1 - hold) + 9 * hold, sh = hold * 2.2 * Math.sin(T * 47), bs = 1.14, hb = lerp(-0.17, -0.1, hold), gs = 1.08, gr = 0.37, ht = [lerp(700, 690, lift), 1218 - up];
  const B = figure(g, 'boy', { x: 612 + sh, y: 1606, s: bs, T, head: hb, bob: -up, hl: [lerp(470, 452, pet) + 10 * Math.sin(T * 2.2) * pet, 1254 - up - 30 * Math.sin(T * 2.2) * pet], hr: [716, 1226 - up], late: [0, 1] });
  const bl = Math.abs(((T + 0.4) % 2.9) - 1.4) < 0.07 && !wide ? 1 : 0; look(g, B, 'boy', bs, 1, hb, lerp(lerp(0.3, 0, K), -0.3, wide) * (1 - bl) + bl);
  if (hold > 0.01) for (const q of [-1, 1]) { const [hx, hy] = B.head, x = hx + 12 + q * 53, y = hy + 48; shape(g, new Path2D(`M${x - 21 * hold} ${y} a${21 * hold} ${18 * hold} 0 1 0 ${42 * hold} 0 a${21 * hold} ${18 * hold} 0 1 0 ${-42 * hold} 0 Z`), { fill: '#ff8fab', stroke: P.pink, lw: 3, glow: 4 }); }
  const gx = 392 - 26 * lift, gy = 1668 - up - 34 * lift, hg = lerp(0.3, 0.05, lift), A = figure(g, 'girl', { x: gx, y: gy, s: gs, T: T * 0.5, r: gr, wind: 0.16, swing: 0.1, wear: DRESS, head: hg, hl: [400, 1440], hr: ht, late: [1], necklace: 0 }); look(g, A, 'girl', gs, 1, hg, 1 - 0.75 * clamp(lift * 1.4), 0.37);
  // blanket with small hearts
  const by = 1392 - up * 0.5, w = (x) => 9 * Math.sin(x * 0.013 + T * 1.3), top = [], N = 24, bx = (i) => 196 + 688 * i / N; for (let i = 0; i <= N; i++) top.push([bx(i), by + w(bx(i)) - 26 * Math.exp(-(((bx(i) - 560) / 190) ** 2))]);
  const edge = (o) => top.map(([x, y], i) => `${i ? 'L' : 'M'}${x} ${y + o}`).join(' '), low = (x) => 1664 + 10 * Math.sin(x * 0.02 + 1), d = `${edge(0)} C892 1480 896 1560 890 ${low(884)} C740 ${low(740) + 26} 340 ${low(340) + 26} 190 ${low(196)} C184 1560 188 1480 196 ${top[0][1]} Z`, p = new Path2D(d);
  shape(g, p, { fill: '#7d0e34', stroke: P.pink, lw: 5, glow: 16 }); g.save(); g.clip(p); for (let j = 0; j < 3; j++) for (let i = 0; i < 9; i++) heart(g, 214 + i * 84 + (j % 2) * 42, by + 118 + j * 62 + w(i * 80), 0.17, { fill: (i + j) % 3 ? '#b8204f' : P.gold, r: 0.2 * Math.sin(i * 3 + j) }); g.fillStyle = '#ffb9c9'; g.fill(new Path2D(`${edge(0)} ${[...top].reverse().map(([x, y]) => `L${x} ${y + 62}`).join(' ')} Z`)); g.restore(); line(g, top.map(([x, y]) => [x, y + 62]), { lw: 4, glow: 0 }); line(g, top.map(([x, y]) => [x, y + 48]), { lw: 2.5, glow: 0, dash: [12, 12], a: 0.7 });
  B.arms[1](); A.arms[1](); B.arms[0](); return { A, B, up };
}
const beats = (g, T, a = 1) => { for (let i = 0; i < 3; i++) { const q = (beat(T) + i) / 3; heart(g, CH[0], CH[1], 0.5 + 3.4 * q, { fill: null, stroke: i % 2 ? P.gold : P.cream, lw: 6, a: a * 0.65 * (1 - q) * clamp(q * 8) }); } };
const rising = (g, T, a = 1, n = 7) => { for (let i = 0; i < n; i++) { const q = (T * 0.28 + i / n) % 1; heart(g, CH[0] + 176 + 46 * Math.sin(q * 6 + i * 2), CH[1] - 30 - 420 * q, 0.17 + 0.09 * (i % 3), { a: a * Math.sin(q * Math.PI), fill: i % 3 ? ROSE : P.gold, stroke: i % 3 ? P.rose : null, lw: 3 }); } };

const view1 = (T) => mixc(mixc(START, WIDE, ease(T / 1.0)), NEAR, ease((T - 1.5) / 1.5));
/** first line, also seen through the glass */
function world1(g, T) { const lift = 1 - ease((T - 0.45) / 0.95), on = cue(T, 2.56, 0.5); bed(g, T, { lift: T < 0.45 ? ease(T / 0.4) : lift, pet: ease((T - 3.0) / 0.8), K: 0.3, back: () => { beats(g, T, on); rising(g, T, on, 6); shower(g, ...CH, T - 2.56, { n: 34, v: 900, hearts: 0.8, life: 1.7 }); } }); zzz(g, 430, 1060, T - 2.0, 0.62); }
function laying(g, t, c) { night(g, c.T, { stars: 150 }); cam(g, ...view1(c.T), () => world1(g, c.T)); drift(g, c.T, 20, 3, { hearts: 0.5 }); }

// third line: he does not dare to breathe
const view3 = (T) => mixc(mixc(mixc(WIDE, START, 0.4), FACE, ease((T - 10.5) / 1.3)), START, ease((T - 13.06) / 0.48));
function world3(g, T) {
  const s = 12.24, hold = cue(T, 12.0, 0.5, back) * (1 - ease((T - 13.25) / 0.29)), wide = ease((T - 11.2) / 0.25) * (1 - ease((T - 13.25) / 0.25)), F = T < 12.9 ? T : 12.9 + (T - 12.9) * 0.08, { B } = bed(g, lerp(T, F, 1), { hold: clamp(hold, 0, 1.15), wide, K: 0.3, back: () => { rising(g, F, 1, 6); beats(g, F, 0.9 * (1 - hold)); } }), m = [B.head[0] - 6, B.head[1] + 34];
  zzz(g, 430, 1060, T - 2, 0.62);
  // the air he draws in
  for (let i = 0; i < 9; i++) { const q = clamp((T - 11.3 - 0.075 * i) / 0.62); if (q > 0 && q < 1) { const a = -2.5 + 0.55 * i, d = 250 * (1 - ease(q)) + 24; at(g, m[0] + Math.cos(a) * d, m[1] - 20 + Math.sin(a) * d * 0.75, () => { g.fillStyle = P.cream; g.beginPath(); for (const [x, y, v] of [[-16, 4, 11], [0, -3, 15], [17, 4, 10]]) { g.moveTo(x + v, y); g.arc(x, y, v, 0, 7); } g.fill(); }, { s: 1.1 * (1 - 0.6 * q), a: 0.85 * Math.sin(q * Math.PI) }); } }
  if (wide > 0) for (let i = 0; i < 3; i++) { const q = ((T - 11.25) * 0.8 + i / 3) % 1, sx = i === 1 ? -1 : 1, x = B.head[0] + sx * (88 + 30 * q), y = B.head[1] - 46 + 26 * i + 46 * q * q; at(g, x, y, () => shape(g, 'M0 -17 C9 -4 12 3 12 9 C12 17 6 21 0 21 C-6 21 -12 17 -12 9 C-12 3 -9 -4 0 -17 Z', { fill: '#ff9fc0', stroke: P.cream, lw: 2, glow: 6 }), { a: wide * Math.sin(Math.PI * q), r: -0.3 * sx }); }
  // a butterfly chooses this moment to land on his curls
  const l = ease((T - 10.7) / 1.5), bx = lerp(930, B.head[0] + 30, l) + 50 * Math.sin(T * 5) * (1 - l), by = lerp(760, B.head[1] - 96, l) - 90 * Math.sin(l * Math.PI); if (T > 9.9) butterfly(g, bx, by, 0.72, l < 1 ? T : 12.2 + 0.05 * Math.sin(T * 3), { r: 0.25 - 0.1 * l, color: P.gold });
}
function scared(g, t, c) { const T = c.T, F = T < 12.9 ? T : 12.9 + (T - 12.9) * 0.08; night(g, F, { stars: 150 }); cam(g, ...view3(T), () => world3(g, T)); drift(g, F, 20, 3, { hearts: 0.5 }); }

// second line: that night is in a snow globe, the camera comes out of it and goes in again
const Q = 0.235, R = 236, GL = [540, 1236];
function remember(g, t, c) {
  const T = c.T, o = ease((T - c.from) / 1.45), i = ease((T - 8.75) / 1.5), first = T < 7.6, k = first ? o : 1 - i, V = first ? view1(T) : view3(T), zin = V[2] / Q, z = Math.exp(lerp(Math.log(zin), Math.log(1.0 + 0.05 * ease((T - 6) / 2.6)), k)), f = [GL[0] + Q * (V[0] - M[0]), GL[1] + Q * (V[1] - M[1])], e = clamp((1 / z - 1 / zin) / (1 / 1.05 - 1 / zin)), cx = lerp(f[0], 540, e), cy = lerp(f[1], 1060, e);
  const sk = Math.exp(-Math.max(0, T - 6.4) * 2.6) * Math.sin((T - 6.4) * 19) * 0.24 * (T > 6.4), cheer = cue(T, 6.82, 0.5), sw = 1 + 2.2 * Math.exp(-Math.max(0, T - 6.4) * 0.8) * (T > 6.4);
  night(g, T, { stars: 150, power: 0.8 });
  cam(g, cx, cy, z, () => {
    let B; const s = 1.95, hd = 0.03 * Math.sin(T * 1.3); if (z < 6) { moon(g, 540, 940, 400, { a: 0.75, halo: 0.7 }); city(g, 1700, T, { seed: 19, h: 1.0, lit: 0.8 }); if (cheer > 0) for (let n = 0; n < 6; n++) { const q = ((T - 6.82) * 0.4 + n / 6) % 1; heart(g, GL[0] + 300 * Math.cos(n * 2.2) * (0.7 + 0.5 * q), GL[1] - 130 - 360 * q, 0.2 + 0.1 * (n % 3), { a: cheer * (1 - ease((T - 8.5) / 0.5)) * Math.sin(q * Math.PI), fill: n % 2 ? ROSE : P.gold, stroke: n % 2 ? P.rose : null, lw: 3 }); } B = figure(g, 'boy', { x: 540, y: 880 + 604 * s, s, T, head: hd, hl: [GL[0] - 196, GL[1] + 244], hr: [GL[0] + 196, GL[1] + 244], bob: 3 * Math.sin(T * 1.6) }); look(g, B, 'boy', s, 1, hd, Math.abs(((T + 0.9) % 2.3) - 1.1) < 0.07 ? 1 : 0.28); }
    if (z < 6) { const y = GL[1] + 312; g.fillStyle = '#16060f'; g.fillRect(-400, y, 1900, 900); line(g, [[-400, y], [1500, y]], { lw: 6, glow: 16 }); line(g, [[-400, y + 52], [1500, y + 52]], { lw: 4, glow: 6 }); for (let j = 0; j < 5; j++) { if (j) line(g, [[-400, y + 52 + j * 74], [1500, y + 52 + j * 74]], { lw: 2.5, glow: 0, a: 0.4 }); for (let i = -3; i < 10; i++) line(g, [[i * 150 + (j % 2) * 75, y + 52 + j * 74], [i * 150 + (j % 2) * 75, y + 126 + j * 74]], { lw: 2.5, glow: 0, a: 0.4 }); } }
    glow(g, ...GL, 520, P.hot, 0.35 + 0.25 * cheer); g.save(); g.translate(GL[0], GL[1] + 300); g.rotate(sk); g.translate(-GL[0], -GL[1] - 300);
    shape(g, `M${GL[0] - 150} ${GL[1] + 168} L${GL[0] + 150} ${GL[1] + 168} L${GL[0] + 190} ${GL[1] + 292} C${GL[0] + 192} ${GL[1] + 306} ${GL[0] + 182} ${GL[1] + 312} ${GL[0] + 170} ${GL[1] + 312} L${GL[0] - 170} ${GL[1] + 312} C${GL[0] - 182} ${GL[1] + 312} ${GL[0] - 192} ${GL[1] + 306} ${GL[0] - 190} ${GL[1] + 292} Z`, { fill: '#8d5a14', stroke: P.gold, lw: 5, glow: 12 }); heart(g, GL[0], GL[1] + 248, 0.42 * (1 + 0.16 * hit(T)), { fill: ROSE, stroke: P.gold, lw: 4 }); for (const q of [-1, 1]) spark(g, GL[0] + q * 96, GL[1] + 250, 20 + 8 * hit(T), { halo: 0.5 });
    g.save(); g.beginPath(); g.arc(...GL, R, 0, 7); g.clip(); const m = g.getTransform(); g.setTransform(1, 0, 0, 1, 0, 0); night(g, T, { stars: 150 }); g.setTransform(m);
    g.save(); g.translate(...GL); g.scale(Q, Q); g.translate(-M[0], -M[1]); (first ? world1 : world3)(g, T); g.restore();
    const r = rng(12), far = clamp((1.9 - Math.log(z)) / 1.2); for (let n = 0; n < 70; n++) { const a = r() * TAU, d = R * Math.sqrt(r()) * 0.95, sp = 14 + 26 * r(), y0 = (r() * 2 * R + (T * sp + (sw > 1 ? 40 * sw : 0) * r())) % (2 * R) - R, x = GL[0] + Math.cos(a) * d + 30 * (sw - 1) * Math.sin(T * 7 + n), y = GL[1] + y0; spark(g, x, y, 5 + 7 * r(), { a: 0.9 * far, halo: 0, r: T + n }); } g.restore();
    const gl = clamp((2.6 - Math.log(z)) / 1.2); g.save(); g.globalAlpha *= gl; g.strokeStyle = P.rose; g.lineWidth = 7; g.shadowColor = P.pink; g.shadowBlur = 20; g.beginPath(); g.arc(...GL, R, 0, 7); g.stroke(); g.shadowBlur = 0; g.strokeStyle = P.cream; g.lineCap = 'round'; g.lineWidth = 11; g.globalAlpha *= 0.85; g.beginPath(); g.arc(...GL, R - 26, Math.PI * 1.08, Math.PI * 1.32); g.stroke(); g.beginPath(); g.arc(...GL, R - 26, Math.PI * 1.37, Math.PI * 1.41); g.stroke(); g.lineWidth = 7; g.globalAlpha *= 0.6; g.beginPath(); g.arc(...GL, R - 24, Math.PI * 0.12, Math.PI * 0.26); g.stroke(); g.restore(); g.restore();
    if (B) for (const q of [-1, 1]) at(g, GL[0] + q * 186, GL[1] + 246, () => shape(g, 'M-34 -36 C-8 -46 34 -40 44 -16 C52 10 34 38 6 40 C-14 42 -30 40 -36 34 Z', { lw: 5 }), { sx: -q, r: 0.9 * sk }); shower(g, GL[0], GL[1] - 120, T - 6.82, { n: 44, v: 1050, hearts: 0.7, life: 2 });
  }); drift(g, T, 20, 3, { hearts: 0.5 });
}
const FROM = 4.75;
export default { title: 'on my chest', style: 4, pages, scenes: [[0, laying], [FROM, (g, t, c) => remember(g, t, { ...c, from: FROM })], [10.3, scared]] };
