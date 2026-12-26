import asyncio
import logging
import time
from collections import Counter

from . import strategy
from .broker import Fill
from .chain import RpcError
from .config import PUBLIC_RPC
from .curve import LAMPORTS
from .feed import new_coins
from .store import day_start

log = logging.getLogger("memebot")


def sol(lamports):
    return f"{lamports / LAMPORTS:+.4f} SOL"


class Bot:
    def __init__(self, cfg, chain, broker, store):
        self.cfg, self.chain, self.broker, self.store = cfg, chain, broker, store
        self.watch = {}
        self.positions = {p.mint: p for p in store.positions()}
        self.curves = {}
        self.creators, self.symbols, self.stats = Counter(), Counter(), Counter()
        self.seen = set()
        self.tasks = set()
        self.stopping = False
        self.last_state = time.time()
        self.stake = int(cfg.risiko.einsatz_sol * LAMPORTS)

    # --- neue Coins ---
    def on_new(self, ev):
        if ev["mint"] in self.seen:
            return
        self.seen.add(ev["mint"])
        self.stats["neu"] += 1
        self.creators[ev["traderPublicKey"]] += 1
        self.symbols[str(ev.get("symbol", "")).strip().upper()] += 1
        why = strategy.accept_new(ev, self.creators, self.symbols, self.cfg)
        if not why and len(self.watch) >= self.cfg.filter.max_beobachtet:
            why = "Beobachtungsliste voll"
        if why:
            self.stats[why] += 1
            return
        name = "".join(ch for ch in str(ev.get("symbol", "?")) if ch.isprintable())[:12]
        self.watch[ev["mint"]] = strategy.Coin(
            ev["mint"], name, ev["traderPublicKey"], ev["bondingCurveKey"], time.time(),
            int((ev.get("initialBuy") or 0) * 1e6))

    # --- Risiko ---
    def risk_block(self):
        r = self.cfg.risiko
        if self.stopping:
            return "Bot wird beendet"
        if len(self.store.rows("open", "pending")) >= r.max_offene_coins:
            return "genug offene Coins"
        today = day_start()
        worst = self.store.pnl(today) - self.store.at_risk() - self.stake
        if worst < -r.max_tagesverlust_sol * LAMPORTS:
            return "Tagesverlust-Grenze"
        if self.store.buys_since(today) >= r.max_kaeufe_pro_tag:
            return "maximale Kaeufe pro Tag"
        return None

    # --- Kauf ---
    async def try_buy(self, coin):
        try:
            if await self.chain.trade_count(coin.curve_key) < self.cfg.einstieg.min_trades:
                coin.retry_at = time.time() + 6
                return
            if self.cfg.verbindung.rpc_url != PUBLIC_RPC:
                top = await self.chain.top10_percent(coin.mint, coin.curve_key)
                if top > self.cfg.filter.max_top10_anteil:
                    self.stats["Grosshalter besitzen zu viel"] += 1
                    self.watch.pop(coin.mint, None)
                    return
            if self.stake + LAMPORTS // 100 > await self.broker.balance():
                self.stats["Guthaben reicht nicht"] += 1
                coin.retry_at = time.time() + 30
                return
        except RpcError as e:
            log.warning("%s: Pruefung nicht moeglich, kein Kauf (%s)", coin.symbol, e)
            coin.retry_at = time.time() + 5
            return
        finally:
            coin.checking = False
        if coin.mint not in self.watch or self.risk_block():
            return
        # Ab hier ohne await bis zum Eintrag in die Datenbank: so kann die Grenze nicht ueberlaufen.
        now = time.time()
        if strategy.drop_reason(coin, now, self.cfg) or not strategy.wants_entry(coin, now, self.cfg):
            return
        self.watch.pop(coin.mint)
        id = self.store.begin(coin, self.stake, now)
        log.info("KAUF-SIGNAL %s (%s), %.1f SOL im Coin", coin.symbol, coin.mint, coin.snaps[-1].curve.rs / LAMPORTS)
        try:
            fill = await self.broker.buy(coin, self.stake, id)
        except RpcError as e:
            log.warning("%s: Kauf unklar, wird nachgeprueft (%s)", coin.symbol, e)
            return
        self.finish_buy(id, coin.symbol, fill)

    def finish_buy(self, id, symbol, fill):
        if not fill.ok:
            self.store.failed(id, fill.lamports, fill.error)
            log.info("Kein Kauf %s: %s", symbol, fill.error)
            return
        self.store.opened(id, fill.tokens, fill.lamports)
        pos = next(p for p in self.store.positions() if p.id == id)
        self.positions[pos.mint] = pos
        log.info("GEKAUFT %s fuer %.4f SOL", symbol, fill.lamports / LAMPORTS)

    async def resolve_pending(self, max_age=0):
        """Kaeufe klaeren, deren Ergebnis unbekannt ist (Absturz oder Serverfehler)."""
        for r in self.store.rows("pending"):
            if time.time() - r["opened"] < max_age:
                continue
            if not self.broker.live or not r["buy_sig"]:
                self.store.failed(r["id"], 0, "abgebrochen")
                continue
            try:
                self.finish_buy(r["id"], r["symbol"],
                                await self.broker.resolve_buy(r["mint"], r["buy_sig"], self.stake))
            except RpcError as e:
                log.warning("%s: Kauf weiter unklar (%s)", r["symbol"], e)

    # --- Verkauf ---
    async def sell(self, pos, fraction, reason):
        pos.busy = True
        try:
            tokens = pos.tokens if fraction >= 1 else int(pos.tokens * fraction)
            curve = self.curves.get(pos.mint)
            fee = self.broker.tx_fee
            if fraction >= 1 and curve and not curve.complete and curve.sell(tokens) <= fee:
                fill, reason = Fill(True, tokens, 0), reason + " (wertlos, Gebuehr gespart)"
            else:
                fill = await self.broker.sell(pos, tokens, curve)
            pos.received += fill.lamports
            if not fill.ok:
                pos.failures += 1
                pos.retry_at = time.time() + min(2 ** pos.failures, 60)
                self.store.save(pos)
                log.warning("Verkauf %s fehlgeschlagen (%d. Versuch): %s", pos.symbol, pos.failures, fill.error)
                return
            pos.failures = 0
            pos.tokens = max(pos.tokens - fill.tokens, 0)
            if pos.tokens:
                pos.partial_done = True
                self.store.save(pos)
                log.info("TEILVERKAUF %s: %s erhalten (%s)", pos.symbol, sol(fill.lamports), reason)
                return
            self.store.save(pos, reason, time.time())
            self.positions.pop(pos.mint, None)
            pnl = pos.received - pos.cost
            log.info("VERKAUFT %s: Ergebnis %s (%+.0f %%), Grund: %s", pos.symbol, sol(pnl), 100 * pnl / pos.cost, reason)
        except RpcError as e:
            pos.failures += 1
            pos.retry_at = time.time() + min(2 ** pos.failures, 60)
            log.warning("Verkauf %s unklar: %s", pos.symbol, e)
        finally:
            pos.busy = False

    # --- Hauptschleife ---
    def spawn(self, coro):
        t = asyncio.create_task(coro)
        self.tasks.add(t)
        t.add_done_callback(self._done)
        return t

    def _done(self, t):
        self.tasks.discard(t)
        if not t.cancelled() and t.exception():
            log.error("Interner Fehler", exc_info=t.exception())

    async def tick(self):
        items = {x.mint: (x.mint, x.curve_key, x.creator) for x in
                 [*self.positions.values(), *self.watch.values()]}      # Positionen zuerst
        states = await self.chain.states(list(items.values())) if items else {}
        now = time.time()
        if states or not items:
            self.last_state = now
        elif now - self.last_state > 30:
            log.warning("Seit %.0f s keine Kurse vom Server", now - self.last_state)
        for mint, pos in list(self.positions.items()):
            if mint not in states:
                continue
            curve, dev = states[mint]
            curve = self.broker.view(curve, pos)
            self.curves[mint] = curve
            pos.dev_start = max(pos.dev_start, dev)
            if pos.busy or now < pos.retry_at:
                continue
            todo = strategy.decide_exit(pos, strategy.Snap(now, curve, dev), now, self.cfg)
            if todo:
                pos.busy = True
                self.spawn(self.sell(pos, *todo))
        for mint, coin in list(self.watch.items()):
            if mint in states:
                coin.add(strategy.Snap(now, *states[mint]))
            why = strategy.drop_reason(coin, now, self.cfg)
            if why:
                self.stats[why] += 1
                del self.watch[mint]
            elif not coin.checking and now >= coin.retry_at and strategy.wants_entry(coin, now, self.cfg):
                block = self.risk_block()
                if block:
                    self.stats["Signal, aber: " + block] += 1
                    coin.retry_at = now + 5
                    continue
                coin.checking = True
                self.spawn(self.try_buy(coin))

    def status(self):
        rest = ", ".join(f"{k} {v}" for k, v in self.stats.most_common() if k != "neu")
        log.info("Status: %d neue Coins, %d beobachtet, %d offen, heute %s | aussortiert: %s", self.stats["neu"],
                 len(self.watch), len(self.positions), sol(self.store.pnl(day_start())), rest or "-")

    async def run(self, stop):
        await self.resolve_pending()
        feed = self.spawn(new_coins(self.on_new))
        last_status = last_pending = time.time()
        try:
            while not stop.is_set():
                began = time.monotonic()
                await self.tick()
                if time.time() - last_status > 60:
                    self.status()
                    last_status = time.time()
                if time.time() - last_pending > 60:
                    await self.resolve_pending(max_age=180)
                    last_pending = time.time()
                rest = self.cfg.verbindung.poll_sekunden - (time.monotonic() - began)
                try:
                    await asyncio.wait_for(stop.wait(), max(rest, 0.05))
                except asyncio.TimeoutError:
                    pass
        finally:
            self.stopping = True
            feed.cancel()
            await self.shutdown()

    async def shutdown(self):
        if self.tasks:
            log.info("Warte auf laufende Auftraege ...")
            await asyncio.wait(self.tasks, timeout=150)
        if self.cfg.risiko.verkaufen_beim_beenden:
            await self.sell_all("Bot beendet")
        elif self.positions:
            log.warning("%d Coins bleiben offen und werden nicht ueberwacht", len(self.positions))
        self.status()

    async def sell_all(self, reason):
        for _ in range(4):
            todo = [p for p in self.positions.values() if not p.busy]
            if not todo:
                return
            log.info("Verkaufe %d offene Coins ...", len(todo))
            states = await self.chain.states([(p.mint, p.curve_key, p.creator) for p in todo])
            self.curves.update({p.mint: self.broker.view(states[p.mint][0], p) for p in todo if p.mint in states})
            await asyncio.gather(*(self.sell(p, 1.0, reason) for p in todo))
            if self.positions:
                await asyncio.sleep(3)
        if self.positions:
            log.error("NICHT verkauft: %s. Bitte 'sell-all' erneut starten oder in der Wallet verkaufen.",
                      ", ".join(p.mint for p in self.positions.values()))

