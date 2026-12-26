# Mäxchen

Würfel-Bluffspiel: in einer Lobby mit 4-stelligem Code jeder am eigenen Handy, oder mit einem Handy, das rumgegeben wird. Live: https://maexchen.est-pt-2.workers.dev

- `src/regeln.js` – Spielregeln und Belohnungen ohne Oberfläche. Handy und Server benutzen dieselbe Datei.
- `client/spiel.js` – Oberfläche und Ablauf · `client/szene.js` – 3D-Tisch, Becher, Würfel (three.js) · `client/ton.js` – Geräusche · `client/netz.js` – Verbindung zur Lobby
- `src/index.html` – Seite und Gestaltung · `src/worker.js` – Cloudflare Worker · `src/tisch.js` – Lobby (ein Durable Object je Code)
- `src/spiel.txt`, `src/spiel-version.js`, `src/profil.txt`, `src/profil-version.js`, `src/konto.js` sind erzeugt, nicht von Hand ändern

Nach Änderungen: `node shared/build.mjs && node maexchen/build.mjs` (im Hauptordner), lokal starten mit `npx wrangler dev` in diesem Ordner.

**Lobby:** Der Server würfelt und schickt einen Wurf nur an das Handy, das gewürfelt hat. Ob ein Bluff geklappt hat, erfahren die anderen erst am Spielende. Ist jemand länger als 12 Sekunden nicht verbunden und dran, können die anderen ohne diese Person weiterspielen. XP schreibt der Server am Ende selbst gut.

**XP und Münzen mit einem Handy:** Wer mitsammeln will, meldet sich kurz an. Der Server gibt dafür eine unterschriebene Karte aus (24 Stunden gültig, nur zum Gutschreiben), danach wird die Person sofort wieder abgemeldet. Zum Spielstart gibt es einen unterschriebenen Spielschein, am Ende schickt das Handy alle Züge. Der Server spielt sie mit `regeln.js` nach und schreibt jedes Spiel höchstens einmal gut. Er braucht dafür das Geheimnis `GAME_SECRET` (wie die anderen Spiele).
