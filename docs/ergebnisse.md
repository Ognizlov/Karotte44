# Ergebnisse der Paper-Trading-Läufe

Alle Zahlen sind Simulation (Spielgeld, 0,16 SOL fester Einsatz pro Trade, 1 % Fee je Richtung, Priority-Fee, 1,5 s Verzögerung).
„Trade-Ergebnis“ = netto in % des Einsatzes.

## Strategie „neue Tokens“ (V1/V2, Einstieg nach 30 s)
- Gewinnquote 7–14 %, Ø −5 bis −8 % pro Trade. Ursache: Einstieg auf dem Höhepunkt der Sniper-Pumps (Absturz im Mittel 20 s nach dem Kauf).
- Früherer Einstieg (5–20 s) getestet: ebenfalls kein profitables Setting gefunden.

## Strategie „ältere Tokens“ (Graduation)

### V3 – 385 Trades (Lauf des Nutzers, bis 28.11.2026)
| Ergebnis | Trades | Summe %-Punkte |
|---|---|---|
| ≤ −40 % | 40 | −3243,6 |
| −40 bis −10 % | 114 | −1847,3 |
| −10 bis 0 % | 57 | −264,8 |
| 0 bis +10 % | 50 | +246,3 |
| > +10 % | 124 | +3369,1 |

Ø −4,5 % pro Trade. 36 der 40 großen Verluste: Tokens mit **unbekannter Vorgeschichte** (Bot hatte die Erstellung nicht gesehen).
Wo Wallets bekannt: größte Wallet bei großen Verlierern Ø 24,0 % der Supply, sonst 8,8–11,1 %.
Bei 3 Rugs verkaufte eine einzelne Wallet 63–70 % der Supply auf einmal.

### V4 (Mindestalter 5 min) – 177 Trades (Lauf des Nutzers, 28.11.2026)
Aus den kumulierten Zahlen (V3+V4 = 562 Trades) herausgerechnet:
- Ø **−1,6 %** pro Trade (V3: −4,5 %), Anteil Rugs ≤ −40 % **4,5 %** (V3: 10,4 %).
- Kumuliert V3+V4, Merkmale beim Kauf (große Verlierer ≤ −40 % vs. andere Verlierer / Gewinner):
  - größte Wallet: 23,9 % vs 8,6 / 10,0 %
  - Top-10-Wallets: 47,4 % vs 36,1 / 37,4 %
  - Frühkäufer (erste 3 s) halten noch: 32,7 % vs 8,8 / 12,5 %
  - Entwickler hält noch: 11,1 % vs 2,5 / 4,2 %
  - Kursanstieg letzte 30 s: 65 % vs 98 / 95 %
- Stop-Loss-Exits (−10 % eingestellt) realisieren wegen Verzögerung/Gaps im Schnitt −22,9 % (inkl. Rugs).

### V5 (28.–29.11.2026) – 222 Trades in 1748 min (Lauf des Nutzers)
Nur Tokens mit bekannter Wallet-Historie, Whale-Filter (größte Wallet ≤ 15 %), Mindestalter aus.
- Ergebnis: **−81,38 %** des Startkapitals, Gewinnquote 44 % → bei festem Einsatz 0,16 SOL ≈ **−4,6 % pro Trade** (schlechter als V4).
- Verlauf laut Nutzer: nach jedem Start zuerst ca. −20 %, dann Erholung auf ±0, danach stetig fallend.
- Vermutung (noch nicht mit Daten bestätigt): Ohne Mindestalter und mit „nur bekannte Vorgeschichte“ handelt V5 direkt nach dem
  Start nur sehr junge Tokens (in V3: 30 s – 2 min → Ø −8,4 %).

### Gesamtauswertung (Export des Nutzers, 29.11.2026, 27.11. 18:56 – 29.11. 17:29)
Strategie „ältere Tokens“ (V3–V5): **796 Trades, Ø −3,9 %** pro Trade.
| Ergebnis | Trades | Summe %-Punkte |
|---|---|---|
| ≤ −40 % | 73 | −5934,1 |
| −40 bis −10 % | 241 | −3866,6 |
| −10 bis 0 % | 147 | −725,4 |
| 0 bis +10 % | 109 | +502,4 |
| > +10 % | 226 | +6952,9 |

- Nach Token-Alter: < 30 s −1,8 % · 30 s–2 min −4,7 % · 2–10 min −5,1 % · > 10 min −1,8 % · unbekannt −5,2 %.
- Nach Zeit seit Bot-Start: 0–30 min **−7,2 %** · 30 min–2 h −3,7 % · 2–6 h −1,6 % · > 6 h −6,0 % (> 6 h = überwiegend V5).
- Bekannte vs. unbekannte Wallet-Historie: −3,9 % vs −3,8 % → **kein Unterschied** (V5-Annahme widerlegt).
- Große Verlierer vs. Rest beim Kauf: größte Wallet 12,8 vs 7,6–8,2 %, Frühkäufer 40,9 vs 24–28 %, Dev 7,4 vs 2,9–4,1 %.
- V5 (letzte 24 h): 167 Trades, Ø −5,8 %.
- **Optimizer (2.500 Tokens, 20 h, ~600.000 Kombinationen):** bestes Ergebnis auf allen Daten ≈ **+0,1 %** pro Trade
  (Überanpassung), im Test-Zeitraum in allen ~60 Läufen negativ. V6-Startwerte nachgespielt: 29 Trades in 20 h, Ø −5,4 %.

**Fazit:** Mit kostenlosen Daten, 1,5 s Verzögerung und ~2,6 % Kosten pro Runde findet sich keine Regel mit Gewinn.
Offene Frage: Würde geringere Verzögerung helfen? → `npm.cmd run optimize -- --delay 300` (Was-wäre-wenn).

### V6 (ab 29.11.2026)
Mindestalter 10 min **und** bekannte Vorgeschichte **und** Whale-Filter, 30 min Aufwärmphase nach jedem Start (nur beobachten),
Optimizer übernimmt nur noch bei ≥ 30 Test-Trades und t ≥ 1,5. Ergebnisse folgen.

## Andere Ansätze: Chart-Analyse bei Bitcoin (Backtest 30.11.2026)
Echte BTC-USDT-Kerzen von OKX, Long + Short, Signal auf Schlusskurs, Ausführung zum nächsten Eröffnungskurs,
Kosten 0,06 % (Futures) bzw. 0,10 % (Spot) pro Seite. Parameter auf den ersten 70 % gewählt, auf den letzten 30 % geprüft.
Getestet: Trendfolge (EMA-Kreuz, 12 Einstellungen), RSI (6), Bollinger-Bänder (3), Ausbruch/Donchian (3).

| Kerzen | Zeitraum | im Test profitable Einstellungen (Futures-Kosten) |
|---|---|---|
| 1 min | 60 Tage | 0 von 24 |
| 5 min | 180 Tage | 0 von 24 |
| 15 min | 1 Jahr | 0 von 24 |
| 1 h | 2 Jahre | 9 von 24 (Trendfolge im Test +16 %, aber im Trainingszeitraum −22 % → kein verlässlicher Vorteil) |

Je schneller gehandelt wird, desto schlechter: Die Gebühren pro Trade fressen die kleinen Kursbewegungen auf.

## Funding-Rate (BTC-USDT-Perpetual, OKX, 26.08.–29.11.2026)
Delta-neutral (BTC kaufen + gleich viel Perpetual short): Summe der Funding-Zahlungen +1,38 % in 95 Tagen
→ ≈ 5,3 % pro Jahr vor Gebühren, 14 % der Zahlungen negativ. Langsam, keine schnellen Gewinne, Börsen- und Liquidationsrisiko.

## Uhrzeit-Muster (30.11.2026)
2 Jahre Stundenkerzen (OKX) von 19 Coins (BTC, ETH, SOL, XRP, DOGE, ADA, AVAX, LINK, LTC, DOT, TRX, BNB, SUI, PEPE, SHIB, NEAR, APT, ARB, OP).
Kauf zur vollen Stunde h (UTC), Verkauf nach 1–4 h; beste Uhrzeit je Coin auf den ersten 70 % gewählt, auf den letzten 30 % geprüft.
- 1.824 Kombinationen. Nach Futures-Kosten (0,12 % pro Runde) im Trainingszeitraum positiv: 9 (0,5 %), im Test: 64 (3,5 %), **in beiden: 0**.
- Beste Uhrzeit je Coin im Test: **bei allen 19 Coins negativ** (Ø −0,08 % bis −0,32 % pro Tag).
- Alle Coins zusammen: die stärkste Stunde im Training (22:00 UTC, Ø +0,05 % vor Kosten) war im Test negativ (−0,06 %).
  Uhrzeit-Effekte liegen bei 0,02–0,05 % pro Stunde – weit unter den Kosten von 0,12–0,20 % pro Runde.

## Reicht eine Trefferquote von 60 %? (30.11.2026)
Nötige Trefferquote, um bei Bitcoin nach 0,12 % Kosten pro Runde nicht zu verlieren (p = 0,5 + Kosten / (2 × Ø Bewegung)):
5 min: unmöglich (> 100 %) · 15 min: 92 % · 1 h: 70 % · 4 h: 60 % · 1 Tag: 54 %.
Tatsächlich erreicht von einfachen Richtungsregeln (Fortsetzung/Umkehr der letzten 1–24 h, 19 Coins, 190 Varianten, nächste Stunde, Testzeitraum):
beste 52,8 %, Median 49,5 %, keine Variante ≥ 55 %.

## Langsamer Trend-Bot auf Tageskursen (01.12.2026)
Spot, kein Hebel: Coin halten, solange der Tagesschluss über dem N-Tage-Durchschnitt liegt, sonst USDT.
Signal am Schlusskurs, Handel zum nächsten Eröffnungskurs, 0,15 % Kosten pro Seite. OKX-Tageskurse 11.01.2018 – 01.12.2026.
- **Alle getesteten Einstellungen (20/50/100/150/200 Tage) schlugen Kaufen & Halten** über den Gesamtzeitraum, mit kleineren Abstürzen.
- Mischung (je 1/3 auf 50/100/150 Tage):

| | Gesamt seit 2018 | Neuere 30 % (ab 04/2024, fallender Markt) |
|---|---|---|
| BTC Mischung | ×21,2 (41 %/Jahr), größter Absturz −45 %, schlechtestes Jahr 2022 −29 % | ×1,10 (+4 %/Jahr), Absturz −28 % |
| BTC Kaufen & Halten | ×4,57, größter Absturz −77 % | ×0,86, Absturz −53 % |
| ETH Mischung | ×17,5 (38 %/Jahr), größter Absturz −63 %, schlechtestes Jahr 2022 −32 % | ×1,23 (+8 %/Jahr), Absturz −29 % |
| ETH Kaufen & Halten | ×1,42, größter Absturz −94 % | ×0,47, Absturz −68 % |

Die hohen Gesamtwerte stammen vor allem aus den großen Trends 2018–2021. In Seitwärtsphasen verliert die Strategie durch Fehlsignale.
Vergangene Ergebnisse garantieren nichts.
