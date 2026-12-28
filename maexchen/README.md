# Mäxchen

Würfel-Bluffspiel mit einem Handy, das reihum gegeben wird. Ohne Anmeldung: Namen eintragen und los. Live: https://maexchen.est-pt-2.workers.dev

- `src/regeln.js` – Spielregeln ohne Oberfläche
- `client/spiel.js` – Oberfläche und Ablauf · `client/szene.js` – 3D-Tisch, Becher, Würfel (three.js) · `client/ton.js` – Geräusche
- `src/index.html` – Seite und Gestaltung · `src/worker.js` – Cloudflare Worker, liefert nur die Seite aus
- `src/spiel.txt`, `src/spiel-version.js` sind erzeugt, nicht von Hand ändern

Nach Änderungen: `node maexchen/build.mjs` (im Hauptordner), lokal starten mit `npx wrangler dev` in diesem Ordner.

Die Startseite zeigt, wie viele Matches schon gespielt wurden (`../shared/zaehler.sql`, gemeldet wird nur „ein Match“, keine Namen). Namen und der laufende Spielstand liegen nur im Browser des Handys, nach dem Neuladen geht es weiter. Die 3D-Szene rechnet nur, solange sich etwas bewegt.
Bis Dezember 2026 gab es zusätzlich Accounts mit XP und eine Lobby für mehrere Handys. Wer das zurückwill, findet es im Verlauf (Commit d0d7da4).
