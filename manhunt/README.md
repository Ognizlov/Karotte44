# Manhunt

Verstecken & Jagen in der echten Welt – im Browser auf dem Handy.
Live: https://manhunt.est-pt-2.workers.dev

## Ablauf
1. Alle öffnen die Seite und erlauben den Standort. Einer erstellt eine Lobby (4-stelliger Code), die anderen treten bei.
2. Der Host legt fest:
   - **Zone**: Kreis oder Viereck, Startzone (um den eigenen Standort oder auf der Karte getippt) und Endzone.
   - **Jagdzeit**, **Vorsprung**, **Schrumpf-Stufen**
   - **Ortung**: alle X Sekunden sehen die Sucher für Y Sekunden die Positionen, die Z Sekunden alt sind (Standard: alle 90 s, 5 s lang, 60 s alt).
   - Wer Sucher ist (antippen oder zufällig).
3. Im Spiel schrumpft die Zone stufenweise Richtung Endzone. Die nächste Zone ist gestrichelt zu sehen.
   Wer draußen ist, wird gewarnt und ist (optional) für die Sucher **live** sichtbar.
4. Gefangen wird per Knopf (der Sucher markiert den Versteckten oder der Versteckte meldet sich selbst).
   Sind alle gefangen, gewinnen die Sucher. Läuft die Zeit ab, gewinnen die Versteckten.

## Endzone in Gebäuden verhindern
- Die Endzone bleibt bis zum Schluss eine echte Fläche (mind. 15 m, Standard ca. 30–80 m) und schrumpft nie auf einen Punkt.
- **„Endzone zufällig (freie Fläche)“** lädt Gebäude, Gewässer, Gleise und Landebahnen der Startzone aus OpenStreetMap (Overpass-API)
  und wählt eine Stelle, deren Mitte frei ist und die höchstens ca. 15 % bebaut ist.
- Wird die Endzone von Hand gesetzt, zeigt die Lobby an, wie viel Prozent bebaut sind, und warnt ab 30 %.
- Die Zonen werden linear interpoliert, deshalb liegt jede spätere Zone immer komplett in der vorherigen.
- Nur der Host sieht die Endzone, für alle anderen ist sie geheim.

## Technik
- Cloudflare Worker + Durable Object (eine Instanz pro Lobby, WebSockets, Alarme für Ortung/Spielende)
- Karte: Leaflet + OpenStreetMap
- `public/zone.js` wird von Server und Client gemeinsam genutzt.
- Statische Dateien werden von `build.mjs` ins Worker-Bundle gepackt (`src/assets.gen.js`).

```
npm install
npm run dev      # lokal auf http://localhost:8787
npm run deploy   # auf Cloudflare
```

Hinweis: Den Bildschirm anlassen (die App fordert einen Wake-Lock an), weil Browser das GPS bei gesperrtem Handy pausieren.
