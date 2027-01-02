# Lyric Studio

Macht aus einem Song und seinem Text ein Hochkant-Video (1080×1920, 60 fps):
Der Text erscheint Wort für Wort genau dann, wenn er gesungen wird, und zu jeder
Zeile gibt es ein eigenes animiertes Bild. Drei Looks: Neon (`stahl`),
Papier-Collage (`papier`) und Pixel-Arcade (`arcade`).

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

## Looks „print“ und „pixel“

`songs/papier/song.js` und `songs/arcade/song.js` haben statt Textzeilen feste
Zeiten: `look: 'print'` oder `'pixel'`, `shots: [[Sekunde, Bild], ...]` und bei
„print“ `words: [[von, 'WORT', bis], ...]`. `c.at(5.08)` rechnet eine Zeit aus dem
Song in die Zeit des Bildes um. Bausteine liegen in `engine/kit.js` (Figur mit
Fernseherkopf, Pokal, Uhr, Krone, Feuer ...).

`loop.py` baut dazu ein eigenes Instrumental im passenden Tempo.

## Fertige Songs (Neon-Look)

`songs/party`, `songs/3065`, `songs/neymar`, `songs/doppelpack`, `songs/maerchen`, `songs/dior`, `songs/bergs`, `songs/nacht`, `songs/sowieso`, `songs/mansory`, `songs/feuermelder`, `songs/battlefield`, `songs/usa`, `songs/burberry`, `songs/stil2`, `songs/weste`, `songs/gladbach1` (Stil 1) und `songs/gladbach2` (Stil 2) enthalten nur die Animationen. Song (`audio.*`) und
Text (`text.js`, eine Liste von Wörtern pro Zeile) liegen nicht im Repo, weil es
öffentlich ist. Beides vor dem Bauen in den Ordner legen. Größere Bausteine
(Autos, Feuer, Pokal, Uhr, Schlangen ...) stehen in `engine/parts.js`, die Sagenwelt
(Drache, Medusa, Richter, Stadion, Ball, Felge ...) in `engine/myth.js`, das Liebespaar in
`engine/pair.js`, das Weltall (Planeten, Rakete, Sternbilder, Schwarzes Loch) in `engine/space.js`. `intro` ist ein Bild vor der ersten Zeile, `fix` setzt falsch gemessene Wörter neu.

## Style 4 „Moonlight“ (`songs/yours`, `songs/human`, `songs/wake`, `songs/closedeyes`, `songs/chest`, `songs/friends`, `songs/stars`, `songs/puppet`, `songs/always`, `songs/hook`, `songs/somewhere`, `songs/wannaknow`, `songs/better`, `songs/marry`, `songs/stranger`, `songs/dejavu`, `songs/perfect`, `songs/brightside`)

Nachtschwarz und Pink, Figuren nur aus Leuchtlinien vor einem riesigen Mond, goldene Funken, weiche Übergänge.
`style: 4`, `scenes: [[Sekunde, Bild], ...]` und `pages` aus `text.js` (Seiten > Reihen > `[Wort, Sekunde, pink?]`, nicht im Repo).
Bausteine in `engine/moonlight.js`: Mädchen und Junge (`figure`, Hände gehen genau an einen Punkt), Mond, Stadt, Dach, Herz, Funken, Schmetterling.

## Echtes 3D (`film/`)

`songs/weste`, `songs/latenight`, `songs/gladbach`, `songs/jahr1999`, `songs/ice` und `songs/outfits` (jeweils `film.py`) sind 3D-Filme mit Blender (Cycles) statt gezeichneter Bilder. Song und Text liegen auch hier nicht im Repo. Benötigt: `pip install bpy fonttools brotli`.

1. `python film/font.py` legt die Schriften an.
2. `node film/times.mjs <name>` macht aus `songs/<name>/text.js` (Wörter mit Sekunden) die Zeiten für den Film.
3. `python film/film.py weste --stills 4,8.2 --scale 35` rechnet einzelne Bilder zum Prüfen.
4. `python film/film.py weste --scale 66 --samples 7` rechnet alle Bilder (etwa 8 Sekunden pro Bild, setzt nach einem Abbruch fort).
5. `film/cut.sh weste 3.55 17.46` macht daraus mit dem Sound `out/weste-3d.mp4`.

Bausteine: `film/kit.py` (Material, Licht, Kamera, Kette, Buchstaben), `film/things.py` (Geld, Schilder, Krone, Glasscherben ...), `film/things2.py` (Hochhaus, Jet, Auge, Handy, Rad, Tacho, Controller, Sofa, Plattenspieler ...), `film/things3.py` (Kapuzen, Fußball, Schnee, Tanne, Laterne, Zählwerk, Socken, Megafon, Herz, Planet, Zauberwürfel, Schloss, Kleid, Rose, Tresor ...), `film/things4.py` (Pufferjacke, Auto, Korsage, Vorhang, Kanone, Geldscheine ...), `film/stage.py` (Wortreihen, Licht, Kamerafahrt).

## Klassiker mit eigenem Rap

`songs/frei` („Die Gedanken sind frei“, Volkslied) und `songs/erlkoenig` („Erlkönig“,
Goethe, 1782) sind gemeinfrei. Beat und Stimme sind selbst gemacht:
`python rapsong.py <song> <Ordner mit Aufnahmen>` legt jede Zeile aus `rap.json`
auf einen Takt und schreibt `audio.wav` und `vocals.wav`.

## Technik

- `align.py` findet den Zeitpunkt jedes Wortes und misst den Bass. Liegt eine
  saubere Gesangsspur als `vocals.wav` daneben, wird sie dafür genommen.
- `beat.py` hat nur den Demo-Song „Stahl“ gebaut (eigener Text, eigener Beat,
  KI-Stimme ohne echtes Vorbild).

Benötigt: `npm install`, `pip install torch transformers librosa scipy soundfile`,
`ffmpeg`, Playwright mit Chromium.
