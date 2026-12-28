# Gemeinsames Konto, Level und Shop

Ein Who-Liked-Account gilt für Who Liked, Falsche Frage und Duell. Mäxchen läuft ohne Account.

- `../who-liked/index.html` – Who-Liked-Seite; daraus kommen Katalog, Shop und Aussehen
- `art/` – alle Profilbilder, Rahmen und Hintergründe als 3D-Szenen (siehe unten)
- `profil.js`, `profil.html` – Profil-Modul für die beiden anderen Spiele, `konto.js` – deren Server-Teil
- `levels.sql` – Datenbank-Ergänzung (XP, Belohnungen, Gutschriften)
- `zaehler.sql` – Matchzähler auf den Startseiten (je Spiel, auch Gäste). Ein Match zählt, sobald die erste Runde aufgelöst ist

`node shared/build.mjs` erzeugt `profil.txt`, `profil-version.js` und `konto.js` in `src/` und `duell/src/`.
Beide Worker brauchen das Geheimnis `GAME_SECRET` (sein SHA-256 steht in der Tabelle `wl_secrets`).
Who Liked: `seite.js` liefert `index.html` aus und reicht den Rest an den bestehenden Server-Teil `index.js` weiter (liegt nur bei Cloudflare).

## Grafiken (`art/`)

Jedes Shop-Teil und jede Level-Belohnung ist eine kleine 3D-Szene in Python (Blender als Modul, dazu numpy-Effekte). Daraus entstehen fertige, nahtlose Schleifen:

| Art | Dateien |
| --- | --- |
| Profilbild, Rahmen | `<id>.webp` (bewegt, 256 px), `<id>-s.webp` (Standbild) |
| Hintergrund | `<id>.avif` (960×540), `<id>-m.avif` (Kachel im Shop, 320×180), `<id>-z.avif` (Streifen für Spielerzeilen, 480×160, macht `streifen.sh`), `<id>-s.webp` (Standbild) |

**Akku:** Jedes bewegte Bild muss das Handy laufend ausrechnen, je mehr Bildpunkte, desto teurer. Hintergründe laufen deshalb immer in der kleinsten passenden Größe (acht Spielerzeilen groß: 123 % eines Prozessorkerns, als Streifen: rund 10 %). Profilbilder und Rahmen zeigen Standbilder, und die Regie in `who-liked/index.html` („Grafiken“) lässt höchstens ein großes und ein kleines gleichzeitig je einmal durchlaufen. Ohne Berührung ruhen Profilbilder nach 40 Sekunden, Hintergründe nach 3 Minuten. Schmuck-Animationen im CSS laufen nie endlos. Bitte so lassen, wenn etwas Neues dazukommt.
Passt das Standbild eines neuen Teils nicht zu 12 % der Schleife, kommt die Nummer des passenden Einzelbilds in `ART_HALT`, sonst springt das Bild beim Start.

- `run.py` rendert, `kit.py` ist der Baukasten (Formen, Materialien, Fell, Licht), `fx.py`/`bgk.py` sind Effekte, `bg3.py` Landschaften
- `av_*.py` Profilbilder, `fr_*.py` Rahmen, `bg_*.py` Hintergründe. Der Name in `@item(...)`/`@bg(...)` ist die ID aus dem Katalog in `who-liked/index.html`
- Rahmen: Das Profilbild ist der Kreis mit Radius 1, die Zeichenfläche geht bis 1,6

```
pip install bpy numba scipy scikit-image pillow        # Python 3.13, dazu ffmpeg mit libsvtav1 und die Schrift IPA Gothic
python run.py av_tiere avatar:s-fox --still --out aus  # Vorschau (Standbild)
python run.py bg_himmel all --samples 12 --out aus     # fertige Schleifen
bash streifen.sh aus                                   # Streifen für die Spielerzeilen
python upload.py aus --stand 3                         # nach Cloudflare KV, nur Geändertes
```

Ausgeliefert werden die Dateien vom Worker `falsche-frage` unter `/art/<Stand>/…`. Browser und Cloudflare behalten sie dauerhaft. Wird ein Bild ausgetauscht, bekommt es deshalb einen neuen Stand: mit `python upload.py aus --stand 3` hochladen (Schlüssel `3/avatar/…`), in `ART_NEW` (`who-liked/index.html`) eintragen und neu bauen. Alle anderen Bilder bleiben im Speicher der Spieler.
Neue Teile brauchen zusätzlich eine Zeile mit Preis in der Tabelle `wl_shop_items`.

## Easter Egg

Wer auf der Startseite eines der Spiele `1111` als Lobbycode eintippt, bekommt das geheime Profilbild `g-neon` („DJ Enabel“). Freigeschaltet wird es in der Datenbank (`wl_egg` in `levels.sql`), die Enthüllung steht als `showEgg` in `who-liked/index.html`. Zu kaufen ist es nicht, und Lobbys mit dem Code 1111 werden nie vergeben.
`art/geheim.py` macht die Schleife aus einem Foto. Das Foto selbst liegt absichtlich nicht im Repo.

`passwort.sql` legt die Datenbankfunktion `wl_set_password` an: Wer angemeldet ist, kann im Profil unter „Meine Zugangsdaten“ ein neues Passwort festlegen (Passwörter liegen nur als Hash vor und lassen sich nicht anzeigen).
