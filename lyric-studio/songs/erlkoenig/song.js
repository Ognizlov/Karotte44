// "Erlkönig", ballad by Johann Wolfgang von Goethe (1782), free to use. Shortened.
import {
  W, H, HZ, C, clamp, lerp, out, inn, smooth, back, cue, mix, rng, at, poly, rect, circle, haze, type,
  sky, ground, dust, rain, rays, burst, shock, streaks, flash, hud, person, bust, crown,
} from '../../engine/lib.js';
import { shake, path, line, dimmed, bolt, smoke, spot } from '../../engine/parts.js';
import { moon } from '../stahl/song.js';

const K = '#58e6a0', DK = '#1d4a38'; // the king and his forest

const mouth = (o) => (o ? (g) => { g.beginPath(); g.ellipse(0, 96, 34, 6 + 44 * o, 0, 0, 7); g.fillStyle = '#1a0205'; g.fill(); g.strokeStyle = C.white; g.lineWidth = 6; g.stroke(); } : 0);

/** Bare trees; `off` scrolls them. */
function trees(g, off, seed, h0, col, { n = 9, gap = 210, lw = 5, fill = '#06070a' } = {}) {
  const r = rng(seed), L = n * gap;
  for (let i = 0; i < n; i++) {
    const x = ((((i * gap + r() * 90 - off) % L) + L) % L) - 250, h = h0 * (0.75 + r() * 0.5), b = r() < 0.5 ? -1 : 1, w = h * 0.045;
    const twig = (x0, y0, a, len, d) => { const x1 = x0 + Math.sin(a) * len, y1 = y0 - Math.cos(a) * len; line(g, [[x0, y0], [x1, y1]], col, d * 2.4 + 2); if (d > 0) { twig(x1, y1, a - 0.5, len * 0.66, d - 1); twig(x1, y1, a + 0.45, len * 0.6, d - 1); } };
    twig(x, HZ - h * 0.55, b * 0.55, h * 0.24, 2); twig(x, HZ - h * 0.72, -b * 0.6, h * 0.2, 2); twig(x + b * w * 0.4, HZ - h * 0.93, b * 0.12, h * 0.16, 2);
    poly(g, [[x - w * 1.5, HZ + 6], [x - w * 0.7, HZ - h * 0.45], [x - w * 0.3 + b * 8, HZ - h], [x + w * 0.3 + b * 8, HZ - h], [x + w * 0.8, HZ - h * 0.45], [x + w * 1.7, HZ + 6]], { fill, stroke: col, lw });
  }
}

/** Galloping horse, y = hooves, facing right. */
function horse(g, x, y, s, ph, color = C.red, { stand = 0, eye = C.white } = {}) {
  const P = ph * 6.283, amp = 1 - stand, lift = amp * 16 * Math.sin(P), rock = amp * 0.05 * Math.cos(P);
  const leg = (hx, hy, o, hind) => { const a = amp * 0.85 * Math.sin(P + o), b = a + (hind ? -1 : 1) * amp * (0.35 + 0.6 * Math.max(0, Math.cos(P + o))) * (hind ? 1 : -1), k = [hx + Math.sin(a) * 104, hy + Math.cos(a) * 104]; return [[hx, hy], k, [k[0] + Math.sin(b) * 106, k[1] + Math.cos(b) * 106]]; };
  const far = [leg(-128, -196, 0.5, 1), leg(118, -196, 2.7, 0)], near = [leg(-146, -200, 0, 1), leg(134, -200, 2.1, 0)];
  const body = 'M-176 -250 C-120 -296 40 -286 96 -300 C150 -350 176 -420 218 -452 L232 -490 L252 -456 C290 -440 322 -392 344 -368 C350 -346 330 -334 312 -340 C284 -352 262 -362 240 -360 C222 -320 206 -240 168 -196 C120 -156 -60 -160 -110 -166 C-170 -170 -204 -206 -176 -250 Z';
  at(g, x, y - lift, () => {
    const tail = [[-172, -246]]; for (let i = 1; i < 6; i++) tail.push([-172 - i * 44 * (1 - 0.6 * stand), -246 + (stand ? i * 34 : i * 8) + 16 * Math.sin(P * 1.0 + i * 0.9)]);
    const all = (grow, c) => { for (const l of [...far, ...near]) { line(g, l.slice(0, 2), c, 36 + grow); line(g, l.slice(1), c, 22 + grow); line(g, [l[2], [l[2][0] + 13, l[2][1] + 4]], c, 24 + grow); } line(g, tail, c, 26 + grow); path(g, body, { fill: c, stroke: c, lw: 4 + grow }); };
    all(14, color); all(0, C.ink);
    for (const l of near) { line(g, l.slice(0, 2), dimmed(color), 40); line(g, l.slice(0, 2), C.ink, 34); }
    for (let i = 0; i < 7; i++) { const f = i / 6, mx = lerp(104, 222, f), my = lerp(-306, -460, f); line(g, [[mx, my], [mx - 46, my - 8 + 10 * Math.sin(P + i)], [mx - 84, my + 14 + 14 * Math.sin(P + i * 1.3)]], color, 8); }
    haze(g, 270, -412, 40, eye, 0.9); circle(g, 270, -412, 7, { fill: eye });
  }, { s, r: rock });
  return lift * s;
}

/** Father and child on the horse. */
function riders(g, x, y, s, ph, { fast = 1, kid = 1, stand = 0, childEye = C.ice, wrap = 1, hc = C.red } = {}) {
  const lift = horse(g, x, y, s, ph, hc, { stand }), P = ph * 6.283, sy = y - 292 * s - lift, wv = (i) => 18 * Math.sin(P + i) * fast;
  poly(g, [[x - 30 * s, sy - 215 * s], [x - 200 * s, sy - (150 + wv(1)) * s], [x - 390 * s, sy - (130 + wv(2) * 2) * s], [x - 330 * s, sy - (70 + wv(3)) * s], [x - 380 * s, sy + (0 + wv(4)) * s], [x - 160 * s, sy + 20 * s], [x - 20 * s, sy - 10 * s]].map(([a, b]) => (stand ? [x + (a - x) * 0.35, b] : [a, b])), { fill: '#1c0509', stroke: C.red, lw: 6 });
  person(g, { x: x - 20 * s, y: sy, h: 510 * s, color: C.red, side: true, pose: { sit: 0, lean: 12 + 12 * fast, head: -8 * fast, lL: [74, -30], lR: [70, -34], aL: [66, 92], aR: [66, 92] } });
  if (kid) { person(g, { x: x + 62 * s, y: sy - 14 * s, h: 330 * s, color: C.ice, side: true, eyes: childEye, pose: { sit: 0, lean: 2 + 8 * fast, head: 0, lL: [66, 0], lR: [60, -4], aL: [30, 60], aR: [40, 70] } }); if (wrap) { const a = [[x + 6 * s, sy - 150 * s], [x + 74 * s, sy - 86 * s], [x + 142 * s, sy - 100 * s]]; line(g, a, C.red, 52 * s); line(g, a, C.ink, 40 * s); } }
}

/** The Erlking: bust in the mist with branches for a crown. */
function king(g, x, y, s, T, { a = 1, glow = 1, reach = 0, open = 0 } = {}) {
  g.save(); g.globalAlpha *= a; haze(g, x, y - 100 * s, 620 * s, K, 0.35 * glow);
  at(g, x, y, () => { for (const q of [-1, 1]) for (const [dx, h, b] of [[60, 250, 0.2], [110, 200, 0.55], [22, 200, 0.05]]) { const x1 = q * (dx + h * b), y1 = -290 - h + 8 * Math.sin(T * 2 + dx); line(g, [[q * dx * 0.7, -220], [q * (dx + h * b * 0.4), -290 - h * 0.4], [x1, y1]], K, 12); line(g, [[q * (dx + h * b * 0.4), -290 - h * 0.4], [q * (dx + h * b * 0.4 + 54), -330 - h * 0.6]], K, 8); } }, { s });
  bust(g, x, y, s, { color: K, eye: C.gold, glow, open: mouth(open) }); at(g, x, y, () => crown(g, 0, -236, 0.62), { s });
  if (reach) for (const q of [-1, 1]) { const hx = x + q * lerp(520, 150, reach) * s, hy = y + lerp(620, 330, reach) * s; line(g, [[x + q * 560 * s, y + 700 * s], [hx, hy]], K, 74 * s); line(g, [[x + q * 560 * s, y + 700 * s], [hx, hy]], C.ink, 58 * s); for (let i = 0; i < 5; i++) { const f = -q * 0.9 + (i - 2) * 0.33, L = (i === 4 ? 90 : 150) * s; line(g, [[hx, hy], [hx + Math.sin(f) * L * 0.55 - q * 8, hy - Math.cos(f) * L * 0.55], [hx + Math.sin(f + 0.25 * Math.sin(T * 5 + i) - q * 0.4) * L, hy - Math.cos(f) * L]], K, 13 * s); } }
  g.restore();
}
const mist = (g, T, a = 0.3, col = '#a9c4d8', y0 = 900) => { const r = rng(31); for (let i = 0; i < 16; i++) { const x = ((r() * 1800 + T * (50 + r() * 130)) % 1800) - 360; g.save(); g.translate(x, y0 + r() * 560); g.scale(2.6, 0.7); haze(g, 0, 0, 130 + r() * 130, col, a); g.restore(); } };
const night = (g, c, col = C.ice, power = 0.35) => { sky(g, col, c.T, { ring: false, power }); };
const GAL = 2.4; // gallops per second, close to the hoof beat

// 1
function ride(g, t, c) { night(g, c); g.save(); g.translate(60, 40); moon(g, 760, c.T); g.restore(); trees(g, t * 260, 4, 700, '#22335c', { lw: 3 }); ground(g, C.ice, c.T, { speed: 4 }); riders(g, lerp(-260, 640, out(clamp(t / 1.5))), HZ + 60, 1.0, c.T * GAL); trees(g, t * 1500, 9, 1150, DK, { n: 5, gap: 760, lw: 6 }); streaks(g, c.T, '#9db8ff', { v: 2600, a: 0.4 }); rain(g, c.T, '#9db8ff', 60, 0.3); hud(g, t - 0.2, 'UHRZEIT', '03:12', C.ice, { y: 1660 }); }
function windy(g, t, c) { const hit = c.w(c.n - 1); night(g, c, C.ice, 0.3); for (let i = 0; i < 9; i++) { g.beginPath(); for (let q = 0; q <= 40; q++) { const x = -80 + q * 31, y = 640 + i * 88 + 46 * Math.sin(q * 0.23 + i * 1.7 - c.T * 9); q ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = i % 3 ? '#22335c' : '#6f8fd6'; g.lineWidth = 5; g.stroke(); } trees(g, t * 420, 12, 820, '#2b4a7a', { n: 6, gap: 330 }); ground(g, C.ice, c.T, { speed: 5 }); riders(g, 480, HZ + 70, 1.12, c.T * GAL); bolt(g, 830, 380, 1300, t - hit, 5); flash(g, t - hit, 0.55, '#cfe0ff'); rain(g, c.T, '#9db8ff', 110, 0.5); }
// 2
function father(g, t, c) { night(g, c, C.red, 0.45); rays(g, 540, 900, C.red, c.T, { a: 0.25 }); trees(g, t * 500, 3, 900, '#3d1420', { n: 6, gap: 330 }); const b = 14 * Math.sin(c.T * GAL * 6.28); bust(g, 540, 1030 + b, 1.02, { color: C.red, eye: C.white, glow: 0.8 }); flash(g, t - c.w(3), 0.3, C.red); streaks(g, c.T, C.red, { v: 2400, a: 0.4 }); rain(g, c.T, '#ff9aa6', 60, 0.3); }
function child(g, t, c) { const k = cue(t, 0, 0.5); night(g, c, C.ice, 0.4); const b = 12 * Math.sin(c.T * GAL * 6.28); bust(g, 540, 940 + b, 1.35, { color: C.red, eye: C.red, glow: 0.35 }); haze(g, 540, 1240 + b, 420, C.ice, 0.55 * k); bust(g, 540, 1330 + b, 0.68, { color: C.ice, eye: C.white, glow: 0.9 }); rain(g, c.T, '#9db8ff', 70, 0.35); dust(g, c.T, C.ice, 40); }
// 3
function arm(g, t, c) { const k = cue(t, c.w(c.n - 1) - 0.2, 0.35), b = 10 * Math.sin(c.T * GAL * 6.28); night(g, c, C.red, 0.35); trees(g, t * 380, 8, 900, '#3d1420', { n: 6, gap: 340 }); bust(g, 540, 960 + b, 1.35, { color: C.red, eye: C.white, glow: 0.5 }); bust(g, 540, 1350 + b, 0.68, { color: C.ice, eye: C.white, glow: 0.8 }); for (const q of [-1, 1]) { const p = [[540 + q * 700, 1420], [540 + q * lerp(560, 330, k), 1660 + b], [540 + q * lerp(420, -30, k), lerp(1720, 1560 + q * 40, k) + b]]; line(g, p, C.red, 170); line(g, p, C.ink, 152); circle(g, ...p[2], 78, { fill: C.ink, stroke: C.red, lw: 9 }); } if (k > 0.5) haze(g, 540, 1300, 460, '#ff9410', 0.35 * k); shock(g, 540, 1560, t - c.w(c.n - 1), C.gold, { r: 600 }); rain(g, c.T, '#ff9aa6', 60, 0.3); }
// 4
function warm(g, t, c) { const hit = c.w(c.n - 1), k = cue(t, hit - 0.1, 0.3); night(g, c, mix(C.ice, C.gold, k), 0.4); trees(g, t * 420, 6, 780, '#22335c', { n: 7, gap: 280 }); ground(g, C.ice, c.T, { speed: 5 }); haze(g, 600, 960, 330 + 230 * k, '#ff9410', 0.3 + 0.5 * k); circle(g, 590, 960, 390 * k + 1, { stroke: C.gold, lw: 7 }); riders(g, 500, HZ + 80, 1.22, c.T * GAL); rain(g, c.T, '#9db8ff', 90, 0.4); hud(g, t - 0.2, 'KÖRPERWÄRME', k > 0.5 ? '36,8 °C' : '35,1 °C', C.gold, { y: 1680 }); }
// 5
function hides(g, t, c) { const hit = c.w(c.n - 1), k = cue(t, c.w(4) - 0.1, 0.4), b = 8 * Math.sin(c.T * GAL * 6.28); night(g, c, C.ice, 0.3); trees(g, t * 200, 15, 900, DK, { n: 6, gap: 330 }); haze(g, 540, 1080, 540, C.ice, 0.4); bust(g, 540, 1040 + b, 1.05, { color: C.ice, eye: C.white, glow: 1 - 0.7 * k }); for (const q of [-1, 1]) { const x = 540 + q * lerp(420, 78, k), y = lerp(1500, 1075, k) + b, p = [[540 + q * 480, 1700], [x + q * 90, y + 250], [x, y]]; line(g, p, C.ice, 116); line(g, p, C.ink, 100); for (let i = 0; i < 4; i++) { const f = [[x - 45 + i * 30, y + 10], [x - 48 + i * 32, y - 120]]; line(g, f, C.ice, 38); line(g, f, C.ink, 26); } } flash(g, t - hit, 0.25, C.ice); for (const [x, y] of [[130, 760], [950, 860], [90, 1130], [985, 1180]]) { const o = cue(t, 0.8 + x / 1200, 0.2); if (o) for (const q of [-1, 1]) { haze(g, x + q * 26, y, 50, K, 0.8 * o); poly(g, [[x + q * 12, y + 5], [x + q * 40, y - 12], [x + q * 34, y + 8]], { fill: K }); } } mist(g, c.T, 0.14, K, 1200); }
// 6
function sees(g, t, c) { const k = cue(t, c.w(4) - 0.1, 0.6); night(g, c, K, 0.25 + 0.3 * k); trees(g, 40, 21, 1050, DK, { n: 7, gap: 240 }); king(g, 540, lerp(1240, 1010, k), 0.95, c.T, { a: k, glow: 0.4 + 0.8 * k }); trees(g, 440, 5, 900, '#2c6b50', { n: 4, gap: 860, lw: 6 }); ground(g, K, c.T, { grid: false }); mist(g, c.T, 0.2, K, 1080); person(g, { x: 540, y: HZ + 300, h: 430, color: C.ice, back: true, eyes: null, pose: { aR: [lerp(10, 128, cue(t, 0.1, 0.25)), lerp(4, 140, cue(t, 0.1, 0.25))], aL: [-12, -4] } }); flash(g, t - c.w(4), 0.25, K); }
// 7
function regal(g, t, c) { const h1 = c.w(3), h2 = c.w(5), k = cue(t, h1 - 0.12, 0.25, back), q = cue(t, h2 - 0.2, 0.6); night(g, c, K, 0.5); rays(g, 540, 880, K, c.T, { a: 0.3, n: 16 }); king(g, 540, 1080, 1.05, c.T, { glow: 1.1 }); for (let i = 0; i < 9; i++) { g.beginPath(); for (let j = 0; j <= 30; j++) { const f = j / 30, x = 540 + (i - 4) * 26 * (1 + 3.4 * f) + 130 * f * Math.sin(f * 5 - c.T * 3 + i), y = 1330 + 560 * f * q; j ? g.lineTo(x, y) : g.moveTo(x, y); } if (q > 0.02) g.strokeStyle = i % 2 ? K : '#2c6b50'; g.lineWidth = 9 - i % 3 * 2; if (q > 0.02) g.stroke(); }  shock(g, 540, 700, t - h1, C.gold, { r: 700 }); if (k) { haze(g, 540, 800, 260, C.gold, 0.4 * clamp(k)); } flash(g, t - h1, 0.35, C.gold); mist(g, c.T, 0.16, K, 1300); dust(g, c.T, K, 80, { up: 160 }); }
// 8
function fog(g, t, c) { const hit = c.w(c.n - 1), k = cue(t, hit - 0.35, 0.7, smooth); night(g, c, '#7f9ab8', 0.35); trees(g, t * 60, 21, 1000, '#2b3a4c', { n: 7, gap: 240 }); king(g, 540, 1010 + 60 * k, 0.95 + 0.25 * k, c.T, { a: 0.6 * (1 - k), glow: 0.5 }); mist(g, c.T * 2.2, 0.2 + 0.25 * k, '#b9cede', 640); ground(g, '#7f9ab8', c.T, { grid: false }); person(g, { x: 700, y: HZ + 250, h: 640, color: C.red, back: true, eyes: null, pose: { aL: [-96, -104], aR: [16, 26] } }); person(g, { x: 850, y: HZ + 250, h: 360, color: C.ice, back: true, eyes: null, pose: { aL: [-30, -60] } }); hud(g, t - 0.2, 'SICHTWEITE', k > 0.5 ? '4 M' : '40 M', '#b9cede', { y: 1740 }); }
// 9
function pull(g, t, c) { const j = shake(t, c.w(1), 16) + shake(t, c.w(3), 26); night(g, c, C.ice, 0.35); trees(g, t * 480, 7, 900, DK, { n: 6, gap: 330 }); at(g, j, 0, () => { bust(g, 700, 960, 1.25, { color: C.red, eye: C.white, glow: 0.5 }); bust(g, 330, 1330, 0.85, { color: C.ice, eye: C.white, glow: 1.1, open: mouth(0.8) }); }); for (const i of [1, 3]) { shock(g, 330, 1240, t - c.w(i), C.ice, { r: 620 }); flash(g, t - c.w(i), 0.25, C.ice); } rain(g, c.T, '#9db8ff', 80, 0.4); mist(g, c.T, 0.14, K, 1400); }
function listen(g, t, c) { night(g, c, K, 0.4); king(g, 300, 900, 1.0, c.T, { glow: 0.8, open: 0.3 + 0.3 * Math.sin(c.T * 14) }); for (let i = 0; i < 6; i++) { const f = (t * 1.1 + i / 6) % 1; g.globalAlpha = (1 - f) * Math.min(1, t * 5); g.beginPath(); g.arc(400, 900, 120 + 560 * f, 0.1, 1.25); g.strokeStyle = K; g.lineWidth = 12 * (1 - f) + 3; g.stroke(); g.globalAlpha = 1; } bust(g, 800, 1400, 0.85, { color: C.ice, eye: C.white, glow: 0.9 }); mist(g, c.T, 0.2, K, 1200); hud(g, t - 0.1, 'STIMMEN', '1', K, { y: 1770 }); }
// 10
function whisper(g, t, c) { night(g, c, K, 0.45); trees(g, 0, 21, 1100, DK, { n: 7, gap: 240 }); const k = smooth(clamp(t / 1.6)); king(g, 540, 960, 1.05, c.T, { glow: 1, reach: k, open: 0.25 + 0.25 * Math.sin(c.T * 12) }); bust(g, 540, 1600, 0.62, { color: C.ice, eye: C.white, glow: 0.8 }); mist(g, c.T, 0.18, K, 1300); dust(g, c.T, K, 90, { up: 120 }); }
function promise(g, t, c) { const k = cue(t, 0, 0.4, back), hit = c.w(c.n - 1); night(g, c, C.gold, 0.45); rays(g, 540, 1050, C.gold, c.T, { a: 0.4 * k, n: 16 }); const p = [[-400, 1720], [250, 1430], [540, 1330]]; line(g, p, K, 190); line(g, p, C.ink, 170); for (let i = 0; i < 5; i++) { const f = -0.75 + i * 0.4, L = i ? 330 : 230; const q = [[540, 1330], [540 + Math.sin(f) * L * 0.6, 1330 - Math.cos(f) * L * 0.35], [540 + Math.sin(f) * L + 40, 1330 - Math.cos(f) * L * 0.75 - 20]]; line(g, q, K, 62); line(g, q, C.ink, 46); } const r = rng(17); for (let i = 0; i < 9; i++) { const a = i * 0.7 + c.T * 0.9, R = 130 + 170 * r(), x = 560 + Math.cos(a) * R, y = 900 + Math.sin(a) * R * 0.6 - 30 * Math.sin(c.T * 3 + i); at(g, x, y, () => { for (let m = 0; m < 6; m++) at(g, 0, 0, () => { g.beginPath(); g.ellipse(0, -26, 13, 24, 0, 0, 7); g.fillStyle = '#2a2006'; g.fill(); g.strokeStyle = i % 3 ? C.gold : K; g.lineWidth = 5; g.stroke(); }, { r: m * 1.047 }); circle(g, 0, 0, 11, { fill: C.white }); }, { s: k * (0.7 + r() * 0.7), r: c.T + i }); } crown(g, 560, 960, 1.1 * k); haze(g, 560, 900, 420, C.gold, 0.5 * k); flash(g, t - hit, 0.4, C.gold); dust(g, c.T, C.gold, 80, { up: 220 }); }
// 11
function dread(g, t, c) { const hit = c.w(2), k = cue(t, hit - 0.08, 0.2); night(g, c, C.red, 0.3 + 0.3 * k); rays(g, 540, 900, C.red, c.T, { a: 0.4 * k, n: 18 }); king(g, 540, 800, 1.25, c.T, { a: 0.75 * k, glow: 1.2, open: 0.8 }); at(g, 540 + shake(t, hit, 20), 1240, () => bust(g, 0, 0, 1.0, { color: C.red, eye: C.white, glow: 1.2 })); bolt(g, 200, 380, 1300, t - hit, 3); flash(g, t - hit, 0.5); rain(g, c.T, '#ff9aa6', 90, 0.4); }
function chase(g, t, c) { night(g, c, C.red, 0.4); trees(g, t * 900, 4, 820, '#4a1622', { n: 7, gap: 280 }); king(g, lerp(-60, 210, clamp(t / 1.2)), 840, 1.0, c.T, { a: 0.85, glow: 1.1, open: 0.8, reach: 0 }); ground(g, C.red, c.T, { speed: 8 }); riders(g, lerp(520, 700, smooth(clamp(t / 1.4))), HZ + 80, 1.0, c.T * GAL * 1.35); trees(g, t * 2600, 9, 1200, DK, { n: 5, gap: 760, lw: 6 }); streaks(g, c.T, C.red, { v: 4200, n: 44, a: 0.6 }); rain(g, c.T, '#ff9aa6', 110, 0.5); hud(g, t - 0.1, 'TEMPO', `${Math.round(48 + 14 * clamp(t))} KM/H`, C.red, { y: 1680 }); }
// 12
function weak(g, t, c) { const f = 0.5 + 0.5 * Math.sin(c.T * 9), b = 12 * Math.sin(c.T * GAL * 8.4); night(g, c, C.ice, 0.35); trees(g, t * 900, 12, 900, '#22335c', { n: 6, gap: 330 }); bust(g, 540, 960 + b, 1.35, { color: C.red, eye: C.white, glow: 0.7 }); bust(g, 540, 1370 + b, 0.68, { color: mix(C.ice, '#46506a', 0.5 * clamp(t)), eye: C.white, glow: 0.2 + 0.35 * f }); for (const q of [-1, 1]) { const p = [[540 + q * 700, 1420], [540 + q * 330, 1670 + b], [540 - q * 30, 1590 + q * 40 + b]]; line(g, p, C.red, 170); line(g, p, C.ink, 152); circle(g, ...p[2], 78, { fill: C.ink, stroke: C.red, lw: 9 }); } rain(g, c.T, '#9db8ff', 90, 0.45); const pts = [], base = 620; void base; for (let i = 0; i <= 60; i++) { const x = i * 18, u = (x / 260 - t * 2.4) % 1, v = (u + 1) % 1, A = 90 * (1 - 0.55 * clamp(t / 2)); pts.push([x, 1810 + (v < 0.06 ? -A * v / 0.06 : v < 0.12 ? -A + 1.7 * A * (v - 0.06) / 0.06 : v < 0.18 ? 0.7 * A * (1 - (v - 0.12) / 0.06) : 0)]); } line(g, pts, C.ice, 8); }
// 13
function yard(g, t, c) { const hit = c.w(2), k = cue(t, hit - 0.1, 0.5), near = smooth(clamp(t / (c.w(c.n - 1) + 0.2))), s = lerp(0.62, 1.15, near); night(g, c, C.gold, 0.25); g.save(); g.translate(-250, 10); moon(g, 780, c.T); g.restore(); at(g, 640, HZ, () => { poly(g, [[-300, 0], [-300, -300], [-60, -520], [180, -300], [180, 0]], { fill: '#0b0a0c', stroke: C.gold, lw: 7 }); rect(g, 180, -230, 260, 230, { fill: '#0b0a0c', stroke: C.gold, lw: 7 }); poly(g, [[160, -230], [230, -330], [440, -330], [470, -230]], { fill: '#141008', stroke: C.gold, lw: 7 }); for (const [x, y] of [[-190, -240], [20, -240], [-85, -400], [300, -150]]) { rect(g, x - 34, y - 40, 68, 80, { fill: k ? '#ffd368' : '#17130a', stroke: C.gold, lw: 5 }); if (k) haze(g, x, y, 150, C.gold, 0.6 * k); } rect(g, -110, -150, 100, 150, { fill: '#1a1408', stroke: C.gold, lw: 6 }); smoke(g, 90, -480, c.T, { n: 9, h: 420, w: 90, a: 0.14 }); }, { s }); for (const x of [40, 230, 850, 1040]) rect(g, x - 16, HZ - 160, 32, 200, { fill: '#0d0d12', stroke: C.red, lw: 5 }); for (const y of [HZ - 120, HZ - 50]) { line(g, [[-20, y], [240, y]], C.red, 9); line(g, [[840, y], [1100, y]], C.red, 9); } ground(g, C.gold, c.T, { speed: 2 * (1 - near) }); riders(g, lerp(-250, 380, near), HZ + 190, 0.9, c.T * GAL * lerp(1.2, 0.8, near), { fast: 1 - 0.6 * near }); rain(g, c.T, '#9db8ff', 60, 0.3); hud(g, t - 0.2, 'BIS ZUM HOF', `${Math.round(300 * (1 - near))} M`, C.gold, { y: 1740 }); }
// 14
function still(g, t, c) { const hit = c.w(c.n - 1), k = cue(t, hit - 0.05, 0.9), e = Math.max(0, t - hit); night(g, c, C.ice, 0.22 * (1 - 0.5 * k)); g.save(); g.globalAlpha = 0.55; moon(g, 780, c.T); g.restore(); ground(g, mix(C.ice, '#26304a', k), c.T, { grid: false }); spot(g, 540, 380, 540, 1500, 420, '#b9ceff', 0.3); const f = person(g, { x: 540, y: HZ + 180, h: 760, color: C.red, eyes: k > 0.5 ? null : C.white, pose: { head: 10 * k, aL: [-30, 62], aR: [30, -62] } }); void f; const y = 1130, col = mix(C.ice, '#59627a', k); line(g, [[372, y + 26], [470, y + 10], [590, y + 14], [676, y + 66], [712, y + 140]], col, 74); line(g, [[372, y + 26], [470, y + 10], [590, y + 14], [676, y + 66], [712, y + 140]], C.ink, 58); circle(g, 372, y - 4, 58, { fill: C.ink, stroke: col, lw: 8 }); for (const q of [-1, 1]) { const p = [[540 + q * 90, y - 90], [540 + q * 140, y + 50], [540 - q * 10, y + 66]]; line(g, p, C.red, 66); line(g, p, C.ink, 52); } line(g, [[430, y - 40], [440, y + 90]], 'rgba(0,0,0,0)', 1); if (e > 0) { const ly = y - 30 - 330 * smooth(clamp(e / 2)) - 40 * e; haze(g, 400 + 30 * Math.sin(e * 2), ly, 170, '#dfe9ff', 0.9 * (1 - clamp((e - 1.4) / 1.4))); circle(g, 400 + 30 * Math.sin(e * 2), ly, 13, { fill: '#fff' }); } rain(g, c.T, '#9db8ff', 50, 0.22); king(g, 540, 640, 0.9, c.T, { a: 0.16 * k, glow: 0.5 }); dust(g, c.T, '#b9ceff', 40, { up: 60 }); }

export default {
  title: 'Erlkönig', lead: 0.04, outro: still,
  lines: [
    { text: 'Wer reitet / so spät | durch b:Nacht / und b:Wind', shots: [[0, ride], [4, windy]] },
    { text: 'Es ist / der r:Vater | mit seinem / b:Kind', shots: [[0, father], [4, child, 'zoom']] },
    { text: 'Er hat / den Knaben | wohl in / dem r:Arm', shots: [[0, arm]] },
    { text: 'er fasst / ihn sicher | er hält / ihn g:warm', shots: [[0, warm]] },
    { text: 'Mein Sohn / was birgst du | so bang / dein b:Gesicht', shots: [[0, hides]] },
    { text: 'Siehst Vater / du den | g:Erlkönig / nicht', shots: [[0, sees]] },
    { text: 'Den / g:Erlenkönig | mit g:Kron / und Schweif', shots: [[0, regal, 'zoom']] },
    { text: 'Mein Sohn / es ist | ein / b:Nebelstreif', shots: [[0, fog]] },
    { text: 'Mein Vater / mein r:Vater | und hörest / du nicht', shots: [[0, pull], [4, listen]] },
    { text: 'was / g:Erlenkönig | mir leise / g:verspricht', shots: [[0, whisper], [2, promise]] },
    { text: 'Dem Vater / r:grauset\'s | er reitet / r:geschwind', shots: [[0, dread], [3, chase]] },
    { text: 'er hält / in Armen | das ächzende / b:Kind', shots: [[0, weak]] },
    { text: 'erreicht / den g:Hof | mit Mühe / und Not', shots: [[0, yard]] },
    { text: 'In seinen / Armen | das Kind / war b:tot', shots: [[0, still, 'zoom']] },
  ],
};
