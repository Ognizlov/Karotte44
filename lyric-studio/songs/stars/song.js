// Style 4. Two with wings fly too close to a star, one picture per line. Words (text.js) and sound are not in the repo.
import { W, H, clamp, lerp, out, inn, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, night, moon, city, roof, shower, drift, figure, cloud, stride, fade, look, mod1, mix, turn, blink, box, label, scissors } from '../../engine/moonlight.js';
import pages from './text.js';

const BEAT = 1.055, beat = (T) => mod1((T - 0.77) / BEAT), hit = (T) => Math.exp(-5 * beat(T)), ROSE = '#e01f58', DRESS = '#c81b52', FEATHER = ['#ffdfe6', '#ffb9c9', '#ff9fb4'];

function feather(g, x, y, L, r, { fill = FEATHER[0], burn = 0, a = 1 } = {}) { at(g, x, y, () => { const w = L * 0.13; shape(g, `M0 0 C${L * 0.25} ${-w * 1.1} ${L * 0.8} ${-w * 1.2} ${L} 0 C${L * 0.78} ${w} ${L * 0.25} ${w * 0.9} 0 0 Z`, { fill, stroke: P.hot, lw: 2.5, glow: 5 }); line(g, [[L * 0.06, 0], [L * 0.86, 0]], { color: P.hot, lw: 2, glow: 0, a: 0.6 }); if (burn > 0) { glow(g, L, 0, L * 0.3, P.gold, burn); shape(g, `M${L * 0.74} ${w * 0.8} C${L * 0.9} ${w * 0.5} ${L * 0.86} ${-w} ${L * 1.02} ${-w * 1.3} C${L * 1.02} ${-w * 0.4} ${L * 1.16} 0 ${L * 1.04} ${w * 0.5} C${L * 0.96} ${w * 1.2} ${L * 0.82} ${w * 1.2} ${L * 0.74} ${w * 0.8} Z`, { fill: P.gold, stroke: '#ff8a5c', lw: 3, a: burn }); } }, { r, a }); }
/** Pair of wings at a back. flap -1..1, lost 0..1: that many feathers are gone. */
function wings(g, x, y, s, r, flap, { burn = 0, lost = 0 } = {}) { at(g, x, y, () => { for (const q of [-1, 1]) { g.save(); g.scale(q, 1); for (let l = 0; l < 2; l++) for (let i = 7; i >= 0; i--) { const u = i / 7; if (((i * 5 + l * 3) % 8) / 8 < lost) continue; feather(g, 18 + 16 * u, -6 + 42 * u, lerp(l ? 190 : 330, l ? 90 : 140, u), lerp(-1.05, 0.8, u) + flap * lerp(0.42, 0.16, u), { fill: FEATHER[l ? 0 : 1 + i % 2], burn: l ? 0 : burn * (i < 5 ? 1 : 0.4) }); } g.restore(); } }, { s, r }); }
function star(g, x, y, R, T, hot) { glow(g, x, y, R * 2.1, P.gold, 0.35 + 0.2 * hot); for (let i = 0; i < 16; i++) { const a = i * TAU / 16 + T * 0.35, d = R * (1.18 + 0.05 * Math.sin(T * 6 + i)), e = d + R * (i % 2 ? 0.2 : 0.38) * (1 + 0.7 * hot); line(g, [[x + d * Math.cos(a), y + d * Math.sin(a)], [x + e * Math.cos(a), y + e * Math.sin(a)]], { color: i % 2 ? '#ff8a5c' : P.gold, lw: 13, glow: 12 }); }
  const p = (k) => { const L = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * TAU / 10 + 0.1 * Math.sin(T * 1.2), d = R * k * (i % 2 ? 0.58 : 1); L.push([x + d * Math.cos(a), y + d * Math.sin(a)]); } const q = new Path2D(); L.forEach((v, i) => { const n = L[(i + 1) % 10], m = mix(v, n, 0.5); i ? 0 : q.moveTo(...mix(L[9], v, 0.5)); q.quadraticCurveTo(...v, ...m); }); q.closePath(); return q; }; shape(g, p(1.16), { fill: '#ffb03c', stroke: '#ff8a5c', lw: 7, glow: 30 }); shape(g, p(0.8), { fill: '#ffcf68', stroke: null }); shape(g, p(0.42), { fill: '#ffe7a8', stroke: null }); }

// ---- 1: wings, and a star that is far too close
function rise(g, t, c) {
  const T = c.T, near = ease(T / 2.4), fl = cue(T, 2.46, 0.5), lost = ease((T - 2.5) / 0.8) * 0.8, dr = Math.max(0, T - 2.95), fall = 620 * dr * dr, sh = fl > 0 ? 9 * Math.exp(-(T - 2.46) * 4) * Math.sin(T * 60) : 0; night(g, T, { stars: 90 });
  cam(g, 540 + sh, 1040, lerp(1.08, 1, ease(T / 0.8)), () => {
    for (let i = 0; i < 26; i++) { const r = rng(i + 9), x = r() * 1180 - 50, v = 700 + 900 * r(), y = ((r() * 2200 + T * v) % 2200) - 100, L = 40 + 80 * r(); line(g, [[x, y], [x, y - L]], { color: i % 3 ? P.rose : P.gold, lw: 3, glow: 4, a: 0.5 }); }
    for (let i = 0; i < 6; i++) { const y = ((i * 430 + T * 520) % 2500) - 250; cloud(g, [40, 1030, 150, 930, -20, 1060][i], y + 300, 1.05 + 0.15 * (i % 3), { a: clamp((y - 560) / 260) }); }
    const X = lerp(880, 840, near), Y = lerp(720, 860, near), R = lerp(170, 235, near) * (1 + 0.05 * hit(T) + 0.13 * fl); star(g, X, Y, R, T, 0.5 * hit(T) + fl); shower(g, X, Y, T - 2.46, { n: 46, v: 1500, hearts: 0.2, life: 1.6 });
    const up = lerp(220, 0, out(clamp(T / 1.1))) + 14 * Math.sin(T * 3) + fall, fp = Math.sin((T - 0.77) * TAU / (BEAT / 2)), burn = ease((T - 1.1) / 1.1), k = ease((T - 2.5) / 0.3), r = lerp(0.36, 0.2, k), q = T * 5;
    const gp = [300, 1700 + up], bp = [540, 1650 + up], sc = 0.92, rt = (p, h, s) => { const [a, b] = turn([0, -h * s], r); return [p[0] + a, p[1] + b]; }; const M = mix([578, 1385 + up], [470, 1375 + up], 0.35 * k);
    const rr = rng(4); for (let i = 0; i < 24; i++) { const u = T - (i < 8 ? 1.2 + i * 0.16 : 2.5 + 0.03 * i), o = i % 2 ? rt(bp, 430, sc) : rt(gp, 380, sc), vx = (rr() - 0.5) * 560, vy = 120 + 240 * rr(), sd = rr(); if (u > 0) feather(g, o[0] + (i % 3 - 1) * 170 + vx * (1 - Math.exp(-u * 1.5)) + 40 * Math.sin(u * 3 + i), 1230 - 60 + vy * u + 90 * sd, 70 + 60 * sd, u * (sd - 0.5) * 5 + i, { fill: FEATHER[i % 3], burn: i % 3 ? 0 : 0.8, a: clamp(u * 6) * clamp((2.2 - u) * 2) }); }
    wings(g, ...rt(bp, 430, sc), 0.9, r, fp, { burn, lost }); const B = figure(g, 'boy', { x: bp[0], y: bp[1], s: sc, r, T, head: lerp(-0.12, 0.12, k), hr: mix([bp[0] + 372, 1068 + up], [bp[0] + 330, 1180 + up], k), hl: M, late: [0, 1], feet: [[-10 + 12 * Math.sin(q), 8], [-26 - 12 * Math.sin(q), -18]] });
    wings(g, ...rt(gp, 380, sc), 0.82, r, fp, { burn: burn * 0.8, lost }); const A = figure(g, 'girl', { x: gp[0], y: gp[1], s: sc, r, T, wind: 0.35, head: lerp(-0.14, 0.1, k), wear: DRESS, hr: M, hl: mix([gp[0] - 70, 1470 + up], [gp[0] - 60, 1200 + up], k), late: [1], feet: [[-8 + 10 * Math.sin(q + 1), 6], [-30 - 10 * Math.sin(q), -14]] });
    look(g, B, 'boy', sc, 1, lerp(-0.12, 0.12, k), lerp(0.1 + 0.9 * blink(T, 0.6), -0.3, k), r); look(g, A, 'girl', sc, 1, lerp(-0.14, 0.1, k), lerp(0.1 + 0.9 * blink(T), -0.3, k), r); B.arms[0](); A.arms[1](); B.arms[1]();
  }); drift(g, T, 14, 3, { hearts: 0.3 });
}

// ---- 2: everybody looks the same, except her
function crowd(g, t, c) {
  const T = c.T, on = ease((T - 5.0) / 0.35), you = cue(T, 6.8, 0.5, back), part = ease((T - 6.1) / 1.0); night(g, T, { stars: 130 });
  cam(g, lerp(560, 575, on), 1080, lerp(0.98, 1.12, ease((T - 4) / 3.2)), () => {
    moon(g, 540, 1050, lerp(380, 430, part)); city(g, 1650, T, { seed: 19, h: 0.8 }); roof(g, 1650, { rail: 0 });
    const gx = lerp(150, 400, ease((T - 3.6) / 2.2)), ph = (gx - 150) / 130;
    fade(g, lerp(0.62, 0.0, part), (x) => { for (let l = 0; l < 2; l++) for (let i = 0; i < 9; i++) { const s = l ? 0.98 : 0.8, v = l ? 62 : -48, u = mod1((i * 158 + 70 * l + T * v) / 1422) * 1422 - 170, d = part * (u < 540 ? -260 : 260), w = T * 1.15 + i * 0.37; figure(x, 'boy', { x: u + d, y: l ? 1672 : 1625, s, dir: l ? 1 : -1, T: i, head: 0.12, bob: -4 * Math.abs(Math.sin(w * TAU)), feet: stride(w, 30), al: [-16 - 14 * Math.sin(w * TAU), 170], ar: [16 + 14 * Math.sin(w * TAU), 170] }); } });
    if (on > 0) { g.save(); g.globalAlpha = 0.2 * on; const f = g.createLinearGradient(0, 600, 0, 1700); f.addColorStop(0, 'rgba(255,198,92,0)'); f.addColorStop(1, P.gold); g.fillStyle = f; g.beginPath(); g.moveTo(gx - 30, 600); g.lineTo(gx + 30, 600); g.lineTo(gx + 210, 1700); g.lineTo(gx - 210, 1700); g.fill(); g.restore(); g.save(); g.globalAlpha = on; g.strokeStyle = P.gold; g.lineWidth = 6; g.beginPath(); g.ellipse(gx, 1704, 200, 34, 0, 0, 7); g.stroke(); g.restore(); }
    shower(g, 600, 1230, T - 6.8, { n: 40, v: 1150, hearts: 0.8, life: 1.4 }); const walk = clamp((5.8 - T) * 3), H = [610, 1270], hx = lerp(840, 800, part), hd = lerp(0.14, -0.04, on), ha = -0.06;
    const A = figure(g, 'girl', { x: gx, y: 1700 - 5 * walk * Math.abs(Math.sin(ph * TAU)), s: 1.12, T, wind: 0.5 + 0.2 * walk, wear: DRESS, head: ha, feet: stride(ph, 34 * walk), hr: mix([gx + 60, 1390], H, ease((T - 6.3) / 0.5)), hl: [gx - 80, 1390], late: [1] }); look(g, A, 'girl', 1.12, 1, ha, 0.05 + 0.95 * blink(T, 0.4));
    for (let i = 0; i < 7; i++) { const a = i * TAU / 7 + T * 0.8; spark(g, gx + 205 * Math.cos(a), 1330 + 330 * Math.sin(a), 24 * on * (0.7 + 0.4 * Math.sin(T * 5 + i)), { halo: 0.5 }); }
    const B = figure(g, 'boy', { x: hx, y: 1700, s: 1.1, dir: -1, T, head: hd, hr: mix([hx - 60, 1420], H, ease((T - 6.4) / 0.45)), hl: [hx + 90, 1410], late: [1] }); look(g, B, 'boy', 1.1, -1, hd, on > 0 ? lerp(0.5, -0.3, on) * (1 - you) + 0.05 * you : 0.5); A.arms[1](); B.arms[1](); if (you > 0) heart(g, hx, 1700 - 690 * 1.1 - 88, 0.56 * you * (1 + 0.12 * hit(T)), { fill: ROSE, stroke: P.gold, lw: 5, halo: 0.5 });
  }); drift(g, T, 20, 7, { hearts: 0.5 });
}

// ---- 3: both fall, hand in hand
function falling(g, t, c) {
  const T = c.T, k = ease((T - 9.3) / 1.3), dive = ease((T - 10.7) / 0.4), v = 1100 + 500 * k, sw = 0.16 * Math.sin(T * 2.6) * (1 - 0.6 * k), sh = 4 * k * Math.sin(T * 47); night(g, T, { stars: 60 });
  cam(g, 540 + sh, 1060, lerp(0.95, 1.12, ease((T - 7.6) / 2.8)), () => {
    for (let i = 0; i < 40; i++) { const r = rng(i + 31), x = r() * 1300 - 110, u = r(), L = 90 + 190 * r(), y = 2100 - ((u * 2400 + T * v * (0.7 + 0.8 * r())) % 2400); line(g, [[x, y], [x, y + L]], { color: i % 4 ? P.pink : P.gold, lw: 4, glow: 6, a: 0.6 }); }
    for (let i = 0; i < 5; i++) { const y = 2050 - ((i * 560 + T * v * 0.75) % 2700); cloud(g, [30, 1040, 110, 980, -10][i], y, 1.15, { a: clamp((y - 480) / 260) }); }
    const M = [540, 1085], D = 210 * dive; g.save(); g.translate(0, D); const rot = [2.5 + sw, -2.5 + sw * 0.7], C = [[lerp(250, 300, k), 1050 + 26 * Math.sin(T * 2.1)], [lerp(830, 780, k), 1050 - 26 * Math.sin(T * 2.1) * (1 - k)]];
    for (const [i, [x, y]] of C.entries()) { const e = turn([0, 300], rot[i]); for (let n = 0; n < 9; n++) { const u = n / 9, px = x + e[0] * (0.7 + u * 0.5) + 20 * Math.sin(T * 9 + n + i), py = y + e[1] * 0.7 - u * 620; spark(g, px, py, 34 * (1 - u) + 6, { halo: 0.5, a: 1 - u }); } const L = []; for (let n = 0; n < 12; n++) L.push([x + e[0] * 0.8 + 14 * Math.sin(T * 8 - n * 0.7 + i), y + e[1] * 0.8 - n * 56]); for (const [o, w, q] of [[-26, 10, 0.5], [0, 20, 0.8], [26, 10, 0.5]]) line(g, L.slice(0, o ? 8 : 12).map(([a, b]) => [a + o, b]), { color: o ? '#ff8a5c' : P.gold, lw: w, glow: 16, a: q }); }
    const loc = (i, p) => turn([p[0] - C[i][0], p[1] - C[i][1]], -rot[i]), ease1 = ease((T - 9.45) / 0.7), fl = 30 * Math.sin(T * 13); let A, B;
    at(g, ...C[0], () => { A = figure(g, 'girl', { x: 0, y: 300, s: 1, T, wind: 0.05, swing: 0.5, wear: DRESS, head: 0.1, hl: mix([-210, -170 + fl], loc(0, M), ease1), hr: [180, -190 - fl], late: [0], feet: [[10 * Math.sin(T * 11), -10], [-12 * Math.sin(T * 11), -30]] }); look(g, A, 'girl', 1, 1, 0.1, lerp(-0.3, 0.1, ease1)); }, { r: rot[0] });
    at(g, ...C[1], () => { B = figure(g, 'boy', { x: 0, y: 310, s: 0.95, dir: -1, T, head: 0.1, hl: mix([210, -190 - fl], loc(1, M), ease1), hr: [-190, -210 + fl], late: [0], feet: [[12 * Math.sin(T * 10), -10], [-12 * Math.sin(T * 10), -30]] }); look(g, B, 'boy', 0.95, -1, 0.1, lerp(-0.3, 0.1, ease1)); B.arms[0](); }, { r: rot[1] });
    at(g, ...C[0], () => A.arms[0](), { r: rot[0] }); glow(g, ...M, 120, P.gold, 0.5 * ease1); if (T > 10.1) for (let i = 0; i < 4; i++) { const q = mod1(T * 1.6 + i / 4); heart(g, M[0] + 40 * Math.sin(i * 4 + T * 3), M[1] - 40 - 360 * q, 0.2 + 0.1 * (i % 2), { fill: i % 2 ? P.gold : P.hot, a: Math.sin(q * Math.PI) }); } g.restore();
    for (let i = 0; i < 9; i++) { const r = rng(i + 70), y = 1950 - ((r() * 1700 + T * 620 * (0.7 + 0.6 * r())) % 1700); feather(g, r() * 1080 + 40 * Math.sin(T * 2 + i), y, 80 + 40 * r(), T * (r() - 0.5) * 6 + i, { fill: FEATHER[i % 3], burn: i % 2 ? 0.7 : 0, a: 0.9 * clamp((y - 400) / 250) }); }
  });
}

// ---- 4: the crater is a heart
function crater(g, t, c) {
  const T = c.T, u = T - 11.06, sh = u > 0 ? 26 * Math.exp(-u * 5) * Math.sin(u * 62) : 0, pop = ease((u - 0.12) / 0.35), X = 540, Y = 1420; night(g, T, { stars: 170 });
  cam(g, 540, 1090 + sh, lerp(1.14, 1, out(clamp(u / 0.8))), () => {
    moon(g, 540, 1010, 330); city(g, 1290, T, { seed: 61, h: 0.5 }); const hp = new Path2D(), HP = new Path2D('M0 78 C-30 48 -86 12 -86 -32 C-86 -66 -60 -84 -36 -84 C-18 -84 -6 -74 0 -60 C6 -74 18 -84 36 -84 C60 -84 86 -66 86 -32 C86 12 30 48 0 78 Z'); hp.addPath(HP, new DOMMatrix([4.5, 0, 0, 2.5, X, Y]));
    g.fillStyle = '#16060f'; g.fillRect(-300, 1290, 1700, 1000); line(g, [[-300, 1290], [1400, 1290]], { lw: 6 }); const r0 = rng(12);
    for (let i = 0; i < 16; i++) { const a = i * TAU / 16 + 0.2 * r0(), L = [], n = 5, far = (150 + 210 * r0()) * out(clamp(u / 0.25)); for (let j = 0; j <= n; j++) { const d = j / n, px = X + Math.cos(a) * (330 + far * d) + (j % 2 ? 14 : -14), py = Y + Math.sin(a) * (190 + far * 0.5 * d) + (j % 2 ? 8 : -8); if (py > 1296) L.push([px, py]); } line(g, L, { color: i % 3 ? P.pink : P.gold, lw: 6, glow: 10 }); }
    shape(g, hp, { fill: '#4f0b2c', stroke: P.hot, lw: 9, glow: 34 }); g.save(); g.clip(hp); const f = g.createRadialGradient(X, Y + 60, 20, X, Y, 420); f.addColorStop(0, '#ff5c8e'); f.addColorStop(0.6, '#a3123f'); f.addColorStop(1, '#3b0522'); g.fillStyle = f; g.fillRect(0, 1100, 1080, 700); g.restore();
    for (let i = 0; i < 10; i++) { const s = rng(i + 20), x = s() * 1080, y = 760 + 420 * u * (0.5 + 0.6 * s()) + 200 * s(); feather(g, x + 50 * Math.sin(T * 2 + i), y, 70 + 40 * s(), 0.6 * Math.sin(T * 2.4 + i) + i, { fill: FEATHER[i % 3], burn: i % 2 ? 0 : 0.6, a: clamp((1290 - y) / 120 + 1) * 0.95 }); }
    const r = rng(6); for (let i = 0; i < 30; i++) { const a = -Math.PI * (0.06 + 0.88 * r()), v = 500 + 900 * r(), px = X + Math.cos(a) * (220 + v * u), py = Y - 40 + Math.sin(a) * v * u + 1500 * u * u, sz = 12 + 22 * r(); if (u > 0 && py < 1900) at(g, px, py, () => shape(g, 'M-1 -.8 L.7 -1 L1 .5 L-.2 1 Z', { fill: i % 3 ? '#4f0b2c' : '#a3123f', stroke: P.pink, lw: 0.14, glow: 6 }), { s: sz, r: u * 6 + i }); }
    const lo = lerp(300, 0, out(pop)), tk = ease((T - 11.75) / 0.3), hd = [lerp(0.16 * Math.sin(T * 7), 0.06, tk), lerp(-0.16 * Math.sin(T * 7 + 1), 0.06, tk)], top = new Path2D(); top.rect(-300, -300, 1700, Y + 300); top.addPath(hp); g.save(); g.clip(top); const br = 4 * Math.sin(T * 5);
    const B = figure(g, 'boy', { x: 668, y: 1735 + lo + br, s: 1.02, dir: -1, T, head: hd[1], hr: [lerp(590, 556, tk), 1370 + lo], hl: [806, 1370 + lo], late: [1] }); look(g, B, 'boy', 1.02, -1, hd[1], lerp(0.5, 0.05 + 0.95 * blink(T, 0.9, 1.6), tk)); const A = figure(g, 'girl', { x: 424, y: 1680 + lo - br, s: 1.05, T, wind: 0.28, wear: DRESS, head: hd[0], hl: [300, 1370 + lo], hr: [lerp(500, 540, tk), 1374 + lo], late: [1] }); look(g, A, 'girl', 1.05, 1, hd[0], lerp(0.5, 0.05 + 0.95 * blink(T, 0.4, 1.6), tk)); B.arms[1](); A.arms[1](); g.restore();
    g.save(); g.beginPath(); g.rect(-300, Y - 10, 1700, 900); g.clip(); shape(g, hp, { fill: null, stroke: P.hot, lw: 6, glow: 20 }); g.restore(); for (const [n, h] of [[0, A.head], [1, B.head]]) for (let i = 0; i < 4; i++) { const a = T * 4.5 + i * TAU / 4 + n, z = Math.sin(a); spark(g, h[0] + 92 * Math.cos(a), h[1] - 92 + 22 * z, (24 + 6 * z) * pop * (1 - 0.5 * tk), { halo: 0.5 }); }
    if (tk > 0) heart(g, 545, 930 - 30 * tk, 0.55 * tk * (1 + 0.15 * hit(T)), { fill: ROSE, stroke: P.gold, lw: 5, halo: 0.5 });
  }); drift(g, T, 14, 9, { hearts: 0.5 });
}

// ---- 5: she cuts the thread
function lose(g, t, c) {
  const T = c.T, cut = T - 12.98, sn = cut > 0 ? clamp(cut / 0.1) : 0, go = ease((T - 13.35) / 0.4), wx = 850 + 330 * clamp((T - 13.5) / 1.3) ** 1.2, ph = (wx - 850) / 150, turnK = clamp((T - 13.25) / 0.25), d0 = -Math.cos(Math.PI * turnK), D = Math.abs(d0) < 0.12 ? 0.12 : d0; night(g, T, { stars: 160 });
  cam(g, 540, 1080, lerp(1.12, 1.0, ease((T - 13.1) / 1.2)) + 0.02 * hit(T), () => {
    moon(g, 540, 1050, 410); city(g, 1660, T, { seed: 47, h: 0.75 }); roof(g, 1660);
    const ha = [250, 1300 + 6 * Math.sin(T * 2)], hb = [748, 1290], P0 = [452, 1352], sd = 0.16 * go, hd = lerp(-0.05, 0.24, ease((T - 13.3) / 0.6));
    fade(g, 1 - 0.75 * ease((T - 13.8) / 0.9), (x) => { const B = figure(x, 'boy', { x: wx, y: 1700 - 5 * go * Math.abs(Math.sin(ph * TAU)), s: 1.1, dir: D, T, head: lerp(0, 0.2, go), feet: stride(ph, 36 * go), hr: go > 0.5 ? [wx + 50, 1420] : hb, hl: [wx + (go > 0.5 ? -50 : 80), 1420], late: [0, 1] }); look(x, B, 'boy', 1.1, D, lerp(0, 0.2, go), cut > 0 && go < 0.3 ? -0.3 : 0.15 + 0.6 * go); B.arms[0](); B.arms[1](); });
    const A = figure(g, 'girl', { x: 300, y: 1700, s: 1.14, T, wind: 0.42, wear: DRESS, head: hd, r: sd * 0.2, hl: ha, hr: mix([392, 1352], [430, 1420], ease((T - 13.5) / 0.5)), late: [0, 1] }); look(g, A, 'girl', 1.14, 1, hd, 0.1 + 0.9 * blink(T, 0.2) + 0.45 * go);
    const th = (L) => { line(g, L, { color: '#7d0e34', lw: 13, glow: 0 }); line(g, L, { color: P.hot, lw: 7, glow: 14 }); }, sag = (x) => 1300 + 66 * Math.sin(Math.PI * clamp((x - 250) / 498)), cx = 560, drop = cut > 0 ? 260 * ease(cut / 0.5) : 0;
    const left = [], right = []; for (let i = 0; i <= 14; i++) { const u = i / 14, x = lerp(ha[0], cx, u); left.push([lerp(x, ha[0] + 26 * Math.sin(u * 9 + T * 3) * u, ease(cut / 0.5)), lerp(sag(x), ha[1] + u * 330, ease(cut / 0.5))]); } const e = go > 0.5 ? [wx + 50, 1420] : hb; for (let i = 0; i <= 10; i++) { const u = i / 10, x = lerp(hb[0], cx, u); right.push([lerp(x, e[0] + 20 * Math.sin(u * 8 - T * 6) * u - 90 * u * go, ease(cut / 0.5)), lerp(sag(x), e[1] + u * 210, ease(cut / 0.5))]); }
    th(left); fade(g, 1 - 0.75 * ease((T - 13.8) / 0.9), (x) => { line(x, right, { color: P.hot, lw: 7, glow: 14 }); heart(x, ...right[0], 0.15, { fill: P.gold }); }); heart(g, ...ha, 0.15, { fill: P.gold }); A.arms[0]();
    if (cut < 0) heart(g, 640, sag(640) + 2, 0.34, { fill: ROSE, stroke: P.gold, lw: 4 }); else if (cut < 1.1) { for (const q of [-1, 1]) at(g, 640 + q * 60 * cut, 1352 + 900 * cut * cut, () => { const p = new Path2D(); p.rect(q < 0 ? -90 : 0, -90, 90, 180); g.save(); g.clip(p); heart(g, 0, 0, 0.34, { fill: ROSE, stroke: P.gold, lw: 4 }); g.restore(); }, { r: q * cut * 2, a: clamp(1.1 - cut) * 2 > 1 ? 1 : clamp(1.1 - cut) * 2 }); }
    const sp = A.hands[1]; scissors(g, sp[0] + 92, sp[1] - 2 + 30 * 0, 0.92, lerp(-0.06, 0.7, ease((T - 13.5) / 0.5)), lerp(0.42, 0.03, sn) + 0.06 * Math.sin(T * 9) * (1 - sn)); A.arms[1](); if (cut > 0 && cut < 0.5) for (let i = 0; i < 10; i++) { const a = i * TAU / 10, d = 40 + 260 * out(clamp(cut / 0.5)); spark(g, 590 + Math.cos(a) * d, 1356 + Math.sin(a) * d * 0.8, 30 * (1 - cut * 2), { halo: 0.5 }); }
  }); drift(g, T, 20, 11, { hearts: 0.3 });
}

// ---- 6: nobody is a toy, she opens the box
function toy(g, t, c) {
  const T = c.T, op = ease((T - 15.5) / 0.35), x0 = 560, pr = T > 15.18 ? Math.exp(-(T - 15.18) * 5) : 0, out1 = ease((T - 15.75) / 0.6), no = cue(T, 15.5, 0.35, back); night(g, T, { stars: 130 });
  cam(g, 540, 1060, lerp(0.96, 1.08, ease(t / 2.2)) + 0.015 * hit(T), () => {
    moon(g, 560, 1010, 470, { a: 0.85 }); g.fillStyle = '#12050f'; g.fillRect(-300, 1690, 1700, 800); line(g, [[-300, 1690], [1400, 1690]], { lw: 6 });
    const bx = 340, by = 640, bw = 560, bh = 1050; shape(g, box(bx, by, bw, bh, 20), { fill: '#a3123f', stroke: P.hot, lw: 7, glow: 24 }); shape(g, `M${bx + 180} ${by} L${bx + 210} ${by - 46} L${bx + 350} ${by - 46} L${bx + 380} ${by} Z`, { fill: '#a3123f', stroke: P.hot, lw: 5 });
    shape(g, box(bx + 40, by + 190, bw - 80, 760, 30), { fill: '#2a0a20', stroke: P.gold, lw: 6, glow: 10 }); g.save(); g.clip(box(bx + 40, by + 190, bw - 80, 760, 30)); for (let i = 0; i < 9; i++) for (let j = 0; j < 12; j++) heart(g, bx + 60 + i * 58 + (j % 2) * 29, by + 215 + j * 66, 0.1, { fill: '#5a1030' }); glow(g, x0 + 60, by + 560, 420, P.hot, 0.35); g.restore();
    label(g, 'SOMEBODY', bx + bw / 2, by + 98, 118, { fill: P.cream, stroke: '#5a0d2c', lw: 12 }); label(g, 'ONLY TO PLAY WITH', bx + bw / 2, by + 168, 26, { fill: P.gold });
    shower(g, x0 + 60, 1200, T - 15.5, { n: 44, v: 1350, hearts: 0.8, life: 1.7 });
    const bX = lerp(620, 600, out1), stiff = 1 - op, hy = 1310 + 4 * Math.sin(T * 3) * op, B = figure(g, 'boy', { x: bX, y: 1584 + 20 * out1, s: 1.02, dir: -1, T: T * op, head: lerp(0, -0.05 + 0.03 * Math.sin(T * 4), op), hr: mix([bX - 150, 1260], [392, 1330], out1), hl: mix([bX + 150, 1260], [bX + 170, 960 + 20 * Math.sin(T * 12)], out1), late: [0, 1] }); look(g, B, 'boy', 1.02, -1, 0, op > 0 ? lerp(0.5, 0.05, op) : 0.55);
    if (stiff > 0) for (const [x, y] of [[bX - 130, 1262], [bX + 130, 1262]]) line(g, [[x - 24, y - 26], [x + 22, y + 26]], { color: P.gold, lw: 9, glow: 6, a: stiff });
    g.save(); g.clip(box(bx + 40, by + 190, bw - 80, 760, 30)); g.globalAlpha = 0.5; for (const o of [70, 130, 330]) line(g, [[bx + o + 90, by + 190], [bx + o - 160, by + 950]], { color: '#ffd3dc', lw: o === 130 ? 8 : 20, glow: 0, a: 0.3 * stiff }); g.restore(); B.arms[1](); B.arms[0]();
    if (op > 0) for (const q of [-1, 1]) { const w = 240 * Math.cos(op * 1.9), px = q < 0 ? bx + 40 : bx + bw - 40; shape(g, `M${px} ${by + 190} L${px - q * w} ${by + 190 - 46 * op} L${px - q * w} ${by + 950 + 46 * op} L${px} ${by + 950} Z`, { fill: 'rgba(255,143,170,.16)', stroke: P.rose, lw: 4, glow: 8 }); }
    at(g, bx + bw / 2, 1626, () => { shape(g, box(-150, -44, 300, 88, 44), { fill: no > 0 ? '#4a3340' : P.hot, stroke: P.gold, lw: 6, glow: 18 }); label(g, 'USE ME', 0, 3, 56, { fill: no > 0 ? '#a98a98' : P.cream }); if (no > 0) for (const q of [-1, 1]) line(g, [[-176, -q * 62], [lerp(-176, 176, clamp(no)), q * lerp(-62, 62, clamp(no))]], { color: P.gold, lw: 15, glow: 14 }); }, { s: 1 + 0.12 * pr + 0.05 * hit(T) });
    const hg = lerp(0.05, -0.05, op), rch = ease((T - 14.9) / 0.35), A = figure(g, 'girl', { x: 180, y: 1740, s: 1.12, T, wind: 0.45, wear: DRESS, head: hg, hr: mix(mix([250, 1430], [372, 1350], rch), [382, 1326], op), hl: [100, 1440], late: [1] }); look(g, A, 'girl', 1.12, 1, hg, op > 0 ? 0.05 : 0.1 + 0.9 * blink(T, 0.3)); A.arms[1]();
  }); drift(g, T, 20, 13, { hearts: 0.5 });
}

export default { title: 'too close to the stars', style: 4, pages, scenes: [[0, rise], [3.5, crowd], [7.45, falling], [11.02, crater], [12.15, lose], [14.6, toy]] };
