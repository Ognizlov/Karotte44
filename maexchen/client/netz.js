// Verbindung zur Lobby: verbindet sich nach Funklöchern und nach dem Entsperren des Handys von selbst neu
export function verbinde(code, gruss, auf) {
  let ws = null, zu = false, versuch = 0, puls = 0, frist = 0, neuT = 0;
  const tot = () => { clearInterval(puls); clearTimeout(frist); };
  function los() {
    if (zu) return; tot(); clearTimeout(neuT);
    const w = ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws/' + code);
    w.onopen = () => { if (w !== ws) return; w.send(JSON.stringify({ t: 'da', ...gruss() })); puls = setInterval(pruef, 20000); };
    w.onmessage = e => { if (w !== ws || zu) return; clearTimeout(frist); if (e.data === 'pong') return; const m = JSON.parse(e.data); if (m.t === 's') { versuch = 0; auf({ t: 'netz', da: true }); } auf(m); };
    w.onclose = () => { if (w !== ws || zu) return; tot(); auf({ t: 'netz', da: false }); neuT = setTimeout(los, Math.min(4000, 300 * 2 ** versuch++)); };
  }
  function pruef() { if (zu || !ws) return; if (ws.readyState > 1) return los(); if (ws.readyState === 1) { ws.send('ping'); clearTimeout(frist); const w = ws; frist = setTimeout(() => { if (w === ws && !zu) { auf({ t: 'netz', da: false }); w.close(); los(); } }, 4000); } }
  const wieder = () => { if (!document.hidden) pruef(); };
  document.addEventListener('visibilitychange', wieder); addEventListener('online', wieder); los();
  return { send(m) { if (ws && ws.readyState === 1) { ws.send(JSON.stringify(m)); return true; } return false; }, gruss() { this.send({ t: 'da', ...gruss() }); }, zu() { zu = true; tot(); clearTimeout(neuT); document.removeEventListener('visibilitychange', wieder); removeEventListener('online', wieder); try { ws.close(); } catch {} } };
}
