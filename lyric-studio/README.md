# Lyric Studio

Macht aus einem Song und seinem Text ein Hochkant-Video (1080×1920, 60 fps):
Der Text erscheint Wort für Wort genau dann, wenn er gesungen wird, und zu jeder
Zeile gibt es ein eigenes animiertes Bild im Neon-Look.

## Neuer Song

1. Ordner `songs/<name>/` anlegen und den Sound als `audio.mp3` oder `audio.wav`
   hineinlegen. Nur Sounds nehmen, die man benutzen darf.
2. `songs/<name>/song.js` schreiben (Vorlage: `songs/stahl/song.js`).
3. Bauen: `node build.mjs <name>` → `out/<name>.mp4`

Einzelne Bilder zum Prüfen: `node build.mjs <name> --stills 1.5,4,8.2`

## Text und Bilder

```js
{ text: 'Kam aus dem / r:Block, | wo der Fahrstuhl / r:nie r:geht',
  shots: [[0, block], [4, lift]] }
```

- `/` neue Reihe, `|` neue Texttafel, `r:` rot, `g:` gold, `b:` blau
- `shots`: ab welchem Wort (gezählt ab 0) welches Bild läuft, optional mit
  `'zoom'` statt Wischblende
- Ein Bild ist eine Funktion `(g, t, c)`. `c.w(3)` ist der Moment, in dem Wort 3
  kommt. So knallt der Effekt genau auf das Wort. `c.bass` pulsiert mit dem Bass.
- Fertige Bausteine in `engine/lib.js`: Figuren, Wolf, Krone, Stadt, Regen,
  Strahlen, Splitter, Infokarte und mehr

## Technik

- `align.py` findet den Zeitpunkt jedes Wortes und misst den Bass. Liegt eine
  saubere Gesangsspur als `vocals.wav` daneben, wird sie dafür genommen.
- `beat.py` hat nur den Demo-Song „Stahl“ gebaut (eigener Text, eigener Beat,
  KI-Stimme ohne echtes Vorbild).

Benötigt: `npm install`, `pip install torch transformers librosa scipy soundfile`,
`ffmpeg`, Playwright mit Chromium.
