// Mäxchen – Oberfläche: ein Handy, das rumgegeben wird, oder eine Lobby, in der jeder am eigenen Handy spielt
import { neu, zug, spiele, erlaubt, lebt, name, istPasch, plaetze, wert, REIHE, MAX, MIN_SPIELER, MAX_SPIELER, LEBEN } from '../src/regeln.js';
import { szene } from './szene.js';
import { klang } from './ton.js';
import { verbinde } from './netz.js';
import qrcode from 'qrcode-generator';

const $ = id => document.getElementById(id), app = $('app'), WLP = window.WLP;
const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const lade = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const merke = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch {} };
const uid = () => 'p' + Math.random().toString(36).slice(2, 9), warte = ms => new Promise(r => setTimeout(r, ms));
const wuerfle = () => { const u = new Uint8Array(1); do crypto.getRandomValues(u); while (u[0] >= 252); return u[0] % 6 + 1; };
const zufall = n => Math.floor(Math.random() * n), ziffern = w => [Math.floor(w / 10), w % 10], einz = (n, a, b) => n === 1 ? a : b;
let hT = 0; const hinweis = t => { const h = $('hinweis'); h.textContent = t; h.classList.add('on'); clearTimeout(hT); hT = setTimeout(() => h.classList.remove('on'), 3200); };
async function api(weg, d) {
  const r = await fetch('/api/' + weg, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(d) }), j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(j.fehler || 'Das hat nicht geklappt.'), { status: r.status, gone: j.gone }); return j;
}

/* ---------- Bilder ---------- */
const AUG = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] };
const w1 = v => `<svg class="w" viewBox="0 0 40 40" aria-hidden="true"><rect x="1.5" y="1.5" width="37" height="37" rx="9" fill="#f6e8c8" stroke="#b89a5e" stroke-width="1.5"/>${AUG[v].map(i => `<circle cx="${10 + i % 3 * 10}" cy="${10 + Math.floor(i / 3) * 10}" r="${v === 1 ? 6 : 3.9}" fill="${v === 1 ? '#c5281a' : '#1b120a'}"/>`).join('')}</svg>`;
const w2 = w => `<span class="w2" role="img" aria-label="${name(w)}">${ziffern(w).map(w1).join('')}</span>`;
const holz = (art = '') => art === 'aus' ? '<svg viewBox="0 0 12 72" aria-hidden="true"><path d="M4 72V44Q4 34 7 28L10 30Q8 36 8 44V72Z" fill="#3a2f27"/></svg>'
  : `<svg viewBox="0 0 12 72" class="${art}" aria-hidden="true"><rect class="holz" x="4" y="13" width="4" height="59" rx="1" fill="#dcb57c"/><ellipse class="kopfh" cx="6" cy="10" rx="4.6" ry="7" fill="#d93a24"/>${art === 'brennt' ? '<g class="flamme"><path d="M6 -30C16 -14 17 -4 6 10C-5 -4 -4 -14 6 -30Z" fill="#ff8a1f"/><path d="M6 -16C12 -7 12 0 6 8C0 0 0 -7 6 -16Z" fill="#ffe27a"/></g>' : ''}</svg>`;
const hoelzer = (n, von) => `<span class="hz" role="img" aria-label="${n} ${einz(n, 'Streichholz', 'Streichhölzer')}">${Array.from({ length: von }, (_, i) => `<svg viewBox="0 0 8 22" aria-hidden="true">${i < n ? '<rect x="2.6" y="5" width="2.8" height="17" rx=".8" fill="#e2bd86"/><ellipse cx="4" cy="4.6" rx="3.5" ry="4.4" fill="#e8412a"/>' : '<path d="M2.6 22V13Q2.6 9 5 6L6.6 7.4Q5.4 10 5.4 13V22Z" fill="#4a3d33"/>'}</svg>`).join('')}</span>`;
const AUGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
const pfp = p => `<wl-av p="${p.u}" n="${esc(p.n)}"></wl-av>`;
const hg = p => WLP && /#b=/.test(p.av || '') ? `<wl-bg p="${p.u}"></wl-bg>` : '';
const REGELN = `<ol class="regeln"><li>Becher schütteln und <b>heimlich</b> druntergucken. Die höhere Zahl kommt zuerst: 5 und 4 sind 54.</li><li>Sag eine Zahl an. Sie muss <b>höher</b> sein als die davor. Lügen ist erlaubt.</li><li>Die nächste Person glaubt dir und würfelt selbst, oder deckt auf.</li><li>Gelogen? Du verlierst ein Streichholz. Stimmt es, verliert der Zweifler eins.</li><li><b>Mäxchen (21)</b> schlägt alles. Wer es glaubt, verliert ein Streichholz. Wer aufdeckt, spielt um zwei.</li><li>Kein Streichholz mehr heißt raus. Wer zuletzt übrig ist, gewinnt.</li></ol>`;
const FOLGE = `<div class="folge" aria-label="Rangfolge">${REIHE.map(w => `<span class="${w === MAX ? 'm' : istPasch(w) ? 'p' : ''}">${w === MAX ? '21 Mäxchen' : w}</span>`).join('')}</div>`;

/* ---------- Szene (oder flacher Ersatz ohne WebGL) ---------- */
let S = null;
function ersatz() {
  document.documentElement.classList.add('kein3d'); const o = $('ohne3d'); let w = [2, 1]; const m = () => o.innerHTML = `<div class="w2">${w.map(w1).join('')}</div>`, zu = x => o.classList.toggle('zu', x); m();
  const erg = a => (typeof a === 'function' ? a() : a) || w;
  return { raender() {}, leer() { o.innerHTML = ''; zu(false); }, held() { w = [2, 1]; m(); zu(false); }, offen(a) { if (a) w = a; m(); zu(false); }, verdeckt(a) { w = a; m(); zu(true); }, async wurf(a, h) { zu(true); klang.klapper(); await warte(700); for (let i = 0; h && h() && i < 80; i++) { klang.klapper(); await warte(100); } w = erg(a); m(); klang.knall(); }, guck(x) { zu(!x); }, async aufdecken(a) { w = a; m(); klang.trommel(); await warte(1000); zu(false); klang.auf(); } };
}
const bauSzene = () => { try { return szene($('buehne'), klang); } catch (e) { console.warn('ohne 3D', e); return ersatz(); } };

/* ---------- Mitspieler ---------- */
let E = Object.assign({ leute: [], leben: 3, schuettel: true, ohneMich: false }, lade('mx_leute', {}));
E.leute = E.leute.filter(p => p.me || !p.karte || Date.now() - p.kt < 18 * 36e5);
const sichere = () => merke('mx_leute', E);
const bilder = L => WLP && WLP.avatars(Object.fromEntries(L.map(p => [p.u, p.av || null])));
function ich() {   // eigener Account sitzt automatisch mit am Tisch
  const a = WLP && WLP.account, alt = E.leute.findIndex(p => p.me);
  if (!a) { if (alt >= 0) E.leute.splice(alt, 1); E.ohneMich = false; }
  else if (alt >= 0) { const p = E.leute[alt]; if (p.n !== a.username) delete p.karte; Object.assign(p, { n: a.username, av: a.avatar || null }); }
  else if (!E.ohneMich && E.leute.length < MAX_SPIELER) { const i = E.leute.findIndex(p => p.n.toLowerCase() === a.username.toLowerCase()); if (i >= 0) E.leute.splice(i, 1); E.leute.unshift({ u: uid(), n: a.username, av: a.avatar || null, me: 1 }); }
  sichere(); bilder(E.leute);
}
const ZU = ['', '', 'zweit', 'dritt', 'viert', 'fünft', 'sechst', 'siebt', 'acht', 'neunt', 'zehnt', 'elft', 'zwölft'];
const vergeben = n => E.leute.some(p => p.n.toLowerCase() === n.toLowerCase());

/* ---------- Startseite ---------- */
let G = null, s = null, beschaeftigt = false;
const kopf = (h = 'Mäxchen', p = 'Zwei Würfel. Einer lügt.') => `<div class="kopf"><wl-bar></wl-bar><div><h1>${h}</h1>${p ? `<p>${p}</p>` : ''}</div></div>`;
const hero = () => { scrollTo(0, 0); S.held(); S.raender(44, innerHeight * .53 + 104, true); };
const leeren = () => { G = s = null; merke('mx_spiel', null); document.body.classList.remove('guckt'); };
function start(meldung) {
  leeren(); trenne();
  app.innerHTML = `<main class="start">${kopf()}
  <section class="blatt"><h2>Jeder am eigenen Handy</h2><p class="leise klein">Eine Person erstellt die Lobby, alle anderen geben den Code ein.</p>
    <button class="k" id="neu" style="margin-top:14px">Lobby erstellen</button>
    <form class="dazu" id="rein"><input type="text" id="cd" class="code" inputmode="numeric" pattern="[0-9]*" maxlength="4" placeholder="Code" aria-label="4-stelliger Lobby-Code" autocomplete="off" enterkeyhint="go"><button class="k leer kl">Beitreten</button></form>
    <p class="fehler" id="lf" role="alert"></p></section>
  <section class="blatt"><h2>Ein Handy für alle</h2><p class="leise klein">Das Handy wandert am Tisch reihum.</p><button class="k leer" id="ein" style="margin-top:14px">Handy rumgeben</button></section>
  <section class="blatt"><details><summary>So geht's</summary>${REGELN}<p class="lbl">Von klein nach groß</p>${FOLGE}</details></section></main>`;
  if (typeof meldung === 'string') fehl(meldung);
  $('ein').onclick = () => { klang.tipp(); tisch(); };
  $('neu').onclick = async () => { const b = $('neu'); b.disabled = true; tasten(); try { betrete((await api('neu', {})).code); } catch (e) { fehl(e.status ? e.message : 'Keine Verbindung. Bist du online?'); b.disabled = false; } };
  $('cd').oninput = e => { e.target.value = e.target.value.replace(/\D/g, '').slice(0, 4); fehl(''); };
  $('rein').onsubmit = e => { e.preventDefault(); const c = $('cd').value; if (c === '1111' && WLP) { $('cd').value = ''; WLP.egg().then(t => t && fehl(t)); return; } if (c.length < 4) return fehl('Der Code hat 4 Ziffern.'); tasten(); betrete(c); };
  hero(); nachreichen();
}
const tasten = () => { klang.wecken(); klang.tipp(); if (E.schuettel) sensor(true); };
/* ---------- Ein Handy: wer sitzt am Tisch ---------- */
function tisch() {
  leeren(); ich();
  app.innerHTML = `<main class="start">${kopf('Mäxchen', 'Ein Handy für alle.')}
  <section class="blatt"><h2>Wer sitzt am Tisch?</h2><p class="leise klein">In Sitzreihenfolge, das Handy geht von oben nach unten.</p>
    <ul class="leute" id="leute"></ul>
    <form class="dazu" id="dazu"><input type="text" id="nm" maxlength="14" placeholder="Name eingeben" aria-label="Name" autocomplete="off" enterkeyhint="done"><button class="k kl">Dazu</button></form>
    <p class="fehler" id="lf" role="alert"></p>
    <button class="txt" id="mit">Mit eigenem Account mitspielen (XP und Münzen)</button><button class="txt" id="michW" hidden>Mich wieder dazusetzen</button>
    <span class="lbl" id="lbL">Streichhölzer pro Person</span><div class="wahl" role="group" aria-labelledby="lbL">${LEBEN.map(l => `<button type="button" data-l="${l}">${hoelzer(l, l)}<span>${l}</span></button>`).join('')}</div>
    <label class="schalter"><input type="checkbox" id="sch"> Handy schütteln zum Würfeln</label>
    <button class="k" id="los" style="margin-top:18px"></button><button class="txt" id="zk" style="display:block;margin:8px auto 0">Zurück</button></section>
  <section class="blatt"><details><summary>So geht's</summary>${REGELN}<p class="lbl">Von klein nach groß</p>${FOLGE}</details></section></main>`;
  $('dazu').onsubmit = e => {
    e.preventDefault(); const n = $('nm').value.replace(/\s+/g, ' ').trim(); if (!n) return;
    if (n === '1111' && WLP) { $('nm').value = ''; WLP.egg().then(t => t && fehl(t)); return; }
    if (vergeben(n)) return fehl(`„${n}“ sitzt schon am Tisch.`); if (E.leute.length >= MAX_SPIELER) return fehl(`Mehr als ${MAX_SPIELER} passen nicht an den Tisch.`);
    E.leute.push({ u: uid(), n }); $('nm').value = ''; fehl(''); klang.tipp(); sichere(); liste(); $('nm').focus();
  };
  $('mit').onclick = () => { if (E.leute.length >= MAX_SPIELER) return fehl(`Mehr als ${MAX_SPIELER} passen nicht an den Tisch.`); if (WLP && !WLP.account) return WLP.openLogin(); $('mitForm').reset(); $('mitF').textContent = ''; $('mitDlg').showModal(); $('mitU').focus(); };
  $('michW').onclick = () => { E.ohneMich = false; ich(); liste(); };
  $('sch').checked = E.schuettel; $('sch').onchange = e => { E.schuettel = e.target.checked; sichere(); };
  app.querySelectorAll('[data-l]').forEach(b => b.onclick = () => { E.leben = +b.dataset.l; klang.tipp(); sichere(); liste(); });
  $('los').onclick = neuesSpiel;
  $('zk').onclick = start; liste(); hero();
}
const fehl = t => { const f = $('lf'); if (f) f.textContent = t; };
function liste() {
  const L = $('leute'); if (!L) return; bilder(E.leute);
  L.innerHTML = E.leute.map((p, i) => `<li>${hg(p)}${pfp(p)}<div><b>${esc(p.n)}</b><small class="${p.me || p.karte ? 'xp' : ''}">${p.me ? 'Du, sammelst XP' : p.karte ? 'Sammelt XP' : 'Gast'}</small></div><button class="ic" data-h="${i}" ${i ? '' : 'disabled'} aria-label="${esc(p.n)} einen Platz nach oben">↑</button><button class="ic" data-x="${i}" aria-label="${esc(p.n)} entfernen">✕</button></li>`).join('');
  L.querySelectorAll('[data-h]').forEach(b => b.onclick = () => { const i = +b.dataset.h; [E.leute[i - 1], E.leute[i]] = [E.leute[i], E.leute[i - 1]]; klang.tipp(); sichere(); liste(); });
  L.querySelectorAll('[data-x]').forEach(b => b.onclick = () => { const [p] = E.leute.splice(+b.dataset.x, 1); if (p.me) E.ohneMich = true; klang.tipp(); sichere(); liste(); });
  app.querySelectorAll('[data-l]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.l === E.leben));
  const n = E.leute.length, l = $('los'); l.disabled = n < MIN_SPIELER; l.textContent = n < MIN_SPIELER ? (n ? 'Noch eine Person fehlt' : 'Setzt euch erst an den Tisch') : `Los geht's zu ${ZU[n]}`;
  $('michW').hidden = !(WLP && WLP.account && E.ohneMich); $('mit').textContent = WLP && !WLP.account ? 'Anmelden und XP und Münzen sammeln' : 'Noch jemand mit eigenem Account (XP und Münzen)';
}
$('mitZu').onclick = () => $('mitDlg').close();
$('mitForm').onsubmit = async e => {
  e.preventDefault(); const u = $('mitU').value.trim(), p = $('mitP').value, a = WLP.account; $('mitF').textContent = '';
  if (E.leute.some(x => (x.me || x.karte) && x.n.toLowerCase() === u.toLowerCase()) || a && a.username.toLowerCase() === u.toLowerCase()) return $('mitF').textContent = 'Dieser Account sitzt schon am Tisch.';
  $('mitOk').disabled = true;
  try {
    const k = await WLP.guest(u, p, token => api('karte', { token })), i = E.leute.findIndex(x => x.n.toLowerCase() === k.n.toLowerCase());
    const neuP = { u: uid(), n: k.n, av: k.av, karte: k.karte, kt: Date.now() }; if (i >= 0) E.leute[i] = neuP; else E.leute.push(neuP);
    sichere(); liste(); $('mitDlg').close(); hinweis(`${k.n} ist dabei und sammelt XP`);
  } catch (x) { $('mitF').textContent = x.message; }
  $('mitOk').disabled = false; $('mitP').value = '';
};
if (WLP) WLP.on(w => {
  if (O) { if (w === 'logout') { hinweis('Du hast dich abgemeldet.'); verlasse(); } else if (w === 'login' || w === 'avatar') netz.gruss(); return; }
  if (warteName && w === 'login') return betrete(warteName);
  if (!G) { ich(); liste(); } else { const a = WLP.account, p = G.leute.find(x => x.me); if (a && p && p.n === a.username && p.av !== (a.avatar || null)) { p.av = a.avatar || null; bilder(G.leute); } }
});

/* ---------- Spiel ---------- */
const P = i => G.leute[i], N = i => esc(P(i).n);
const speicher = () => { if (!G.online) merke('mx_spiel', G); };
function zieh(z) { zug(s, z); G.zuege.push(z); speicher(); }
function neuesSpiel() {
  if (E.leute.length < MIN_SPIELER) return;
  klang.wecken(); wach(); if (E.schuettel) sensor(true);
  G = { v: 1, leute: E.leute.map(p => ({ ...p })), leben: E.leben, start: zufall(E.leute.length), zuege: [], halter: -1, gezeigt: true }; s = neu(G.leute.length, G.leben, G.start);
  speicher(); hole(G); S.offen([wuerfle(), wuerfle()]); spielbild(); zeig();
}
// Spielschein vom Server: ohne ihn gibt es keine XP. Klappt es nicht (kein Netz), wird es vor jedem Zug nochmal versucht.
async function hole(g) {
  if (g.schein || g.holt || !g.leute.some(p => p.me || p.karte)) return; g.holt = 1;
  try {
    const me = g.leute.find(p => p.me); if (me && !me.karte && WLP && WLP.token) try { me.karte = (await api('karte', { token: WLP.token })).karte; } catch (e) { if (e.gone) WLP.drop(); else throw e; }
    const r = await api('start', { karten: g.leute.map(p => p.karte || null), leben: g.leben, start: g.start }); g.schein = r.schein; g.dabei = r.dabei; if (G === g) speicher();
  } catch (e) { console.warn('Schein', e.message); }
  delete g.holt; if (G === g && !g.schein) speicher();
}
function spielbild() {
  app.innerHTML = `<div class="spiel"><header class="oben"><div class="z"><span id="rd"></span>${G.online ? `<span class="leise">Lobby ${O.code}</span>` : ''}<button class="ic" id="mn" aria-label="Menü"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></div><div class="tafel" id="tafel"></div></header><section class="pult" id="pult" aria-live="polite"></section></div>`;
  scrollTo(0, 0); $('mn').onclick = menue; $('buehne').oncontextmenu = e => e.preventDefault(); bilder(G.leute); tafel();
}
function tafel(leben) {
  const T = $('tafel'); if (!T) return; $('rd').textContent = 'Runde ' + s.runde;
  T.innerHTML = G.leute.map((p, i) => { const l = leben && leben[0] === i ? leben[1] : s.p[i].leben; return `<div class="sp ${i === s.dran && s.ph !== 'ergebnis' && s.ph !== 'ende' ? 'dran' : ''} ${l ? '' : 'raus'} ${l && fehlt(i) ? 'weg' : ''}">${pfp(p)}<b>${esc(p.n)}</b>${hoelzer(l, s.leben)}</div>`; }).join('');
  const d = T.querySelector('.dran'); if (d) T.scrollLeft = d.offsetLeft - T.clientWidth / 2 + d.offsetWidth / 2;
}
function pult(h, weg) { const p = $('pult'); if (!p) return; if (h != null) p.innerHTML = h; p.classList.toggle('weg', !!weg); raum(); }
const quer = matchMedia('(orientation:landscape) and (max-height:520px)');
function raum() { const p = $('pult'); if (p && quer.matches) S.raender(110, 0, false, p.offsetWidth); else if (p) S.raender(document.querySelector('.oben').offsetHeight - 10, p.classList.contains('weg') || document.body.classList.contains('guckt') ? 110 : p.offsetHeight - 14); }
// Knopf, der wirkt, solange man ihn hält (Finger, Maus oder Leertaste)
function halten(b, an, aus) {
  let h = false; const a = e => { if (h || b.disabled) return; h = true; b.classList.add('halt'); if (e.pointerId != null) try { b.setPointerCapture(e.pointerId); } catch {} an(); }, z = () => { if (!h) return; h = false; b.classList.remove('halt'); aus(); };
  b.onpointerdown = e => { if (e.button) return; e.preventDefault(); a(e); }; b.onpointerup = b.onpointercancel = b.onlostpointercapture = z; b.oncontextmenu = e => e.preventDefault();
  b.onkeydown = e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); a(e); } }; b.onkeyup = z; b.onblur = z;
}
const wer = (i, t, u) => `<div class="an">${pfp(P(i))}<div><h2 style="text-align:left">${t}</h2>${u ? `<span class="leise">${u}</span>` : ''}</div></div>`;

let gewaehlt = null, geguckt = false, wurfBereit = false;
function zeig() {   // zeigt das Bedienfeld zum aktuellen Stand
  if (!G) return; if (G.online) return zeigO(); hole(G); tafel(); wurfBereit = false; document.body.classList.remove('guckt'); const d = s.dran;
  if (s.ph === 'wurf') {
    if (G.halter !== d) {
      pult(`${wer(d, `Handy an ${N(d)}`, s.zuege ? `${N(d)} fängt die Runde an` : 'Ausgelost: fängt an')}<button class="k rein" id="da">Ich bin ${N(d)}</button>`);
      $('da').onclick = () => { G.halter = d; speicher(); klang.tipp(); zeig(); }; return;
    }
    pult(`<h2>${N(d)}, du würfelst</h2><p class="mitte leise">${s.ansage ? `Du musst mehr ansagen als <b style="color:var(--messing)">${name(s.ansage.wert)}</b>.` : 'Neue Runde, du darfst alles ansagen.'}</p><button class="k rein guck" id="wf">Halten und schütteln</button>`);
    wurfBereit = true; let h = false; halten($('wf'), () => { h = true; wirf(() => h); }, () => h = false); return;
  }
  if (s.ph === 'ansage') return ansage();
  if (s.ph === 'glauben') {
    const a = s.ansage, mx = a.wert === MAX, v = N(a.von); geguckt = false; gewaehlt = null;
    pult(`${wer(d, `Handy an ${N(d)}`, `${v} sagt:`)}<div class="ansage rein ${mx ? 'mx' : ''}">${w2(a.wert)}<span class="gr">${name(a.wert)}</span></div>${mx ? `<p class="mitte leise klein">Glauben kostet dich ein Streichholz. Aufdecken: Wer falsch liegt, verliert zwei.</p>` : ''}<div class="reihe"><button class="k leer" id="gl">Glaub ich</button><button class="k rot" id="lu">Lüge! Aufdecken</button></div>`);
    const k = [$('gl'), $('lu')]; k.forEach(b => b.disabled = true); setTimeout(() => k.forEach(b => b.disabled = false), 700);
    $('gl').onclick = () => { if (beschaeftigt) return; G.halter = d; klang.tipp(); if (mx) G.gezeigt = false; zieh(['g']); s.ph === 'wurf' ? zeig() : enthuellen(); };
    $('lu').onclick = () => { if (beschaeftigt) return; G.halter = d; G.gezeigt = false; zieh(['z']); enthuellen(); }; return;
  }
  G.gezeigt ? ergebnis() : enthuellen();
}
async function wirf(h) {
  if (G && G.online) return wirfO(h); if (beschaeftigt || s.ph !== 'wurf' || G.halter !== s.dran) return; beschaeftigt = true; wurfBereit = false;
  const g = G; zieh(['w', wuerfle(), wuerfle()]); geguckt = false; gewaehlt = null;   // steht sofort fest, Neuladen bringt also nichts
  klang.wecken(); $('pult').firstElementChild.textContent = 'Los, kräftig!'; await S.wurf(s.wuerfel, h); beschaeftigt = false; if (G === g) zeig();
}
function ansage() {
  const d = s.dran, W = erlaubt(s), gk = t => `<button class="k ${geguckt ? 'leer' : ''} guck" id="gu">${AUGE}${t}</button>`;
  if (!geguckt) pult(`<h2>Heimlich gucken</h2><p class="mitte leise">Dreh das Handy zu dir und halte den Knopf.</p><div class="gk rein">${gk('Halten und gucken')}</div><button class="txt" id="bl">Ohne Gucken ansagen</button>`);
  else pult(`<div class="mitte"><h2 style="font-size:24px">Was sagst du an?</h2>${s.ansage ? `<p class="leise klein">Höher als ${name(s.ansage.wert)}. Lügen erlaubt.</p>` : '<p class="leise klein">Alles ist möglich. Lügen erlaubt.</p>'}</div>
    <div class="werte" id="wt">${W.map(w => `<button class="${w === MAX ? 'm' : istPasch(w) ? 'p' : ''}" data-w="${w}" aria-pressed="${w === gewaehlt}" aria-label="${name(w)}">${w === MAX ? w2(w) + 'Mäxchen' : w}</button>`).join('')}</div>
    <div class="reihe gk">${gk('Gucken')}<button class="k" id="ok" ${gewaehlt ? '' : 'disabled'}>${gewaehlt ? 'Sag ' + name(gewaehlt) : 'Wähle'}</button></div>`);
  halten($('gu'), () => { document.body.classList.add('guckt'); S.guck(true); raum(); }, () => { document.body.classList.remove('guckt'); S.guck(false); if (!geguckt) { geguckt = true; setTimeout(() => G && s.ph === 'ansage' && ansage(), 260); } else raum(); });
  if ($('bl')) $('bl').onclick = () => { geguckt = true; ansage(); };
  if ($('wt')) $('wt').querySelectorAll('button').forEach(b => b.onclick = () => { gewaehlt = +b.dataset.w; klang.tipp(); $('wt').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('ok').disabled = false; $('ok').textContent = 'Sag ' + name(gewaehlt); });
  if ($('ok')) $('ok').onclick = () => { if (!gewaehlt) return; S.guck(false); klang.schieb(); if (G.online) { $('ok').disabled = !netz.send({ t: 'a', w: gewaehlt }) ? false : true; return; } zieh(['a', gewaehlt]); zeig(); };
}
async function enthuellen() {
  if (beschaeftigt) return; beschaeftigt = true; const g = G, e = s.ergebnis; tafel([e.verlierer, e.vorher]); pult(null, true);
  await S.aufdecken(e.wuerfel); await warte(450); beschaeftigt = false; if (G !== g) return;
  G.gezeigt = true; speicher(); ergebnis(true);
}
function ergebnis(frisch) {
  const e = s.ergebnis, v = N(e.verlierer), b = N(e.von), m = w => (istPasch(w) ? 'einen ' : '') + name(w), echt = m(e.echt), aus = !lebt(s, e.verlierer), n = `${e.minus} ${einz(e.minus, 'Streichholz', 'Streichhölzer')}`;
  if (!frisch) S.offen(e.wuerfel, true);
  const t = e.art === 'gelogen' ? ['Gelogen!', 'l', `${b} hat ${name(e.wert)} gesagt. Drunter lag ${name(e.echt)}.`] : e.art === 'wahr' ? ['Stimmt!', 'w', e.echt === e.wert ? `${b} hatte wirklich ${echt}.` : `${b} hatte ${echt}, also sogar mehr als ${name(e.wert)}.`]
    : ['Geschluckt!', 'w', e.echt === MAX ? `${N(e.verlierer)} hat richtig vermutet, es war Mäxchen.` : `Es war gar kein Mäxchen, sondern ${name(e.echt)}. ${b} grinst.`];
  pult(`<h2 class="gr urteil rein u${t[1]}">${t[0]}</h2><p class="mitte">${t[2]}</p><div class="brand"><span class="hz gross">${Array.from({ length: s.leben }, (_, i) => holz(i < s.p[e.verlierer].leben ? '' : i < e.vorher ? (frisch ? 'brennt' : 'aus') : 'aus')).join('')}</span></div>
    <p class="mitte"><b>${v}</b> ${aus ? `verliert ${n} und ist <b style="color:#ff8a72">raus</b>.` : `verliert ${n}.`}</p>${s.ph !== 'ende' && G.online && !(O.host === O.ich || e.verlierer === G.me) ? '<p class="mitte leise">Gleich geht die nächste Runde los.</p>' : `<button class="k" id="wt2">${s.ph === 'ende' ? 'Zur Siegerehrung' : 'Nächste Runde'}</button>`}`);
  if (frisch) { (e.art === 'gelogen' ? klang.luege : klang.wahr)(); setTimeout(klang.flamme, 420); } setTimeout(() => G && s.ergebnis === e && tafel(), frisch ? 900 : 0);
  if ($('wt2')) $('wt2').onclick = () => { if (s.ph === 'ende') return ende(true); if (G.online) { netz.send({ t: 'n' }); return; } const w = e.wuerfel; zieh(['n']); klang.tipp(); S.offen(w); zeig(); };
}

/* ---------- Lobby: jeder am eigenen Handy ---------- */
// O = letzter Stand vom Server, G/s = daraus gebautes Spiel für dieselben Ansichten wie im Ein-Handy-Modus
let O = null, netz = null, warteName = null, kette = Promise.resolve(), meine = null, wurfLauf = null, xpR = null, wegSeit = {}, wegT = 0;
const mxKey = (() => { let k = lade('mx_key', null); if (!k) merke('mx_key', k = [...crypto.getRandomValues(new Uint8Array(18))].map(b => b.toString(16).padStart(2, '0')).join('')); return k; })();
const fehlt = i => !!(G && G.online && O && !(O.leute.find(p => p.id === G.leute[i].id) || {}).on);
const FEHLER = { weg: 'Diese Lobby gibt es nicht. Stimmt der Code?', voll: `Der Tisch ist voll. Mehr als ${MAX_SPIELER} passen nicht.`, raus: 'Der Host hat dich aus der Lobby entfernt.', konto: 'Die Konten sind gerade nicht erreichbar. Versuch es gleich nochmal.' };
function trenne() { if (netz) netz.zu(); netz = O = warteName = xpR = meine = wurfLauf = null; wegSeit = {}; clearTimeout(wegT); beschaeftigt = false; merke('mx_lobby', null); $('leitung').classList.remove('on'); if (location.hash) history.replaceState(null, '', location.pathname); }
function verlasse() { if (netz) netz.send({ t: 'geh' }); const n = netz; netz = null; start(); if (n) setTimeout(() => n.zu(), 200); }
function betrete(code, mitName) {   // mitName: gemerkten Gastnamen gleich mitschicken, sonst fragt der Server danach
  trenne(); wach(); let da = false; history.replaceState(null, '', '#' + code); merke('mx_lobby', { code, t: Date.now() });
  const n = netz = verbinde(code, () => ({ key: mxKey, tok: WLP && WLP.token || undefined, n: WLP && WLP.account ? undefined : da || mitName ? lade('mx_name', '') : undefined }), m => {
    if (n !== netz) return;
    if (m.t === 's') { da = true; stand(m.s); }
    else if (m.t === 'av') WLP && WLP.avatars(m.m);
    else if (m.t === 'xp') { xpR = m; lohnO(); }
    else if (m.t === 'name') { trenne(); nameBild(code); }
    else if (m.t === 'login') { trenne(); if (WLP) WLP.drop(); nameBild(code); hinweis('Bitte melde dich nochmal an.'); }
    else if (m.t === 'fehler') start(FEHLER[m.code] || 'Das hat nicht geklappt.');
    else if (m.t === 'netz') $('leitung').classList.toggle('on', !m.da);
  });
}
function nameBild(code) {
  warteName = code; app.innerHTML = `<main class="start">${kopf('Mäxchen', 'Lobby ' + code)}<section class="blatt"><h2>Wie heißt du?</h2>
    <form class="dazu" id="nf"><input type="text" id="nn" maxlength="14" placeholder="Dein Name" aria-label="Dein Name" autocomplete="off" enterkeyhint="go"><button class="k kl">Rein</button></form><p class="fehler" id="lf" role="alert"></p>
    ${WLP ? '<p class="leise klein">Mit Account sammelst du XP und Münzen und spielst mit deinem Profilbild.</p><button class="k leer" id="na" style="margin-top:12px">Anmelden</button>' : ''}<button class="txt" id="zk" style="display:block;margin:8px auto 0">Zurück</button></section></main>`;
  $('nn').value = lade('mx_name', ''); $('zk').onclick = start; if ($('na')) $('na').onclick = () => WLP.openLogin();
  $('nf').onsubmit = e => { e.preventDefault(); const n = $('nn').value.replace(/\s+/g, ' ').trim(); if (!n) return fehl('Gib deinen Namen ein.'); merke('mx_name', n); tasten(); betrete(code, true); };
  hero();
}
// Neue Stände laufen der Reihe nach ein, damit jede Animation zu Ende spielen kann
function stand(o) {
  const n = netz, sp = o.spiel; if (sp && sp.zug === 'w' && sp.g.wuerfel) meine = sp.g.wuerfel;
  for (const p of o.leute) if (p.on) delete wegSeit[p.id]; else wegSeit[p.id] ??= Date.now();
  kette = kette.then(() => n === netz && anwenden(o)).catch(e => { console.error(e); beschaeftigt = false; });
}
async function anwenden(o) {
  const alt = O, sp = o.spiel; O = o;
  if (!sp) { if (G || !alt || !$('lobby')) { G = s = null; document.body.classList.remove('guckt'); lobbyBild(); } else lobbyListe(); return; }
  const frisch = !G || G.id !== sp.id, vor = G && G.nr;
  if (frisch) { if ($('menue').open) $('menue').close(); G = { online: true, id: sp.id, gezeigt: true, leute: [] }; xpR = xpR && xpR.id === sp.id ? xpR : null; }
  G.leute = sp.wer.map(p => ({ u: p.id, id: p.id, n: p.n, av: null })); G.me = sp.wer.findIndex(p => p.id === o.ich); G.nr = sp.nr; G.abbruch = sp.abbruch; G.lohn = sp.lohn; G.fertig = sp.fertig;
  const vorher = s; s = sp.g;
  if (frisch) {
    if (sp.fertig) return ende(); geguckt = false; gewaehlt = null; spielbild();
    if (s.ph === 'ansage' || s.ph === 'glauben') S.verdeckt(s.wuerfel || [wuerfle(), wuerfle()]); else S.offen(s.wuerfel || [wuerfle(), wuerfle()], sp.nr > 0); wach(); return zeig();
  }
  if (sp.fertig && (sp.abbruch || sp.zug === 'x' && sp.nr !== vor)) { if (!G.gezeigtEnde) ende(true); return; }
  if (sp.nr === vor) {   // nur Leute, Verbindung oder Gutschrift geändert
    if (G.gezeigtEnde) { wiederO(); return lohnO(); }
    tafel(); if (s.dran !== G.me && s.ph !== 'ergebnis' && s.ph !== 'ende') zeigO(true); return;
  }
  if (G.gezeigtEnde) return;
  if (sp.nr !== vor + 1) { geguckt = false; gewaehlt = null; if (s.ph === 'ansage' || s.ph === 'glauben') S.verdeckt(s.wuerfel || [wuerfle(), wuerfle()]); else S.offen(s.wuerfel || [wuerfle(), wuerfle()], true); return zeig(); }
  if (sp.zug === 'w') {
    if (wurfLauf) { await wurfLauf; if (!G) return; if (s.wuerfel) S.verdeckt(s.wuerfel); }
    else if (s.dran === G.me) S.verdeckt(s.wuerfel);
    else { tafel(); pult(`${wer(s.dran, `${N(s.dran)} würfelt`)}`); if (!document.hidden) { beschaeftigt = true; await S.wurf([wuerfle(), wuerfle()]); beschaeftigt = false; } else S.verdeckt([wuerfle(), wuerfle()]); }
    geguckt = false; gewaehlt = null; if (G) zeig(); return;
  }
  if (s.ergebnis && !(vorher && vorher.ergebnis)) { G.gezeigt = false; return enthuellen(); }
  if (sp.zug === 'n') S.offen(vorher.wuerfel || undefined); else if (sp.zug === 'x') S.offen([wuerfle(), wuerfle()], true);
  zeig();
}
function wirfO(h) {
  if (wurfLauf || beschaeftigt || s.ph !== 'wurf' || s.dran !== G.me) return; meine = null; if (!netz.send({ t: 'w' })) return hinweis('Keine Verbindung');
  wurfBereit = false; const g = G; klang.wecken(); $('pult').firstElementChild.textContent = 'Los, kräftig!';
  wurfLauf = S.wurf(() => meine, () => h() || !meine).then(() => { wurfLauf = null; if (G === g && !meine) zeig(); });
}
const ansageBild = a => `<div class="ansage rein ${a.wert === MAX ? 'mx' : ''}">${w2(a.wert)}<span class="gr">${name(a.wert)}</span></div>`;
function zeigO(leise) {
  if (!leise) tafel(); wurfBereit = false; document.body.classList.remove('guckt'); const d = s.dran, ich = d === G.me, a = s.ansage; clearTimeout(wegT);
  if (s.ph === 'ergebnis' || s.ph === 'ende') return G.gezeigt ? ergebnis() : enthuellen();
  if (ich) {
    if (!leise && s.ph !== 'ansage') { klang.dran(); }
    if (s.ph === 'wurf') {
      pult(`<h2>Du bist dran</h2><p class="mitte leise">${a ? `Du musst mehr ansagen als <b style="color:var(--messing)">${name(a.wert)}</b>.` : 'Neue Runde, du darfst alles ansagen.'}</p><button class="k rein guck" id="wf">Halten und schütteln</button>`);
      wurfBereit = true; let h = false; halten($('wf'), () => { h = true; wirf(() => h); }, () => h = false); return;
    }
    if (s.ph === 'ansage') return ansage();
    pult(`${wer(a.von, `${N(a.von)} sagt`, 'Glaubst du das?')}${ansageBild(a)}${a.wert === MAX ? '<p class="mitte leise klein">Glauben kostet dich ein Streichholz. Aufdecken: Wer falsch liegt, verliert zwei.</p>' : ''}<div class="reihe"><button class="k leer" id="gl">Glaub ich</button><button class="k rot" id="lu">Lüge! Aufdecken</button></div>`);
    const k = [$('gl'), $('lu')]; k.forEach(b => b.disabled = true); setTimeout(() => k.forEach(b => b.disabled = false), 500);
    const los = t => () => { if (netz.send({ t })) k.forEach(b => b.disabled = true); klang.tipp(); }; $('gl').onclick = los('g'); $('lu').onclick = los('z'); return;
  }
  const n = N(d), weg = fehlt(d), seit = wegSeit[G.leute[d].id], darf = weg && Date.now() - seit > 13000, raus = G.me < 0 ? 'Du schaust zu. In der nächsten Partie bist du dabei.' : lebt(s, G.me) ? '' : 'Du bist raus und schaust zu.';
  const kopfz = s.ph === 'wurf' ? wer(d, `${n} ist dran`, a ? `Muss mehr als ${name(a.wert)} ansagen` : 'Neue Runde') : s.ph === 'ansage' ? wer(d, `${n} guckt drunter`, a ? `Muss mehr als ${name(a.wert)} ansagen` : 'Und überlegt sich was') : `${wer(a.von, a.von === G.me ? 'Du sagst' : `${N(a.von)} sagt`, `${n} entscheidet: glauben oder aufdecken?`)}${ansageBild(a)}`;
  pult(`${kopfz}${raus ? `<p class="mitte leise klein">${raus}</p>` : ''}${weg ? `<p class="mitte klein" style="color:#ffb39f">${n} ist gerade nicht verbunden.</p>${darf ? `<button class="k leer kl" id="oh" style="width:100%">Ohne ${n} weiterspielen</button>` : ''}` : ''}`);
  if ($('oh')) $('oh').onclick = () => netz.send({ t: 'ohne' }); if (weg && !darf) wegT = setTimeout(() => G && G.online && s.dran === d && !beschaeftigt && zeigO(true), 13200 - (Date.now() - seit));
}
function lobbyBild() {
  const url = location.origin + '/#' + O.code, q = qrcode(0, 'M'); q.addData(url); q.make();
  app.innerHTML = `<main class="start lob" id="lobby"><div class="kopf klein"><wl-bar></wl-bar></div>
  <section class="blatt codeblatt"><div><span class="leise">Lobby-Code</span><strong class="gr" aria-label="${O.code.split('').join(' ')}">${O.code}</strong><button class="k leer kl" id="tl">Link teilen</button></div><div class="qr" role="img" aria-label="QR-Code zum Beitreten">${q.createSvgTag({ cellSize: 4, margin: 0, scalable: true })}</div></section>
  <section class="blatt"><h2 id="wz"></h2><p class="leise klein">Gespielt wird in dieser Reihenfolge.</p><ul class="leute" id="leute2"></ul>
    <span class="lbl" id="lbL">Streichhölzer pro Person</span><div class="wahl" role="group" aria-labelledby="lbL">${LEBEN.map(l => `<button type="button" data-v="${l}">${hoelzer(l, l)}<span>${l}</span></button>`).join('')}</div><p class="leise klein" id="hs" style="margin-top:8px"></p>
    <button class="k" id="ls" style="margin-top:18px"></button><button class="txt" id="gh" style="display:block;margin:8px auto 0">Lobby verlassen</button></section>
  <section class="blatt"><details><summary>So geht's</summary>${REGELN}<p class="lbl">Von klein nach groß</p>${FOLGE}</details></section></main>`;
  scrollTo(0, 0); S.held(); S.raender(0, innerHeight * .3, true);
  $('tl').onclick = async () => { try { if (navigator.share && matchMedia('(pointer:coarse)').matches) await navigator.share({ title: 'Mäxchen', text: `Komm an den Tisch! Lobby-Code: ${O.code}`, url }); else { await navigator.clipboard.writeText(url); hinweis('Link kopiert'); } } catch (e) { if (e.name !== 'AbortError') hinweis('Code: ' + O.code); } };
  $('gh').onclick = verlasse; $('ls').onclick = () => { tasten(); netz.send({ t: 'start' }); };
  app.querySelectorAll('[data-v]').forEach(b => b.onclick = () => { klang.tipp(); netz.send({ t: 'leben', v: +b.dataset.v }); });
  lobbyListe();
}
function lobbyListe() {
  const host = O.host === O.ich, da = O.leute.filter(p => p.on).length, H = O.leute.find(p => p.id === O.host) || { n: '' }; $('wz').textContent = `Am Tisch (${O.leute.length})`;
  $('leute2').innerHTML = O.leute.map((p, i) => `<li class="${p.on ? '' : 'weg'}"><wl-bg p="${p.id}"></wl-bg>${pfp({ u: p.id, n: p.n })}<div><b>${esc(p.n)}${p.id === O.ich ? ' (du)' : ''}</b><small class="${p.ac ? 'xp' : ''}">${[p.id === O.host ? 'Host' : '', !p.on ? 'nicht verbunden' : p.ac ? 'Level ' + p.lv : 'Gast'].filter(Boolean).join(', ')}</small></div>${host ? `<button class="ic" data-h="${p.id}" ${i ? '' : 'disabled'} aria-label="${esc(p.n)} einen Platz nach oben">↑</button>${p.id === O.ich ? '<span></span>' : `<button class="ic" data-x="${p.id}" aria-label="${esc(p.n)} entfernen">✕</button>`}` : ''}</li>`).join('');
  $('leute2').querySelectorAll('[data-h]').forEach(b => b.onclick = () => { klang.tipp(); netz.send({ t: 'hoch', id: b.dataset.h }); }); $('leute2').querySelectorAll('[data-x]').forEach(b => b.onclick = () => { klang.tipp(); netz.send({ t: 'raus', id: b.dataset.x }); });
  app.querySelectorAll('[data-v]').forEach(b => { b.setAttribute('aria-pressed', +b.dataset.v === O.leben); b.disabled = !host; }); $('hs').textContent = host ? '' : 'Das stellt der Host ein.';
  const l = $('ls'); l.disabled = !host || da < MIN_SPIELER; l.textContent = !host ? `Warte auf ${H.n}` : da < MIN_SPIELER ? 'Noch eine Person fehlt' : `Los geht's zu ${ZU[da]}`;
}
function wiederO() {
  const w = $('wieder'); if (!w) return; const host = O.host === O.ich, da = O.leute.filter(p => p.on).length;
  w.innerHTML = `${host ? `<div class="reihe"><button class="k" id="nm2" ${da < MIN_SPIELER ? 'disabled' : ''}>Nochmal</button><button class="k leer" id="zr">Zur Lobby</button></div>` : `<p class="mitte leise" style="font-weight:700">Warte auf ${esc((O.leute.find(p => p.id === O.host) || { n: 'den Host' }).n)}. Gleich geht's weiter.</p>`}<button class="txt" id="gh" style="display:block;margin:8px auto 0">Lobby verlassen</button>`;
  if (host) { $('nm2').onclick = () => { klang.tipp(); netz.send({ t: 'start' }); }; $('zr').onclick = () => netz.send({ t: 'lobby' }); } $('gh').onclick = verlasse;
}
function lohnO() {
  if (!G || !G.online || !G.gezeigtEnde) return; if (G.lohn) zeigLohn(G);
  const p = O.leute.find(x => x.id === O.ich); if ($('xt') && !G.lohn) $('xt').textContent = p && p.ac ? '' : 'Tipp: Melde dich an, dann gibt es XP und Münzen für den Shop.'; else if ($('xt') && !G.lohn.some(Boolean)) $('xt').textContent = '';
  if (xpR && xpR.id === G.id && WLP) { const r = xpR.r; xpR = null; WLP.reward(r); }
}

/* ---------- Menü ---------- */
function menue() {
  const m = $('menIn'); m.innerHTML = `<button class="k leer kl" id="mT" style="width:100%"></button><details><summary>Regeln</summary>${REGELN}${FOLGE}</details>${G.online ? '<button class="k leer kl" id="mV" style="width:100%">Lobby verlassen</button>' : ''}${!G.online || O.host === O.ich ? '<button class="k rot kl" id="mE" style="width:100%">Spiel beenden</button>' : ''}<button class="k" id="mW">Weiterspielen</button>`;
  const t = () => $('mT').textContent = klang.an ? 'Ton ist an' : 'Ton ist aus'; t(); $('mT').onclick = () => { klang.an = !klang.an; t(); }; $('mW').onclick = () => $('menue').close();
  let geht = false; if ($('mV')) $('mV').onclick = () => { if (!geht) { geht = true; $('mV').textContent = 'Wirklich verlassen?'; return; } $('menue').close(); verlasse(); };
  let sicher = false; if ($('mE')) $('mE').onclick = () => { if (!sicher) { sicher = true; $('mE').textContent = 'Wirklich beenden?'; return; } $('menue').close(); if (G.online) return netz.send({ t: 'ende' }); if (s.runde === 1 && !s.ergebnis) tisch(); else { G.abbruch = 1; ende(); } };
  $('menue').showModal();
}
for (const id of ['menue', 'mitDlg']) $(id).addEventListener('click', e => { if (e.target === $(id)) $(id).close(); });

/* ---------- Ende ---------- */
function ende(feier) {
  G.fertig = 1; speicher(); const pl = plaetze(s), ord = pl.map((_, i) => i).sort((a, b) => pl[a] - pl[b]), w = ord[0], best = (f, min = 1) => { let b = -1, v = min - 1; s.p.forEach((p, i) => { const x = f(p); if (x > v) { v = x; b = i; } }); return b < 0 ? null : [b, v]; };
  const T = [], tt = (r, t, f) => { if (r) T.push(`<div>${pfp(P(r[0]))}<span><strong>${t}: ${N(r[0])}</strong><span class="leise klein">${f(r[1])}</span></span></div>`); };
  tt(best(p => p.geblufft), 'Pokerface', n => `${n} ${einz(n, 'Lüge ist', 'Lügen sind')} durchgegangen`); tt(best(p => p.erwischt), 'Lügendetektor', n => `${n} ${einz(n, 'Lüge', 'Lügen')} entlarvt`); tt(best(p => p.ertappt, 2), 'Schlechtester Lügner', n => `${n}-mal erwischt`); tt(best(p => p.max), 'Mäxchen-Magnet', n => `${n}-mal wirklich Mäxchen gewürfelt`);
  document.body.classList.remove('guckt');
  app.innerHTML = `<main class="ende"><div class="kopf"><wl-bar></wl-bar></div><div class="sieger">${G.abbruch ? '<h1>Zwischenstand</h1>' : `${pfp(P(w))}<h1>${N(w)} gewinnt</h1>`}<p class="leise" style="font-weight:700;margin-top:8px">${s.runde} ${einz(s.runde, 'Runde', 'Runden')}, ${s.zuege} Würfe</p></div>
  <section class="blatt"><h2>Endstand</h2><ol class="platz">${ord.map(i => `<li>${hg(P(i))}<span class="nr">${pl[i]}</span>${pfp(P(i))}<div><b>${N(i)}</b><small>${s.p[i].erwischt} entlarvt, ${s.p[i].geblufft} geblufft</small></div><span class="gut" data-g="${i}"></span></li>`).join('')}</ol><p class="leise klein" id="xt" style="margin-top:12px" role="status"></p></section>
  ${T.length ? `<section class="blatt"><h2>Titel des Abends</h2><div class="titel">${T.join('')}</div></section>` : ''}
  <div id="wieder" style="margin-top:18px"></div></main>`;
  bilder(G.leute); scrollTo(0, 0); S.leer(); S.raender(0, innerHeight * .5); if (feier && !G.abbruch) { klang.sieg(); if (S.funken) { S.funken(); setTimeout(S.funken, 700); } }
  if (G.online) { $('menue').close(); G.gezeigtEnde = true; wiederO(); return lohnO(); }
  $('wieder').innerHTML = '<div class="reihe"><button class="k" id="nm2">Nochmal</button><button class="k leer" id="zr">Zum Start</button></div>';
  $('nm2').onclick = () => { const L = G.leute; E.leute = L.map(({ ...p }) => p); sichere(); ich(); neuesSpiel(); }; $('zr').onclick = tisch; gutschrift(G);
}
const zeigLohn = g => { if (G !== g || !g.lohn) return; g.lohn.forEach((r, i) => { const e = app.querySelector(`[data-g="${i}"]`); if (r && e) e.innerHTML = `+${r.gain_xp} XP<br>+${r.gain_coins + (r.bonus || 0)} Münzen${r.level > r.from ? `<br>Level ${r.level}!` : ''}`; }); const x = $('xt'); if (x) x.textContent = g.lohn.some(Boolean) ? '' : 'Für dieses Spiel wurden schon Punkte gutgeschrieben.'; };
async function gutschrift(g) {
  const x = t => { if (G === g && $('xt')) $('xt').textContent = t; };
  if (g.lohn) return zeigLohn(g);
  if (!g.leute.some(p => p.me || p.karte)) return x('Tipp: Meldet euch an, dann gibt es XP und Münzen für den Shop.');
  await hole(g); for (let i = 0; g.holt && i < 40; i++) await warte(150);
  if (!g.schein) return x('Ohne Internet beim Spielen gibt es leider keine XP.');
  x('XP und Münzen werden gutgeschrieben …'); const offen = lade('mx_offen', []).filter(o => o.schein !== g.schein); merke('mx_offen', [...offen, { schein: g.schein, zuege: g.zuege, t: Date.now() }]);
  try { const r = await api('ende', { schein: g.schein, zuege: g.zuege }); erledigt(g.schein); g.lohn = r.lohn; if (G === g) speicher(); zeigLohn(g); const i = g.leute.findIndex(p => p.me); if (WLP && i >= 0 && r.lohn[i]) WLP.reward(r.lohn[i]); }
  catch (e) { if (e.status === 400) { erledigt(g.schein); x('Für dieses Spiel gab es keine XP: ' + e.message + '.'); } else x('Kein Netz. Die Punkte werden später automatisch gutgeschrieben.'); }
}
const erledigt = sch => { const o = lade('mx_offen', []).filter(x => x.schein !== sch); merke('mx_offen', o.length ? o : null); };
async function nachreichen() { for (const o of lade('mx_offen', [])) { if (Date.now() - o.t > 23 * 36e5) { erledigt(o.schein); continue; } try { await api('ende', o); erledigt(o.schein); } catch (e) { if (e.status === 400) erledigt(o.schein); } } }

/* ---------- Handy: Schütteln, Bildschirm anlassen ---------- */
let letzt = 0, stoss = 0, hoert = false;
function bewegt(e) {
  const a = e.accelerationIncludingGravity; if (!a || a.x == null) return; const k = Math.abs(Math.hypot(a.x, a.y, a.z) - 9.81); if (k < 9) return;
  const t = Date.now(); stoss = t - letzt < 500 ? stoss + 1 : 1; letzt = t;
  if (stoss >= 3 && wurfBereit && E.schuettel && !document.querySelector('dialog[open]')) wirf(() => Date.now() - letzt < 380);
}
function sensor(frag) {
  // iPhones fragen nach Erlaubnis (nur nach einem Tippen). Ohne Erlaubnis kommen einfach keine Ereignisse.
  const D = window.DeviceMotionEvent; if (!D) return; if (!hoert) { hoert = true; addEventListener('devicemotion', bewegt); }
  if (frag && typeof D.requestPermission === 'function') try { D.requestPermission().catch(() => {}); } catch {}
}
let sperre = null; async function wach() { try { if (navigator.wakeLock && (!sperre || sperre.released)) sperre = await navigator.wakeLock.request('screen'); } catch {} }
document.addEventListener('visibilitychange', () => { if (!document.hidden && G && !G.fertig) wach(); });
addEventListener('resize', () => { if (G && !G.fertig) raum(); });
let gefragt = false; document.addEventListener('click', () => { if ((G || O) && !gefragt) { gefragt = true; klang.wecken(); if (E.schuettel) sensor(true); } });

/* ---------- Los ---------- */
(async () => {
  await Promise.race([Promise.all([document.fonts.load('20px "Alfa Slab One"', 'MÄX')]).catch(() => {}), warte(1500)]);
  S = bauSzene(); const g = lade('mx_spiel', null), l = lade('mx_lobby', null), h = (location.hash.match(/^#(\d{4})$/) || [])[1];
  if (h || l && Date.now() - l.t < 3 * 36e5) { const gleich = l && (!h || h === l.code); hero(); return betrete(h || l.code, gleich); }
  if (g && g.v === 1) try {
    delete g.holt; const t = spiele(g.leute.length, g.leben, g.start, g.zuege); G = g; s = t; if (g.fertig) return ende();
    spielbild(); if (s.wuerfel && (!s.ergebnis || !g.gezeigt)) S.verdeckt(s.wuerfel); else if (s.ansage && !s.ergebnis) S.verdeckt([wuerfle(), wuerfle()]); else S.offen([wuerfle(), wuerfle()], true); zeig(); return;
  } catch (e) { console.warn(e); }
  start();
})();
