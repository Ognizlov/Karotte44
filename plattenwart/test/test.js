// Prüft die Engine an Tracks mit exakt bekannten Werten. Aufruf: node test/test.js
const E = require('../src/engine.js')(), D = require('../src/demo.js')(); let bad = 0;
const ok = (c, m) => { if (!c) { bad++; console.log('  FEHLER', m); } };
D.TRACKS.forEach((T, i) => {
  const d = D.render(i), t0 = Date.now(), r = E.analyze(d.x, d.sr), bar = 240 / T.bpm, want = E.camelot(T.root, T.minor);
  let g = (r.grid - T.lead) % bar; if (g > bar / 2) g -= bar; if (g < -bar / 2) g += bar;
  console.log(T.title, T.bpm + '→' + r.bpm, want + '→' + r.camelot, 'Raster ' + Math.round(g * 1000) + ' ms', 'E' + r.energy, r.mood, (Date.now() - t0) + ' ms', r.cues.map(c => c.name + '@' + c.t).join(' '));
  ok(Math.abs(r.bpm - T.bpm) < 0.02, 'BPM'); ok(r.camelot === want, 'Tonart'); ok(Math.abs(g) < 0.012, 'Beatgrid'); ok(r.steady, 'Tempo sollte stabil sein');
  for (const [k, n] of [['b', 'break'], ['d', 'drop'], ['o', 'outro']]) for (const m of d.marks[k]) ok(r.cues.some(c => (c.kind === n || (k === 'd' && c.kind === 'bass')) && Math.abs(c.t - m) < 0.03), n + ' bei ' + m.toFixed(2));
  ok(r.cues.length <= 8 && r.cues.every((c, j) => c.t >= 0 && c.t < r.dur && (!j || c.t > r.cues[j - 1].t)), 'Cue-Reihenfolge');
});
ok(E.camelot(9, true) === '8A' && E.camelot(0, false) === '8B' && E.camelot(4, true) === '9A' && E.camelot(8, true) === '1A', 'Camelot-Tabelle');
for (const x of [new Float32Array(22050), new Float32Array(22050 * 20)]) { let e; try { E.analyze(x, 22050); } catch (q) { e = q; } ok(e, 'kurz/still muss Fehler melden'); }
const noise = Float32Array.from({ length: 22050 * 30 }, () => Math.random() - 0.5), rn = E.analyze(noise, 22050); ok(!rn.steady, 'Rauschen hat kein stabiles Tempo'); ok(Object.values(rn).every(v => typeof v !== 'number' || isFinite(v)), 'keine NaN');
console.log(bad ? bad + ' Fehler' : 'Alles in Ordnung'); process.exit(bad ? 1 : 0);
