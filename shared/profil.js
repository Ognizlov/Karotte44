/* Gemeinsames Profil für Falsche Frage und Duell: Anmeldung mit dem Who-Liked-Account, Profil, Level, Shop.
   Diese Datei ist die Vorlage – shared/build.mjs setzt Katalog, Shop und Aussehen aus who-liked/index.html ein. */
(() => {
"use strict";
const SUPA = "https://jesxspepthitsldnfrsd.supabase.co", KEY = "sb_publishable_8YNxKYL-EutITPLPOlOdvg_U1t_5rFB", GAME = window.WLP_GAME || "";
const CSS = %CSS%, AVCSS = %AVCSS%, HTML = %HTML%;
const db = { async rpc(fn, args) {
  try {
    const r = await fetch(SUPA + "/rest/v1/rpc/" + fn, { method: "POST", headers: { apikey: KEY, "content-type": "application/json" }, body: JSON.stringify(args) });
    const txt = await r.text(), d = txt ? JSON.parse(txt) : null;
    return r.ok ? { data: d, error: null } : { data: null, error: d || { message: "Fehler " + r.status } };
  } catch (e) { return { data: null, error: { message: "Keine Verbindung. Versuch es gleich nochmal." } }; }
} };
if (!document.querySelector("link[data-wlp]")) { const l = document.createElement("link"); l.rel = "stylesheet"; l.dataset.wlp = "1"; l.href = "https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@600;700;800;900&display=swap"; document.head.append(l); }
const sheet = (css) => { const s = new CSSStyleSheet(); s.replaceSync(css); return s; };
const root = Object.assign(document.createElement("div"), { id: "wlp" }).attachShadow({ mode: "open" });
root.adoptedStyleSheets = [sheet(CSS)];
root.innerHTML = `<div class="wlroot">${HTML}</div>`;
document.body.append(root.host);
const $ = (id) => root.getElementById(id);
function setText(el, t, type) { el.textContent = t || ""; el.className = "msg " + (type || ""); }
const ACC_KEY = "wl_account";
let account = null, authMode = "login";
const loadAccount = () => { try { return JSON.parse(localStorage.getItem(ACC_KEY)); } catch (e) { return null; } };
function saveAccount(a) { try { a ? localStorage.setItem(ACC_KEY, JSON.stringify(a)) : localStorage.removeItem(ACC_KEY); } catch (e) {} }
account = loadAccount();
const subs = new Set();   // Spiel benachrichtigen: "login" | "logout" | "change" | "avatar"
const emit = (what) => subs.forEach((f) => { try { f(what); } catch (e) { console.error(e); } });

%CATALOG%

function renderAccount() { document.querySelectorAll("wl-bar").forEach((b) => b.draw()); document.querySelectorAll("wl-av[me],wl-bg[me]").forEach((b) => b.draw()); renderProfile(); emit("change"); }
function renderProfile() {
  if (!account) return;
  $("profileAv").replaceChildren(avatar(account.username, "md", account.avatar));
  $("profileName").textContent = $("accName").textContent = account.username;
  $("profileAvRemove").hidden = !avParts(account.avatar).base;
  applyBg(root.querySelector("#statsDlg .profile"), avParts(account.avatar).bg, "profileBg");
  renderLevelBox($("levelBox"));
}
async function syncMyPlayerAvatar() { emit("avatar"); }
%ACCOUNT%
$("authHint").textContent = "";
$("authForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const u = $("authUser").value.trim(), p = $("authPass").value, mode = authMode;
  $("authSubmit").disabled = true;
  setText($("authMsg"), mode === "login" ? "Melde an …" : "Erstelle Account …");
  const { data, error } = await db.rpc(mode === "login" ? "wl_sign_in" : "wl_sign_up", { p_username: u, p_password: p });
  $("authSubmit").disabled = false;
  if (error) return setText($("authMsg"), error.message, "err");
  account = { token: data.token, username: data.username, avatar: data.avatar || null };
  if (mode === "signup" && pendingSignupAvatar) {
    const r = await db.rpc("wl_set_avatar", { p_token: account.token, p_avatar: pendingSignupAvatar });
    if (!r.error) account.avatar = pendingSignupAvatar;
  }
  saveAccount(account);
  pendingSignupAvatar = null; $("signupAvPreview").replaceChildren();
  if (window.PasswordCredential && navigator.credentials) { try { navigator.credentials.store(new PasswordCredential({ id: data.username, password: p, name: data.username })).catch(() => {}); } catch (e) {} }
  $("authDlg").close(); $("authPass").value = ""; setText($("authMsg"), "");
  renderAccount(); refreshShop(); emit("login");
});
$("logoutBtn").addEventListener("click", async () => {
  const t = account && account.token;
  $("statsDlg").close(); dropAccount();
  if (t) await db.rpc("wl_sign_out", { p_token: t });
});
%SHOPJS%
function openLogin(mode) { setAuthMode(mode === "signup" ? "signup" : "login"); if (!$("authDlg").open) $("authDlg").showModal(); $("authUser").focus(); }
const de = (n) => Number(n || 0).toLocaleString("de-DE");
function statTile(value, label, wide) { const d = lvEl("div", "stat" + (wide ? " wide" : "")); d.append(lvEl("span", "v", value), lvEl("span", "k", label)); return d; }
async function openProfile() {
  if (!account) return openLogin();
  $("statsGrid").replaceChildren(); setText($("statsMsg"), "Lade …"); setText($("profileMsg"), "");
  $("statsDlg").showModal(); renderProfile();
  const { data, error } = await db.rpc("wl_get_stats", { p_token: account.token });
  if (error) { if (sessionGone(error)) { $("statsDlg").close(); dropAccount(); return openLogin(); } return setText($("statsMsg"), error.message, "err"); }
  setText($("statsMsg"), "");
  Object.assign(account, { xp: data.xp || 0, coins: data.coins, owned: data.owned || [], avatar: data.avatar || null }); saveAccount(account); renderAccount();
  const o = data.other || {}, ff = o.ff || {}, du = o.duell || {};
  $("statsGrid").replaceChildren(
    statTile(de(ff.rounds), "Falsche Frage: Fragen beantwortet"), statTile(de(ff.hits), "Falsche Frage: Imposter enttarnt"),
    statTile(de(du.rounds), "Duell: Fragen abgestimmt"), statTile(de(du.hits), "Duell: Punkte-Treffer"),
    statTile(de(data.rounds), "Who Liked: Videos geraten"), statTile(de(data.correct), "Who Liked: Videos richtig"),
    statTile(de((ff.wins || 0) + (du.wins || 0)), "Siege in Falsche Frage und Duell", true));
}
/* Belohnung vom Spiel-Server: { gain_xp, gain_coins, xp, level, from, coins, items, bonus }, quiet = ohne Einblendung */
let toastT = 0;
function reward(r, quiet) {
  if (!account || !r) return;
  account.xp = r.xp; account.coins = r.coins; account.owned = [...new Set([...(account.owned || []), ...(r.items || [])])];
  saveAccount(account); renderAccount();
  if (!quiet && (r.gain_xp || r.gain_coins)) {
    const t = $("xpToast"); t.replaceChildren(lvEl("b", "", `+${r.gain_xp} XP`));
    if (r.gain_coins) t.append(coinAmount("+" + r.gain_coins));
    t.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("on"), 2600);
  }
  if (r.level > r.from) showLevelUp($("levelDlg"), r, equipLevelItems);
}
const scrollLock = new MutationObserver(() => { document.documentElement.style.overflow = root.querySelector("dialog[open]") ? "hidden" : ""; });
root.querySelectorAll("dialog").forEach((d) => { scrollLock.observe(d, { attributes: true, attributeFilter: ["open"] }); });

/* ---------- Bausteine fürs Spiel ----------
   <wl-av p="spieler" n="Name">  Profilbild (Größe kommt vom Element) · <wl-bg p="spieler">  Hintergrund · me = eigenes Profil
   <wl-bar>  Kontoleiste mit Bild, Level und Münzen */
const AVS = {}, avSheet = sheet(AVCSS), avOf = (el) => (el.hasAttribute("me") ? account && account.avatar : AVS[el.getAttribute("p")]) || null;
class WlAv extends HTMLElement {
  connectedCallback() { if (!this.shadowRoot) { this.attachShadow({ mode: "open" }).adoptedStyleSheets = [avSheet]; } this.draw(); }
  draw() { this.shadowRoot.replaceChildren(avatar(this.hasAttribute("me") && account ? account.username : this.getAttribute("n") || "?", "", avOf(this))); }
}
class WlBg extends HTMLElement {
  connectedCallback() { if (!this.shadowRoot) { this.attachShadow({ mode: "open" }).adoptedStyleSheets = [avSheet]; this.shadowRoot.append(document.createElement("div")); } this.draw(); }
  draw() { const id = avParts(avOf(this)).bg; applyBg(this.shadowRoot.firstChild, id, "bgSet"); this.toggleAttribute("on", !!BG_BY_ID[id]); if (this.parentElement) this.parentElement.classList.toggle("wlHasBg", !!BG_BY_ID[id]); }
}
class WlBar extends HTMLElement {
  connectedCallback() { if (!this.shadowRoot) { this.attachShadow({ mode: "open" }).adoptedStyleSheets = [avSheet]; } this.draw(); }
  draw() {
    if (!account) {
      const b = lvEl("button", "in", "Anmelden"); b.type = "button"; b.onclick = () => openLogin();
      return this.shadowRoot.replaceChildren(b);
    }
    const xp = account.xp || 0, L = levelOf(xp), b = lvEl("button", "me"), mid = lvEl("span", "mid"), av = lvEl("span", "pic1"), bar = lvEl("span", "bar"), i = lvEl("i"), ln = lvEl("span", "ln"), c = lvEl("button", "coins");
    b.type = c.type = "button"; b.setAttribute("aria-label", "Profil öffnen"); c.setAttribute("aria-label", "Shop öffnen");
    i.style.width = Math.max(4, 100 * (xp - xpFor(L)) / (xpFor(L + 1) - xpFor(L))) + "%"; bar.append(i);
    ln.append(lvEl("b", "", account.username), lvEl("em", "", "Lv " + L)); mid.append(ln, bar);
    av.append(avatar(account.username, "", account.avatar)); b.append(av, mid); b.onclick = openProfile;
    c.append(coinEl(), account.coins != null ? de(account.coins) : "…"); c.onclick = openShop;
    this.shadowRoot.replaceChildren(b, c);
  }
}
window.WLP = {
  get account() { return account; }, get token() { return account ? account.token : null; },
  on: (f) => subs.add(f), openLogin, openProfile, openShop, reward, egg: findEgg, drop: () => dropAccount(),
  avatars(m) { Object.assign(AVS, m); document.querySelectorAll("wl-av[p],wl-bg[p]").forEach((e) => { if (e.getAttribute("p") in m) e.draw(); }); },
  has: (id) => !!AVS[id],
  // Match auf nur einem Handy für den Zähler melden
  match: (g, id) => db.rpc("wl_match_handy", { p_game: g, p_id: id })
};
/* „Schon 123 Matches gespielt“ auf der Startseite: <wl-zahl g="ff"></wl-zahl>. Zeigt sofort die letzte bekannte Zahl und holt dann die neue. */
class WlZahl extends HTMLElement {
  async connectedCallback() {
    const g = this.getAttribute("g"), k = "wl_zahl_" + g; let alt = null; try { alt = localStorage.getItem(k); } catch (e) {}
    const zeig = (n) => { this.innerHTML = +n === 1 ? "Schon <b>1</b> Match gespielt" : `Schon <b>${de(+n)}</b> Matches gespielt`; };
    if (+alt) zeig(alt);
    const { data } = await db.rpc("wl_matches_zahl", {});
    if (data && +data[g]) { zeig(data[g]); try { localStorage.setItem(k, data[g]); } catch (e) {} }
  }
}
customElements.define("wl-zahl", WlZahl); customElements.define("wl-av", WlAv); customElements.define("wl-bg", WlBg); customElements.define("wl-bar", WlBar);
if (account) refreshShop();
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && account) refreshShop(); });
})();
