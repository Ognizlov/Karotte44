# Plattenwart

DJ-Bibliothek automatisch taggen, direkt im Browser. Vorbild ist der DaJent-Reel: Ordner rein, und jeder Track kommt mit BPM, Tonart, Energie, Stimmung und Hot Cues zurück.

**Benutzen:** https://plattenwart.est-pt-2.workers.dev öffnen oder `plattenwart.html` herunterladen und in Chrome oder Edge öffnen. Kein Server, keine Installation, die Musik verlässt den Rechner nicht.

**Kann:** MP3, WAV, FLAC, M4A, AIFF, OGG · Analyse wird gespeichert und nach einem Abbruch fortgesetzt · Werte und Cues von Hand ändern · Filter und „passt danach“ · Set-Vorschlag · Musik in sortierte Ordner kopieren, benannt als „Titel - Interpret“ (Chrome, Edge) · Export als rekordbox-XML (mit Beatgrid, Hot Cues, Playlists nach Energie und Stimmung), M3U8, CSV.

## Entwicklung

`src/` bearbeiten, dann:

- `node build.js` erzeugt `plattenwart.html`
- `npx wrangler deploy` lädt die gebaute Seite zu Cloudflare hoch
- `node test/test.js` prüft die Engine an synthetischen Tracks mit bekannten Werten
- `node test/eval-key.js <Ordner>` misst die Tonart an gelabelter Musik (`*.f32` mit 22050 Hz mono und `*.json`)

## Gemessene Genauigkeit

- Tonart: 65 % exakt, MIREX-Score 0,72 auf 105 Tracks des GiantSteps-Key-Datensatzes, die beim Einstellen nicht benutzt wurden.
- BPM: 90 von 100 Tracks gleich wie librosa.
- Energie und Stimmung sind Heuristiken ohne geprüfte Referenz.
