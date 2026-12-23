/* Plattenwart – Oberfläche: Import, Warteschlange, Deck, Filter, Set, Export. */
{
  const $ = id => document.getElementById(id), KEYS = [], MOODS = ['Aggressiv', 'Treibend', 'Euphorisch', 'Groovig', 'Fröhlich', 'Hypnotisch', 'Düster', 'Deep', 'Warm', 'Melancholisch'];
  const EN = plattenwartEngine(), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const camelotOf = {}, nameOf = {};
  for (let r = 0; r < 12; r++) for (const m of [true, false]) { const c = EN.camelot(r, m), n = EN.keyName(r, m); camelotOf[n] = c; nameOf[c] = n; }
  for (let i = 1; i <= 12; i++) KEYS.push(i + 'A', i + 'B');
  const CUE = { start: ['#58b98a', [70, 190, 130]], bass: ['#a58ad8', [150, 110, 240]], break: ['#5f9fdc', [60, 140, 255]], drop: ['#e0604c', [255, 80, 50]], outro: ['#d9b24c', [240, 190, 40]], own: ['#c9ccd0', [220, 220, 220]] };
  const fmt = s => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s % 60).padStart(2, '0'); };
  const bpmTxt = b => b.toLocaleString('de-DE', { maximumFractionDigits: 2 });
  const num = v => { const n = parseFloat(String(v).replace(',', '.')); return isFinite(n) ? n : null; };
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const fitsDeck = t => cur && cur.r && t.r && t !== cur && keyDist(cur.r.camelot, t.r.camelot) <= 1;

  let tracks = [], cur = null, set = [], shown = 200, grp = 'all', undo = [], prefs = {};
  const byId = new Map();

  // ---------- Speicher: Analyse und Änderungen bleiben im Browser ----------
  let db = null;
  const dbReady = new Promise(r => { try { const q = indexedDB.open('plattenwart', 1); q.onupgradeneeded = () => { q.result.createObjectStore('tracks', { keyPath: 'id' }); q.result.createObjectStore('misc'); }; q.onsuccess = () => { db = q.result; r(); }; q.onerror = () => r(); q.onblocked = () => r(); } catch { r(); } });
  const store = (n, f) => { if (db) try { f(db.transaction(n, 'readwrite').objectStore(n)); } catch { /* privater Modus */ } };
  const read = (n, f) => new Promise(r => { if (!db) return r(null); try { const q = f(db.transaction(n).objectStore(n)); q.onsuccess = () => r(q.result); q.onerror = () => r(null); } catch { r(null); } });
  const saveTrack = t => { if (t.demo || !t.r) return; const { file, url, el: _, work, ...o } = t; store('tracks', s => s.put(o)); };
  const saveSet = () => { if (!tracks.some(t => t.demo)) store('misc', s => s.put({ name: $('setName').value, ids: set }, 'set')); };
  try { prefs = JSON.parse(localStorage.getItem('plattenwart') || '{}'); } catch { /* leer */ }
  const savePrefs = () => { try { localStorage.setItem('plattenwart', JSON.stringify(prefs)); } catch { /* egal */ } };

  // ---------- Tags lesen (ID3, FLAC, MP4) ----------
  function readTags(buf) {
    const u = new Uint8Array(buf), v = new DataView(buf), out = {}, str = (o, n) => String.fromCharCode(...u.subarray(o, o + n));
    const text = (b) => { const e = b[0], d = b.subarray(1); const s = e === 1 ? new TextDecoder('utf-16').decode(d) : e === 2 ? new TextDecoder('utf-16be').decode(d) : new TextDecoder(e === 3 ? 'utf-8' : 'windows-1252').decode(d); return s.replace(/^\uFEFF/, '').split('\0')[0].trim(); };
    const put = (k, s) => { if (s && !out[k]) out[k] = s; };
    const id3 = o => {
      const ver = u[o + 3], ss = p => (u[p] << 21) | (u[p + 1] << 14) | (u[p + 2] << 7) | u[p + 3], end = Math.min(u.length, o + 10 + ss(o + 6)); let p = o + 10; const M = { TIT2: 'title', TPE1: 'artist', TALB: 'album', TCON: 'genre', TT2: 'title', TP1: 'artist', TAL: 'album', TCO: 'genre' };
      if (u[o + 5] & 64) p += ver === 4 ? ss(p) : v.getUint32(p) + 4;
      while (p + 10 < end && u[p]) { const old = ver === 2, id = str(p, old ? 3 : 4), n = old ? (u[p + 3] << 16) | (u[p + 4] << 8) | u[p + 5] : ver === 4 ? ss(p + 4) : v.getUint32(p + 4), h = old ? 6 : 10; if (n <= 0 || p + h + n > end) break; if (M[id]) put(M[id], text(u.subarray(p + h, p + h + n))); p += h + n; }
    };
    try {
      if (str(0, 3) === 'ID3') id3(0);
      else if (str(0, 4) === 'fLaC') { let p = 4, last = false; while (!last && p + 4 < u.length) { last = u[p] > 127; const ty = u[p] & 127, n = (u[p + 1] << 16) | (u[p + 2] << 8) | u[p + 3]; p += 4; if (ty === 4) { let q = p + 4 + v.getUint32(p, true), c = v.getUint32(q, true); q += 4; while (c--) { const l = v.getUint32(q, true), s = new TextDecoder().decode(u.subarray(q + 4, q + 4 + l)), i = s.indexOf('='), k = s.slice(0, i).toLowerCase(); if (['title', 'artist', 'album', 'genre'].includes(k)) put(k, s.slice(i + 1)); q += 4 + l; } } p += n; } }
      else if (str(0, 4) === 'RIFF' || str(0, 4) === 'FORM') { const le = u[0] === 82; let p = 12; while (p + 8 < u.length) { const n = v.getUint32(p + 4, le), id = str(p, 4).toUpperCase(); if (id === 'ID3 ' && str(p + 8, 3) === 'ID3') id3(p + 8); p += 8 + n + (n & 1); } }
      else if (str(4, 4) === 'ftyp') { const M = { '\xa9nam': 'title', '\xa9ART': 'artist', '\xa9alb': 'album', '\xa9gen': 'genre' }; const walk = (a, b) => { let p = a; while (p + 8 <= b) { let n = v.getUint32(p); const id = str(p + 4, 4); if (n < 8) break; if (['moov', 'udta', 'ilst'].includes(id)) walk(p + 8, p + n); else if (id === 'meta') walk(p + 12, p + n); else if (M[id] && str(p + 12, 4) === 'data') put(M[id], new TextDecoder().decode(u.subarray(p + 24, p + n))); p += n; } }; walk(0, u.length); }
    } catch { /* beschädigte Tags: Dateiname genügt */ }
    return out;
  }
  const fromName = n => { const s = n.replace(/\.[^.]+$/, '').replace(/_/g, ' ').replace(/^\d{1,3}[\s.\-]+(?=\D)/, ''), i = s.indexOf(' - '); return i > 0 ? { artist: s.slice(0, i).trim(), title: s.slice(i + 3).trim() } : { title: s.trim(), artist: '' }; };

  // AIFF kann Chrome nicht dekodieren: unkomprimierte Varianten selbst in WAV umpacken.
  function aiffToWav(buf) {
    const v = new DataView(buf), id = p => String.fromCharCode(v.getUint8(p), v.getUint8(p + 1), v.getUint8(p + 2), v.getUint8(p + 3)); let p = 12, ch, bits, sr, data, n = 0, le = false;
    while (p + 8 <= v.byteLength) {
      const s = v.getUint32(p + 4), k = id(p), d = p + 8;
      if (k === 'COMM') { ch = v.getUint16(d); bits = v.getUint16(d + 6); sr = Math.round(v.getUint32(d + 10) * 2 ** (v.getUint16(d + 8) - 16383 - 31)); if (id(8) === 'AIFC') { const c = id(d + 18); le = c === 'sowt'; if (c !== 'NONE' && !le) throw new Error('Komprimiertes AIFF wird nicht unterstützt'); } }
      if (k === 'SSND') { data = d + 8 + v.getUint32(d); n = Math.min(s - 8, v.byteLength - data); }
      p = d + s + (s & 1);
    }
    if (!data || ![16, 24, 32].includes(bits)) throw new Error('AIFF-Variante wird nicht unterstützt');
    const B = bits / 8, o = new Uint8Array(44 + n - n % B), w = new DataView(o.buffer), src = new Uint8Array(buf, data, n - n % B); wavHead(w, src.length, sr, ch, bits);
    if (le) o.set(src, 44); else for (let i = 0; i < src.length; i += B) for (let j = 0; j < B; j++) o[44 + i + j] = src[i + B - 1 - j];
    return o.buffer;
  }
  function wavHead(w, n, sr, ch, bits) { const s = (o, t) => [...t].forEach((c, i) => w.setUint8(o + i, c.charCodeAt(0))); s(0, 'RIFF'); w.setUint32(4, 36 + n, true); s(8, 'WAVEfmt '); w.setUint32(16, 16, true); w.setUint16(20, 1, true); w.setUint16(22, ch, true); w.setUint32(24, sr, true); w.setUint32(28, sr * ch * bits / 8, true); w.setUint16(32, ch * bits / 8, true); w.setUint16(34, bits, true); s(36, 'data'); w.setUint32(40, n, true); }

  // ---------- Warteschlange ----------
  const workerSrc = `const E=(${plattenwartEngine})(),D=(${plattenwartDemo})();onmessage=e=>{const m=e.data;try{let x=m.x,sr=m.sr,pcm;if(m.demo!=null){const d=D.render(m.demo);x=d.x;sr=d.sr;pcm=Int16Array.from(x,v=>Math.max(-1,Math.min(1,v))*32767)}const r=E.analyze(x,sr);postMessage({r,pcm},pcm?[pcm.buffer]:[])}catch(q){postMessage({err:q.message})}}`;
  const cores = navigator.hardwareConcurrency || 4, LANES = /Mobi|Android/i.test(navigator.userAgent) ? 1 : clamp(Math.floor(cores / 2), 1, 4);
  const wurl = URL.createObjectURL(new Blob([workerSrc], { type: 'text/javascript' })), lanes = [];
  const queue = []; let done = 0, total = 0, t0 = 0;
  const run = (w, msg, tr) => new Promise((ok, no) => { w.onmessage = e => (e.data.err ? no(new Error(e.data.err)) : ok(e.data)); w.onerror = e => no(new Error(e.message || 'Analyse abgebrochen')); w.postMessage(msg, tr || []); });
  async function analyse(t, w) {
    if (t.demo) { const d = await run(w, { demo: t.demoNo }), h = new ArrayBuffer(44); wavHead(new DataView(h), d.pcm.byteLength, 22050, 1, 16); t.file = new Blob([h, d.pcm.buffer], { type: 'audio/wav' }); return d.r; }
    if (t.file.size > 6e8) throw new Error('Datei ist größer als 600 MB');
    let buf; try { buf = await t.file.arrayBuffer(); } catch { throw new Error('Datei lässt sich nicht öffnen'); } const tag = readTags(buf), fn = fromName(t.name);
    t.title = tag.title || fn.title; t.artist = tag.artist || (tag.title ? '' : fn.artist); t.album = tag.album || ''; t.genre = tag.genre || '';
    if (/\.aiff?$/i.test(t.name)) buf = aiffToWav(buf);
    let a; try { a = await new OfflineAudioContext(1, 1, 22050).decodeAudioData(buf); } catch { throw new Error('Format kann der Browser nicht lesen'); }
    if (a.duration > 1500) throw new Error('Länger als 25 Minuten, vermutlich ein ganzer Mix');
    const x = new Float32Array(a.length), n = a.numberOfChannels; for (let c = 0; c < n; c++) { const d = a.getChannelData(c); for (let i = 0; i < x.length; i++) x[i] += d[i] / n; }
    return (await run(w, { x, sr: a.sampleRate }, [x.buffer])).r;
  }
  async function lane(i) {
    while (queue.length) {
      const t = queue.shift(); if (!byId.has(t.id)) continue;
      t.st = 'work'; paintRow(t);
      try { lanes[i].w = lanes[i].w || new Worker(wurl); t.r = await analyse(t, lanes[i].w); t.auto = { bpm: t.r.bpm, camelot: t.r.camelot, energy: t.r.energy, mood: t.r.mood }; t.eMan = false; if (relative()) t.r.energy = autoEnergy(t); delete t.r.feat; t.st = 'ok'; saveTrack(t); }
      catch (e) { t.st = 'err'; t.err = e.message; if (lanes[i].w) { lanes[i].w.terminate(); lanes[i].w = null; } }
      if (!byId.has(t.id)) continue;
      done++; paintRow(t); progress(); if (!cur && t.st === 'ok') load(t); if (t.demo && done === total) demoSet();
    }
    lanes[i].busy = false; if (lanes.every(l => !l.busy)) { lanes.forEach(l => { if (l.w) l.w.terminate(); l.w = null; }); rescale(); progress(); paintNav(); refresh(); paintDeck(); paintSet(); }
  }
  function pump() { if (!t0) t0 = Date.now(); for (let i = 0; i < LANES; i++) { lanes[i] = lanes[i] || { busy: false }; if (!lanes[i].busy && queue.length) { lanes[i].busy = true; lane(i); } } progress(); }
  function progress() {
    const act = done < total, bad = tracks.filter(t => t.st === 'err').length, demo = tracks.some(t => t.demo); $('bar').hidden = !act; $('bar').firstElementChild.style.width = (total ? done / total * 100 : 0) + '%';
    if (act) { const left = done > 3 ? (Date.now() - t0) / done * (total - done) / 1000 : 0; $('status').textContent = demo ? `Beispielmusik wird analysiert: ${done} von ${total}` : `${done} von ${total} Tracks analysiert${left ? ', noch etwa ' + (left > 90 ? Math.round(left / 60) + ' Minuten' : Math.max(5, Math.round(left / 5) * 5) + ' Sekunden') : ''}`; }
    else { t0 = 0; const n = tracks.filter(t => t.r).length, off = tracks.some(t => t.r && !t.file); $('status').textContent = demo ? '' : `${n.toLocaleString('de-DE')} Tracks analysiert${bad ? `, ${bad} nicht lesbar` : ''}${off ? '. Zum Abspielen den Ordner erneut hinzufügen.' : ''}`; }
    $('note').hidden = !demo;
  }

  // ---------- Import ----------
  const AUDIO = /\.(mp3|wav|flac|m4a|aac|ogg|opus|aiff?|mp4)$/i;
  function addFiles(list) {
    const ok = list.filter(f => AUDIO.test(f.path) && !f.path.split('/').pop().startsWith('._')); if (!ok.length) { $('status').textContent = 'In der Auswahl sind keine Musikdateien (MP3, WAV, FLAC, M4A, AIFF, OGG).'; return; }
    if (tracks.some(t => t.demo)) { stop(); queue.length = 0; tracks = tracks.filter(t => !t.demo); byId.forEach((t, k) => { if (t.demo) byId.delete(k); }); set = []; undo = []; cur = null; done = total = 0; $('undo').disabled = true; ranks = []; lv.clear(); paintDeck(); }
    if (done === total) { done = total = 0; }
    ok.sort((a, b) => a.path.localeCompare(b.path, 'de', { numeric: true }));
    for (const { file, path } of ok) {
      const id = path + '|' + file.size, old = byId.get(id); if (old) { old.file = file; if (old.st === 'err') { old.st = 'wait'; queue.push(old); total++; } continue; }
      const i = path.indexOf('/'), name = path.split('/').pop(), t = { id, path, root: i > 0 ? path.slice(0, i) : '', rel: i > 0 ? path.slice(i + 1) : path, name, size: file.size, file, st: 'wait', ...fromName(name) };
      tracks.push(t); byId.set(id, t); queue.push(t); total++;
    }
    if (cur && !audio.src) load(cur); grp = 'all'; paintNav(); refresh(); pump(); paintSet();
  }
  for (const id of ['dir', 'files']) $(id).onchange = e => { addFiles([...e.target.files].map(f => ({ file: f, path: f.webkitRelativePath || f.name }))); e.target.value = ''; };
  let depth = 0; const hasFiles = e => e.dataTransfer && [...e.dataTransfer.types].includes('Files');
  addEventListener('dragenter', e => { if (hasFiles(e)) { depth++; $('drop').hidden = false; } }); addEventListener('dragleave', () => { if (--depth <= 0) { depth = 0; $('drop').hidden = true; } }); addEventListener('dragover', e => e.preventDefault());
  addEventListener('drop', async e => {
    e.preventDefault(); depth = 0; $('drop').hidden = true; const out = [];
    const walk = async (n, p) => { if (n.isFile) out.push({ file: await new Promise((a, b) => n.file(a, b)), path: p + n.name }); else { const r = n.createReader(); for (;;) { const l = await new Promise((a, b) => r.readEntries(a, b)); if (!l.length) break; for (const c of l) await walk(c, p + n.name + '/'); } } };
    const roots = [...e.dataTransfer.items].map(i => i.webkitGetAsEntry && i.webkitGetAsEntry()).filter(Boolean); try { for (const r of roots) await walk(r, ''); } catch { /* unlesbarer Ordner */ } if (out.length || roots.length) addFiles(out);
  });

  // ---------- Energie 1 bis 10 ----------
  // Skala "own": Rang in der eigenen Sammlung (je 10 % pro Stufe). Skala "fix": fester Maßstab der Engine. Von Hand gesetzte Werte bleiben.
  let ranks = [];
  const relative = () => prefs.scale !== 'fix' && ranks.length >= 10;
  function autoEnergy(t) { if (!relative()) return t.auto ? t.auto.energy : t.r.energy; let a = 0, b = ranks.length; while (a < b) { const m = (a + b) >> 1; if (ranks[m] < t.r.raw) a = m + 1; else b = m; } return clamp(1 + Math.floor(a / ranks.length * 10), 1, 10); }
  function rescale() { const L = tracks.filter(t => t.r); ranks = L.map(t => t.r.raw).sort((a, b) => a - b); for (const t of L) if (!t.eMan) t.r.energy = autoEnergy(t); }

  // ---------- Bewertung: Was passt danach? ----------
  function keyDist(a, b) { const n = (parseInt(b) - parseInt(a) + 12) % 12, d = Math.min(n, 12 - n), s = a.slice(-1) === b.slice(-1); if (s) return d <= 1 ? (d ? 0.5 : 0) : d === 2 ? 2 : 4; return d === 0 ? 0.6 : d === 1 ? 2 : 4.5; }
  function bpmGap(a, b) { return Math.min(...[1, 2, 0.5].map(k => Math.abs(b * k / a - 1) * 100 + (k === 1 ? 0 : 2))); }
  const cost = (a, b, e) => keyDist(a.r.camelot, b.r.camelot) + Math.max(0, bpmGap(a.r.bpm, b.r.bpm) - 1) * 0.55 + Math.abs(b.r.energy - e) * 0.7 + (a.artist && a.artist === b.artist ? 1.5 : 0);

  // ---------- Liste ----------
  const GROUPS = [['all', 'Alle Tracks'], ['Energie'], ['Stimmung'], ...MOODS.map(m => ['m' + m, m])];
  const inGroup = (t, g) => { if (g === 'all') return true; if (g === 'err') return t.st === 'err'; return !!t.r && t.r.mood === g.slice(1); };
  const lv = new Set(); // gewählte Energiestufen, leer = alle
  const keyNo = t => parseInt(t.r.camelot) * 2 + (t.r.camelot.endsWith('B') ? 1 : 0);
  // Spalten: [Schlüssel, Name, Breite, Sortierwert, Klasse]
  const COLS = [['title', 'Titel', '', t => t.title.toLowerCase()], ['artist', 'Künstler', '18%', t => (t.artist || '').toLowerCase(), 'c-artist'], ['', 'Vorschau', '120px', null, 'c-wave'], ['bpm', 'BPM', '64px', t => t.r.bpm, 'n'], ['key', 'Tonart', '62px', keyNo], ['energy', 'Energie', '120px', t => t.r.energy, 'c-energy'], ['mood', 'Stimmung', '112px', t => t.r.mood, 'c-mood'], ['dur', 'Dauer', '58px', t => t.r.dur, 'n c-dur'], ['', '', '42px', null]];
  let sort = { col: '', dir: 1 };
  function filtered() {
    const q = $('q').value.trim().toLowerCase().split(/\s+/).filter(Boolean), a = num($('bMin').value), b = num($('bMax').value), fit = $('fit').checked && cur && cur.r;
    const l = tracks.filter(t => { const h = `${t.title} ${t.artist} ${t.path || ''} ${t.genre || ''}`.toLowerCase(); if (!inGroup(t, grp) || !q.every(w => h.includes(w))) return false; if (!t.r) return !a && !b && !fit && !lv.size; return (!lv.size || lv.has(t.r.energy)) && (!a || t.r.bpm >= a) && (!b || t.r.bpm <= b) && (!fit || (fitsDeck(t) && bpmGap(cur.r.bpm, t.r.bpm) <= 6)); });
    const c = COLS.find(c => c[0] && c[0] === sort.col), k = c ? c[3] : fit ? t => cost(cur, t, cur.r.energy) : null, d = c ? sort.dir : 1;
    if (k) { const v = new Map(l.map(t => [t, t.r || c && (c[0] === 'title' || c[0] === 'artist') ? k(t) : null])); l.sort((x, y) => { const p = v.get(x), r = v.get(y); if (p === null || r === null) return (p === null) - (r === null); return d * (typeof p === 'string' ? p.localeCompare(r, 'de') : p - r); }); }
    return l;
  }
  function paintHead() {
    const h = $('head'); h.textContent = ''; for (const [k, n, w, , cl] of COLS) { const th = el('th', cl || ''); if (w) th.style.width = w; const b = el(k ? 'button' : 'span', '', n + (k && sort.col === k ? (sort.dir > 0 ? ' ↑' : ' ↓') : '')); if (k) { if (sort.col === k) th.setAttribute('aria-sort', sort.dir > 0 ? 'ascending' : 'descending'); b.onclick = () => { sort = sort.col !== k ? { col: k, dir: 1 } : sort.dir > 0 ? { col: k, dir: -1 } : { col: '', dir: 1 }; prefs.sort2 = sort; savePrefs(); paintHead(); refresh(); }; } else { b.style.cssText = 'padding:0 8px;color:var(--dim)'; } th.append(b); h.append(th); }
  }
  function paintNav() {
    const N = $('nav'), S = $('grp'), G = [...GROUPS]; if (tracks.some(t => t.st === 'err')) G.splice(1, 0, ['err', 'Nicht lesbar']); else if (grp === 'err') grp = 'all'; N.textContent = ''; S.textContent = ''; let box = S;
    $('enTools').textContent = ''; enBox($('enTools'));
    for (const [g, n] of G) { if (!n) { N.append(el('h2', '', g)); if (g === 'Energie') { enBox(N); continue; } box = el('optgroup'); box.label = g; S.append(box); continue; } const c = tracks.filter(t => inGroup(t, g)).length, b = el('button', c ? '' : 'none', n), o = el('option', '', `${n} (${c})`); b.append(el('span', '', c.toLocaleString('de-DE'))); b.setAttribute('aria-current', g === grp && !(g === 'all' && lv.size)); b.onclick = () => pick(g); N.append(b); o.value = g; box.append(o); }
    S.value = grp;
  }
  function enBox(box) {
    const n = new Array(11).fill(0); for (const t of tracks) if (t.r && inGroup(t, grp)) n[t.r.energy]++;
    const L = el('div', 'lv'); for (let i = 1; i <= 10; i++) { const b = el('button', `e${i}${n[i] ? '' : ' none'}`); b.append(el('b', '', i), el('span', '', n[i] > 9999 ? '9999+' : n[i])); b.setAttribute('aria-pressed', lv.has(i)); b.setAttribute('aria-label', `Energie ${i}, ${n[i]} Tracks`); b.onclick = () => { if (!lv.delete(i)) lv.add(i); shown = 200; $('pane').scrollTop = 0; paintNav(); refresh(); }; L.append(b); }
    const w = el('label', 'scale', 'Maßstab'), s = el('select'); for (const [v, t] of [['own', 'Meine Sammlung'], ['fix', 'Fester Maßstab']]) { const o = el('option', '', t); o.value = v; s.append(o); } s.value = prefs.scale === 'fix' ? 'fix' : 'own'; s.onchange = () => { prefs.scale = s.value; savePrefs(); rescale(); paintNav(); refresh(); paintDeck(); paintSet(); }; w.append(s); box.append(L, w);
  }
  const pick = g => { if (g === 'all') lv.clear(); grp = g; shown = 200; $('pane').scrollTop = 0; paintNav(); refresh(); };
  function bars(c, r, h) {
    const w = c.clientWidth, d = Math.min(2, devicePixelRatio || 1); if (!w) return null; c.width = w * d; c.height = h * d; const g = c.getContext('2d'); g.scale(d, d);
    const W = r.wave, n = W.length / 3, mid = h / 2; const bw = 1; for (let x = 0; x < w; x += bw) { const a = Math.floor(x / w * n), b = Math.max(a + 1, Math.floor((x + bw) / w * n)); [['#2f62c9', 1], ['#cf8a45', 0.7], ['#eceff2', 0.38]].forEach(([col, k], j) => { let v = 0; for (let i = a; i < b; i++) v = Math.max(v, W[i * 3 + j]); const q = v / 255 * mid * k; g.fillStyle = col; g.fillRect(x, mid - q, bw, 2 * q); }); }
    return g;
  }
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); const t = byId.get(e.target.dataset.id); if (t && t.r) bars(e.target, t.r, 20); } }), { rootMargin: '200px' });
  function fillRow(tr, t) {
    tr.className = (t === cur ? 'sel ' : '') + (t.st === 'err' ? 'err' : ''); tr.textContent = ''; const td = (cl, x) => { const d = el('td', cl, x); tr.append(d); return d; };
    const T = td('', t.title); T.title = t.path || t.title; T.append(el('span', 'sub dim', t.artist || '')); td('c-artist dim', t.artist || '');
    if (!t.r) { const m = td('dim', t.st === 'err' ? t.err : t.st === 'work' ? 'Wird analysiert' : 'Wartet'); m.colSpan = 7; if (t.st === 'err') m.className = ''; return; }
    const c = el('canvas'); c.dataset.id = t.id; td('c-wave').append(c); io.observe(c);
    const b = td('n', (t.r.steady ? '' : '~') + t.r.bpm.toLocaleString('de-DE', { maximumFractionDigits: 1 })); b.title = bpmTxt(t.r.bpm) + ' BPM' + (t.r.steady ? '' : ', Tempo schwankt oder ist unsicher');
    const k = td(fitsDeck(t) ? 'fits' : '', t.r.camelot); k.title = nameOf[t.r.camelot] + (fitsDeck(t) ? ', passt zum Track im Deck' : '');
    const e = el('div', 'en e' + t.r.energy), i = el('i'); e.title = `Energie ${t.r.energy} von 10${t.eMan ? ', von dir gesetzt' : ''}`; i.style.setProperty('--e', t.r.energy); e.append(el('b', '', t.r.energy), i); td('c-energy').append(e); td('c-mood', t.r.mood); td('n c-dur dim', fmt(t.r.dur));
    const inn = set.includes(t.id), p = el('button', 'add' + (inn ? ' in' : ''), inn ? '✓' : '+'); p.title = inn ? 'Aus dem Set entfernen' : 'Zum Set hinzufügen'; p.setAttribute('aria-label', `${t.title}: ${p.title}`); p.onclick = ev => { ev.stopPropagation(); pushUndo(); set = inn ? set.filter(x => x !== t.id) : [...set, t.id]; paintSet(true); }; p.ondblclick = ev => ev.stopPropagation(); const z = td('', null); z.style.padding = '0'; z.append(p);
  }
  const rows = new Map(); let soon = 0, view = [];
  function paintRow(t) { const li = rows.get(t.id); if (li) fillRow(li, t); if (!soon) soon = setTimeout(() => { soon = 0; paintNav(); count(); }, 500); }
  function count(l) { l = l || filtered(); $('count').textContent = `${l.length.toLocaleString('de-DE')} Track${l.length === 1 ? '' : 's'}`; return l; }
  function append(a, b) { for (const t of view.slice(a, b)) { const tr = el('tr'); rows.set(t.id, tr); tr.onclick = () => { if (t.r && t !== cur) load(t, !audio.paused); }; tr.ondblclick = () => { if (t.r && audio.paused) toggle(); }; fillRow(tr, t); $('list').append(tr); } }
  function refresh() {
    view = count(); io.disconnect(); rows.clear(); $('list').textContent = ''; append(0, shown);
    if (!view.length) { const tr = el('tr'), d = el('td', 'empty', $('fit').checked && cur ? `In dieser Ansicht passt kein Track zu „${cur.title}“.` : 'Keine Tracks in dieser Ansicht.'); d.colSpan = 9; tr.append(d); $('list').append(tr); }
  }
  new IntersectionObserver(e => { if (e[0].isIntersecting && shown < view.length) { append(shown, shown + 200); shown += 200; } }, { rootMargin: '600px' }).observe($('more'));
  for (const id of ['q', 'bMin', 'bMax', 'fit']) $(id).addEventListener('input', () => { shown = 200; refresh(); });
  $('grp').onchange = () => pick($('grp').value);
  document.querySelectorAll('.tabs button').forEach(b => { b.onclick = () => { document.body.dataset.view = b.dataset.v; document.querySelectorAll('.tabs button').forEach(x => x.setAttribute('aria-pressed', x === b)); }; });

  // ---------- Deck ----------
  const audio = $('audio'); let base = null, drag = null, lastUrl = '';
  const dur = () => (cur && cur.r ? cur.r.dur : 0), pos = () => audio.currentTime || 0;
  function stop() { audio.pause(); audio.removeAttribute('src'); if (lastUrl) URL.revokeObjectURL(lastUrl); lastUrl = ''; }
  // Nur Markierung und Tonart-Farbe ändern, Zeilen nicht neu bauen
  function mark(tr, t) { tr.classList.toggle('sel', t === cur); const k = tr.cells[4]; if (k) k.className = fitsDeck(t) ? 'fits' : ''; }
  function load(t, auto) {
    if (t === cur && lastUrl) { if (auto) toggle(); return; } cur = t; stop();
    if (t.file) { let f = t.file; const go = () => { if (cur !== t) return; lastUrl = URL.createObjectURL(f); audio.src = lastUrl; if (auto) audio.play().catch(() => {}); }; if (/\.aiff?$/i.test(t.name || '')) f.arrayBuffer().then(b => { f = new Blob([aiffToWav(b)], { type: 'audio/wav' }); go(); }).catch(() => {}); else go(); }
    paintDeck(); if ($('fit').checked) refresh(); else { rows.forEach((tr, id) => { const x = byId.get(id); if (x && x.r) mark(tr, x); }); paintRow(t); } document.querySelectorAll('#setList li').forEach(l => l.classList.toggle('sel', l.dataset.id === t.id));
  }
  function toggle() { if (!lastUrl) { if (cur && !cur.file) $('status').textContent = 'Zum Abspielen den Ordner erneut hinzufügen.'; return; } if (audio.paused) audio.play().catch(() => { $('status').textContent = 'Dieses Format kann der Browser nicht abspielen.'; }); else audio.pause(); }
  const seek = t => { if (lastUrl) audio.currentTime = clamp(t, 0, Math.max(0, dur() - 0.05)); drawHead(); };
  audio.onplay = audio.onpause = audio.onended = () => { $('playIcon').setAttribute('d', audio.paused ? 'M7 4l13 8-13 8z' : 'M6 4h4v16H6zM14 4h4v16h-4z'); $('play').setAttribute('aria-label', audio.paused ? 'Abspielen' : 'Pause'); loop(); };
  audio.onseeked = () => drawHead(); $('play').onclick = toggle;
  let raf = 0; function loop() { cancelAnimationFrame(raf); drawHead(); if (!audio.paused) raf = requestAnimationFrame(loop); }
  const WH = () => $('wave').clientHeight;
  function drawWave() { const c = $('wave'); if (!cur || !cur.r) { const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); base = null; return; } const g = bars(c, cur.r, WH()); if (!g) return; base = document.createElement('canvas'); base.width = c.width; base.height = c.height; base.getContext('2d').drawImage(c, 0, 0); drawHead(); }
  function drawHead() {
    $('time').textContent = `${fmt(pos())} / ${fmt(dur())}`; const c = $('wave'); if (!base || !cur) return; const g = c.getContext('2d'), w = c.clientWidth, h = WH(), d = c.width / w, x = pos() / dur() * w;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.drawImage(base, 0, 0); g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = '#0b0c0d99'; g.fillRect(0, 0, x, h);
    g.font = '700 12px "Segoe UI", system-ui, sans-serif'; cur.r.cues.forEach((q, i) => { const X = clamp(q.t / dur() * w, 1, w - 1), col = CUE[q.kind][0]; g.fillStyle = col; g.fillRect(X - 0.5, 0, 1.5, h); const L = X > w - 18; g.fillRect(L ? X - 15 : X, 0, 15, 15); g.fillStyle = '#111'; g.fillText('ABCDEFGH'[i], (L ? X - 15 : X) + 3.5, 12); });
    g.fillStyle = '#fff'; g.fillRect(x - 0.75, 0, 1.5, h); c.setAttribute('aria-valuemax', Math.round(dur())); c.setAttribute('aria-valuenow', Math.round(pos())); c.setAttribute('aria-valuetext', fmt(pos()));
  }
  function paintDeck() {
    const r = cur && cur.r; $('eTitle').value = cur ? cur.title : 'Kein Track geladen'; $('eArtist').value = cur ? cur.artist || (cur.demo ? 'Beispieltrack' : '') : ''; for (const i of ['eTitle', 'eArtist', 'eBpm', 'eKey', 'eMood', 'half', 'dbl', 'addCue', 'play']) $(i).disabled = !r;
    $('eBpm').value = r ? bpmTxt(r.bpm) : ''; if (r) { $('eKey').value = r.camelot; $('eMood').value = r.mood; }
    const R = $('eEnergy'); R.textContent = ''; for (let i = 1; i <= 10; i++) { const b = el('button', r && i <= r.energy ? 'on e' + r.energy : ''); b.disabled = !r; b.title = `Energie ${i} von 10`; b.setAttribute('aria-label', b.title); b.setAttribute('aria-pressed', !!r && i === r.energy); b.onclick = () => rate(i); R.append(b); }
    if (r) { const b = el('b', '', r.energy); b.append(el('small', '', ' / 10')); R.append(b); if (cur.eMan) { const a = el('button', 'auto', 'Auto'); a.title = 'Eigene Bewertung verwerfen'; a.onclick = () => rate(0); R.append(a); } }
    const S = $('secs'), C = $('cues'); S.textContent = ''; C.textContent = ''; if (r) {
      r.sections.forEach(s => { const i = el('i', s.kind, s.kind); i.style.flex = `${Math.max(0.1, s.end - s.start)} 1 0`; S.append(i); });
      r.cues.forEach((q, i) => {
        const w = el('div', 'cue'), go = el('button', 'go', 'ABCDEFGH'[i]), nm = el('input'), del = el('button', 'del', '×'); w.style.setProperty('--c', CUE[q.kind][0]); go.setAttribute('aria-label', `Zu Cue ${q.name} springen`); go.onclick = () => { seek(q.t); if (audio.paused) toggle(); };
        nm.value = q.name; nm.setAttribute('aria-label', 'Name des Cues'); nm.style.setProperty('--w', Math.max(4, q.name.length + 1) * 8 + 8 + 'px'); nm.onchange = () => { pushUndo(cur); q.name = nm.value.trim() || 'Cue'; edited(); }; del.setAttribute('aria-label', `Cue ${q.name} löschen`); del.onclick = () => { pushUndo(cur); r.cues.splice(i, 1); edited(); };
        w.append(go, nm, el('small', '', fmt(q.t)), del); C.append(w);
      });
      $('addCue').disabled = r.cues.length >= 8;
    } drawWave();
  }
  // Rückgängig: Schnappschuss von Track oder Set
  const snap = t => JSON.stringify({ title: t.title, artist: t.artist, eMan: t.eMan, r: { bpm: t.r.bpm, camelot: t.r.camelot, energy: t.r.energy, mood: t.r.mood, cues: t.r.cues, grid: t.r.grid } });
  function pushUndo(t) { undo.push(t ? { id: t.id, s: snap(t) } : { set: [...set] }); if (undo.length > 60) undo.shift(); $('undo').disabled = false; }
  $('undo').onclick = () => { const u = undo.pop(); $('undo').disabled = !undo.length; if (!u) return; if (u.set) { set = u.set; paintSet(true); return; } const t = byId.get(u.id); if (!t) return; const s = JSON.parse(u.s); Object.assign(t.r, s.r); t.eMan = s.eMan; if (!t.eMan) t.r.energy = autoEnergy(t); t.title = s.title; t.artist = s.artist; saveTrack(t); paintRow(t); if (t !== cur) load(t); else paintDeck(); paintSet(); };
  function edited() { cur.r.cues.sort((a, b) => a.t - b.t); saveTrack(cur); paintDeck(); paintRow(cur); paintSet(); }
  const change = (id, f) => { $(id).onchange = () => { if (!cur || !cur.r) return; pushUndo(cur); f($(id).value); edited(); }; };
  change('eTitle', v => { cur.title = v.trim() || cur.name || cur.title; }); change('eArtist', v => { cur.artist = v.trim(); }); change('eBpm', v => { const n = num(v); if (n >= 40 && n <= 300) { cur.r.bpm = Math.round(n * 100) / 100; cur.r.steady = true; } }); change('eKey', v => { cur.r.camelot = v; }); change('eMood', v => { cur.r.mood = v; });
  for (const [i, k] of [['half', 0.5], ['dbl', 2]]) $(i).onclick = () => { const b = cur.r.bpm * k; if (b < 40 || b > 300) return; pushUndo(cur); cur.r.bpm = Math.round(b * 100) / 100; edited(); };
  function rate(n) { if (!cur || !cur.r) return; pushUndo(cur); cur.eMan = n > 0; cur.r.energy = n || autoEnergy(cur); edited(); const b = n && $('eEnergy').children[n - 1]; if (b) b.focus({ preventScroll: true }); }
  const snapT = t => { const p = 60 / cur.r.bpm, g = cur.r.grid % p; return cur.r.steady ? clamp(Math.round((t - g) / p) * p + g, 0, dur()) : t; };
  $('addCue').onclick = () => { if (cur.r.cues.length >= 8) return; pushUndo(cur); cur.r.cues.push({ name: 'Cue', t: Math.round(snapT(pos()) * 1000) / 1000, kind: 'own' }); edited(); };
  { const c = $('wave'), at = e => { const b = c.getBoundingClientRect(); return clamp((e.clientX - b.left) / b.width, 0, 1) * dur(); };
    c.onpointerdown = e => { if (!cur || !cur.r) return; const b = c.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, i = y < 22 ? cur.r.cues.findIndex(q => { const X = q.t / dur() * b.width; return X > b.width - 18 ? x > X - 20 && x < X + 5 : x > X - 6 && x < X + 21; }) : -1; c.setPointerCapture(e.pointerId); drag = i >= 0 ? { q: cur.r.cues[i], x, moved: false, s: snap(cur) } : { seek: true }; if (drag.seek) seek(at(e)); };
    c.onpointermove = e => { if (!drag) return; if (drag.seek) return seek(at(e)); const x = e.clientX - c.getBoundingClientRect().left; if (!drag.moved && Math.abs(x - drag.x) < 4) return; drag.moved = true; drag.q.t = Math.round(snapT(at(e)) * 1000) / 1000; drawHead(); };
    c.onpointerup = c.onpointercancel = () => { const d = drag; drag = null; if (!d || d.seek) return; if (d.moved) { undo.push({ id: cur.id, s: d.s }); $('undo').disabled = false; edited(); } else seek(d.q.t); }; }
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]') || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; const k = e.key;
    if (k === ' ' && e.target.tagName !== 'BUTTON') { e.preventDefault(); toggle(); } else if (/^[1-8]$/.test(k) && cur && cur.r && cur.r.cues[k - 1]) seek(cur.r.cues[k - 1].t); else if (k === 'ArrowLeft' || k === 'ArrowRight') { if (cur && cur.r) { e.preventDefault(); seek(pos() + (k === 'ArrowLeft' ? -1 : 1) * 960 / cur.r.bpm); } }
    else if (k === 'ArrowDown' || k === 'ArrowUp') { const l = filtered().filter(t => t.r), i = l.indexOf(cur), n = l[i + (k === 'ArrowDown' ? 1 : -1)]; if (n) { e.preventDefault(); load(n, !audio.paused); const li = rows.get(n.id); if (li) li.scrollIntoView({ block: 'nearest' }); } }
  });
  new ResizeObserver(drawWave).observe($('wave'));

  // ---------- Set ----------
  function paintSet(save) {
    const T = set.map(i => byId.get(i)).filter(t => t && t.r), o = $('setList'), c = $('curve'), top = o.scrollTop; o.textContent = ''; c.textContent = '';
    $('setSum').textContent = T.length ? `${T.length} Track${T.length === 1 ? '' : 's'}, ${fmt(T.reduce((a, t) => a + t.r.dur, 0))}${T.length > 1 ? `, gemixt etwa ${fmt(T.reduce((a, t) => a + t.r.dur * 0.85, 0))}` : ''}` : ''; $('setN').textContent = T.length || ''; $('clearSet').disabled = !T.length;
    rows.forEach((tr, id) => { const t = byId.get(id), b = tr.querySelector('.add'); if (t && b && b.classList.contains('in') !== set.includes(id)) fillRow(tr, t); });
    T.forEach((t, i) => {
      const b = el('i'); b.style.height = t.r.energy * 10 + '%'; c.append(b); const li = el('li', t === cur ? 'sel' : ''), n = el('button', 't'), p = T[i - 1], info = el('span', '', `${bpmTxt(t.r.bpm)} BPM, Energie ${t.r.energy}`); li.dataset.id = t.id; n.append(el('b', '', t.title), info); n.onclick = () => load(t, true);
      if (p) { const kd = keyDist(p.r.camelot, t.r.camelot), bg = bpmGap(p.r.bpm, t.r.bpm), w = [kd >= 2 && 'Tonart passt nicht', bg > 6 && 'Temposprung'].filter(Boolean); if (w.length) { info.className = 'warn'; info.textContent = `${bpmTxt(t.r.bpm)} BPM, ${w.join(', ')}`; } }
      const k = el('span', '', t.r.camelot); const mv = el('div', 'mv'); [['↑', -1, 'nach oben'], ['↓', 1, 'nach unten'], ['×', 0, 'entfernen']].forEach(([s, d, l]) => { const q = el('button', '', s); q.setAttribute('aria-label', `${t.title} ${l}`); q.onclick = () => { pushUndo(); const ids = T.map(x => x.id); if (d) { if (i + d < 0 || i + d >= ids.length) return; [ids[i], ids[i + d]] = [ids[i + d], ids[i]]; } else ids.splice(i, 1); set = ids; paintSet(true); }; q.disabled = (d < 0 && !i) || (d > 0 && i === T.length - 1); mv.append(q); });
      li.append(el('span', 'no', i + 1), n, k, mv); o.append(li);
    });
    if (!T.length) o.append(el('li', 'empty', 'Noch leer. Tracks in der Tabelle mit + hinzufügen oder unten ein Set vorschlagen lassen.')); o.scrollTop = top; if (save) saveSet();
  }
  const SHAPE = { up: p => p, wave: p => 0.25 + 0.55 * p + 0.2 * Math.sin(p * Math.PI * 5), peak: p => Math.sin(Math.PI * Math.min(1, p * 0.85 + 0.12)), flat: () => 0.6 };
  function suggest(pool, mins, shape) {
    const E = pool.map(t => t.r.energy).sort((a, b) => a - b), lo = E[Math.floor(E.length * 0.05)], hi = E[Math.floor((E.length - 1) * 0.97)], want = p => lo + (hi - lo) * clamp(SHAPE[shape](p), 0, 1), left = new Set(pool), out = []; let s = 0, last = null;
    while (left.size && s < mins * 60) { const e = want(s / (mins * 60)); let b = null, bc = 1e9; for (const t of left) { const c = last ? cost(last, t, e) : Math.abs(t.r.energy - e) + (t.r.steady ? 0 : 1); if (c < bc) { bc = c; b = t; } } out.push(b.id); left.delete(b); s += b.r.dur * 0.85; last = b; } // 15 % Überblendung
    return out;
  }
  $('auto').onclick = () => { const p = filtered(), pool = ($('fit').checked && cur ? [cur, ...p] : p).filter(t => t.r); if (!pool.length) return; pushUndo(); set = suggest(pool, +$('len').value, $('shape').value); paintSet(true); };
  $('clearSet').onclick = () => { if (set.length) { pushUndo(); set = []; paintSet(true); } }; $('setName').onchange = () => saveSet();
  function demoSet() { if (!set.length) { set = suggest(tracks.filter(t => t.r), 8, 'wave'); paintSet(); } }

  // ---------- Export ----------
  const ready = () => tracks.filter(t => t.r && !t.demo), esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '');
  const full = t => { const b = ((prefs.roots || {})[t.root] || '').trim().replace(/^"|"$/g, '').replace(/[\\/]+$/, ''); return (b ? b.replace(/\\/g, '/') + '/' : '') + t.rel; };
  const loc = p => 'file://localhost/' + p.replace(/^\/+/, '').split('/').map((s, i) => (i === 0 && /^[A-Za-z]:$/.test(s) ? s : encodeURIComponent(s))).join('/');
  function xml(L = ready(), P = full) {
    const id = new Map(L.map((t, i) => [t.id, i + 1])), off = (num($('oOff').value) || 0) / 1000, cam = $('oKey').value === 'cam', KIND = { mp3: 'MP3 File', wav: 'WAV File', flac: 'FLAC File', m4a: 'M4A File', aac: 'M4A File', mp4: 'M4A File', aif: 'AIFF File', aiff: 'AIFF File' }, at = o => Object.entries(o).map(([k, v]) => ` ${k}="${esc(v)}"`).join('');
    const body = L.map(t => {
      const r = t.r, k = cam ? r.camelot : nameOf[r.camelot], sh = v => Math.max(0, v + off).toFixed(3); let s = `    <TRACK${at({ TrackID: id.get(t.id), Name: t.title, Artist: t.artist, Album: t.album || '', Genre: t.genre || '', Kind: KIND[t.name.split('.').pop().toLowerCase()] || 'Unknown Format', Size: t.size, TotalTime: Math.round(r.dur), AverageBpm: r.bpm.toFixed(2), Comments: `Energie ${r.energy} - ${r.mood} - ${r.camelot}`, Tonality: k, Location: loc(P(t)) })}>\n`;
      if (r.steady) s += `      <TEMPO${at({ Inizio: sh(r.grid), Bpm: r.bpm.toFixed(2), Metro: '4/4', Battito: 1 })}/>\n`; const mk = (q, n) => `      <POSITION_MARK${at({ Name: q.name, Type: 0, Start: sh(q.t), Num: n, ...(n < 0 ? {} : { Red: CUE[q.kind][1][0], Green: CUE[q.kind][1][1], Blue: CUE[q.kind][1][2] }) })}/>\n`;
      r.cues.forEach((q, i) => { s += mk(q, i); }); if ($('oMem').checked) r.cues.forEach(q => { s += mk(q, -1); }); return s + '    </TRACK>\n';
    }).join('');
    const list = (n, l) => `<NODE${at({ Name: n, Type: 1, KeyType: 0, Entries: l.length })}>${l.map(t => `<TRACK Key="${id.get(t.id)}"/>`).join('')}</NODE>\n`, fold = (n, c) => `<NODE${at({ Name: n, Type: 0, Count: c.length })}>\n${c.join('')}</NODE>\n`, some = a => a.filter(([, l]) => l.length).map(([n, l]) => list(n, l));
    const S = set.map(i => byId.get(i)).filter(t => t && id.has(t.id)), top = [...(S.length ? [list($('setName').value.trim() || 'Set', S)] : []), fold('Nach Energie', some(Array.from({ length: 10 }, (_, i) => ['Energie ' + String(i + 1).padStart(2, '0'), L.filter(t => t.r.energy === i + 1)]))), fold('Nach Stimmung', some(MOODS.map(m => [m, L.filter(t => t.r.mood === m)])))];
    return `<?xml version="1.0" encoding="UTF-8"?>\n<DJ_PLAYLISTS Version="1.0.0">\n  <PRODUCT Name="Plattenwart" Version="1.0" Company=""/>\n  <COLLECTION Entries="${L.length}">\n${body}  </COLLECTION>\n  <PLAYLISTS>\n<NODE Type="0" Name="ROOT" Count="1">\n${fold('Plattenwart', top)}</NODE>\n  </PLAYLISTS>\n</DJ_PLAYLISTS>\n`;
  }
  const m3u = () => '#EXTM3U\r\n' + set.map(i => byId.get(i)).filter(t => t && t.r && !t.demo).map(t => `#EXTINF:${Math.round(t.r.dur)},${(t.artist ? t.artist + ' - ' : '') + t.title}\r\n${full(t)}\r\n`).join('');
  const csv = () => { const q = v => { let s = String(v ?? ''); if (/^[=+\-@\t]/.test(s)) s = "'" + s; return `"${s.replace(/"/g, '""')}"`; }; return '\ufeff' + [['Titel', 'Künstler', 'BPM', 'Camelot', 'Tonart', 'Energie', 'Stimmung', 'Dauer', 'Cues', 'Datei'], ...ready().map(t => [t.title, t.artist, bpmTxt(t.r.bpm), t.r.camelot, nameOf[t.r.camelot], t.r.energy, t.r.mood, fmt(t.r.dur), t.r.cues.map(c => `${c.name} ${fmt(c.t)}`).join(', '), full(t)])].map(r => r.map(q).join(';')).join('\r\n'); };
  let dl = null; if (window.claude && window.claude.use) window.claude.use('downloads').then(d => { dl = d; }).catch(() => {});
  async function save(name, data, type) {
    const say = (s, g) => { $('expMsg').textContent = s; $('expMsg').className = g ? 'good' : ''; };
    try { if (dl) await dl.save({ filename: name, data: new Blob([data], { type }) }); else if (window.claude && window.claude.use) return say('Speichern ist in dieser Ansicht nicht möglich. Öffne die Seite im Browser oder nutze die heruntergeladene Version.'); else { const a = el('a'); a.href = URL.createObjectURL(new Blob([data], { type })); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); } say(`${name} gespeichert.`, true); }
    catch { say('Die Datei wurde nicht gespeichert.'); }
  }
  const pathOk = () => { $('expMsg').className = ''; const miss = [...new Set(ready().map(t => t.root))].filter(r => !/^([A-Za-z]:[\\/]|\/|\\\\)/.test(((prefs.roots || {})[r] || '').trim().replace(/^"/, ''))); if (miss.length) $('expMsg').textContent = `Bitte oben den vollständigen Ordnerpfad eintragen${miss[0] ? ` für „${miss[0]}“` : ''}, sonst findet rekordbox die Dateien nicht.`; return !miss.length; };
  const any = () => { $('expMsg').className = ''; if (ready().length) return true; $('expMsg').textContent = 'Lade zuerst deine eigene Musik. Beispieltracks lassen sich nicht exportieren.'; return false; };
  $('xXml').onclick = () => { if (any() && pathOk()) save('plattenwart-rekordbox.xml', xml(), 'application/xml'); };
  $('xM3u').onclick = () => { if (!any() || !pathOk()) return; if (!set.length) { $('expMsg').textContent = 'Dein Set ist noch leer.'; return; } save(($('setName').value.replace(/[\\/:*?"<>|]/g, ' ').trim() || 'Set') + '.m3u8', m3u(), 'audio/x-mpegurl'); };
  $('xCsv').onclick = () => { if (any()) save('plattenwart.csv', csv(), 'text/csv'); };
  $('openExport').onclick = () => {
    const R = $('roots'); R.textContent = ''; $('expMsg').textContent = ''; [...new Set(ready().map(t => t.root))].forEach((r, i) => { const l = el('label', '', r ? `Wo liegt der Ordner „${r}“ auf deinem Computer?` : 'In welchem Ordner liegen die Einzeldateien?'), n = el('input'); n.id = 'root' + i; n.placeholder = r ? `C:\\Users\\Name\\Music\\${r}` : 'C:\\Users\\Name\\Music'; n.value = (prefs.roots || {})[r] || ''; n.autocomplete = 'off'; n.oninput = () => { (prefs.roots = prefs.roots || {})[r] = n.value; savePrefs(); }; l.append(n); if (!i) l.append(el('small', '', 'Der Browser darf den Pfad nicht selbst auslesen. Du findest ihn im Explorer in der Adresszeile.')); R.append(l); });
    paintCopy(); $('exp').showModal();
  };
  for (const i of ['oKey', 'oOff']) $(i).onchange = () => { prefs[i] = $(i).value; savePrefs(); }; for (const i of ['oMem']) $(i).onchange = () => { prefs[i] = $(i).checked; savePrefs(); };

  // ---------- Kopieren in sortierte Ordner ----------
  // Es wird nur neu geschrieben: Originale und fremde Dateien im Ziel werden nie geändert oder gelöscht.
  const clean = (s, n = 120) => { s = [...String(s).normalize('NFC').replace(/[\u0000-\u001f\u007f]/g, '').replace(/"/g, "'").replace(/\s*:\s+/g, ' - ').replace(/[\\/:|]/g, '-').replace(/[<>?*]/g, '')].slice(0, n).join('').replace(/\s+/g, ' ').replace(/^[. ]+|[. ]+$/g, ''); return /^(con|prn|aux|nul|com\d|lpt\d)$/i.test(s) ? '_' + s : s; };
  const setTracks = () => set.map(i => byId.get(i)).filter(t => t && t.r && !t.demo), copyList = () => ({ all: ready, view: () => filtered().filter(t => t.r && !t.demo), set: () => [...new Set(setTracks())] })[$('cWhat').value]();
  function plan(L) {
    const how = $('cHow').value, isSet = $('cWhat').value === 'set', used = new Set(), w = String(L.length).length, E = t => 'Energie ' + String(t.r.energy).padStart(2, '0');
    return L.map((t, i) => {
      const dir = isSet ? [clean($('setName').value) || 'Set'] : how === 'e' ? [E(t)] : how === 'm' ? [t.r.mood] : how === 'em' ? [E(t), t.r.mood] : how === 'k' ? [t.r.camelot.padStart(3, '0')] : [];
      const ext = (/\.[^.]+$/.exec(t.name) || [''])[0].toLowerCase(), artist = clean(t.artist, 80), base = (isSet ? String(i + 1).padStart(Math.max(2, w), '0') + ' ' : '') + (clean(t.title) || clean(t.name.replace(/\.[^.]+$/, '')) || 'Track') + (artist ? ' - ' + artist : '');
      let name = base + ext; for (let n = 2; used.has((dir.join('/') + '/' + name).toLowerCase()); n++) name = `${base} (${n})${ext}`; used.add((dir.join('/') + '/' + name).toLowerCase()); return { t, dir, base, ext, name };
    });
  }
  const gb = b => (b >= 1e9 ? (b / 1e9).toLocaleString('de-DE', { maximumFractionDigits: 1 }) + ' GB' : Math.max(1, Math.round(b / 1e6)).toLocaleString('de-DE') + ' MB'), canCopy = 'showDirectoryPicker' in window && window === window.top;
  let copying = null;
  const sayC = (s, c) => { $('cMsg').textContent = s; $('cMsg').className = c || ''; };
  function paintCopy() {
    const W = $('cWhat'), was = W.value || 'all'; W.textContent = ''; for (const [v, n, c] of [['all', 'Ganze Sammlung', ready().length], ['view', 'Aktuelle Ansicht', filtered().filter(t => t.r && !t.demo).length], ['set', 'Set „' + $('setName').value + '“, nummeriert', new Set(setTracks()).size]]) { const o = el('option', '', `${n} (${c})`); o.value = v; W.append(o); } W.value = was; exampleC();
    if (copying) return; const none = !ready().length, off = ready().filter(t => !t.file).length; $('cGo').disabled = none || !canCopy;
    sayC(!canCopy ? 'Das geht nur in Chrome oder Edge am Computer, auf plattenwart.est-pt-2.workers.dev oder mit der heruntergeladenen Datei.' : none ? 'Lade zuerst deine eigene Musik. Beispieltracks lassen sich nicht exportieren.' : off ? `Bei ${off === ready().length ? 'allen' : off} Tracks fehlt der Zugriff auf die Datei. Füge deinen Musikordner erneut hinzu, neu analysiert wird nichts.` : '');
  }
  function exampleC() { const L = copyList(), P = plan(L), p = P[0]; $('cHow').disabled = $('cWhat').value === 'set'; $('cEx').textContent = p ? `${[...p.dir, p.name].join(' / ')} (insgesamt ${gb(L.reduce((a, t) => a + t.size, 0))})` : 'Keine Tracks'; }
  $('cWhat').onchange = exampleC; $('cHow').onchange = () => { prefs.cHow = $('cHow').value; savePrefs(); exampleC(); }; $('cPath').onchange = () => { prefs.cPath = $('cPath').value; savePrefs(); };
  $('cStop').onclick = () => { if (copying) copying.stop = true; }; addEventListener('beforeunload', e => { if (copying) e.preventDefault(); });
  async function find(dir, name) { try { return await dir.getFileHandle(name); } catch (e) { if (e.name === 'NotFoundError') return null; throw e; } }
  async function copyOne(root, p, job) {
    let d = root; for (const n of p.dir) d = await d.getDirectoryHandle(n, { create: true });
    const key = n => (p.dir.join('/') + '/' + n).toLowerCase(); let name = p.name;
    for (let n = 1; ; n++) {
      if (n > 1) { name = `${p.base} (${n})${p.ext}`; if (job.names.has(key(name)) || job.taken.has(key(name))) continue; } // für einen anderen Track vorgesehen
      const old = await find(d, name), size = old ? (await old.getFile()).size : 0;
      if (size && size === p.t.file.size) { p.name = name; job.taken.add(key(name)); job.same++; return; } // schon kopiert
      if (!size) break; // frei oder leerer Rest eines Abbruchs
    }
    job.taken.add(key(name)); const h = await d.getFileHandle(name, { create: true }), w = await h.createWritable();
    try { await p.t.file.stream().pipeTo(w); } catch (e) { try { await w.abort(); } catch { /* schon beendet */ } try { if (!(await h.getFile()).size) await d.removeEntry(name); } catch { /* bleibt leer liegen */ } throw e; }
    p.name = name; job.new++;
  }
  $('cGo').onclick = async () => {
    if (copying) return; const all = copyList(), P = plan(all).filter(p => p.t.file), base = $('cPath').value.trim().replace(/^"|"$/g, '').replace(/[\\/]+$/, '');
    if (!all.length) return sayC('In dieser Auswahl sind keine Tracks.'); if (!P.length) return sayC('Füge zuerst deinen Musikordner erneut hinzu, damit die Dateien gelesen werden können.');
    if (base && !/^([A-Za-z]:|\/|\\\\)/.test(base)) return sayC('Der Pfad des Zielordners muss vollständig sein, zum Beispiel D:\\DJ Musik. Oder lass das Feld leer.');
    let root; try { root = await window.showDirectoryPicker({ id: 'ziel', mode: 'readwrite' }); } catch (e) { return sayC(e.name === 'AbortError' ? '' : 'Dieser Ordner lässt sich nicht verwenden. Bitte wähle einen anderen.'); }
    const tail = v => v.split(/[\\/]/).filter(Boolean).pop() || '', same = v => tail(v).toLowerCase().replace(':', ''); if (base && same(root.name) && same(base) !== same(root.name)) return sayC(`Du hast den Ordner „${root.name}“ gewählt, der eingetragene Pfad endet aber anders. Bitte gleiche beides an.`);
    const job = copying = { stop: false, new: 0, same: 0, taken: new Set(), names: new Set(P.map(p => (p.dir.join('/') + '/' + p.name).toLowerCase())) }, bad = [], ok = [], t0 = Date.now(), size = P.reduce((a, p) => a + p.t.size, 0); let sum = 0, full2 = false, xmlOk = false;
    $('cGo').disabled = true; $('cStop').hidden = false; $('cBar').hidden = false; $('cBar').firstElementChild.style.width = 0;
    for (let i = 0; i < P.length && !job.stop && !full2; i++) {
      const p = P[i], el2 = (Date.now() - t0) / 1000, left = sum && el2 > 5 ? el2 / sum * (size - sum) : 0; sayC(`${i + 1} von ${P.length} wird kopiert${left ? `, noch etwa ${left > 90 ? Math.round(left / 60) + ' Minuten' : Math.max(5, Math.round(left / 5) * 5) + ' Sekunden'}` : ''}`, 'run');
      try { await copyOne(root, p, job); ok.push(p); } catch (e) { if (e.name === 'QuotaExceededError') full2 = true; else if (e.name === 'NotAllowedError') { bad.push(p); job.stop = true; } else bad.push(p); } sum += p.t.size; $('cBar').firstElementChild.style.width = sum / size * 100 + '%';
    }
    if (base && ok.length && !job.stop && !full2) try { const m = new Map(ok.map(p => [p.t, [base.replace(/\\/g, '/'), ...p.dir, p.name].join('/')])), h = await root.getFileHandle('plattenwart-rekordbox.xml', { create: true }), w = await h.createWritable(); await w.write(xml([...m.keys()], t => m.get(t))); await w.close(); xmlOk = true; } catch { /* unten gemeldet */ }
    copying = null; $('cGo').disabled = false; $('cStop').hidden = true; $('cBar').hidden = true; const miss = all.length - P.length, n = (x, s = 'Tracks') => `${x.toLocaleString('de-DE')} ${x === 1 ? 'Track' : s}`;
    sayC([full2 ? 'Der Speicherplatz im Zielordner ist voll.' : job.stop ? 'Abgebrochen. Beim nächsten Mal geht es dort weiter.' : '', `${n(job.new)} nach „${root.name || 'Zielordner'}“ kopiert.`, job.same ? `${n(job.same)} waren schon da.` : '', bad.length ? `${n(bad.length)} nicht kopiert: ${bad.slice(0, 3).map(p => p.t.title).join(', ')}${bad.length > 3 ? ' und weitere' : ''}.` : '', miss ? `Bei ${n(miss)} fehlt der Dateizugriff, bitte den Ordner erneut hinzufügen.` : '', base && !full2 && !job.stop ? (xmlOk ? 'Die Datei plattenwart-rekordbox.xml liegt mit im Ordner.' : 'Die rekordbox-Datei konnte nicht gespeichert werden.') : ''].filter(Boolean).join(' '), full2 || job.stop || bad.length || miss || (base && !xmlOk) ? '' : 'good');
  };

  // ---------- Anleitung ----------
  { let pin = -1, now = -1; const T = $('gText'), S = [...T.children], B = S.map((s, i) => { const b = el('button', '', s.firstElementChild.textContent); b.onclick = () => { pin = i; track(); T.scrollTo({ top: s.offsetTop, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }; $('gNav').append(b); return b; });
    for (const e of ['wheel', 'touchmove', 'keydown', 'pointerdown']) T.addEventListener(e, () => { pin = -1; }, { passive: true });
    const track = () => { let i = S.findLastIndex(s => s.offsetTop <= T.scrollTop + 60); if (T.scrollTop + T.clientHeight >= T.scrollHeight - 4) i = S.length - 1; i = pin >= 0 ? pin : Math.max(0, i); if (i === now) return; now = i; B.forEach((b, j) => b.setAttribute('aria-current', j === i)); const n = $('gNav'), b = B[i]; n.scrollLeft = b.offsetLeft - n.offsetLeft - 20; };
    T.onscroll = track; $('openGuide').onclick = () => { $('guide').showModal(); T.focus({ preventScroll: true }); track(); }; }

  // ---------- Start ----------
  const opt = (id, l) => { for (const [v, t] of l) { const o = el('option', '', t); o.value = v; $(id).append(o); } };
  opt('eKey', KEYS.map(k => [k, `${k} (${nameOf[k]})`])); opt('eMood', MOODS.map(m => [m, m]));
  if (prefs.sort2 && COLS.some(c => c[0] && c[0] === prefs.sort2.col)) sort = prefs.sort2;
  for (const i of ['oKey', 'oOff', 'cHow', 'cPath']) if (prefs[i] != null && prefs[i] !== '') $(i).value = prefs[i]; for (const i of ['oMem']) $(i).checked = !!prefs[i];
  paintHead(); paintNav(); paintDeck(); paintSet();
  dbReady.then(async () => {
    const old = await read('tracks', s => s.getAll()); if (tracks.length) return;
    if (old && old.length) { old.sort((a, b) => a.path.localeCompare(b.path, 'de', { numeric: true })); for (const t of old) { t.st = 'ok'; if (t.eMan == null) t.eMan = !!t.auto && t.auto.energy !== t.r.energy; tracks.push(t); byId.set(t.id, t); } rescale(); const s = await read('misc', q => q.get('set')); if (s) { set = s.ids; $('setName').value = s.name; } paintNav(); refresh(); load(tracks[0]); paintSet(); progress(); return; }
    plattenwartDemo().TRACKS.forEach((d, i) => { const t = { id: 'demo' + i, demo: true, demoNo: i, title: d.title, artist: '', name: '', path: '', st: 'wait' }; tracks.push(t); byId.set(t.id, t); queue.push(t); total++; }); refresh(); pump();
  });
}
