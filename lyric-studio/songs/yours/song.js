// Style 4. A small love story under a pink moon. The words (text.js) and the sound are not in the repo.
import { W, H, clamp, lerp, out, inn, back, cue, rng, at } from '../../engine/lib.js';
import { P, TAU, ease, cam, shape, line, glow, spark, heart, HEART, onHeart, night, moon, city, roof, shower, drift, figure, stride, butterfly } from '../../engine/moonlight.js';
import pages from './text.js';

/** Runs fn without drawing, only to learn where things are. */
const probe = (g, fn) => { g.save(); g.beginPath(); g.rect(0, 0, 0, 0); g.clip(); const r = fn(); g.restore(); return r; };
const pt = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];

// he holds her hair, and stars settle in it
function hair(g, t, c) {
  const T = c.T, z = lerp(1.3, 1.02, ease(t / 1.5)) + 0.16 * ease((t - c.at(2.5)) / 1.5), dev = cue(t, c.at(2.63), 0.5); night(g, T);
  cam(g, lerp(470, 510, ease(t / 1.5)), lerp(1010, 1040, ease(t / 1.5)) - 20 * ease((t - 2.4) / 1.5), z, () => {
    moon(g, 560, 920, 335); city(g, 1560, T, { seed: 4, drift: -6 * t }); roof(g, 1560);
    const her = { x: 735, y: 1560, s: 1.15, T, len: 0.9, wind: 0.9 + 0.06 * Math.sin(T), head: -0.05 - 0.07 * dev, bob: 2 * Math.sin(T * 2), al: [-16, 160], ar: [lerp(30, -44, dev), lerp(160, 62, dev)] };
    const f = probe(g, () => figure(g, 'girl', her)), grip = f.lock(0, 0.72), k = ease((t - c.at(0.75)) / 0.55), hold = pt([grip[0] - 60, grip[1] + 190], [grip[0], grip[1] + 12], k);
    const b = figure(g, 'boy', { x: 232, y: 1560, s: 1.15, T, r: 0.015 + 0.02 * k, head: 0.1 * k, hr: hold, late: [1], bob: 2 * Math.sin(T * 2 + 1) }); glow(g, ...b.chest, 210, P.gold, 0.5 * dev); heart(g, b.chest[0] - 6, b.chest[1] + 40, 0.5 * dev * (1 + 0.08 * Math.sin(T * 6.4)), { fill: '#e01f58', stroke: P.gold, lw: 4, halo: 0.5 });
    figure(g, 'girl', her);
    for (let i = 0; i < 9; i++) { const q = 0.14 + i * 0.085, a = cue(t, c.at(1.63) + i * 0.1, 0.35, back), p = f.lock(0, q), u = f.lock(1, q * 0.9); spark(g, p[0], p[1] + 8 * Math.sin(i * 2), (17 + 7 * (i % 3)) * a * (1 + 0.22 * Math.sin(T * 6 + i)), { a }); if (i % 2) spark(g, u[0], u[1], 15 * a * (1 + 0.22 * Math.sin(T * 5 + i)), { a }); }
    b.arms[1](); const r = rng(8); for (let i = 0; i < 20; i++) { const q = (t * 0.6 + r()) % 1, p = f.lock(i % 3, 0.55 + 0.4 * r()); if (t > c.at(1.63)) spark(g, p[0] - 260 * q, p[1] + 90 * (r() - 0.5) * q * 2 + 20 * q, 15 * (1 - q), { a: 1 - q }); }
  }); drift(g, T, 16, 3);
}
// one of the stars lets go and falls
function fall(g, t, c) {
  const T = c.T, go = c.at(4.28), q = clamp((t - go) / (c.len - go)), y = 1000 + 3000 * inn(q) + 300 * q, sw = Math.sin(t * 5) * 20 * (1 - q); night(g, T, { y: 900 });
  cam(g, 540, lerp(y, y - 60, q), 1, () => {
    moon(g, 540, 1000, 360); city(g, 3300, T, { seed: 9, h: 2.1 }); g.fillStyle = '#0c0712'; g.fillRect(-60, 3300, 1300, 1700); const r = rng(3);
    for (let i = 0; i < 60; i++) { g.fillStyle = i % 3 ? '#7d3b5c' : P.gold; g.globalAlpha = 0.6 * r(); g.fillRect(-40 + Math.floor(r() * 15) * 78, 3330 + Math.floor(r() * 30) * 50, 16, 26); } g.globalAlpha = 1;
    const tip = [540 + sw, 940], up = 26 * Math.sin(T * 3), D = (k) => `M-120 ${180 + k} C80 ${300 + up + k * 0.8} 330 ${420 - up + k * 0.6} ${tip[0]} ${tip[1]} C300 ${660 - up - k * 0.5} 120 ${620 + up - k * 0.7} -120 ${640 - k} Z`; shape(g, D(0), { lw: 6, glow: 18 }); for (const k of [90, 170]) { g.save(); g.clip(new Path2D(D(0))); shape(g, D(k), { fill: null, lw: 2, glow: 6, a: 0.6 }); g.restore(); } for (const [x, y, z] of [[90, 380, 26], [210, 500, 34], [330, 620, 24], [150, 540, 18]]) spark(g, x, y + up * 0.5, z * (1 + 0.2 * Math.sin(T * 5 + x)));
    if (q > 0) for (let i = 1; i < 26; i++) spark(g, 540 + 16 * Math.sin(i * 2.1), y - i * (20 + 24 * q), (26 - i) * 0.9, { a: (1 - i / 26) * 0.8 });
    spark(g, 540 + sw * (1 - q), y, 120 + 14 * Math.sin(T * 7), { r: 0.1 * sw / 20 + q * 2.2, halo: 1.1 });
  });
}
const wave = (g, x, y, w, a = 1, lw = 4) => { const L = []; for (let i = 0; i <= 12; i++) L.push([x - w / 2 + w * i / 12, y + 5 * Math.sin(i * 1.05)]); line(g, L, { lw, a, glow: 6 }); };
// the sea under the moon
function surface(g, t, c) {
  const T = c.T, hit = c.at(5.2), y0 = 1130, k = clamp(t / hit), dip = ease((t - c.at(5.5)) / 0.4); night(g, T, { y: 1000 });
  cam(g, 540, 1000 + 330 * dip, 1 + 0.35 * dip, () => {
    moon(g, 540, 900, 300); city(g, y0, T, { seed: 12, h: 0.42, layers: 2 }); const f = g.createLinearGradient(0, y0, 0, 2000); f.addColorStop(0, '#4a0a2c'); f.addColorStop(0.5, '#23071c'); f.addColorStop(1, '#0c0412'); g.fillStyle = f; g.fillRect(-200, y0, 1500, 1500); line(g, [[-200, y0], [1300, y0]], { lw: 5 });
    const r = rng(6); for (let i = 0; i < 46; i++) { const q = r(), yy = y0 + 16 + 760 * q ** 1.4, w = (40 + 190 * r()) * (0.6 + q); wave(g, 540 + (r() - 0.5) * (190 + 260 * q) + 16 * Math.sin(T * 2 + i), yy, w * 0.6, 0.35 + 0.5 * r(), 3 + 5 * q); } for (let i = 0; i < 26; i++) { const q = r(); wave(g, r() * 1200 - 60 + 20 * T % 40, y0 + 30 + 800 * q, 50 + 60 * q, 0.22, 3); }
    if (t < hit) { const y = lerp(300, 1370, k ** 1.5); for (let i = 1; i < 16; i++) spark(g, 540, y - i * 34, 30 - i * 1.8, { a: 0.7 * (1 - i / 16) }); spark(g, 540, y, 84, { r: t * 4 }); }
    else { const q = t - hit; for (let i = 0; i < 4; i++) { const e = clamp((q - i * 0.09) / 0.8); if (e > 0 && e < 1) { g.save(); g.translate(540, 1370); g.scale(1, 0.27); g.globalAlpha = 1 - e; g.strokeStyle = i % 2 ? P.gold : P.hot; g.lineWidth = 11 * (1 - e) + 3; g.shadowColor = P.hot; g.shadowBlur = 14; g.beginPath(); g.arc(0, 0, 40 + 470 * out(e), 0, 7); g.stroke(); g.restore(); } } const d = rng(4); for (let i = 0; i < 24; i++) { const a = (d() - 0.5) * 2, v = 500 + 600 * d(), px = 540 + a * 330 * q * 1.6, py = 1370 - v * q + 1500 * q * q; if (py < 1380) { g.fillStyle = i % 3 ? P.rose : P.gold; g.beginPath(); g.arc(px, py, 4 + 6 * d(), 0, 7); g.fill(); } } glow(g, 540, 1410, 260, P.gold, 0.7); }
  });
}
function jelly(g, x, y, s, T, ph = 0) {
  const p = Math.sin(T * 2.6 + ph), w = 1 + 0.1 * p; at(g, x, y, () => { glow(g, 0, -20, 230, '#ff3d78', 0.28); for (let i = -3; i <= 3; i++) { const L = []; for (let j = 0; j <= 14; j++) L.push([i * 24 * w + 16 * Math.sin(T * 2.4 + j * 0.55 + i + ph) * j / 9, j * (i % 2 ? 17 : 23)]); line(g, L, { lw: i % 2 ? 7 : 4, color: i % 2 ? P.pink : P.hot, a: 0.85, glow: 8 }); }
    shape(g, `M${-106 * w} 8 C${-112 * w} ${-112 - 12 * p} ${112 * w} ${-112 - 12 * p} ${106 * w} 8 C${80 * w} 26 ${66 * w} -6 ${40 * w} 12 C${20 * w} 26 ${-20 * w} 26 ${-40 * w} 12 C${-66 * w} -6 ${-80 * w} 26 ${-106 * w} 8 Z`, { fill: '#2a0719' }); line(g, [[-66 * w, -34], [-40 * w, -62], [0, -72]], { lw: 3, a: 0.7, color: P.rose }); for (const q of [-38, 6, 44]) { g.fillStyle = P.hot; g.globalAlpha *= 0.9; g.beginPath(); g.arc(q * w, -22 - Math.abs(q) * 0.1, 8, 0, 7); g.fill(); } }, { s, r: 0.12 * Math.sin(T + ph) });
}
function manta(g, x, y, s, T, r = 0) { // seen from above, swims to +x
  const f = 0.86 + 0.14 * Math.sin(T * 4), b = -18 * Math.sin(T * 4 - 0.9); at(g, x, y, () => { line(g, [[-92, 0], [-160, 8 * Math.sin(T * 3)], [-250, 18 * Math.sin(T * 3 - 1)]], { lw: 5 }); const w = (q) => `C${86} ${q * 74} ${40 + b} ${q * 150 * f} ${-52 + b} ${q * 226 * f} C${-58 + b * 0.5} ${q * 150 * f} ${-74} ${q * 76} -98 ${q * 14}`, v = (q) => `C-74 ${q * 76} ${-58 + b * 0.5} ${q * 150 * f} ${-52 + b} ${q * 226 * f} C${40 + b} ${q * 150 * f} 86 ${q * 74} 92 ${q * 36}`;
    shape(g, `M92 36 ${w(1)} L-98 -14 ${v(-1)} L128 -42 C140 -40 138 -26 126 -22 C104 -16 104 16 126 22 C138 26 140 40 128 42 Z`); for (const q of [-1, 1]) { line(g, [[54, q * 46], [20 + b * 0.4, q * 104 * f], [-26 + b * 0.8, q * 168 * f]], { lw: 3, a: 0.5, glow: 4 }); for (let i = 0; i < 4; i++) line(g, [[34 - i * 17, q * 18], [26 - i * 17, q * 36]], { lw: 3, a: 0.7, glow: 4, color: P.hot }); g.fillStyle = P.gold; g.beginPath(); g.arc(84, q * 34, 5, 0, 7); g.fill(); glow(g, 84, q * 34, 22, P.gold, 0.8); } }, { s, r });
}
const fish = (g, x, y, s, T, i) => at(g, x, y, () => { shape(g, `M34 0 C18 -20 -14 -18 -26 0 L-50 ${-16 + 5 * Math.sin(T * 12 + i)} L-44 0 L-50 ${16 + 5 * Math.sin(T * 12 + i)} L-26 0 C-14 18 18 20 34 0 Z`, { lw: 4, glow: 8 }); g.fillStyle = P.gold; g.beginPath(); g.arc(18, -3, 3.5, 0, 7); g.fill(); }, { s });
function shell(g, x, y, k, T) { // opens upwards around its hinge
  at(g, x, y, () => { const fan = (up) => { const p = []; for (let i = 0; i <= 10; i++) { const a = Math.PI * (i / 10); p.push(`${i ? 'Q' + (-Math.cos(a - 0.157) * 196) + ' ' + (-Math.sin(a - 0.157) * 160 * up) : 'M'} ${-Math.cos(a) * 176} ${-Math.sin(a) * 142 * up}`); } return p.join(' ') + ` C150 ${24 * up} 60 ${34 * up} 0 ${34 * up} C-60 ${34 * up} -150 ${24 * up} -176 0 Z`; };
    const u = lerp(0.24, 1.15, k); shape(g, fan(u), { fill: '#3a0a22' }); for (let i = 1; i < 10; i++) { const a = Math.PI * i / 10; line(g, [[-Math.cos(a) * 30, 24 * u], [-Math.cos(a) * 160, -Math.sin(a) * 128 * u]], { lw: 3, a: 0.6, glow: 5 }); }
    if (k > 0.05) { glow(g, 0, -20, 430 * k, P.gold, 0.75 * k); g.save(); g.globalAlpha *= k; const f = g.createRadialGradient(-14, -44, 4, 0, -26, 50); f.addColorStop(0, '#fffaf0'); f.addColorStop(0.6, '#ffd9b0'); f.addColorStop(1, '#ff8f9b'); g.fillStyle = f; g.beginPath(); g.arc(0, -26, 46, 0, 7); g.fill(); g.restore(); }
    shape(g, fan(-0.42), { fill: '#2a0719' }); for (let i = 1; i < 10; i++) { const a = Math.PI * i / 10; line(g, [[-Math.cos(a) * 60, 4], [-Math.cos(a) * 162, Math.sin(a) * 50]], { lw: 3, a: 0.5, glow: 4 }); } }); }
// down to the bottom of the Pacific
function ocean(g, t, c) {
  const T = c.T, land = c.at(7.73), q = clamp(t / land), d = q * (2 - q) * 0.45 + q * 0.55, Y = 5600 * d, open = cue(t, land, 0.5, back), m = Math.round(10935 * d), dark = d;
  const f = g.createLinearGradient(0, 0, 0, H); const col = (a, b) => `rgb(${[0, 1, 2].map((i) => Math.round(lerp(a[i], b[i], dark))).join()})`; f.addColorStop(0, col([150, 20, 74], [38, 6, 28])); f.addColorStop(0.5, col([84, 9, 48], [22, 4, 20])); f.addColorStop(1, col([40, 5, 30], [9, 3, 13])); g.fillStyle = f; g.fillRect(0, 0, W, H);
  g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 7; i++) { const x = 60 + i * 170 + 40 * Math.sin(T * 0.8 + i), w = 40 + 26 * Math.sin(i * 2), l = g.createLinearGradient(0, 0, 0, 1500); l.addColorStop(0, `rgba(255,80,130,${0.26 * (1 - dark)})`); l.addColorStop(1, 'rgba(255,80,130,0)'); g.fillStyle = l; g.beginPath(); g.moveTo(x - w, -20); g.lineTo(x + w, -20); g.lineTo(x + w * 2 - 240, 1500); g.lineTo(x - w * 2.4 - 240, 1500); g.fill(); } g.restore();
  const sy = (v, par = 1) => 960 + (v - Y) * par, r = rng(5); for (let i = 0; i < 70; i++) { const v = r() * 7000, y = sy(v - 500, 0.5); if (y > -20 && y < H) { g.fillStyle = P.rose; g.globalAlpha = 0.12 + 0.3 * r(); g.beginPath(); g.arc(r() * W + 20 * Math.sin(T + i), y, 2 + 4 * r(), 0, 7); g.fill(); } } g.globalAlpha = 1;
  for (let i = 0; i <= 11; i++) { const y = sy(i * 509); if (y > -60 && y < H + 60 && y > 560) { line(g, [[0, y], [i % 2 ? 46 : 84, y]], { lw: 5, glow: 8, color: P.rose }); if (i && i < 11) { g.font = '700 40px Oswald'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = P.rose; g.fillText(`${i} 000 M`, i % 2 ? 62 : 100, y); } } }
  for (const [x, v, s, ph] of [[820, 900, 1.0, 0], [250, 1750, 0.72, 2], [890, 4000, 0.8, 1], [230, 4350, 1.05, 3]]) { const y = sy(v, 1) - 40 * Math.sin(T + ph); if (y > -420 && y < H + 200) jelly(g, x, y, s, T, ph); }
  for (let i = 0; i < 13; i++) { const y = sy(900 + 60 * Math.sin(i * 7) + (i % 5) * 52, 1); if (y > -60 && y < H + 60) fish(g, 60 + i * 44 + 300 * t - 120, y, 0.7 + 0.3 * Math.sin(i * 3) ** 2, T, i); }
  manta(g, lerp(-300, 1420, clamp((t - c.at(6.2)) / 1.45)), lerp(1480, 1170, clamp((t - c.at(6.2)) / 1.45)), 1.25, T, -0.22);
  const fy = sy(5600) + 560; if (fy < H + 300) { for (const [x, h, k, sd] of [[120, 300, 5, 1], [300, 190, 4, 2], [800, 220, 4, 3], [970, 330, 5, 4]]) { const grow = (px, py, a, l, n) => { if (!n) { glow(g, px, py, 26, P.hot, 0.6); g.fillStyle = P.hot; g.beginPath(); g.arc(px, py, 6, 0, 7); g.fill(); return; } const qx = px + Math.sin(a) * l, qy = py - Math.cos(a) * l; line(g, [[px, py], [qx, qy]], { lw: 4 + n * 3.2, glow: 8, color: n > 2 ? '#c41d50' : P.pink }); grow(qx, qy, a - 0.42 + 0.04 * Math.sin(T * 2 + sd), l * 0.72, n - 1); grow(qx, qy, a + 0.38 + 0.04 * Math.sin(T * 2), l * 0.7, n - 1); }; grow(x, fy + 30, 0.05 * (sd - 2), h * 0.36, k - 1); } const L = []; for (let i = 0; i <= 24; i++) L.push([-40 + i * 49, fy + 16 * Math.sin(i * 0.9) + 10 * Math.sin(i * 2.1)]); const p = new Path2D(); L.forEach((v, i) => (i ? p.lineTo(...v) : p.moveTo(...v))); p.lineTo(1200, 2600); p.lineTo(-60, 2600); p.closePath(); shape(g, p, { fill: '#0c0410', lw: 5 }); shell(g, 540, fy - 42, clamp(open, 0, 1.1), T); }
  const sky = fy - 90, py = t < land ? lerp(900, 930, q) : lerp(930, sky + 20, ease((t - land) / 0.3)); if (t < land + 0.3) { for (let i = 1; i < 22; i++) { g.strokeStyle = P.rose; g.globalAlpha = 0.6 * (1 - i / 22); g.lineWidth = 3; g.beginPath(); g.arc(540 + 30 * Math.sin(i * 2.3 + T * 2), py - i * 34, 4 + (i % 4) * 4, 0, 7); g.stroke(); } g.globalAlpha = 1; spark(g, 540, py, 78 + 8 * Math.sin(T * 8), { r: t * 1.3, halo: 1.2, a: 1 - clamp((t - land - 0.15) / 0.15) }); }
  shower(g, 540, sky, t - land - 0.1, { n: 26, v: 520, hearts: 0.3 });
  g.font = '700 64px Oswald'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.shadowColor = 'rgba(5,1,8,.9)'; g.shadowBlur = 14; g.fillStyle = P.gold; g.fillText(`${m >= 1000 ? Math.floor(m / 1000) + ' ' + String(m % 1000).padStart(3, '0') : m} M`, 1000, 1000); g.shadowBlur = 0;
}
// a thread from hand to hand ties itself into a heart
function thread(g, t, c) {
  const T = c.T, yes = c.at(10), k = ease(t / (yes - 0.05)), near = ease((t - c.at(10.5)) / 1.5) * 92, lit = cue(t, yes, 0.4), beat = Math.max(0, Math.sin((t - yes) * TAU / 0.985)) ** 4 * lit; night(g, T, { y: 1000 });
  cam(g, 540, 1000, lerp(1.1, 1, ease(t / 1.5)) + 0.05 * ease((t - yes) / 2.5), () => {
    moon(g, 540, 1240, 300); city(g, 1900, T, { seed: 21, h: 1.3 });
    for (const q of [-1, 1]) { const e = 540 + q * (190 - near); g.fillStyle = '#0a0610'; g.fillRect(q < 0 ? -400 : e, 1640, q < 0 ? e + 400 : 1900 - e, 800); line(g, [[q < 0 ? -400 : 1500, 1640], [e, 1640], [e, 2300]], { lw: 6 }); for (let i = 0; i < 5; i++) for (let j = 0; j < 4; j++) { g.fillStyle = (i * 3 + j * 5) % 4 ? '#7d3b5c' : P.gold; g.globalAlpha = (i + j) % 3 ? 0.75 : 0.15; g.fillRect(e + q * (52 + i * 64) - 11, 1700 + j * 70, 22, 34); } g.globalAlpha = 1; }
    const R = 245 * (1 + 0.05 * beat), cy = 830, tip = [540, cy + R * 1.063], lift = ease(t / 0.5), hL = [lerp(330, 372, lift) + near * 0.9, lerp(1420, 1262, lift)], hR = [1080 - hL[0], hL[1]];
    const A = figure(g, 'girl', { x: 252 + near, y: 1640, s: 0.98, T, wind: 0.75, head: -0.14, hr: hL, late: [1] }), B = figure(g, 'boy', { x: 838 - near, y: 1640, s: 0.98, dir: -1, T, head: -0.12, hr: hR, late: [1] });
    const a0 = A.hands[1], b0 = B.hands[1], n = 150, L = []; for (let i = 0; i <= 24; i++) { const q = i / 24; L.push([lerp(a0[0], tip[0], q), lerp(a0[1], tip[1], q) + 46 * Math.sin(q * Math.PI) * (1 - 0.7 * lit)]); } for (let i = 1; i < n; i++) { const p = onHeart(i / n, R); L.push([540 + p[0], cy + p[1]]); } for (let i = 0; i <= 24; i++) { const q = i / 24; L.push([lerp(tip[0], b0[0], q), lerp(tip[1], b0[1], q) + 46 * Math.sin(q * Math.PI) * (1 - 0.7 * lit)]); }
    glow(g, 540, cy, 420, '#ff2f6c', 0.42 * lit + 0.25 * beat); const M = L.slice(0, Math.max(2, Math.round(L.length * k))); line(g, M, { lw: 9, glow: 22 }); line(g, M, { lw: 3, color: '#ffc3cf', glow: 0 }); if (k < 1) { spark(g, ...M.at(-1), 52, { r: T * 2 }); for (let i = 1; i < 12; i++) { const p = M[Math.max(0, M.length - 1 - i * 2)]; spark(g, p[0], p[1] + i, 22 - i * 1.5, { a: 1 - i / 12 }); } }
    if (lit) { for (let i = 0; i < 26; i++) { const p = onHeart(i / 26, R); spark(g, 540 + p[0], cy + p[1], (17 + 8 * (i % 3 === 0)) * lit * (1 + 0.3 * Math.sin(T * 5 + i * 1.7))); } heart(g, 540, cy - 6, (1.05 + 0.13 * beat) * out(clamp((t - yes) / 0.5)), { halo: 0.5, stroke: P.hot, fill: '#e01f58' }); at(g, ...tip, () => { for (const q of [-1, 1]) { shape(g, `M0 4 C${q * 14} 40 ${q * 40} 70 ${q * 52} 118 L${q * 30} 108 L${q * 20} 126 C${q * 14} 80 ${q * 2} 40 0 4 Z`, { fill: '#b3174e', stroke: P.cream, lw: 3 }); shape(g, `M0 0 C${q * 26} -44 ${q * 82} -46 ${q * 78} -6 C${q * 80} 32 ${q * 26} 28 0 0 Z`, { fill: '#e01f58', stroke: P.cream, lw: 3 }); } shape(g, 'M-12 -12 L12 -12 L12 12 L-12 12 Z', { fill: '#ff5c8e', stroke: P.cream, lw: 3 }); }, { s: 1.15 * cue(t, yes, 0.4, back) }); }
    A.arms[1](); B.arms[1](); shower(g, 540, cy, t - yes, { n: 34, v: 760, hearts: 0.4 }); shower(g, 540, cy, t - c.at(11.0), { n: 20, v: 620, hearts: 0.6, seed: 9 });
  }); drift(g, T, 22, 6);
}
const gold = { stroke: P.gold, lw: 4, glow: 12 };
function key(g, x, y, s, r) { at(g, x, y, () => { shape(g, HEART, { ...gold, fill: '#1a0716', lw: 9 }); g.save(); g.scale(0.5, 0.5); shape(g, HEART, { ...gold, fill: P.night, lw: 9 }); g.restore(); shape(g, 'M-11 78 L11 78 L11 300 L-11 300 Z M11 222 L52 222 L52 244 L11 244 Z M11 266 L66 266 L66 292 L11 292 Z', { ...gold, fill: '#5a3a12' }); }, { s, r }); }
const letter = (g, x, y, s, r, a = 1) => at(g, x, y, () => { shape(g, 'M-70 -46 L70 -46 L70 46 L-70 46 Z', { fill: '#2c0a1c', stroke: P.rose, lw: 3.5 }); line(g, [[-68, -44], [0, 12], [68, -44]], { color: P.rose, lw: 3.5, glow: 6 }); heart(g, 0, 10, 0.2, { fill: P.pink }); }, { s, r, a });
// a heart with a lock, full of letters
function secrets(g, t, c) {
  const T = c.T, turn = cue(t, c.at(13.93), 0.3), op = cue(t, c.at(14.33), 0.4, ease), kin = cue(t, c.at(13.3), 0.35), S = 3.75 + 0.06 * Math.sin(T * 3), z = lerp(0.82, 1, out(clamp(t / 0.6))) + 0.3 * inn(clamp((t - c.at(14.45)) / 0.34)); night(g, T, { y: 1060 }); drift(g, T, 24, 9);
  cam(g, 540, 1040, z, () => {
    glow(g, 540, 1040, 640, '#ff2f6c', 0.32 + 0.3 * op); for (const q of [-1, 1]) { const L = []; for (let i = 0; i < 14; i++) at(g, 540 + q * (300 + i * 36), 860 - i * 62, () => { g.strokeStyle = P.gold; g.lineWidth = 7; g.shadowColor = P.gold; g.shadowBlur = 8; g.beginPath(); g.ellipse(0, 0, i % 2 ? 11 : 20, 36, 0, 0, 7); g.stroke(); }, { r: q * 0.52 }); }
    at(g, 540, 1040, () => { shape(g, HEART, { fill: '#1c0512', stroke: P.gold, lw: 3.2, glow: 20 }); g.save(); g.clip(new Path2D(HEART)); glow(g, 0, 0, 120, '#ff4f86', 0.9); for (const [x, y, s, r] of [[-44, -46, 0.42, -0.3], [40, -50, 0.42, 0.25], [-4, -14, 0.5, 0.05], [-24, 24, 0.38, 0.3], [24, 22, 0.38, -0.2]]) letter(g, x, y - 5 * op, s, r + 0.06 * Math.sin(T * 3 + x)); g.restore();
      for (const q of [-1, 1]) { g.save(); g.translate(q * 100, 0); g.scale(lerp(1, 0.04, op), lerp(1, 1.05, op)); g.translate(-q * 100, 0); g.save(); g.beginPath(); g.rect(q < 0 ? -130 : 0, -130, 130, 260); g.clip(); shape(g, HEART, { fill: '#a3123f', stroke: P.hot, lw: 2.6, glow: 6 }); g.save(); g.scale(0.84, 0.84); shape(g, HEART, { fill: '#c0184c', stroke: '#e84473', lw: 1.6, glow: 0 }); g.restore(); g.restore(); line(g, [[0, -61], [0, 88]], { lw: 2, color: P.hot, glow: 2 }); g.restore(); }
      for (const [x, y] of [[-62, -58], [62, -58], [-80, -20], [80, -20]]) spark(g, x, y, 7 * (1 - op) * (1 + 0.3 * Math.sin(T * 5 + x)), { halo: 0.6 });
      if (op < 1) at(g, 0, -4, () => { g.beginPath(); g.arc(0, 0, 21, 0, 7); g.fillStyle = '#2a1608'; g.strokeStyle = P.gold; g.lineWidth = 3; g.shadowColor = P.gold; g.shadowBlur = 10; g.fill(); g.stroke(); g.shadowBlur = 0; g.fillStyle = '#050207'; g.beginPath(); g.arc(0, -4, 6.5, 0, 7); g.fill(); g.beginPath(); g.moveTo(-3.5, -2); g.lineTo(3.5, -2); g.lineTo(6, 12); g.lineTo(-6, 12); g.fill(); }, { a: 1 - op * 2, r: turn * 1.57 }); }, { s: S });
    if (kin > 0 && op < 0.35) { g.save(); g.globalAlpha = 1 - op / 0.35; g.translate(540, 1025); g.rotate(1.57 * turn); key(g, 0, lerp(520, 272, kin), 0.86, Math.PI); g.restore(); } // the key turns in the lock
    for (let i = 0; i < 6; i++) { const q = t - c.at(14.36) - i * 0.045; if (q > 0) { const a = -Math.PI / 2 + (i - 2.5) * 0.62; butterfly(g, 540 + Math.cos(a) * 1150 * q, 1000 + Math.sin(a) * 1000 * q, 1.15 + 0.2 * (i % 3), T + i, { r: a + 1.57, color: i % 2 ? P.hot : P.gold }); } }
  });
}
// the same heart sits in her chest
function chest(g, t, c) {
  const T = c.T, hit = c.at(15.73), z = lerp(3.1, 1, ease(t / 0.85)) + 0.06 * ease((t - hit) / 0.8), b = Math.exp(-Math.max(0, t - hit) * 3.2) * (t > hit), on = cue(t, hit, 0.3); night(g, T, { y: 1050 });
  cam(g, 540, lerp(1085, 1030, ease(t / 0.85)), z, () => {
    moon(g, 540, 900, 400 + 14 * b); city(g, 1900, T, { seed: 15, h: 1.5 }); const X = 540, Y = 1940, hp = [540, 1185]; shower(g, ...hp, t - hit, { n: 40, v: 1500, hearts: 0.6 });
    const f = figure(g, 'girl', { x: X, y: Y, s: 1.9, T, wind: 0.55 + 0.1 * Math.sin(T), necklace: 0, head: 0.13, hl: [lerp(470, 497, on), 1268], hr: [lerp(620, 592, on), 1262], late: [0, 1], bend: [1, -1] });
    for (let i = 0; i < 2; i++) { const q = clamp((t - hit - i * 0.2) / 0.8); if (q > 0 && q < 1) heart(g, ...hp, 0.8 + 6 * out(q), { fill: null, stroke: i % 2 ? P.gold : P.hot, a: 0.8 * (1 - q) ** 1.5, lw: 7 }); }
    glow(g, ...hp, 330, '#ff3d78', 0.6 + 0.4 * b); heart(g, ...hp, 0.82 + 0.05 * Math.sin(T * 6.4) + 0.3 * b, { fill: '#d11f55', stroke: P.gold, lw: 4 }); at(g, hp[0], hp[1] - 8, () => { g.fillStyle = '#2a0812'; g.beginPath(); g.arc(0, -4, 8, 0, 7); g.fill(); g.beginPath(); g.moveTo(-4, 0); g.lineTo(4, 0); g.lineTo(8, 19); g.lineTo(-8, 19); g.fill(); }); f.arms[0](); f.arms[1]();
  }); drift(g, T, 20, 12);
}
// she hides it behind her back, but it shines anyway
function hide(g, t, c) {
  const T = c.T, h = c.at(18.27), pop = c.at(19.53), k = ease(t / 0.35), grow = 0.5 + 0.18 * cue(t, c.at(17.6), 0.4) + 0.34 * cue(t, h, 0.4, back) + 0.1 * Math.sin(T * 13) * (t > h) * (t < pop) * 0.5, walk = clamp((t - c.at(16.8)) / 1.15), x = lerp(-130, 228, walk), w = walk < 1 && walk > 0, gone = cue(t, pop, 0.25), leap = out(clamp((t - pop) / 0.35)); night(g, T);
  cam(g, lerp(620, 540, ease(t / 1.3)), 1010, lerp(1.22, 1.03, ease(t / 1.3)) + 0.06 * ease((t - h) / 1) - 0.05 * leap, () => {
    moon(g, 420, 880, 310); city(g, 1610, T, { seed: 33 }); roof(g, 1610); const hp = [822 + (t > h && t < pop ? 5 * Math.sin(T * 60) : 0), 1230];
    figure(g, 'boy', { x, y: 1610 - 18 * Math.sin(Math.min(1, leap) * Math.PI) * (t > pop), s: 1.14, T, r: w ? 0.035 : lerp(0.03 * ease((t - c.at(17.95)) / 0.4), -0.07, leap), head: lerp(0.1 * ease((t - c.at(17.95)) / 0.4), -0.16, leap), feet: w ? stride(walk * 2.5, 58) : undefined, ar: t > pop ? [lerp(26, 110, leap), lerp(168, 20, leap)] : w ? [40 * Math.sin(walk * 15.7), 166] : [30, 166], al: w ? [-40 * Math.sin(walk * 15.7), 166] : t > pop ? [-96, lerp(168, 50, leap)] : [-26, 168] });
    const rays = ease((t - c.at(17.6)) / 0.6) * (1 - gone); if (rays > 0) { g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 13; i++) { const a = i * TAU / 13 + T * 0.35, l = (350 + 130 * Math.sin(i * 2.4 + T * 4)) * rays; const f = g.createRadialGradient(...hp, 20, ...hp, l); f.addColorStop(0, 'rgba(255,110,140,.6)'); f.addColorStop(1, 'rgba(255,60,120,0)'); g.fillStyle = f; g.beginPath(); g.moveTo(...hp); g.lineTo(hp[0] + Math.cos(a - 0.07) * l, hp[1] + Math.sin(a - 0.07) * l); g.lineTo(hp[0] + Math.cos(a + 0.07) * l, hp[1] + Math.sin(a + 0.07) * l); g.fill(); } g.restore(); }
    const f = figure(g, 'girl', { x: 672, y: 1610, s: 1.14, dir: -1, T, wind: 0.12, r: -0.03 * ease((t - h) / 0.3) + 0.05 * leap, head: 0.1 - 0.2 * ease((t - c.at(17.95)) / 0.4) * (1 - gone) , hl: t < pop ? [hp[0] - 8, hp[1] + 30] : [lerp(814, 850, leap), lerp(1260, 1050, leap)], hr: t < pop ? [lerp(630, 618, k), lerp(1260, 1188, k)] : [lerp(618, 540, leap), lerp(1188, 1060, leap)], late: [0] });
    if (gone < 1) { glow(g, ...hp, 250 * grow + 60, '#ff3d78', 0.75); heart(g, ...hp, grow * (1 + 0.06 * Math.sin(T * 6.4)) * (1 + gone), { stroke: P.gold, fill: '#e01f58', a: 1 - gone }); } f.arms[0]();
    const q = t - pop; if (q > 0) { shower(g, ...hp, q, { n: 46, v: 1250, hearts: 0.65, life: 1.5, up: 300 }); const r = rng(14); for (let i = 0; i < 15; i++) { const a = -Math.PI * (0.02 + 0.96 * (i + r()) / 15), v = 700 + 800 * r(), d = (1 - Math.exp(-2.1 * q)) / 2.1; butterfly(g, hp[0] - 90 * q + Math.cos(a) * v * d + 30 * Math.sin(T * 3 + i), hp[1] + Math.sin(a) * v * d * 1.3 - 120 * q, (0.75 + 0.55 * r()) * out(clamp(q * 5)), T + i, { r: 0.5 * Math.sin(T * 2 + i), color: i % 3 ? P.hot : P.gold }); } }
  }); drift(g, T, 14, 5);
}
const PETAL = 'M0 -58 C-60 -96 -92 -190 -44 -234 C-22 -254 -8 -240 0 -224 C8 -240 22 -254 44 -234 C92 -190 60 -96 0 -58 Z';
// petal by petal: maybe, maybe ...
function flower(g, t, c) {
  const T = c.T, falls = [20.9, 21.47, 21.87, 22.45, 23.05].map(c.at), yes = c.at(23.55), fx = 430, fy = 905, sway = 0.035 * Math.sin(T * 2), win = cue(t, yes, 0.45); night(g, T, { y: 950 });
  cam(g, 540, 1000, lerp(1.1, 1, ease(t / 1)) + 0.07 * ease((t - yes) / 0.8), () => {
    moon(g, 540, 960, 430); city(g, 1690, T, { seed: 41, h: 0.9 }); roof(g, 1690, { rail: 0 });
    const hand = [395, 1462], root = [fx + 10 * Math.sin(T * 2), fy], stem = []; for (let i = 0; i <= 20; i++) { const q = i / 20; stem.push([lerp(root[0], hand[0] - 6, q) + 26 * Math.sin(q * Math.PI), lerp(root[1], hand[1] + 70, q)]); }
    const hers = figure(g, 'girl', { x: 290, y: 1690, s: 0.9, T, wind: 0.6, head: -0.16, hr: hand, late: [1] }); line(g, stem, { lw: 15, color: P.pink, glow: 14 }); line(g, stem, { lw: 6, color: P.ink, glow: 0 }); for (const [i, q] of [[9, 1], [13, -1]]) at(g, ...stem[i], () => shape(g, 'M0 0 C26 -34 78 -44 108 -28 C88 8 34 22 0 0 Z', { fill: '#2a0719', lw: 4 }), { sx: q, r: -0.2 * q }); hers.arms[1]();
    const cup = lerp(1458, 1300, win); const him = figure(g, 'boy', { x: 800, y: 1690, s: 0.9, dir: -1, T, head: -0.15, hr: [690, cup], hl: [lerp(890, 742, win), lerp(1480, cup + 14, win)], late: [1] });
    at(g, ...root, () => { for (let i = 0; i < 6; i++) { const f = i === 5 ? yes : falls[i], a = [0, 2, 4, 1, 3, 5][i] * TAU / 6 + 0.28; if (t < f) { const wig = t > f - 0.25 ? 0.05 * Math.sin(T * 50) : 0; at(g, 0, 0, () => { shape(g, PETAL, { fill: '#ffe0e4', stroke: '#c9184f', lw: 4, glow: 0 }); line(g, [[0, -96], [0, -196]], { lw: 3, a: 0.55, glow: 0, color: P.hot }); line(g, [[-12, -100], [-34, -170]], { lw: 3, a: 0.5, glow: 0, color: P.hot }); line(g, [[12, -100], [34, -170]], { lw: 3, a: 0.5, glow: 0, color: P.hot }); }, { r: a + wig, s: 1.06 }); } } glow(g, 0, 0, 150, P.gold, 0.7); g.beginPath(); g.arc(0, 0, 66, 0, 7); g.fillStyle = '#3a1d0a'; g.strokeStyle = P.gold; g.lineWidth = 7; g.shadowColor = P.gold; g.shadowBlur = 16; g.fill(); g.stroke(); g.shadowBlur = 0; for (let i = 0; i < 34; i++) { const a = i * 2.4, d = 9.3 * Math.sqrt(i); g.fillStyle = i % 3 ? P.gold : '#ff9f5c'; g.beginPath(); g.arc(Math.cos(a) * d, Math.sin(a) * d, 4.2, 0, 7); g.fill(); } }, { r: sway });
    falls.forEach((f, i) => { const q = t - f; if (q > 0) { const a = [0, 2, 4, 1, 3][i] * TAU / 6 + 0.28, px = root[0] + Math.sin(a) * 155, py = root[1] - Math.cos(a) * 155, x = px + 70 * Math.sin(q * 2.4 + i) + (70 + 26 * i) * q, y = Math.min(1694, py + 60 * q + 190 * q * q), lay = clamp((y - 1560) / 130); at(g, x, y, () => { g.translate(0, 150); shape(g, PETAL, { fill: '#ffe0e4', stroke: '#c9184f', lw: 4, glow: 0 }); }, { r: a + 1.6 * Math.sin(q * 2.1 + i), s: lerp(1, 0.6, clamp(q)), sx: 1, a: 1 - clamp((q - 1.15) / 0.5) }); } });
    if (t >= yes) { const q = ease((t - yes) / 0.62), a = 5 * TAU / 6 + 0.28, p0 = [root[0] + Math.sin(a) * 155, root[1] - Math.cos(a) * 155], p = [lerp(p0[0], 716, q), lerp(p0[1], cup - 96, q) - 230 * Math.sin(q * Math.PI)]; for (let i = 1; i < 12; i++) { const e = Math.max(0, q - i * 0.03), u = [lerp(p0[0], 716, e), lerp(p0[1], cup - 96, e) - 230 * Math.sin(e * Math.PI)]; if (q < 1) spark(g, ...u, 26 - i * 2, { a: 1 - i / 12 }); } heart(g, ...p, lerp(1.1, 0.95, q) * (1 + 0.1 * Math.sin((t - yes) * 6.4)), { stroke: P.hot, fill: '#e01f58', halo: 0.7, r: 6.28 * q }); shower(g, 716, cup - 96, t - yes - 0.55, { n: 34, v: 640, hearts: 0.6 }); }
    him.arms[1]();
  }); drift(g, T, 20, 15);
}
const shooting = (g, T, n = 3, seed = 2) => { const r = rng(seed); for (let i = 0; i < n; i++) { const q = (T * 0.55 + i / n + r()) % 1, x0 = 300 + r() * 900, y0 = 480 + r() * 260; if (q < 0.55) { const u = q / 0.55, x = x0 - 620 * u, y = y0 + 260 * u, a = Math.sin(u * Math.PI); line(g, [[x + 190, y - 80], [x, y]], { color: P.gold, lw: 4, a: a * 0.9, glow: 10 }); spark(g, x, y, 24, { a }); } } };
// running towards each other
function run(g, t, c) {
  const T = c.T, meet = c.at(25.62), k = clamp(t / meet), e = k < 1 ? k ** 0.92 : 1, ph = t * 2.15, go = k < 1; night(g, T);
  cam(g, 540, 1000, lerp(0.94, 1.16, ease(t / 1.9)), () => {
    moon(g, 540, 1040, 400); city(g, 1600, T, { seed: 52, h: 1.05 }); roof(g, 1600); const xa = lerp(-60, 408, e), xb = lerp(1150, 690, e), bob = go ? -14 * Math.abs(Math.sin(ph * TAU / 2 * 2)) : 0, m = [548, 1268 - 14 * Math.sin((t - meet) * 3) * !go], rch = ease((t - meet + 0.4) / 0.4);
    shower(g, 548, 1268, t - meet, { n: 44, v: 1250, hearts: 0.5 }); const sw = Math.sin(ph * TAU) * 74; const A = figure(g, 'girl', { x: xa, y: 1600 + bob, s: 1.12, T: T * 1.6, r: 0.11 * (1 - rch) + 0.03, wind: lerp(1, 0.75, rch), swing: 0.9 - 0.5 * rch, feet: go ? stride(ph, 84) : undefined, al: go ? [-36 - sw * 0.7, 128] : [-30, 164], hr: pt([xa + 100 + sw, 1250], m, rch), late: [1], head: -0.06 }), B = figure(g, 'boy', { x: xb, y: 1600 + bob, s: 1.12, dir: -1, T: T * 1.6, r: 0.1 * (1 - rch) + 0.03, feet: go ? stride(ph + 0.5, 92) : undefined, al: go ? [-40 + sw * 0.7, 140] : [-26, 168], hr: pt([xb - 110 + sw, 1230], m, rch), late: [1], head: 0.08 }); B.arms[1](); A.arms[1]();
    if (!go) { spark(g, ...m, 92 * out(clamp((t - meet) / 0.25)) * (1 + 0.12 * Math.sin(T * 7)), { halo: 1.2, r: 0.2 }); }
  }); drift(g, T, 16, 21);
}
// he lifts her up
function lift(g, t, c) {
  const T = c.T, up = ease((t - c.at(26.75)) / 0.95), yes = c.at(27.8), q = t - yes, s = 1.13, sway = 0.045 * Math.sin((t - 0.6) * 1.9) * up; night(g, T);
  cam(g, 540, 1000 - 24 * up, lerp(1.16, 1.0, ease(t / 1.3)) + 0.12 * ease((t - yes) / 2.9), () => {
    moon(g, 540, 960, lerp(400, 440, up)); shooting(g, T, 4, 5); city(g, 1620, T, { seed: 52, h: 1.05, lit: 1 + 0.4 * (q > 0) }); roof(g, 1620);
    for (const [d, sd] of [[0, 4], [0.98, 8], [1.97, 13]]) shower(g, 540, 1000, q - d, { n: 34, v: 1150, hearts: 0.6, seed: sd });
    for (let i = 0; i < 30 && q > -0.2; i++) { const o = cue(t, yes - 0.1 + i * 0.03, 0.5), p = onHeart((i / 30 + t * 0.035) % 1, 455); spark(g, 540 + p[0], 1030 + p[1], (17 + 9 * (i % 3 === 0)) * o * (1 + 0.3 * Math.sin(T * 5 + i * 1.7)), { a: o }); }
    g.save(); g.translate(600, 1620); g.rotate(sway); g.translate(-600, -1620); const bx = 635, gx = lerp(440, 462, up), gy = 1620 - 218 * up, kick = 10 * Math.sin(T * 3);
    const gp = { x: gx, y: gy, s, T, r: 0.1 * up + 0.05, head: lerp(0.02, 0.2, up), wind: 0.7 + 0.12 * Math.sin(T * 1.4), swing: 0.3 + 0.6 * up, feet: [[lerp(0, -64, up) + kick * up, lerp(0, -58, up)], [lerp(0, -40, up) - kick * up, lerp(0, -8, up)]], late: [0, 1], hl: [lerp(560, 690, up), lerp(1210, 1080, up)], hr: [lerp(575, 655, up), lerp(1190, 1060, up)], bend: [-1, -1] };
    const bp = { x: bx, y: 1620, s, dir: -1, T, r: -0.03, head: lerp(0, -0.3, up), late: [0, 1], hl: [lerp(540, 462, up), lerp(1260, 1150, up)], hr: [lerp(560, 428, up), lerp(1290, 1205, up)], bend: [1, 1] };
    const g0 = probe(g, () => figure(g, 'girl', gp)), b = figure(g, 'boy', bp); g0.arms[0](); b.arms[0](); const a = figure(g, 'girl', gp); b.arms[1](); a.arms[1](); g.restore();
  }); drift(g, T, 24, 27, { hearts: 0.5 });
}
const cloud = (g, x, y, s, a = 1) => at(g, x, y, () => shape(g, 'M-190 40 C-240 40 -244 -18 -194 -24 C-190 -78 -116 -92 -92 -50 C-70 -112 22 -116 40 -56 C72 -92 144 -72 140 -22 C196 -24 206 38 158 40 Z', { fill: '#170716', stroke: '#b81d4e', lw: 4, glow: 10 }), { s, a });
// two on the crescent
function crescent(g, t, c) {
  const T = c.T, k = ease(t / 1.6), yes = c.at(31.68), sw = 0.05 * Math.sin(T * 1.9); night(g, T, { stars: 170, seed: 11 });
  cam(g, 540, 1010, lerp(1.22, 1, k), () => {
    for (const [x, y, s, v] of [[120, 1540, 0.85, 12], [960, 1590, 1.0, -14], [500, 1660, 1.05, 9], [-40, 1750, 1.25, 16], [1060, 1800, 1.3, -12], [470, 1860, 1.6, 10], [-60, 1980, 1.7, -8], [980, 2010, 1.8, 9]]) cloud(g, x + v * t, y, s);
    g.save(); g.translate(540, 560); g.rotate(sw); g.translate(-540, -560); const o = [540, 1010], R = 400, p = new Path2D(); p.arc(...o, R, -0.95, Math.PI + 0.05); const e0 = [o[0] + R * Math.cos(Math.PI + 0.05), o[1] + R * Math.sin(Math.PI + 0.05)]; p.quadraticCurveTo(300, 1330, 560, 1290); p.quadraticCurveTo(790, 1230, o[0] + R * Math.cos(-0.95), o[1] + R * Math.sin(-0.95)); p.closePath();
    g.save(); g.shadowColor = '#ff2f73'; g.shadowBlur = 70; g.fillStyle = '#f2357a'; g.fill(p); g.restore(); g.save(); g.clip(p); moon(g, ...o, R, { halo: 0 }); g.restore(); g.strokeStyle = '#ffb3bd'; g.lineWidth = 4; g.stroke(p);
    const d = 8 * Math.sin(T * 2.6), S = 0.9, her = { x: 420, y: 1236 + 215 * S, s: S, T, wind: 0.62, head: 0.2, feet: [[72 + d, -74], [80 - d, -62]], al: [-34, 150], ar: [30, 140] }, B = figure(g, 'boy', { x: 612, y: 1262 + 250 * S, s: S, T, head: -0.2, feet: [[88 - d, -96], [86 + d, -84]], ar: [40, 150], hl: [388, 1078], late: [0] }); figure(g, 'girl', her); void B;
    heart(g, 510, 700, 0.62 * cue(t, yes, 0.35, back) * (1 + 0.08 * Math.sin(T * 6.4)), { stroke: P.hot, fill: '#e01f58', halo: 0.5 }); g.restore(); shower(g, 510, 700, t - yes, { n: 26, v: 620, hearts: 0.5 });
  }); drift(g, T, 20, 31);
}
export default { title: 'Yours', style: 4, pages, scenes: [[0, hair], [3.85, fall], [4.93, surface], [5.82, ocean], [8.45, thread], [12.62, secrets], [14.75, chest], [16.62, hide], [20.62, flower], [24.3, run], [26.45, lift], [30.55, crescent]] };
