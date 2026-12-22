/* =====================================================================
   LEVEL-SYSTEM (gemeinsam für Who Liked, Falsche Frage und Duell)
   XP bis Level L (n = L-1): 25,5·n + 4,5·n² – muss zu wl_level() in der Datenbank passen
   ===================================================================== */
const xpFor = (L) => (51 * (L - 1) + 9 * (L - 1) * (L - 1)) / 2;
function levelOf(xp) { let L = 1; while (xpFor(L + 1) <= (xp || 0)) L++; return L; }
RAR.m = ["Mythisch", "#ff6bf0"];
const GOLD_ST = [[0, "#fffbe0"], [.35, "#ffd34d"], [.7, "#e08a00"], [1, "#8a4b00"]];
const lvStar = (r, fill, extra = "") => { let d = ""; for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, q = i % 2 ? r * .45 : r; d += (i ? "L" : "M") + f1(q * Math.cos(a)) + " " + f1(q * Math.sin(a)); } return `<path d="${d}z" fill="${fill}" stroke-linejoin="round" ${extra}/>`; };

Object.assign(ART, {
  /* Level 10: Party-Küken */
  "lv-chick": () => `<defs>${svRg("bg", [[0, "#8be9ff"], [1, "#2563eb"]], 'cx=".5" cy=".35" r=".85"')}${svRg("bd", [[0, "#fff6b0"], [.6, "#ffd93d"], [1, "#f5a524"]], 'cx=".4" cy=".3" r=".9"')}${svLg("ht", [[0, "#ff5cc8"], [1, "#a21caf"]])}</defs><rect width="100" height="100" fill="url(#bg)"/>
    ${Array.from({ length: 14 }, (_, i) => { const x = 6 + (i * 37) % 90, d = f1(2.2 + (i % 4) * .5), b = f1(-i * .47); return `<rect x="${x}" y="-6" width="4" height="6" rx="1" fill="${["#ff5c8a", "#ffe14d", "#7dff6a", "#fff"][i % 4]}"><animateTransform attributeName="transform" type="translate" values="0 0;${i % 2 ? 6 : -6} 112" dur="${d}s" begin="${b}s" repeatCount="indefinite"/></rect>`; }).join("")}
    ${A.bob(`<g>${rot([-3, 3, -3], 1.2, 50, 90)}<path d="M36 92l-4 6M36 92v7M36 92l4 6M64 92l-4 6M64 92v7M64 92l4 6" stroke="#e8740c" stroke-width="2.4" stroke-linecap="round"/>
      <ellipse cx="50" cy="66" rx="30" ry="28" fill="url(#bd)" stroke="#b45309" stroke-width="1.6"/><ellipse cx="50" cy="76" rx="17" ry="14" fill="#fffbe0" opacity=".75"/>
      <g>${rot([0, 32, 0], .6, 24, 62)}<path d="M24 58Q6 60 8 76Q20 80 28 70z" fill="#ffc21a" stroke="#b45309" stroke-width="1.4"/></g><g>${rot([0, -32, 0], .6, 76, 62)}<path d="M76 58Q94 60 92 76Q80 80 72 70z" fill="#ffc21a" stroke="#b45309" stroke-width="1.4"/></g>
      ${A.eyes(50, 58, 11, 5)}${A.blush(50, 66, 19)}<path d="M43 63Q50 58 57 63L50 71z" fill="#ff8a1a" stroke="#b45309" stroke-width="1.2" stroke-linejoin="round"/>
      <path d="M34 42L51 6 66 40Q50 48 34 42z" fill="url(#ht)" stroke="#701a75" stroke-width="1.6" stroke-linejoin="round"/><path d="M41 28l19 2M37 36l27 1" stroke="#fff" stroke-width="3" opacity=".85"/>
      <circle cx="51" cy="7" r="5.5" fill="#ffe14d" stroke="#b45309" stroke-width="1"/></g>`, 4, 1.2)}`,
  /* Level 40: Disco-Kugel */
  "lv-disco": () => { let t = ""; const cols = ["#f0abfc", "#a5f3fc", "#fde68a", "#c4b5fd", "#fda4af", "#e2e8f0"];
    for (let y = 0; y < 9; y++) for (let x = 0; x < 9; x++) t += `<rect x="${20 + x * 6.8}" y="${26 + y * 6.8}" width="6" height="6" fill="${cols[(x * 5 + y * 3) % 6]}" opacity=".5">${(x + y * 2) % 3 === 0 ? svAn("opacity", ".25;1;.25", f1(.8 + ((x * 7 + y) % 5) * .3), f1(-((x * 3 + y * 5) % 9) * .2)) : ""}</rect>`;
    return `<defs>${svRg("bg", [[0, "#7e22ce"], [1, "#14051f"]], 'cx=".5" cy=".5" r=".8"')}${svRg("sh", [[0, "#fff", .75], [.4, "#fff", 0], [1, "#1e0b3d", .7]], 'cx=".35" cy=".28" r=".85"')}<clipPath id="k"><circle cx="50" cy="56" r="30"/></clipPath></defs><rect width="100" height="100" fill="url(#bg)"/>
      ${[["#ff4fd8", 7, 0], ["#22d3ee", 9, 60], ["#fde047", 8, 120]].map(([c, d, a], i) => `<g>${rot(i % 2 ? [a + 360, a] : [a, a + 360], d, 50, 56)}<path d="M50 56L38-60H62zM50 56L38 172H62z" fill="${c}" opacity=".28"/></g>`).join("")}
      <path d="M50 0V27" stroke="#cbd5e1" stroke-width="2"/><g clip-path="url(#k)"><circle cx="50" cy="56" r="30" fill="#6d28d9"/>${t}</g><circle cx="50" cy="56" r="30" fill="url(#sh)" stroke="#f5d0fe" stroke-width="1.6"/>
      <g>${rot([-3, 3, -3], 1, 50, 56)}<path d="M24 47H76V52Q75 64 63 64Q53 64 51 53H49Q47 64 37 64Q25 64 24 52z" fill="#0b0712" stroke="#ff4fd8" stroke-width="1.6"/><path d="M29 50l8 9M34 50l6 7M56 50l8 9" stroke="#fff" stroke-width="1.6" opacity=".6"/></g>
      <path d="M38 71q12 10 24 0q-2 9-12 9t-12-9z" fill="#fff" stroke="#0b0712" stroke-width="1.6"/>${A.twinkle([[26, 34, 2.4, 0], [72, 38, 2, .8], [66, 78, 1.8, 1.4], [14, 14, 1.4, .5], [86, 18, 1.6, 1.1]])}`; },
  /* Level 50: Golddrache */
  "lv-dragon": () => `<defs>${svRg("bg", [[0, "#ff7a1a"], [.5, "#8f1414"], [1, "#1a0205"]], 'cx=".5" cy=".55" r=".8"')}${svLg("gd", GOLD_ST)}${svLg("g2", [[0, "#fff3b0"], [1, "#c26a00"]])}${svLg("fl", FIRE_STOPS)}${GLOW("gw", 1.6)}</defs><rect width="100" height="100" fill="url(#bg)"/>
    ${Array.from({ length: 12 }, (_, i) => `<circle cx="${8 + i * 7.7}" cy="104" r="${f1(1 + (i % 3) * .7)}" fill="#ffd34d">${svAn("cy", "104;-4", f1(2 + (i % 4) * .7), f1(-i * .6))}${svAn("opacity", "1;.2", f1(2 + (i % 4) * .7), f1(-i * .6))}</circle>`).join("")}
    ${[1, -1].map((s) => `<g transform="translate(${s > 0 ? 0 : 100} 0) scale(${s} 1)"><g>${rot([0, -10, 0], 2.2, 34, 62)}<path d="M34 66L2 24Q4 44 1 56Q9 56 10 66Q18 66 20 76Q28 74 34 82z" fill="#b91c1c" stroke="#ffb020" stroke-width="1.8" stroke-linejoin="round"/><path d="M34 66L2 24M34 70L10 66M34 74L20 76" stroke="#ffb020" stroke-width="1.6"/></g>
      <path d="M36 32Q22 22 24 4Q32 18 46 24z" fill="url(#g2)" stroke="#6b2f00" stroke-width="1.6"/><path d="M27 46L14 40 25 54z" fill="url(#gd)" stroke="#6b2f00" stroke-width="1.4"/></g>`).join("")}
    <g>${svAn("opacity", "1;1", 1)}<animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="2.2s" repeatCount="indefinite"/>
      <path d="M50 18Q72 20 76 44Q76 54 66 62L62 82Q50 92 38 82L34 62Q24 54 24 44Q28 20 50 18z" fill="url(#gd)" stroke="#6b2f00" stroke-width="2"/>
      <path d="M50 20l5 9-5 7-5-7zM50 37l4 7-4 6-4-6z" fill="#ff5a1f" stroke="#6b2f00" stroke-width="1"/><path d="M40 66Q50 60 60 66L58 81Q50 87 42 81z" fill="url(#g2)" stroke="#6b2f00" stroke-width="1.2"/>
      ${[1, -1].map((s) => `<g transform="translate(${s > 0 ? 0 : 100} 0) scale(${s} 1)"><path d="M28 40L47 51Q42 58 33 53z" fill="#1a0205"/><ellipse cx="38" cy="49.5" rx="4.2" ry="3.4" fill="#ff2d2d" filter="url(#gw)">${svAn("fill", "#ff2d2d;#ffe14d;#ff2d2d", 1.6)}</ellipse><path d="M38 46.5v6" stroke="#1a0205" stroke-width="1.6"/><path d="M26 38L48 49" stroke="#6b2f00" stroke-width="3" stroke-linecap="round"/><ellipse cx="45.5" cy="71" rx="1.8" ry="2.6" fill="#3b0a00"/><path d="M43 81l2 6 2-5z" fill="#fff"/></g>`).join("")}</g>
    <g filter="url(#gw)">${[-14, 0, 14].map((x, i) => `<path d="M${50 + x} 104Q${42 + x} 94 ${50 + x} 84Q${58 + x} 94 ${50 + x} 104z" fill="url(#fl)">${svAn("d", `M${50 + x} 104Q${42 + x} 94 ${50 + x} 86Q${58 + x} 94 ${50 + x} 104z;M${50 + x} 104Q${40 + x} 92 ${52 + x} 78Q${60 + x} 92 ${50 + x} 104z;M${50 + x} 104Q${42 + x} 94 ${50 + x} 86Q${58 + x} 94 ${50 + x} 104z`, .7, -i * .2)}</path>`).join("")}</g>`,
  /* Level 70: Donnergott */
  "lv-thunder": () => `<defs>${svLg("bg", [[0, "#1e1b4b"], [1, "#0ea5e9"]])}${GLOW("gw", 2)}${svLg("br", [[0, "#f8fafc"], [1, "#93c5fd"]])}${svLg("hm", GOLD_ST)}</defs><rect width="100" height="100" fill="url(#bg)"/><rect width="100" height="100" fill="#e0f2fe" opacity="0">${svAn("opacity", "0;0;.75;0;.4;0;0", 3.2, 0, 'keyTimes="0;.4;.43;.47;.5;.56;1"')}</rect>
    ${[[14, 0, 0], [84, 2, 1.1], [30, -4, 2]].map(([x, y, b]) => `<path d="M${x} ${y}l-7 22h7l-6 20 16-27h-8l8-15z" fill="#fef9c3" filter="url(#gw)" opacity="0">${svAn("opacity", "0;1;.2;1;0;0", 2.4, -b, 'keyTimes="0;.05;.1;.15;.25;1"')}</path>`).join("")}
    <g fill="#334155">${[[10, 88, 18], [34, 94, 20], [64, 95, 22], [90, 88, 18]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join("")}</g>
    ${A.bob(`<path d="M24 60Q18 88 34 90Q42 104 50 94Q58 104 66 90Q82 88 76 60z" fill="url(#br)" stroke="#1e3a8a" stroke-width="1.8"/><path d="M36 74q2 10-2 14M50 78v14M64 74q-2 10 2 14" stroke="#60a5fa" stroke-width="1.8" fill="none" stroke-linecap="round"/>
      <path d="M27 40H73V58Q70 72 50 72T27 58z" fill="#f2c79a" stroke="#7c4a1e" stroke-width="1.6"/><path d="M34 66Q42 58 50 63Q58 58 66 66Q58 72 50 68Q42 72 34 66z" fill="url(#br)" stroke="#1e3a8a" stroke-width="1.4"/>
      ${[-1, 1].map((s) => `<ellipse cx="${50 + s * 11}" cy="54" rx="5" ry="3.8" fill="#e0fbff" filter="url(#gw)">${svAn("fill", "#e0fbff;#38bdf8;#e0fbff", 1.2)}</ellipse><path d="M${50 + s * 4} 50L${50 + s * 19} 45" stroke="#e2e8f0" stroke-width="4" stroke-linecap="round"/>`).join("")}
      <path d="M22 44Q22 14 50 12Q78 14 78 44Q50 34 22 44z" fill="url(#hm)" stroke="#6b3a00" stroke-width="2"/><path d="M50 12V38" stroke="#6b3a00" stroke-width="1.6"/><path d="M52 18l-7 11h5l-3 9 9-12h-5l4-8z" fill="#38bdf8" stroke="#0c4a6e" stroke-width="1"/>
      ${[1, -1].map((s) => `<g transform="translate(${s > 0 ? 0 : 100} 0) scale(${s} 1)"><path d="M23 36Q4 34 6 8Q14 12 16 18Q18 14 22 14Q21 24 30 28z" fill="#f8fafc" stroke="#1e3a8a" stroke-width="1.6"/></g>`).join("")}`, 2, 2.6)}`,
  /* Level 100: Kosmischer Herrscher */
  "lv-cosmos": () => { const r = rndGen(41); return `<defs>${svRg("bg", [[0, "#6d28d9"], [.45, "#1e1065"], [1, "#030014"]], 'cx=".5" cy=".5" r=".75"')}${svLg("sk", [[0, "#312e81"], [.5, "#1e1b4b"], [1, "#0b0726"]])}${svLg("gd", GOLD_ST)}${svRg("ha", [[.3, "#f0abfc", .9], [.6, "#22d3ee", .35], [1, "#22d3ee", 0]])}${GLOW("gw", 1.8)}<clipPath id="fc"><path d="M50 30C68 30 74 44 72 60C70 78 60 90 50 90S30 78 28 60C26 44 32 30 50 30z"/></clipPath></defs><rect width="100" height="100" fill="url(#bg)"/>${svStars(r, 34, 100, 100, 12)}
    <circle cx="50" cy="54" r="46" fill="url(#ha)">${svAn("r", "40;50;40", 3)}</circle>
    <g>${rot([0, 360], 14, 50, 56)}${Array.from({ length: 12 }, (_, i) => `<path d="M50 4L52 14H48z" fill="${i % 2 ? "#ffd34d" : "#f0abfc"}" transform="rotate(${i * 30} 50 56)"/>`).join("")}</g>
    <path d="M8 102Q14 80 36 80L50 90 64 80Q86 80 92 102z" fill="#4c1d95" stroke="url(#gd)" stroke-width="2.4"/>
    <g><animateTransform attributeName="transform" type="translate" values="0 1;0 -2;0 1" dur="3s" repeatCount="indefinite"/>
      <path d="M50 30C68 30 74 44 72 60C70 78 60 90 50 90S30 78 28 60C26 44 32 30 50 30z" fill="url(#sk)" stroke="#a78bfa" stroke-width="1.6"/>
      <g clip-path="url(#fc)">${svStars(rndGen(7), 30, 100, 100, 16)}<path d="M24 74Q50 56 78 40" stroke="#f0abfc" stroke-width="9" opacity=".3" fill="none"/><path d="M24 78Q50 62 78 48" stroke="#22d3ee" stroke-width="5" opacity=".3" fill="none"/></g>
      ${[-1, 1].map((s) => `<path d="M${50 + s * 5} 58Q${50 + s * 12} 49 ${50 + s * 19} 54Q${50 + s * 13} 62 ${50 + s * 5} 58z" fill="#fff" filter="url(#gw)">${svAn("fill", "#fff;#67e8f9;#f0abfc;#fff", 4)}</path>`).join("")}
      <path d="M43 76q7 4 14 0" stroke="#e9d5ff" stroke-width="1.8" fill="none" stroke-linecap="round"/><path d="M50 40l3.4 5-3.4 5-3.4-5z" fill="#67e8f9" filter="url(#gw)">${svAn("opacity", ".5;1;.5", 1.4)}</path>
      <path d="M26 38L20 12 34 24 42 6 50 20 58 6 66 24 80 12 74 38Q50 28 26 38z" fill="url(#gd)" stroke="#6b3a00" stroke-width="1.8" stroke-linejoin="round"/>
      ${[[20, 11, "#ff4fd8"], [42, 5.5, "#22d3ee"], [58, 5.5, "#7dff6a"], [80, 11, "#ff4fd8"]].map(([x, y, c], i) => `<circle cx="${x}" cy="${y}" r="3" fill="${c}" stroke="#fff" stroke-width=".8">${svAn("r", "2.4;3.8;2.4", 1.6, -i * .4)}</circle>`).join("")}
      <path d="M50 22l4.5 5-4.5 5-4.5-5z" fill="#ff2d78" stroke="#fff" stroke-width=".8"/></g>
    <circle r="3.4" fill="#ffb86b"><animateMotion dur="5s" repeatCount="indefinite" path="M4 60a46 13 0 0 0 92 0a46 13 0 0 0 -92 0"/></circle><circle r="2.4" fill="#67e8f9"><animateMotion dur="3.6s" repeatCount="indefinite" path="M96 66a46 11 0 0 1 -92 0a46 11 0 0 1 92 0"/></circle>`; }
});

Object.assign(DX, {
  /* Level 20: Aufsteiger – laufende Pfeile */
  boost() {
    const chev = Array.from({ length: 12 }, (_, i) => `<path d="M-6 5L0-4L6 5" fill="none" stroke="${i % 2 ? "#25f4ee" : "#7dff6a"}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" transform="rotate(${i * 30} 0 0) translate(0 -62) rotate(90)"><animate attributeName="stroke-opacity" values=".25;1;.25" dur="1.2s" begin="${f1(i * .1 - 1.2)}s" repeatCount="indefinite"/></path>`).join("");
    return { back: `<defs>${GLOW("g", 2)}</defs><g filter="url(#g)"><g transform="translate(80 80)"><g>${rot([0, 360], 9, 0, 0)}${chev}</g></g></g>`,
      front: `<defs>${svLg("a", [[0, "#7dff6a"], [1, "#25f4ee"]])}</defs><circle cx="80" cy="80" r="53" fill="none" stroke="url(#a)" stroke-width="4"/>` };
  },
  /* Level 50: Drachenring */
  dragonring() {
    const sc = Array.from({ length: 26 }, (_, i) => { const a = i * 12.2 + 26, [x, y] = P(a, 62), k = Math.min(1, (i + 3) / 14); return `<g transform="translate(${f1(x)} ${f1(y)}) rotate(${f1(a + 90)}) scale(${f1(k)})"><path d="M-8 0L-3-14 5-1z" fill="#ff5a1f" stroke="#5c0f0a" stroke-width="1.4" stroke-linejoin="round"/><ellipse rx="9" ry="6.8" fill="url(#gd)" stroke="#6b2f00" stroke-width="1.4"/><path d="M-3-4q6 4 0 8" stroke="#6b2f00" stroke-width="1.2" fill="none"/></g>`; }).join("");
    const [hx, hy] = P(346, 62);
    const head = `<g transform="translate(${f1(hx)} ${f1(hy)}) rotate(80) scale(1)"><path d="M-6-8Q-20-16-24-28Q-10-24 4-12zM2-9Q-6-20-6-30Q6-22 11-10z" fill="#fff3b0" stroke="#6b2f00" stroke-width="1.4"/><path d="M-14-9Q2-14 16-7L30-3Q33 1 29 4L14 6 10 10Q-4 14-14 9z" fill="url(#gd)" stroke="#6b2f00" stroke-width="1.8" stroke-linejoin="round"/><path d="M14 6l3 5 2-5.6 3 4.4 2-5" fill="#fff" stroke="#6b2f00" stroke-width=".8"/><ellipse cx="7" cy="-3.5" rx="4" ry="3" fill="#fff"/><circle cx="8" cy="-3.5" r="2" fill="#ff1f1f"><animate attributeName="r" values="1.6;2.6;1.6" dur="1.4s" repeatCount="indefinite"/></circle><circle cx="27" cy="-1" r="1.1" fill="#3b0a00"/>
      <g transform="translate(32 2)"><path d="M0 0Q9-7 18 0Q9 7 0 0z" fill="url(#fl)" opacity=".95"><animate attributeName="d" values="M0 0Q8-5 14 0Q8 5 0 0z;M0 0Q10-8 21-2Q11 7 0 0z;M0 0Q8-5 14 0Q8 5 0 0z" dur=".9s" repeatCount="indefinite"/></path></g></g>`;
    const defs = `<defs>${svLg("gd", GOLD_ST)}${svLg("fl", FIRE_STOPS, false)}${GLOW("gl", 3)}</defs>`;
    return { back: `<defs>${GLOW("gl", 4)}</defs><circle cx="80" cy="80" r="64" fill="none" stroke="#ff6a00" stroke-width="7" filter="url(#gl)" opacity=".55"><animate attributeName="stroke-opacity" values=".4;1;.4" dur="1.8s" repeatCount="indefinite"/></circle>`,
      front: `${defs}<circle cx="80" cy="80" r="52.5" fill="none" stroke="#ffd34d" stroke-width="2.4"/><g>${rot([0, 360], 16, 80, 80)}${sc}${head}</g>` };
  },
  /* Level 80: Schwarzes Loch */
  blackhole() {
    const arm = (r, w, c, dur, dash, op) => `<circle cx="80" cy="80" r="${r}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-dasharray="${dash}" opacity="${op}">${rot([0, 360], dur, 80, 80)}</circle>`;
    return { back: `<defs>${svRg("h", [[.62, "#000"], [.72, "#7c2dff", .8], [.86, "#ff7a1a", .45], [1, "#ff7a1a", 0]])}${GLOW("g", 1.6)}</defs><circle cx="80" cy="80" r="79" fill="url(#h)"/><g filter="url(#g)">${arm(73, 2, "#c4b5fd", 5, "50 40 12 60", .8)}${arm(67, 4, "#ff9a3d", 3.4, "90 50 30 40", .9)}${arm(61, 5, "#ffe0a3", 2.2, "120 60 20 40", 1)}</g>
      ${Array.from({ length: 9 }, (_, i) => { const [x, y] = P(i * 40, 78), [x2, y2] = P(i * 40 + 70, 56); return `<circle r="1.8" fill="#fff"><animate attributeName="cx" values="${f1(x)};${f1(x2)}" dur="1.8s" begin="${f1(-i * .2)}s" repeatCount="indefinite"/><animate attributeName="cy" values="${f1(y)};${f1(y2)}" dur="1.8s" begin="${f1(-i * .2)}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="1.8s" begin="${f1(-i * .2)}s" repeatCount="indefinite"/></circle>`; }).join("")}`,
      front: `<defs>${GLOW("g", 1.6)}</defs><circle cx="80" cy="80" r="53" fill="none" stroke="#000" stroke-width="6"/><circle cx="80" cy="80" r="51" fill="none" stroke="#ffe0a3" stroke-width="1.8" filter="url(#g)"><animate attributeName="stroke-opacity" values=".5;1;.5" dur="1.6s" repeatCount="indefinite"/></circle>` };
  },
  /* Level 100: Krone des Kosmos – Flügel, Krone, Planetenbahnen */
  cosmos() {
    const cols = ["#ff4d8d", "#ffb02e", "#ffe94d", "#7dff6a", "#25f4ee", "#6d8bff", "#d56bff"];
    const wing = `<g transform="translate(34 92)"><g>${rot([0, -9, 0], 2.4, 0, 0)}${[[-118, 26], [-100, 31], [-82, 33], [-64, 36], [-46, 40], [-28, 36]].map(([a, L], i) => `<g transform="rotate(${a})"><path d="M0 0C9-${f1(L * .25)} 8-${f1(L * .7)} 0-${L}C-8-${f1(L * .7)}-9-${f1(L * .25)} 0 0z" fill="url(#w)" stroke="${cols[i]}" stroke-width="1.6"/><path d="M0-5V-${L - 6}" stroke="${cols[i]}" stroke-width="1" opacity=".7"/></g>`).join("")}</g></g>`;
    const orb = (r, dur, c, rev, b, s) => `<g><circle r="${s}" fill="${c}" stroke="#fff" stroke-width="1"/><animateMotion dur="${dur}s" begin="${b}s" repeatCount="indefinite" path="M80 ${80 - r}a${r} ${r} 0 1 ${rev} 0 ${2 * r}a${r} ${r} 0 1 ${rev} 0 -${2 * r}"/></g>`;
    return { back: `<defs>${GLOW("g", 4)}<linearGradient id="w" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7c3aed"/><stop offset=".6" stop-color="#f5e8ff"/><stop offset="1" stop-color="#fff"/></linearGradient></defs><circle cx="80" cy="80" r="60" fill="none" stroke="#c026d3" stroke-width="9" opacity=".6" filter="url(#g)"><animate attributeName="stroke" values="#c026d3;#2563eb;#06b6d4;#c026d3" dur="6s" repeatCount="indefinite"/></circle>${wing}<g transform="translate(160 0) scale(-1 1)">${wing}</g>`,
      front: `<defs>${svLg("gd", GOLD_ST)}${GLOW("g", 1.4)}</defs><g>${rot([0, 360], 5, 80, 80)}${cols.map((c, i) => `<circle cx="80" cy="80" r="55" fill="none" stroke="${c}" stroke-width="6" stroke-dasharray="49.4 400" stroke-dashoffset="${f1(-i * 49.37)}"/>`).join("")}</g><circle cx="80" cy="80" r="51.5" fill="none" stroke="#fff" stroke-width="1.8"/>
        ${orb(66, 5, "#ffb86b", 1, 0, 4.2)}${orb(66, 5, "#67e8f9", 1, -2.5, 3.4)}${orb(60, 8, "#f0abfc", 0, -3, 2.8)}
        <g transform="translate(80 34) scale(.72) translate(-80 -34)"><g filter="url(#g)"><path d="M52 34L46 6 63 18 80 0 97 18 114 6 108 34Q80 25 52 34z" fill="url(#gd)" stroke="#6b3a00" stroke-width="2" stroke-linejoin="round"/></g>
        ${[[46, 6, "#ff4fd8"], [80, 2, "#25f4ee"], [114, 6, "#ff4fd8"]].map(([x, y, c], i) => `<circle cx="${x}" cy="${y}" r="4" fill="${c}" stroke="#fff" stroke-width="1"><animate attributeName="r" values="3;5;3" dur="1.4s" begin="${-i * .4}s" repeatCount="indefinite"/></circle>`).join("")}<path d="M80 13l5 6-5 6-5-6z" fill="#ff2d78" stroke="#fff" stroke-width="1"/></g>
        <g transform="translate(80 140)">${lvStar(13, "url(#gd)", 'stroke="#6b3a00" stroke-width="2"')}</g>` };
  }
});

BGS.push(
  /* Level 30 */
  { id: "lv-city", cat: "level", name: "Neon-Metropole", lvl: 30, rar: "e", size: "cover", img: () => { const r = rndGen(29);
      const row = (base, n, col, h0, h1, lit) => { let o = ""; for (let i = 0; i < n; i++) { const w = 400 / n, x = i * w, h = h0 + r() * (h1 - h0); o += `<rect x="${f1(x)}" y="${f1(base - h)}" width="${f1(w - 2)}" height="${f1(h + 60)}" fill="${col}"/>`;
        if (lit) for (let y = base - h + 6; y < base - 4; y += 9) for (let k = 5; k < w - 7; k += 8) if (r() > .5) o += `<rect x="${f1(x + k)}" y="${f1(y)}" width="4" height="5" fill="${["#ffe08a", "#25f4ee", "#ff6bd6"][Math.floor(r() * 3)]}" opacity=".85">${r() > .82 ? svAn("opacity", ".9;.1;.9", f1(1.5 + r() * 3), f1(-r() * 3)) : ""}</rect>`; } return o; };
      return svS(`<defs>${svLg("s", [[0, "#12063a"], [.6, "#6b1b8f"], [1, "#ff4f9a"]])}${svLg("rf", [[0, "#ff4f9a", .5], [1, "#0b0420"]])}</defs><rect width="400" height="220" fill="url(#s)"/>${svStars(r, 40, 400, 90, 14)}<circle cx="300" cy="70" r="34" fill="#ffd6f2" opacity=".9"/><circle cx="300" cy="70" r="46" fill="#ffd6f2" opacity=".18">${svAn("r", "42;54;42", 5)}</circle>
        ${row(168, 16, "#3a1266", 40, 100, false)}${row(176, 11, "#160730", 40, 120, true)}
        ${[[96, "#25f4ee", 5, 0], [118, "#ff4fd8", 7, -3], [84, "#ffe08a", 6, -4]].map(([y, c, d, b]) => `<g><rect y="${y}" width="12" height="3" rx="1.5" fill="${c}"/><rect x="-30" y="${y + 1}" width="32" height="1" fill="${c}" opacity=".5"/><animateTransform attributeName="transform" type="translate" values="-20 0;440 -8" dur="${d}s" begin="${b}s" repeatCount="indefinite"/></g>`).join("")}
        <rect y="180" width="400" height="40" fill="#0b0420"/><rect y="180" width="400" height="40" fill="url(#rf)" opacity=".5"/>${[188, 197, 208].map((y, i) => `<path d="M0 ${y}H400" stroke="#25f4ee" stroke-width="1" opacity=".35" stroke-dasharray="${30 + i * 20} 14">${svAn("stroke-dashoffset", `0;${88 + i * 40}`, 3 - i * .6)}</path>`).join("")}`); } },
  /* Level 60 */
  { id: "lv-crystal", cat: "level", name: "Kristallhöhle", lvl: 60, rar: "e", size: "cover", img: () => { const r = rndGen(53);
      const cr = (x, y, h, w, a, c1, c2, d) => `<g transform="translate(${x} ${y}) rotate(${a})"><path d="M${-w} 0L${-w} ${-h * .75} 0 ${-h} ${w} ${-h * .75} ${w} 0z" fill="${c1}"/><path d="M0 0V${-h}L${w} ${-h * .75}V0z" fill="${c2}"/><path d="M${-w * .5} ${-h * .1}V${-h * .7}" stroke="#fff" stroke-width="1.6" opacity=".6">${svAn("opacity", ".1;.9;.1", f1(2 + r() * 2), f1(-d))}</path></g>`;
      let o = ""; const pal = [["#67e8f9", "#0891b2"], ["#f0abfc", "#a21caf"], ["#a5b4fc", "#4f46e5"], ["#5eead4", "#0f766e"]];
      for (let i = 0; i < 17; i++) { const x = i * 25 + r() * 10, edge = Math.abs(x - 200) / 200, p = pal[i % 4]; o += cr(f1(x), 224, f1(30 + edge * 95 * (.6 + r() * .5)), f1(6 + r() * 7), f1((x - 200) * -.07 + r() * 16 - 8), p[0], p[1], i * .4); }
      for (let i = 0; i < 12; i++) { const x = i * 36 + r() * 12, p = pal[(i + 2) % 4]; o += `<g opacity=".75">${cr(f1(x), -4, f1(18 + r() * 44), f1(4 + r() * 5), f1(180 + r() * 14 - 7), p[0], p[1], i * .5)}</g>`; }
      let sp = ""; for (let i = 0; i < 26; i++) sp += `<circle cx="${f1(r() * 400)}" cy="${f1(r() * 220)}" r="${f1(.8 + r() * 1.6)}" fill="#e0fbff">${svAn("opacity", "0;1;0", f1(2 + r() * 3), f1(-r() * 5))}${svAn("cy", `${f1(60 + r() * 150)};${f1(r() * 60)}`, f1(6 + r() * 6), f1(-r() * 9))}</circle>`;
      return svS(`<defs>${svRg("c", [[0, "#5eead4"], [.3, "#2563eb"], [.65, "#2e1065"], [1, "#0a0320"]], 'cx=".5" cy=".6" r=".75"')}</defs><rect width="400" height="220" fill="url(#c)"/><ellipse cx="200" cy="140" rx="90" ry="50" fill="#a5f3fc" opacity=".25">${svAn("opacity", ".12;.4;.12", 4)}</ellipse>${o}${sp}`); } },
  /* Level 90 */
  { id: "lv-storm", cat: "level", name: "Götterdämmerung", lvl: 90, rar: "l", size: "cover", img: () => { const r = rndGen(71);
      const bolt = (x, d, b) => { let y = 0, p = `M${x} -4`, bx = x; while (y < 150) { y += 14 + r() * 14; bx += r() * 30 - 15; p += `L${f1(bx)} ${f1(y)}`; } return `<g opacity="0"><path d="${p}" stroke="#c4b5fd" stroke-width="7" opacity=".5" fill="none"/><path d="${p}" stroke="#fff" stroke-width="2.4" fill="none"/>${svAn("opacity", "0;0;1;.2;1;0;0", d, b, 'keyTimes="0;.5;.52;.55;.58;.66;1"')}</g>`; };
      const cloud = (y, c, d, op) => { let q = ""; for (let i = 0; i < 18; i++) q += `<ellipse cx="${i * 50 + (i % 2) * 14}" cy="${f1(y + ((i * 7) % 5) * 4)}" rx="48" ry="22" fill="${c}"/>`; return `<g opacity="${op}">${q}<animateTransform attributeName="transform" type="translate" values="0 0;-400 0" dur="${d}s" repeatCount="indefinite"/></g>`; };
      let em = ""; for (let i = 0; i < 30; i++) em += `<circle cx="${f1(r() * 400)}" cy="230" r="${f1(.8 + r() * 1.8)}" fill="${i % 3 ? "#ffb020" : "#ff5a1f"}">${svAn("cy", "230;40", f1(3 + r() * 4), f1(-r() * 7))}${svAn("opacity", "1;0", f1(3 + r() * 4), f1(-r() * 7))}</circle>`;
      return svS(`<defs>${svLg("s", [[0, "#0b0620"], [.45, "#4c1273"], [.75, "#d9381e"], [1, "#ffb020"]])}</defs><rect width="400" height="220" fill="url(#s)"/><circle cx="200" cy="150" r="54" fill="#fff1b8" opacity=".9"/><circle cx="200" cy="150" r="80" fill="#ffd34d" opacity=".25">${svAn("r", "70;96;70", 4)}</circle>
        ${bolt(70, 4.2, 0)}${bolt(300, 5.4, -2)}${bolt(190, 6.6, -4.4)}${cloud(10, "#1a0b33", 40, .95)}${cloud(38, "#2d1150", 60, .7)}<rect width="400" height="220" fill="#fff" opacity="0">${svAn("opacity", "0;0;.35;0;0", 4.2, 0, 'keyTimes="0;.51;.53;.6;1"')}</rect>
        <path d="M0 220V170L30 150 52 168 84 120 104 146 130 132 160 176 200 186 240 176 262 140 290 156 322 112 346 150 372 138 400 166V220z" fill="#14060f"/><path d="M84 120l-9 14 8-3 6 8 5-8 5 4zM322 112l-11 16 9-3 7 9 6-9 5 5z" fill="#ff7a1a"/>
        <g fill="#14060f"><path d="M178 188V150h6v-8h4v8h4v-22l8-14 8 14v22h4v-8h4v8h6v38z"/></g>${[[197, 134], [197, 156], [184, 160], [210, 160]].map(([x, y], i) => `<rect x="${x}" y="${y}" width="5" height="8" rx="2" fill="#ffd34d">${svAn("opacity", "1;.4;1", f1(1 + i * .3))}</rect>`).join("")}${em}`); } },
  /* Level 100 */
  { id: "lv-cosmos", cat: "level", name: "Ursprung des Universums", lvl: 100, rar: "m", size: "cover", img: () => { const r = rndGen(101);
      let arms = ""; for (let k = 0; k < 3; k++) for (let i = 0; i < 46; i++) { const t = i / 46, a = k * 120 + t * 330, d = 12 + t * 175, an = a * Math.PI / 180, j = (r() - .5) * 22 * t; arms += `<circle cx="${f1(d * Math.cos(an) + j)}" cy="${f1(d * Math.sin(an) + j)}" r="${f1((1.6 + r() * 3.4) * (1.2 - t * .5))}" fill="${["#fff", "#f0abfc", "#67e8f9", "#ffd6a5", "#a5b4fc"][Math.floor(r() * 5)]}" opacity="${f1(.95 - t * .45)}"/>`; }
      let warp = ""; for (let i = 0; i < 26; i++) { const a = r() * 6.283, d = f1(1.6 + r() * 2), b = f1(-r() * 4), c = Math.cos(a), s = Math.sin(a); warp += `<circle r="1.5" fill="#fff"><animate attributeName="cx" values="${f1(200 + c * 14)};${f1(200 + c * 260)}" dur="${d}s" begin="${b}s" repeatCount="indefinite" ${SPL}/><animate attributeName="cy" values="${f1(110 + s * 10)};${f1(110 + s * 200)}" dur="${d}s" begin="${b}s" repeatCount="indefinite" ${SPL}/>${svAn("opacity", "0;1", d, b)}</circle>`; }
      return svS(`<defs>${svRg("u", [[0, "#7c3aed"], [.4, "#2a0f6b"], [1, "#04010f"]], 'cx=".5" cy=".5" r=".7"')}${svRg("co", [[0, "#fff"], [.25, "#ffe9b0", .95], [.55, "#ff6bd6", .5], [1, "#7c3aed", 0]])}</defs><rect width="400" height="220" fill="url(#u)"/>${svStars(r, 90, 400, 220, 22)}
        ${[[90, 60, "#22d3ee", 9], [320, 160, "#ff4fd8", 11], [300, 50, "#7dff6a", 13], [110, 175, "#ffb020", 10]].map(([x, y, c, d]) => `<ellipse cx="${x}" cy="${y}" rx="90" ry="46" fill="${c}" opacity=".12">${svAn("opacity", ".05;.22;.05", d)}</ellipse>`).join("")}
        <g transform="translate(200 110) scale(1 .56) rotate(-14)"><g>${rot([0, 360], 40, 0, 0)}${arms}</g></g><circle cx="200" cy="110" r="52" fill="url(#co)">${svAn("r", "44;60;44", 3.4)}</circle>${warp}
        ${[["#ffb86b", 13, 150, 62, 26, 0], ["#67e8f9", 8, 110, 40, 17, -6], ["#f0abfc", 10, 185, 84, 34, -12]].map(([c, s, rx, ry, d, b]) => `<g><circle r="${s}" fill="${c}"/><circle r="${s}" cx="${f1(s * .3)}" cy="${f1(s * .3)}" fill="#000" opacity=".25"/><ellipse rx="${f1(s * 1.8)}" ry="${f1(s * .5)}" fill="none" stroke="#fff" stroke-width="1.4" opacity=".6"/><animateMotion dur="${d}s" begin="${b}s" repeatCount="indefinite" path="M${200 - rx} 110a${rx} ${ry} 0 1 1 ${2 * rx} 0a${rx} ${ry} 0 1 1 -${2 * rx} 0"/></g>`).join("")}`); } }
);
SHOP_AVATARS.push(
  { id: "lv-chick", cat: "level", name: "Party-Küken", lvl: 10, rar: "r" },
  { id: "lv-disco", cat: "level", name: "Disco-Boss", lvl: 40, rar: "e" },
  { id: "lv-dragon", cat: "level", name: "Golddrache", lvl: 50, rar: "m", set: "lv-dragon" },
  { id: "lv-thunder", cat: "level", name: "Donnergott", lvl: 70, rar: "l" },
  { id: "lv-cosmos", cat: "level", name: "Kosmischer Herrscher", lvl: 100, rar: "m", set: "lv-cosmos" }
);
SHOP_FRAMES.push(
  { id: "lv-boost", cat: "level", dx: "boost", name: "Aufsteiger", lvl: 20, rar: "r" },
  { id: "lv-dragon", cat: "level", dx: "dragonring", name: "Drachenring", lvl: 50, rar: "m" },
  { id: "lv-hole", cat: "level", dx: "blackhole", name: "Schwarzes Loch", lvl: 80, rar: "l" },
  { id: "lv-cosmos", cat: "level", dx: "cosmos", name: "Krone des Kosmos", lvl: 100, rar: "m" }
);
Object.keys(SHOP_CATS).forEach((k) => SHOP_CATS[k].push(["level", "Level-Belohnungen"]));
SHOP_FRAMES.forEach((f) => { FRAME_BY_ID[f.id] = f; });
BGS.forEach((b) => { BG_BY_ID[b.id] = b; });

/* Alle Belohnungen nach Level */
const LEVEL_ITEMS = [...SHOP_AVATARS.filter((a) => a.lvl).map((a) => ({ ...a, tab: "avatar", key: "avatar:" + a.id })),
  ...SHOP_FRAMES.filter((f) => f.lvl).map((f) => ({ ...f, tab: "frame", key: "frame:" + f.id })),
  ...BGS.filter((b) => b.lvl).map((b) => ({ ...b, tab: "bg", key: "bg:" + b.id }))].sort((a, b) => a.lvl - b.lvl);
const LV_KIND = { avatar: "Profilbild", frame: "Rahmen", bg: "Hintergrund" };
function lvEl(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
/* Vorschau einer Belohnung (Bild, Rahmen oder Hintergrund) */
function lvPreview(it, size) {
  if (it.tab === "bg") { const p = lvEl("span", "lvBg"); applyBg(p, it.id, "bgSet"); return p; }
  return avatar(account ? account.username : "?", size, it.tab === "avatar" ? avJoin("px:" + it.id, "") : avJoin(account ? avParts(account.avatar).base : "", it.id));
}
/* Kasten im Profil: Level, XP-Balken, nächste Belohnung, alle Belohnungen */
function renderLevelBox(box) {
  if (!account) return;
  const xp = account.xp || 0, L = levelOf(xp), a = xpFor(L), b = xpFor(L + 1), de = (n) => Number(n).toLocaleString("de-DE");
  const top = lvEl("div", "lvTop"), badge = lvEl("span", "lvBadge" + (L >= 100 ? " t3" : L >= 50 ? " t2" : ""), L), mid = lvEl("div", "lvMid");
  const bar = lvEl("div", "lvBar"), fill = lvEl("i"); fill.style.width = Math.max(3, 100 * (xp - a) / (b - a)) + "%"; bar.append(fill);
  const line = lvEl("div", "lvLine"); line.append(lvEl("b", "", "Level " + L), lvEl("small", "", `${de(Math.round(xp - a))} / ${de(Math.round(b - a))} XP`));
  mid.append(line, bar); top.append(badge, mid);
  const next = LEVEL_ITEMS.filter((i) => i.lvl > L), nl = next.length ? next[0].lvl : 0, els = [top];
  if (nl) els.push(lvEl("p", "lvNext", `Nächste Belohnung auf Level ${nl}: ${next.filter((i) => i.lvl === nl).map((i) => i.name).join(" + ")}`));
  else els.push(lvEl("p", "lvNext", "Alle Belohnungen freigeschaltet. Ab jetzt gibt es weiter Münzen für jedes Level."));
  const track = lvEl("div", "lvTrack");
  [...new Set(LEVEL_ITEMS.map((i) => i.lvl))].forEach((lv) => {
    const its = LEVEL_ITEMS.filter((i) => i.lvl === lv), c = lvEl("div", "lvStep" + (lv <= L ? " done" : "") + (lv === nl ? " next" : "") + (lv % 50 === 0 ? " epic" : "")), row = lvEl("div", "lvPrev");
    its.forEach((i) => row.append(lvPreview(i, "md")));
    c.append(lvEl("b", "", "Level " + lv), row, lvEl("span", "lvName", its.length > 1 ? its.length + "er-Set: " + its[0].name : its[0].name), lvEl("small", "", lv <= L ? "Freigeschaltet" : its.length > 1 ? its.map((i) => LV_KIND[i.tab]).join(" + ") : LV_KIND[its[0].tab]));
    track.append(c);
  });
  els.push(track, lvEl("p", "lvHint", "XP gibt es in Who Liked, Falsche Frage und Duell. Jedes neue Level bringt außerdem Münzen."));
  box.className = "lvBox"; const sl = box.querySelector(".lvTrack"), old = sl ? sl.scrollLeft : null; box.replaceChildren(...els);
  const n = track.querySelector(".next"); track.scrollLeft = old ? old : n ? Math.max(0, n.offsetLeft - track.offsetLeft - 60) : 0;
}
/* Level-Aufstieg feiern: r = Antwort der Datenbank { from, level, items, bonus, … } */
function showLevelUp(dlg, r, equip) {
  if (!r || r.level <= r.from) return;
  const items = (r.items || []).map((k) => LEVEL_ITEMS.find((i) => i.key === k)).filter(Boolean), epic = items.some((i) => i.lvl % 50 === 0);
  const box = lvEl("div", "luBox" + (epic ? " epic" : "")), els = [lvEl("div", "luRays"), lvEl("p", "luKick", "Level aufgestiegen!"), lvEl("div", "luNum", r.level)];
  if (r.bonus) { const p = lvEl("p", "luCoins", "+"); p.append(coinAmount(r.bonus)); els.push(p); }
  if (items.length) {
    els.push(lvEl("p", "luNew", epic ? "Mythische Belohnung!" : "Neu freigeschaltet"));
    const row = lvEl("div", "luItems");
    items.forEach((i) => { const c = lvEl("div", "luItem"); c.append(lvPreview(i, "lg"), lvEl("b", "", i.name), lvEl("small", "", LV_KIND[i.tab] + " · " + RAR[i.rar][0])); row.append(c); });
    els.push(row);
    const e = lvEl("button", "wide big", "Sofort anlegen"); e.type = "button";
    e.onclick = async () => { e.disabled = true; try { await equip(items); dlg.close(); } catch (x) { e.disabled = false; e.textContent = "Hat nicht geklappt – nochmal"; } };
    els.push(e);
  }
  const ok = lvEl("button", items.length ? "ghost wide" : "wide big", items.length ? "Später" : "Weiter"); ok.type = "button"; ok.onclick = () => dlg.close(); els.push(ok);
  box.append(...els); dlg.replaceChildren(box);
  if (!dlg.open) dlg.showModal();
}
/* Belohnungen eines Aufstiegs anlegen */
async function equipLevelItems(items) {
  const p = avParts(account.avatar);
  if (p.base.startsWith("data:image/")) savePhoto(p.base);
  items.forEach((i) => { if (i.tab === "avatar") p.base = "px:" + i.id; else if (i.tab === "frame") p.fr = i.id; else p.bg = i.id; });
  await saveAvatar(avJoin(p.base, p.fr, p.bg));
}
