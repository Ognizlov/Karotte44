// Geräusche komplett selbst erzeugt (WebAudio), keine Dateien
let C = null, aus = null, rausch = null, an = true; try { an = localStorage.mx_ton !== '0'; } catch {}
function ctx() {
  if (!an) return null;
  if (!C) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null; C = new A(); aus = C.createGain(); aus.gain.value = .55; const k = C.createDynamicsCompressor(); aus.connect(k).connect(C.destination);
    rausch = C.createBuffer(1, C.sampleRate, C.sampleRate); const d = rausch.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  if (C.state === 'suspended') C.resume(); return C;
}
function huell(g, t, v, d) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .003); g.gain.exponentialRampToValueAtTime(.0006, t + d); }
function geraeusch(v, d, f, q = 1, typ = 'bandpass', wann = 0, f2) { const c = ctx(); if (!c) return; const t = c.currentTime + wann, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = rausch; b.type = typ; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + d); huell(g, t, v, d); s.connect(b).connect(g).connect(aus); s.start(t, Math.random() * .5, d + .05); }
function ton(f, v, d, typ = 'sine', wann = 0, f2) { const c = ctx(); if (!c) return; const t = c.currentTime + wann, o = c.createOscillator(), g = c.createGain(); o.type = typ; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); huell(g, t, v, d); o.connect(g).connect(aus); o.start(t); o.stop(t + d + .05); }
const vib = m => { try { an && navigator.vibrate && navigator.vibrate(m); } catch {} };
export const klang = {
  get an() { return an; }, set an(x) { an = x; try { localStorage.mx_ton = x ? '1' : '0'; } catch {} if (x) ctx(); else if (C) C.suspend(); }, wecken: ctx,
  schieb() { geraeusch(.25, .4, 500, .7, 'bandpass', 0, 1400); },
  klapper() { geraeusch(.5 + Math.random() * .5, .035, 1900 + Math.random() * 2600, 5); if (Math.random() < .5) geraeusch(.5, .05, 420 + Math.random() * 250, 3); vib(12); },
  knall() { ton(150, 1, .28, 'sine', 0, 42); geraeusch(.9, .16, 700, .6, 'lowpass'); geraeusch(.35, .04, 3000, 4, 'bandpass', .07); geraeusch(.22, .035, 2500, 4, 'bandpass', .15); vib(60); },
  kipp() { geraeusch(.12, .16, 900, .8, 'bandpass', 0, 500); },
  trommel() { for (let i = 0; i < 22; i++) geraeusch(.12 + i * .02, .05, 260 + i * 6, 1.4, 'bandpass', i * .05); },
  auf() { geraeusch(.4, .35, 400, .8, 'bandpass', 0, 3200); },
  gold() { [784, 988, 1175, 1568, 2093].forEach((f, i) => ton(f, .22, .7, 'triangle', .08 + i * .07)); },
  dran() { [660, 990].forEach((f, i) => ton(f, .2, .3, 'triangle', i * .12)); vib([60, 60, 60]); },
  tipp() { geraeusch(.18, .025, 2400, 3); },
  luege() { [392, 370, 349, 262].forEach((f, i) => ton(f, .2, i === 3 ? .7 : .2, 'sawtooth', .1 + i * .17, i === 3 ? 196 : undefined)); },
  wahr() { [523, 659, 784].forEach((f, i) => ton(f, .22, .32, 'triangle', .1 + i * .11)); },
  flamme() { geraeusch(.5, .22, 3000, .6, 'highpass'); geraeusch(.22, 1.3, 1100, .5, 'bandpass', .12, 500); vib([30, 40, 90]); },
  sieg() { [[523, 0], [523, .14], [523, .28], [698, .42], [880, .7], [1047, .98]].forEach(([f, t], i) => { ton(f, .24, i > 2 ? .5 : .16, 'triangle', t); ton(f / 2, .14, i > 2 ? .5 : .16, 'square', t); }); }
};
