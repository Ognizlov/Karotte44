# Falsche Frage

Partyspiel: Alle bekommen dieselbe Frage, nur die Imposter eine andere. Live unter https://falsche-frage.est-pt-2.workers.dev

- `src/index.html` – die Spielseite (Online-Lobby und lokaler Ein-Handy-Modus)
- `src/questions.js` – alle Fragenpaare der Modi Klassisch, Spicy und Funny
- `src/worker.js` – Cloudflare Worker; ein Durable Object pro Lobby (4-stelliger Code) hält den Spielzustand

Lokal starten: `npm install` und `npm run dev`. Hochladen: `npm run deploy`.
