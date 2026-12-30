// Drawing kit: easing, neon figures, city, effects. Canvas is 1080 x 1920.
export const W = 1080, H = 1920, HZ = 1330; // HZ: horizon line
export const C = { red: '#ff1f35', gold: '#ffcf1a', ice: '#3f8dff', white: '#ffffff', ink: '#08080b', dim: '#2a2a33' };

export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const out = (k) => 1 - (1 - k) ** 4;
export const inn = (k) => k ** 3;
export const smooth = (k) => k * k * (3 - 2 * k);
export const back = (k) => 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2;
export const lin = (k) => k;
/** Progress 0..1 of something that starts at `at` and takes `dur` seconds. */
export const cue = (t, at, dur = 0.3, ease = out) => ease(clamp((t - at) / dur));
export const mix = (a, b, k) => {
  const p = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const x = p(a), y = p(b);
  return `rgb(${x.map((v, i) => Math.round(lerp(v, y[i], clamp(k)))).join()})`;
};
export function rng(seed) {
  let s = seed * 7919 + 13;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let z = Math.imul(s ^ (s >>> 15), 1 | s);
    z = (z + Math.imul(z ^ (z >>> 7), 61 | z)) ^ z;
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  };
}

export function at(g, x, y, fn, { s = 1, sx = 1, r = 0, a = 1 } = {}) {
  if (a <= 0 || s <= 0) return;
  g.save();
  g.translate(x, y);
  g.rotate(r);
  g.scale(s * sx, s);
  g.globalAlpha *= clamp(a);
  fn(g);
  g.restore();
}

export function poly(g, pts, { fill, stroke, lw = 5, close = true } = {}) {
  g.beginPath();
  pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  if (close) g.closePath();
  g.lineJoin = g.lineCap = 'round';
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
}
export const rect = (g, x, y, w, h, o) => poly(g, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o);
export function circle(g, x, y, r, { fill, stroke, lw = 5 } = {}) {
  if (r <= 0) return; // springy easings dip below zero
  g.beginPath();
  g.arc(x, y, Math.max(0, r), 0, 7);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
}
// Yellow light over black turns olive, so big glows use amber instead.
const mixA = (c, a) => (/^#[0-9a-f]{6}$/i.test(c) ? c + Math.round(a * 255).toString(16).padStart(2, '0') : 'transparent');
const warm = (c) => (c === C.gold ? '#ff9410' : c);
export function haze(g, x, y, r, color, a = 0.5) {
  if (r <= 0) return; // springy easings dip below zero
  if (r > 200) color = warm(color);
  // Clean look: glow hugs its source. Big ones only tint the black, they must never read as fog.
  const f = g.createRadialGradient(x, y, 0, x, y, r);
  f.addColorStop(0, color);
  f.addColorStop(0.45, mixA(color, 0.28));
  f.addColorStop(1, mixA(color, 0));
  g.save();
  g.globalAlpha *= clamp(a) * (r > 200 ? 0.42 : 0.62);
  g.globalCompositeOperation = 'lighter';
  g.fillStyle = f;
  g.fillRect(x - r, y - r, 2 * r, 2 * r);
  g.restore();
}
export function type(g, s, x, y, size, color = C.white, { font = 'Anton', align = 'center', sp = 0 } = {}) {
  g.font = `${font === 'Inter' ? '700 ' : ''}${size}px ${font}`;
  g.textAlign = align;
  g.textBaseline = 'middle';
  g.letterSpacing = `${sp}px`;
  g.fillStyle = color;
  g.fillText(s, x, y);
  g.letterSpacing = '0px';
}

// ---------------------------------------------------------------- city
export function sky(g, color, T, { ring = true, power = 0.5, y = 1080 } = {}) {
  g.fillStyle = '#050507';
  g.fillRect(-300, -300, W + 600, H + 600);
  haze(g, W / 2, y, 900, color, power * 0.55);
  if (ring) {
    g.globalAlpha = 0.45;
    circle(g, W / 2, 980, 400 + 6 * Math.sin(T * 2), { stroke: color, lw: 2.5 });
    g.globalAlpha = 1;
  }
}
export function city(g, { seed = 1, drift = 0, light = C.gold, body = '#0c0c11', a = 1, h = 1 } = {}) {
  const r = rng(seed);
  g.save();
  g.globalAlpha *= a;
  for (let x = -260; x < W + 260;) {
    const w = 80 + r() * 90, top = HZ - (150 + r() * 330) * h;
    const px = x + drift;
    g.fillStyle = body;
    g.fillRect(px, top, w + 2, HZ - top);
    for (let y = top + 24; y < HZ - 24; y += 32) for (let i = 14; i < w - 14; i += 26) {
      const on = r();
      if (on > 0.72) {
        g.globalAlpha = a * (0.3 + 0.7 * r());
        g.fillStyle = light;
        g.fillRect(px + i, y, 11, 15);
        g.globalAlpha = a;
      }
    }
    x += w;
  }
  g.restore();
}
export function ground(g, color, T, { grid = true, speed = 0 } = {}) {
  g.fillStyle = '#060608';
  g.fillRect(-300, HZ, W + 600, H);
  if (grid) {
    g.save();
    g.globalAlpha = 0.2;
    g.strokeStyle = color;
    g.lineWidth = 2;
    g.beginPath();
    for (let i = -9; i <= 9; i++) { g.moveTo(W / 2 + i * 70, HZ); g.lineTo(W / 2 + i * 330, H + 100); }
    for (let i = 0; i < 9; i++) {
      const k = (i + ((T * speed) % 1)) / 9, y = HZ + 640 * k ** 2.2;
      g.moveTo(-300, y); g.lineTo(W + 300, y);
    }
    g.stroke();
    g.restore();
  }
  haze(g, W / 2, HZ, 520, color, 0.22);
  poly(g, [[-300, HZ], [W + 300, HZ]], { stroke: color, lw: 6, close: false });
}
export function dust(g, T, color = C.gold, n = 46, { up = 40, seed = 3 } = {}) {
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const x = r() * W, y0 = r() * H, v = up * (0.4 + r()), s = 2 + r() * 4, ph = r() * 6;
    const y = (((y0 - T * v) % H) + H) % H;
    g.globalAlpha = 0.25 + 0.45 * Math.abs(Math.sin(T * 2 + ph));
    g.fillStyle = r() > 0.4 ? color : '#fff';
    g.fillRect(x + 14 * Math.sin(T + ph), y, s, s);
  }
  g.globalAlpha = 1;
}
export function rain(g, T, color = '#9db8ff', n = 70, a = 0.4) {
  const r = rng(9);
  g.save();
  g.globalAlpha = a;
  g.strokeStyle = color;
  g.lineWidth = 2.5;
  g.beginPath();
  for (let i = 0; i < n; i++) {
    const v = 1500 + r() * 700, y = ((r() * 2200 + T * v) % 2200) - 150, x = r() * 1300 - y * 0.1;
    g.moveTo(x, y); g.lineTo(x - 7, y + 62);
  }
  g.stroke();
  g.restore();
}

// ------------------------------------------------------------- effects
export function rays(g, x, y, color, T, { n = 14, r = 1500, a = 0.25, spin = 0.25 } = {}) {
  if (a <= 0.002) return;
  g.save();
  g.translate(x, y);
  g.rotate(T * spin);
  const f = g.createRadialGradient(0, 0, 60, 0, 0, r);
  f.addColorStop(0, warm(color));
  f.addColorStop(1, 'transparent');
  g.fillStyle = f;
  g.globalAlpha *= a * 0.6;
  g.beginPath();
  for (let i = 0; i < n; i++) {
    const w = Math.PI / n / 2, m = (i * 2 * Math.PI) / n;
    g.moveTo(0, 0); g.lineTo(r * Math.cos(m - w), r * Math.sin(m - w)); g.lineTo(r * Math.cos(m + w), r * Math.sin(m + w));
  }
  g.fill();
  g.restore();
}
export function burst(g, x, y, t, { n = 40, colors = [C.white, C.gold, C.red], v = 1100, seed = 1, grav = 1500, life = 1.1, s = 1 } = {}) {
  if (t < 0 || t > life) return;
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const a = r() * 6.283, sp = v * (0.25 + r()), size = (8 + r() * 22) * s, spin = (r() - 0.5) * 16, c = colors[i % colors.length];
    const d = (1 - Math.exp(-3 * t)) / 3;
    at(g, x + Math.cos(a) * sp * d, y + Math.sin(a) * sp * d + 0.5 * grav * t * t, () => poly(g, [[0, -size], [size * 0.8, size * 0.6], [-size * 0.5, size * 0.4]], { fill: c }), { r: spin * t, a: 1 - (t / life) ** 2 });
  }
}
export function shock(g, x, y, t, color = C.white, { r = 700, dur = 0.5, lw = 26 } = {}) {
  if (t < 0 || t > dur) return;
  const k = out(t / dur);
  g.globalAlpha = 1 - k;
  circle(g, x, y, r * k, { stroke: color, lw: lw * (1 - k) + 1 });
  g.globalAlpha = 1;
}
export function streaks(g, T, color, { n = 26, v = 2600, y0 = 640, y1 = HZ - 10, a = 0.5, dir = -1 } = {}) {
  const r = rng(5);
  g.save();
  g.globalAlpha = a;
  for (let i = 0; i < n; i++) {
    const len = 120 + r() * 360, y = lerp(y0, y1, r()), sp = v * (0.5 + r());
    const x = ((((r() * 1700 + dir * T * sp) % 1700) + 1700) % 1700) - 350;
    g.fillStyle = r() > 0.35 ? color : '#fff';
    g.fillRect(x, y, len, 2 + r() * 3);
  }
  g.restore();
}
/** A hit. Kept to a short, faint tint: full white frames look like haze. */
export function flash(g, t, a = 0.8, color = '#fff', dur = 0.1) {
  dur = Math.min(dur, 0.1);
  if (t < 0 || t > dur) return;
  g.globalAlpha = 0.16 * a * (1 - t / dur);
  g.fillStyle = color;
  g.fillRect(-300, -300, W + 600, H + 600);
  g.globalAlpha = 1;
}
/** Small info card below the scene. */
export function hud(g, t, label, value, color, { bar, y = 1490, w = 470 } = {}) {
  const k = cue(t, 0, 0.22, back);
  at(g, W / 2, y, () => {
    g.beginPath();
    g.roundRect(-w / 2, -58, w, 116, 18);
    g.fillStyle = 'rgba(8,8,12,.92)'; g.fill();
    g.strokeStyle = color; g.lineWidth = 4; g.stroke();
    type(g, label, -w / 2 + 34, bar == null ? 0 : -18, 25, '#a9a9b8', { font: 'Inter', align: 'left', sp: 1 });
    type(g, value, w / 2 - 34, bar == null ? 2 : -16, 46, color === C.red ? '#ff5262' : color, { align: 'right' });
    if (bar != null) {
      g.fillStyle = '#25252e'; g.beginPath(); g.roundRect(-w / 2 + 34, 24, w - 68, 12, 6); g.fill();
      g.fillStyle = color; g.beginPath(); g.roundRect(-w / 2 + 34, 24, Math.max(12, (w - 68) * clamp(bar)), 12, 6); g.fill();
    }
  }, { s: 0.7 + 0.3 * k, a: k });
}

// ------------------------------------------------------------- figures
const rad = Math.PI / 180;
const tip = ([x, y], a, l) => [x + Math.sin(a * rad) * l, y + Math.cos(a * rad) * l];

/**
 * Person with a neon outline: everything is drawn once fat in colour and once
 * thin in black, so the outline runs around the whole silhouette.
 * Angles in degrees: 0 hangs down, positive swings to the front (+x).
 */
export function person(g, o) {
  const { x, y = HZ, h = 520, color = C.red, look = 'hood', dir = 1, side = false, lw = 6, eyes = C.white, fill = C.ink, a = 1 } = o;
  const p = { lean: 0, head: 0, aL: [-8, -4], aR: [8, 4], lL: [-5, -2], lR: [5, 2], lift: 0, ...o.pose };
  const u = h / 100, w = side ? 0.45 : 1;
  const legs = [p.lL, p.lR].map(([m, n], i) => {
    const hip = [(i ? 5 : -5) * w, 0], knee = tip(hip, m, 23), ankle = tip(knee, n, 23);
    return { hip, knee, ankle };
  });
  const low = p.sit ?? Math.max(...legs.map((l) => l.ankle[1])) + 3.5;
  const up = (d, px = 0) => { const s = Math.sin(p.lean * rad), c = Math.cos(p.lean * rad); return [s * d + c * px, -c * d + s * px]; };
  const neck = up(35), sh = [up(32, -9.5 * w), up(32, 9.5 * w)];
  const ha = p.lean + p.head, head = [neck[0] + Math.sin(ha * rad) * 9, neck[1] - Math.cos(ha * rad) * 9];
  const arms = [p.aL, p.aR].map(([m, n], i) => { const el = tip(sh[i], m, 17); return { s: sh[i], el, hand: tip(el, n, 16) }; });

  const line = (pts, width, c) => poly(g, pts, { stroke: c, lw: width, close: false });
  const arm = (m, grow, c) => { line([m.s, m.el, m.hand], 7.6 + grow, c); circle(g, ...m.hand, 3.9 + grow / 2, { fill: c }); };
  const skull = (grow, c) => at(g, ...head, () => {
    const opt = { fill: c, stroke: c, lw: 2 + grow };
    if (look === 'hood') {
      g.beginPath();
      g.moveTo(-10.5, 11); g.bezierCurveTo(-11, -4, -8, -13, 0.5, -13.5); g.bezierCurveTo(8.5, -13, 11, -4, 10.5, 11); g.closePath();
      g.lineJoin = 'round'; g.fillStyle = g.strokeStyle = c; g.lineWidth = 2 + grow; g.fill(); g.stroke();
    } else if (look === 'hair') {
      g.beginPath();
      g.moveTo(-9, 17); g.bezierCurveTo(-11, 2, -10, -10, 0, -10); g.bezierCurveTo(10, -10, 11, 2, 9, 17); g.closePath();
      g.lineJoin = 'round'; g.fillStyle = g.strokeStyle = c; g.lineWidth = 2 + grow; g.fill(); g.stroke();
    } else {
      circle(g, 0, 0, 7.4 + grow / 2, { fill: c });
      line([[0, 3], [0, 12]], 6 + grow, c);
      if (look === 'cap') { poly(g, [[-7.6, -1], [-6.5, -8], [0, -10], [6.5, -8], [7.6, -1]], opt); line([[4, -1.5], [side ? 15 : 12, -0.5]], 2.6 + grow, c); }
      if (look === 'bun') circle(g, side ? -7 : 0, -9, 4.4 + grow / 2, { fill: c });
    }
  }, { r: ha * rad });
  const body = (grow, c) => {
    for (const [i, l] of legs.entries()) {
      line([l.hip, l.knee, l.ankle], 9.8 + grow, c);
      const f = side ? 1 : i ? 0.7 : -0.7;
      line([[l.ankle[0], l.ankle[1] + 1], [l.ankle[0] + 7 * f, l.ankle[1] + 1.4]], 5 + grow, c);
    }
    const b = side ? 7.5 : 10.4, hem = side ? 7.5 : 9.4;
    poly(g, [up(32, -b), up(34.5, -b * 0.6), up(34.5, b * 0.6), up(32, b), up(-1, hem), up(-1, -hem)], { fill: c, stroke: c, lw: 5 + grow });
    if (look === 'hair' || look === 'bun') poly(g, [up(8, -hem), up(8, hem), up(-20, hem + 5), up(-20, -hem - 5)], { fill: c, stroke: c, lw: 3 + grow });
    skull(grow, c);
  };
  g.save();
  g.globalAlpha *= a;
  g.translate(x, y - (low + p.lift) * u);
  g.scale(dir * u, u);
  const gr = (2 * lw) / u;
  for (const m of arms) arm(m, gr, color);
  body(gr, color);
  arm(arms[0], 0, fill);
  body(0, fill);
  if (!side) { const dim = mix('#08080b', color.startsWith('#') ? color : C.red, 0.4); line([up(22), up(0)], 0.7, dim); line([up(0, -8), up(0, 8)], 0.7, dim); }
  for (const m of side ? [arms[1]] : arms) { arm(m, 1.2, mix('#08080b', color.startsWith('#') ? color : C.red, 0.42)); arm(m, 0, fill); }
  at(g, ...head, () => {
    if (o.back) return;
    if (look === 'hood') {
      g.beginPath(); g.ellipse(side ? 3 : 0, 0.5, side ? 5.5 : 6.8, 8.6, 0, 0, 7);
      g.fillStyle = '#000'; g.fill(); g.strokeStyle = mix('#08080b', color.startsWith('#') ? color : C.red, 0.42); g.lineWidth = 0.8; g.stroke();
    }
    if (eyes) for (const s of side ? [1] : [-1, 1]) poly(g, [[s * 1.3 + (side ? 3 : 0), 0.3], [s * 4.6 + (side ? 3 : 0), -1], [s * 4.2 + (side ? 3 : 0), 0.9]], { fill: eyes, stroke: eyes, lw: 0.5 });
  }, { r: ha * rad });
  g.restore();
  const world = ([px, py]) => [x + dir * px * u, y - (low + p.lift) * u + py * u];
  return { head: world(head), handL: world(arms[0].hand), handR: world(arms[1].hand), hip: world([0, 0]), neck: world(neck) };
}
/** Leg and arm swing for running, phase in turns. */
export function run(ph, power = 1) {
  const s = Math.sin(ph * 6.283), c = Math.cos(ph * 6.283);
  const leg = (q, k) => [q * 48 * power, q * 48 * power - (30 + 55 * Math.max(0, k)) * power];
  return { lean: 16 * power, head: -8 * power, lL: leg(s, c), lR: leg(-s, -c), aL: [-s * 55 * power, -s * 55 * power + 85 * power], aR: [s * 55 * power, s * 55 * power + 85 * power], lift: Math.abs(c) * 5 * power };
}
export function walk(ph) {
  const s = Math.sin(ph * 6.283), c = Math.cos(ph * 6.283);
  return { lean: 3, lL: [s * 24, s * 24 - 26 * Math.max(0, c)], lR: [-s * 24, -s * 24 - 26 * Math.max(0, -c)], aL: [-s * 22, -s * 22 + 14], aR: [s * 22, s * 22 + 14] };
}

/** Big hooded head and shoulders. `glow` 0..1 drives the eyes. */
export function bust(g, x, y, s, { color = C.red, eye = C.red, glow = 1, open = 0, lw = 9, fill = C.ink } = {}) {
  at(g, x, y, () => {
    const shape = () => {
      g.beginPath();
      g.moveTo(-470, 1000); g.bezierCurveTo(-400, 330, -290, 270, -175, 215);
      g.bezierCurveTo(-225, 60, -215, -210, 0, -245);
      g.bezierCurveTo(215, -210, 225, 60, 175, 215);
      g.bezierCurveTo(290, 270, 400, 330, 470, 1000);
    };
    shape();
    g.fillStyle = fill; g.fill(); g.strokeStyle = color; g.lineWidth = lw; g.lineJoin = 'round'; g.stroke();
    g.beginPath(); g.ellipse(0, 10, 132, 172, 0, 0, 7); g.fillStyle = '#000'; g.fill();
    g.strokeStyle = mix('#08080b', color, 0.6); g.lineWidth = 5; g.stroke();
    for (const q of [-1, 1]) {
      poly(g, [[q * 22, 6], [q * 92, -26], [q * 84, 10], [q * 40, 20]], { fill: eye });
      haze(g, q * 58, 0, 130, eye, 0.9 * glow);
      poly(g, [[q * 62, 205], [q * 70, 330]], { stroke: mix('#08080b', color, 0.55), lw: 6, close: false });
    }
    if (open) open(g);
  }, { s });
}

export function wolf(g, { x, y = HZ, s = 1, ph = 0, color = C.red, lw = 6, eye = C.gold, dir = 1 }) {
  const a = Math.sin(ph * 6.283), b = Math.sin(ph * 6.283 + 0.9), lift = 12 * Math.abs(Math.cos(ph * 6.283));
  const parts = (grow, c) => {
    const L = (pts, w) => poly(g, pts, { stroke: c, lw: w + grow, close: false });
    const leg = (px, py, k, f) => { const kn = [px + k * 42 + f * 6, py + 44]; L([[px, py], kn, [kn[0] + k * 30 - f * 16, kn[1] + 42 - Math.max(0, -k) * 24]], 15); };
    leg(-74, -96, a, 1); leg(-56, -96, b, 1); leg(62, -92, -a, -1); leg(80, -92, -b, -1);
    poly(g, [[-96, -126], [-30, -132], [50, -146], [96, -128], [84, -84], [20, -84], [-40, -92], [-92, -88]], { fill: c, stroke: c, lw: 18 + grow });
    L([[-98, -120], [-150, -112 + 14 * b], [-188, -132 + 24 * b]], 20);
    poly(g, [[74, -132], [118, -186], [142, -184], [148, -164], [206, -146], [204, -134], [140, -128], [104, -100]], { fill: c, stroke: c, lw: 10 + grow });
    poly(g, [[112, -186], [112, -222], [136, -188]], { fill: c, stroke: c, lw: 5 + grow });
    poly(g, [[96, -178], [88, -210], [114, -186]], { fill: c, stroke: c, lw: 5 + grow });
  };
  at(g, x, y - lift * s, () => {
    parts((2 * lw) / s, color);
    parts(0, C.ink);
    poly(g, [[146, -166], [166, -160], [148, -156]], { fill: eye });
    haze(g, 154, -161, 46, eye, 0.9);
  }, { s, sx: dir });
}

export function crown(g, x, y, s, { color = C.gold, fill = '#1a1404', a = 1, r = 0 } = {}) {
  at(g, x, y, () => {
    poly(g, [[-110, 50], [-135, -62], [-66, -8], [0, -100], [66, -8], [135, -62], [110, 50]], { fill, stroke: color, lw: 9 });
    poly(g, [[-106, 24], [106, 24]], { stroke: color, lw: 6, close: false });
    for (const [px, py] of [[-135, -68], [0, -108], [135, -68]]) circle(g, px, py, 13, { fill: color });
  }, { s, a, r });
}
