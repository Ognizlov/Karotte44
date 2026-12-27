# Mango Studio

Baut kurze Hochkant-Videos (1080×1920, 30 fps) mit **Mango**, einem frechen
Low-Poly-Kater, der jamaikanisches Patois spricht. Alles entsteht im Code:
3D-Figur, Räume, Stimme, Geräusche und Musik. Es sind keine fremden Clips,
Modelle von Figuren oder geklonten Stimmen drin.

| Story | Datei | Worum es geht |
| --- | --- | --- |
| Di Glass | `stories/glass.js` | Das Glas fällt. Schuld ist die Schwerkraft. |
| 3 A.M. | `stories/threeam.js` | Der Napf ist zu 98 % voll, also muss Mango verhungern. |
| Di Diet | `stories/diet.js` | Mango ist auf Diät und frisst bei drei Nachbarn. |

## Bauen

```bash
npm install
pip install qwen-tts librosa scipy soundfile
node build.mjs              # alle Stories -> out/mango-<story>.mp4
node build.mjs glass        # nur eine
node build.mjs --audio      # nur Stimmen und Ton, geht schnell
```

Dazu braucht es `ffmpeg` und Playwright mit Chromium. Die Modelle (Qwen3-TTS und
ein Lauterkenner, zusammen etwa 6 GB) laden sich beim ersten Mal von Hugging
Face. Hängt der Download, hilft `HF_HUB_DISABLE_XET=1`. Ohne Grafikkarte dauert
eine neue Zeile rund 40 Sekunden, fertige Zeilen werden wiederverwendet.

## So funktioniert der Akzent

Die Stimmen (`voices/`) hat eine KI nach einer Beschreibung erfunden, es ist
niemand geklont. Jede Zeile wird viermal gesprochen, zweimal davon aus einer
lautnahen Schreibweise (`RESPELL` in `voice.py`). Ein Lauterkenner hört alle
Versuche ab und behält den, der am nächsten an der Lautschrift (`ipa`) liegt:

```js
{ id: 'put', say: 'Mommy put har glass pon di table.', ipa: 'mˈami pˌʊt aɹ ɡlˈaːs pˌan di tˈiebl.' }
```

Die wichtigsten Regeln für neue Zeilen:

| Englisch | Patois-Laut | Beispiel |
| --- | --- | --- |
| *ay* (table, say) | `ie` | `tˈiebl`, `sˌie` |
| *oh* (go, bowl) | `uo` | `ɡˌuo`, `bˈuol` |
| *o* / *aw* (morning, clock) | `a`, `aː` | `mˈaːnɪn`, `aklˈak` |
| *ow* (now, brown) | `ou` | `nˈou`, `bɹˈoun` |
| *th* (the, that, three) | `d` / `t` | `di`, `dˈat`, `tɹˈiː` |
| can | `kj` | `kjˈan` |
| h am Wortanfang | fällt oft weg | `ˈʌŋɡɹi` (hungry) |

`ˈ` steht vor der betonten Silbe.

## Neue Story

Eine Datei in `stories/` kopieren. Jeder `beat` ist ein Satz mit Gesicht
(`pose`), Kamera (`cam`), Geräuschen (`sfx`) und Einblendungen (`fx`). Die
Zeiten ergeben sich von selbst aus der Länge der gesprochenen Sätze.
