import argparse
import asyncio
import logging
import os
import signal
import sys
from collections import defaultdict
from pathlib import Path

import aiohttp

from . import config
from .bot import Bot, sol
from .broker import LiveBroker, PaperBroker
from .chain import Chain
from .curve import LAMPORTS
from .store import Store

BASE = Path(__file__).resolve().parent.parent
log = logging.getLogger("memebot")


def load_key():
    from solders.keypair import Keypair
    text = os.environ.get("MEMEBOT_PRIVATE_KEY", "").strip()
    path = BASE / "wallet.key"
    if not text and path.exists():
        text = path.read_text().strip()
    if not text:
        sys.exit(f"Kein Wallet-Schluessel gefunden. Lege ihn in {path} ab (siehe README).")
    try:
        return Keypair.from_base58_string(text)
    except BaseException:      # solders meldet kaputte Schluessel teils als Rust-Panic
        sys.exit("Der Wallet-Schluessel ist ungueltig. Erwartet wird der Private Key aus Phantom.")


def confirm_live(cfg, owner):
    r = cfg.risiko
    print(f"\nECHTGELD-MODUS mit Wallet {owner}\n  Einsatz pro Coin: {r.einsatz_sol} SOL, hoechstens "
          f"{r.max_offene_coins} gleichzeitig\n  Kaufstopp bei {r.max_tagesverlust_sol} SOL Tagesverlust\n"
          "Meme-Coins koennen in Sekunden wertlos werden. Setze nur Geld ein, das du verlieren kannst.\n")
    if input("Zum Starten ECHTGELD eintippen: ").strip() != "ECHTGELD":
        sys.exit("Abgebrochen.")


async def session_main(cfg, args, key):
    store = Store(args.db, "live" if key else "paper")
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for s in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(s, stop.set)
        except NotImplementedError:          # Windows
            signal.signal(s, lambda *_: loop.call_soon_threadsafe(stop.set))
    async with aiohttp.ClientSession(trust_env=True) as session:
        chain = Chain(session, cfg.verbindung.rpc_url)
        broker = LiveBroker(chain, cfg, store, key) if key else PaperBroker(chain, cfg, store)
        bot = Bot(cfg, chain, broker, store)
        if args.command == "sell-all":
            await bot.resolve_pending()
            await bot.sell_all("von Hand verkauft")
            return
        log.info("Start im %s-Modus, Guthaben %.4f SOL. Beenden mit Strg+C.",
                 "ECHTGELD" if key else "Spielgeld", await broker.balance() / LAMPORTS)
        if getattr(args, "minuten", None):
            loop.call_later(args.minuten * 60, stop.set)
        await bot.run(stop)
    report(store)


def report(store):
    rows = store.rows("closed")
    failed = store.rows("failed")
    print(f"\n=== Bericht ({'Echtgeld' if store.mode == 'live' else 'Spielgeld'}) ===")
    if rows:
        res = [r["received"] - r["cost"] for r in rows]
        wins = [x for x in res if x > 0]
        print(f"Abgeschlossene Trades: {len(rows)}, davon mit Gewinn: {len(wins)} ({100 * len(wins) / len(rows):.0f} %)")
        print(f"Bester: {sol(max(res))}   Schlechtester: {sol(min(res))}")
        groups = defaultdict(list)
        for r, x in zip(rows, res):
            groups[r["reason"]].append(x)
        for k, v in sorted(groups.items(), key=lambda i: sum(i[1])):
            print(f"  {k:<45} {len(v):>3}x  {sol(sum(v))}")
    print(f"Nicht zustande gekommene Kaeufe: {len(failed)} (Gebuehren {sum(r['cost'] for r in failed) / LAMPORTS:.4f} SOL)")
    print(f"Noch offen: {len(store.rows('open', 'pending'))}")
    print(f"GESAMTERGEBNIS: {sol(store.pnl())}")
    if len(rows) < 100:
        print("Hinweis: Unter etwa 100 Trades sagt das Ergebnis kaum etwas aus.")


def main():
    p = argparse.ArgumentParser(prog="memebot", description="Handelt neue Pump.fun-Coins. Standard: Spielgeld.")
    p.add_argument("command", choices=["run", "report", "sell-all"])
    p.add_argument("--live", action="store_true", help="echtes Geld verwenden")
    p.add_argument("--minuten", type=float, help="nach so vielen Minuten beenden")
    p.add_argument("--config", default=config.DEFAULT_PATH)
    p.add_argument("--db", default=str(BASE / "trades.db"))
    args = p.parse_args()
    cfg = config.load(args.config)
    if args.command == "report":
        return report(Store(args.db, "live" if args.live else "paper"))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S", handlers=[
        logging.StreamHandler(), logging.FileHandler(BASE / "memebot.log", encoding="utf-8")])
    key = load_key() if args.live else None
    if key and args.command == "run":
        confirm_live(cfg, key.pubkey())
    asyncio.run(session_main(cfg, args, key))


if __name__ == "__main__":
    main()
