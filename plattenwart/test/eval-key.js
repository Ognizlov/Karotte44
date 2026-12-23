// Misst Tonart (MIREX-Score), Laufzeit und Verteilung an einem Ordner mit <name>.f32 (22050 Hz mono) + <name>.json
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const fs = require('fs'), path = require('path');
if (!isMainThread) {
  const E = require('../src/engine.js')();
  for (const f of workerData.files) {
    const b = fs.readFileSync(f), x = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), t = Date.now();
    try { const r = E.analyze(x, 22050); delete r.wave; parentPort.postMessage({ f: path.basename(f, '.f32'), ms: Date.now() - t, r }); } catch (e) { parentPort.postMessage({ f, err: e.stack }); }
  }
} else {
  const dir = process.argv[2], max = +process.argv[3] || 1e9, files = fs.readdirSync(dir).filter(f => f.endsWith('.f32')).slice(0, max).map(f => path.join(dir, f)), W = 4, res = [];
  let left = W;
  for (let i = 0; i < W; i++) new Worker(__filename, { workerData: { files: files.filter((_, j) => j % W === i) } }).on('message', m => res.push(m)).on('exit', () => { if (!--left) report(); });
  const N = { C: 0, 'C#': 1, Db: 1, D: 2, 'D#': 3, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
  function report() {
    const c = { exakt: 0, quinte: 0, parallel: 0, variante: 0, falsch: 0 }, mood = {}, en = {}; let n = 0, ms = 0, sc = 0; const hits = { hi: [0, 0], lo: [0, 0] };
    for (const m of res) {
      if (m.err) { console.log(m.err); continue; } ms += m.ms; mood[m.r.mood] = (mood[m.r.mood] || 0) + 1; en[m.r.energy] = (en[m.r.energy] || 0) + 1;
      const k = /^([A-G][#b]?) (major|minor)$/.exec((JSON.parse(fs.readFileSync(path.join(dir, m.f + '.json'))).metadata.targets.key || '').trim()); if (!k) continue; n++;
      const gr = N[k[1]], gm = k[2] === 'minor', em = m.r.key.endsWith('m'), er = N[m.r.key.replace('m', '')], d = (er - gr + 12) % 12;
      const w = d === 0 && em === gm ? 'exakt' : em === gm && (d === 7 || d === 5) ? 'quinte' : em !== gm && d === (gm ? 3 : 9) ? 'parallel' : d === 0 ? 'variante' : 'falsch';
      c[w]++; sc += { exakt: 1, quinte: .5, parallel: .3, variante: .2, falsch: 0 }[w]; const h = hits[m.r.keyConf > .4 ? 'hi' : 'lo']; h[1]++; if (w === 'exakt') h[0]++;
    }
    console.log('Tracks', res.length, 'mit Tonart', n, c, 'MIREX', (sc / n).toFixed(3), 'exakt', (c.exakt / n * 100).toFixed(1) + '%', 'ms/Track', Math.round(ms / res.length));
    console.log('Trefferquote sicher/unsicher', hits, '\nStimmung', mood, '\nEnergie', en);
    fs.writeFileSync(path.join(dir, 'result.json'), JSON.stringify(res));
  }
}
