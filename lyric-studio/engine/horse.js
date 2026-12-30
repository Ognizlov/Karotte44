import { C, lerp, haze, circle, at } from './lib.js';
import { path, line, dimmed } from './parts.js';

/** Galloping horse, y = hooves, facing right. */
export function horse(g, x, y, s, ph, color = C.red, { stand = 0, eye = C.white } = {}) {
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
