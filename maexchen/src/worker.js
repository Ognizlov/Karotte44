// Mäxchen – der Worker liefert die Seite und öffnet Lobbys (tisch.js). Geht ein Handy rum, rechnet er fertige Spiele nach, bevor er XP und Münzen gutschreibt.
// Dafür merkt er sich nichts: Mitspieler-Karten und Spielscheine sind mit GAME_SECRET unterschrieben und liegen solange auf dem Handy.
import HTML from './index.html';
import SPIEL from './spiel.txt';
import SV from './spiel-version.js';
import PROFIL from './profil.txt';
import PV from './profil-version.js';
import { login, award } from './konto.js';
import { spiele, lohn, MIN_SPIELER, MAX_SPIELER, LEBEN } from './regeln.js';
export { Tisch } from './tisch.js';

const TAG = 864e5, te = new TextEncoder(), td = new TextDecoder();
const b64 = u => btoa(String.fromCharCode(...u)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const unb64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const schluessel = env => crypto.subtle.importKey('raw', te.encode('maexchen:' + env.GAME_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']);
async function unterschreibe(env, art, d) {
  const t = b64(te.encode(JSON.stringify({ ...d, art })));
  return t + '.' + b64(new Uint8Array(await crypto.subtle.sign('HMAC', await schluessel(env), te.encode(t))));
}
async function pruefe(env, art, s) {
  try {
    const [t, u] = String(s).split('.');
    if (!await crypto.subtle.verify('HMAC', await schluessel(env), unb64(u), te.encode(t))) return null;
    const d = JSON.parse(td.decode(unb64(t)));
    return d.art === art && Date.now() - d.t < TAG ? d : null;
  } catch { return null; }
}
const json = (d, status = 200) => new Response(JSON.stringify(d), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const js = t => new Response(t, { headers: { 'content-type': 'text/javascript; charset=utf-8', 'cache-control': 'public, max-age=31536000, immutable' } });

const API = {
  // Neue Lobby mit freiem 4-stelligem Code (1111 ist das Easter Egg)
  async neu(env) {
    for (let i = 0; i < 12; i++) {
      const code = String(1000 + crypto.getRandomValues(new Uint32Array(1))[0] % 9000); if (code === '1111') continue;
      if ((await env.TISCH.get(env.TISCH.idFromName(code)).fetch('https://do/neu?code=' + code)).ok) return json({ code });
    }
    return json({ fehler: 'Gerade sind alle Tische voll. Versuch es gleich nochmal.' }, 503);
  },
  // Anmeldung → Karte (24 Stunden gültig). Mit der Karte kann man nur XP bekommen, sonst nichts.
  async karte(env, { token }) {
    const a = await login(env, token);
    if (a.gone) return json({ fehler: 'Anmeldung abgelaufen. Bitte neu anmelden.', gone: true }, 401);
    if (a.down) return json({ fehler: 'Die Konten sind gerade nicht erreichbar. Versuch es gleich nochmal.' }, 503);
    return json({ karte: await unterschreibe(env, 'karte', { t: Date.now(), acc: a.id }), id: a.id, n: a.username, av: a.avatar, lv: a.level });
  },
  // Spielstart → Schein mit allen Mitspielern (null = Gast)
  async start(env, { karten, leben, start }) {
    if (!Array.isArray(karten) || karten.length < MIN_SPIELER || karten.length > MAX_SPIELER || !LEBEN.includes(leben) || !Number.isInteger(start) || start < 0 || start >= karten.length) return json({ fehler: 'Ungültig' }, 400);
    const a = [];
    for (const k of karten) { const d = k ? await pruefe(env, 'karte', k) : null; a.push(d && !a.includes(d.acc) ? d.acc : null); }
    return json({ schein: await unterschreibe(env, 'schein', { t: Date.now(), id: crypto.randomUUID(), a, leben, start }), dabei: a.map(Boolean) });
  },
  async ende(env, { schein, zuege }) {
    const g = await pruefe(env, 'schein', schein);
    if (!g || !Array.isArray(zuege) || zuege.length > 6000) return json({ fehler: 'Ungültig' }, 400);
    let s; try { s = spiele(g.a.length, g.leben, g.start, zuege); } catch { return json({ fehler: 'Ungültiges Spiel' }, 400); }
    // Schneller als 2,5 Sekunden pro Wurf spielt niemand
    if (Date.now() - g.t < s.zuege * (env.TEST ? 0 : 2500)) return json({ fehler: 'Zu schnell' }, 400);
    const r = lohn(s), rows = r.map((x, i) => ({ acc: g.a[i], ...x })).filter(x => x.acc && (x.xp || x.coins));
    const res = await award(env, 'maexchen', g.id, rows);
    return json({ lohn: g.a.map(acc => acc && res[acc] || null) });
  }
};

export default {
  async fetch(req, env) {
    const p = new URL(req.url).pathname;
    if (p === '/profil.js') return js(PROFIL);
    if (p === '/spiel.js') return js(SPIEL);
    const w = p.match(/^\/ws\/(\d{4})$/);
    if (w) return req.headers.get('Upgrade') === 'websocket' ? env.TISCH.get(env.TISCH.idFromName(w[1])).fetch(req) : new Response('WebSocket erwartet', { status: 426 });
    const m = p.match(/^\/api\/(neu|karte|start|ende)$/);
    if (m) {
      if (req.method !== 'POST') return json({ fehler: 'POST erwartet' }, 405);
      const t = await req.text(); let d;
      if (t.length > 200000) return json({ fehler: 'Zu groß' }, 413);
      try { d = JSON.parse(t); } catch { d = null; }
      return d && typeof d === 'object' ? API[m[1]](env, d) : json({ fehler: 'Ungültig' }, 400);
    }
    if (p !== '/') return new Response('Nicht gefunden', { status: 404 });
    return new Response(HTML.replace('__PV__', PV).replace('__SV__', SV), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' } });
  }
};
