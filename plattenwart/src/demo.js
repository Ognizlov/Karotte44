/* Erzeugt kurze Beispieltracks mit exakt bekannten Werten (BPM, Tonart, Drops).
   Dient als Startinhalt der Seite und als Prüfstein in test/test.js. */
function plattenwartDemo() {
  const SR = 22050;
  // form: [Teil, Takte]; i = Intro, g = Groove, b = Break, d = Drop, o = Outro
  const TRACKS = [
    { title: 'Kellerlicht', bpm: 124, root: 9, minor: true, style: 'deep', lead: 0.05, form: [['i', 8], ['g', 16], ['b', 8], ['d', 16], ['o', 8]] },
    { title: 'Letzte Bahn', bpm: 132, root: 5, minor: true, style: 'hart', lead: 0.12, form: [['i', 8], ['g', 16], ['b', 16], ['d', 16], ['o', 8]] },
    { title: 'Dachterrasse', bpm: 120, root: 0, minor: false, style: 'warm', lead: 0.2, form: [['i', 8], ['g', 16], ['b', 8], ['d', 16], ['o', 8]] },
    { title: 'Glashaus', bpm: 126, root: 4, minor: true, style: 'deep', lead: 0.08, form: [['i', 8], ['g', 8], ['b', 8], ['d', 16], ['b', 8], ['d', 16], ['o', 8]] },
    { title: 'Sonnenbank', bpm: 128, root: 7, minor: false, style: 'hart', lead: 0.03, form: [['i', 8], ['g', 16], ['b', 8], ['d', 24], ['o', 8]] },
    { title: 'Nebelbank', bpm: 174, root: 2, minor: true, style: 'dnb', lead: 0.1, form: [['i', 16], ['d', 32], ['b', 16], ['d', 32], ['o', 16]] }
  ];
  function render(i) {
    const T = TRACKS[i], beat = 60 / T.bpm, bar = 4 * beat, bars = T.form.reduce((a, f) => a + f[1], 0), len = Math.ceil((T.lead + bars * bar + 1) * SR), x = new Float32Array(len);
    let seed = 7 + i; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 1073741823.5 - 1; };
    const shot = (sec, f) => Float32Array.from({ length: Math.floor(sec * SR) }, (_, n) => f(n / SR));
    const kick = shot(0.32, t => Math.sin(2 * Math.PI * (48 * t + 9 * (1 - Math.exp(-t * 32)))) * Math.exp(-t * 9) * Math.min(1, t * 900));
    let p = 0; const hp = d => shot(d * 4, t => { const r = rnd(), v = r - p; p = r; return v * Math.exp(-t / d); });
    const hat = hp(0.025), open = hp(0.07), clap = hp(0.05), hard = T.style === 'hart', dnb = T.style === 'dnb';
    const mix = (s, at, g) => { const o = Math.round(at * SR); for (let n = 0; n < s.length && o + n < len; n++) x[o + n] += s[n] * g; };
    const tone = (midi, at, dur, g, harm, a, r) => {
      const f = 440 * 2 ** ((midi - 69) / 12), o = Math.round(at * SR), N = Math.floor((dur + r) * SR);
      for (let h = 1; h <= harm; h++) { if (f * h > SR * 0.45) break; const w = 2 * Math.PI * f * h / SR, q = g / h ** (hard ? 1.1 : 1.7); for (let n = 0; n < N && o + n < len; n++) { const t = n / SR; x[o + n] += Math.sin(w * n + h) * q * Math.min(1, t / a) * (t > dur ? Math.max(0, 1 - (t - dur) / r) : 1); } }
    };
    const triad = (st, min) => [st, st + (min ? 3 : 4), st + 7], P = T.minor ? [[0, true], [8, false], [5, true], [0, true]] : [[0, false], [9, true], [5, false], [7, false]];
    const marks = {}; let b0 = 0;
    for (const [k, n] of T.form) {
      (marks[k] = marks[k] || []).push(T.lead + b0 * bar);
      for (let b = 0; b < n; b++) {
        const at = T.lead + (b0 + b) * bar, full = k === 'g' || k === 'd', [st, mn] = P[Math.floor((b0 + b) / 2) % 4];
        for (let q = 0; q < 4; q++) {
          if (k !== 'b') { if (!dnb) mix(kick, at + q * beat, k === 'i' || k === 'o' ? 0.55 : 0.75); mix(open, at + (q + 0.5) * beat, k === 'd' ? 0.16 : 0.09); if (full && q % 2) mix(clap, at + q * beat, 0.22); }
          for (let e = 0; e < 4; e++) if (full || (k === 'b' && b >= n / 2 && e % 2 === 0)) mix(hat, at + (q + e / 4) * beat, dnb ? 0.3 : hard ? 0.28 : 0.05);
        }
        if (dnb && k !== 'b') { mix(kick, at, 0.75); mix(kick, at + 2.5 * beat, 0.7); mix(clap, at + beat, 0.4); mix(clap, at + 3 * beat, 0.4); }
        if (full) for (const e of hard ? [0.5, 1.5, 2.5, 3.5, 3.75] : [0.5, 1.25, 2.5, 3.25]) tone(33 + ((T.root + st + 3) % 12), at + e * beat, beat * 0.3, 0.3, 4, 0.004, 0.03);
        if (k !== 'i' && k !== 'o') for (const m of triad(T.root + st, mn)) tone(60 + (m % 12), at, bar * 0.92, k === 'b' ? 0.09 : 0.05, hard ? 8 : 4, 0.03, 0.1);
        if (k === 'd') { const c = triad(T.root + st, mn); for (let e = 0; e < 8; e++) tone(72 + (c[(e * 2 + b) % 3] % 12), at + e * beat / 2, beat * 0.25, hard ? 0.09 : 0.06, 5, 0.004, 0.05); }
      }
      b0 += n;
    }
    let pk = 0; for (const v of x) pk = Math.max(pk, Math.abs(v)); const g = (hard ? 3.2 : dnb ? 2.4 : 1.25) / pk; for (let n = 0; n < len; n++) x[n] = Math.tanh(x[n] * g) * 0.92;
    return { x, sr: SR, marks, spec: T };
  }
  return { TRACKS, render };
}
if (typeof module !== 'undefined') module.exports = plattenwartDemo;
