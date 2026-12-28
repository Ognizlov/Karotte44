// Verbindung der Spiel-Server zur Konto-Datenbank (Who-Liked-Accounts). Wird von build.mjs in die Spiele kopiert.
// GAME_SECRET liegt nur als Geheimnis am Worker – ohne ihn kann niemand XP oder Münzen gutschreiben.
const SUPA = 'https://jesxspepthitsldnfrsd.supabase.co', KEY = 'sb_publishable_8YNxKYL-EutITPLPOlOdvg_U1t_5rFB';
async function rpc(env, fn, args) {
  try {
    const r = await fetch((env.SUPA_URL || SUPA) + '/rest/v1/rpc/' + fn, {
      method: 'POST', signal: AbortSignal.timeout(6000),
      headers: { apikey: KEY, 'content-type': 'application/json' }, body: JSON.stringify({ p_secret: env.GAME_SECRET || '', ...args })
    });
    const d = await r.json();
    return r.ok ? { d } : { code: d && d.code, msg: d && d.message };
  } catch (e) { return { code: 'net', msg: String(e) }; }
}
// → { id, username, avatar, level } | { gone: true } (Anmeldung abgelaufen) | { down: true } (Datenbank nicht erreichbar)
export async function login(env, token) {
  if (typeof token !== 'string' || !/^[0-9a-f-]{36}$/i.test(token)) return { gone: true };
  const r = await rpc(env, 'wl_game_login', { p_token: token });
  if (r.d) return r.d;
  console.log('login', r.code, r.msg);
  return r.code === 'P0401' ? { gone: true } : { down: true };
}
// Match für den Zähler auf der Startseite melden (zählt je Schlüssel einmal, auch mit lauter Gästen)
export async function match(env, game, key) {
  for (let i = 0; i < 3; i++) { const r = await rpc(env, 'wl_match', { p_game: game, p_key: key }); if (r.d) return; console.log('match', r.code, r.msg); if (r.code !== 'net') return; }
}
// rows: [{ acc, xp, coins, rounds, hits, games, wins }] → { [acc]: Ergebnis }; derselbe Schlüssel zählt pro Konto nur einmal
export async function award(env, game, key, rows) {
  if (!rows.length) return {};
  for (let i = 0; i < 3; i++) {
    const r = await rpc(env, 'wl_game_award', { p_game: game, p_key: key, p_rows: rows });
    if (r.d) return r.d;
    console.log('award', r.code, r.msg);
    if (r.code !== 'net') break;
  }
  return {};
}
