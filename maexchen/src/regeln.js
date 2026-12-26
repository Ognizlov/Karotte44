// Mäxchen – Spielregeln ohne Oberfläche. Das Handy spielt damit, der Server rechnet das fertige Spiel damit nach.
// Ablauf als Liste von Zügen: ['w',a,b] gewürfelt · ['a',wert] angesagt · ['g'] geglaubt · ['z'] angezweifelt · ['n'] nächste Runde
export const REIHE = [31, 32, 41, 42, 43, 51, 52, 53, 54, 61, 62, 63, 64, 65, 11, 22, 33, 44, 55, 66, 21];
export const MAX = 21, rang = w => REIHE.indexOf(w), istPasch = w => w % 11 === 0;
export const wert = (a, b) => Math.max(a, b) * 10 + Math.min(a, b);
const PASCH = ['', 'Einer', 'Zweier', 'Dreier', 'Vierer', 'Fünfer', 'Sechser'];
export const name = w => w === MAX ? 'Mäxchen' : istPasch(w) ? PASCH[w / 11] + '-Pasch' : String(w);
export const MIN_SPIELER = 2, MAX_SPIELER = 12, LEBEN = [3, 5, 7];

export function neu(n, leben, start) {
  return { n, leben, ph: 'wurf', dran: start, runde: 1, zuege: 0, ansage: null, wuerfel: null, ergebnis: null, raus: [],
    p: Array.from({ length: n }, () => ({ leben, runden: 0, erwischt: 0, geblufft: 0, ertappt: 0, ehrlich: 0, max: 0 })) };
}
export const lebt = (s, i) => s.p[i].leben > 0;
export const naechster = (s, i) => { do i = (i + 1) % s.n; while (!lebt(s, i)); return i; };
export const erlaubt = s => REIHE.filter(w => !s.ansage || rang(w) > rang(s.ansage.wert));

function ende(s, verlierer, minus, art) {
  const a = s.ansage;
  s.p.forEach(p => { if (p.leben > 0) p.runden++; });
  const v = s.p[verlierer], vorher = v.leben;
  v.leben = Math.max(0, v.leben - minus);
  s.ergebnis = { verlierer, minus: vorher - v.leben, vorher, art, von: a.von, wert: a.wert, echt: wert(...s.wuerfel), wuerfel: s.wuerfel, zweifler: s.dran };
  if (!v.leben) s.raus.push(verlierer);
  s.ph = s.p.filter(p => p.leben > 0).length === 1 ? 'ende' : 'ergebnis';
}
// Führt einen Zug aus (verändert s). Ungültige Züge werfen einen Fehler.
export function zug(s, z) {
  const f = () => { throw new Error('Ungültiger Zug ' + JSON.stringify(z) + ' in ' + s.ph); };
  if (!Array.isArray(z)) f();
  const [k, x, y] = z, w = v => Number.isInteger(v) && v >= 1 && v <= 6;
  if (k === 'w') {
    if (s.ph !== 'wurf' || !w(x) || !w(y)) f();
    s.wuerfel = [x, y]; s.ph = 'ansage'; s.zuege++;
    if (wert(x, y) === MAX) s.p[s.dran].max++;
  } else if (k === 'a') {
    if (s.ph !== 'ansage' || rang(x) < 0 || !erlaubt(s).includes(x)) f();
    s.ansage = { von: s.dran, wert: x }; s.dran = naechster(s, s.dran); s.ph = 'glauben';
  } else if (k === 'g' || k === 'z') {
    if (s.ph !== 'glauben') f();
    const a = s.ansage, luege = rang(wert(...s.wuerfel)) < rang(a.wert), P = s.p[a.von];
    if (k === 'g') {
      luege ? P.geblufft++ : P.ehrlich++;
      if (a.wert === MAX) ende(s, s.dran, 1, 'geglaubt');   // Über Mäxchen geht nichts mehr
      else { s.ph = 'wurf'; s.wuerfel = null; }
    } else {
      if (luege) { s.p[s.dran].erwischt++; P.ertappt++; } else P.ehrlich++;
      ende(s, luege ? a.von : s.dran, a.wert === MAX ? 2 : 1, luege ? 'gelogen' : 'wahr');
    }
  } else if (k === 'n') {
    if (s.ph !== 'ergebnis') f();
    const v = s.ergebnis.verlierer;
    s.dran = lebt(s, v) ? v : naechster(s, v);
    s.runde++; s.ansage = s.wuerfel = s.ergebnis = null; s.ph = 'wurf';
  } else f();
  return s;
}
export const spiele = (n, leben, start, zuege) => zuege.reduce(zug, neu(n, leben, start));
// Platzierung: Sieger zuerst, dann wer zuletzt rausgeflogen ist (bei Abbruch nach übrigen Leben)
export function plaetze(s) {
  const drin = s.p.map((_, i) => i).filter(i => lebt(s, i)).sort((a, b) => s.p[b].leben - s.p[a].leben), pl = [];
  drin.forEach((i, k) => pl[i] = k && s.p[drin[k - 1]].leben === s.p[i].leben ? pl[drin[k - 1]] : k + 1);
  s.raus.forEach((i, k) => pl[i] = s.n - k);
  return pl;
}
// Belohnung je Spieler: 12 XP je Runde, dazu entlarvte Lügen, gelungene Bluffs und – nur bei zu Ende gespielten Spielen – der Platz
export function lohn(s) {
  const fertig = s.ph === 'ende', runden = Math.max(0, ...s.p.map(p => p.runden)), f = Math.min(1, runden / 8) * Math.min(1, (s.n - 1) / 2), pl = plaetze(s);
  return s.p.map((p, i) => {
    const b = fertig ? [0, 20, 12, 6][pl[i]] || 0 : 0;
    return { xp: Math.min(300, p.runden * 12 + p.erwischt * 8 + p.geblufft * 4 + (fertig ? Math.round(2 * b * f + 20 * f) : 0)),
      coins: Math.min(60, p.erwischt * 2 + p.geblufft + (fertig ? Math.round(b * f + 5 * f) : 0)),
      rounds: p.runden, hits: p.erwischt, games: fertig ? 1 : 0, wins: fertig && pl[i] === 1 && runden >= 4 ? 1 : 0 };
  });
}
// Lobby: jemand verlässt mitten im Spiel den Tisch. Der Rest spielt ohne diese Person weiter.
export function verlaesst(s, i) {
  if (!lebt(s, i) || s.ph === 'ende') return s;
  s.p[i].leben = 0; s.raus.push(i);
  if (s.p.filter(p => p.leben > 0).length === 1) { s.ph = 'ende'; return s; }
  if (s.ph === 'ergebnis') return s;
  if (s.ph === 'glauben' && s.ansage.von === i) { s.ansage = s.wuerfel = null; s.ph = 'wurf'; }   // Ansage ohne Ansager zählt nicht
  if (s.dran === i) { s.dran = naechster(s, i); if (s.ph === 'ansage') { s.ph = 'wurf'; s.wuerfel = null; } }
  return s;
}
