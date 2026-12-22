# Karotte44

## GlasDesign

Glas-Oberfläche im iOS-Stil für Windows 11: ein schwebendes Glas-Dock mit Start-Knopf und Uhr
und ein Kontrollzentrum zum Aufklappen. Standard ist klares Glas mit Glanz und Lichtkanten (kaum Leistungsbedarf);
optional gibt es laufende Hintergrund-Unschärfe.
Das Programm läuft als Symbol im Infobereich und kann automatisch mit Windows starten.

### Herunterladen

Unter **Releases → „GlasDesign – neueste Version“** liegt `GlasDesignV<Nummer>.exe` (z. B. `GlasDesignV28.exe`).
Es muss nichts installiert werden, auch kein .NET.

Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“,
weil das Programm nicht signiert ist: **Weitere Informationen → Trotzdem ausführen**.

Tipp: Die `.exe` vorher an einen festen Ort legen, z. B. `C:\Programme\GlasDesign\` oder
`Dokumente\GlasDesign\`, denn der Autostart merkt sich diesen Pfad.

### Funktionen

| Bereich | Möglichkeiten |
| --- | --- |
| Dock | Angeheftete und laufende Apps, Punkt unter laufenden Apps, Klick = öffnen/wechseln/minimieren, Drag & Drop zum Anheften, Rechtsklick-Menü |
| Dock-Extras | Start-Knopf links, Uhr rechts (Klick öffnet das Kontrollzentrum), Pfeil für Hintergrund-Apps wie bei Windows (Klick = öffnen, Rechtsklick = beenden – auch GlasDesign selbst) |
| Kontrollzentrum | WLAN, Bluetooth, Dunkelmodus, Sperren, Musiksteuerung mit Cover, Lautstärke, Helligkeit (Laptop), Screenshot, Einstellungen, Rechner, Energie |
| Glas | Klar, Hell oder Dunkel; Unschärfe Aus (Standard), Leicht oder Stark; farbiger Schimmer (Glas nimmt die Umgebungsfarbe an) |
| Windows-Taskleiste | Wird komplett ausgeblendet, auch kein Herausfahren mehr am unteren Rand (abschaltbar); beim Beenden kommt sie zurück |
| Fenster | Mica/Acryl-Titelleisten, dunkle Titelleisten, farbiger Rahmen |
| Desktop-Widgets | Ordner-Widgets im iOS-Stil für Desktop-Verknüpfungen, „Desktop aufräumen“ sortiert automatisch, normale Symbole ausblendbar, Raster zum Ausrichten (ein/aus, Größe einstellbar, weiße Linien beim Ziehen), Symbole bewegen sich beim Drüberfahren |
| Equalizer | Desktop-Widget, das live zur gerade laufenden Musik tanzt (Farben per Rechtsklick). Mit Bass-Booster bis +20 dB und darunter Lautstärke-Booster „LAUT“ bis +24 dB für den ganzen PC-Ton: lauter als 100 %, ein Begrenzer mit Vorausschau hält jede Spitze unter der Grenze, damit nichts klirrt (nutzt das kostenlose Equalizer APO, einmalige Einrichtung) |
| Sparmodus | Weniger Grafikleistung: Animationen mit max. 30 Bildern/s, seltener im Hintergrund aktualisieren (Einstellungen → System) |
| KI-Assistent „Athena“ | Chat über die Kugel im Dock oder das Partikel-Widget auf dem Desktop (Klick = sprechen, Doppelklick = Chat). Per Text oder Mikrofon fragen, Antworten werden vorgelesen; kann Apps öffnen und schließen, Fenster steuern, Ordner öffnen, den PC sperren, herunterfahren oder neu starten (30 s zum Abbrechen), Musik steuern, Lautstärke ändern, im Web suchen. Einfache Befehle („nächstes Lied“, „leiser“, „öffne Spotify“) gehen sofort ohne KI. Wahlweise Google Gemini (kostenloser Schlüssel von aistudio.google.com) oder Claude (console.anthropic.com, pro Anfrage). Name einstellbar. Aktivierung per Zuruf („Hey Athena“, offline erkannt, Empfindlichkeit einstellbar), Mikrofon wählbar mit Test. Natürliche Frauenstimme über Gemini (mit demselben Schlüssel, begrenzt pro Tag) oder Microsoft Neural über Azure Speech (eigener Schlüssel, 500.000 Zeichen/Monat kostenlos); sonst Windows-Stimme. Die Stimme wird gestreamt (spricht schon während sie erzeugt wird); eigene sanfte Töne beim Zuhören |
| Schließ-Animation | Fenster ploppen beim Schließen kurz auf, schrumpfen, verschwimmen und blenden aus |
| Startmenü | Windows-Taste öffnet ein eigenes Glas-Startmenü: Suche, Vorschläge, alle Apps (inkl. Store-Apps), Rechtsklick auf eine App: Öffnen, Als Administrator ausführen, Dateispeicherort öffnen, Im Dock anheften, Deinstallieren; Energie; originales Startmenü per Knopf oder Strg+Esc |
| Sperrbildschirm | Nach einstellbarer Inaktivität, aber nur auf dem Desktop (nie über YouTube, Spielen oder offenen Programmen): große Uhr in der Mitte, darunter die laufende Musik mit Steuerung; Maus/Taste blendet aus |
| System | „Mit Windows starten“, Vollbild-Erkennung (Dock verschwindet bei Spielen und Videos; mit der Windows-Taste kommt es davor und man kann direkt eine andere App öffnen) |
| Windows-Standard | Oben in den Einstellungen (oder im Tray-Menü / Rechtsklick aufs GlasDesign-Symbol im Dock) jederzeit zwischen GlasDesign und dem normalen Windows wechseln: Taskleiste, Startmenü, Desktop-Symbole, Hell/Dunkel und Ton wie vor GlasDesign. „Alles zurücksetzen“ macht dasselbe, nimmt GlasDesign aus dem Autostart und beendet es |
| Admin-Modus | In den Einstellungen unter „System“ mit Passwort: Leistungsmonitor mit CPU, Grafikkarte und RAM von GlasDesign und dem ganzen PC, „mit vs. ohne GlasDesign“ live und als echte Vergleichsmessung |

Bedienung: Linksklick auf das Tray-Symbol öffnet die Einstellungen, Rechtsklick zeigt das Menü
(Kontrollzentrum, Windows-Standard, Alles zurücksetzen, Beenden). Beim Beenden wird alles wieder auf normal zurückgesetzt.

Falls die Windows-Taskleiste einmal nicht zurückkommt (z. B. weil GlasDesign im Task-Manager hart beendet wurde):
GlasDesign starten und „Zu Windows-Standard wechseln“ oder „Alles zurücksetzen“ wählen – oder den PC neu starten.

Die Einstellungen liegen in `%APPDATA%\GlasDesign\settings.json`.

### Selbst bauen

```
dotnet publish GlasDesign/GlasDesign.csproj -c Release -o out
```

Benötigt das .NET 8 SDK unter Windows. Bei jedem Push baut GitHub Actions die `.exe` automatisch.
