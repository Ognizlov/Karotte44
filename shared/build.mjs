// Baut aus who-liked/index.html (Katalog, Shop, Aussehen) und shared/profil.js das gemeinsame Profil-Modul.
// Aufruf: node shared/build.mjs  → profil.txt in src/, duell/src/ und maexchen/src/ (plus Versionsdatei)
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import vm from 'node:vm';
const R = path.resolve(import.meta.dirname, '..'), rd = f => fs.readFileSync(path.join(R, f), 'utf8');
const P = rd('who-liked/index.html');
const cut = (a, b, from = 0) => { const i = P.indexOf(a, from); if (i < 0) throw Error('fehlt: ' + a); const j = P.indexOf(b, i + a.length); if (j < 0) throw Error('fehlt: ' + b); return P.slice(i, j); };
const dlg = id => cut(`<dialog id="${id}"`, '</dialog>') + '</dialog>';
let css = cut('<style>', '</style>').slice(7);
css = css.replace(/:root\b/g, ':host').replace(/^( *)body \{/gm, '$1.wlroot {')
  + `\n:host{all:initial;color-scheme:dark}.wlroot{min-height:0;background:none;overflow:visible;padding:0}
#xpToast{position:fixed;z-index:2147483000;left:50%;bottom:calc(20px + env(safe-area-inset-bottom));transform:translate(-50%,300%);display:flex;gap:12px;align-items:center;padding:9px 18px;border-radius:99px;background:#17132a;border:2px solid #8b5cf6;color:#fff;font:700 17px Fredoka,Nunito,sans-serif;transition:visibility .35s,transform .35s cubic-bezier(.2,1.4,.4,1);pointer-events:none;visibility:hidden;box-shadow:0 8px 24px rgba(0,0,0,.4)}#xpToast.on{visibility:visible;transform:translate(-50%,0)}#xpToast .amt{color:#ffd34d}`;
// Nur die Regeln für Profilbilder; Rahmenmaße relativ zur Elementgröße
const lines = css.split('\n'); let avcss = '';
for (let i = 0; i < lines.length; i++) { const l = lines[i]; if (/^\s*\.av(?=[ .\[{:])/.test(l) && !/\.av\.(xs|md|lg)/.test(l)) { let s = l, k = i; while ((s.match(/\{/g) || []).length > (s.match(/\}/g) || []).length) s += '\n' + lines[++k]; avcss += s + '\n'; } }
avcss = avcss.replace(/(-?)(\d+(?:\.\d+)?)px \* var\(--s\)/g, (m, s, n) => `${s}${(n * 2.6).toFixed(1)}cqmin`);
avcss += (css.match(/@keyframes fr\w+ \{(?:[^{}]|\{[^{}]*\})*\}/g) || []).join('\n') + `
:host{display:inline-block;container-type:size;--display:Fredoka,Nunito,sans-serif;--glass2:rgba(255,255,255,.12)}
.av{width:100cqw;height:100cqw;font-size:46cqmin;line-height:1}
.bgSet{position:absolute;inset:0;background-image:var(--pbg);background-size:cover;background-position:center;border-radius:inherit}
:host(wl-bg){position:absolute;inset:0;pointer-events:none;border-radius:inherit;overflow:hidden}
:host(wl-bar){display:flex;container-type:normal;justify-content:flex-end;align-items:center;gap:8px;font:700 15px/1.2 Nunito,system-ui,sans-serif}
:host(wl-bar) button{font:inherit;cursor:pointer;color:#f6f4ff;background:#17132a;border:2px solid #0b0816;border-radius:99px;min-height:46px;display:flex;align-items:center;gap:10px;padding:4px 14px 4px 6px;min-width:0}
:host(wl-bar) button.in{padding:4px 20px;background:var(--wl-knopf,#6d3cf0);color:var(--wl-knopf-text,#fff)}:host(wl-bar) button:focus-visible{outline:4px solid #25f4ee;outline-offset:2px}
.pic1{flex:none;width:30px;height:30px;margin:3px 5px;container-type:size}.mid{display:grid;gap:4px;min-width:96px}.ln{display:flex;gap:7px;align-items:center;min-width:0}.ln b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:32vw}.ln em{font-style:normal;font-size:12px;padding:1px 7px;border-radius:99px;background:linear-gradient(120deg,#2563eb,#7c3aed);white-space:nowrap}
.bar{height:6px;border-radius:9px;background:rgba(255,255,255,.18);overflow:hidden}.bar i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#25f4ee,#8b5cf6)}
:host(wl-bar) button.coins{color:#ffd34d;padding:4px 14px;gap:6px}.coin{width:18px;height:18px;flex:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important}}`;
const html = rd('shared/profil.html').replace('%AUTH%', () => dlg('authDlg')).replace('%SHOP%', () => dlg('shopDlg')).replace('%PX%', () => dlg('pxDlg')).replace('%ACC%', () => cut('<section class="accBox">', '</section>') + '</section>');
const parts = {
  CSS: JSON.stringify(css), AVCSS: JSON.stringify(avcss), HTML: JSON.stringify(html),
  CATALOG: cut('const svgUrl = ', '/* Liste füllen: rows'),
  ACCOUNT: cut('/* Profilbild: Bild aus der Galerie', 'async function syncMyPlayerAvatar')
    + cut('let pendingSignupAvatar = null;', '$("loginBtn").addEventListener').replace('function dropAccount() { account = null; saveAccount(null); renderAccount(); }', 'function dropAccount() { account = null; saveAccount(null); renderAccount(); emit("logout"); }')
        .replace('Mit Account werden deine Statistiken über alle Spiele gespeichert.', 'Nimm deinen Who-Liked-Account. Ein Account gilt für Who Liked, Falsche Frage, Duell und Mäxchen.')
    + cut('$("authClose").addEventListener', '$("authForm").addEventListener'),
  SHOPJS: cut('/* ---------- Shop: Münzen, Anprobieren', '/* Eigener Hintergrund als Seitenhintergrund').replace('Münzen: 4 pro Treffer + Bonus für Platz 1–3', 'Münzen gibt es in allen Spielen'),
};
let js = rd('shared/profil.js');
for (const k in parts) { if (!js.includes(`%${k}%`)) throw Error('Platzhalter ' + k); js = js.replace(`%${k}%`, () => parts[k]); }
new vm.Script(js);
const v = crypto.createHash('sha256').update(js).digest('hex').slice(0, 10);
for (const d of ['src', 'duell/src', 'maexchen/src']) { fs.writeFileSync(path.join(R, d, 'profil.txt'), js); fs.copyFileSync(path.join(R, 'shared/konto.js'), path.join(R, d, 'konto.js')); fs.writeFileSync(path.join(R, d, 'profil-version.js'), `export default '${v}';\n`); }
console.log('profil', js.length, v);
