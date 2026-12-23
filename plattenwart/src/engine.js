/* Plattenwart – Analyse-Engine.
   Reine Funktion ohne DOM: läuft im Web Worker (Browser) und in Node (Tests).
   Eingabe: Mono-Audio (Float32Array) + Samplerate. Ausgabe: BPM, Beatgrid, Tonart,
   Energie, Stimmung, Abschnitte, Hot Cues und eine kleine Wellenform. */
function plattenwartEngine() {
  const NOTES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'];
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const mean = a => { let s = 0; for (const v of a) s += v; return a.length ? s / a.length : 0; };
  const pct = (a, p) => { const s = Float64Array.from(a).sort(); return s.length ? s[Math.round((s.length - 1) * p)] : 0; };

  // ---------- FFT (Radix 2, vorberechnete Tabellen) ----------
  function makeFFT(n) {
    const bits = Math.log2(n), rev = new Uint32Array(n), cos = new Float64Array(n / 2), sin = new Float64Array(n / 2);
    for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b); rev[i] = r; }
    for (let i = 0; i < n / 2; i++) { cos[i] = Math.cos(2 * Math.PI * i / n); sin[i] = Math.sin(2 * Math.PI * i / n); }
    return (re, im) => {
      for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
      for (let size = 2; size <= n; size *= 2) {
        const half = size / 2, step = n / size;
        for (let i = 0; i < n; i += size) for (let j = 0, k = 0; j < half; j++, k += step) {
          const a = i + j, b = a + half, wr = cos[k], wi = -sin[k];
          const xr = re[b] * wr - im[b] * wi, xi = re[b] * wi + im[b] * wr;
          re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
        }
      }
    };
  }
  const hann = n => Float64Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos(2 * Math.PI * i / n));

  // ---------- Spektrale Merkmale pro Frame ----------
  const N = 1024;
  function frames(x, sr, hop) {
    const fft = makeFFT(N), win = hann(N), n = Math.max(1, Math.floor((x.length - N) / hop) + 1);
    const re = new Float64Array(N), im = new Float64Array(N);
    const edges = [0, 150, 400, 1000, 2500, 5000, sr / 2].map(f => Math.round(f / sr * N));
    const B = edges.length - 1, bands = Array.from({ length: B }, () => new Float32Array(n));
    const flux = new Float32Array(n), low = new Float32Array(n), cent = new Float32Array(n);
    let prev = new Float64Array(N / 2), cur = new Float64Array(N / 2);
    // Zwei reelle Frames pro komplexer FFT: halbiert die Rechenzeit.
    const step = (t, mag2) => {
      let num = 0, den = 1e-12;
      for (let b = 0; b < B; b++) {
        let e = 0, f = 0;
        for (let k = Math.max(1, edges[b]); k < edges[b + 1]; k++) {
          const p = mag2(k), l = Math.log1p(200 * Math.sqrt(p) / N);
          e += p; cur[k] = l; if (l > prev[k]) f += l - prev[k];
          const m = Math.sqrt(p); num += m * k; den += m;
        }
        bands[b][t] = e / (N * N);
        f /= Math.sqrt(edges[b + 1] - edges[b]);
        flux[t] += f; if (b === 0) low[t] = f;
      }
      cent[t] = num / den * sr / N;
      const tmp = prev; prev = cur; cur = tmp;
    };
    for (let t = 0; t < n; t += 2) {
      const o = t * hop, two = t + 1 < n;
      for (let i = 0; i < N; i++) { re[i] = x[o + i] * win[i] || 0; im[i] = two ? x[o + hop + i] * win[i] : 0; }
      fft(re, im);
      step(t, k => { const a = re[k] + re[N - k], b = im[k] - im[N - k]; return (a * a + b * b) / 4; });
      if (two) step(t + 1, k => { const a = im[k] + im[N - k], b = re[N - k] - re[k]; return (a * a + b * b) / 4; });
    }
    if (n) { flux[0] = 0; low[0] = 0; }
    return { n, bands, flux, low, cent, fps: sr / hop };
  }

  // Lokalen Mittelwert abziehen, damit laute Passagen nicht dominieren.
  function whiten(a, w) {
    const n = a.length, c = new Float64Array(n + 1), o = new Float32Array(n);
    for (let i = 0; i < n; i++) c[i + 1] = c[i] + a[i];
    for (let i = 0; i < n; i++) { const l = Math.max(0, i - w), r = Math.min(n, i + w + 1); o[i] = Math.max(0, a[i] - (c[r] - c[l]) / (r - l)); }
    return o;
  }

  // ---------- Tempo ----------
  function tempo(on, low, fps, dense) {
    const n = on.length, size = 2 ** Math.ceil(Math.log2(2 * n)), fft = makeFFT(size);
    const acf = a => {
      const re = new Float64Array(size), im = new Float64Array(size); re.set(a); fft(re, im);
      for (let i = 0; i < size; i++) { re[i] = re[i] * re[i] + im[i] * im[i]; im[i] = 0; }
      fft(re, im); return re;
    };
    const A = acf(on), L = acf(low), at = (R, lag) => { const i = Math.floor(lag), f = lag - i; return i + 1 < n ? (R[i] * (1 - f) + R[i + 1] * f) / (R[0] || 1) : 0; };
    let best = 0, bpm = 120; 
    for (let b = 68; b <= 190; b += 0.1) {
      const p = 60 * fps / b; let s = 0;
      for (const [m, w] of [[1, 1], [2, 0.8], [4, 0.8], [8, 0.4]]) s += w * (at(A, p * m) + at(L, p * m));
      s -= 0.5 * (at(A, p * 1.5) + at(L, p * 1.5)); // Triolen-Fehler vermeiden
      s *= Math.exp(-0.5 * (Math.log2(b / 125) / 0.55) ** 2);
      if (s > best) { best = s; bpm = b; }
    }
    // Feinschliff: Phasenkohärenz über den ganzen Track (sehr genau bei festem Tempo).
    const coh = (b, a, h) => {
      const w = 2 * Math.PI * h * b / 60 / fps; let c = 0, s = 0, t = 0;
      const cw = Math.cos(w), sw = Math.sin(w); let cr = 1, ci = 0;
      for (let i = 0; i < n; i++) { const v = a[i]; if (v) { c += v * cr; s += v * ci; t += v; } const q = cr * cw - ci * sw; ci = cr * sw + ci * cw; cr = q; }
      return Math.hypot(c, s) / (t || 1);
    };
    const score = b => coh(b, on, 1) + coh(b, on, 2) + coh(b, on, 4) + coh(b, low, 1);
    const T = n / fps, firm = b => Math.max(coh(b, on, 1), coh(b, on, 2), coh(b, low, 1));
    const refine = c => {
      let span = c * 0.012, st = Math.max(0.01, 6 / T);
      for (let r = 0; r < 4; r++) {
        let bs = -1, bb = c; for (let b = c - span; b <= c + span; b += st) { const s = score(b); if (s > bs) { bs = s; bb = b; } }
        c = bb; span = st * 1.5; st /= 5;
      }
      return c;
    };
    let c = refine(bpm);
    if (firm(c) < 0.12) { // kein festes Tempo gefunden: verwandte Werte (punktierte Rhythmen) prüfen
      let bf = 0.18; for (const q of [1.5, 2 / 3, 4 / 3, 3 / 4]) { const b = bpm * q; if (b < 70 || b > 185) continue; const d = refine(b), f = firm(d); if (f > bf) { bf = f; c = d; } }
    }
    const near = Math.round(c), tol = Math.min(0.06, 2.5 / T + 0.01);
    if (Math.abs(c - near) < tol) c = near; else if (Math.abs(c * 2 - Math.round(c * 2)) < tol) c = Math.round(c * 2) / 2;
    if (c > 84 && c < 92 && dense > 3) c *= 2; // Drum and Bass: 87 -> 174
    return { bpm: Math.round(c * 100) / 100, stability: firm(c), acf: at(A, 60 * fps / c) };
  }

  // ---------- Beat-Phase: Basslauf-Hüllkurve mit ~3 ms Auflösung falten ----------
  function phase(x, sr, bpm) {
    const hop = 64, n = Math.floor(x.length / hop), env = new Float32Array(n), full = new Float32Array(n);
    const a = Math.exp(-2 * Math.PI * 130 / sr); let y1 = 0, y2 = 0;
    for (let i = 0; i < n; i++) {
      let e = 0, f = 0;
      for (let j = 0; j < hop; j++) { const v = x[i * hop + j]; y1 = v + a * (y1 - v); y2 = y1 + a * (y2 - y1); e += y2 * y2; f += v * v; }
      env[i] = Math.sqrt(e / hop); full[i] = Math.sqrt(f / hop);
    }
    const P = 60 / bpm, bins = 192, h = new Float64Array(bins);
    for (const [src, g] of [[env, 1], [full, bpm > 150 ? 2 : 0.35]]) { // schnelle Breakbeats: Snare zählt mehr als Kick
      const tmp = new Float64Array(bins); let tot = 0;
      for (let i = 3; i < n; i++) {
        const d = src[i] - src[i - 3]; if (d <= 0) continue;
        const ph = (((i - 1) * hop / sr) / P) % 1; tmp[Math.floor(ph * bins)] += d; tot += d;
      }
      for (let i = 0; i < bins; i++) h[i] += g * tmp[i] / (tot || 1);
    }
    let bi = 0, bv = -1; const sm = k => { let s = 0; for (let d = -4; d <= 4; d++) s += h[(k + d + bins) % bins] * (5 - Math.abs(d)); return s; };
    const S = Array.from({ length: bins }, (_, k) => sm(k));
    S.forEach((v, k) => { if (v > bv) { bv = v; bi = k; } });
    // Beginn des Anschlags statt dessen Mitte
    let k = bi; while (bi - k < 10 && h[(k - 1 + bins) % bins] > 0.35 * h[bi]) k--;
    return { offset: ((k + 1.5 + bins) % bins) / bins * P, env, full, hop };
  }

  // ---------- Tonart ----------
  const PROF = { // "bgate"-Profile für elektronische Musik (Faraldo u. a., aus Essentia)
    maj: [1, 0, 0.42, 0, 0.53, 0.37, 0, 0.77, 0, 0.38, 0.21, 0.30],
    min: [1, 0, 0.36, 0.39, 0, 0.38, 0, 0.74, 0.27, 0, 0.42, 0.23]
  };
  function key(x, sr) {
    const M = 8192, fft = makeFFT(M), win = hann(M), re = new Float64Array(M), im = new Float64Array(M);
    const step = Math.max(M / 2, Math.floor(x.length / 1400)), lo = Math.ceil(28 / sr * M), hi = Math.floor(4500 / sr * M);
    const peaks = [], mags = new Float64Array(M / 2);
    for (let o = 0, t = 0; o + M <= x.length; o += step, t++) {
      for (let i = 0; i < M; i++) { re[i] = x[o + i] * win[i]; im[i] = 0; }
      fft(re, im); let mx = 0;
      for (let k = lo - 1; k <= hi + 1; k++) { mags[k] = Math.hypot(re[k], im[k]); if (mags[k] > mx) mx = mags[k]; }
      if (mx < 1) continue;
      for (let k = lo; k <= hi; k++) {
        const m = mags[k]; if (m < mx * 0.01 || m <= mags[k - 1] || m < mags[k + 1]) continue;
        const a = Math.log(mags[k - 1] + 1e-9), b = Math.log(m), c = Math.log(mags[k + 1] + 1e-9);
        const f = (k + 0.5 * (a - c) / (a - 2 * b + c)) * sr / M;
        peaks.push(69 + 12 * Math.log2(f / 440), m / mx, t);
      }
    }
    // Stimmung (Abweichung von 440 Hz)
    let s = 0, c = 0; for (let i = 0; i < peaks.length; i += 3) if (peaks[i] > 45) { const w = Math.sqrt(peaks[i + 1]), q = 2 * Math.PI * peaks[i]; s += w * Math.sin(q); c += w * Math.cos(q); }
    const tune = Math.atan2(s, c) / (2 * Math.PI);
    const chroma = new Float64Array(12);
    let fr = new Float64Array(12), ft = -1;
    const flush = () => { let m = 0; for (const v of fr) m += v; if (m) for (let i = 0; i < 12; i++) chroma[i] += fr[i] / m; fr.fill(0); };
    for (let i = 0; i < peaks.length; i += 3) {
      if (peaks[i + 2] !== ft) { flush(); ft = peaks[i + 2]; }
      const p = peaks[i] - tune, r = Math.round(p), w = peaks[i + 1] * Math.max(0, 1 - 2 * Math.abs(p - r)), pc = ((r % 12) + 12) % 12;
      fr[pc] += w;
    }
    flush();
    const norm = v => { const m = mean(v), d = Math.sqrt(mean(Array.from(v, q => (q - m) ** 2))) || 1; return Array.from(v, q => (q - m) / d); };
    const C = norm(chroma), res = [];
    for (const mode of ['maj', 'min']) {
      const p = norm(PROF[mode]);
      for (let r = 0; r < 12; r++) { let q = 0; for (let i = 0; i < 12; i++) q += C[(i + r) % 12] * p[i]; res.push({ root: r, minor: mode === 'min', s: q / 12 + (mode === 'min' ? 0.15 : 0) }); }
    }
    res.sort((a, b) => b.s - a.s);
    return { root: res[0].root, minor: res[0].minor, conf: clamp((res[0].s - res[1].s) / 0.6, 0, 1), tune: Math.round(tune * 100), major: Math.max(...res.filter(r => !r.minor).map(r => r.s)) - Math.max(...res.filter(r => r.minor).map(r => r.s)) };
  }
  const camelot = (root, minor) => minor ? ((root * 7 + 4) % 12 + 1) + 'A' : ((root * 7 + 7) % 12 + 1) + 'B';
  const keyName = (root, minor) => NOTES[root] + (minor ? 'm' : '');

  // ---------- Takte, Abschnitte, Cues ----------
  function structure(F, sr, hop, bpm, off, dur) {
    const P = 60 / bpm, B = F.bands.length, D = B + 1;
    // Stille am Ende zählt nicht als Outro
    let last = F.n - 1; const sum = t => { let s = 0; for (const b of F.bands) s += b[t]; return s; }, ref = pct(Float32Array.from({ length: Math.ceil(F.n / 8) }, (_, i) => sum(i * 8)), 0.5) * 0.003;
    while (last > F.n * 0.5 && sum(last) < ref) last--;
    const nb = Math.max(1, Math.round((last / F.fps - off) / P));
    const beat = Array.from({ length: nb }, () => new Float64Array(D));
    for (let i = 0; i < nb; i++) {
      const a = clamp(Math.round((off + i * P) * F.fps), 0, F.n - 1), b = clamp(Math.round((off + (i + 1) * P) * F.fps), a + 1, F.n);
      for (let j = 0; j < B; j++) { let s = 0; for (let t = a; t < b; t++) s += F.bands[j][t]; beat[i][j] = Math.log10(s / (b - a) + 1e-9); }
      let s = 0; for (let t = a; t < b; t++) s += F.low[t]; beat[i][B] = s / (b - a);
    }
    for (let j = 0; j < D; j++) { const v = beat.map(r => r[j]), m = pct(v, 0.05), M = pct(v, 0.95); for (const r of beat) r[j] = clamp((r[j] - m) / (M - m + (j < B ? 0.3 : 1e-3)), -0.3, 1.3); }
    const avg = (a, b) => { a = Math.max(0, a); b = Math.min(nb, b); const o = new Float64Array(D); for (let i = a; i < b; i++) for (let j = 0; j < D; j++) o[j] += beat[i][j] / (b - a); return o; };
    const jump = (i, w) => { if (i < 1 || i >= nb) return 0; const p = avg(i - w, i), q = avg(i, i + w); let s = 0; for (let j = 0; j < D; j++) s += (p[j] - q[j]) ** 2 * (j === 0 || j === B ? 2 : 1); return Math.sqrt(s); };
    // Eins finden: Wechsel im Arrangement liegen auf Takt- und Phrasengrenzen.
    const nov = Array.from({ length: nb }, (_, i) => (i > 4 && i < nb - 4 ? jump(i, 4) : 0));
    const local = nov.map((v, i) => (v > 0.35 && v >= Math.max(...nov.slice(Math.max(0, i - 3), i + 4)) ? v * v : 0));
    const vote = m => { const v = new Float64Array(m); local.forEach((q, i) => { v[i % m] += q; }); return v; };
    const v4 = vote(4), d4 = v4.indexOf(Math.max(...v4)), v32 = vote(32); let d32 = d4;
    for (let k = d4; k < 32; k += 4) if (v32[k] > v32[d32]) d32 = k;
    // In 4-Takt-Blöcken (16 Beats) segmentieren, ausgerichtet an der Phrase.
    const start0 = d32 % 16, blocks = [];
    for (let i = start0 ? start0 - 16 : 0; i < nb; i += 16) { const a = Math.max(0, i), b = Math.min(nb, i + 16); if (b - a >= 8 || !blocks.length) { const m = avg(a, b); blocks.push({ a, b, bass: (m[0] + m[B]) / 2, high: (m[3] + m[4] + m[5]) / 3, all: mean(m) }); } }
    const hi = pct(blocks.map(b => b.bass), 0.8), lo = pct(blocks.map(b => b.bass), 0.05), thr = hi - Math.max(0.22, (hi - lo) * 0.45);
    blocks.forEach(b => { b.on = b.bass > thr; });
    const seg = []; for (const b of blocks) { const l = seg[seg.length - 1]; if (l && l.on === b.on) { l.b = b.b; l.e.push(b.all); } else seg.push({ a: b.a, b: b.b, on: b.on, e: [b.all] }); }
    // Einsatzpunkt innerhalb des Blocks taktgenau verfeinern
    for (let i = 1; i < seg.length; i++) { let bj = seg[i].a, bv = jump(bj, 8) * 1.15; for (const d of [-12, -8, -4, 4, 8, 12]) { const v = jump(seg[i].a + d, 8); if (v > bv) { bv = v; bj = seg[i].a + d; } } seg[i].a = bj; seg[i - 1].b = bj; }
    const T = i => off + i * P, sections = [], firstOn = seg.findIndex(s => s.on); let lastOn = -1; seg.forEach((s, i) => { if (s.on) lastOn = i; });
    seg.forEach((s, i) => {
      let k; if (!s.on) k = i < firstOn || firstOn < 0 ? 'Intro' : i > lastOn ? 'Outro' : 'Break'; else k = i > 0 && seg.slice(0, i).some((q, j) => !q.on && j > firstOn) ? 'Drop' : 'Groove';
      sections.push({ kind: k, start: Math.max(0, T(s.a)), end: Math.min(dur, T(s.b)), level: mean(s.e) });
    });
    if (sections.length) { sections[0].start = 0; sections[sections.length - 1].end = dur; }
    // Schlagzeug-Intro / -Outro bei durchlaufendem Beat
    const cues = [], add = (name, i, kind) => { const t = Math.max(0, T(i)); if (t < dur - 1 && !cues.some(c => Math.abs(c.t - t) < P * 7)) cues.push({ name, t: Math.round(t * 1000) / 1000, kind }); };
    let first = d4; while (first >= 4) first -= 4;
    const loud = beat.findIndex(r => r[0] > 0.25 || r[2] > 0.25); while (first + 4 <= loud) first += 4;
    add('Start', first, 'start');
    if (firstOn > 0) add('Bass rein', seg[firstOn].a, 'bass');
    if (firstOn === 0) { // größter Zuwachs in den ersten 40 %
      let bj = -1, bv = 0.45; for (let i = d32 % 16 + 16; i < Math.min(nb * 0.4, seg[1] ? seg[1].a : nb); i += 16) { const p = mean(avg(i - 16, i)), q = mean(avg(i, i + 16)), v = q - p + 0.35; if (v > bv) { bv = v; bj = i; } }
      if (bj > 0) add('Aufbau', bj, 'bass');
    }
    let br = 0, dr = 0;
    seg.forEach((s, i) => { if (i <= firstOn || firstOn < 0) return; if (!s.on && i < lastOn) add('Break' + (++br > 1 ? ' ' + br : ''), s.a, 'break'); else if (s.on) add('Drop' + (++dr > 1 ? ' ' + dr : ''), s.a, 'drop'); });
    let out = -1; if (lastOn >= 0 && lastOn < seg.length - 1 && nb - seg[lastOn + 1].a >= 16) out = seg[lastOn + 1].a;
    else { let bv = 0.05; const from = Math.max(nb * 0.7, seg.length ? seg[seg.length - 1].a + 16 : 0); for (let i = d32 % 16 + 16 * Math.ceil(from / 16); i <= nb - 16; i += 16) { const v = mean(avg(i - 16, i)) - mean(avg(i, i + 16)); if (v > bv) { bv = v; out = i; } } if (out < 0 && nb > 192) out = nb - 64 - ((nb - 64 - d32 + 64) % 16); }
    if (out > 0) add('Outro', out, 'outro');
    cues.sort((a, b) => a.t - b.t);
    // höchstens 8 Hot Cues: Start, Bass, erster Break/Drop und Outro haben Vorrang
    while (cues.length > 8) { let k = -1; for (let i = cues.length - 1; i > 0; i--) if (/\d$/.test(cues[i].name)) { k = i; break; } cues.splice(k < 0 ? cues.length - 2 : k, 1); }
    // Abschnittsleiste an Intro und Outro der Cues angleichen
    const cut = (kind, t, tail) => { const i = sections.findIndex(s => t > s.start + 4 && t < s.end - 4); if (i < 0 || sections[i].kind === kind || (tail ? i < sections.length - 1 : i > 0)) return; const s = sections[i]; if (tail) { sections.push({ ...s, kind, start: t }); s.end = t; } else { sections.unshift({ ...s, kind, end: t }); s.start = t; } };
    const b1 = cues.find(c => c.kind === 'bass'), o1 = cues.find(c => c.kind === 'outro'); if (b1) cut('Intro', b1.t, false); if (o1) cut('Outro', o1.t, true);
    return { sections, cues, downbeat: Math.round((T(d4) % (4 * P)) * 10000) / 10000, breaks: 1 - blocks.filter(b => b.on).length / (blocks.length || 1) };
  }

  // ---------- Energie und Stimmung (Heuristik) ----------
  function character(F, x, sr, bpm, k, st) {
    const n = F.n, tot = new Float32Array(n), low = F.bands[0];
    for (const b of F.bands) for (let t = 0; t < n; t++) tot[t] += b[t];
    const thr = pct(tot, 0.5), idx = []; for (let t = 0; t < n; t++) if (tot[t] >= thr) idx.push(t);
    let e = 0, l = 0, h = 0, fl = 0, ce = 0; for (const t of idx) { e += tot[t]; l += low[t]; h += F.bands[4][t] + F.bands[5][t]; fl += F.flux[t]; ce += F.cent[t]; }
    const m = idx.length || 1, loud = 10 * Math.log10(e / m + 1e-9), bass = l / (e || 1), bright = ce / m, dens = fl / m;
    const perc = pct(F.flux, 0.9) / (mean(F.flux) + 1e-6);
    return { loud, bass, bright, dens, perc, air: h / (e || 1), breaks: st.breaks };
  }
  // Rohmerkmale -> 0..1; Skalen an 200+ elektronischen Tracks eingestellt.
  const SCALE = { loud: [-20, -10.5], bright: [1000, 3400], dens: [1.4, 5], bpm: [95, 150] };
  function judge(f, bpm, k) {
    const u = (v, [a, b]) => clamp((v - a) / (b - a), 0, 1);
    const raw = 0.34 * u(f.loud, SCALE.loud) + 0.28 * u(f.dens, SCALE.dens) + 0.2 * u(f.bright, SCALE.bright) + 0.18 * u(bpm, SCALE.bpm);
    const energy = clamp(Math.round(1 + 9 * raw), 1, 10), bright = u(f.bright, SCALE.bright), val = (k.minor ? 0.32 : 0.68) + (bright - 0.5) * 0.35 + clamp(k.major, -0.3, 0.3) * 0.5;
    let mood;
    if (raw > 0.6) mood = val > 0.5 ? 'Euphorisch' : bright > 0.62 ? 'Aggressiv' : 'Treibend';
    else if (raw > 0.42) mood = val > 0.5 ? 'Fröhlich' : f.bass > 0.8 ? 'Groovig' : val < 0.25 ? 'Düster' : 'Hypnotisch';
    else mood = val > 0.5 ? 'Warm' : f.bass > 0.75 ? 'Deep' : 'Melancholisch';
    return { raw: Math.round(raw * 1000) / 1000, energy, mood, valence: Math.round(clamp(val, 0, 1) * 100) / 100 };
  }

  // ---------- Wellenform: 3 Bänder, je 0..255 ----------
  function waveform(F, W) {
    const g = [[0], [1, 2, 3], [4, 5]], out = new Uint8Array(W * 3), raw = g.map(() => new Float32Array(W));
    for (let i = 0; i < W; i++) { const a = Math.floor(i * F.n / W), b = Math.max(a + 1, Math.floor((i + 1) * F.n / W)); g.forEach((q, j) => { let m = 0; for (let t = a; t < b && t < F.n; t++) { let s = 0; for (const k of q) s += F.bands[k][t]; m += Math.sqrt(s); } raw[j][i] = m / (b - a); }); }
    raw.forEach((r, j) => { const mx = pct(r, 0.99) || 1; for (let i = 0; i < W; i++) out[i * 3 + j] = clamp(Math.round(r[i] / mx * 255), 0, 255); });
    return out;
  }

  function analyze(x, sr) {
    const dur = x.length / sr;
    if (dur < 10) throw new Error('Track ist kürzer als 10 Sekunden');
    let pk = 0; for (let i = 0; i < x.length; i++) { const v = Math.abs(x[i]); if (v > pk) pk = v; }
    if (pk < 1e-4) throw new Error('Datei enthält nur Stille');
    const hop = 256, F = frames(x, sr, hop), w = Math.round(F.fps * 0.4);
    const on = whiten(F.flux, w), low = whiten(F.low, w), t = tempo(on, low, F.fps, mean(F.flux));
    const ph = phase(x, sr, t.bpm), k = key(x, sr), st = structure(F, sr, hop, t.bpm, ph.offset, dur);
    const f = character(F, x, sr, t.bpm, k, st), j = judge(f, t.bpm, k);
    return {
      dur: Math.round(dur * 100) / 100, bpm: t.bpm, steady: t.stability > 0.12, stability: Math.round(t.stability * 1000) / 1000,
      grid: st.downbeat, camelot: camelot(k.root, k.minor), key: keyName(k.root, k.minor), keyConf: Math.round(k.conf * 100) / 100, tune: k.tune,
      raw: j.raw, energy: j.energy, mood: j.mood, valence: j.valence, sections: st.sections, cues: st.cues, wave: waveform(F, 900), feat: f
    };
  }
  return { analyze, camelot, keyName, NOTES };
}
if (typeof module !== 'undefined') module.exports = plattenwartEngine;
