// Mäxchen – der Worker liefert nur die Seite. Gespielt wird komplett auf dem Handy, gespeichert wird hier nichts (der Matchzähler geht vom Handy direkt an die Datenbank).
import HTML from './index.html';
import SPIEL from './spiel.txt';
import SV from './spiel-version.js';

export default {
  fetch(req) {
    const p = new URL(req.url).pathname;
    if (p === '/spiel.js') return new Response(SPIEL, { headers: { 'content-type': 'text/javascript; charset=utf-8', 'cache-control': 'public, max-age=31536000, immutable' } });
    if (p !== '/') return new Response('Nicht gefunden', { status: 404 });
    return new Response(HTML.replace('__SV__', SV), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' } });
  }
};
