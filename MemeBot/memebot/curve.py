"""Preisformel (Bonding Curve) von Pump.fun. SOL in Lamports, Coins in Basiseinheiten."""
import struct
from dataclasses import dataclass, replace

LAMPORTS = 1_000_000_000
TOTAL_SUPPLY = 1_000_000_000 * 10**6
INITIAL_REAL_TOKENS = 793_100_000 * 10**6
DISCRIMINATOR = bytes.fromhex("17b7f83760d8ac60")

CURVE_FEE = 0.0125       # Pump.fun
PORTAL_FEE = 0.005       # PumpPortal, lokale Transaktion
NETWORK_FEE = 5_000      # Lamports pro Signatur
ACCOUNT_RENT = 2_074_080  # Pfand fuer das Token-Konto; kommt beim Schliessen zurueck


@dataclass(frozen=True)
class Curve:
    vt: int                # virtuelle Coins
    vs: int                # virtuelle SOL
    rt: int                # echte Coins, noch zu verkaufen
    rs: int                # echte SOL
    complete: bool = False
    mayhem: bool = False
    sol_quoted: bool = True

    @property
    def price(self):
        return self.vs / self.vt if self.vt else 0.0

    @property
    def progress(self):
        return 100 * (1 - self.rt / INITIAL_REAL_TOKENS)

    def with_own(self, tokens):
        """Kurve, als haetten wir `tokens` wirklich gekauft (Spielgeld steht nicht auf der Blockchain)."""
        if not 0 < tokens < self.vt:
            return self
        added = self.vs * tokens // (self.vt - tokens)
        return replace(self, vt=self.vt - tokens, vs=self.vs + added, rt=max(self.rt - tokens, 0), rs=self.rs + added)

    def buy(self, lamports):
        """Coins fuer `lamports` Einsatz (Gebuehren gehen davon ab)."""
        net = int(lamports * (1 - PORTAL_FEE) / (1 + CURVE_FEE))
        return min(self.vt * net // (self.vs + net), self.rt)

    def sell(self, tokens):
        """Lamports nach Gebuehren. Mehr als real eingezahlt wurde, zahlt die Kurve nicht aus."""
        if tokens <= 0 or not self.vt:
            return 0
        gross = min(self.vs * tokens // (self.vt + tokens), self.rs)
        return int(gross * (1 - CURVE_FEE - PORTAL_FEE))


def decode(data: bytes):
    if len(data) < 49 or data[:8] != DISCRIMINATOR:
        return None
    vt, vs, rt, rs, _supply, complete = struct.unpack_from("<5Q?", data, 8)
    mayhem = len(data) > 81 and data[81] != 0
    sol_quoted = len(data) < 115 or not any(data[83:115])
    return Curve(vt, vs, rt, rs, complete, mayhem, sol_quoted)
