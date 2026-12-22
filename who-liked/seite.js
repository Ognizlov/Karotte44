// Who Liked: liefert die Spielseite (index.html) aus; alles andere (/igcheck usw.) macht unverändert der bisherige Server-Teil index.js.
import app from './index.js';
import HTML from './index.html';
import TAG from './version.js';
// Früher gab es eine Dateiablage mit nur einer Datei (index.html). Die ist jetzt hier drin, alles Übrige gibt es nicht.
const ASSETS = { fetch: req => new URL(req.url).pathname === '/index.html' ? Response.redirect(new URL('/', req.url), 307) : new Response(null, { status: 404 }) };
export default {
  fetch(req, env, ctx) {
    if (new URL(req.url).pathname !== '/' || (req.method !== 'GET' && req.method !== 'HEAD')) return app.fetch(req, { ...env, ASSETS }, ctx);
    const headers = { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=0, must-revalidate', etag: TAG };
    if ((req.headers.get('if-none-match') || '').includes(TAG)) return new Response(null, { status: 304, headers });
    return new Response(req.method === 'HEAD' ? null : HTML, { headers });
  }
};
