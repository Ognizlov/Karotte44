// Shapes for the "print" (paper collage) and "pixel" (arcade) looks, and the
// hero of both: a guy in a hoodie with an old TV as his head.
import { at, clamp, rng } from './lib.js';

export const P = { ink: '#17120e', paper: '#f4ead6', white: '#fffdf6', red: '#ef3b2d', blue: '#1f56d8', yellow: '#ffc21f', mint: '#2fbf96', pink: '#ff8fb1', orange: '#ff7a1a', night: '#1b1f4a', grey: '#8d8778', brown: '#9a5a2c' };

let G, pass = 'front', look = 'print', base = 1;
export const use = (g, name) => { G = g; look = name; const m = g.getTransform(); base = Math.hypot(m.a, m.b); pass = 'front'; };
const k = () => { const m = G.getTransform(); return Math.hypot(m.a, m.b) / base || 1; };
const EDGE = 15; // white paper border around cut-outs

/** Cut-out: hard shadow, white paper edge, then the picture itself. */
export function cut(fn) {
  if (look === 'print') {
    G.save(); G.translate(12, 15); pass = 'shadow'; fn(); G.restore();
    pass = 'back'; fn();
    pass = 'front';
  }
  fn();
}
export function shape(path, fill, lw = 7, ink = P.ink) {
  G.beginPath(); path(G);
  G.lineJoin = G.lineCap = 'round';
  const q = 1 / k();
  if (pass !== 'front') { G.fillStyle = G.strokeStyle = pass === 'shadow' ? P.ink : P.white; G.lineWidth = (lw + EDGE * 2) * q; if (fill) G.fill(); G.stroke(); return; }
  if (fill) { G.fillStyle = fill; G.fill(); }
  if (lw) { G.strokeStyle = ink; G.lineWidth = (look === 'pixel' ? Math.max(8, lw) : lw) * q; G.stroke(); }
}
export const poly = (pts, fill, lw, ink) => shape((g) => { pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); }, fill, lw, ink);
export const box = (x, y, w, h, fill, r = 0, lw, ink) => shape((g) => g.roundRect(x, y, w, h, r), fill, lw, ink);
export const ball = (x, y, r, fill, lw, ink) => shape((g) => { g.moveTo(x + r, y); g.arc(x, y, Math.max(0, r), 0, 7); }, fill, lw, ink);
export const oval = (x, y, a, b, fill, lw, ink) => shape((g) => g.ellipse(x, y, Math.max(0, a), Math.max(0, b), 0, 0, 7), fill, lw, ink);
/** Thick limb or stripe with an outline. */
export function limb(pts, w, fill, lw = 7) {
  const q = 1 / k(), draw = (c, l) => { G.beginPath(); pts.forEach(([x, y], i) => (i ? G.lineTo(x, y) : G.moveTo(x, y))); G.lineJoin = G.lineCap = 'round'; G.strokeStyle = c; G.lineWidth = l; G.stroke(); };
  if (pass !== 'front') return draw(pass === 'shadow' ? P.ink : P.white, w + (2 * lw + EDGE * 2) * q);
  draw(P.ink, w + 2 * (look === 'pixel' ? 7 : lw) * q);
  draw(fill, w);
}
export function line(pts, w, c = P.ink) { if (pass !== 'front') return; G.beginPath(); pts.forEach(([x, y], i) => (i ? G.lineTo(x, y) : G.moveTo(x, y))); G.lineJoin = G.lineCap = 'round'; G.strokeStyle = c; G.lineWidth = w; G.stroke(); }
export function flat(path, c) { if (pass !== 'front') return; G.beginPath(); path(G); G.fillStyle = c; G.fill(); }
export function txt(s, x, y, size, c = P.ink, align = 'center') {
  if (pass !== 'front') return;
  G.font = look === 'pixel' ? `${Math.round(size / 32) * 32}px "Press Start 2P"` : `${size}px Anton`;
  G.textAlign = align; G.textBaseline = 'middle'; G.fillStyle = c; G.fillText(s, x, y);
}
export const put = (x, y, fn, o) => at(G, x, y, fn, o);

const FACES = {
  angry: (c) => { for (const q of [-1, 1]) flat((g) => { g.moveTo(q * 2, -1); g.lineTo(q * 10, -7); g.lineTo(q * 9.5, 1.5); }, c); line([[-5, 6.5], [5, 6.5]], 2.2, c); },
  happy: (c) => { for (const q of [-1, 1]) line([[q * 9, -1], [q * 6, -5], [q * 3, -1]], 2.4, c); flat((g) => { g.moveTo(-7, 3); g.quadraticCurveTo(0, 13, 7, 3); }, c); },
  wide: (c) => { for (const q of [-1, 1]) flat((g) => g.arc(q * 6, -2, 4.3, 0, 7), c); flat((g) => g.ellipse(0, 7, 3, 3.6, 0, 0, 7), c); },
  dollar: (c) => { for (const q of [-1, 1]) { if (look === 'pixel') put(q * 5.6, 0.5, () => txt('$', 0, 0, 32, c), { s: 0.34 }); else txt('$', q * 6, 0.5, 15, c); } },
  dead: (c) => { for (const q of [-1, 1]) { line([[q * 6 - 3, -5], [q * 6 + 3, 1]], 2.3, c); line([[q * 6 + 3, -5], [q * 6 - 3, 1]], 2.3, c); } line([[-5, 7], [5, 7]], 2.2, c); },
  sleep: (c) => { for (const q of [-1, 1]) line([[q * 9, -2], [q * 3, -2]], 2.4, c); line([[-3, 6], [3, 6]], 2.2, c); },
  heart: (c) => { for (const q of [-1, 1]) flat((g) => { const x = q * 6; g.moveTo(x, 5); g.bezierCurveTo(x - 9, -2, x - 4, -8, x, -3); g.bezierCurveTo(x + 4, -8, x + 9, -2, x, 5); }, '#ff5a7a'); },
  envy: (c) => { for (const q of [-1, 1]) flat((g) => { g.moveTo(q * 2, 0); g.lineTo(q * 10, -4); g.lineTo(q * 9, 2); }, c); line([[-6, 8], [-3, 5.5], [0, 8], [3, 5.5], [6, 8]], 1.8, c); },
  cool: (c) => { flat((g) => { g.rect(-11, -6, 22, 2.5); g.rect(-10, -6, 9, 7.5); g.rect(1, -6, 9, 7.5); }, c); line([[-3, 6.5], [6, 5]], 2.2, c); },
  star: (c) => { for (const q of [-1, 1]) flat((g) => star(g, q * 6.2, -0.5, 6), c); },
};
export function star(g, x, y, r, n = 5) { for (let i = 0; i < 2 * n; i++) { const a = (i / n) * Math.PI - Math.PI / 2, d = i % 2 ? r * 0.45 : r; g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * d, y + Math.sin(a) * d); } g.closePath(); }

/** TV head around 0,0. */
export function tv(face = 'angry', { shell = P.orange, glow = P.yellow, screen = '#1b1a26', bow = false } = {}) {
  limb([[-2, -14], [-9, -25]], 1.2, P.grey, 3); limb([[2, -14], [10, -24]], 1.2, P.grey, 3);
  ball(-9, -25, 2, P.red, 4); ball(10, -24, 2, P.red, 4);
  box(-20, -15, 40, 30, shell, 5);
  box(-16.5, -11.5, 27, 23, screen, 4, 5);
  put(-3, 0, () => FACES[face](glow), { s: 0.98 });
  ball(15.2, -6, 2.1, P.white, 3); ball(15.2, 1, 2.1, P.white, 3);
  if (pass === 'front') for (const y of [6, 8.6, 11.2]) line([[13.4, y], [17, y]], 0.9);
  if (bow) { poly([[0, -15], [-9, -21], [-9, -10]], P.red, 5); poly([[0, -15], [9, -21], [9, -10]], P.red, 5); ball(0, -15.4, 2.4, P.red, 4); }
}

const rad = Math.PI / 180, tip = ([x, y], a, l) => [x + Math.sin(a * rad) * l, y + Math.cos(a * rad) * l];
/** Angles: 0 hangs down, + swings to the front. Same pose names as person() in lib.js. */
export function guy(o) {
  const { x, y, h = 560, top = P.red, legs = P.blue, face = 'angry', dir = 1, side = false, a = 1, hold, back, ...head } = o;
  const p = { lean: 0, head: 0, aL: [-14, -6], aR: [14, 6], lL: [-7, -2], lR: [7, 2], lift: 0, ...o.pose };
  const u = h / 96, w = side ? 0.4 : 1;
  const L = [p.lL, p.lR].map(([m, n], i) => { const hip = [(i ? 5.4 : -5.4) * w, 0], kn = tip(hip, m, 16); return [hip, kn, tip(kn, n, 15)]; });
  const low = p.sit ?? Math.max(...L.map((l) => l[2][1])) + 5;
  const up = (d, px = 0) => { const s = Math.sin(p.lean * rad), c = Math.cos(p.lean * rad); return [s * d + c * px, -c * d + s * px]; };
  const sh = [up(24, -11 * (side ? 0.3 : 1)), up(24, 11 * (side ? 0.3 : 1))], hp = up(44);
  const A = [p.aL, p.aR].map(([m, n], i) => { const el = tip(sh[i], m, 14); return [sh[i], el, tip(el, n, 12.5)]; });
  const arm = (m) => { limb(m, 7.4, top); ball(...m[2], 4.6, P.white, 6); };
  put(x, y - (low + p.lift) * u, () => {
    if (back) back();
    arm(A[0]);
    for (const [i, l] of L.entries()) { limb(l, 8.6, legs); const f = side || i ? 1 : -1; shape((g) => g.ellipse(l[2][0] + 3 * f, l[2][1] + 1.6, 7.4, 4, 0, 0, 7), P.white, 6); }
    const b = side ? 9 : 12.6;
    poly([up(27, -b * 0.75), up(27, b * 0.75), up(22, b), up(-3, b * 0.95), up(-3, -b * 0.95), up(22, -b)], top);
    if (!side) { line([up(7, -7), up(1, -8)], 1); line([up(7, 7), up(1, 8)], 1); line([up(8, -7), up(8, 7)], 1); }
    line([up(25, -3), up(16, -3.6)], 1, P.white); line([up(25, 3), up(16, 3.6)], 1, P.white);
    put(...hp, () => tv(face, head), { r: (p.lean + p.head) * rad });
    arm(A[1]);
    if (hold) put(...A[1][2], hold);
  }, { s: u, sx: dir, a });
  const out = ([px, py]) => [x + dir * px * u, y - (low + p.lift) * u + py * u];
  return { head: out(hp), handL: out(A[0][2]), handR: out(A[1][2]), hip: out([0, 0]) };
}

export function bill(s = 1, r = 0) { put(0, 0, () => { box(-60, -32, 120, 64, P.mint, 4, 6); ball(0, 0, 19, P.white, 5); txt('€', 0, 2, 34); }, { s, r }); }
export function crown(s = 1) { put(0, 0, () => { poly([[-110, 50], [-130, -60], [-62, -6], [0, -92], [62, -6], [130, -60], [110, 50]], P.yellow, 8); for (const x of [-130, 0, 130]) ball(x, x ? -66 : -98, 15, P.red, 6); line([[-104, 24], [104, 24]], 7); }, { s }); }
export function trophy(s = 1) { put(0, 0, () => { limb([[-70, -90], [-112, -80], [-96, -20], [-50, -10]], 12, P.yellow); limb([[70, -90], [112, -80], [96, -20], [50, -10]], 12, P.yellow); poly([[-76, -120], [76, -120], [62, -10], [22, 26], [22, 70], [-22, 70], [-22, 26], [-62, -10]], P.yellow); box(-62, 66, 124, 44, P.brown, 6); flat((g) => star(g, 0, -56, 36), P.red); }, { s }); }
export function watch(s = 1, T = 0) { put(0, 0, () => { box(-30, -140, 60, 280, P.grey, 12); ball(0, 0, 72, P.yellow); ball(0, 0, 54, P.white, 6); line([[0, 0], [0, -36]], 9); line([[0, 0], [30 * Math.cos(T * 6), 30 * Math.sin(T * 6)]], 7, P.red); }, { s }); }
export function gem(s = 1, c = '#58c8ff') { put(0, 0, () => { poly([[-80, -30], [-46, -76], [46, -76], [80, -30], [0, 76]], c); line([[-80, -30], [80, -30]], 6); line([[-46, -76], [-26, -30], [0, 76], [26, -30], [46, -76]], 6); }, { s }); }
export function flame(x, y, w, h, T, n = 5) {
  for (const [c, q] of [[P.red, 1], [P.orange, 0.72], [P.yellow, 0.42]]) for (let i = 0; i < n; i++) {
    const cx = x + (n > 1 ? (i / (n - 1) - 0.5) * w * 0.8 : 0), hh = h * q * (0.7 + 0.3 * Math.sin(T * 14 + i * 2.1)) * (1 - 0.35 * Math.abs(i / Math.max(1, n - 1) - 0.5) * 2), b = (w / n) * (0.4 + q * 0.6), s = 12 * Math.sin(T * 11 + i);
    shape((g) => { g.moveTo(cx - b, y); g.quadraticCurveTo(cx - b, y - hh * 0.5, cx + s, y - hh); g.quadraticCurveTo(cx + b, y - hh * 0.5, cx + b, y); g.closePath(); }, c, c === P.red ? 7 : 0);
  }
}
export function pow(x, y, t, s, { c = P.yellow, c2 = P.red, r = 230, dur = 0.55, seed = 1 } = {}) {
  if (t < 0 || t > dur) return;
  const q = t < 0.1 ? t / 0.1 : 1, R = rng(seed), out = clamp((dur - t) / 0.1);
  cut(() => put(x, y, () => {
    const st = (rr, f) => poly(Array.from({ length: 26 }, (_, i) => { const a = (i / 26) * 6.283, d = i % 2 ? rr * 0.66 : rr * (0.86 + 0.28 * ((i * 7) % 5) / 5); return [Math.cos(a) * d, Math.sin(a) * d * 0.8]; }), f);
    st(r, c2); st(r * 0.78, c);
    if (s) txt(s, 0, 4, Math.min(r * 0.62, (r * 2.3) / s.length));
  }, { s: q * out, r: (R() - 0.5) * 0.4 }));
}
