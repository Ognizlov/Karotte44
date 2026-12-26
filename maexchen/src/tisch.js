// Lobby: ein Durable Object je 4-stelligem Code. Der Server würfelt und verrät einen Wurf nur dem Handy, das gewürfelt hat.
import { DurableObject } from 'cloudflare:workers';
import { login, award } from './konto.js';
import { neu, zug, verlaesst, lebt, lohn, LEBEN, MIN_SPIELER, MAX_SPIELER } from './regeln.js';

const STUNDE = 36e5, WEITER = 12000, WEG = 12000;
const sauber = (t, n) => String(t || '').replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
const wuerfle = () => { const u = new Uint8Array(1); do crypto.getRandomValues(u); while (u[0] >= 252); return u[0] % 6 + 1; };

export class Tisch extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.s = null; this.av = {};   // av: Spieler-ID → Profilbild (getrennt vom Spielstand, weil Fotos groß sind)
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
    ctx.blockConcurrencyWhile(async () => { this.s = await ctx.storage.get('s') || null; for (const [k, v] of await ctx.storage.list({ prefix: 'av:' })) this.av[k.slice(3)] = v; });
  }
  async fetch(req) {
    const u = new URL(req.url);
    if (u.pathname === '/neu') {
      if (this.s && (this.da().size || Date.now() - this.s.at < STUNDE)) return new Response('belegt', { status: 409 });
      await this.ctx.storage.deleteAll(); this.av = {};
      this.s = { code: u.searchParams.get('code'), at: Date.now(), host: null, leben: 3, naechste: 1, leute: [], spiel: null }; await this.sichern(); return new Response('ok');
    }
    const [client, server] = Object.values(new WebSocketPair()); this.ctx.acceptWebSocket(server); server.serializeAttachment({});
    return new Response(null, { status: 101, webSocket: client });
  }

  /* ---------- Wer ist da ---------- */
  id(ws) { return ws.deserializeAttachment()?.id; }
  da(ohne) { const m = new Set(); for (const w of this.ctx.getWebSockets()) if (w !== ohne && w.readyState === 1 && this.id(w)) m.add(this.id(w)); return m; }
  // Ist der Host gerade nicht verbunden, vertritt ihn die erste Person, die da ist
  chef(da = this.da()) { const s = this.s; return da.has(s.host) ? s.host : (s.leute.find(p => da.has(p.id)) || {}).id || s.host; }
  an(ws, m) { try { ws.send(JSON.stringify(m)); } catch {} }
  anAlle(m) { for (const w of this.ctx.getWebSockets()) if (this.id(w)) this.an(w, m); }
  fehler(ws, code) { this.an(ws, { t: 'fehler', code }); try { ws.close(1000, code); } catch {} }

  // Was eine Person sehen darf: fremde Würfel und gelungene Bluffs bleiben bis zum Aufdecken bzw. Spielende geheim
  sicht(id, da) {
    const s = this.s, S = s.spiel, o = { code: s.code, ich: id, host: this.chef(da), leben: s.leben, leute: s.leute.map(p => ({ id: p.id, n: p.n, ac: p.acc ? 1 : 0, lv: p.lv || 0, on: da.has(p.id) })), spiel: null };
    if (S) {
      const { wuerfel, p, ...g } = S.g, offen = g.ph === 'ergebnis' || g.ph === 'ende', dran = S.wer[g.dran].id === id;
      o.spiel = { id: S.id, nr: S.nr, zug: S.zug, abbruch: S.abbruch, fertig: S.fertig, lohn: S.lohn, wer: S.wer.map(({ id, n }) => ({ id, n })),
        g: { ...g, p: S.fertig ? p : p.map(x => ({ leben: x.leben })), wuerfel: offen || g.ph === 'ansage' && dran ? wuerfel : null } };
    }
    return o;
  }
  verteile(ohne) { const da = this.da(ohne); for (const w of this.ctx.getWebSockets()) { const id = w !== ohne && this.id(w); if (id) this.an(w, { t: 's', s: this.sicht(id, da) }); } }
  async sichern() {
    const s = this.s; s.at = Date.now(); await this.ctx.storage.put('s', s);
    await this.ctx.storage.setAlarm(s.spiel && s.spiel.bis ? s.spiel.bis : Date.now() + 3 * STUNDE);
  }
  async fertig(ohne) { await this.sichern(); this.verteile(ohne); }
  async alarm() {
    const s = this.s, S = s && s.spiel; if (!s) return;
    if (S && S.bis) { if (Date.now() < S.bis - 50) return this.ctx.storage.setAlarm(S.bis); if (S.g.ph === 'ergebnis' && !S.fertig) { this.mach(['n']); return this.fertig(); } S.bis = 0; }
    if (Date.now() - s.at > 2.9 * STUNDE && !this.da().size) { this.s = null; this.av = {}; return this.ctx.storage.deleteAll(); }
    await this.ctx.storage.setAlarm(Date.now() + 3 * STUNDE);
  }

  /* ---------- Nachrichten ---------- */
  async webSocketMessage(ws, roh) {
    if (typeof roh !== 'string' || roh.length > 2000) return; let m; try { m = JSON.parse(roh); } catch { return; } if (!m || typeof m !== 'object') return;
    if (!this.s) return this.fehler(ws, 'weg');
    if (m.t === 'da') return this.hallo(ws, m);
    const id = this.id(ws), s = this.s, p = s.leute.find(x => x.id === id), S = s.spiel; if (!p) return;
    const chef = this.chef() === id, laeuft = S && !S.fertig, g = laeuft && S.g, platz = S ? S.wer.findIndex(w => w.id === id) : -1, dran = g && g.dran === platz;
    switch (m.t) {
      case 'leben': if (!chef || laeuft || !LEBEN.includes(m.v)) return; s.leben = m.v; break;
      case 'hoch': { const i = s.leute.findIndex(x => x.id === m.id); if (!chef || laeuft || i < 1) return; [s.leute[i - 1], s.leute[i]] = [s.leute[i], s.leute[i - 1]]; break; }
      case 'start': if (!chef || laeuft || !this.start()) return; break;
      case 'lobby': if (!chef || laeuft) return; s.spiel = null; break;
      case 'ende': if (!chef || !laeuft) return; S.abbruch = true; this.schluss(); break;
      case 'raus': if (!chef || m.id === id || !s.leute.some(x => x.id === m.id)) return; this.entferne(m.id, 'raus'); break;
      case 'geh': this.entferne(id); break;
      case 'ohne': { const w = laeuft && S.wer[g.dran], q = w && s.leute.find(x => x.id === w.id); if (!w || g.ph === 'ergebnis' || this.da().has(w.id) || q && Date.now() - (q.weg || 0) < WEG) return; verlaesst(g, g.dran); this.nach('x'); break; }
      case 'w': if (!dran || g.ph !== 'wurf') return; this.mach(['w', wuerfle(), wuerfle()]); break;
      case 'a': if (!dran || g.ph !== 'ansage' || !this.mach(['a', m.w])) return; break;
      case 'g': case 'z': if (!dran || g.ph !== 'glauben') return; this.mach([m.t]); break;
      case 'n': if (!g || g.ph !== 'ergebnis' || !(chef || g.ergebnis.verlierer === platz)) return; this.mach(['n']); break;
      default: return;
    }
    await this.fertig();
  }
  async webSocketClose(ws) { await this.tschuess(ws); }
  async webSocketError(ws) { await this.tschuess(ws); }
  async tschuess(ws) { const id = this.id(ws), p = this.s && this.s.leute.find(x => x.id === id); if (!p || this.da(ws).has(id)) return; p.weg = Date.now(); await this.fertig(ws); }

  async hallo(ws, m) {
    const key = sauber(m.key, 60); if (key.length < 16) return this.fehler(ws, 'weg');
    let acc = null;
    if (m.tok) { const a = await login(this.env, m.tok); if (a.gone) return this.an(ws, { t: 'login' }); if (a.id) acc = a; else if (!this.s?.leute.some(p => p.key === key)) return this.fehler(ws, 'konto'); }
    const s = this.s; if (!s) return this.fehler(ws, 'weg');
    // Gleicher Account auf einem zweiten Gerät übernimmt den Platz
    let p = acc && s.leute.find(x => x.acc === acc.id) || s.leute.find(x => x.key === key); const n = acc ? acc.username : sauber(m.n, 14);
    if (p && acc && p.acc && p.acc !== acc.id) p = null;
    if (!p) {
      if (!n) return this.an(ws, { t: 'name' });
      if (s.leute.length >= MAX_SPIELER) return this.fehler(ws, 'voll');
      for (const x of s.leute) if (x.key === key) x.key = '';
      p = { id: 's' + s.naechste++, key, n: this.frei(n), acc: null }; s.leute.push(p); if (!s.leute.some(x => x.id === s.host)) s.host = p.id;
    }
    p.key = key; p.weg = 0;
    if (acc) { p.acc = acc.id; p.lv = acc.level; if (p.n !== n) p.n = this.frei(n, p); const w = s.spiel && !s.spiel.fertig && s.spiel.wer.find(x => x.id === p.id); if (w) { w.acc = acc.id; w.n = p.n; } }
    ws.serializeAttachment({ id: p.id });
    this.an(ws, { t: 'av', m: this.av });
    if (acc && (this.av[p.id] || null) !== (acc.avatar || null)) { if (acc.avatar) { this.av[p.id] = acc.avatar; await this.ctx.storage.put('av:' + p.id, acc.avatar); } else { delete this.av[p.id]; await this.ctx.storage.delete('av:' + p.id); } this.anAlle({ t: 'av', m: { [p.id]: acc.avatar || null } }); }
    await this.fertig();
  }
  frei(n, ich) { const b = x => this.s.leute.some(p => p !== ich && p.n.toLowerCase() === x.toLowerCase()); let k = n; for (let i = 2; b(k); i++) k = n + ' ' + i; return k; }
  entferne(id, code) {
    const s = this.s, S = s.spiel;
    for (const w of this.ctx.getWebSockets()) if (this.id(w) === id) { w.serializeAttachment({}); if (code) this.fehler(w, code); else try { w.close(1000, 'geh'); } catch {} }
    s.leute = s.leute.filter(p => p.id !== id); if (s.host === id) s.host = this.chef() || (s.leute[0] || {}).id || null;
    if (S && !S.fertig) { const i = S.wer.findIndex(w => w.id === id); if (i >= 0 && lebt(S.g, i)) { verlaesst(S.g, i); this.nach('x'); } }
    if (!s.leute.some(p => p.id === s.host)) s.host = (s.leute[0] || {}).id || null;
  }

  /* ---------- Spiel ---------- */
  start() {
    const s = this.s, da = this.da(), wer = s.leute.filter(p => da.has(p.id)); if (wer.length < MIN_SPIELER) return false;
    s.spiel = { id: crypto.randomUUID(), t: Date.now(), nr: 0, zug: null, wer: wer.map(p => ({ id: p.id, n: p.n, acc: p.acc })), g: neu(wer.length, s.leben, Math.floor(Math.random() * wer.length)), bis: 0, fertig: false, abbruch: false, lohn: null };
    return true;
  }
  mach(z) { try { zug(this.s.spiel.g, z); } catch { return false; } this.nach(z[0]); return true; }
  nach(art) { const S = this.s.spiel; S.nr++; S.zug = art; S.bis = S.g.ph === 'ergebnis' ? (art === 'x' && S.bis || Date.now() + WEITER) : 0; if (S.g.ph === 'ende') this.schluss(); }
  schluss() {
    const s = this.s, S = s.spiel; if (S.fertig) return; S.fertig = true; S.bis = 0;
    // Schneller als 2,5 Sekunden pro Wurf spielt niemand
    if (Date.now() - S.t < S.g.zuege * (this.env.TEST ? 0 : 2500)) return;
    this.ctx.waitUntil((async () => {
      const r = lohn(S.g), res = await award(this.env, 'maexchen', S.id, r.map((x, i) => ({ acc: S.wer[i].acc, ...x })).filter(x => x.acc && (x.xp || x.coins)));
      S.lohn = S.wer.map(w => { const x = w.acc && res[w.acc]; return x ? { gain_xp: x.gain_xp, gain_coins: x.gain_coins, bonus: x.bonus, level: x.level, from: x.from } : null; });
      S.wer.forEach(w => { const x = w.acc && res[w.acc], p = s.leute.find(q => q.id === w.id); if (!x) return; if (p) p.lv = x.level; for (const c of this.ctx.getWebSockets()) if (this.id(c) === w.id) this.an(c, { t: 'xp', id: S.id, r: x }); });
      if (this.s === s) await this.fertig();
    })());
  }
}
