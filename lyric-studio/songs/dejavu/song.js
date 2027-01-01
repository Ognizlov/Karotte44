// Style 4. The music box turns and the next girl holds his hand: the same love story again and again, one picture per line. Words (text.js) and sound are not in the repo.
import { clamp, lerp, out, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, night, moon, city, roof, shower, drift, figure, look, cloud, curtains, mod1, mix, blink, box, label } from '../../engine/moonlight.js';
import pages from './text.js';

const ROSE = '#e01f58', DRESS = '#c81b52', DIM = '#a81a48', WOOD = '#3b0f2c', BERRY = '#7a1546', PALE = '#ffe3e8', WINE = '#8d1240', DARK = '#1a0716', VIO = '#a06bff';
const lids = (T, o) => 0.05 + 0.95 * blink(T, o), sitY = (kind, y, s) => y + (kind === 'girl' ? 207 : 240) * s, SIT = [[40, -72], [48, -72]], BSIT = [[46, -84], [54, -84]];
const disc = (g, x, y, r, o) => { if (r > 0) shape(g, box(x - r, y - r, 2 * r, 2 * r, r), o); };
const beat = (T, v = 8) => Math.exp(-mod1((T - 0.08) / 0.4655) * 0.4655 * v), sway = (T) => Math.sin(Math.PI * (T - 0.08) / 0.4655);
let buf; // painted aside, then put down in one piece with a filter
function aside(g, fn, filter) { buf ??= new OffscreenCanvas(1080, 1920); const x = buf.getContext('2d'), m = g.getTransform(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, 1080, 1920); x.setTransform(m); x.save(); fn(x); x.restore(); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.filter = filter; g.drawImage(buf, 0, 0); g.restore(); }
// the girls: 0 the one who sings (pink), 1 the next one (violet), 2 the one after her (gold)
const TINT = ['', 'hue-rotate(-82deg) brightness(1.25)', 'hue-rotate(54deg) brightness(1.7)'];
function gal(g, who, o) { let A; const s = o.s ?? 1, paint = (x) => { A = figure(x, 'girl', { wear: DRESS, len: 0.85, wind: 0.14, ...o, late: [0, 1] }); look(x, A, 'girl', s, o.dir ?? 1, o.head ?? 0, o.lid ?? lids(o.T, 0.3 + who), o.r ?? 0); A.arms[0](); o.hold?.(x, A); A.arms[1](); }; if (who) aside(g, paint, TINT[who]); else paint(g); return A; }
function guy(g, o) { const s = o.s ?? 1, A = figure(g, 'boy', { ...o, late: [0, 1] }); look(g, A, 'boy', s, o.dir ?? 1, o.head ?? 0, o.lid ?? lids(o.T, 0.9), o.r ?? 0); A.arms[0](); o.hold?.(g, A); A.arms[1](); return A; }
const crossed = (x, y, s, d = 1) => ({ hr: [x - d * 34 * s, y - 352 * s], hl: [x + d * 36 * s, y - 330 * s] });
/** Speech bubble, its tip points to (tx, ty). */
function bubble(g, x, y, w, h, tx, ty, k, fn) { if (k <= 0) return; at(g, tx, ty, () => { const X = x - tx, Y = y - ty, q = X > 0 ? -1 : 1; shape(g, `M${X + q * w * 0.14} ${Y + h * 0.3} L0 0 L${X + q * w * 0.36} ${Y + h * 0.3} Z`, { fill: PALE, stroke: P.hot, lw: 5 }); shape(g, box(X - w / 2, Y - h / 2, w, h, 40), { fill: PALE, stroke: P.hot, lw: 5 }); shape(g, `M${X + q * w * 0.14} ${Y + h * 0.3} L${q * 6} ${-12} L${X + q * w * 0.36} ${Y + h * 0.3} Z`, { fill: PALE, stroke: null }); g.translate(X, Y); fn(); }, { s: k }); }
// ---- the music box: he stands still in the middle, the girls ride round on the rim. turn: thirds of a turn so far
const BX = 560, BY = 1640, slot = (i) => (160 + 120 * i) * TAU / 360;
function musicbox(g, T, turn, girls, { boy, moving = 0, poseB, poseC } = {}) {
  const rot = -turn * TAU / 3, w = sway(T), hop = 6 * beat(T, 6), ell = (rx, ry, y) => { const p = new Path2D(); p.ellipse(540, y, rx, ry, 0, 0, TAU); return p; };
  moon(g, 540, 1110, 400); city(g, 1700, T, { seed: 61, h: 0.8 }); g.fillStyle = '#0a0610'; g.fillRect(-300, 1700, 1700, 900); line(g, [[-300, 1700], [1400, 1700]], { lw: 6 });
  // box
  shape(g, 'M70 1640 L70 1850 C70 1936 330 1976 540 1976 C750 1976 1010 1936 1010 1850 L1010 1640 Z', { fill: BERRY, stroke: P.gold, lw: 7, glow: 20 }); for (let i = 0; i < 7; i++) { const a = Math.PI * (i + 0.5) / 7, x = 540 - 452 * Math.cos(a), y = 1752 + 112 * Math.sin(a); at(g, x, y, () => heart(g, 0, 0, 0.42, { fill: i % 2 ? P.gold : ROSE, stroke: i % 2 ? null : PALE, lw: 4 }), { sx: 0.35 + 0.65 * Math.sin(a) }); }
  shape(g, ell(470, 128, 1652), { fill: WINE, stroke: P.gold, lw: 7, glow: 14 }); shape(g, ell(428, 110, 1642), { fill: '#3a0f2c', stroke: P.hot, lw: 5, glow: 8 });
  for (let i = 0; i < 18; i++) { const a = rot + i * TAU / 18; disc(g, 540 + 449 * Math.cos(a), 1647 + 119 * Math.sin(a), 9, { fill: i % 3 ? P.gold : PALE, stroke: null }); } for (let i = 0; i < 6; i++) { const a = rot + i * TAU / 6; line(g, [[540 + 110 * Math.cos(a), 1642 + 28 * Math.sin(a)], [540 + 390 * Math.cos(a), 1642 + 99 * Math.sin(a)]], { color: DIM, lw: 6, glow: 0 }); }
  const hand = [BX - 142, BY - 318 + 12 * w], hold = 1 - clamp(moving * 2.2), draw = ([who, i]) => {
    const a = slot(i) + rot, c = Math.cos(a), sn = Math.sin(a), x0 = 540 + 318 * c, y = 1642 + 84 * sn - hop, s = 0.86 + 0.09 * sn, ph = mod1((i - turn) / 3) * 3, inA = clamp(1 - Math.min(ph, 3 - ph) * 2.5), nB = clamp(1 - Math.abs(ph - 1) * 2.5), nC = clamp(1 - Math.abs(ph - 2) * 2.5), x = x0 + (nB > 0 ? nB * (BX - x0) : 0) + 84 * nC, d0 = clamp((BX - 20 - x) / 90, -1, 1), dir = ph > 0.02 && ph < 1.5 ? 1 : Math.abs(d0) < 0.66 ? (d0 < 0 ? -0.66 : 0.66) : d0;
    const free = { hr: [x + dir * 74 * s, y - 262 * s], hl: [x - dir * 78 * s, y - 258 * s] }; let o = { x, y, s, dir, T, head: 0.03 * w, r: 0.03 * w, wind: 0.14 + 0.5 * moving, hr: mix(free.hr, hand, inA * hold), hl: free.hl }; if (nB > 0 && poseB) o = { ...o, ...poseB(o, nB) }; if (nC > 0 && poseC) o = { ...o, ...poseC(o, nC) }; return () => gal(g, who, o); };
  const L = girls.map((q) => [Math.sin(slot(q[1]) + rot), draw(q)]).sort((a, b) => a[0] - b[0]); for (const [z, f] of L) if (z < 0) f();
  const B = guy(g, { x: BX, y: BY + 16 - hop, s: 0.94, dir: -1, T, r: 0.03 * w, head: 0.05 + 0.04 * w, hr: mix([BX - 84, BY - 236], hand, hold), hl: [BX + 84, BY - 236 - hop], ...boy }); for (const [z, f] of L) if (z >= 0) f();
  return B;
}
// ---- 1: one turn of the music box, and somebody else holds his hand
function first(g, t, c) {
  const T = c.T, k = clamp((T - 1.5) / 0.62), turn = ease(k), mv = Math.sin(k * Math.PI), say = ease((T - 3.08) / 0.15), ask = cue(T, 2.45, 0.25, back); night(g, T, { stars: 120 });
  cam(g, 540, 1190, lerp(1.05, 1, ease(T / 1.2)) + 0.02 * mv, () => {
    const B = musicbox(g, T, turn, T > 1.5 ? [[0, 0], [1, 1]] : [[0, 0]], { moving: mv, boy: T > 3.05 ? { lid: 0.05 } : {}, poseC: (o, n) => { const A = crossed(o.x, o.y, o.s, -1); return { head: 0.05 - 0.1 * say, hl: mix(o.hl, A.hl, n), hr: mix(mix(o.hr, A.hr, n), [o.x - 150, o.y - 470], say) }; } });
    if (T < 1.7) heart(g, 404, 1030 + 8 * sway(T), 0.5 * (1 - clamp((T - 1.5) / 0.2)) + 0.05 * beat(T) * (T < 1.5 ? 1 : 0), { fill: ROSE, stroke: P.gold, lw: 5, halo: 0.5 }); else heart(g, 404, 1030 + 8 * sway(T), 0.5 * cue(T, 2.1, 0.25, back), { fill: ROSE, stroke: P.gold, lw: 5 });
    bubble(g, 800, 962, 250, 130, B.head[0] + 62, B.head[1] + 16, ask, () => { for (let i = 0; i < 3; i++) disc(g, -64 + i * 64, 4 - 12 * Math.max(0, Math.sin(T * 7 - i * 0.9)), 17, { fill: WINE, stroke: null }); });
  }); drift(g, T, 14, 2, { hearts: 0.4 });
}

// ---- 2: then and now, move for move
function cone(g, x, y, s, bite) { at(g, x, y, () => { shape(g, 'M-34 -6 L34 -6 L0 92 Z', { fill: '#c98a3a', stroke: P.gold, lw: 4 }); line(g, [[-20, 6], [10, 62]], { color: '#8a5a1c', lw: 4, glow: 0 }); line(g, [[20, 6], [-10, 62]], { color: '#8a5a1c', lw: 4, glow: 0 }); disc(g, 0, -34, 42, { fill: P.hot, stroke: PALE, lw: 4 }); if (bite < 1) disc(g, 0, -84, 32, { fill: PALE, stroke: P.rose, lw: 4 }); if (bite < 1) disc(g, 0, -122, 12, { fill: ROSE, stroke: P.hot, lw: 3 }); }, { s }); }
function same(g, t, c) {
  const T = c.T, hit = T - 5.48, lean = Math.sin(clamp((T - 4.75) / 0.5) * Math.PI), bite = T > 5.0 ? 1 : 0; night(g, T, { stars: 110 });
  cam(g, 540, 1190, 1 + (hit > 0 ? 0.03 * Math.exp(-hit * 7) : 0), () => {
    for (const q of [0, 1]) { const k = ease((T - 3.9 - 0.06 * q) / 0.3), x0 = q ? 552 : 44, off = (q ? 1 : -1) * 620 * (1 - k); g.save(); g.translate(off, 0); const F = box(x0, 916, 484, 850, 26); shape(g, F, { fill: '#14060f', stroke: q ? VIO : P.hot, lw: 9, glow: 22 }); g.save(); g.clip(F); g.translate(x0 + 242, 0); moon(g, 0, 1210, 190); city(g, 1600, T, { seed: 12, h: 0.55 }); g.fillStyle = '#0a0610'; g.fillRect(-300, 1600, 600, 300); line(g, [[-300, 1600], [300, 1600]], { lw: 5 });
      const s = 0.74, G = 1690, r = 0.07 * lean, cy = G - 350; guy(g, { x: 108, y: G, s, dir: -1, T, r, head: 0.05 + 0.08 * lean, hr: [26, cy + 66], hl: [166, G - 190] }); cone(g, 2, cy + 20, 0.72, bite); gal(g, q, { x: -106, y: G, s, T, r, head: 0.02 + 0.08 * lean, hr: [-22, cy + 62], hl: [-168, G - 180], lid: lean > 0.4 ? 1 : undefined });
      if (T > 5.0) heart(g, 0, 1130 - 60 * (T - 5), 0.5 * cue(T, 5.0, 0.25, back), { fill: ROSE, stroke: P.gold, lw: 5 }); g.restore(); shape(g, box(x0 + 132, 884, 220, 78, 16), { fill: q ? '#4a2f9e' : ROSE, stroke: PALE, lw: 5 }); label(g, q ? 'NOW' : 'THEN', x0 + 242, 926, 56); g.restore(); }
    if (hit > 0) at(g, 540, 1590, () => { shape(g, box(-215, -78, 430, 156, 18), { fill: '#16070f', stroke: P.gold, lw: 10, glow: 20 }); label(g, 'SAME!', 0, 6, 128, { fill: P.gold }); }, { r: -0.1, s: 1 + 1.1 * (1 - out(clamp(hit / 0.14))), a: clamp(hit / 0.05) });
  }); drift(g, T, 10, 5, { hearts: 0.3 });
}

// ---- 3 and 4: one of a kind, says the card. Then the camera moves on behind his back
function gem(g, x, y, s, T, { used = 0, r = 0 } = {}) { at(g, x, y, () => { heart(g, 0, 0, 1, { fill: ROSE, stroke: P.gold, lw: 9, halo: used ? 0 : 0.6 }); line(g, [[-64, -46], [-36, -66]], { color: PALE, lw: 11, glow: 0, a: 0.9 }); if (used) { at(g, 26, -4, () => { shape(g, box(-62, -19, 124, 38, 19), { fill: '#f0b98a', stroke: '#8a4a1c', lw: 3, glow: 0 }); shape(g, box(-20, -17, 40, 34, 4), { fill: '#ffe0c2', stroke: null }); }, { r: -0.6 }); } }, { s, r }); }
function reused(g, t, c) {
  const T = c.T, G = 1780, go = ease((T - 9.12) / 0.55), X = lerp(540, 1640, go), op = ease((T - 7.05) / 0.2), up = back(clamp((T - 7.12) / 0.4)), hit = T - 8.5; night(g, T, { stars: 130 }); cam(g, 540, 1190, 1, () => { moon(g, lerp(540, 300, go), 1120, 390); });
  cam(g, X, 1190, 1 + 0.05 * ease((T - 5.9) / 2.5) * (1 - go), () => {
    city(g, 1690, T, { seed: 29, h: 0.8, x1: 2500 }); g.fillStyle = '#0a0610'; g.fillRect(-200, 1690, 3000, 800); for (let i = 0; i < 15; i++) line(g, [[-60 + i * 190, 1570], [-60 + i * 190, 1690]], { lw: 4, glow: 5, a: 0.6 }); for (const y of [1570, 1630]) line(g, [[-200, y], [2800, y]], { lw: 4, glow: 5, a: 0.6 }); line(g, [[-200, 1690], [2800, 1690]], { lw: 6 }); for (let i = 1; i < 6; i++) line(g, [[-200, 1690 + 14 * i * i], [2800, 1690 + 14 * i * i]], { lw: 2.5, glow: 0, a: 0.35 });
    const s = 0.94, bx = 800, gx = 262, Bx = [560, G - 300], joy = ease((T - 7.1) / 0.25), hop = T > 7.2 && T < 9 ? 16 * beat(T, 5) : 0;
    guy(g, { x: bx, y: G, s, dir: -1, T, head: 0.05, hr: [Bx[0] + 74, Bx[1] + 16], hl: [bx + 84, G - 246] });
    gal(g, 1, { x: gx, y: G - hop, s, T, head: -0.02 - 0.12 * joy, hr: mix([gx + 70, G - 260], [gx + 92, G - 560 - hop], joy), hl: mix([gx - 76, G - 250], [gx - 88, G - 560 - hop], joy), wind: 0.14 + 0.2 * joy });
    // jewel box, lid opens to the back
    at(g, ...Bx, () => { const a = Math.max(0.05, op); shape(g, `M-84 -36 L84 -36 L${84 + 8 * a} ${-36 - 104 * a} L${-84 - 8 * a} ${-36 - 104 * a} Z`, { fill: WINE, stroke: P.gold, lw: 5 }); shape(g, box(-88, -40, 176, 92, 14), { fill: BERRY, stroke: P.gold, lw: 6 }); heart(g, 0, 10, 0.2, { fill: P.gold }); });
    const gy = lerp(Bx[1] - 50, 1080, up); if (op > 0.3) { for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + T * 0.5, d = 170 * up; line(g, [[Bx[0] - 20 + d * Math.cos(a), gy + d * Math.sin(a)], [Bx[0] - 20 + (d + 34 + 22 * beat(T)) * Math.cos(a), gy + (d + 34 + 22 * beat(T)) * Math.sin(a)]], { color: P.gold, lw: 9, a: clamp(up) }); } gem(g, Bx[0] - 20, gy, 1.02 * clamp(up, 0.1, 1.2) * (1 + 0.05 * beat(T)), T);
      const rb = cue(T, 7.5, 0.25, back); if (rb > 0) at(g, Bx[0] - 20, gy + 150, () => { shape(g, 'M-236 -34 L-176 -34 L-176 50 L-236 50 L-208 8 Z', { fill: WINE, stroke: P.gold, lw: 4 }); shape(g, 'M236 -34 L176 -34 L176 50 L236 50 L208 8 Z', { fill: WINE, stroke: P.gold, lw: 4 }); shape(g, box(-196, -46, 392, 84, 10), { fill: ROSE, stroke: P.gold, lw: 5 }); label(g, 'ONE OF A KIND', 0, 0, 58, { fill: P.cream }); }, { s: rb * 0.8 }); shower(g, Bx[0] - 20, gy, hit, { n: 46, v: 1500, hearts: 0.4, life: 1.2 }); }
    // behind him: the machine that turns old hearts into new ones
    const by = 1520, v = 210, ph = T * v; gal(g, 0, { x: 1330, y: G, s, T, head: 0.05 + 0.03 * sway(T), hl: [1268, by - 16], hr: T > 10.35 ? mix([1400, by - 16], [1452, G - 560], ease((T - 10.35) / 0.2)) : [1400, by - 16], lid: T > 10.5 && T < 10.9 ? 0.55 : undefined });
    at(g, 1690, 1090, () => { for (let i = 0; i < 3; i++) { g.save(); g.rotate(i * TAU / 3 + T * 1.5); g.strokeStyle = P.gold; g.lineWidth = 34; g.shadowColor = P.gold; g.shadowBlur = 14; g.beginPath(); g.arc(0, 0, 164, 0.2, 1.62); g.stroke(); g.shadowBlur = 0; at(g, 164 * Math.cos(1.62), 164 * Math.sin(1.62), () => shape(g, 'M0 -46 L62 0 L0 46 Z', { fill: P.gold, stroke: P.gold, lw: 3, glow: 0 }), { r: 1.62 + Math.PI / 2 }); g.restore(); } gem(g, 0, 6, 0.86 * (1 + 0.06 * beat(T)), T, { used: 1 }); }, { s: 1 });
    shape(g, box(1120, by, 900, 62, 31), { fill: WOOD, stroke: P.hot, lw: 6 }); for (let i = 0; i < 9; i++) { const x = 1156 + i * 104; disc(g, x, by + 31, 20, { fill: BERRY, stroke: P.rose, lw: 3, glow: 0 }); line(g, [[x - 14 * Math.cos(-T * 7), by + 31 - 14 * Math.sin(-T * 7)], [x + 14 * Math.cos(-T * 7), by + 31 + 14 * Math.sin(-T * 7)]], { color: P.rose, lw: 4, glow: 0 }); } for (const x of [1180, 1800]) shape(g, box(x - 16, by + 62, 32, G - by - 50, 4), { fill: WOOD, stroke: P.hot, lw: 5 });
    for (let i = 0; i < 6; i++) { const q = mod1(i / 6 - ph / 1260), x = 1030 + q * 1260; if (x > 1130 && x < 2050) { const gs = clamp((x - 1130) / 50); gem(g, x, by - 4 - 58 * gs, 0.66 * gs, T, { used: 1, r: 0.06 * Math.sin(T * 9 + i) }); at(g, x + 46, by - 42, () => { line(g, [[-18, -34], [0, 0]], { color: P.gold, lw: 4, glow: 0 }); shape(g, 'M-44 0 L0 -14 L44 0 L44 50 L-44 50 Z', { fill: PALE, stroke: P.gold, lw: 3, glow: 0 }); label(g, 'USED', 0, 25, 34, { fill: WINE }); }, { r: 0.12 * Math.sin(T * 5 + i), s: gs }); } }
    shape(g, box(1950, 1210, 420, G - 1200, 30), { fill: '#2a0a24', stroke: P.hot, lw: 8, glow: 18 }); shape(g, box(1936, by - 150, 46, 150, 10), { fill: DARK, stroke: P.gold, lw: 5 }); for (let i = 0; i < 3; i++) disc(g, 2040, 1300 + i * 66, 17, { fill: [P.gold, ROSE, P.rose][(i + Math.floor(T * 4)) % 3], stroke: PALE, lw: 3, glow: 8 });
  }); drift(g, T, 14, 7, { hearts: 0.3 });
}

// ---- 5: the tree with the carved heart was hers, and the flag says so
function place(g, t, c) {
  const T = c.T, hit = T - 13.6, plant = ease((T - 13.38) / 0.22), walk = ease((T - 12.6) / 0.5), sh = hit > 0 ? Math.exp(-hit * 6) : 0, G = 1740, glw = ease((T - 11.95) / 0.2) * (1 - 0.6 * ease((T - 12.9) / 0.3)), hill = (x) => 1700 - 60 * Math.cos((x - 560) / 420) ; night(g, T, { stars: 130 });
  cam(g, 540, 1190 + 8 * sh * Math.sin(T * 70), lerp(1.06, 1, ease((T - 11.3) / 0.8)) + 0.03 * sh, () => {
    moon(g, 540, 1120, 400); city(g, 1700, T, { seed: 88, h: 0.5 }); const H = new Path2D(); H.moveTo(-300, 2500); for (let x = -300; x <= 1400; x += 20) H.lineTo(x, hill(x)); H.lineTo(1400, 2500); H.closePath(); shape(g, H, { fill: '#1b0a1e', lw: 6, glow: 16 }); const r = rng(4); for (let i = 0; i < 26; i++) { const x = -20 + 1120 * r(), y = hill(x) + 60 + 260 * r(); line(g, [[x - 8, y - 16], [x, y], [x + 8, y - 18]], { color: DIM, lw: 4, glow: 0 }); }
    // tree
    const tx = 590, ty = hill(590) + 16; shape(g, `M${tx - 150} ${ty + 20} C${tx - 90} ${ty - 30} ${tx - 92} 1440 ${tx - 84} 1140 L${tx - 170} 960 L${tx + 190} 960 L${tx + 88} 1140 C${tx + 92} 1440 ${tx + 96} ${ty - 30} ${tx + 158} ${ty + 20} C${tx + 60} ${ty + 40} ${tx - 60} ${ty + 40} ${tx - 150} ${ty + 20} Z`, { fill: '#3a1228', lw: 6 }); for (const [x, q] of [[-40, 1], [46, -1]]) line(g, [[tx + x, 1420], [tx + x + q * 8, 1500], [tx + x, 1600]], { color: BERRY, lw: 6, glow: 0 });
    const sw = 5 * Math.sin(T * 1.6), crown = (L, col, edge) => { for (const k of [0, 1]) for (const [x, y, q] of L) { g.save(); if (!k) { g.shadowColor = edge; g.shadowBlur = 16; } g.fillStyle = k ? col : edge; g.beginPath(); g.arc(tx + x + sw, y, q + (k ? 0 : 6), 0, 7); g.fill(); g.restore(); } }; crown([[-360, 1010, 88], [-250, 920, 112], [-110, 870, 120], [60, 850, 128], [220, 890, 118], [350, 960, 100], [400, 1040, 70], [-220, 1040, 92], [-60, 1030, 100], [110, 1040, 96], [260, 1050, 92]], '#8d1747', P.pink); crown([[-230, 930, 56], [-170, 900, 50], [-280, 965, 40]], '#b3245c', P.hot); crown([[120, 900, 62], [190, 920, 50], [60, 925, 44]], '#b3245c', P.hot); crown([[-30, 1020, 40], [20, 1035, 34]], '#b3245c', P.hot);
    for (let i = 0; i < 12; i++) { const q = mod1(T * 0.22 + i * 0.381), x = tx - 440 + 880 * mod1(i * 0.618) + 40 * Math.sin(T * 2 + i); heart(g, x, lerp(1040, 1680, q), 0.13, { fill: P.rose, r: T * 2 + i, a: Math.sin(q * Math.PI) }); }
    heart(g, tx + 2, 1290, 0.84 * (1 + 0.14 * glw * beat(T)), { fill: '#16070f', stroke: P.gold, lw: 9 + 3 * glw, halo: 0.5 * glw }); label(g, 'ME', tx, 1262, 50, { fill: P.gold }); label(g, '+ YOU', tx, 1310, 42, { fill: P.gold });
    // the two on the blanket
    const sy = 1496, jump = 34 * (hit > 0 ? Math.sin(clamp(hit / 0.3) * Math.PI) : 0), wow = ease((T - 13.6) / 0.12), s = 0.74; for (const x of [728, 1040]) { line(g, [[x, sy - 130], [x, sy + 40]], { color: P.gold, lw: 11 }); line(g, [[x, sy + 50], [x, sy + 206]], { color: P.gold, lw: 13 }); } for (const y of [-126, -72]) shape(g, box(694, sy + y, 380, 30, 10), { fill: WOOD, stroke: P.gold, lw: 4 }); shape(g, box(684, sy + 34, 400, 28, 10), { fill: BERRY, stroke: P.gold, lw: 5 });
    guy(g, { x: 972, y: sitY('boy', sy + 34, s) - jump, s, dir: -1, T, head: 0.05 - 0.08 * wow, feet: BSIT, hr: mix([902, sy - 10], [886, sy - 190 - jump], wow), hl: mix([1034, sy + 20], [1064, sy - 200 - jump], wow), lid: wow ? 0.05 : undefined }); gal(g, 1, { x: 800, y: sitY('girl', sy + 34, s) - jump, s, dir: -1, T, head: lerp(-0.1, 0.02, wow), feet: SIT, hr: mix([752, sy + 14], [726, sy - 190 - jump], wow), hl: mix([852, sy + 4], [868, sy - 190 - jump], wow), wind: 0.1 });
    // she comes with the flag
    const gs = 0.94, gx = lerp(150, 214, walk), fx = gx + 112, gy = hill(gx) + 34, tip = lerp(hill(fx) - 96, hill(fx) + 30, plant), pole = (f) => tip - f; const point = ease((T - 11.9) / 0.2) * (1 - ease((T - 12.6) / 0.25)), dy = 126 * plant, hA = [fx, gy - 424 + dy], hB = [fx, gy - 344 + dy]; const flag = (x) => { line(x, [[fx, tip], [fx, tip - 800]], { color: P.gold, lw: 15, glow: 10 }); disc(x, fx, tip - 808, 17, { fill: PALE, stroke: P.gold, lw: 4 }); const F = new Path2D(); const w = (q) => 15 * Math.sin(q * 5 - T * 8) * q; F.moveTo(fx, tip - 790); for (let i = 0; i <= 14; i++) F.lineTo(fx + 250 * i / 14, tip - 790 + w(i / 14)); for (let i = 14; i >= 0; i--) F.lineTo(fx + 250 * i / 14, tip - 632 + w(i / 14)); F.closePath(); shape(x, F, { fill: ROSE, stroke: PALE, lw: 5 }); label(x, '1ST!', fx + 126, tip - 708 + w(0.5), 104, { fill: P.cream, r: 0.05 * Math.cos(2.5 - T * 8) }); };
    gal(g, 0, { x: gx, y: gy, s: gs, T, head: 0.02 - 0.08 * point, hr: mix(hA, [gx + 166, gy - 486], point), hl: hB, hold: (x) => flag(x), wind: 0.25 });
    if (hit > 0 && hit < 0.6) for (let i = 0; i < 9; i++) { const a = -Math.PI * (i + 0.5) / 9, d = (40 + 170 * out(hit / 0.6)) * (0.5 + 0.6 * mod1(i * 0.618)); disc(g, fx + d * Math.cos(a), hill(fx) + d * 0.55 * Math.sin(a) + 60 * hit, (7 + 9 * mod1(i * 0.37)) * (1 - hit / 0.6), { fill: P.rose, stroke: P.hot, lw: 3 }); }
  }); drift(g, T, 10, 9, { hearts: 0.3 });
}

// ---- 6: he reads her jokes from her own cards
function jokes(g, t, c) {
  const T = c.T, F = 1620, L = [[0, ['KNOCK', 'KNOCK!']], [15.35, ['WHO’S', 'THERE?']], [16.22, ['STILL', 'ME!']]], n = L.findLastIndex((q) => T >= q[0]), age = T - Math.max(14, L[n][0]), laugh = T > 14.9; g.fillStyle = '#0c0410'; g.fillRect(0, 0, 1080, 1920);
  cam(g, 540, 1190, lerp(1.0, 1.04, ease((T - 14) / 2.5)), () => {
    shape(g, box(-200, -100, 1480, F + 100, 0), { fill: '#22081c', stroke: null }); for (let i = -2; i < 14; i++) line(g, [[i * 100, -100], [i * 100, F]], { color: '#3a0f2c', lw: 5, glow: 0 }); moon(g, 560, 1180, 320); shape(g, box(-200, F, 1480, 900, 0), { fill: '#2c0c1e', lw: 7, stroke: P.hot, glow: 16 }); for (let i = 1; i < 5; i++) line(g, [[-200, F + i * 62], [1280, F + i * 62]], { color: WOOD, lw: 5, glow: 0 });
    g.save(); g.fillStyle = 'rgba(255,198,92,.13)'; g.beginPath(); g.moveTo(540, 300); g.lineTo(300, F + 30); g.lineTo(790, F + 30); g.closePath(); g.fill(); g.restore(); g.fillStyle = 'rgba(255,198,92,.2)'; g.beginPath(); g.ellipse(545, F + 34, 246, 30, 0, 0, 7); g.fill();
    g.save(); g.translate(540, 0); g.scale(1.06, 1.12); g.translate(-540, 0); curtains(g, T, 1, { inner: 462 }); g.restore();
    const s = 0.86, mx = 628, my = F - 430; line(g, [[mx, F + 20], [mx, my + 30]], { color: P.gold, lw: 11 }); line(g, [[mx - 54, F + 30], [mx, F + 8], [mx + 54, F + 30]], { color: P.gold, lw: 11 });
    guy(g, { x: 530, y: F + 34, s, T, head: -0.03 + 0.05 * Math.sin(T * 9), hr: [mx - 4, my + 62], hl: [430, F - 250 - 24 * Math.abs(Math.sin(T * 5))] }); shape(g, box(mx - 21, my - 32, 42, 62, 21), { fill: PALE, stroke: P.gold, lw: 5 }); for (const y of [-14, 2]) line(g, [[mx - 16, my + y], [mx + 16, my + y]], { color: DIM, lw: 4, glow: 0 });
    bubble(g, 770, 950, 320, 172, 604, F - 528, age < 0.2 ? cue(age, 0, 0.18, back) : 1, () => { label(g, L[n][1][0], 0, -36, 70, { fill: WINE }); label(g, L[n][1][1], 0, 40, 70, { fill: ROSE }); });
    // the next girl laughs on her stool
    const gs = 0.76, sh = laugh ? 7 * Math.sin(T * 26) : 0, seat = F - 76, gx = 872; shape(g, box(gx - 78, seat + 4, 156, 26, 13), { fill: BERRY, stroke: P.gold, lw: 5 }); for (const q of [-1, 1]) line(g, [[gx + q * 46, seat + 34], [gx + q * 62, F + 52]], { color: P.gold, lw: 10 }); gal(g, 1, { x: gx, y: sitY('girl', seat + 4, gs) + sh * 0.5, s: gs, dir: -1, T, head: laugh ? -0.16 + 0.05 * Math.sin(T * 26) : 0.04, feet: SIT, lid: laugh ? 0.95 : undefined, hr: laugh ? [gx - 26, seat - 176 + sh] : [gx - 56, seat - 30], hl: laugh ? [gx + 22, seat - 84 + sh] : [gx + 52, seat - 30], wind: 0.1 });
    if (laugh) for (let i = 0; i < 7; i++) { const q = (T - 14.9) * 1.25 - i * 0.28; if (q > 0 && q < 1) label(g, 'HA', gx + 20 + 104 * Math.sin(i * 2.3), lerp(1250, 1120, q) + 24 * Math.cos(i), 60 + 20 * (i % 2), { fill: i % 2 ? P.gold : '#c9a8ff', r: 0.25 * Math.sin(i * 1.9), a: Math.sin(q * Math.PI), stroke: '#16070f', lw: 12 }); }
    // she holds up the card, down in front of the stage
    const px = 214, py = 1890, ps = 0.98, cy = py - 690 - 8 * Math.abs(sway(T)), z = Math.max(0.04, Math.abs(Math.cos(clamp(age / 0.16) * Math.PI))) ; const fl = n && age < 0.16 ? z : 1; gal(g, 0, { x: px, y: py, s: ps, T, head: 0.03, hl: [px - 92, cy + 112], hr: [px + 92, cy + 112], wind: 0.1, hold: (x) => at(x, px, cy, () => { x.scale(fl, 1); shape(x, box(-158, -110, 316, 222, 14), { fill: PALE, stroke: ROSE, lw: 6, glow: 14 }); label(x, 'MY JOKES', 0, -80, 34, { fill: P.pink }); label(x, L[n][1][0], 0, -18, 78, { fill: DARK }); label(x, L[n][1][1], 0, 62, 78, { fill: DARK }); }) });
  }); drift(g, T, 8, 3, { hearts: 0.2 });
}

// ---- 7: her shadow is still there
function shadow(g, t, c) {
  const T = c.T, G = 1800, w = sway(T), hold = ease((T - 17.75) / 0.25), tap = ease((T - 18.55) / 0.2), wave = T > 18.75 ? Math.sin((T - 18.75) * 15) : 0, scare = ease((T - 19.15) / 0.15); night(g, T, { stars: 0 });
  cam(g, 540, 1190, lerp(1.07, 1, ease((T - 16.6) / 1.2)), () => {
    shape(g, box(-200, -100, 1480, 1800, 0), { fill: '#2a0c26', stroke: null }); for (let j = -6; j < 20; j++) { const y = 360 + j * 68; line(g, [[-200, y], [1280, y]], { color: '#45153a', lw: 4, glow: 0 }); for (let i = 0; i < 11; i++) { const x = -160 + i * 140 + (Math.abs(j) % 2) * 70; line(g, [[x, y], [x, y + 68]], { color: '#45153a', lw: 4, glow: 0 }); } }
    g.save(); g.fillStyle = '#b81f56'; g.beginPath(); g.arc(540, 1180, 440, 0, 7); g.fill(); g.strokeStyle = P.hot; g.lineWidth = 7; g.stroke(); g.clip(); g.fillStyle = 'rgba(90,10,45,.55)'; for (let j = 0; j < 20; j++) { const y = 360 + j * 68; g.fillRect(0, y, 1100, 4); for (let i = 0; i < 11; i++) g.fillRect(-160 + i * 140 + (j % 2) * 70, y, 4, 68); } g.restore();
    shape(g, box(-200, 1690, 1480, 900, 0), { fill: '#0e0612', lw: 6 }); const S = 1.12, SG = 1700, m = [540, SG - 380 + 18 * w]; g.save(); g.beginPath(); g.rect(-200, 300, 1480, 1387); g.clip();
    aside(g, (x) => { const A = figure(x, 'boy', { x: 690, y: SG, s: S, dir: -1, T, r: 0.04 * w, head: 0.08, hr: m, hl: [776, SG - 290], late: [0, 1] }); A.arms[0](); A.arms[1](); }, 'brightness(0.12)');
    gal(g, 0, { x: 404, y: SG, s: S, T, r: 0.04 * w, head: lerp(0.0, -0.08, tap), hr: m, hl: mix([310, SG - 290], [270 + 34 * wave, SG - 620], tap), wind: 0.22 }); g.restore();
    if (hold > 0) heart(g, 540, 940 + 6 * w, 0.62 * back(hold) * (1 + 0.1 * beat(T)), { fill: '#16070f', stroke: P.gold, lw: 7 });
    // the real two in front
    const s = 0.66, h = [548, G - 236 + 8 * w], j = 26 * Math.sin(clamp((T - 19.15) / 0.3) * Math.PI); guy(g, { x: 640, y: G + 40 - j, s, dir: -1, T, r: 0.04 * w, head: lerp(0.06, -0.14, scare), hr: h, hl: mix([696, G - 130], [712, G - 400], scare), lid: scare ? 0.05 : undefined }); gal(g, 1, { x: 458, y: G + 40, s, T, r: 0.04 * w, head: 0.02, hr: h, hl: [404, G - 130], lid: T > 17.9 ? 1 : undefined });
    if (scare > 0) label(g, '!', 742, G - 440, 130 * scare, { fill: P.gold, stroke: '#16070f', lw: 16, r: 0.12 });
    // lamp
    line(g, [[960, 1720], [960, 1040], [900, 980]], { color: P.pink, lw: 15 }); shape(g, 'M836 1000 L900 950 L944 1006 L872 1052 Z', { fill: WOOD, stroke: P.gold, lw: 5 }); disc(g, 862, 1030, 22, { fill: P.gold, stroke: '#fff3e2', lw: 4, glow: 20 });
  }); drift(g, T, 10, 6, { hearts: 0.4 });
}

// ---- 8: a picture in a picture in a picture
function mirror(g, t, c) {
  const T = c.T, Q = 0.4, p = (T - 20.05) * 1.25 + 0.16 * (1 - beat(T, 5)), fx = 540, fy = 1250, FR = box(50, 736, 980, 1070, 30); night(g, T, { stars: 90 });
  cam(g, 540, 1190, 1, () => {
    shape(g, FR, { fill: '#14060f', stroke: P.gold, lw: 11, glow: 20 }); g.save(); g.clip(FR);
    for (let n = Math.floor(p) - 1; n < p + 4; n++) { const z = Q ** (n - p) * 1.0, who = ((n % 2) + 2) % 2; if (z > 7) continue; g.save(); g.translate(fx, fy); g.scale(z, z); const F = box(-500, -560, 1000, 1010, 30); shape(g, F, { fill: '#14060f', stroke: who ? VIO : P.gold, lw: 17, glow: 14 }); g.clip(F); moon(g, 0, -170, 330); city(g, 330, T, { seed: 40, h: 0.6, x0: -600, x1: 600 }); g.fillStyle = '#0a0610'; g.fillRect(-600, 330, 1200, 300); line(g, [[-600, 330], [600, 330]], { lw: 6 });
      const s = 1.02, G = 410, w = sway(T); guy(g, { x: 352, y: G, s, dir: -1, T, head: 0.05 * w, hr: [212, 60], hl: [418, 130] }); gal(g, who, { x: -352, y: G, s, T, head: 0.05 * w, hr: [-212, 60], hl: [-424, 130] }); g.restore(); } g.restore();
  }); drift(g, T, 10, 12, { hearts: 0.3 });
}

// ---- 9: the photo booth knows better
function booth(g, t, c) {
  const T = c.T, hits = [22.78, 23.24, 23.7, 24.16], n = hits.filter((h) => T >= h).length, pose = Math.max(0, n - 1), last = hits[pose], u = T - last, strip = hits.reduce((a, h) => a + ease((T - h - 0.04) / 0.26), 0); night(g, T, { stars: 110 });
  const pair = (x, who, k, s, gy) => { const P4 = [{ gl: -0.1, bo: -0.06, h: [[0.78, -610], [-0.9, -260]] }, { gl: 0.16, bo: 0.14, h: [[0.3, -300], [-0.9, -260]] }, { gl: -0.14, bo: 0.12, h: [[0.9, -590], [-1.0, -590]] }, { gl: 0.06, bo: -0.14, h: [[1.15, -390], [-0.9, -260]] }][k]; guy(x, { x: 92 * s * 1.15, y: gy, s, dir: -1, T, head: P4.bo, r: -0.03, hr: [30 * s, gy - 300 * s], hl: [190 * s, gy + (k === 2 ? -570 : -240) * s], lid: k === 3 && !who ? 0.02 : 0.05 }); gal(x, who, { x: -92 * s * 1.15, y: gy, s, T, head: P4.gl, r: 0.03, hr: [(-92 * 1.15 + P4.h[0][0] * 110) * s, gy + P4.h[0][1] * s], hl: [(-92 * 1.15 + P4.h[1][0] * 110) * s, gy + P4.h[1][1] * s], lid: k === 1 ? 1 : 0.05, wind: 0.1, len: 0.6 }); };
  cam(g, 540, 1190, lerp(1, 1.03, ease((T - 22) / 3)), () => {
    moon(g, 620, 1080, 380); city(g, 1690, T, { seed: 17, h: 0.8 }); roof(g, 1690, { rail: 0 });
    // booth
    shape(g, box(44, 960, 560, 820, 26), { fill: BERRY, stroke: P.hot, lw: 9, glow: 20 }); shape(g, box(80, 900, 488, 104, 20), { fill: ROSE, stroke: P.gold, lw: 7 }); label(g, 'PHOTOS', 326, 955, 76); heart(g, 130, 952, 0.28, { fill: PALE }); heart(g, 462 + 60, 952, 0.28, { fill: PALE }); const win = box(90, 1046, 468, 480, 18); shape(g, win, { fill: '#3a0f2c', stroke: P.gold, lw: 7 }); g.save(); g.clip(win); g.translate(324, 0); glow(g, 0, 1300, 330, P.pink, 0.35); pair(g, 1, pose, 0.84, 1650); g.restore(); for (const q of [0, 1]) for (let i = 0; i < 3; i++) { const x = q ? 558 - i * 26 : 90 + i * 26; shape(g, `M${x - 16} 1046 C${x - 22} 1200 ${x - 8} 1380 ${x - 18} 1526 L${x + 18} 1526 C${x + 10} 1380 ${x + 22} 1200 ${x + 16} 1046 Z`, { fill: i % 2 ? WINE : DIM, stroke: P.hot, lw: 2.5, glow: 0 }); }
    for (let i = 0; i < 7; i++) { const on = n && u < 0.25; disc(g, 120 + i * 68, 1566, 13, { fill: on ? P.gold : WINE, stroke: P.gold, lw: 3, glow: on ? 18 : 0 }); } shape(g, box(110, 1606, 428, 128, 14), { fill: WINE, stroke: P.rose, lw: 4, glow: 0 }); label(g, '4 PICS  ·  1 LOVE', 324, 1672, 54, { fill: P.gold });
    // the strip comes out at the side
    const X = 806, W = 340, PH = 214, top = 936, len = 26 + strip * (PH + 16); g.save(); g.beginPath(); g.rect(600, top, 500, 1100); g.clip(); g.translate(X, top + len - (26 + 4 * (PH + 16))); if (strip > 0.01) { shape(g, box(-W / 2, 0, W, 26 + 4 * (PH + 16), 8), { fill: PALE, stroke: P.rose, lw: 4, glow: 10 }); for (let i = 0; i < 4; i++) { const k = 3 - i, y = 18 + i * (PH + 16); if (k >= n) continue; const B = box(-W / 2 + 20, y, W - 40, PH, 6); g.save(); shape(g, B, { fill: '#5a1238', stroke: WINE, lw: 3, glow: 0 }); g.clip(B); g.translate(0, y); pair(g, 0, k, 0.5, PH + 128); g.restore(); } } g.restore(); shape(g, box(594, 900, 432, 44, 14), { fill: BERRY, stroke: P.gold, lw: 6 });
    const q = cue(T, 24.62, 0.25, back); if (q > 0) { label(g, '?', 240, 826, 130 * q, { fill: '#d9c2ff', stroke: '#16070f', lw: 14, r: -0.15 }); label(g, '?', 410, 818, 130 * q, { fill: P.gold, stroke: '#16070f', lw: 14, r: 0.15 }); }
  }); drift(g, T, 12, 14, { hearts: 0.3 });
}

// ---- 10: everywhere the same girl
function echo(g, t, c) {
  const T = c.T, G = 1790, hits = [25.48, 25.98, 26.35], dz = ease((T - 26.3) / 0.3), w = sway(T); night(g, T, { stars: 120 });
  cam(g, 540, 1190, 1 + 0.03 * beat(T, 7), () => {
    moon(g, 540, 1130, 410); g.save(); g.beginPath(); g.arc(540, 1130, 408, 0, 7); g.clip(); g.translate(540, 1130); g.rotate(-T * 3); const L = []; for (let i = 0; i <= 260; i++) { const a = i * 0.1, d = 16.5 * a; L.push([d * Math.cos(a), d * Math.sin(a)]); } line(g, L, { color: '#7a0f38', lw: 34, glow: 0, a: 0.85 }); g.restore(); city(g, 1690, T, { seed: 70, h: 0.45 }); roof(g, 1690, { rail: 1 });
    for (let i = 2; i >= 0; i--) { const k = ease((T - hits[i] + 0.05) / 0.2); if (k <= 0) continue; for (const q of [-1, 1]) { const s = 0.9 - 0.13 * i, x0 = [0, 190, 330][i], x = 540 + q * lerp(x0, [196, 336, 456][i], k), y = G - 24 * i - 10 * beat(T, 6), up = q * w > 0 ? 1 : 0; gal(g, (i + (q > 0 ? 1 : 0)) % 3, { x, y, s, dir: q, T, r: 0.05 * w * q, head: 0.05 * w, hr: [x + q * 116 * s, y - lerp(250, 580, ease(0.5 + 1.2 * w)) * s], hl: [x - q * 112 * s, y - lerp(580, 250, ease(0.5 + 1.2 * w)) * s], lid: lids(T, 0.5) }); } } void 0;
    const B = guy(g, { x: 540, y: G + 20, s: 0.98, T, head: 0.1 * Math.sin(T * 5) * dz, r: 0.03 * Math.sin(T * 5) * dz, hl: mix([462, G - 240], [404, G - 566], dz), hr: mix([618, G - 240], [676, G - 566], dz), lid: 0.05 }); if (dz > 0) for (let i = 0; i < 5; i++) { const a = T * 5 + i * TAU / 5; spark(g, B.head[0] + 120 * Math.cos(a), B.head[1] - 104 + 26 * Math.sin(a), 34 * dz, {}); }
  }); drift(g, T, 12, 15, { hearts: 0.4 });
}

// ---- 11: it turns once more, and the two from before are friends now. The last turn leads back to the beginning
function again(g, t, c) {
  const T = c.T, k1 = clamp((T - 28.15) / 0.62), k2 = clamp((T - 29.92) / 0.5), turn = 1 + ease(k1) + ease(k2), mv = Math.sin(k1 * Math.PI) + Math.sin(k2 * Math.PI), five = ease((T - 29.05) / 0.2) * (1 - ease((T - 29.8) / 0.14)), C = [786, 1094]; night(g, T, { stars: 120 });
  cam(g, 540, 1190, 1 + 0.02 * mv + 0.05 * ease(k2), () => {
    musicbox(g, T, turn, T > 28.15 ? [[0, 0], [1, 1], [2, 2]] : [[0, 0], [1, 1]], { moving: clamp(mv), boy: T > 29.05 && T < 29.9 ? { lid: 0.05 } : {},
      poseB: (o) => T > 28.6 && T < 30.1 ? { x: o.x + 142 * five, hr: mix([o.x + 74 * o.s + 142 * five, o.y - 262 * o.s], C, five), hl: [o.x + 142 * five - 66, o.y - 226] } : {},
      poseC: (o, n) => { const A = crossed(o.x, o.y, o.s, -1); return { hl: mix(o.hl, A.hl, n), hr: mix(mix(o.hr, A.hr, n), C, five), head: 0.05 - 0.08 * five }; } });
    if (T > 29.24) shower(g, ...C, T - 29.24, { n: 26, v: 900, hearts: 0.6, life: 0.9 }); heart(g, 404, 1030 + 8 * sway(T), 0.5 * (1 - clamp(mv * 3)) + 0.05 * beat(T) * (mv < 0.1 ? 1 : 0), { fill: ROSE, stroke: P.gold, lw: 5, halo: mv < 0.1 ? 0.5 : 0 });
  }); drift(g, T, 14, 2, { hearts: 0.4 });
}

export default { title: 'dejavu', style: 4, pages, scenes: [[0, first], [3.95, same], [5.85, reused], [11.3, place], [13.98, jokes], [16.58, shadow], [20.08, mirror], [22.02, booth], [25.32, echo], [27.5, again]] };
