import sqlite3
import time
from datetime import datetime, timezone

from .strategy import Position

SCHEMA = """CREATE TABLE IF NOT EXISTS trades(
 id INTEGER PRIMARY KEY, mode TEXT, status TEXT, mint TEXT, symbol TEXT, curve_key TEXT, creator TEXT,
 opened REAL, closed REAL, tokens INTEGER, tokens_start INTEGER, cost INTEGER, received INTEGER DEFAULT 0,
 dev_start INTEGER, partial_done INTEGER DEFAULT 0, peak REAL DEFAULT 1, peak_t REAL DEFAULT 0,
 reason TEXT, buy_sig TEXT)"""


def day_start(now=None):
    d = datetime.fromtimestamp(now or time.time(), timezone.utc)
    return d.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()


class Store:
    """status: pending (Kauf gesendet, unbestaetigt), open, closed, failed (nur Gebuehren verloren)."""

    def __init__(self, path, mode):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute(SCHEMA)
        self.mode = mode

    def begin(self, coin, stake, now):
        cur = self.db.execute(
            "INSERT INTO trades(mode,status,mint,symbol,curve_key,creator,opened,tokens,tokens_start,cost,dev_start)"
            " VALUES(?,'pending',?,?,?,?,?,0,0,?,?)",
            (self.mode, coin.mint, coin.symbol, coin.curve_key, coin.creator, now, stake, coin.dev_start))
        self.db.commit()
        return cur.lastrowid

    def set_sig(self, id, sig):
        self.db.execute("UPDATE trades SET buy_sig=? WHERE id=?", (sig, id))
        self.db.commit()

    def opened(self, id, tokens, cost):
        self.db.execute("UPDATE trades SET status='open',tokens=?,tokens_start=?,cost=? WHERE id=?",
                        (tokens, tokens, cost, id))
        self.db.commit()

    def failed(self, id, fee, reason):
        self.db.execute("UPDATE trades SET status='failed',closed=?,cost=?,reason=? WHERE id=?",
                        (time.time(), fee, reason, id))
        self.db.commit()

    def save(self, p, reason=None, closed=None):
        self.db.execute(
            "UPDATE trades SET status=?,tokens=?,cost=?,received=?,partial_done=?,peak=?,peak_t=?,reason=?,closed=?"
            " WHERE id=?", ("closed" if closed else "open", p.tokens, p.cost, p.received, p.partial_done, p.peak,
                            p.peak_t, reason, closed, p.id))
        self.db.commit()

    def rows(self, *status):
        q = f"SELECT * FROM trades WHERE mode=? AND status IN ({','.join('?' * len(status))}) ORDER BY id"
        return self.db.execute(q, (self.mode, *status)).fetchall()

    def positions(self):
        return [Position(mint=r["mint"], symbol=r["symbol"], curve_key=r["curve_key"], creator=r["creator"],
                         opened=r["opened"], tokens=r["tokens"], tokens_start=r["tokens_start"], cost=r["cost"],
                         received=r["received"], dev_start=r["dev_start"], partial_done=bool(r["partial_done"]),
                         peak=r["peak"], peak_t=r["peak_t"], id=r["id"]) for r in self.rows("open")]

    def pnl(self, since=0.0):
        return self.db.execute(
            "SELECT COALESCE(SUM(received-cost),0) FROM trades WHERE mode=? AND status IN('closed','failed')"
            " AND closed>=?", (self.mode, since)).fetchone()[0]

    def at_risk(self):
        """Geld in offenen und unbestaetigten Kaeufen, abzueglich schon erhaltener Teilverkaeufe."""
        return self.db.execute(
            "SELECT COALESCE(SUM(MAX(cost-received,0)),0) FROM trades WHERE mode=? AND status IN('open','pending')",
            (self.mode,)).fetchone()[0]

    def cash_in_positions(self):
        return self.db.execute(
            "SELECT COALESCE(SUM(cost-received),0) FROM trades WHERE mode=? AND status IN('open','pending')",
            (self.mode,)).fetchone()[0]

    def buys_since(self, since):
        return self.db.execute("SELECT COUNT(*) FROM trades WHERE mode=? AND opened>=?",
                               (self.mode, since)).fetchone()[0]
