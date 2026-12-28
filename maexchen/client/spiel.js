// Mäxchen – Oberfläche: Namen eintragen, dann wandert ein Handy um den Tisch. Ohne Anmeldung, alles bleibt auf dem Handy.
import { neu, zug, spiele, erlaubt, hatMax, naechster, lebt, name, istPasch, plaetze, wert, REIHE, MAX, MIN_SPIELER, MAX_SPIELER, LEBEN } from '../src/regeln.js';
import { szene } from './szene.js';
import { klang } from './ton.js';

const $ = id => document.getElementById(id), app = $('app');
const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const lade = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const merke = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch {} };
const uid = () => 'p' + Math.random().toString(36).slice(2, 9), warte = ms => new Promise(r => setTimeout(r, ms));
const wuerfle = () => { const u = new Uint8Array(1); do crypto.getRandomValues(u); while (u[0] >= 252); return u[0] % 6 + 1; };
const zufall = n => Math.floor(Math.random() * n), ziffern = w => [Math.floor(w / 10), w % 10], einz = (n, a, b) => n === 1 ? a : b;

/* ---------- Bilder ---------- */
const AUG = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] };
const w1 = v => `<svg class="w" viewBox="0 0 40 40" aria-hidden="true"><rect x="1.5" y="1.5" width="37" height="37" rx="9" fill="#f6e8c8" stroke="#b89a5e" stroke-width="1.5"/>${AUG[v].map(i => `<circle cx="${10 + i % 3 * 10}" cy="${10 + Math.floor(i / 3) * 10}" r="${v === 1 ? 6 : 3.9}" fill="${v === 1 ? '#c5281a' : '#1b120a'}"/>`).join('')}</svg>`;
const w2 = w => `<span class="w2" role="img" aria-label="${name(w)}">${ziffern(w).map(w1).join('')}</span>`;
const holz = (art = '') => art === 'aus' ? '<svg viewBox="0 0 12 72" aria-hidden="true"><path d="M4 72V44Q4 34 7 28L10 30Q8 36 8 44V72Z" fill="#3a2f27"/></svg>'
  : `<svg viewBox="0 0 12 72" class="${art}" aria-hidden="true"><rect class="holz" x="4" y="13" width="4" height="59" rx="1" fill="#dcb57c"/><ellipse class="kopfh" cx="6" cy="10" rx="4.6" ry="7" fill="#d93a24"/>${art === 'brennt' ? '<g class="flamme"><path d="M6 -30C16 -14 17 -4 6 10C-5 -4 -4 -14 6 -30Z" fill="#ff8a1f"/><path d="M6 -16C12 -7 12 0 6 8C0 0 0 -7 6 -16Z" fill="#ffe27a"/></g>' : ''}</svg>`;
const hoelzer = (n, von) => `<span class="hz" role="img" aria-label="${n} ${einz(n, 'Streichholz', 'Streichhölzer')}">${Array.from({ length: von }, (_, i) => `<svg viewBox="0 0 8 22" aria-hidden="true">${i < n ? '<rect x="2.6" y="5" width="2.8" height="17" rx=".8" fill="#e2bd86"/><ellipse cx="4" cy="4.6" rx="3.5" ry="4.4" fill="#e8412a"/>' : '<path d="M2.6 22V13Q2.6 9 5 6L6.6 7.4Q5.4 10 5.4 13V22Z" fill="#4a3d33"/>'}</svg>`).join('')}</span>`;
const AUGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
// Spielerbild: Anfangsbuchstabe auf einem Bierdeckel, Farbe fest aus dem Namen
const farbe = n => { let h = 7; for (const c of n.toLowerCase()) h = (h * 31 + c.codePointAt(0)) % 3600; return h / 10; };
const pfp = p => `<span class="av" style="--h:${farbe(p.n)}" aria-hidden="true"><i>${esc([...p.n][0].toUpperCase())}</i></span>`;
const REGELN = `<ol class="regeln"><li>Becher schütteln und <b>heimlich</b> druntergucken. Die höhere Zahl kommt zuerst: 5 und 4 sind 54.</li><li>Sag eine Zahl an. Sie muss <b>höher</b> sein als die davor. Lügen ist erlaubt.</li><li>Die nächste Person glaubt dir und würfelt selbst, oder deckt auf.</li><li>Gelogen? Du verlierst ein Streichholz. Stimmt es, verliert der Zweifler eins.</li><li><b>Mäxchen (21)</b> schlägt alles. Hast du es, tipp drauf: Die nächste Person verliert sofort ein Streichholz, ohne Aufdecken.</li><li>Über dem Sechser-Pasch liegt nur noch Mäxchen. Wer ihn glaubt und keins würfelt, verliert ein Streichholz.</li><li>Kein Streichholz mehr heißt raus. Wer zuletzt übrig ist, gewinnt.</li></ol>`;
const FOLGE = `<div class="folge" aria-label="Rangfolge">${REIHE.map(w => `<span class="${w === MAX ? 'm' : istPasch(w) ? 'p' : ''}">${w === MAX ? '21 Mäxchen' : w}</span>`).join('')}</div>`;

/* ---------- Szene (oder flacher Ersatz ohne WebGL) ---------- */
let S = null;
function ersatz() {
  document.documentElement.classList.add('kein3d'); const o = $('ohne3d'); let w = [2, 1]; const m = () => o.innerHTML = `<div class="w2">${w.map(w1).join('')}</div>`, zu = x => { o.classList.toggle('zu', x); o.classList.remove('hoch'); }; m();
  return { raender() {}, leer() { o.innerHTML = ''; zu(false); }, held() { w = [2, 1]; m(); zu(false); o.classList.add('hoch'); }, offen(a) { if (a) w = a; m(); zu(false); }, verdeckt(a) { w = a; m(); zu(true); }, async wurf(a, h) { zu(true); klang.klapper(); await warte(700); for (let i = 0; h && h() && i < 80; i++) { klang.klapper(); await warte(100); } if (a) w = a; m(); klang.knall(); }, guck(x) { zu(!x); }, async aufdecken(a) { w = a; m(); klang.trommel(); await warte(1000); zu(false); klang.auf(); } };
}
const bauSzene = () => { try { return szene($('buehne'), klang); } catch (e) { console.warn('ohne 3D', e); return ersatz(); } };

/* ---------- Zähler ---------- */
// Gemeinsamer Matchzähler aller Spiele (shared/zaehler.sql). Ohne Netz bleibt er still, das Spiel läuft trotzdem.
const zaehler = (fn, d = {}) => fetch('https://jesxspepthitsldnfrsd.supabase.co/rest/v1/rpc/' + fn, { method: 'POST', keepalive: true, headers: { apikey: 'sb_publishable_8YNxKYL-EutITPLPOlOdvg_U1t_5rFB', 'content-type': 'application/json' }, body: JSON.stringify(d) }).then(r => r.ok ? r.json() : null).catch(() => null);
async function zeigZahl() {
  const zeig = n => { const z = $('zahl'); if (z && n) z.innerHTML = `Schon <b>${n.toLocaleString('de-DE')}</b> ${einz(n, 'Match', 'Matches')} gespielt`; };
  zeig(lade('mx_zahl', 0)); await gemeldet; const d = await zaehler('wl_matches_zahl'); if (d && d.maexchen) { merke('mx_zahl', d.maexchen); zeig(d.maexchen); }
}
let gemeldet = null;
function melde() {   // ein Match zählt, sobald die erste Runde entschieden ist
  if (G.gemeldet || !s.ergebnis) return; G.gemeldet = 1; speicher();
  const u = [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join(''); gemeldet = zaehler('wl_match_handy', { p_game: 'maexchen', p_id: u });
}

/* ---------- Mitspieler ---------- */
let E = Object.assign({ leute: [], leben: 3, schuettel: true }, lade('mx_leute', {}));
E = { leute: E.leute.filter(p => p && p.n).map(p => ({ u: p.u, n: p.n })), leben: E.leben, schuettel: E.schuettel };
for (const k of ['mx_lobby', 'mx_offen', 'mx_key', 'mx_name', 'wl_account']) merke(k, null);   // Reste der früheren Fassung mit Accounts und Lobby
const sichere = () => merke('mx_leute', E);
const ZU = ['', '', 'zweit', 'dritt', 'viert', 'fünft', 'sechst', 'siebt', 'acht', 'neunt', 'zehnt', 'elft', 'zwölft'];
const vergeben = n => E.leute.some(p => p.n.toLowerCase() === n.toLowerCase());

/* ---------- Startseite ---------- */
let G = null, s = null, beschaeftigt = false;
const hero = () => { scrollTo(0, 0); S.held(); S.raender(26, innerHeight * .62 + 88, true); };
const leeren = () => { G = s = null; merke('mx_spiel', null); document.body.classList.remove('guckt'); };
function start() {
  leeren();
  app.innerHTML = `<main class="start"><div class="kopf"><h1>Mäxchen</h1><p>Zwei Würfel. Einer lügt.</p><p class="zahl" id="zahl"></p></div>
  <section class="blatt"><h2>Wer spielt mit?</h2><p class="leise klein">Tragt alle Namen ein, so wie ihr sitzt. Das Handy geht dann reihum.</p>
    <form class="dazu" id="dazu"><input type="text" id="nm" maxlength="14" placeholder="Name eingeben" aria-label="Name" autocomplete="off" autocapitalize="words" enterkeyhint="done"><button class="k kl">Dazu</button></form>
    <p class="fehler" id="lf" role="alert"></p>
    <ul class="leute" id="leute"></ul>
    <span class="lbl" id="lbL">Streichhölzer pro Person</span><div class="wahl" role="group" aria-labelledby="lbL">${LEBEN.map(l => `<button type="button" data-l="${l}">${hoelzer(l, l)}<span>${l}</span></button>`).join('')}</div>
    <label class="schalter"><input type="checkbox" id="sch"> Handy schütteln zum Würfeln</label>
    <button class="k" id="los" style="margin-top:18px"></button></section>
  <section class="blatt"><details><summary>So geht's</summary>${REGELN}<p class="lbl">Von klein nach groß</p>${FOLGE}</details></section></main>`;
  $('dazu').onsubmit = e => {
    e.preventDefault(); const n = $('nm').value.replace(/\s+/g, ' ').trim(); if (!n) return;
    if (vergeben(n)) return fehl(`„${n}“ sitzt schon am Tisch.`); if (E.leute.length >= MAX_SPIELER) return fehl(`Mehr als ${MAX_SPIELER} passen nicht an den Tisch.`);
    E.leute.push({ u: uid(), n }); $('nm').value = ''; fehl(''); klang.tipp(); sichere(); liste(); $('nm').focus();
  };
  $('sch').checked = E.schuettel; $('sch').onchange = e => { E.schuettel = e.target.checked; sichere(); };
  app.querySelectorAll('[data-l]').forEach(b => b.onclick = () => { E.leben = +b.dataset.l; klang.tipp(); sichere(); liste(); });
  $('los').onclick = neuesSpiel; liste(); hero(); zeigZahl();
}
const fehl = t => { const f = $('lf'); if (f) f.textContent = t; };
function liste() {
  const L = $('leute'); if (!L) return;
  L.innerHTML = E.leute.map((p, i) => `<li>${pfp(p)}<b>${esc(p.n)}</b><button class="ic" data-h="${i}" ${i ? '' : 'disabled'} aria-label="${esc(p.n)} einen Platz nach oben">↑</button><button class="ic" data-x="${i}" aria-label="${esc(p.n)} entfernen">✕</button></li>`).join('');
  L.querySelectorAll('[data-h]').forEach(b => b.onclick = () => { const i = +b.dataset.h; [E.leute[i - 1], E.leute[i]] = [E.leute[i], E.leute[i - 1]]; klang.tipp(); sichere(); liste(); });
  L.querySelectorAll('[data-x]').forEach(b => b.onclick = () => { E.leute.splice(+b.dataset.x, 1); klang.tipp(); sichere(); liste(); });
  app.querySelectorAll('[data-l]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.l === E.leben));
  const n = E.leute.length, l = $('los'); l.disabled = n < MIN_SPIELER; l.textContent = n < MIN_SPIELER ? (n ? 'Noch eine Person fehlt' : 'Mindestens zwei Namen eintragen') : `Los geht's zu ${ZU[n]}`;
}

/* ---------- Spiel ---------- */
const P = i => G.leute[i], N = i => esc(P(i).n);
const speicher = () => merke('mx_spiel', G);
function zieh(z) { zug(s, z); G.zuege.push(z); speicher(); melde(); }
function neuesSpiel() {
  if (E.leute.length < MIN_SPIELER) return;
  klang.wecken(); wach(); if (E.schuettel) sensor(true);
  G = { v: 1, leute: E.leute.map(p => ({ ...p })), leben: E.leben, start: zufall(E.leute.length), zuege: [], halter: -1, gezeigt: true }; s = neu(G.leute.length, G.leben, G.start);
  speicher(); S.offen([wuerfle(), wuerfle()]); spielbild(); zeig();
}
function spielbild() {
  app.innerHTML = `<div class="spiel"><header class="oben"><div class="z"><span id="rd"></span><button class="ic" id="mn" aria-label="Menü"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button></div><div class="tafel" id="tafel"></div></header><section class="pult" id="pult" aria-live="polite"></section></div>`;
  scrollTo(0, 0); $('mn').onclick = menue; $('buehne').oncontextmenu = e => e.preventDefault(); tafel();
}
function tafel(leben) {
  const T = $('tafel'); if (!T) return; $('rd').textContent = 'Runde ' + s.runde;
  T.innerHTML = G.leute.map((p, i) => { const l = leben && leben[0] === i ? leben[1] : s.p[i].leben; return `<div class="sp ${i === s.dran && s.ph !== 'ergebnis' && s.ph !== 'ende' ? 'dran' : ''} ${l ? '' : 'raus'}">${pfp(p)}<b>${esc(p.n)}</b>${hoelzer(l, s.leben)}</div>`; }).join('');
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
  if (!G) return; tafel(); wurfBereit = false; document.body.classList.remove('guckt'); const d = s.dran;
  if (s.ph === 'wurf') {
    if (G.halter !== d) {
      pult(`${wer(d, `Handy an ${N(d)}`, s.zuege ? `${N(d)} fängt die Runde an` : 'Ausgelost: fängt an')}<button class="k rein" id="da">Ich bin ${N(d)}</button>`);
      $('da').onclick = () => { G.halter = d; speicher(); klang.tipp(); zeig(); }; return;
    }
    pult(`<h2>${N(d)}, du würfelst</h2><p class="mitte leise">${s.ansage ? s.ansage.wert === 66 ? 'Jetzt hilft dir nur noch <b style="color:var(--messing)">Mäxchen</b>.' : `Du musst mehr ansagen als <b style="color:var(--messing)">${name(s.ansage.wert)}</b>.` : 'Neue Runde, du darfst alles ansagen.'}</p><button class="k rein guck" id="wf">Halten und schütteln</button>`);
    wurfBereit = true; let h = false; halten($('wf'), () => { h = true; wirf(() => h); }, () => h = false); return;
  }
  if (s.ph === 'ansage') return ansage();
  if (s.ph === 'glauben') {
    const a = s.ansage, v = N(a.von); geguckt = false; gewaehlt = null;
    pult(`${wer(d, `Handy an ${N(d)}`, `${v} sagt:`)}<div class="ansage rein">${w2(a.wert)}<span class="gr">${name(a.wert)}</span></div>${a.wert === 66 ? '<p class="mitte leise klein">Höher geht nur noch Mäxchen. Wenn du das glaubst, musst du eins würfeln.</p>' : ''}<div class="reihe"><button class="k leer" id="gl">Glaub ich</button><button class="k rot" id="lu">Lüge! Aufdecken</button></div>`);
    const k = [$('gl'), $('lu')]; k.forEach(b => b.disabled = true); setTimeout(() => k.forEach(b => b.disabled = false), 700);
    $('gl').onclick = () => { if (beschaeftigt) return; G.halter = d; klang.tipp(); zieh(['g']); zeig(); };
    $('lu').onclick = () => { if (beschaeftigt) return; G.halter = d; G.gezeigt = false; zieh(['z']); enthuellen(); }; return;
  }
  G.gezeigt ? ergebnis() : enthuellen();
}
async function wirf(h) {
  if (beschaeftigt || s.ph !== 'wurf' || G.halter !== s.dran) return; beschaeftigt = true; wurfBereit = false;
  const g = G; zieh(['w', wuerfle(), wuerfle()]); geguckt = false; gewaehlt = null;   // steht sofort fest, Neuladen bringt also nichts
  klang.wecken(); $('pult').firstElementChild.textContent = 'Los, kräftig!'; await S.wurf(s.wuerfel, h); beschaeftigt = false; if (G === g) zeig();
}
function ansage() {
  const d = s.dran, W = erlaubt(s), mx = hatMax(s), gk = t => `<button class="k ${geguckt ? 'leer' : ''} guck" id="gu">${AUGE}${t}</button>`;
  if (!geguckt) pult(`<h2>Heimlich gucken</h2><p class="mitte leise">Dreh das Handy zu dir und halte den Knopf.</p><div class="gk rein">${gk('Halten und gucken')}</div><button class="txt" id="bl">${W.length ? 'Ohne Gucken ansagen' : 'Weiter ohne Gucken'}</button>`);
  else {
    const zeigen = mx ? `<button class="k mxk" id="mx">${w2(MAX)}<span>Mäxchen!<small>${N(naechster(s, d))} verliert ein Streichholz</small></span></button>` : '';
    if (!W.length) pult(`${mx ? zeigen : '<h2>Kein Mäxchen</h2><p class="mitte leise">Über dem Sechser-Pasch hätte nur Mäxchen geholfen.</p>'}<div class="reihe gk">${gk('Gucken')}${mx ? '' : '<button class="k rot" id="vl">Streichholz abgeben</button>'}</div>`);
    else pult(`${zeigen}<div class="mitte"><h2 style="font-size:24px">${mx ? 'Oder sag was anderes' : 'Was sagst du an?'}</h2>${s.ansage ? `<p class="leise klein">Höher als ${name(s.ansage.wert)}. Lügen erlaubt.</p>` : '<p class="leise klein">Alles ist möglich. Lügen erlaubt.</p>'}</div>
    <div class="werte" id="wt">${W.map(w => `<button class="${istPasch(w) ? 'p' : ''}" data-w="${w}" aria-pressed="${w === gewaehlt}" aria-label="${name(w)}">${w}</button>`).join('')}</div>
    <div class="reihe gk">${gk('Gucken')}<button class="k" id="ok" ${gewaehlt ? '' : 'disabled'}>${gewaehlt ? 'Sag ' + name(gewaehlt) : 'Wähle'}</button></div>`);
  }
  if ($('mx')) $('mx').onclick = () => direkt('m'); if ($('vl')) $('vl').onclick = () => direkt('v');
  halten($('gu'), () => { document.body.classList.add('guckt'); S.guck(true); raum(); }, () => { document.body.classList.remove('guckt'); S.guck(false); if (!geguckt) { geguckt = true; setTimeout(() => G && s.ph === 'ansage' && ansage(), 260); } else raum(); });
  if ($('bl')) $('bl').onclick = () => { geguckt = true; ansage(); };
  if ($('wt')) $('wt').querySelectorAll('button').forEach(b => b.onclick = () => { gewaehlt = +b.dataset.w; klang.tipp(); $('wt').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('ok').disabled = false; $('ok').textContent = 'Sag ' + name(gewaehlt); });
  if ($('ok')) $('ok').onclick = () => { if (!gewaehlt) return; S.guck(false); klang.schieb(); zieh(['a', gewaehlt]); zeig(); };
}
// Mäxchen gezeigt oder nach dem Sechser-Pasch gescheitert: kein Aufdecken, das Streichholz brennt sofort
function direkt(z) {
  if (beschaeftigt || s.ph !== 'ansage') return; S.guck(false); document.body.classList.remove('guckt'); G.gezeigt = true; zieh([z]); const e = s.ergebnis;
  tafel([e.verlierer, e.vorher]); S.offen(e.wuerfel); if (z === 'm') { klang.gold(); if (S.funken) S.funken(); } ergebnis(true);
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
    : e.art === 'maex' ? ['Mäxchen!', 'w', `${b} hat Mäxchen gewürfelt.`] : ['Daneben!', 'l', `Über dem Sechser-Pasch hilft nur Mäxchen. Es war ${echt}.`];
  pult(`<h2 class="gr urteil rein u${t[1]}">${t[0]}</h2><p class="mitte">${t[2]}</p><div class="brand"><span class="hz gross">${Array.from({ length: s.leben }, (_, i) => holz(i < s.p[e.verlierer].leben ? '' : i < e.vorher ? (frisch ? 'brennt' : 'aus') : 'aus')).join('')}</span></div>
    <p class="mitte"><b>${v}</b> ${aus ? `verliert ${n} und ist <b style="color:#ff8a72">raus</b>.` : `verliert ${n}.`}</p><button class="k" id="wt2">${s.ph === 'ende' ? 'Zur Siegerehrung' : 'Nächste Runde'}</button>`);
  if (frisch) { if (e.art !== 'maex') (e.art === 'wahr' ? klang.wahr : klang.luege)(); setTimeout(klang.flamme, 420); } setTimeout(() => G && s.ergebnis === e && tafel(), frisch ? 900 : 0);
  $('wt2').onclick = () => { if (s.ph === 'ende') return ende(true); const w = e.wuerfel; zieh(['n']); klang.tipp(); S.offen(w); zeig(); };
}

/* ---------- Menü ---------- */
function menue() {
  const m = $('menIn'); m.innerHTML = `<button class="k leer kl" id="mT" style="width:100%"></button><details><summary>Regeln</summary>${REGELN}${FOLGE}</details><button class="k rot kl" id="mE" style="width:100%">Spiel beenden</button><button class="k" id="mW">Weiterspielen</button>`;
  const t = () => $('mT').textContent = klang.an ? 'Ton ist an' : 'Ton ist aus'; t(); $('mT').onclick = () => { klang.an = !klang.an; t(); }; $('mW').onclick = () => $('menue').close();
  let sicher = false; $('mE').onclick = () => { if (!sicher) { sicher = true; $('mE').textContent = 'Wirklich beenden?'; return; } $('menue').close(); if (s.runde === 1 && !s.ergebnis) start(); else { G.abbruch = 1; ende(); } };
  $('menue').showModal();
}
$('menue').addEventListener('click', e => { if (e.target === $('menue')) $('menue').close(); });

/* ---------- Ende ---------- */
function ende(feier) {
  G.fertig = 1; speicher(); const pl = plaetze(s), ord = pl.map((_, i) => i).sort((a, b) => pl[a] - pl[b]), w = ord[0], best = (f, min = 1) => { let b = -1, v = min - 1; s.p.forEach((p, i) => { const x = f(p); if (x > v) { v = x; b = i; } }); return b < 0 ? null : [b, v]; };
  const T = [], tt = (r, t, f) => { if (r) T.push(`<div>${pfp(P(r[0]))}<span><strong>${t}: ${N(r[0])}</strong><span class="leise klein">${f(r[1])}</span></span></div>`); };
  tt(best(p => p.geblufft), 'Pokerface', n => `${n} ${einz(n, 'Lüge ist', 'Lügen sind')} durchgegangen`); tt(best(p => p.erwischt), 'Lügendetektor', n => `${n} ${einz(n, 'Lüge', 'Lügen')} entlarvt`); tt(best(p => p.ertappt, 2), 'Schlechtester Lügner', n => `${n}-mal erwischt`); tt(best(p => p.max), 'Mäxchen-Magnet', n => `${n}-mal wirklich Mäxchen gewürfelt`);
  document.body.classList.remove('guckt');
  app.innerHTML = `<main class="ende"><div class="sieger">${G.abbruch ? '<h1>Zwischenstand</h1>' : `${pfp(P(w))}<h1>${N(w)} gewinnt</h1>`}<p class="leise" style="font-weight:700;margin-top:8px">${s.runde} ${einz(s.runde, 'Runde', 'Runden')}, ${s.zuege} Würfe</p></div>
  <section class="blatt"><h2>Endstand</h2><ol class="platz">${ord.map(i => `<li><span class="nr">${pl[i]}</span>${pfp(P(i))}<div><b>${N(i)}</b><small>${s.p[i].erwischt} entlarvt, ${s.p[i].geblufft} geblufft</small></div>${hoelzer(s.p[i].leben, s.leben)}</li>`).join('')}</ol></section>
  ${T.length ? `<section class="blatt"><h2>Titel des Abends</h2><div class="titel">${T.join('')}</div></section>` : ''}
  <div class="reihe" style="margin-top:18px"><button class="k" id="nm2">Nochmal</button><button class="k leer" id="zr">Namen ändern</button></div></main>`;
  scrollTo(0, 0); S.leer(); S.raender(0, innerHeight * .5); if (feier && !G.abbruch) { klang.sieg(); if (S.funken) { S.funken(); setTimeout(S.funken, 700); } }
  $('nm2').onclick = neuesSpiel; $('zr').onclick = start;
}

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
let gefragt = false; document.addEventListener('click', () => { if (G && !gefragt) { gefragt = true; klang.wecken(); if (E.schuettel) sensor(true); } });

/* ---------- Los ---------- */
(async () => {
  await Promise.race([Promise.all([document.fonts.load('20px "Alfa Slab One"', 'MÄX')]).catch(() => {}), warte(1500)]);
  S = bauSzene(); const g = lade('mx_spiel', null);
  if (g && g.v === 1) try {
    const t = spiele(g.leute.length, g.leben, g.start, g.zuege); G = g; s = t; if (g.fertig) return ende();
    spielbild(); if (s.wuerfel && (!s.ergebnis || !g.gezeigt)) S.verdeckt(s.wuerfel); else if (s.ansage && !s.ergebnis) S.verdeckt([wuerfle(), wuerfle()]); else S.offen([wuerfle(), wuerfle()], true); zeig(); return;
  } catch (e) { console.warn(e); }
  start();
})();
