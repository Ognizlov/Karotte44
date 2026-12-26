import asyncio
import base64
import struct
import time
from collections import Counter

import pytest
from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import MessageV0
from solders.pubkey import Pubkey
from solders.signature import Signature
from solders.transaction import VersionedTransaction

from memebot import config, strategy
from memebot.bot import Bot
from memebot.broker import Fill, LiveBroker, PaperBroker
from memebot.chain import RpcError
from memebot.curve import DISCRIMINATOR, LAMPORTS, Curve, decode
from memebot.store import Store

MINT = "Aua7y3P6M9jzBoohc1DvUsYSVAX5RSHgz1yyB16Vpump"
WHO = "CHMZdCKnvAdjcXp5m1VX9KiwGYawZYURXTEVv8qtWZ7Z"
PORTAL = "FAdo9NCw1ssek6Z6yeWzWjhLVsr8uiCwcWNUnKgzTnHe"
K = 1_073_000_000 * 10**6 * 30 * LAMPORTS


@pytest.fixture
def cfg():
    c = config.load()
    c.ausfuehrung.simulierte_verzoegerung = 0
    return c


def curve(real_sol, **kw):
    vs = int((30 + real_sol) * LAMPORTS)
    vt = K // vs
    return Curve(vt, vs, vt - 279_900_000 * 10**6, int(real_sol * LAMPORTS), **kw)


def coin(now, *sols, dev=0, age=30):
    c = strategy.Coin(MINT, "T", WHO, WHO, now - age, dev)
    for i, s in enumerate(sols):
        c.add(strategy.Snap(now - 2 * (len(sols) - 1 - i), curve(s), dev))
    return c


def position(now, at=5.0, **kw):
    t = curve(at).buy(LAMPORTS // 20)
    return strategy.Position(MINT, "T", WHO, WHO, now, t, t, LAMPORTS // 20 + 505_000, **kw)


# --- Preisformel ---
def test_decode_flags():
    def data(mayhem, quote):
        return DISCRIMINATOR + struct.pack("<5Q?", 10, 20, 30, 40, 50, False) + bytes(32) + bytes([mayhem, 0]) + quote
    c = decode(data(0, bytes(32)))
    assert (c.vt, c.vs, c.rt, c.rs, c.mayhem, c.sol_quoted) == (10, 20, 30, 40, False, True)
    assert decode(data(1, bytes(32))).mayhem
    assert not decode(data(0, b"\1" * 32)).sol_quoted
    assert decode(b"") is None and decode(bytes(200)) is None


def test_roundtrip_costs_fees_and_payout_is_capped():
    c = curve(5)
    back = c.sell(c.buy(LAMPORTS // 20))
    assert 0.95 < back / (LAMPORTS // 20) < 0.98
    assert Curve(10**15, 100 * LAMPORTS, 1, 1000).sell(10**14) <= 1000


def test_own_paper_buy_stays_in_the_curve():
    before = curve(5)
    t = before.buy(LAMPORTS // 20)
    net = 0.05 * LAMPORTS * 0.995 / 1.0125
    own = before.with_own(t)
    assert abs(own.rs - before.rs - net) < 1000
    assert abs(own.vt * own.vs / K - 1) < 1e-6
    # Alle anderen steigen aus: es bleibt der Wert zum Startpreis, nicht null.
    assert 0.65 < curve(0).with_own(t).sell(t) / net < 0.75


# --- Filter und Einstieg ---
@pytest.mark.parametrize("change,ok", [
    ({}, True), ({"pool": "bonk"}, False), ({"is_mayhem_mode": True}, False), ({"initialBuy": 90_000_000}, False)])
def test_accept_new(cfg, change, ok):
    ev = {"pool": "pump", "traderPublicKey": WHO, "symbol": "a", "initialBuy": 1000, **change}
    assert (strategy.accept_new(ev, Counter({WHO: 1}), Counter({"A": 1}), cfg) is None) == ok


def test_accept_new_repeat(cfg):
    ev = {"pool": "pump", "traderPublicKey": WHO, "symbol": "a", "initialBuy": 0}
    assert strategy.accept_new(ev, Counter({WHO: 2}), Counter(), cfg) == "Serien-Ersteller"
    assert strategy.accept_new(ev, Counter(), Counter({"A": 2}), cfg) == "kopiertes Kuerzel"


def test_entry(cfg):
    now = time.time()
    assert strategy.wants_entry(coin(now, 1, 2, 3), now, cfg)
    assert not strategy.wants_entry(coin(now, 1, 2, 3, age=2), now, cfg)       # zu jung
    assert not strategy.wants_entry(coin(now, 3, 3.2), now, cfg)               # kein Zufluss
    assert not strategy.wants_entry(coin(now, 1, 12, 7), now, cfg)             # faellt
    assert not strategy.wants_entry(coin(now, 1, 2, 3), now + 20, cfg)         # veraltet
    assert strategy.drop_reason(coin(now, 1, 25), now, cfg) == "schon zu gross"


def test_drop_when_dev_sells(cfg):
    now = time.time()
    c = coin(now, 1, 3, dev=1000)
    c.add(strategy.Snap(now, curve(3), 0))
    assert strategy.drop_reason(c, now, cfg) == "Ersteller hat verkauft"


# --- Ausstieg ---
def exit_at(pos, sol, now, cfg, dev=0, **kw):
    return strategy.decide_exit(pos, strategy.Snap(now, curve(sol, **kw), dev), now, cfg)


def test_exits(cfg):
    now = time.time()
    assert exit_at(position(now), 5.5, now, cfg) is None
    assert exit_at(position(now), 0.5, now, cfg) == (1.0, "Stop-Loss")
    assert exit_at(position(now, dev_start=100), 6, now, cfg, dev=50) == (1.0, "Ersteller verkauft")
    assert exit_at(position(now), 5.2, now + 95, cfg) == (1.0, "Stillstand")
    assert exit_at(position(now), 5.5, now, cfg, complete=True) == (1.0, "vor Boersen-Umzug")
    assert exit_at(position(now), 80, now, cfg)[1] == "vor Boersen-Umzug"


def test_partial_then_trailing(cfg):
    now = time.time()
    p = position(now)
    assert exit_at(p, 16, now, cfg) == (0.5, "Teilgewinn")
    p.tokens //= 2
    p.partial_done = True
    assert exit_at(p, 16, now, cfg) is None
    assert exit_at(p, 11, now, cfg) == (1.0, "Gewinn gesichert")


# --- Bot mit Spielgeld ---
class FakeChain:
    def __init__(self):
        self.now, self.dev, self.trades = curve(3), 0, 50

    async def states(self, items):
        return {m: (self.now, self.dev) for m, _, _ in items} if self.now else {}

    async def trade_count(self, key):
        return self.trades


def make(cfg, tmp_path, broker=None):
    store = Store(tmp_path / "t.db", "paper")
    chain = FakeChain()
    return Bot(cfg, chain, broker or PaperBroker(chain, cfg, store), store), chain, store


async def settle(bot):
    while bot.tasks:
        await asyncio.gather(*bot.tasks)


def run(coro):
    return asyncio.run(coro)


def test_buy_profit_sell_and_restart(cfg, tmp_path):
    async def go():
        bot, chain, store = make(cfg, tmp_path)
        bot.watch[MINT] = coin(time.time(), 1, 2, 3)
        await bot.tick(); await settle(bot)
        assert MINT in bot.positions
        assert Bot(cfg, chain, bot.broker, store).positions[MINT].tokens == bot.positions[MINT].tokens
        chain.now = curve(16)
        await bot.tick(); await settle(bot)
        assert bot.positions[MINT].partial_done
        chain.now = curve(8)
        await bot.tick(); await settle(bot)
        assert not bot.positions and store.pnl() > 0
        assert await bot.broker.balance() == LAMPORTS + store.pnl()
    run(go())


def test_too_few_trades_blocks(cfg, tmp_path):
    async def go():
        bot, chain, _ = make(cfg, tmp_path)
        chain.trades = 3
        bot.watch[MINT] = coin(time.time(), 1, 2, 3)
        await bot.tick(); await settle(bot)
        assert not bot.positions
    run(go())


def test_limits_hold_for_simultaneous_signals(cfg, tmp_path):
    async def go():
        bot, chain, store = make(cfg, tmp_path)
        chain.now = curve(15)
        for _ in range(8):
            c = coin(time.time(), 10, 13, 15)
            c.mint = str(Pubkey.new_unique())
            bot.watch[c.mint] = c
        await bot.tick(); await settle(bot)
        assert len(bot.positions) == cfg.risiko.max_offene_coins
        chain.now = curve(0.001)                    # alle Coins stuerzen ab
        await bot.tick(); await settle(bot)
        assert not bot.positions
        assert store.pnl() >= -cfg.risiko.max_tagesverlust_sol * LAMPORTS
        cfg.risiko.max_tagesverlust_sol = 0.1
        assert bot.risk_block() == "Tagesverlust-Grenze"
    run(go())


def test_failed_sell_is_retried_and_fee_counted(cfg, tmp_path):
    async def go():
        bot, chain, _ = make(cfg, tmp_path)
        chain.now = curve(15)
        bot.watch[MINT] = coin(time.time(), 10, 13, 15)
        await bot.tick(); await settle(bot)
        p = bot.positions[MINT]
        bot.curves[MINT] = curve(15)
        chain.now = curve(0.001)
        await bot.sell(p, 1.0, "x")
        assert p.failures == 1 and p.received < 0 and MINT in bot.positions
        await bot.sell_all("ende")
        assert not bot.positions
    run(go())


def test_uncertain_live_buy_stays_pending_and_counts(cfg, tmp_path):
    class Broken:
        live, tx_fee = True, 505_000
        def view(self, curve, pos): return curve
        async def balance(self): return LAMPORTS
        async def buy(self, c, stake, id):
            Store(tmp_path / "t.db", "paper").set_sig(id, "sig")
            raise RpcError("weg")
        async def resolve_buy(self, mint, sig, stake): return Fill(True, 10**12, stake)

    async def go():
        bot, _, store = make(cfg, tmp_path, Broken())
        bot.watch[MINT] = coin(time.time(), 1, 2, 3)
        await bot.tick(); await settle(bot)
        assert store.at_risk() == bot.stake and not bot.positions
        await bot.resolve_pending()
        assert MINT in bot.positions
    run(go())


# --- Pruefung fremder Transaktionen vor dem Signieren ---
KEY = Keypair()


def tx(prog=PORTAL, payer=None, extra_signer=False):
    payer = payer or KEY.pubkey()
    metas = [AccountMeta(payer, True, True)]
    if extra_signer:
        metas.append(AccountMeta(Pubkey.new_unique(), True, False))
    m = MessageV0.try_compile(payer, [Instruction(Pubkey.from_string(prog), b"x", metas)], [], Hash.default())
    return bytes(VersionedTransaction.populate(m, [Signature.default()] * m.header.num_required_signatures))


def acct(lamports, tokens=None, delegate=0):
    d = b"" if tokens is None else bytes(64) + struct.pack("<QI", tokens, delegate) + bytes(89)
    return {"lamports": lamports, "data": [base64.b64encode(d).decode(), "base64"]}


class SimChain:
    def __init__(self, after, err=None):
        self.after, self.err = after, err

    async def accounts(self, keys, tries=3):
        return [acct(LAMPORTS), None, None]

    async def call(self, method, params, tries=3):
        assert method == "simulateTransaction"
        return {"value": {"err": self.err, "accounts": self.after}}


GOOD = [acct(LAMPORTS - 50_000_000), acct(1, 500), None]


@pytest.mark.parametrize("body,after,err,match", [
    (tx(), GOOD, None, None),
    (tx("11111111111111111111111111111111"), GOOD, None, "nicht erlaubt"),
    (tx(payer=Pubkey.new_unique()), GOOD, None, "Unterzeichner"),
    (tx(extra_signer=True), GOOD, None, "Unterzeichner"),
    (tx(), [acct(1), acct(1, 500), None], None, "kosten"),
    (tx(), [acct(LAMPORTS - 50_000_000), None, None], None, "keine Coins"),
    (tx(), [GOOD[0], acct(1, 500, delegate=1), None], None, "Fremdzugriff"),
    (tx(), GOOD, "boom", "Simulation"),
])
def test_verify(cfg, body, after, err, match):
    b = LiveBroker(SimChain(after, err), cfg, None, KEY)
    go = b.verify(body, "buy", MINT, 60_000_000)
    if match:
        with pytest.raises(RpcError, match=match):
            run(go)
    else:
        run(go)
