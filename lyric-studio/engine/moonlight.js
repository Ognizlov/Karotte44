// Style 4, "moonlight": night black and pink, figures drawn only as glowing lines in front of a huge moon, gold sparks.
// A song with `style: 4` lists scenes by time: scenes: [[second, fn], ...]; fn(g, t, c) with c.at(songSecond), c.T, c.len.
import { W, H, clamp, lerp, out, smooth, back, cue, rng, at } from './lib.js';

export const P = { pink: '#f2265c', hot: '#ff5c8e', rose: '#ff9fb4', gold: '#ffc65c', cream: '#fff3e2', ink: '#08060d', wine: '#3b0522', night: '#07030d', deep: '#1a0716' };
export const TAU = Math.PI * 2;
export const ease = (k) => smooth(clamp(k));

/** Everything inside fn is seen by a camera that looks at (cx, cy). */
export function cam(g, cx, cy, z, fn, r = 0) { g.save(); g.translate(W / 2, 1000); g.rotate(r); g.scale(z, z); g.translate(-cx, -cy); fn(); g.restore(); }

/** Filled shape with a glowing outline. d: svg path or Path2D. */
export function shape(g, d, { fill = P.ink, stroke = P.pink, lw = 5, glow = 14, a = 1 } = {}) {
  const p = d instanceof Path2D ? d : new Path2D(d);
  g.save(); g.globalAlpha *= a; g.lineJoin = g.lineCap = 'round';
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw * 2; if (glow) { g.shadowColor = stroke; g.shadowBlur = glow; } g.stroke(p); g.shadowBlur = 0; }
  if (fill) { g.fillStyle = fill; g.fill(p); }
  g.restore();
}
export function line(g, pts, { color = P.pink, lw = 5, glow = 12, a = 1, dash } = {}) {
  if (pts.length < 2) return;
  g.save(); g.globalAlpha *= a; g.lineJoin = g.lineCap = 'round'; g.strokeStyle = color; g.lineWidth = lw; if (dash) g.setLineDash(dash);
  if (glow) { g.shadowColor = color; g.shadowBlur = glow; }
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); g.restore();
}
export function glow(g, x, y, r, color, a = 0.5) {
  if (r <= 0 || a <= 0) return;
  const f = g.createRadialGradient(x, y, 0, x, y, r), c = (q) => color + Math.round(255 * q).toString(16).padStart(2, '0');
  f.addColorStop(0, c(1)); f.addColorStop(0.3, c(0.36)); f.addColorStop(0.65, c(0.08)); f.addColorStop(1, c(0));
  g.save(); g.globalAlpha *= clamp(a); g.globalCompositeOperation = 'lighter'; g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore();
}
/** Four-pointed spark. */
export function spark(g, x, y, s, { color = P.gold, core = '#fff8e6', r = 0, a = 1, halo = 1 } = {}) {
  if (s <= 0 || a <= 0) return;
  g.save(); g.translate(x, y); g.globalAlpha *= clamp(a); if (halo) glow(g, 0, 0, s * 2.6, color, 0.55 * halo); g.rotate(r);
  g.beginPath(); for (let i = 0; i < 8; i++) { const q = i * TAU / 8 - Math.PI / 2, d = i % 2 ? s * 0.17 : i % 4 ? s * 0.72 : s; g.lineTo(Math.cos(q) * d, Math.sin(q) * d); } g.closePath(); g.fillStyle = core; g.fill(); g.restore();
}
export const HEART = 'M0 88 C-34 54 -98 16 -98 -36 C-98 -72 -72 -92 -46 -92 C-24 -92 -8 -80 0 -62 C8 -80 24 -92 46 -92 C72 -92 98 -72 98 -36 C98 16 34 54 0 88 Z';
export function heart(g, x, y, s, { fill = P.pink, stroke = null, lw = 5, r = 0, a = 1, halo = 0 } = {}) {
  if (s <= 0 || a <= 0) return;
  at(g, x, y, () => { if (halo) glow(g, 0, 0, 260, '#ff3d78', halo); shape(g, HEART, { fill, stroke, lw: lw / s }); }, { s, r, a });
}
/** Point on a heart outline, q 0..1, starts and ends at the lower tip. */
export const onHeart = (q, R) => { const a = TAU * q + Math.PI; return [R * Math.sin(a) ** 3 * 1.02, -R * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16]; };

export function night(g, T, { stars = 110, seed = 7, y = 900, power = 1 } = {}) {
  g.fillStyle = P.night; g.fillRect(-60, -60, W + 120, H + 120);
  const f = g.createRadialGradient(W / 2, y, 60, W / 2, y, 1120); f.addColorStop(0, '#48082a'); f.addColorStop(0.45, '#25051b'); f.addColorStop(1, P.night);
  g.globalAlpha = power; g.fillStyle = f; g.fillRect(-60, -60, W + 120, H + 120); g.globalAlpha = 1;
  const r = rng(seed); for (let i = 0; i < stars; i++) { const x = r() * W, yy = r() * 1500, s = 1.2 + r() * 2.2, k = 0.35 + 0.65 * Math.abs(Math.sin(T * (0.6 + r()) + i)); g.globalAlpha = k * 0.8; g.fillStyle = i % 5 ? '#ffd9e2' : P.gold; if (i % 13) { g.beginPath(); g.arc(x, yy, s, 0, 7); g.fill(); } else spark(g, x, yy, 9 + 5 * k, { halo: 0.4 }); } g.globalAlpha = 1;
}
export function moon(g, x, y, R, { a = 1, halo = 1 } = {}) {
  g.save(); g.globalAlpha *= a; if (halo) { g.save(); g.shadowColor = '#ff2f73'; g.shadowBlur = 90 * halo; g.fillStyle = '#f2357a'; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); g.restore(); }
  const f = g.createRadialGradient(x - R * 0.28, y - R * 0.2, R * 0.05, x, y, R * 1.02); f.addColorStop(0, '#ff9c95'); f.addColorStop(0.5, '#ff5f88'); f.addColorStop(1, '#ee2f78');
  g.beginPath(); g.arc(x, y, R, 0, 7); g.fillStyle = f; g.fill(); g.clip();
  const r = rng(5); for (let i = 0; i < 24; i++) { const q = r() * TAU, d = R * Math.sqrt(r()) * 0.96, s = R * (0.05 + 0.12 * r()); g.globalAlpha = a * (0.1 + 0.13 * r()); g.fillStyle = '#c40f58'; g.beginPath(); g.arc(x + Math.cos(q) * d, y + Math.sin(q) * d, s, 0, 7); g.fill(); g.globalAlpha = a * 0.16; g.strokeStyle = '#ffc0c0'; g.lineWidth = R * 0.007; g.beginPath(); g.arc(x + Math.cos(q) * d, y + Math.sin(q) * d, s, 0.4, 2.2); g.stroke(); }
  g.restore(); g.save(); g.globalAlpha *= a; g.strokeStyle = '#ffb3bd'; g.lineWidth = Math.max(2, R * 0.009); g.beginPath(); g.arc(x, y, R, 0, 7); g.stroke(); g.restore();
}
/** Skyline standing on y. layers from far to near. */
export function city(g, y, T, { seed = 3, h = 1, drift = 0, layers = 2, x0 = -500, x1 = W + 500, lit = 1 } = {}) {
  for (let l = 0; l < layers; l++) {
    const r = rng(seed + l * 31), near = l === layers - 1;
    for (let x = x0 - 200 * l; x < x1;) {
      const w = 74 + r() * 96, t = (near ? 110 : 230) * h + r() * (near ? 210 : 260) * h, px = x + drift * (l + 1), top = y - t;
      g.fillStyle = near ? '#0c0712' : '#22102a'; g.fillRect(px, top, w + 1, t + 2);
      if (r() > 0.55) { const q = w * (0.3 + 0.3 * r()); g.fillRect(px + w * 0.2, top - 20, q, 21); g.fillStyle = P.pink; g.globalAlpha = 0.55; g.fillRect(px + w * 0.2, top - 22, q, 2.5); g.globalAlpha = 1; }
      if (r() > 0.72) { g.fillStyle = '#8f1c48'; g.fillRect(px + w * 0.5, top - 64, 3, 64); g.globalAlpha = 0.5 + 0.5 * Math.sin(T * 3 + x); g.fillStyle = P.hot; g.beginPath(); g.arc(px + w * 0.5 + 1.5, top - 66, 4, 0, 7); g.fill(); g.globalAlpha = 1; }
      g.fillStyle = P.pink; g.globalAlpha = near ? 0.9 : 0.45; g.fillRect(px, top - 1.5, w + 1, 3); g.globalAlpha = near ? 0.25 : 0.15; g.fillRect(px, top, 2, t); g.globalAlpha = 1;
      for (let yy = top + 22; yy < y - 12; yy += 27) for (let i = 13; i < w - 14; i += 20) { const on = r(), b = r(); if (on > 0.66) { g.globalAlpha = (0.25 + 0.65 * b) * lit * (near ? 1 : 0.55); g.fillStyle = on > 0.86 ? P.gold : on > 0.76 ? '#e78aa6' : '#7d3b5c'; g.fillRect(px + i, yy, 7, 11); } } g.globalAlpha = 1; x += w;
    }
  }
}
/** Flat roof with a railing the figures stand on. */
export function roof(g, y, { rail = 1 } = {}) {
  if (rail) { for (const q of [-118, -66]) line(g, [[-600, y + q], [W + 600, y + q]], { lw: 3.5, glow: 6, a: 0.75, color: '#a81a48' }); for (let x = -560; x < W + 600; x += 150) line(g, [[x, y - 124], [x, y]], { lw: 5, glow: 6, a: 0.8, color: '#a81a48' }); }
  g.fillStyle = '#0a0610'; g.fillRect(-700, y, W + 1400, 1400); line(g, [[-700, y], [W + 700, y]], { lw: 6, glow: 16 });
  for (let i = 1; i < 8; i++) line(g, [[-700, y + 22 * i ** 1.55], [W + 700, y + 22 * i ** 1.55]], { lw: 2, glow: 0, a: 0.28 / i ** 0.4, color: P.pink });
  for (let i = -12; i <= 12; i++) line(g, [[W / 2 + i * 90, y], [W / 2 + i * 330, y + 900]], { lw: 2, glow: 0, a: 0.16 });
}
/** Hearts and sparks flying out from a point. */
export function shower(g, x, y, t, { n = 30, v = 620, seed = 2, life = 1.8, hearts = 0.5, up = 120 } = {}) {
  if (t < 0 || t > life) return; const r = rng(seed);
  for (let i = 0; i < n; i++) { const a = r() * TAU, sp = v * (0.3 + 0.7 * r()), d = (1 - Math.exp(-2.6 * t)) / 2.6, px = x + Math.cos(a) * sp * d + 14 * Math.sin(t * 3 + i), py = y + Math.sin(a) * sp * d - up * t * r(), q = 1 - (t / life) ** 2, s = 0.7 + r(); if (r() < hearts) heart(g, px, py, 0.17 * s * out(clamp(t * 8)), { a: q, r: 0.5 * Math.sin(t * 3 + i), fill: i % 3 ? P.hot : P.gold }); else spark(g, px, py, 17 * s, { a: q * (0.6 + 0.4 * Math.sin(t * 12 + i)) * clamp(t * 6), r: t, halo: ease((t - 0.1) / 0.3) }); }
}
export function drift(g, T, n = 26, seed = 4, { hearts = 0.25, y0 = 300, y1 = 1900, v = 46 } = {}) { const r = rng(seed); for (let i = 0; i < n; i++) { const x = r() * W, h = y1 - y0, y = y1 - ((r() * h + T * v * (0.5 + r())) % h), ed = clamp((y - y0) / 200) * clamp((y1 - y) / 200), px = x + 30 * Math.sin(T * 0.7 + i), a = ed * (0.35 + 0.45 * Math.abs(Math.sin(T * 1.4 + i))); if (r() < hearts) heart(g, px, y, 0.1 + 0.07 * r(), { a, fill: P.hot, r: 0.3 * Math.sin(T + i) }); else spark(g, px, y, 7 + 9 * r(), { a, halo: 0.7 }); } }

// ------------------------------------------------------------------ figures. Local space: feet on y = 0, looking to +x.
const ik = (s, h, a, b, bend) => { const dx = h[0] - s[0], dy = h[1] - s[1], d0 = Math.hypot(dx, dy) || 1, d = clamp(d0, Math.abs(a - b) + 1, a + b - 0.5), k = d / d0, hx = s[0] + dx * k, hy = s[1] + dy * k, q = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)) * bend, e = Math.atan2(dy, dx) + q; return [[s[0] + Math.cos(e) * a, s[1] + Math.sin(e) * a], [hx, hy]]; };
function limb(g, pts, w, lw = 4.5) {
  const p = new Path2D(); const [a, b, c] = pts; p.moveTo(...a); if (c) { const m = 0.62; p.lineTo(lerp(a[0], b[0], m), lerp(a[1], b[1], m)); p.quadraticCurveTo(...b, lerp(c[0], b[0], m), lerp(c[1], b[1], m)); p.lineTo(...c); } else p.lineTo(...b);
  g.save(); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = P.pink; g.shadowColor = P.pink; g.shadowBlur = 12; g.lineWidth = w + 2 * lw; g.stroke(p); g.shadowBlur = 0; g.strokeStyle = P.ink; g.lineWidth = w; g.stroke(p); g.restore();
}
const G = { h: 600, neck: -462, head: -536, sh: [[-46, -440], [46, -440]], arm: [92, 88], aw: 30, hip: -215, leg: [96, 98], lw: 30, lx: 22 };
const B = { h: 690, neck: -520, head: -604, sh: [[-64, -478], [64, -478]], arm: [104, 98], aw: 42, hip: -250, leg: [116, 116], lw: 40, lx: 27 };
const FACE = 'M-52 -14 C-54 34 -28 66 3 67 C36 67 58 34 56 -10 C40 -60 -40 -60 -52 -14 Z';
const GCAP = 'M-58 46 C-90 -38 -54 -98 4 -98 C66 -98 88 -42 64 40 C64 6 50 -28 24 -54 C6 -24 -28 -6 -50 4 C-54 20 -56 34 -58 46 Z';
const BCAP = 'M-56 16 C-84 4 -86 -36 -66 -50 C-72 -86 -36 -104 -14 -92 C6 -116 46 -108 52 -86 C80 -84 88 -48 69 -34 C78 -16 70 6 58 14 C56 -6 50 -20 41 -31 C30 -12 12 -10 2 -28 C-10 -6 -30 -6 -39 -22 C-45 -8 -52 4 -56 16 Z';
/** Flowing lock along a centre line f(q), width w at the root, pointed at the end. */
function lock(f, w, n = 22) { const L = [], R = []; for (let i = 0; i <= n; i++) { const q = i / n, a = f(Math.max(0, q - 0.01)), b = f(Math.min(1, q + 0.01)), d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, p = f(q), k = w * (1 - q) ** 0.75 * (0.82 + 0.5 * Math.sin(Math.PI * Math.min(1, q * 1.25))); const nx = -(b[1] - a[1]) / d * k, ny = (b[0] - a[0]) / d * k; L.push([p[0] + nx, p[1] + ny]); R.push([p[0] - nx, p[1] - ny]); } const p = new Path2D(), Q = [...L, ...R.reverse()]; Q.forEach((v, i) => (i ? p.lineTo(...v) : p.moveTo(...v))); p.closePath(); return p; }

/**
 * kind 'girl' or 'boy'. o: x, y, s, dir, r (leans around the feet), T, head (tilt), wind 0..1 (hair), hl / hr (hand in world
 * coordinates) or al / ar (hand relative to the shoulder), feet [[x, y], [x, y]] relative to the standing foot, late: arms are returned, wear: colour of her dress, hair: colour of the hair, neck [x, y]: moves the head away from the collar.
 */
export function figure(g, kind, o) {
  const K = kind === 'girl' ? G : B, { x, y, s = 1, dir = 1, r = 0, T = 0, head = 0, wind = 0.75, bob = 0 } = o, co = Math.cos(r), si = Math.sin(r);
  const world = ([a, b]) => { const u = a * co - b * si, v = a * si + b * co; return [x + dir * s * u, y + s * v]; };
  const local = ([a, b]) => { const u = (a - x) / (dir * s), v = (b - y) / s; return [u * co + v * si, -u * si + v * co]; };
  const inside = (fn) => { g.save(); g.translate(x, y); g.scale(dir * s, s); g.rotate(r); fn(); g.restore(); };
  const hand = (i) => { const w = i ? o.hr : o.hl, a = i ? o.ar : o.al; return w ? local(w) : a ? [K.sh[i][0] + a[0], K.sh[i][1] + a[1]] : [K.sh[i][0] + (i ? 26 : -26), K.sh[i][1] + 168]; };
  // hanging arms bend outwards, raised ones let the elbow drop; in between the two are blended, so nothing jumps
  const H2 = [0, 1].map((i) => { const a = [K.sh[i][0], K.sh[i][1] + bob], h = hand(i); if (o.bend?.[i]) return ik(a, h, ...K.arm, o.bend[i]); const A = ik(a, h, ...K.arm, 1), Z = ik(a, h, ...K.arm, -1), low = A[0][1] > Z[0][1] ? A : Z, wide = (A[0][0] > Z[0][0]) === !!i ? A : Z, k = ease((h[1] - a[1] - 70) / 80); return [[lerp(low[0][0], wide[0][0], k), lerp(low[0][1], wide[0][1], k)], A[1]]; });
  const arm = (i) => () => inside(() => limb(g, [[K.sh[i][0], K.sh[i][1] + bob], ...H2[i]], K.aw));
  const hc = [o.neck?.[0] ?? 0, K.head + bob + (o.neck?.[1] ?? 0)], locks = [];
  if (kind === 'girl') { const big = (l0, off, ph, lift) => (q) => { const len = l0 * (o.len ?? 1); const w = wind, sway = Math.sin(T * 3.1 - q * 5 + ph) * 26 * q; return [hc[0] - 26 + off * (1 - q) - q * len * (0.24 + 0.86 * w) + sway * (1 - w) * 0.8, hc[1] - 18 + q * len * (1.05 - 0.8 * w) - Math.sin(q * Math.PI) * 34 * w + sway * w * 1.1 + lift * q]; }; locks.push(big(400, 0, 0, 0), big(330, 18, 1.1, 74), big(300, -10, 2.2, -46)); }
  inside(() => {
    if (kind === 'girl' && !o.nohair) { const p = [lock(locks[2], 30), lock(locks[1], 40), lock(locks[0], 52)]; for (const q of p) shape(g, q, { lw: 4.5, fill: o.hair ?? P.ink }); for (const q of p) shape(g, q, { stroke: null, fill: o.hair ?? P.ink }); [0.3, -0.35].forEach((u, j) => { const L = []; for (let i = 3; i <= 18; i++) { const q = i / 22, v = locks[0](q); L.push([v[0], v[1] + u * 52 * (1 - q)]); } line(g, L, { lw: 2.6, a: 0.55, glow: 5 }); }); }
  });
  if (!o.late?.includes(0)) arm(0)();
  inside(() => {
    const feet = o.feet ?? [[0, 0], [0, 0]]; [0, 1].forEach((i) => { const hx = (i ? 1 : -1) * K.lx, hip = [hx, K.hip], f = [hx + feet[i][0], -16 + feet[i][1]], [kn, an] = ik(hip, f, ...K.leg, -1); limb(g, [hip, kn, an], K.lw, 4); const q = Math.atan2(an[0] - kn[0], an[1] - kn[1]); g.save(); g.translate(...an); g.rotate(-q * 0.7); shape(g, kind === 'girl' ? 'M-17 -6 C-18 14 -14 17 2 17 L30 17 C40 17 38 4 26 0 C18 -3 16 -6 15 -12 Z' : 'M-22 -10 C-24 16 -18 18 2 18 L38 18 C50 18 48 2 32 -2 C22 -5 20 -10 20 -16 Z', { lw: 4 }); g.restore(); });
    g.save(); g.translate(0, bob);
    if (kind === 'girl') {
      const sw = (o.swing ?? 0.25 * wind) * 40 * (1 + 0.25 * Math.sin(T * 3)); shape(g, `M-43 -332 C-70 -270 ${-92 - sw} -210 ${-102 - sw} -168 C${-66 - sw} -150 ${-52 - sw} -172 ${-34 - sw * 0.6} -156 C${-8 - sw * 0.5} -144 ${6 - sw * 0.4} -168 ${30 - sw * 0.3} -154 C${54 - sw * 0.2} -144 ${70 - sw * 0.2} -160 ${96 - sw * 0.3} -168 C86 -210 68 -270 43 -332 Z`, { lw: 4.5, fill: o.wear ?? P.ink });
      line(g, [[-22, -300], [-48 - sw * 0.6, -190]], { lw: 2.6, a: 0.5, glow: 4 }); line(g, [[26, -290], [44 - sw * 0.2, -196]], { lw: 2.6, a: 0.5, glow: 4 });
      shape(g, 'M-34 -462 C-58 -458 -62 -440 -56 -416 C-52 -384 -46 -358 -45 -330 C-16 -322 16 -322 45 -330 C46 -358 52 -384 56 -416 C62 -440 58 -458 34 -462 C20 -446 -20 -446 -34 -462 Z', { lw: 4.5, fill: o.wear ?? P.ink }); line(g, [[-45, -330], [0, -324], [45, -330]], { color: P.hot, lw: 5, glow: 8 });
    } else {
      shape(g, 'M-52 -520 C-82 -512 -90 -486 -90 -450 L-94 -232 C-50 -214 50 -214 94 -232 L90 -450 C90 -486 82 -512 52 -520 Z', { lw: 4.5 }); line(g, [[-92, -256], [0, -240], [92, -256]], { lw: 2.6, a: 0.5, glow: 4 }); line(g, [[14, -470], [14, -242]], { lw: 2.6, a: 0.55, glow: 4 });
      for (const q of [-1, 1]) line(g, [[14 + q * 34, -300], [14 + q * 56, -270]], { lw: 3, a: 0.55, glow: 4 });
    }
    g.restore();
  });
  if (!o.late?.includes(1)) arm(1)();
  inside(() => {
    g.save(); g.translate(hc[0], hc[1]); g.translate(0, 60); g.rotate(head); g.translate(0, -60);
    shape(g, FACE, { stroke: P.hot, lw: 4 }); shape(g, kind === 'girl' ? GCAP : BCAP, { lw: 4.5, fill: o.hair ?? P.ink });
    if (kind === 'girl') { line(g, [[24, -54], [6, -74], [-20, -84]], { lw: 2.6, a: 0.55, glow: 4 }); line(g, [[-44, -30], [-34, -58], [-12, -74]], { lw: 2.6, a: 0.4, glow: 4 });
      g.save(); g.translate(-46, -66); g.rotate(-0.5 + 0.05 * Math.sin(T * 4)); for (const q of [-1, 1]) { shape(g, `M0 0 C${q * 16} 30 ${q * 26} 56 ${q * 40} 66 C${q * 30} 66 ${q * 18} 68 ${q * 12} 74 C${q * 4} 50 0 20 0 0 Z`, { fill: '#8d1240', lw: 3 }); shape(g, `M0 0 C${q * 20} -40 ${q * 66} -46 ${q * 64} -6 C${q * 66} 32 ${q * 20} 30 0 0 Z`, { fill: '#b3174e', stroke: P.hot, lw: 3 }); line(g, [[q * 12, -2], [q * 36, -12]], { lw: 2.4, color: P.hot, glow: 0, a: 0.8 }); } shape(g, 'M-11 -13 C0 -18 0 -18 11 -13 C15 0 15 0 11 13 C0 18 0 18 -11 13 C-15 0 -15 0 -11 -13 Z', { fill: '#d11f5c', stroke: P.hot, lw: 3 }); g.restore();
    } else { line(g, [[-52, -62], [-34, -78], [-16, -74]], { lw: 2.6, a: 0.5, glow: 4 }); line(g, [[14, -84], [32, -90], [44, -76]], { lw: 2.6, a: 0.5, glow: 4 }); }
    g.restore();
    if (kind === 'boy') { g.save(); g.translate(0, bob); shape(g, 'M-60 -520 C-76 -556 -38 -552 0 -544 C38 -552 76 -556 62 -520 C44 -484 -40 -484 -60 -520 Z', { lw: 4.5 }); line(g, [[-40, -528], [0, -514], [42, -528]], { lw: 2.6, a: 0.5, glow: 4 }); for (const [q, l] of [[-14, 56], [34, 48]]) { const e = [q + 5 * Math.sin(T * 3 + q), -498 + l]; line(g, [[q, -496], e], { color: P.hot, lw: 2.6, glow: 4 }); glow(g, ...e, 18, P.gold, 0.8); g.fillStyle = P.gold; g.beginPath(); g.arc(...e, 4.5, 0, 7); g.fill(); } g.restore(); }
    else if (o.necklace !== 0) { const e = [3 * Math.sin(T * 2.3), -398 + bob]; line(g, [[-24, -458 + bob], e, [24, -458 + bob]], { color: P.gold, lw: 2.6, glow: 6 }); spark(g, ...e, 17 * (o.necklace ?? 1) * (1 + 0.12 * Math.sin(T * 5)), { halo: 0.9 }); }
  });
  return { world, local, arms: [arm(0), arm(1)], hands: H2.map((h) => world(h[1])), head: world(hc), chest: world([0, K.neck + 70 + bob]), lock: (i, q) => world(locks[i](q)) };
}
/** A little ghost with the boy's curls, feet end on y = 0. o: x, y, s, dir, T, r, a, hand / hand2 (world points), look (-1..1), blink 0..1, mouth 'smile' | 'o', puff (breath). Returns {world, chest, arm, hand}. */
export function ghost(g, { x, y, s = 1, dir = 1, T = 0, r = 0, a = 1, hand, hand2, look = 0.3, blink = 0, mouth = 'smile', puff = 0, late = false }) {
  const co = Math.cos(r), si = Math.sin(r), world = ([u, v]) => [x + dir * s * (u * co - v * si), y + s * (u * si + v * co)], local = ([A, B_]) => { const u = (A - x) / (dir * s), v = (B_ - y) / s; return [u * co + v * si, -u * si + v * co]; };
  const inside = (fn) => { g.save(); g.globalAlpha *= a; g.translate(x, y); g.scale(dir * s, s); g.rotate(r); fn(); g.restore(); }, w = 1 + 0.07 * puff;
  const arm = (h, sx) => { const b = h ? local(h) : [sx * 142, -222 + 10 * Math.sin(T * 3 + sx)], o = [sx * 84 * w, -300], d = Math.hypot(b[0] - o[0], b[1] - o[1]) || 1, n = [-(b[1] - o[1]) / d, (b[0] - o[0]) / d], sag = 16; return `M${o[0] + n[0] * 34} ${o[1] + n[1] * 34} Q${(o[0] + b[0]) / 2 + n[0] * 24} ${(o[1] + b[1]) / 2 + n[1] * 24 + sag} ${b[0] + n[0] * 18} ${b[1] + n[1] * 18} A18 18 0 0 0 ${b[0] - n[0] * 18} ${b[1] - n[1] * 18} Q${(o[0] + b[0]) / 2 - n[0] * 24} ${(o[1] + b[1]) / 2 - n[1] * 24 + sag} ${o[0] - n[0] * 34} ${o[1] - n[1] * 34} Z`; };
  const skin = g.createLinearGradient(0, -520, 0, 0); skin.addColorStop(0, '#ffeef0'); skin.addColorStop(0.55, '#ffcfdb'); skin.addColorStop(1, '#ff8fb0'); const look_ = { fill: skin, stroke: P.pink, lw: 4.5, glow: 18 };
  const front = () => inside(() => { shape(g, arm(hand, 1), look_); const h = hand ? local(hand) : [142, -222], q = Math.atan2(h[1] + 300, h[0] - 84 * w); g.fillStyle = skin; g.beginPath(); g.ellipse(84 * w - Math.cos(q) * 12, -300 - Math.sin(q) * 12, 25, 41, q, 0, 7); g.fill(); });
  inside(() => {
    shape(g, arm(hand2, -1), look_); let d = `M${-112 * w} -400 C${-112 * w} -540 ${112 * w} -540 ${112 * w} -400 C${116 * w} -260 ${128 * w} -150 ${140 * w} -34`; const n = 6; for (let i = 1; i <= n; i++) { const x0 = 140 * w * (1 - 2 * (i - 1) / n), x1 = 140 * w * (1 - 2 * i / n), up = i % 2 ? 1 : -1, yy = -34 + 12 * Math.sin(T * 4 + i * 1.3); d += ` Q${(x0 + x1) / 2} ${yy + up * 52} ${x1} ${i === n ? -34 : yy}`; } d += ` C${-128 * w} -150 ${-116 * w} -260 ${-112 * w} -400 Z`; shape(g, d, look_);
    line(g, [[-88, -130], [-96, -60]], { lw: 3, a: 0.5, glow: 0, color: P.pink }); line(g, [[70, -150], [82, -66]], { lw: 3, a: 0.5, glow: 0, color: P.pink });
    g.save(); g.translate(0, -438); g.scale(1.5, 1.42); shape(g, BCAP, { lw: 3.2 }); line(g, [[-52, -62], [-34, -78], [-16, -74]], { lw: 2, a: 0.5, glow: 3 }); line(g, [[14, -84], [32, -90], [44, -76]], { lw: 2, a: 0.5, glow: 3 }); g.restore();
    const ex = 10 + 12 * look; for (const q of [-1, 1]) { g.fillStyle = P.ink; g.beginPath(); g.ellipse(ex + q * 36, -372, 13, Math.max(2.5, 20 * (1 - blink)), 0, 0, 7); g.fill(); if (blink < 0.5) { g.fillStyle = '#fff6ee'; g.beginPath(); g.arc(ex + q * 36 + 4, -380, 5, 0, 7); g.fill(); } g.globalAlpha = 0.55 * a; g.fillStyle = '#ff5c8e'; g.beginPath(); g.ellipse(ex + q * 66, -340, 17, 10, 0, 0, 7); g.fill(); g.globalAlpha = a; }
    if (mouth === 'o') { g.fillStyle = '#7d0e34'; g.beginPath(); g.ellipse(ex, -332, 9, 12, 0, 0, 7); g.fill(); } else { g.strokeStyle = P.ink; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.arc(ex, -346, 15, 0.35, Math.PI - 0.35); g.stroke(); }
  });
  if (!late) front(); return { world, chest: world([0, -235]), arm: front, hand: hand ?? world([142, -222]) };
}
export function cloud(g, x, y, s, { fill = '#1a0716', a = 1 } = {}) { at(g, x, y, () => shape(g, 'M-190 40 C-250 40 -250 -34 -186 -36 C-190 -104 -96 -128 -66 -74 C-36 -138 76 -130 84 -58 C140 -96 200 -50 178 -10 C232 -8 232 40 180 40 Z', { fill, lw: 5 / s }), { s, a }); }
/** Foot positions for walking, ph in steps. */
export const stride = (ph, l = 46) => [0, 1].map((i) => { const a = (ph + i * 0.5) * TAU; return [Math.sin(a) * l, -Math.max(0, Math.cos(a)) * l * 0.5]; });
export function butterfly(g, x, y, s, T, { color = P.hot, r = 0, a = 1 } = {}) { const f = 0.35 + 0.65 * Math.abs(Math.sin(T * 9)); at(g, x, y, () => { for (const q of [-1, 1]) { g.save(); g.scale(q * f, 1); shape(g, 'M0 0 C14 -52 66 -58 62 -20 C60 6 24 10 0 6 Z', { stroke: color, lw: 2.5, fill: '#a3123f' }); shape(g, 'M0 4 C26 6 48 24 34 42 C18 52 4 26 0 4 Z', { stroke: color, lw: 2.5, fill: '#7d0e34' }); g.restore(); } line(g, [[0, -12], [0, 22]], { color: P.cream, lw: 4, glow: 4 }); }, { s, r, a }); }

// ------------------------------------------------------------------ faces
let buf; // a figure that is half there is painted aside first, so that its parts do not shine through each other
export function fade(g, a, fn, cut) { if (a <= 0.01) return; if (a >= 0.995 && cut === undefined) return fn(g); buf ??= new OffscreenCanvas(W, H); const x = buf.getContext('2d'), m = g.getTransform(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.clearRect(0, 0, W, H); x.setTransform(m); x.save(); fn(x); x.restore(); if (cut !== undefined) { x.globalCompositeOperation = 'destination-out'; const f = x.createLinearGradient(0, cut - 190, 0, cut + 30); f.addColorStop(0, 'rgba(0,0,0,0)'); f.addColorStop(1, '#000'); x.fillStyle = f; x.fillRect(-2000, cut - 190, 5000, 4000); } g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha *= a; g.drawImage(buf, 0, 0); g.restore(); }
/** Eye between open (k 0) and closed (k 1) with lashes, width w. */
export function eye(g, x, y, w, k, { color = P.ink, shine = '#fff6ee', lash = 3, r = 0 } = {}) { at(g, x, y, () => { const h = w * 1.35 * (1 - k); g.fillStyle = color; g.strokeStyle = color; g.lineCap = 'round'; if (k < 0.93) { g.beginPath(); g.ellipse(0, 0, w * 0.74, Math.max(2, h), 0, 0, 7); g.fill(); if (k < 0.6) { g.fillStyle = shine; g.beginPath(); g.arc(w * 0.22, -h * 0.4, w * 0.24, 0, 7); g.fill(); } } const c = ease((k - 0.55) / 0.45); if (c > 0) { g.globalAlpha *= c; g.lineWidth = w * 0.24; g.beginPath(); g.moveTo(-w, -w * 0.1); g.quadraticCurveTo(0, w * 0.95, w, -w * 0.1); g.stroke(); g.lineWidth = w * 0.17; for (let i = 0; i < lash; i++) { const u = lash === 1 ? 0 : -0.8 + 1.6 * i / (lash - 1), yy = w * 0.43 * (1 - u * u) - w * 0.05; g.beginPath(); g.moveTo(u * w, yy); g.lineTo(u * w * 1.36, yy + w * 0.5); g.stroke(); } } }, { r }); }
/** The moon has a small sleepy face. k: lids. */
export function moonface(g, x, y, R, k, T, { mouth = 'smile', a = 1, halo = 1, look = 0, f = 1, dy = 0 } = {}) { moon(g, x, y, R, { a, halo }); g.save(); g.globalAlpha *= a; y += dy; R *= f; const ex = look * R * 0.08; for (const q of [-1, 1]) { g.save(); g.globalAlpha *= 0.5; g.fillStyle = '#ff2f6e'; g.beginPath(); g.ellipse(x + ex + q * R * 0.47, y + R * 0.2, R * 0.12, R * 0.07, 0, 0, 7); g.fill(); g.restore(); eye(g, x + ex + q * R * 0.28, y + R * 0.02, R * 0.105, k, { color: P.wine, lash: 4 }); } g.strokeStyle = g.fillStyle = P.wine; g.lineWidth = R * 0.026; g.lineCap = 'round'; g.beginPath(); if (mouth === 'o') { g.ellipse(x + ex, y + R * 0.24, R * 0.045, R * 0.06, 0, 0, 7); g.fill(); } else { g.arc(x + ex, y + R * 0.15, R * 0.09, 0.4, Math.PI - 0.4); g.stroke(); } g.restore(); }
/** Eyes on a figure, in step with its head tilt. */
export function look(g, f, kind, s, dir, head, k, r = 0) { const co = Math.cos(head), si = Math.sin(head); for (const ex of [-6, 34]) { const a = ex, b = 16 - 60, p = f.world([a * co - b * si, (kind === 'girl' ? G : B).head + 60 + a * si + b * co]); eye(g, ...p, 11.5 * s, k, { color: P.rose, shine: P.ink, lash: 3, r: dir * (head + r) }); } }
export function zzz(g, x, y, t, s = 1) { for (let i = 0; i < 3; i++) { const q = (t * 0.45 + i / 3) % 1; if (t < 0 || t < q / 0.45) continue; g.save(); g.globalAlpha = Math.sin(q * Math.PI); g.translate(x + 120 * q * s + 16 * Math.sin(q * 9), y - 190 * q * s); g.rotate(0.15 * Math.sin(q * 6)); g.font = `700 ${(34 + 44 * q) * s}px Oswald`; g.fillStyle = P.rose; g.textAlign = 'center'; g.fillText('z', 0, 0); g.restore(); } }

// ------------------------------------------------------------------ small parts
export const mod1 = (x) => (x % 1 + 1) % 1, mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k)), turn = ([x, y], r) => [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)];
export const blink = (T, o = 0, p = 2.9) => (Math.abs(((T + o) % p) - p / 2) < 0.07 ? 1 : 0);
export const box = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
export function label(g, s, x, y, size, { fill = P.cream, stroke, lw = 6, r = 0, a = 1, align = 'center', z = 1 } = {}) { at(g, x, y, () => { g.font = `700 ${size}px Oswald`; g.textAlign = align; g.textBaseline = 'middle'; if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.lineJoin = 'round'; g.strokeText(s, 0, 0); } g.fillStyle = fill; g.fillText(s, 0, 0); }, { r, a, s: z }); }
/** Gold scissors, (x, y) is the pivot, blades look to +x. */
export function scissors(g, x, y, s, r, open) { at(g, x, y, () => { for (const q of [-1, 1]) { g.save(); g.rotate(q * open); shape(g, `M-16 ${-q * 9} L150 ${-q * 1} Q166 ${q * 3} 148 ${q * 9} L-16 ${q * 11} Z`, { fill: q < 0 ? '#ffe2a0' : '#e0a43c', stroke: P.gold, lw: 3, glow: 8 }); line(g, [[-10, 0], [-58, -q * 4]], { color: P.gold, lw: 15, glow: 6 }); g.strokeStyle = P.gold; g.lineWidth = 12; g.beginPath(); g.ellipse(-94, -q * 8, 38, 26, 0, 0, 7); g.stroke(); g.restore(); } g.fillStyle = '#7a4a1c'; g.beginPath(); g.arc(0, 0, 7, 0, 7); g.fill(); }, { s, r }); }
/** Theatre curtains on both sides; k: 0 closed, 1 open. */
export function curtains(g, T, k, { inner = 330 } = {}) { for (const q of [-1, 1]) for (let i = 7; i >= 0; i--) { const x = W / 2 + q * (lerp(40, inner, k) + i * 62), s = 9 * Math.sin(T * 1.3 + i); shape(g, `M${x - 42} -300 C${x - 46 + s} 900 ${x - 34 - s} 1400 ${x - 48} 2050 L${x + 48} 2050 C${x + 34 - s} 1400 ${x + 46 + s} 900 ${x + 42} -300 Z`, { fill: i % 2 ? '#6a0c30' : '#96143f', lw: 3, glow: 6 }); } }

// ------------------------------------------------------------------ player
let words;
export function boot(g, song) { g.font = '700 100px Oswald'; words = song.pages.map((rows) => { let size = 158; const wide = rows.map((r) => r.map(([s]) => g.measureText(s).width)); wide.forEach((w) => { const t = w.reduce((a, b) => a + b, 0) + (w.length - 1) * 25; size = Math.min(size, 90000 / t); }); return { size, from: rows[0][0][1], rows: rows.map((r, i) => r.map(([s, t, hot], j) => ({ s, t, hot, w: wide[i][j] * size / 100 }))) }; }); words.forEach((p, i) => { const last = p.rows.at(-1).at(-1).t; p.to = Math.min((words[i + 1]?.from ?? 1e9) - 0.02, last + 1.9); }); }
function text(g, t) {
  const p = words.findLast((q) => t >= q.from - 0.02); if (!p || t > p.to) return; const gone = clamp((p.to - t) / 0.12); g.save(); g.globalAlpha = gone; g.font = `700 ${p.size}px Oswald`; g.textBaseline = 'middle'; g.textAlign = 'left';
  p.rows.forEach((row, i) => { const show = row.map((w) => (w.t === 0 ? 1 : out(clamp((t - w.t + 0.02) / 0.16)))), gap = p.size * 0.25; let x = W / 2 - row.reduce((a, w, j) => a + (w.w + (j ? gap : 0)) * show[j], 0) / 2; const y = 250 + i * p.size * 1.16; row.forEach((w, j) => { const k = show[j]; if (j) x += gap * k; if (k > 0.01) { g.save(); g.globalAlpha *= k; g.translate(x + w.w * k / 2, y + 26 * (1 - k)); const z = (0.86 + 0.14 * k) * (w.hot ? 1 + 0.07 * Math.exp(-Math.max(0, t - w.t) * 7) : 1); g.scale(z, z); g.shadowColor = 'rgba(5,1,8,.9)'; g.shadowBlur = 22; g.fillStyle = w.hot ? '#ff3a68' : P.cream; g.fillText(w.s, -w.w / 2, 0); g.fillText(w.s, -w.w / 2, 0); g.restore(); } x += w.w * k; }); }); g.restore();
}
export function draw(g, buf, song, t, end) {
  const S = song.scenes, i = Math.max(0, S.findLastIndex((s) => t >= s[0])), X = 0.13; // soft cut around the change
  const paint = (x, j) => { const [from, fn] = S[j], to = S[j + 1]?.[0] ?? end; x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none'; x.shadowBlur = 0; x.save(); fn(x, t - from, { T: t, at: (s) => s - from, len: to - from }); x.restore(); };
  paint(g, i); let j = -1, k = 0; if (i && t - S[i][0] < X) { j = i - 1; k = 0.5 * (1 - (t - S[i][0]) / X); } else if (S[i + 1] && S[i + 1][0] - t < X) { j = i + 1; k = 0.5 * (1 - (S[i + 1][0] - t) / X); }
  if (j >= 0) { paint(buf.getContext('2d'), j); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = k; g.drawImage(buf, 0, 0); g.globalAlpha = 1; }
  g.setTransform(1, 0, 0, 1, 0, 0); const f = g.createLinearGradient(0, 0, 0, 760); f.addColorStop(0, 'rgba(7,3,13,.8)'); f.addColorStop(0.55, 'rgba(7,3,13,.42)'); f.addColorStop(1, 'rgba(7,3,13,0)'); g.fillStyle = f; g.fillRect(0, 0, W, 760); text(g, t);
}
