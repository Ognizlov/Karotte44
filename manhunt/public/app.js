import { inside, zoneAtP, shrinkInfo, finalFits, clampFinal, fromXY, toXY, shapeDist } from './zone.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ---------- Zustand ----------
const me = {
  id: localStorage.mhId || (localStorage.mhId = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now())),
  name: localStorage.mhName || '',
};
let ws = null, wsCode = null, wantConnected = false, reconnectTimer = null;
let st = null, offset = 0;
let myPos = null;
let draft = null; // lokale Einstellungen des Hosts (vor dem Senden)
let pickMode = null; // 'start' | 'final'
const live = new Map(); // id -> {marker, at}
let revealLayer = null, revealUntil = 0;
let wakeLock = null;

const now = () => Date.now() + offset;
const meP = () => st && st.players.find((p) => p.id === me.id);
const isHost = () => st && st.hostId === me.id;

function fmt(ms) {
  ms = Math.max(0, ms);
  const s = Math.ceil(ms / 1000);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
  return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(r).padStart(2, '0');
}
const fmtSec = (v) => (v >= 60 ? (v % 60 ? `${Math.floor(v / 60)} min ${v % 60} s` : `${v / 60} min`) : `${v} s`);
const fmtM = (m) => (m >= 1000 ? (m / 1000).toFixed(m % 1000 ? 2 : 0).replace('.', ',') + ' km' : Math.round(m) + ' m');

function toast(text, ms = 3500) {
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = text;
  $('#toasts').appendChild(el);
  setTimeout(() => el.remove(), ms);
}
const vibrate = (p) => { try { navigator.vibrate && navigator.vibrate(p); } catch {} };

// ---------- Karte ----------
const map = L.map('map', { zoomControl: false, attributionControl: true }).setView([51.1657, 10.4515], 6);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '&copy; OpenStreetMap',
}).addTo(map);
const zoneLayer = L.layerGroup().addTo(map);
const markerLayer = L.layerGroup().addTo(map);
revealLayer = L.layerGroup().addTo(map);
let meMarker = null, meAcc = null, centeredOnce = false;

function shapeLayer(z, style) {
  if (z.shape === 'square') {
    const a = fromXY(z, -z.size, -z.size), b = fromXY(z, z.size, z.size);
    return L.rectangle([[a.lat, a.lng], [b.lat, b.lng]], style);
  }
  return L.circle([z.lat, z.lng], { radius: z.size, ...style });
}

function icon(cls, name) {
  return L.divIcon({ className: 'leaflet-div-icon clean', html: `<div class="mk ${cls}"><div class="pin"></div>${name ? `<div class="nm">${esc(name)}</div>` : ''}</div>`, iconSize: [0, 0] });
}

function updateMeMarker() {
  if (!myPos) return;
  const ll = [myPos.lat, myPos.lng];
  if (!meMarker) {
    meMarker = L.marker(ll, { icon: icon('me', 'Ich'), zIndexOffset: 1000 }).addTo(map);
    meAcc = L.circle(ll, { radius: myPos.acc || 10, color: '#3b8bff', weight: 1, fillOpacity: 0.1, interactive: false }).addTo(map);
  } else {
    meMarker.setLatLng(ll);
    meAcc.setLatLng(ll).setRadius(myPos.acc || 10);
  }
  if (!centeredOnce && st && !(st.settings.zone && st.settings.zone.start)) {
    centeredOnce = true;
    map.setView(ll, 16);
  }
}

map.on('click', (e) => {
  if (!pickMode || !isHost() || st.phase !== 'lobby') return;
  const z = draft.zone || {};
  const p = { lat: e.latlng.lat, lng: e.latlng.lng };
  if (pickMode === 'start') {
    setStart(p);
  } else {
    if (!z.start) return toast('Zuerst die Startzone setzen.');
    const f = clampFinal(draft.shape, z.start, { ...p, size: z.final ? z.final.size : defaultFinalSize(z.start.size) });
    draft.zone.final = f;
    checkFinal();
  }
  setPick(null);
  pushSettings();
  renderLobbyMap();
});

function defaultFinalSize(startSize) {
  return Math.max(30, Math.min(80, Math.round(startSize * 0.12 / 5) * 5));
}

function setStart(p) {
  const z = draft.zone || (draft.zone = {});
  const size = z.start ? z.start.size : 500;
  z.start = { lat: p.lat, lng: p.lng, size };
  z.final = z.final ? clampFinal(draft.shape, z.start, z.final) : null;
  obstacleCache = null;
  if (z.final) checkFinal(); else $('#finalCheck').textContent = '';
}

function setPick(mode) {
  pickMode = mode;
  const h = $('#pickHint');
  h.classList.toggle('hidden', !mode);
  h.textContent = mode === 'start' ? '👆 Tippe auf die Karte: Mitte der Startzone' : mode === 'final' ? '👆 Tippe auf die Karte: Mitte der Endzone (am besten eine freie Fläche wie Park/Wiese/Platz)' : '';
  if (mode) window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ---------- Hindernisse (Gebäude / Wasser) aus OpenStreetMap ----------
// Damit die Endzone nicht in einem Gebäude oder See landet, laden wir die Gebäude- und
// Wasserflächen der Startzone über die Overpass-API und prüfen Kandidaten-Punkte.
let obstacleCache = null; // { key, polys, grid, big }
const OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
const CELL = 0.0005;

async function loadObstacles(start) {
  const key = [start.lat.toFixed(5), start.lng.toFixed(5), start.size].join(',');
  if (obstacleCache && obstacleCache.key === key) return obstacleCache;
  const a = fromXY(start, -start.size, -start.size), b = fromXY(start, start.size, start.size);
  const bb = `${a.lat},${a.lng},${b.lat},${b.lng}`;
  const q = `[out:json][timeout:40];(way["building"](${bb});relation["building"](${bb});way["natural"="water"](${bb});relation["natural"="water"](${bb});way["waterway"="riverbank"](${bb});way["landuse"="reservoir"](${bb});way["landuse"="railway"](${bb});way["aeroway"="runway"](${bb}););out geom;`;
  let data = null, lastErr = null;
  for (const url of OVERPASS) {
    try {
      const r = await fetch(url, { method: 'POST', body: 'data=' + encodeURIComponent(q), headers: { 'content-type': 'application/x-www-form-urlencoded' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      data = await r.json();
      break;
    } catch (e) { lastErr = e; }
  }
  if (!data) throw lastErr || new Error('Overpass nicht erreichbar');
  const polys = [];
  const addRing = (geom) => {
    if (!geom || geom.length < 3) return;
    const ring = geom.map((g) => [g.lat, g.lon]);
    let minLat = 90, maxLat = -90, minLng = 180, maxLng = -180;
    for (const [la, ln] of ring) { minLat = Math.min(minLat, la); maxLat = Math.max(maxLat, la); minLng = Math.min(minLng, ln); maxLng = Math.max(maxLng, ln); }
    polys.push({ ring, minLat, maxLat, minLng, maxLng });
  };
  for (const el of data.elements || []) {
    if (el.type === 'way') addRing(el.geometry);
    else if (el.type === 'relation') for (const m of el.members || []) if (m.role !== 'inner') addRing(m.geometry);
  }
  const grid = new Map(), big = [];
  for (const p of polys) {
    const x0 = Math.floor(p.minLng / CELL), x1 = Math.floor(p.maxLng / CELL);
    const y0 = Math.floor(p.minLat / CELL), y1 = Math.floor(p.maxLat / CELL);
    if ((x1 - x0 + 1) * (y1 - y0 + 1) > 400) { big.push(p); continue; }
    for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) {
      const k = x + ':' + y;
      let arr = grid.get(k);
      if (!arr) grid.set(k, (arr = []));
      arr.push(p);
    }
  }
  obstacleCache = { key, polys, grid, big };
  return obstacleCache;
}

function inRing(ring, lat, lng) {
  let c = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [yi, xi] = ring[i], [yj, xj] = ring[j];
    if ((yi > lat) !== (yj > lat) && lng < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}

function blocked(obs, lat, lng) {
  const k = Math.floor(lng / CELL) + ':' + Math.floor(lat / CELL);
  const test = (p) => lat >= p.minLat && lat <= p.maxLat && lng >= p.minLng && lng <= p.maxLng && inRing(p.ring, lat, lng);
  return (obs.grid.get(k) || []).some(test) || obs.big.some(test);
}

function samplePoints(shape, c, size) {
  const pts = [{ x: 0, y: 0 }];
  if (shape === 'square') {
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (i || j) pts.push({ x: (i / 2) * size * 0.85, y: (j / 2) * size * 0.85 });
  } else {
    for (const [r, n] of [[0.35, 6], [0.65, 10], [0.9, 14]]) for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + r;
      pts.push({ x: Math.cos(a) * size * r, y: Math.sin(a) * size * r });
    }
  }
  return pts.map((p) => fromXY(c, p.x, p.y));
}

function blockedFraction(obs, shape, f) {
  const pts = samplePoints(shape, f, f.size);
  let n = 0;
  for (const p of pts) if (blocked(obs, p.lat, p.lng)) n++;
  return { frac: n / pts.length, centerBlocked: blocked(obs, f.lat, f.lng) };
}

let checkSeq = 0;
async function checkFinal() {
  const el = $('#finalCheck');
  const z = draft && draft.zone;
  if (!z || !z.start || !z.final) { el.textContent = ''; return; }
  const seq = ++checkSeq;
  el.className = 'small muted';
  el.textContent = 'Prüfe Endzone auf Gebäude/Wasser …';
  try {
    const obs = await loadObstacles(z.start);
    if (seq !== checkSeq) return;
    const r = blockedFraction(obs, draft.shape, z.final);
    const pct = Math.round(r.frac * 100);
    if (r.centerBlocked || r.frac > 0.3) {
      el.className = 'small bad';
      el.textContent = `⚠️ Endzone ist zu ${pct} % mit Gebäuden/Wasser belegt${r.centerBlocked ? ' (Mitte liegt in einem Gebäude/Wasser)' : ''}. Besser neu wählen oder größer machen.`;
    } else {
      el.className = 'small ok';
      el.textContent = `✅ Endzone frei begehbar (${pct} % Gebäude/Wasser).`;
    }
  } catch (e) {
    if (seq !== checkSeq) return;
    el.className = 'small muted';
    el.textContent = 'Gebäude-Prüfung gerade nicht möglich (OSM-Server nicht erreichbar). Achte selbst darauf, dass die Endzone frei zugänglich ist.';
  }
}

async function randomFinal() {
  const z = draft.zone;
  if (!z || !z.start) return toast('Zuerst die Startzone setzen.');
  const size = z.final ? z.final.size : defaultFinalSize(z.start.size);
  const max = z.start.size - size;
  if (max < 0) return toast('Die Endzone ist größer als die Startzone.');
  const btn = $('#btnRandomFinal');
  btn.disabled = true;
  btn.textContent = '⏳ Lade Gebäude aus OpenStreetMap …';
  let obs = null;
  try { obs = await loadObstacles(z.start); } catch { toast('Gebäudedaten nicht verfügbar – Endzone wird ohne Prüfung gewählt.'); }
  let best = null;
  for (let i = 0; i < 800; i++) {
    let x, y;
    if (draft.shape === 'square') { x = (Math.random() * 2 - 1) * max; y = (Math.random() * 2 - 1) * max; }
    else { const r = max * Math.sqrt(Math.random()), a = Math.random() * Math.PI * 2; x = Math.cos(a) * r; y = Math.sin(a) * r; }
    const c = fromXY(z.start, x, y);
    const cand = { lat: c.lat, lng: c.lng, size };
    if (!obs) { best = { cand, score: 0 }; break; }
    const r = blockedFraction(obs, draft.shape, cand);
    const score = r.frac + (r.centerBlocked ? 1 : 0);
    if (!best || score < best.score) best = { cand, score };
    if (!r.centerBlocked && r.frac <= 0.15) break;
  }
  btn.disabled = false;
  btn.textContent = '🎲 Endzone zufällig (freie Fläche)';
  z.final = best.cand;
  pushSettings();
  renderLobbyMap();
  checkFinal();
}

// ---------- Verbindung ----------
function connect(code) {
  wsCode = code;
  wantConnected = true;
  clearTimeout(reconnectTimer);
  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const sock = new WebSocket(`${proto}//${location.host}/ws?code=${code}&id=${encodeURIComponent(me.id)}&name=${encodeURIComponent(me.name)}`);
  ws = sock;
  $('#conn').classList.remove('hidden');
  sock.onopen = () => {
    $('#conn').classList.add('hidden');
    localStorage.mhCode = code;
    sendPos(true);
  };
  sock.onmessage = (e) => { if (sock === ws) onMessage(JSON.parse(e.data)); };
  sock.onclose = () => {
    if (sock !== ws) return;
    ws = null;
    if (wantConnected) {
      $('#conn').textContent = 'Verbindung getrennt – verbinde neu …';
      $('#conn').classList.remove('hidden');
      reconnectTimer = setTimeout(() => connect(code), 2000);
    }
  };
}

function send(m) {
  if (ws && ws.readyState === 1) ws.send(JSON.stringify(m));
}

function leave() {
  wantConnected = false;
  clearTimeout(reconnectTimer);
  if (ws) { const w = ws; ws = null; w.close(); }
  delete localStorage.mhCode;
  st = null;
  draft = null;
  clearLive();
  $('#conn').classList.add('hidden');
  history.replaceState(null, '', location.pathname);
  setScreen('home');
}

function onMessage(m) {
  switch (m.t) {
    case 'state': {
      const prevPhase = st && st.phase;
      st = m.st;
      offset = m.now - Date.now();
      if (st.phase !== prevPhase) onPhaseChange(prevPhase, st.phase);
      render();
      break;
    }
    case 'event':
      toast(m.text);
      if (/gefangen|Jagd beginnt|gewinnen/.test(m.text)) vibrate([200, 100, 200]);
      break;
    case 'fatal':
      wantConnected = false;
      leave();
      $('#homeErr').textContent = m.msg;
      break;
    case 'live': onLive(m); break;
    case 'unlive': removeLive(m.id); break;
    case 'reveal': onReveal(m); break;
    case 'pinged':
      toast(`📡 Deine Position von vor ${fmtSec(m.delay)} wurde den Suchern gezeigt!`);
      vibrate(150);
      break;
  }
}

function onPhaseChange(prev, phase) {
  if (phase === 'lobby') {
    draft = null;
    clearLive();
    revealLayer.clearLayers();
    releaseWake();
  }
  if (phase === 'hiding' || phase === 'running') {
    requestWake();
    if (prev === 'lobby' || !prev) setTimeout(fitZone, 50);
  }
  if (phase === 'ended') releaseWake();
}

// ---------- GPS ----------
let lastSent = 0;
function startGPS() {
  if (!navigator.geolocation) { toast('Dieses Gerät hat kein GPS / keine Standortfreigabe.'); return; }
  navigator.geolocation.watchPosition(
    (p) => {
      myPos = { lat: p.coords.latitude, lng: p.coords.longitude, acc: p.coords.accuracy };
      updateMeMarker();
      if (Date.now() - lastSent > 2500) sendPos();
    },
    (err) => toast('📍 Standort nicht verfügbar: ' + (err.code === 1 ? 'bitte Standortzugriff erlauben' : err.message), 5000),
    { enableHighAccuracy: true, maximumAge: 2000, timeout: 20000 },
  );
}
function sendPos(force) {
  if (!myPos) return;
  if (!force && !(st && (st.phase === 'hiding' || st.phase === 'running'))) {
    if (Date.now() - lastSent < 15000) return;
  }
  lastSent = Date.now();
  send({ t: 'pos', lat: myPos.lat, lng: myPos.lng, acc: myPos.acc });
}
setInterval(() => sendPos(), 4000);

async function requestWake() {
  try { if ('wakeLock' in navigator && !wakeLock) { wakeLock = await navigator.wakeLock.request('screen'); wakeLock.addEventListener('release', () => (wakeLock = null)); } } catch {}
}
function releaseWake() { try { wakeLock && wakeLock.release(); } catch {} wakeLock = null; }
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') {
    if (st && (st.phase === 'hiding' || st.phase === 'running')) requestWake();
    if (wantConnected && !ws && wsCode) connect(wsCode);
    sendPos(true);
  }
});

// ---------- Live- & Ortungsmarker ----------
function onLive(m) {
  let e = live.get(m.id);
  const cls = m.outside && m.role === 'hider' ? 'out' : m.role;
  const label = m.name + (m.outside && m.role === 'hider' ? ' (außerhalb!)' : '');
  if (!e) {
    e = { marker: L.marker([m.lat, m.lng], { icon: icon(cls, label) }).addTo(markerLayer), cls, label };
    live.set(m.id, e);
  } else {
    e.marker.setLatLng([m.lat, m.lng]);
    if (e.cls !== cls || e.label !== label) { e.marker.setIcon(icon(cls, label)); e.cls = cls; e.label = label; }
  }
  e.at = Date.now();
}
function removeLive(id) {
  const e = live.get(id);
  if (e) { markerLayer.removeLayer(e.marker); live.delete(id); }
}
function clearLive() {
  for (const id of [...live.keys()]) removeLive(id);
}
function onReveal(m) {
  revealLayer.clearLayers();
  revealUntil = Date.now() + (m.until - m.now);
  for (const it of m.items) {
    const ago = Math.round((m.now - it.at) / 1000);
    L.marker([it.lat, it.lng], { icon: icon('reveal', `${it.name} · vor ${fmtSec(ago)}`), zIndexOffset: 500 }).addTo(revealLayer);
  }
  if (m.items.length) {
    toast(`📡 Ortung! ${m.items.length} Position${m.items.length > 1 ? 'en' : ''} für ${Math.round((m.until - m.now) / 1000)} s sichtbar`);
    vibrate([100, 50, 100]);
  }
}

// ---------- Rendering ----------
function setScreen(s) {
  const prev = document.body.dataset.screen;
  document.body.classList.remove('s-home', 's-lobby', 's-game', 's-ended');
  document.body.classList.add('s-' + s);
  document.body.dataset.screen = s;
  if (prev !== s) setTimeout(() => map.invalidateSize(), 30);
}

function render() {
  if (!st) return setScreen('home');
  document.body.classList.toggle('is-host', isHost());
  if (st.phase === 'lobby') { setScreen('lobby'); renderLobby(); }
  else if (st.phase === 'ended') { setScreen('ended'); renderGame(); renderEnd(); }
  else { setScreen('game'); renderGame(); }
}

const ZONE_SLIDERS = [
  { k: 'startSize', label: (s) => (s === 'square' ? 'Startzone Seitenlänge' : 'Startzone Radius'), min: 100, max: 5000, step: 50 },
  { k: 'finalSize', label: (s) => (s === 'square' ? 'Endzone Seitenlänge' : 'Endzone Radius'), min: 15, max: 500, step: 5 },
];
const RULE_SLIDERS = [
  { k: 'duration', label: 'Jagdzeit', min: 5, max: 180, step: 5, f: (v) => v + ' min' },
  { k: 'hideTime', label: 'Vorsprung (Versteckzeit)', min: 0, max: 15, step: 1, f: (v) => (v ? v + ' min' : 'keiner') },
  { k: 'phases', label: 'Schrumpf-Stufen', min: 1, max: 10, step: 1, f: (v) => String(v) },
  { k: 'revealInterval', label: 'Ortung alle', min: 15, max: 600, step: 15, f: fmtSec },
  { k: 'revealDuration', label: 'Ortung sichtbar für', min: 2, max: 30, step: 1, f: (v) => v + ' s' },
  { k: 'revealDelay', label: 'Gezeigte Position ist alt um', min: 0, max: 300, step: 10, f: (v) => (v ? fmtSec(v) : 'live') },
];

function buildSliders() {
  const mk = (box, list) => {
    for (const s of list) {
      const d = document.createElement('div');
      d.className = 'slider';
      d.innerHTML = `<div class="lbl"><span class="l"></span><b class="v"></b></div><input type="range" min="${s.min}" max="${s.max}" step="${s.step}">`;
      s.el = d;
      s.input = d.querySelector('input');
      s.input.addEventListener('input', () => onSlider(s));
      box.appendChild(d);
    }
  };
  mk($('#zoneSliders'), ZONE_SLIDERS);
  mk($('#ruleSliders'), RULE_SLIDERS);
}

function onSlider(s) {
  if (!isHost() || !draft) return;
  const v = Number(s.input.value);
  if (s.k === 'startSize' || s.k === 'finalSize') {
    const z = draft.zone;
    if (!z || !z.start) { toast('Zuerst die Startzone setzen.'); return; }
    if (s.k === 'startSize') {
      z.start.size = v;
      obstacleCache = null;
      if (z.final) z.final = clampFinal(draft.shape, z.start, z.final);
    } else {
      if (!z.final) { toast('Zuerst die Endzone setzen.'); return; }
      z.final = clampFinal(draft.shape, z.start, { ...z.final, size: Math.min(v, z.start.size) });
    }
    renderLobbyMap();
    debounceCheck();
  } else {
    draft[s.k] = v;
  }
  updateSliderLabels();
  pushSettings();
}

let checkTimer = null;
function debounceCheck() { clearTimeout(checkTimer); checkTimer = setTimeout(checkFinal, 700); }

let pushTimer = null;
function pushSettings() {
  clearTimeout(pushTimer);
  pushTimer = setTimeout(() => send({ t: 'settings', settings: draft }), 250);
}

function sliderVal(s, src) {
  if (s.k === 'startSize') return src.zone && src.zone.start ? src.zone.start.size : 500;
  if (s.k === 'finalSize') return src.zone && src.zone.final ? src.zone.final.size : 50;
  return src[s.k];
}

function updateSliderLabels() {
  const src = isHost() && draft ? draft : st.settings;
  for (const s of ZONE_SLIDERS) {
    const v = sliderVal(s, src);
    s.el.querySelector('.l').textContent = s.label(src.shape);
    s.el.querySelector('.v').textContent = fmtM(src.shape === 'square' ? v * 2 : v);
  }
  for (const s of RULE_SLIDERS) {
    s.el.querySelector('.l').textContent = s.label;
    s.el.querySelector('.v').textContent = s.f(src[s.k]);
  }
}

function renderLobby() {
  const host = isHost();
  if (host && !draft) draft = JSON.parse(JSON.stringify(st.settings));
  if (!host) draft = null;
  const src = host ? draft : st.settings;

  $('#lobbyCode').textContent = st.code;
  const ul = $('#playerList');
  ul.innerHTML = '';
  $('#playerCount').textContent = `(${st.players.length})`;
  for (const p of st.players) {
    const li = document.createElement('li');
    li.innerHTML = `<span class="dot ${p.online ? 'on' : ''}"></span><span class="pname">${p.id === st.hostId ? '👑 ' : ''}${esc(p.name)}${p.id === me.id ? ' <span class="muted">(du)</span>' : ''}</span>`;
    const chip = document.createElement('button');
    chip.className = 'chip ' + p.role;
    chip.textContent = p.role === 'seeker' ? 'Sucher' : 'Versteckt';
    chip.disabled = !host;
    chip.onclick = () => send({ t: 'role', playerId: p.id, role: p.role === 'seeker' ? 'hider' : 'seeker' });
    li.appendChild(chip);
    if (host && p.id !== me.id) {
      const crown = document.createElement('button');
      crown.className = 'x'; crown.textContent = '👑'; crown.title = 'Zum Host machen';
      crown.onclick = () => confirm(`${p.name} zum Host machen?`) && send({ t: 'makeHost', playerId: p.id });
      const x = document.createElement('button');
      x.className = 'x'; x.textContent = '✕'; x.title = 'Entfernen';
      x.onclick = () => confirm(`${p.name} entfernen?`) && send({ t: 'kick', playerId: p.id });
      li.append(crown, x);
    }
    ul.appendChild(li);
  }

  // Form
  document.querySelectorAll('#shapeSeg button').forEach((b) => {
    b.classList.toggle('on', b.dataset.v === src.shape);
    b.disabled = !host;
  });
  for (const s of [...ZONE_SLIDERS, ...RULE_SLIDERS]) {
    s.input.disabled = !host;
    if (document.activeElement !== s.input) s.input.value = sliderVal(s, src);
  }
  $('#outsideVisible').checked = src.outsideVisible;
  $('#caughtBecomeSeekers').checked = src.caughtBecomeSeekers;
  $('#outsideVisible').disabled = $('#caughtBecomeSeekers').disabled = !host;
  updateSliderLabels();

  const z = src.zone;
  let info = '';
  if (!z || !z.start) info = host ? 'Lege zuerst die Startzone fest.' : 'Der Host legt gerade die Zone fest …';
  else if (!z.final) info = host ? 'Jetzt noch die Endzone festlegen.' : '';
  else info = host ? 'Rot = Startzone, gestrichelt = Endzone (nur du siehst die Endzone).' : 'Die Endzone bleibt geheim 🤫 – sie wird im Spiel nach und nach sichtbar.';
  $('#zoneInfo').textContent = info;
  if (!host) $('#finalCheck').textContent = '';

  const seekers = st.players.filter((p) => p.role === 'seeker').length;
  const ready = z && z.start && z.final && seekers > 0 && seekers < st.players.length;
  $('#btnStart').disabled = !ready;
  $('#btnStart').textContent = ready ? 'Spiel starten' : !z || !z.start || !z.final ? 'Zone festlegen' : seekers === 0 ? 'Mind. 1 Sucher wählen' : 'Mind. 1 Versteckter nötig';
  renderLobbyMap();
}

let lastLobbyZoneKey = '';
function renderLobbyMap() {
  if (!st) return;
  const src = isHost() && draft ? draft : st.settings;
  zoneLayer.clearLayers();
  const z = src.zone;
  if (z && z.start) {
    const start = { ...z.start, shape: src.shape };
    shapeLayer(start, { color: '#ff3b3b', weight: 3, fillOpacity: 0.06, interactive: false }).addTo(zoneLayer);
    if (z.final && isHost()) {
      shapeLayer({ ...z.final, shape: src.shape }, { color: '#ffffff', weight: 2, dashArray: '6 6', fillOpacity: 0.12, interactive: false }).addTo(zoneLayer);
    }
    const key = [z.start.lat, z.start.lng, z.start.size, src.shape].join();
    if (key !== lastLobbyZoneKey) {
      lastLobbyZoneKey = key;
      fitZone();
    }
  }
}

function fitZone() {
  const z = st && (st.game ? st.game.zone : (isHost() && draft ? { ...draft.zone, shape: draft.shape } : { ...st.settings.zone, shape: st.settings.shape }));
  if (!z || !z.start) return;
  const cur = st.game ? zoneAtP(st.game.zone, shrinkInfo(st.game, now()).p) : { ...z.start, shape: z.shape };
  const s = cur.size * 1.1;
  const a = fromXY(cur, -s, -s), b = fromXY(cur, s, s);
  map.fitBounds([[a.lat, a.lng], [b.lat, b.lng]], { padding: [10, 10] });
}

function renderGame() {
  const p = meP();
  if (!p || !st.game) return;
  const badge = $('#roleBadge');
  if (p.caught && p.role !== 'seeker') { badge.className = 'badge caught'; badge.textContent = 'GEFANGEN · Zuschauer'; }
  else if (p.role === 'seeker') { badge.className = 'badge seeker'; badge.textContent = '🔦 SUCHER'; }
  else { badge.className = 'badge hider'; badge.textContent = '🫣 VERSTECKT'; }
  $('#btnCaughtSelf').classList.toggle('hidden', !(p.role === 'hider' && !p.caught && st.phase === 'running'));

  const ul = $('#gamePlayers');
  ul.innerHTML = '';
  const order = { seeker: 0, hider: 1 };
  for (const o of [...st.players].sort((a, b) => order[a.role] - order[b.role] || a.caught - b.caught)) {
    const li = document.createElement('li');
    const state = o.role === 'seeker' ? '<span class="chip seeker">Sucher</span>' : o.caught ? '<span class="chip caught">gefangen</span>' : o.outside ? '<span class="chip out">außerhalb</span>' : '<span class="chip hider">versteckt</span>';
    li.innerHTML = `<span class="dot ${o.online ? 'on' : ''}"></span><span class="pname">${esc(o.name)}${o.id === me.id ? ' <span class="muted">(du)</span>' : ''}</span>${state}`;
    if (p.role === 'seeker' && o.role === 'hider' && !o.caught && st.phase === 'running') {
      const b = document.createElement('button');
      b.className = 'small-btn danger';
      b.textContent = 'Gefangen!';
      b.onclick = () => confirm(`${o.name} wirklich gefangen?`) && send({ t: 'caught', playerId: o.id });
      li.appendChild(b);
    }
    ul.appendChild(li);
  }
  tick();
}

let lastZoneDraw = 0;
function drawGameZone() {
  if (!st || !st.game) return;
  const t = now();
  const info = shrinkInfo(st.game, t);
  const cur = zoneAtP(st.game.zone, info.p);
  zoneLayer.clearLayers();
  // Außenbereich abdunkeln
  const world = [[-85, -180], [-85, 180], [85, 180], [85, -180]];
  let hole;
  if (cur.shape === 'square') {
    const a = fromXY(cur, -cur.size, -cur.size), b = fromXY(cur, cur.size, cur.size);
    hole = [[a.lat, a.lng], [a.lat, b.lng], [b.lat, b.lng], [b.lat, a.lng]];
  } else {
    hole = [];
    for (let i = 0; i < 72; i++) {
      const a = (i / 72) * Math.PI * 2;
      const q = fromXY(cur, Math.cos(a) * cur.size, Math.sin(a) * cur.size);
      hole.push([q.lat, q.lng]);
    }
  }
  L.polygon([world, hole], { stroke: false, fillColor: '#ff0000', fillOpacity: 0.18, interactive: false }).addTo(zoneLayer);
  shapeLayer(cur, { color: '#ff3b3b', weight: 3, fill: false, interactive: false }).addTo(zoneLayer);
  if (!info.done) {
    const next = zoneAtP(st.game.zone, info.nextP);
    shapeLayer(next, { color: '#ffffff', weight: 2, dashArray: '8 6', fill: false, interactive: false }).addTo(zoneLayer);
  }
  return { info, cur };
}

function tick() {
  if (!st) return;
  // abgelaufene Marker entfernen
  if (revealUntil && Date.now() > revealUntil) { revealLayer.clearLayers(); revealUntil = 0; }
  for (const [id, e] of live) if (Date.now() - e.at > 20000) removeLive(id);

  if (!(st.game && (st.phase === 'hiding' || st.phase === 'running' || st.phase === 'ended'))) return;
  const t = now();
  const g = st.game;
  const p = meP();
  if (Date.now() - lastZoneDraw > 1000) {
    lastZoneDraw = Date.now();
    const r = drawGameZone();
    if (r && st.phase !== 'ended') {
      const { info, cur } = r;
      let zs;
      if (st.phase === 'hiding') zs = `Zone schrumpft ab Jagdbeginn`;
      else if (info.done) zs = '🔴 Endzone erreicht';
      else if (info.shrinking) zs = `🔻 Zone schrumpft … (${fmt(info.shrinkEndAt - t)})`;
      else zs = `Zone schrumpft in ${fmt(info.shrinkStartAt - t)}`;
      $('#zoneStatus').textContent = zs;
      const out = p && myPos && p.role === 'hider' && !p.caught && !inside(cur, myPos);
      const w = $('#outsideWarn');
      w.classList.toggle('hidden', !out);
      if (out) w.textContent = `⚠️ Außerhalb der Zone! ${st.settings.outsideVisible ? 'Sucher sehen dich LIVE.' : 'Zurück in die Zone!'} (${fmtM(-(cur.size - shapeDist(cur.shape, cur, myPos)))})`;
    }
  }
  if (st.phase === 'hiding') {
    $('#timer').textContent = fmt(g.huntAt - t);
    $('#revealStatus').textContent = 'Versteckphase';
    const eyes = p && p.role === 'seeker';
    $('#eyesClosed').classList.toggle('hidden', !eyes);
    $('#eyesTimer').textContent = fmt(g.huntAt - t);
  } else if (st.phase === 'running') {
    $('#eyesClosed').classList.add('hidden');
    $('#timer').textContent = fmt(g.endAt - t);
    $('#revealStatus').textContent = revealUntil ? '📡 Ortung sichtbar!' : `📡 Ortung in ${fmt(g.nextRevealAt - t)}`;
  } else {
    $('#eyesClosed').classList.add('hidden');
    $('#outsideWarn').classList.add('hidden');
  }
}
setInterval(tick, 250);

function renderEnd() {
  const g = st.game;
  $('#winner').textContent = g.winner === 'seekers' ? '🔦 Die Sucher gewinnen!' : g.winner === 'hiders' ? '🫣 Die Versteckten gewinnen!' : '🏁 Spiel beendet';
  $('#endReason').textContent = g.endReason || '';
  const ul = $('#endList');
  ul.innerHTML = '';
  const startRole = (p) => (p.caught ? 'hider' : p.role);
  for (const p of st.players) {
    const li = document.createElement('li');
    let s;
    if (startRole(p) === 'seeker') s = '<span class="chip seeker">Sucher</span>';
    else if (p.caught) {
      const by = p.caughtBy ? st.players.find((x) => x.id === p.caughtBy) : null;
      s = `<span class="chip caught">gefangen nach ${fmt(p.caughtAt - g.huntAt)}${by ? ' von ' + esc(by.name) : ''}</span>`;
    } else s = '<span class="chip hider">überlebt 🏆</span>';
    li.innerHTML = `<span class="pname">${esc(p.name)}</span>${s}`;
    ul.appendChild(li);
  }
}

// ---------- UI-Events ----------
buildSliders();
$('#name').value = me.name;
const urlCode = new URLSearchParams(location.search).get('code');
if (urlCode) $('#code').value = urlCode;

function needName() {
  const n = $('#name').value.trim();
  if (!n) { $('#homeErr').textContent = 'Bitte gib einen Namen ein.'; $('#name').focus(); return null; }
  me.name = localStorage.mhName = n.slice(0, 20);
  return me.name;
}

$('#btnCreate').onclick = async () => {
  if (!needName()) return;
  $('#homeErr').textContent = '';
  try {
    const r = await fetch('/api/create', { method: 'POST' });
    const d = await r.json();
    if (!d.code) throw new Error(d.error || 'Fehler');
    enterLobby(d.code);
  } catch (e) { $('#homeErr').textContent = 'Lobby konnte nicht erstellt werden: ' + e.message; }
};
$('#btnJoin').onclick = async () => {
  if (!needName()) return;
  const code = $('#code').value.trim();
  if (!/^\d{4}$/.test(code)) { $('#homeErr').textContent = 'Der Code hat 4 Ziffern.'; return; }
  try {
    const d = await (await fetch('/api/exists?code=' + code)).json();
    if (!d.exists) { $('#homeErr').textContent = 'Keine Lobby mit diesem Code gefunden.'; return; }
  } catch {}
  $('#homeErr').textContent = '';
  enterLobby(code);
};
$('#code').addEventListener('keydown', (e) => e.key === 'Enter' && $('#btnJoin').click());

function enterLobby(code) {
  history.replaceState(null, '', '?code=' + code);
  startGPSOnce();
  connect(code);
}
let gpsStarted = false;
function startGPSOnce() { if (!gpsStarted) { gpsStarted = true; startGPS(); } }

$('#btnLeave').onclick = () => confirm('Lobby verlassen?') && leave();
$('#btnLeave2').onclick = () => leave();
$('#btnShare').onclick = async () => {
  const url = `${location.origin}/?code=${st.code}`;
  const text = `Komm in meine Manhunt-Lobby! Code: ${st.code}`;
  try {
    if (navigator.share) await navigator.share({ title: 'Manhunt', text, url });
    else { await navigator.clipboard.writeText(`${text} ${url}`); toast('Link kopiert!'); }
  } catch {}
};
document.querySelectorAll('#shapeSeg button').forEach((b) => (b.onclick = () => {
  if (!isHost() || !draft) return;
  draft.shape = b.dataset.v;
  if (draft.zone && draft.zone.start && draft.zone.final) draft.zone.final = clampFinal(draft.shape, draft.zone.start, draft.zone.final);
  lastLobbyZoneKey = '';
  pushSettings();
  renderLobby();
  checkFinal();
}));
$('#outsideVisible').onchange = (e) => { draft.outsideVisible = e.target.checked; pushSettings(); };
$('#caughtBecomeSeekers').onchange = (e) => { draft.caughtBecomeSeekers = e.target.checked; pushSettings(); };
$('#btnStartHere').onclick = () => {
  if (!myPos) return toast('Noch kein GPS-Signal – Standort erlauben und kurz warten.');
  setStart(myPos);
  pushSettings();
  renderLobby();
};
$('#btnPickStart').onclick = () => setPick(pickMode === 'start' ? null : 'start');
$('#btnPickFinal').onclick = () => {
  if (!draft.zone || !draft.zone.start) return toast('Zuerst die Startzone setzen.');
  setPick(pickMode === 'final' ? null : 'final');
};
$('#btnRandomFinal').onclick = randomFinal;
$('#btnRandomSeeker').onclick = () => send({ t: 'randomSeekers', count: Number($('#seekerCount').value) || 1 });
$('#btnStart').onclick = () => {
  clearTimeout(pushTimer);
  if (draft) send({ t: 'settings', settings: draft });
  send({ t: 'start' });
};
$('#btnPlayers').onclick = () => $('#sheet').classList.remove('hidden');
$('#btnCloseSheet').onclick = () => $('#sheet').classList.add('hidden');
$('#btnCaughtSelf').onclick = () => confirm('Wurdest du wirklich gefangen?') && send({ t: 'caught', playerId: me.id });
$('#btnEnd').onclick = () => confirm('Spiel wirklich für alle beenden?') && send({ t: 'end' });
$('#btnBackLobby').onclick = () => send({ t: 'lobby' });
$('#btnCenter').onclick = () => myPos && map.setView([myPos.lat, myPos.lng], Math.max(map.getZoom(), 17));
$('#btnZoneFit').onclick = fitZone;

// Automatisch wieder in die letzte Lobby (z. B. nach Neuladen)
const saved = localStorage.mhCode;
if (saved && me.name && (!urlCode || urlCode === saved)) enterLobby(saved);
else setScreen('home');
