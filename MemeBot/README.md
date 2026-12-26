# MemeBot

Beobachtet jeden neuen Coin auf Pump.fun (Solana), kauft bei frühem Schwung und verkauft
automatisch. **Standard ist Spielgeld**: echte Kurse, aber kein echtes Geld.

## Starten (Windows)

1. [Python](https://www.python.org) 3.11 oder neuer installieren.
2. `start.bat` doppelklicken. Beenden mit `Strg+C`, danach kommt ein Bericht.

Mac/Linux: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m memebot run`

| Befehl (`.venv\Scripts\python -m memebot …`) | Wirkung |
|---|---|
| `run` | Spielgeld-Modus |
| `run --minuten 60` | nach 60 Minuten beenden |
| `report` | Ergebnis bisher (`--live` für Echtgeld) |
| `run --live` | **echtes Geld**, muss durch Eintippen bestätigt werden |
| `sell-all --live` | sofort alles verkaufen |

## Was der Bot macht

**Aussortieren:** Ersteller hält über 6 %, Serien-Ersteller, kopierte Kürzel, „Mayhem-Mode"
(Kurs bewegt sich dort ohne echtes Geld), Coins, die nicht in SOL gehandelt werden.

**Kaufen:** 6 bis 240 Sekunden nach dem Start, wenn 2 bis 20 SOL im Coin sind, in 15 Sekunden mindestens
1 SOL dazukam, mindestens 15 Trades gelaufen sind und der Ersteller nicht verkauft hat.

**Verkaufen:** Ersteller verkauft, −20 %, die Hälfte bei +50 %, 15 % unter dem Hoch (ab +25 %), 90 Sekunden
Stillstand, spätestens nach 10 Minuten.

**Bremsen:** 0,05 SOL pro Coin, höchstens 3 gleichzeitig, Kaufstopp bei 0,2 SOL Tagesverlust (UTC-Tag).
Alles steht in `config.toml`.

## Grenzen

- **Vor dem Ersteller kaufen geht nicht.** Erstellen und erster Kauf des Erstellers stecken meist in derselben
  Transaktion. Vorher gibt es den Coin nicht.
- **Gewinn ist nicht garantiert, Verlust ist wahrscheinlich.** Die allermeisten dieser Coins werden wertlos,
  und professionelle Bots sind schneller. Ein Kauf mit Verkauf kostet schon ohne Kursbewegung etwa 5 bis 6 %.
- Ein Coin kann schneller abstürzen, als der Bot verkauft. `stop_loss` ist deshalb kein garantierter Preis.
- Spielgeld ist eher zu optimistisch: Überlastung des Netzes und die Wirkung des eigenen Kaufs fehlen.
- Der Echtgeld-Modus wurde mit echten Transaktionen simuliert, aber noch nie mit echtem Geld ausgeführt.
- Nach dem Umzug eines Coins an die Börse lehnt der Bot unbekannte Programme ab. Dann in der Wallet verkaufen.

## Echtgeld

Erst nach mindestens 100 Spielgeld-Trades **mit Gewinn** überlegen.

1. In Phantom eine **neue, leere Wallet** anlegen, nie die Haupt-Wallet. Nur so viel SOL darauf, wie weg sein darf.
2. Ihren Private Key in die Datei `wallet.key` in diesem Ordner schreiben. Die Datei nie weitergeben;
   sie ist von Git ausgeschlossen.
3. In `config.toml` einen eigenen `rpc_url` eintragen. Dann prüft der Bot auch die größten Halter.
4. Mit `run --live` starten.

Die Transaktionen baut [PumpPortal](https://pumpportal.fun/fees) (0,5 % Gebühr). Der Schlüssel verlässt den PC nicht.
Der Bot simuliert jede Handels-Transaktion vor dem Signieren und lehnt sie ab, wenn sie mehr kostet als erwartet oder
fremde Programme aufruft. Gewinne können steuerpflichtig sein; alle Trades stehen in `trades.db`.

## Tests

`pip install pytest && python -m pytest`
