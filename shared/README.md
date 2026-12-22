# Gemeinsames Konto, Level und Shop

Ein Who-Liked-Account gilt für Who Liked, Falsche Frage und Duell.

- `../who-liked/index.html` – Who-Liked-Seite; daraus kommen Katalog, Shop und Aussehen
- `levels.js`, `levels.css` – Level-System und Belohnungen (stehen auch in der Who-Liked-Seite; bei Änderungen dort mitziehen)
- `profil.js`, `profil.html` – Profil-Modul für die beiden anderen Spiele, `konto.js` – deren Server-Teil
- `levels.sql` – Datenbank-Ergänzung (XP, Belohnungen, Gutschriften)

`node shared/build.mjs` erzeugt `profil.txt`, `profil-version.js` und `konto.js` in `src/` und `duell/src/`.
Beide Worker brauchen das Geheimnis `GAME_SECRET` (sein SHA-256 steht in der Tabelle `wl_secrets`).
Who Liked: `seite.js` liefert `index.html` aus und reicht den Rest an den bestehenden Server-Teil `index.js` weiter (liegt nur bei Cloudflare).
