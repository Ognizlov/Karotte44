# Karotte44

## GlasDesign

Glas-Oberfläche im iOS-Stil für Windows 11: ein schwebendes Glas-Dock, eine Glas-Statusleiste
oben und ein Kontrollzentrum zum Aufklappen. Das Glas ist echt: Der Hintergrund wird laufend
unscharf gerechnet, dazu kommen Glanz, Lichtkanten und eine automatische Abdunklung bei hellem Hintergrund.
Das Programm läuft als Symbol im Infobereich und kann automatisch mit Windows starten.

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
| Dock | Angeheftete und laufende Apps, Punkt unter laufenden Apps, Klick = öffnen/wechseln/minimieren, Drag & Drop zum Anheften, Rechtsklick-Menü |
| Statusleiste | Start-Knopf, aktives Programm, Datum und Uhrzeit, WLAN, Lautstärke, Akku |
| Kontrollzentrum | WLAN, Bluetooth, Dunkelmodus, Sperren, Musiksteuerung mit Cover, Lautstärke, Helligkeit (Laptop), Screenshot, Einstellungen, Rechner, Energie |
| Glas | Klar, Hell oder Dunkel; starke oder leichte Unschärfe |
| Windows-Taskleiste | Wird ausgeblendet (abschaltbar); beim Beenden kommt sie zurück |
| Fenster | Mica/Acryl-Titelleisten, dunkle Titelleisten, farbiger Rahmen |
| System | „Mit Windows starten“, Vollbild-Erkennung (Dock/Leiste verschwinden bei Spielen und Videos) |

Bedienung: Linksklick auf das Tray-Symbol öffnet die Einstellungen, Rechtsklick zeigt das Menü
(Kontrollzentrum, Pause, Beenden). Beim Beenden wird alles wieder auf normal zurückgesetzt.

Falls die Windows-Taskleiste einmal nicht zurückkommt: GlasDesign starten und über das Tray-Menü beenden,
oder in den Einstellungen „Windows-Taskleiste ausblenden“ abschalten.

Die Einstellungen liegen in `%APPDATA%\GlasDesign\settings.json`.

### Selbst bauen

```
dotnet publish GlasDesign/GlasDesign.csproj -c Release -o out
```

Benötigt das .NET 8 SDK unter Windows. Bei jedem Push baut GitHub Actions die `.exe` automatisch.
