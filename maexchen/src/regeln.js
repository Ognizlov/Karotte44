// Mäxchen – Spielregeln ohne Oberfläche. Aus der Zugliste lässt sich ein Spiel nach dem Neuladen wieder aufbauen.
// Ablauf als Liste von Zügen: ['w',a,b] gewürfelt · ['a',wert] angesagt · ['g'] geglaubt · ['z'] angezweifelt · ['n'] nächste Runde
// ['m'] echtes Mäxchen gezeigt: die nächste Person verliert sofort · ['v'] nach dem Sechser-Pasch kein Mäxchen gewürfelt: selbst verloren
export const REIHE = [31, 32, 41, 42, 43, 51, 52, 53, 54, 61, 62, 63, 64, 65, 11, 22, 33, 44, 55, 66, 21];
export const MAX = 21, rang = w => REIHE.indexOf(w), istPasch = w => w % 11 === 0;
export const wert = (a, b) => Math.max(a, b) * 10 + Math.min(a, b);
const PASCH = ['', 'Einer', 'Zweier', 'Dreier', 'Vierer', 'Fünfer', 'Sechser'];
export const name = w => w === MAX ? 'Mäxchen' : istPasch(w) ? PASCH[w / 11] + '-Pasch' : String(w);
export const MIN_SPIELER = 2, MAX_SPIELER = 12, LEBEN = [3, 5, 7];

export function neu(n, leben, start) {
  return { n, leben, ph: 'wurf', dran: start, runde: 1, zuege: 0, ansage: null, wuerfel: null, ergebnis: null, raus: [],
    p: Array.from({ length: n }, () => ({ leben, erwischt: 0, geblufft: 0, ertappt: 0, ehrlich: 0, max: 0 })) };
}
export const lebt = (s, i) => s.p[i].leben > 0;
export const naechster = (s, i) => { do i = (i + 1) % s.n; while (!lebt(s, i)); return i; };
// Mäxchen wird nie angesagt, nur gezeigt
export const erlaubt = s => REIHE.filter(w => w !== MAX && (!s.ansage || rang(w) > rang(s.ansage.wert)));
export const hatMax = s => !!s.wuerfel && wert(...s.wuerfel) === MAX;

function ende(s, verlierer, art, a = s.ansage) {
  const v = s.p[verlierer], vorher = v.leben;
  v.leben = Math.max(0, v.leben - 1);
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
  } else if (k === 'm') {
    if (s.ph !== 'ansage' || !hatMax(s)) f();
    ende(s, naechster(s, s.dran), 'maex', { von: s.dran, wert: MAX });
  } else if (k === 'v') {
    if (s.ph !== 'ansage' || hatMax(s) || erlaubt(s).length) f();
    ende(s, s.dran, 'daneben');
  } else if (k === 'g' || k === 'z') {
    if (s.ph !== 'glauben') f();
    const a = s.ansage, luege = rang(wert(...s.wuerfel)) < rang(a.wert), P = s.p[a.von];
    if (k === 'g') {
      luege ? P.geblufft++ : P.ehrlich++;
      s.ph = 'wurf'; s.wuerfel = null;
    } else {
      if (luege) { s.p[s.dran].erwischt++; P.ertappt++; } else P.ehrlich++;
      ende(s, luege ? a.von : s.dran, luege ? 'gelogen' : 'wahr');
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
