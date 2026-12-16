# Karotte44

## GlasDesign

Glas-Oberfläche im iOS-Stil für Windows 11: ein schwebendes Glas-Dock mit Start-Knopf und Uhr
und ein Kontrollzentrum zum Aufklappen. Standard ist klares Glas mit Glanz und Lichtkanten (kaum Leistungsbedarf);
optional gibt es laufende Hintergrund-Unschärfe.
Das Programm läuft als Symbol im Infobereich und kann automatisch mit Windows starten.

### Herunterladen

Unter **Releases → „GlasDesign – neueste Version“** liegt `GlasDesignV<Nummer>.exe` (z. B. `GlasDesignV11.exe`).
Es muss nichts installiert werden, auch kein .NET.

Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“,
weil das Programm nicht signiert ist: **Weitere Informationen → Trotzdem ausführen**.

Tipp: Die `.exe` vorher an einen festen Ort legen, z. B. `C:\Programme\GlasDesign\` oder
`Dokumente\GlasDesign\`, denn der Autostart merkt sich diesen Pfad.

### Funktionen

| Bereich | Möglichkeiten |
| --- | --- |
| Dock | Angeheftete und laufende Apps, Punkt unter laufenden Apps, Klick = öffnen/wechseln/minimieren, Drag & Drop zum Anheften, Rechtsklick-Menü |
| Dock-Extras | Start-Knopf links, Uhr rechts (Klick öffnet das Kontrollzentrum) |
| Kontrollzentrum | WLAN, Bluetooth, Dunkelmodus, Sperren, Musiksteuerung mit Cover, Lautstärke, Helligkeit (Laptop), Screenshot, Einstellungen, Rechner, Energie |
| Glas | Klar, Hell oder Dunkel; Unschärfe Aus (Standard), Leicht oder Stark; farbiger Schimmer (Glas nimmt die Umgebungsfarbe an) |
| Windows-Taskleiste | Wird ausgeblendet (abschaltbar); beim Beenden kommt sie zurück |
| Fenster | Mica/Acryl-Titelleisten, dunkle Titelleisten, farbiger Rahmen |
| Desktop-Widgets | Ordner-Widgets im iOS-Stil für Desktop-Verknüpfungen, „Desktop aufräumen“ sortiert automatisch, normale Symbole ausblendbar, Raster zum Ausrichten (ein/aus, Größe einstellbar, weiße Linien beim Ziehen), Symbole bewegen sich beim Drüberfahren |
| Startmenü | Windows-Taste öffnet ein eigenes Glas-Startmenü: Suche, Vorschläge, alle Apps (inkl. Store-Apps), Energie; originales Startmenü per Knopf oder Strg+Esc |
| Sperrbildschirm | Nach einstellbarer Inaktivität: große Uhr in der Mitte, darunter die laufende Musik mit Steuerung; Maus/Taste blendet aus |
| System | „Mit Windows starten“, Vollbild-Erkennung (Dock verschwindet bei Spielen und Videos) |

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
