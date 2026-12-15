# Karotte44

## GlasDesign

Ein kleines Windows-Programm, das der Taskleiste und den Fenstern einen Glas-Look gibt.
Es läuft unauffällig als Symbol unten rechts im Infobereich und kann automatisch mit Windows starten.

### Herunterladen

Unter **Releases → „GlasDesign – neueste Version“** liegt `GlasDesign.exe`.
Es muss nichts installiert werden, auch kein .NET.

Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“,
weil das Programm nicht signiert ist: **Weitere Informationen → Trotzdem ausführen**.

Tipp: Die `.exe` vorher an einen festen Ort legen, z. B. `C:\Programme\GlasDesign\` oder
`Dokumente\GlasDesign\`, denn der Autostart merkt sich diesen Pfad.

### Funktionen

| Bereich | Möglichkeiten |
| --- | --- |
| Taskleiste | Normal, Klar, Getönt, Milchglas, Acryl, mit Farbton und Farbstärke |
| Fenster | Mica, Acryl, Mica Alt (Windows 11 22H2+), dunkle Titelleisten, farbiger Rahmen |
| Experimentell | Glas auch im Fensterinhalt |
| Ausnahmen | Programme, die nicht verändert werden sollen (z. B. `chrome`) |
| System | „Mit Windows starten“ |

Bedienung: Linksklick auf das Tray-Symbol öffnet die Einstellungen, Rechtsklick zeigt das Menü
(Pause, Beenden). Beim Beenden wird alles wieder auf normal zurückgesetzt.

Die Einstellungen liegen in `%APPDATA%\GlasDesign\settings.json`.

### Selbst bauen

```
dotnet publish GlasDesign/GlasDesign.csproj -c Release -o out
```

Benötigt das .NET 8 SDK unter Windows. Bei jedem Push baut GitHub Actions die `.exe` automatisch.
