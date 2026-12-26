"""Kauf- und Verkaufsregeln. Reine Funktionen ohne Netzwerk, damit sie testbar sind."""
from collections import deque
from dataclasses import dataclass, field

from .curve import LAMPORTS, TOTAL_SUPPLY, Curve


@dataclass
class Snap:
    t: float
    curve: Curve
    dev: int                       # Bestand des Erstellers


@dataclass
class Coin:
    mint: str
    symbol: str
    creator: str
    curve_key: str
    created: float
    dev_start: int = 0
    snaps: deque = field(default_factory=lambda: deque(maxlen=400))
    checking: bool = False
    retry_at: float = 0.0

    def add(self, snap):
        self.dev_start = max(self.dev_start, snap.dev)
        self.snaps.append(snap)


@dataclass
class Position:
    mint: str
    symbol: str
    curve_key: str
    creator: str
    opened: float
    tokens: int
    tokens_start: int
    cost: int                      # Lamports inkl. aller Gebuehren
    received: int = 0
    dev_start: int = 0
    partial_done: bool = False
    peak: float = 1.0              # hoechster Wert / Einstand
    peak_t: float = 0.0
    id: int = 0
    busy: bool = False
    failures: int = 0
    retry_at: float = 0.0

    @property
    def open_cost(self):
        return self.cost * self.tokens // self.tokens_start if self.tokens_start else 0


def dev_sold(start, now):
    return start > 0 and now < start * 0.9


def accept_new(event, creators, symbols, cfg):
    """Sofort-Filter fuer einen neuen Coin. Gibt None oder den Ablehnungsgrund zurueck."""
    f = cfg.filter
    if event.get("pool") != "pump":
        return "andere Plattform"
    if event.get("is_mayhem_mode"):
        return "Mayhem-Modus"
    if creators[event["traderPublicKey"]] > f.max_coins_pro_ersteller:
        return "Serien-Ersteller"
    if symbols[str(event.get("symbol", "")).strip().upper()] > f.max_gleiche_symbole:
        return "kopiertes Kuerzel"
    if (event.get("initialBuy") or 0) * 1e6 / TOTAL_SUPPLY * 100 > f.max_dev_anteil:
        return "Ersteller haelt zu viel"
    return None


def drop_reason(coin, now, cfg):
    """Grund, einen beobachteten Coin endgueltig zu verwerfen."""
    if now - coin.created > cfg.einstieg.max_alter_sekunden:
        return "kein Schwung"
    if not coin.snaps:
        return None
    s = coin.snaps[-1]
    if s.curve.mayhem or not s.curve.sol_quoted:
        return "Sonderform"
    if s.curve.complete or s.curve.rs > cfg.einstieg.max_sol_im_coin * LAMPORTS:
        return "schon zu gross"
    if dev_sold(coin.dev_start, s.dev):
        return "Ersteller hat verkauft"
    if s.dev / TOTAL_SUPPLY * 100 > cfg.filter.max_dev_anteil:
        return "Ersteller haelt zu viel"
    return None


def wants_entry(coin, now, cfg):
    e = cfg.einstieg
    if not coin.snaps or now - coin.created < e.min_alter_sekunden:
        return False
    s = coin.snaps[-1]
    if now - s.t > 3 * cfg.verbindung.poll_sekunden:
        return False               # veralteter Kurs
    if not e.min_sol_im_coin * LAMPORTS <= s.curve.rs <= e.max_sol_im_coin * LAMPORTS:
        return False
    old = next(x for x in coin.snaps if x.t >= s.t - e.zufluss_fenster_sekunden)
    if s.curve.rs - old.curve.rs < e.min_zufluss_sol * LAMPORTS:
        return False
    high = max(x.curve.price for x in coin.snaps)
    return s.curve.price >= high * (1 - e.max_abstand_vom_hoch / 100)


def decide_exit(pos, snap, now, cfg):
    """None oder (Anteil 0..1, Grund). Aktualisiert das Hoch der Position."""
    a = cfg.ausstieg
    mult = snap.curve.sell(pos.tokens) / pos.open_cost if pos.open_cost else 0.0
    if mult > pos.peak:
        pos.peak, pos.peak_t = mult, now
    if dev_sold(pos.dev_start, snap.dev):
        return 1.0, "Ersteller verkauft"
    if snap.curve.complete or snap.curve.progress >= a.max_fortschritt:
        return 1.0, "vor Boersen-Umzug"
    if mult <= 1 - a.stop_loss / 100:
        return 1.0, "Stop-Loss"
    if pos.peak >= 1 + a.trailing_ab / 100 and mult <= pos.peak * (1 - a.trailing_abstand / 100):
        return 1.0, "Gewinn gesichert"
    if now - pos.opened > a.max_halten_sekunden:
        return 1.0, "Zeit abgelaufen"
    if now - max(pos.peak_t, pos.opened) > a.stillstand_sekunden and mult < 1.1:
        return 1.0, "Stillstand"
    if not pos.partial_done and mult >= 1 + a.teilverkauf_ab / 100:
        return a.teilverkauf_menge / 100, "Teilgewinn"
    return None
