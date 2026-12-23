import page from './plattenwart.html';

// connect-src 'none': Die Seite kann technisch keine Daten verschicken, die Musik bleibt lokal.
const HEADERS = {
  'content-type': 'text/html; charset=utf-8',
  'cache-control': 'no-cache',
  'content-security-policy': "default-src 'none'; script-src 'unsafe-inline' blob:; worker-src blob:; style-src 'unsafe-inline'; img-src data: blob:; media-src blob:; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
  'x-content-type-options': 'nosniff',
  'referrer-policy': 'no-referrer'
};

export default {
  fetch(req) {
    const url = new URL(req.url);
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Nicht erlaubt', { status: 405 });
    if (url.pathname !== '/') return url.pathname === '/favicon.ico' ? new Response(null, { status: 204 }) : Response.redirect(url.origin + '/', 302);
    return new Response(req.method === 'HEAD' ? null : page, { headers: HEADERS });
  }
};
