// Everything 2D: subtitles, comic words, cards, sparkles.
import { rng } from './cat.js';
const W = 1080, H = 1920;
const clamp = (v) => Math.min(1, Math.max(0, v));
const popIn = (k) => (k >= 1 ? 1 : 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2);

function text(c, s, x, y, size, fill, { weight = 700, stroke = size * 0.26, align = 'center', line = '#0b0b0d' } = {}) {
  c.font = `${weight} ${size}px Pop`;
  c.textAlign = align;
  c.textBaseline = 'middle';
  c.lineJoin = 'round';
  if (stroke) {
    c.lineWidth = stroke;
    c.strokeStyle = line;
    c.strokeText(s, x, y);
  }
  c.fillStyle = fill;
  c.fillText(s, x, y);
}

function wrap(c, s, max) {
  const lines = [];
  let cur = '';
  for (const w of s.split(' ')) {
    const n = cur ? `${cur} ${w}` : w;
    if (cur && c.measureText(n).width > max) {
      lines.push(cur);
      cur = w;
    } else cur = n;
  }
  lines.push(cur);
  return lines;
}

function subtitle(c, b, t) {
  if (!b.say) return;
  const k = clamp((t - b.voice + 0.06) / 0.16);
  if (k <= 0 || t > b.next - 0.04) return;
  const mom = b.who === 'mommy';
  const size = b.big ? 106 : 80;
  c.save();
  c.globalAlpha = k;
  c.font = `700 ${size}px Pop`;
  const lines = wrap(c, mom ? `"${b.say}"` : b.say, 900);
  c.translate(W / 2, 1310);
  c.scale(0.86 + 0.14 * popIn(k), 0.86 + 0.14 * popIn(k));
  lines.forEach((l, i) => text(c, l, 0, (i - (lines.length - 1) / 2) * size * 1.22, size, mom ? '#ffb3cf' : b.big ? '#ffd829' : '#ffffff'));
  c.restore();
}

function star4(c, x, y, r, a) {
  c.globalAlpha = a;
  c.fillStyle = '#fff6c2';
  c.beginPath();
  for (let i = 0; i < 8; i++) {
    const q = (i / 8) * Math.PI * 2;
    const d = i % 2 ? r * 0.24 : r;
    c.lineTo(x + Math.sin(q) * d, y - Math.cos(q) * d);
  }
  c.fill();
  c.globalAlpha = 1;
}

function panel(c, x, y, w, h, bg, bw = 12) {
  c.fillStyle = bg;
  c.strokeStyle = '#0b0b0d';
  c.lineWidth = bw;
  c.fillRect(x, y, w, h);
  c.strokeRect(x, y, w, h);
}

const FX = {
  pop(c, f, t, k) {
    c.translate(f.x * W, f.y * H);
    c.rotate((f.rot || 0) + Math.sin(t * 30) * 0.02 * (1 - k));
    c.scale(popIn(clamp(t / 0.16)), popIn(clamp(t / 0.16)));
    text(c, f.text, 0, 0, f.size || 130, f.color, { weight: 800 });
  },
  sparkle(c, f, t, k) {
    const r = rng(12);
    for (let i = 0; i < 16; i++) {
      const a = r() * 6.283, d = 130 + r() * 330, ph = r();
      const tw = Math.max(0, Math.sin((t * 1.3 + ph) * 6.283));
      star4(c, f.x * W + Math.cos(a) * d, f.y * H + Math.sin(a) * d * 0.8, 16 + 26 * r() * tw, tw * (1 - k ** 4));
    }
  },
  card(c, f, t) {
    const s = popIn(clamp(t / 0.22));
    c.translate(W / 2, 330);
    c.rotate(-0.015);
    c.scale(s, s);
    panel(c, -330, -200, 660, 400, '#fffdf6');
    text(c, f.title, 0, -145, 56, '#15151a', { weight: 800, stroke: 0 });
    text(c, f.source, 0, -95, 32, '#55555f', { stroke: 0 });
    f.bars.forEach(([name, v, col], i) => {
      const x = (i - (f.bars.length - 1) / 2) * 260;
      const h = 185 * v * clamp((t - 0.25) / 0.5) + 3;
      c.fillStyle = col;
      c.fillRect(x - 62, 135 - h, 124, h);
      text(c, name, x, 164, 32, '#15151a', { stroke: 0 });
    });
  },
  sign(c, f, t) {
    const s = popIn(clamp(t / 0.2));
    c.translate(W / 2, 270);
    c.rotate(-0.025);
    c.scale(s, s);
    panel(c, -350, -120, 700, 240, f.color, 14);
    text(c, f.text, 0, -28, 88, '#ffd829', { weight: 800, stroke: 20 });
    text(c, f.sub, 0, 66, 54, '#ffffff', { weight: 700, stroke: 14 });
  },
  scale(c, f, t) {
    const s = popIn(clamp(t / 0.2));
    c.translate(W / 2, 280);
    c.scale(s, s);
    panel(c, -340, -125, 680, 250, '#20262e', 14);
    const q = t - 0.1;
    let msg = `${(4 + q * q * 26).toFixed(1)} kg`;
    let col = '#7dffa0';
    if (q > 1.0) {
      msg = 'ONE AT A TIME!';
      col = Math.sin(t * 16) > -0.3 ? '#ff5a4f' : '#7a2a26';
    }
    text(c, msg, 0, 6, q > 1.0 ? 78 : 112, col, { weight: 800, stroke: 0 });
  },
  arrow(c, f, t) {
    const y = f.y * H - 190 + Math.sin(t * 9) * 16;
    c.translate(f.x * W, y);
    const s = popIn(clamp(t / 0.18));
    c.scale(s, s);
    text(c, f.text, 0, -150, 110, '#ff5a4f', { weight: 800 });
    c.beginPath();
    [[-26, -80], [26, -80], [26, 20], [66, 20], [0, 100], [-66, 20], [-26, 20]].forEach(([a, b]) => c.lineTo(a, b));
    c.closePath();
    c.lineWidth = 24;
    c.strokeStyle = '#0b0b0d';
    c.lineJoin = 'round';
    c.stroke();
    c.fillStyle = '#ff5a4f';
    c.fill();
  },
  tear(c, f, t) {
    for (let i = 0; i < 2; i++) {
      const q = (t * 0.9 + i * 0.5) % 1;
      const x = f.x * W + i * 46, y = f.y * H + q * 150;
      c.globalAlpha = 1 - q;
      c.beginPath();
      c.moveTo(x, y - 34);
      c.bezierCurveTo(x + 30, y + 6, x + 20, y + 28, x, y + 28);
      c.bezierCurveTo(x - 20, y + 28, x - 30, y + 6, x, y - 34);
      c.fillStyle = '#6cc7f5';
      c.strokeStyle = '#0b3a57';
      c.lineWidth = 5;
      c.fill();
      c.stroke();
    }
  },
  burst(c, f, t, k) {
    const r = rng(3);
    c.translate(W / 2, 700);
    c.globalAlpha = 0.8 * (1 - k * 0.5);
    c.fillStyle = '#ffffff';
    const seed = Math.floor(t * 12);
    for (let i = 0; i < 26; i++) {
      const a = (i / 26) * 6.283 + ((seed * 0.37) % 1) * 0.2;
      const d = 610 + r() * 160;
      c.beginPath();
      c.moveTo(Math.cos(a) * d, Math.sin(a) * d * 1.25);
      c.lineTo(Math.cos(a - 0.022) * 1700, Math.sin(a - 0.022) * 1700);
      c.lineTo(Math.cos(a + 0.022) * 1700, Math.sin(a + 0.022) * 1700);
      c.fill();
    }
  },
  halo(c, f, t, k) {
    const g = c.createRadialGradient(W / 2, 640, 60, W / 2, 640, 900);
    g.addColorStop(0, 'rgba(255,240,170,0)');
    g.addColorStop(0.35, 'rgba(255,240,170,.34)');
    g.addColorStop(1, 'rgba(255,240,170,0)');
    c.globalAlpha = clamp(t / 0.3) * (1 - k ** 5);
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    c.translate(W / 2, 640);
    c.fillStyle = 'rgba(255,246,200,.22)';
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * 6.283 + t * 0.25;
      c.beginPath();
      c.moveTo(Math.cos(a) * 330, Math.sin(a) * 330);
      c.lineTo(Math.cos(a - 0.09) * 1500, Math.sin(a - 0.09) * 1500);
      c.lineTo(Math.cos(a + 0.09) * 1500, Math.sin(a + 0.09) * 1500);
      c.fill();
    }
  },
  dots(c, f, t) {
    const n = Math.min(3, 1 + Math.floor(t / 0.22));
    for (let i = 0; i < n; i++) {
      c.beginPath();
      c.arc(f.x * W + (i - 1) * 78, f.y * H, 24, 0, 6.283);
      c.fillStyle = '#fff';
      c.strokeStyle = '#0b0b0d';
      c.lineWidth = 15;
      c.stroke();
      c.fill();
    }
  },
};

export function drawOverlay(c, T, tl, beats) {
  const { t, beat } = T;
  const v = c.createRadialGradient(W / 2, H * 0.42, H * 0.3, W / 2, H * 0.45, H * 0.72);
  v.addColorStop(0, 'rgba(20,8,20,0)');
  v.addColorStop(1, 'rgba(20,8,20,.42)');
  c.fillStyle = v;
  c.fillRect(0, 0, W, H);
  if (beat.black) {
    c.fillStyle = '#000';
    c.fillRect(0, 0, W, H);
  }
  for (const b of beats) {
    for (const f of b.fx || []) {
      const t0 = (f.from === 'end' ? b.end : b.voice) + f.dt;
      const until = f.until ? beats.find((x) => x.id === f.until).start : f.dur > 90 ? b.next : t0 + f.dur;
      if (t < t0 || t >= until) continue;
      c.save();
      FX[f.kind](c, f, t - t0, clamp((t - t0) / (until - t0)));
      c.restore();
    }
  }
  subtitle(c, beat, t);
}
