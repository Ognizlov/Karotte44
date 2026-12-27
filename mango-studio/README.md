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
pip install torch scipy soundfile huggingface_hub transformers loguru
pip install --no-deps kokoro
node build.mjs              # alle Stories -> out/mango-<story>.mp4
node build.mjs glass        # nur eine
node build.mjs --audio      # nur Stimmen und Ton, geht schnell
```

Dazu braucht es `ffmpeg` und Playwright mit Chromium. Das Stimmmodell (Kokoro,
Apache-2.0) lädt sich beim ersten Mal von Hugging Face. Hängt der Download,
hilft `HF_HUB_DISABLE_XET=1`.

## So funktioniert der Akzent

Normale Sprach-KIs lesen Patois mit amerikanischem Akzent vor. Deshalb steht in
jeder Zeile neben dem Untertitel (`say`) die Lautschrift (`ipa`), und nur die
wird gesprochen:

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

`ˈ` steht vor der betonten Silbe. Stimmhöhe, Mischung und Melodie der beiden
Figuren stehen in `voice.py` unter `CAST`.

## Neue Story

Eine Datei in `stories/` kopieren. Jeder `beat` ist ein Satz mit Gesicht
(`pose`), Kamera (`cam`), Geräuschen (`sfx`) und Einblendungen (`fx`). Die
Zeiten ergeben sich von selbst aus der Länge der gesprochenen Sätze.
