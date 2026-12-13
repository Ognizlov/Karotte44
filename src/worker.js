// Falsche Frage – Worker liefert die Seite aus, ein Durable Object pro Lobby (4-stelliger Code) hält den Spielzustand.
import { DurableObject } from 'cloudflare:workers';
import HTML from './index.html';
import { MODES } from './questions.js';

const MAX_PLAYERS = 20;
const STALE_MS = 12 * 3600 * 1000;
const maxImp = n => Math.max(1, Math.floor((n - 1) / 2));
const rnd = n => Math.floor(Math.random() * n);
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const clean = (v, max) => typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, max) : '';

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === '/questions.js') {
      return new Response('window.MODES_DATA=' + JSON.stringify(MODES) + ';', {
        headers: { 'content-type': 'text/javascript; charset=utf-8', 'cache-control': 'no-cache' }
      });
    }
    const m = url.pathname.match(/^\/ws\/(\d{4})$/);
    if (m) {
      if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket erwartet', { status: 426 });
      return env.LOBBY.get(env.LOBBY.idFromName(m[1])).fetch(req);
    }
    return new Response(HTML, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' } });
  }
};

export class Lobby extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.s = null;
    ctx.blockConcurrencyWhile(async () => { this.s = (await ctx.storage.get('s')) || null; });
  }

  async fetch(req) {
    const code = new URL(req.url).pathname.slice(4);
    const [client, server] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(server);
    server.serializeAttachment({ code });
    return new Response(null, { status: 101, webSocket: client });
  }

  idOf(ws) { return ws.deserializeAttachment()?.id; }

  onlineIds(except) {
    const set = new Set();
    for (const w of this.ctx.getWebSockets()) {
      if (w === except) continue;
      const id = this.idOf(w);
      if (id) set.add(id);
    }
    return set;
  }

  fail(ws, code) {
    try { ws.send(JSON.stringify({ t: 'error', code })); ws.close(1000, code); } catch (e) {}
  }

  async commit(except) {
    if (this.s) { this.s.at = Date.now(); await this.ctx.storage.put('s', this.s); }
    else await this.ctx.storage.deleteAll();
    this.broadcast(except);
  }

  broadcast(except) {
    if (!this.s) return;
    const on = this.onlineIds(except);
    for (const w of this.ctx.getWebSockets()) {
      if (w === except) continue;
      const id = this.idOf(w);
      if (!id) continue;
      try { w.send(JSON.stringify(this.view(id, on))); } catch (e) {}
    }
  }

  async webSocketMessage(ws, raw) {
    let m;
    try { m = JSON.parse(raw); } catch (e) { return; }
    if (!m || typeof m.t !== 'string') return;
    if (m.t === 'hello') return this.hello(ws, m);
    const s = this.s, id = this.idOf(ws);
    if (!s || !id || !s.players.some(p => p.id === id)) return;
    const host = s.hostId === id, r = s.round;

    switch (m.t) {
      case 'settings':
        if (!host || s.phase !== 'lobby') return;
        if (MODES[m.mode]) s.mode = m.mode;
        if (m.imp === 'r') s.imp = 'r';
        else if (Number.isInteger(m.imp) && m.imp >= 1 && m.imp <= 10) s.imp = m.imp;
        break;
      case 'start':
        if (!host || s.phase !== 'lobby' || !this.newRound()) return;
        break;
      case 'next':
        if (!host || s.phase !== 'result' || !this.newRound()) return;
        break;
      case 'answer': {
        if (s.phase !== 'answer' || !r.parts.includes(id)) return;
        const text = clean(m.text, 40);
        if (!text) return;
        r.answers[id] = text;
        if (r.parts.every(p => p in r.answers)) s.phase = 'vote';
        break;
      }
      case 'reveal':
        if (!host || s.phase !== 'answer') return;
        s.phase = 'vote';
        break;
      case 'vote':
        if (s.phase !== 'vote' || !r.parts.includes(id) || !r.parts.includes(m.target) || m.target === id) return;
        r.votes[id] = m.target;
        break;
      case 'resolve':
        if (!host || s.phase !== 'vote') return;
        this.resolve();
        break;
      case 'lobby':
        if (!host || s.phase === 'lobby') return;
        s.phase = 'lobby';
        s.round = null;
        s.players = s.players.filter(p => !p.left);
        break;
      case 'kick': {
        if (!host || m.target === id) return;
        if (r && s.phase !== 'lobby' && r.parts.includes(m.target)) { const p = s.players.find(p => p.id === m.target); if (p) p.left = true; }
        else s.players = s.players.filter(p => p.id !== m.target);
        for (const w of this.ctx.getWebSockets()) if (this.idOf(w) === m.target) this.fail(w, 'kicked');
        break;
      }
      case 'claim':
        if (this.onlineIds().has(s.hostId)) return;
        s.hostId = id;
        break;
      case 'leave': {
        const p = s.players.find(p => p.id === id);
        if (r && s.phase !== 'lobby' && r.parts.includes(id)) p.left = true;
        else s.players = s.players.filter(p => p.id !== id);
        if (host) {
          const on = this.onlineIds(ws);
          const next = s.players.find(p => !p.left && on.has(p.id)) || s.players.find(p => !p.left);
          if (next) s.hostId = next.id;
        }
        if (!s.players.some(p => !p.left)) this.s = null;
        ws.serializeAttachment({});
        try { ws.close(1000, 'left'); } catch (e) {}
        await this.commit(ws);
        return;
      }
      default:
        return;
    }
    await this.commit();
  }

  async hello(ws, m) {
    const id = clean(m.id, 64), name = clean(m.name, 18);
    const att = ws.deserializeAttachment() || {};
    if (!id || !name) return this.fail(ws, 'badname');
    let s = this.s;
    if (s && Date.now() - (s.at || 0) > STALE_MS && !this.onlineIds(ws).size) s = this.s = null;

    if (m.create) {
      const others = this.onlineIds(ws);
      others.delete(id);
      if (s && others.size) return this.fail(ws, 'taken');
      this.s = { code: att.code, hostId: id, phase: 'lobby', mode: 'klassisch', imp: 'r', players: [{ id, name, score: 0 }], roundNo: 0, used: {}, round: null };
    } else {
      if (!s) return this.fail(ws, 'notfound');
      const p = s.players.find(p => p.id === id);
      if (p) p.left = false;
      else {
        if (s.players.some(p => p.name.toLowerCase() === name.toLowerCase())) return this.fail(ws, 'name');
        if (s.players.length >= MAX_PLAYERS) return this.fail(ws, 'full');
        s.players.push({ id, name, score: 0 });
      }
    }
    ws.serializeAttachment({ code: att.code, id });
    await this.commit();
  }

  newRound() {
    const s = this.s, on = this.onlineIds();
    s.players = s.players.filter(p => !p.left);
    const parts = s.players.filter(p => on.has(p.id)).map(p => p.id);
    if (parts.length < 3) return false;
    const mx = maxImp(parts.length);
    const k = s.imp === 'r' ? 1 + rnd(mx) : Math.min(s.imp, mx);
    const list = MODES[s.mode].pairs, u = s.used[s.mode] = s.used[s.mode] || [];
    if (u.length >= list.length) u.length = 0;
    let i;
    do { i = rnd(list.length); } while (u.includes(i));
    u.push(i);
    s.roundNo++;
    s.round = { no: s.roundNo, mode: s.mode, pair: i, parts, imps: shuffle([...parts]).slice(0, k), fixed: s.imp !== 'r', answers: {}, votes: {}, starter: parts[rnd(parts.length)] };
    s.phase = 'answer';
    return true;
  }

  resolve() {
    const s = this.s, r = s.round;
    const counts = {};
    for (const t of Object.values(r.votes)) counts[t] = (counts[t] || 0) + 1;
    const mx = Math.max(0, ...Object.values(counts));
    const top = mx ? Object.keys(counts).filter(k => counts[k] === mx) : [];
    const gained = {};
    for (const p of r.parts) {
      let g = 0;
      if (r.imps.includes(p)) { if (!top.includes(p)) g = 2; }
      else if (r.imps.includes(r.votes[p])) g = 1;
      gained[p] = g;
      const pl = s.players.find(x => x.id === p);
      if (pl) pl.score += g;
    }
    r.result = { counts, top, gained };
    s.phase = 'result';
  }

  view(id, on) {
    const s = this.s, r = s.round;
    const n = s.players.filter(p => on.has(p.id)).length;
    const v = {
      t: 'state', you: id, code: s.code, phase: s.phase, host: s.hostId, hostOnline: on.has(s.hostId),
      mode: s.mode, imp: s.imp, maxImp: maxImp(Math.max(n, 3)),
      players: s.players.filter(p => !p.left || (r && r.parts.includes(p.id))).map(p => ({ id: p.id, name: p.name, score: p.score, online: on.has(p.id), left: !!p.left }))
    };
    if (r) {
      const pair = MODES[r.mode].pairs[r.pair], inR = r.parts.includes(id);
      const R = v.round = {
        no: r.no, mode: r.mode, inRound: inR, parts: r.parts, answered: Object.keys(r.answers), voted: Object.keys(r.votes),
        impCount: r.fixed ? r.imps.length : null, starter: r.starter, myAnswer: r.answers[id] || ''
      };
      if (inR) R.q = pair[r.imps.includes(id) ? 1 : 0];
      if (s.phase !== 'answer') { R.realQ = pair[0]; R.answers = r.parts.map(p => [p, r.answers[p] ?? null]); R.myVote = r.votes[id] ?? null; }
      if (s.phase === 'result') { R.impQ = pair[1]; R.imps = r.imps; R.counts = r.result.counts; R.gained = r.result.gained; R.top = r.result.top; }
    }
    return v;
  }

  async webSocketClose(ws, code, reason) {
    try { ws.close(code, reason); } catch (e) {}
    this.broadcast(ws);
  }

  async webSocketError(ws) { this.broadcast(ws); }
}
