import { DurableObject } from 'cloudflare:workers';
import { inside, zoneAt, finalFits } from '../public/zone.js';
import ASSETS from './assets.gen.js';

function serveAsset(url) {
  const path = url.pathname === '/' ? '/index.html' : url.pathname;
  const a = ASSETS[path];
  if (!a) return new Response('Nicht gefunden', { status: 404 });
  const body = a.b64 ? Uint8Array.from(atob(a.body), (c) => c.charCodeAt(0)) : a.body;
  const cache = path === '/index.html' ? 'no-cache' : path.startsWith('/vendor/') ? 'public, max-age=604800' : 'public, max-age=60';
  return new Response(body, { headers: { 'content-type': a.type, 'cache-control': cache } });
}

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json' } });

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const stubFor = (code) => env.LOBBY.get(env.LOBBY.idFromName('lobby-' + code));

    if (url.pathname === '/api/create' && req.method === 'POST') {
      for (let i = 0; i < 25; i++) {
        const code = String(Math.floor(Math.random() * 10000)).padStart(4, '0');
        const r = await stubFor(code).fetch('https://do/claim?code=' + code, { method: 'POST' });
        if (r.ok) return json({ code });
      }
      return json({ error: 'Kein freier Lobby-Code gefunden, bitte nochmal versuchen.' }, 503);
    }

    const code = url.searchParams.get('code') || '';
    if (url.pathname === '/api/exists') {
      if (!/^\d{4}$/.test(code)) return json({ exists: false });
      return stubFor(code).fetch('https://do/exists');
    }
    if (url.pathname === '/ws') {
      if (!/^\d{4}$/.test(code)) return new Response('Ungültiger Code', { status: 400 });
      if (req.headers.get('Upgrade') !== 'websocket') return new Response('WebSocket erwartet', { status: 426 });
      return stubFor(code).fetch(req);
    }
    return serveAsset(url);
  },
};

const DEFAULT_SETTINGS = {
  duration: 30, // Jagdzeit in Minuten
  hideTime: 3, // Vorsprung der Versteckten in Minuten
  shape: 'circle',
  phases: 5,
  revealInterval: 90, // Sekunden
  revealDuration: 5, // Sekunden
  revealDelay: 60, // Sekunden
  outsideVisible: true,
  caughtBecomeSeekers: false,
  zone: null, // { start:{lat,lng,size}, final:{lat,lng,size} }
};

const clamp = (v, a, b, d) => {
  v = Number(v);
  return Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d;
};
const validPt = (p, minSize, maxSize) =>
  p && Number.isFinite(p.lat) && Number.isFinite(p.lng) && Math.abs(p.lat) <= 85 && Math.abs(p.lng) <= 180
    ? { lat: p.lat, lng: p.lng, size: clamp(p.size, minSize, maxSize, minSize) }
    : null;

const LIVE_TICK = 5000;
const IDLE_CLEANUP = 6 * 3600e3;

export class Lobby extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sessions = new Map(); // ws -> playerId
    this.history = new Map(); // playerId -> [{t,lat,lng}]
    this.st = null;
    ctx.blockConcurrencyWhile(async () => {
      this.st = (await ctx.storage.get('st')) || null;
    });
  }

  save() {
    return this.ctx.storage.put('st', this.st);
  }

  touch() {
    if (this.st) this.st.lastActive = Date.now();
  }

  async fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === '/claim') {
      const now = Date.now();
      const s = this.st;
      if (s && s.claimed && (this.sessions.size > 0 || now - s.lastActive < 30 * 60e3)) {
        return new Response('taken', { status: 409 });
      }
      for (const ws of this.sessions.keys()) try { ws.close(1000, 'reset'); } catch {}
      this.sessions.clear();
      this.history.clear();
      this.st = {
        code: url.searchParams.get('code'),
        claimed: true,
        createdAt: now,
        lastActive: now,
        hostId: null,
        phase: 'lobby',
        settings: { ...DEFAULT_SETTINGS },
        players: {},
        game: null,
      };
      await this.save();
      await this.schedule();
      return json({ ok: true });
    }
    if (url.pathname === '/exists') return json({ exists: !!(this.st && this.st.claimed) });
    if (url.pathname === '/ws') {
      const pair = new WebSocketPair();
      const [client, server] = Object.values(pair);
      server.accept();
      this.onConnect(server, url.searchParams.get('id') || '', url.searchParams.get('name') || '');
      return new Response(null, { status: 101, webSocket: client });
    }
    return new Response('not found', { status: 404 });
  }

  send(ws, msg) {
    try { ws.send(JSON.stringify(msg)); } catch {}
  }

  wsFor(id) {
    const out = [];
    for (const [ws, pid] of this.sessions) if (pid === id) out.push(ws);
    return out;
  }

  publicState() {
    const s = this.st;
    const players = Object.values(s.players).map((p) => ({
      id: p.id, name: p.name, role: p.role, caught: p.caught, caughtAt: p.caughtAt || null,
      caughtBy: p.caughtBy || null, online: this.wsFor(p.id).length > 0, outside: !!p.outside,
    }));
    return { code: s.code, hostId: s.hostId, phase: s.phase, settings: s.settings, players, game: s.game };
  }

  broadcastState() {
    const pub = this.publicState();
    const now = Date.now();
    for (const [ws, id] of this.sessions) this.send(ws, { t: 'state', you: id, st: pub, now });
  }

  event(text, filter) {
    for (const [ws, id] of this.sessions) {
      const p = this.st.players[id];
      if (!filter || (p && filter(p))) this.send(ws, { t: 'event', text });
    }
  }

  canSeeAll(p) {
    return p.role !== 'seeker' && p.caught;
  }

  onConnect(ws, id, name) {
    const s = this.st;
    if (!s || !s.claimed) {
      this.send(ws, { t: 'fatal', msg: 'Diese Lobby existiert nicht (mehr).' });
      ws.close(1000, 'no lobby');
      return;
    }
    id = String(id).slice(0, 64);
    name = String(name).replace(/\s+/g, ' ').trim().slice(0, 20) || 'Spieler';
    if (!id) { ws.close(1000, 'no id'); return; }
    let p = s.players[id];
    if (!p) {
      if (s.phase !== 'lobby') {
        this.send(ws, { t: 'fatal', msg: 'Das Spiel läuft bereits. Warte bis zur nächsten Runde.' });
        ws.close(1000, 'running');
        return;
      }
      if (Object.keys(s.players).length >= 40) {
        this.send(ws, { t: 'fatal', msg: 'Die Lobby ist voll.' });
        ws.close(1000, 'full');
        return;
      }
      p = s.players[id] = { id, name, role: 'hider', caught: false, joinedAt: Date.now() };
    } else if (s.phase === 'lobby') {
      p.name = name;
    }
    if (!s.hostId || !s.players[s.hostId]) s.hostId = id;
    // alte Verbindung desselben Spielers schließen
    for (const old of this.wsFor(id)) { this.sessions.delete(old); try { old.close(1000, 'replaced'); } catch {} }
    this.sessions.set(ws, id);
    ws.addEventListener('message', (e) => this.onMessage(ws, e.data).catch((err) => console.error(err)));
    const closed = () => this.onClose(ws);
    ws.addEventListener('close', closed);
    ws.addEventListener('error', closed);
    this.touch();
    this.save();
    this.broadcastState();
    // Live-Positionen, die dieser Spieler sehen darf, direkt mitschicken
    for (const other of Object.values(s.players)) {
      if (other.id !== id && other.lastPos && this.canSee(p, other)) this.sendLive(ws, other);
    }
  }

  onClose(ws) {
    if (!this.sessions.has(ws)) return;
    const id = this.sessions.get(ws);
    this.sessions.delete(ws);
    const s = this.st;
    if (!s) return;
    if (s.phase === 'lobby' && s.hostId === id && this.wsFor(id).length === 0) {
      const next = Object.values(s.players).find((p) => this.wsFor(p.id).length > 0);
      if (next) s.hostId = next.id;
    }
    this.touch();
    this.save();
    this.broadcastState();
  }

  canSee(viewer, p) {
    if (viewer.id === p.id) return false;
    if (this.canSeeAll(viewer)) return true;
    if (viewer.role === 'seeker' && p.role === 'seeker') return true;
    if (viewer.role === 'seeker' && p.role === 'hider' && !p.caught && p.outside && this.st.settings.outsideVisible) return true;
    return false;
  }

  sendLive(ws, p) {
    const lp = p.lastPos;
    this.send(ws, { t: 'live', id: p.id, name: p.name, role: p.role, lat: lp.lat, lng: lp.lng, acc: lp.acc, outside: !!p.outside, at: lp.t });
  }

  fanoutLive(p) {
    for (const [ws, vid] of this.sessions) {
      const v = this.st.players[vid];
      if (!v || vid === p.id) continue;
      if (this.canSee(v, p)) this.sendLive(ws, p);
    }
  }

  inGame() {
    return this.st && (this.st.phase === 'hiding' || this.st.phase === 'running');
  }

  // Prüft, wer außerhalb der aktuellen Zone ist. Gibt true zurück, wenn sich etwas geändert hat.
  updateOutside(p, now) {
    const s = this.st;
    if (!this.inGame() || !s.game || !p.lastPos || p.role !== 'hider' || p.caught) {
      const changed = !!p.outside;
      p.outside = false;
      return changed;
    }
    const zone = zoneAt(s.game, now);
    // kleine Toleranz für GPS-Ungenauigkeit
    const tol = Math.min(25, (p.lastPos.acc || 0) * 0.5);
    const out = !inside({ ...zone, size: zone.size + tol }, p.lastPos);
    if (out !== !!p.outside) {
      p.outside = out;
      for (const ws of this.wsFor(p.id)) {
        this.send(ws, { t: 'event', text: out ? '⚠️ Du hast die Zone verlassen!' : '✅ Du bist wieder in der Zone.' });
      }
      if (!out) {
        // Suchern sagen, dass der Live-Marker weg soll
        for (const [ws, vid] of this.sessions) {
          const v = s.players[vid];
          if (v && v.role === 'seeker') this.send(ws, { t: 'unlive', id: p.id });
        }
      }
      return true;
    }
    return false;
  }

  isHost(id) {
    return this.st.hostId === id;
  }

  async onMessage(ws, raw) {
    const s = this.st;
    if (!s) return;
    const id = this.sessions.get(ws);
    const me = id && s.players[id];
    if (!me) return;
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    const now = Date.now();

    switch (m.t) {
      case 'ping':
        this.send(ws, { t: 'pong', now });
        return;

      case 'pos': {
        const lat = Number(m.lat), lng = Number(m.lng);
        if (!Number.isFinite(lat) || !Number.isFinite(lng) || Math.abs(lat) > 85 || Math.abs(lng) > 180) return;
        me.lastPos = { lat, lng, acc: clamp(m.acc, 0, 5000, 50), t: now };
        if (this.inGame()) {
          if (me.role === 'hider' && !me.caught) {
            let h = this.history.get(id);
            if (!h) this.history.set(id, (h = []));
            h.push({ t: now, lat, lng });
            const keepFrom = now - (s.settings.revealDelay + 180) * 1000;
            while (h.length > 2 && h[1].t < keepFrom) h.shift();
          }
          if (this.updateOutside(me, now)) this.broadcastState();
          this.fanoutLive(me);
        }
        return;
      }

      case 'settings': {
        if (!this.isHost(id) || s.phase !== 'lobby') return;
        const n = m.settings || {};
        const o = s.settings;
        o.duration = clamp(n.duration, 1, 240, o.duration);
        o.hideTime = clamp(n.hideTime, 0, 30, o.hideTime);
        o.phases = Math.round(clamp(n.phases, 1, 12, o.phases));
        o.revealInterval = clamp(n.revealInterval, 10, 1800, o.revealInterval);
        o.revealDuration = clamp(n.revealDuration, 1, 60, o.revealDuration);
        o.revealDelay = clamp(n.revealDelay, 0, 600, o.revealDelay);
        if (n.shape === 'circle' || n.shape === 'square') o.shape = n.shape;
        o.outsideVisible = !!n.outsideVisible;
        o.caughtBecomeSeekers = !!n.caughtBecomeSeekers;
        if (n.zone === null) o.zone = null;
        else if (n.zone) {
          const start = validPt(n.zone.start, 50, 20000);
          const final = validPt(n.zone.final, 10, 20000);
          o.zone = start ? { start, final } : null;
        }
        this.touch();
        await this.save();
        this.broadcastState();
        return;
      }

      case 'role': {
        if (!this.isHost(id) || s.phase !== 'lobby') return;
        const p = s.players[m.playerId];
        if (p && (m.role === 'hider' || m.role === 'seeker')) p.role = m.role;
        await this.save();
        this.broadcastState();
        return;
      }

      case 'randomSeekers': {
        if (!this.isHost(id) || s.phase !== 'lobby') return;
        const list = Object.values(s.players);
        const n = Math.round(clamp(m.count, 1, Math.max(1, list.length - 1), 1));
        list.forEach((p) => (p.role = 'hider'));
        for (let i = list.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [list[i], list[j]] = [list[j], list[i]];
        }
        list.slice(0, n).forEach((p) => (p.role = 'seeker'));
        await this.save();
        this.broadcastState();
        return;
      }

      case 'kick': {
        if (!this.isHost(id) || m.playerId === id) return;
        const p = s.players[m.playerId];
        if (!p) return;
        for (const k of this.wsFor(p.id)) {
          this.send(k, { t: 'fatal', msg: 'Du wurdest aus der Lobby entfernt.' });
          this.sessions.delete(k);
          try { k.close(1000, 'kicked'); } catch {}
        }
        delete s.players[p.id];
        await this.save();
        this.broadcastState();
        return;
      }

      case 'makeHost': {
        if (!this.isHost(id) || !s.players[m.playerId]) return;
        s.hostId = m.playerId;
        await this.save();
        this.broadcastState();
        return;
      }

      case 'start': {
        if (!this.isHost(id) || s.phase !== 'lobby') return;
        const set = s.settings;
        const list = Object.values(s.players);
        const err = (msg) => this.send(ws, { t: 'event', text: '❌ ' + msg });
        if (!set.zone || !set.zone.start) return err('Bitte zuerst eine Startzone festlegen.');
        if (!set.zone.final) return err('Bitte eine Endzone festlegen.');
        if (!finalFits(set.shape, set.zone.start, set.zone.final)) return err('Die Endzone muss komplett in der Startzone liegen.');
        if (!list.some((p) => p.role === 'seeker')) return err('Mindestens ein Sucher wird benötigt.');
        if (!list.some((p) => p.role === 'hider')) return err('Mindestens ein Versteckter wird benötigt.');
        const huntAt = now + set.hideTime * 60e3;
        s.game = {
          startAt: now,
          huntAt,
          endAt: huntAt + set.duration * 60e3,
          phases: set.phases,
          nextRevealAt: huntAt + set.revealInterval * 1000,
          zone: { shape: set.shape, start: set.zone.start, final: set.zone.final },
          winner: null,
          endReason: null,
        };
        for (const p of list) {
          p.startRole = p.role;
          p.caught = false;
          p.caughtAt = null;
          p.caughtBy = null;
          p.outside = false;
        }
        this.history.clear();
        s.phase = set.hideTime > 0 ? 'hiding' : 'running';
        this.touch();
        await this.save();
        await this.schedule();
        this.broadcastState();
        this.event(s.phase === 'hiding' ? '🏃 Los! Versteckt euch!' : '🚨 Die Jagd beginnt!');
        return;
      }

      case 'caught': {
        if (s.phase !== 'running') return;
        const p = s.players[m.playerId];
        if (!p || p.role !== 'hider' || p.caught) return;
        if (!(me.role === 'seeker' || me.id === p.id)) return;
        p.caught = true;
        p.caughtAt = now;
        p.caughtBy = me.id === p.id ? null : me.id;
        p.outside = false;
        this.history.delete(p.id);
        if (s.settings.caughtBecomeSeekers) p.role = 'seeker';
        const by = p.caughtBy ? ` von ${s.players[p.caughtBy]?.name || '?'}` : '';
        this.event(`🎯 ${p.name} wurde${by} gefangen!`);
        if (!Object.values(s.players).some((x) => x.role === 'hider' && !x.caught)) {
          this.endGame('seekers', 'Alle wurden gefangen.');
        }
        this.touch();
        await this.save();
        this.broadcastState();
        // Gefangene sehen ab jetzt alle live
        if (this.canSeeAll(p)) for (const k of this.wsFor(p.id)) for (const o of Object.values(s.players)) if (o.id !== p.id && o.lastPos) this.sendLive(k, o);
        return;
      }

      case 'end': {
        if (!this.isHost(id) || !this.inGame()) return;
        this.endGame(null, 'Vom Host beendet.');
        await this.save();
        this.broadcastState();
        return;
      }

      case 'lobby': {
        if (!this.isHost(id) || s.phase !== 'ended') return;
        s.phase = 'lobby';
        s.game = null;
        for (const p of Object.values(s.players)) {
          if (p.startRole) p.role = p.startRole;
          p.caught = false;
          p.outside = false;
        }
        this.history.clear();
        await this.save();
        await this.schedule();
        this.broadcastState();
        return;
      }
    }
  }

  endGame(winner, reason) {
    const s = this.st;
    s.phase = 'ended';
    s.game.winner = winner;
    s.game.endReason = reason;
    s.game.endedAt = Date.now();
    const txt = winner === 'seekers' ? '🏆 Die Sucher gewinnen!' : winner === 'hiders' ? '🏆 Die Versteckten gewinnen!' : '🏁 Spiel beendet.';
    this.event(txt);
  }

  doReveal(now) {
    const s = this.st;
    const target = now - s.settings.revealDelay * 1000;
    const items = [];
    for (const p of Object.values(s.players)) {
      if (p.role !== 'hider' || p.caught) continue;
      const h = this.history.get(p.id);
      if (!h || !h.length) continue;
      let e = h[0];
      for (const x of h) if (x.t <= target) e = x; else break;
      items.push({ id: p.id, name: p.name, lat: e.lat, lng: e.lng, at: e.t });
    }
    const until = now + s.settings.revealDuration * 1000;
    for (const [ws, vid] of this.sessions) {
      const v = s.players[vid];
      if (!v) continue;
      if (v.role === 'seeker' || this.canSeeAll(v)) this.send(ws, { t: 'reveal', items, until, now });
      else if (v.role === 'hider' && !v.caught) this.send(ws, { t: 'pinged', delay: s.settings.revealDelay });
    }
  }

  async schedule() {
    const s = this.st;
    const now = Date.now();
    let next;
    if (s && this.inGame() && s.game) {
      next = Math.min(s.game.endAt, now + LIVE_TICK);
      if (s.phase === 'hiding') next = Math.min(next, s.game.huntAt);
      else next = Math.min(next, s.game.nextRevealAt);
    } else {
      next = (s ? s.lastActive : now) + IDLE_CLEANUP;
    }
    await this.ctx.storage.setAlarm(Math.max(now + 50, next));
  }

  async alarm() {
    const s = this.st;
    if (!s) return;
    const now = Date.now();
    if (!this.inGame()) {
      if (now - s.lastActive >= IDLE_CLEANUP && this.sessions.size === 0) {
        this.st = null;
        await this.ctx.storage.deleteAll();
        return;
      }
      if (this.sessions.size > 0) this.touch();
      await this.schedule();
      return;
    }
    let changed = false;
    if (s.phase === 'hiding' && now >= s.game.huntAt - 50) {
      s.phase = 'running';
      this.event('🚨 Die Jagd beginnt!');
      changed = true;
    }
    if (s.phase === 'running') {
      if (now >= s.game.endAt - 50) {
        this.endGame('hiders', 'Die Zeit ist abgelaufen.');
        changed = true;
      } else {
        if (now >= s.game.nextRevealAt - 50) {
          this.doReveal(now);
          const iv = s.settings.revealInterval * 1000;
          while (s.game.nextRevealAt <= now + 50) s.game.nextRevealAt += iv;
          changed = true;
        }
        // Zone schrumpft: wer stehen bleibt, kann plötzlich draußen sein
        for (const p of Object.values(s.players)) {
          if (this.updateOutside(p, now)) changed = true;
          if (p.outside) this.fanoutLive(p);
        }
      }
    }
    if (this.sessions.size > 0) this.touch();
    if (changed) {
      await this.save();
      this.broadcastState();
    }
    await this.schedule();
  }
}
