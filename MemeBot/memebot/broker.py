"""Kauf und Verkauf: PaperBroker mit Spielgeld, LiveBroker mit echtem Geld."""
import asyncio
import base64
import logging
import time
from dataclasses import dataclass

from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.pubkey import Pubkey
from solders.transaction import Transaction, VersionedTransaction

from .chain import TOKEN, TOKEN_2022, RpcError, raw, token_account, token_amount
from .curve import ACCOUNT_RENT, LAMPORTS, NETWORK_FEE

log = logging.getLogger("memebot")
TRADE_URL = "https://pumpportal.fun/api/trade-local"
# Nur diese Programme darf eine Transaktion von PumpPortal direkt aufrufen.
ALLOWED_PROGRAMS = {
    "ComputeBudget111111111111111111111111111111",
    "ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL",
    "FAdo9NCw1ssek6Z6yeWzWjhLVsr8uiCwcWNUnKgzTnHe",  # PumpPortal
}


@dataclass
class Fill:
    ok: bool
    tokens: int = 0       # gekauft bzw. verkauft
    lamports: int = 0     # Kauf: gezahlt, Verkauf: erhalten (kann durch Gebuehren negativ sein)
    error: str = ""


class PaperBroker:
    live = False

    def __init__(self, chain, cfg, store):
        self.chain, self.cfg, self.store = chain, cfg, store
        self.tx_fee = int(cfg.ausfuehrung.priority_fee_sol * LAMPORTS) + NETWORK_FEE

    async def balance(self):
        start = int(self.cfg.risiko.startguthaben_sol * LAMPORTS)
        return start + self.store.pnl() - self.store.cash_in_positions()

    def view(self, curve, pos):
        return curve.with_own(pos.tokens)

    async def _curve(self, c):
        await asyncio.sleep(self.cfg.ausfuehrung.simulierte_verzoegerung)
        return (await self.chain.states([(c.mint, c.curve_key, c.creator)])).get(c.mint, (None,))[0]

    async def buy(self, coin, stake, trade_id):
        expected = coin.snaps[-1].curve.buy(stake)
        c = await self._curve(coin)
        if not c or c.complete:
            return Fill(False, error="kein Kurs")
        tokens = c.buy(stake)
        if tokens < expected / (1 + self.cfg.ausfuehrung.slippage_kauf / 100):
            return Fill(False, lamports=self.tx_fee, error="Kurs weggelaufen")
        return Fill(True, tokens, stake + self.tx_fee)

    async def sell(self, pos, tokens, last):
        c = await self._curve(pos)
        if not c:
            return Fill(False, error="kein Kurs")
        c = self.view(c, pos)
        out = c.sell(tokens)
        if last and out * (1 + self.cfg.ausfuehrung.slippage_verkauf / 100) < last.sell(tokens):
            return Fill(False, lamports=-self.tx_fee, error="Kurs weggelaufen")
        return Fill(True, tokens, out - self.tx_fee)


class LiveBroker:
    live = True

    def __init__(self, chain, cfg, store, keypair):
        self.chain, self.cfg, self.store, self.key = chain, cfg, store, keypair
        self.owner = str(keypair.pubkey())
        self.tx_fee = int(cfg.ausfuehrung.priority_fee_sol * LAMPORTS) + NETWORK_FEE

    async def balance(self):
        return (await self.chain.call("getBalance", [self.owner, {"commitment": "confirmed"}]))["value"]

    def view(self, curve, pos):
        return curve               # unser Kauf ist auf der Blockchain schon enthalten

    async def holding(self, mint):
        a = await self.chain.accounts([token_account(self.owner, mint), token_account(self.owner, mint, TOKEN)])
        return token_amount(raw(a[0])) + token_amount(raw(a[1]))

    async def build(self, action, mint, amount, in_sol, slippage):
        """Holt eine unsignierte Transaktion und prueft sie, bevor irgendetwas signiert wird."""
        form = dict(publicKey=self.owner, action=action, mint=mint, amount=str(amount),
                    denominatedInSol="true" if in_sol else "false", slippage=str(slippage),
                    priorityFee=str(self.cfg.ausfuehrung.priority_fee_sol), pool="auto")
        async with self.chain.session.post(TRADE_URL, data=form, timeout=10) as r:
            body = await r.read()
            if r.status != 200:
                raise RpcError(f"PumpPortal {r.status}: {body[:120]!r}")
        max_out = self.tx_fee + 50_000
        if action == "buy":
            max_out += int(amount * LAMPORTS * (1.02 + slippage / 100)) + 2 * ACCOUNT_RENT
        await self.verify(body, action, mint, max_out)
        return body

    async def verify(self, body, action, mint, max_out):
        msg = VersionedTransaction.from_bytes(body).message
        keys = [str(k) for k in msg.account_keys]
        if msg.header.num_required_signatures != 1 or keys[0] != self.owner:
            raise RpcError("Transaktion abgelehnt: unerwarteter Unterzeichner")
        for ix in msg.instructions:
            prog = keys[ix.program_id_index] if ix.program_id_index < len(keys) else "unbekannt"
            if prog not in ALLOWED_PROGRAMS:
                raise RpcError(f"Transaktion abgelehnt: Programm {prog} nicht erlaubt")
        watch = [self.owner, token_account(self.owner, mint), token_account(self.owner, mint, TOKEN)]
        before = await self.chain.accounts(watch)
        sim = (await self.chain.call("simulateTransaction", [base64.b64encode(body).decode(), {
            "encoding": "base64", "sigVerify": False, "replaceRecentBlockhash": True, "commitment": "processed",
            "accounts": {"encoding": "base64", "addresses": watch}}]))["value"]
        if sim["err"]:
            raise RpcError(f"Simulation fehlgeschlagen: {sim['err']}")
        after = sim["accounts"]
        spent = (before[0]["lamports"] if before[0] else 0) - (after[0]["lamports"] if after[0] else 0)
        if spent > max_out:
            raise RpcError(f"Transaktion abgelehnt: wuerde {spent / LAMPORTS:.4f} SOL kosten")
        gained = sum(token_amount(raw(a)) for a in after[1:]) - sum(token_amount(raw(b)) for b in before[1:])
        if action == "buy" and gained <= 0:
            raise RpcError("Transaktion abgelehnt: keine Coins erhalten")
        for a in after[1:]:
            d = raw(a)
            if len(d) >= 76 and d[72:76] != b"\0\0\0\0":
                raise RpcError("Transaktion abgelehnt: Fremdzugriff auf das Token-Konto")

    async def send(self, body, on_sig=None):
        tx = VersionedTransaction(VersionedTransaction.from_bytes(body).message, [self.key])
        sig = str(tx.signatures[0])
        if on_sig:
            on_sig(sig)
        await self._broadcast(bytes(tx))
        return sig, await self.confirm(sig, bytes(tx))

    async def _broadcast(self, tx):
        opts = {"encoding": "base64", "skipPreflight": True, "maxRetries": 3}
        try:
            await self.chain.call("sendTransaction", [base64.b64encode(tx).decode(), opts])
        except RpcError as e:      # kann trotzdem angekommen sein: confirm() entscheidet
            log.warning("Senden: %s", e)

    async def confirm(self, sig, tx=None, wait=90):
        """Meta-Daten der Transaktion; None, wenn sie nach Ablauf (~80 s) nie ankam."""
        end = time.monotonic() + wait
        n = 0
        while True:
            try:
                r = await self.chain.call("getSignatureStatuses", [[sig], {"searchTransactionHistory": True}])
                s = r["value"][0]
                if s and s["confirmationStatus"] in ("confirmed", "finalized"):
                    t = await self.chain.call("getTransaction", [sig, {
                        "encoding": "json", "maxSupportedTransactionVersion": 0, "commitment": "confirmed"}])
                    if t:
                        return t["meta"]
            except RpcError as e:
                log.warning("Bestaetigung: %s", e)
            if time.monotonic() > end:
                return None
            n += 1
            if tx and n % 5 == 0 and wait - (end - time.monotonic()) < 60:
                await self._broadcast(tx)
            await asyncio.sleep(1.5)

    async def buy(self, coin, stake, trade_id):
        try:
            body = await self.build("buy", coin.mint, stake / LAMPORTS, True, self.cfg.ausfuehrung.slippage_kauf)
        except (RpcError, OSError, asyncio.TimeoutError, ValueError) as e:
            return Fill(False, error=str(e) or type(e).__name__)
        sig, _ = await self.send(body, lambda s: self.store.set_sig(trade_id, s))
        return await self.resolve_buy(coin.mint, sig, stake)

    async def resolve_buy(self, mint, sig, stake):
        """Ergebnis eines gesendeten Kaufs; auch nach einem Absturz benutzbar."""
        meta = await self.confirm(sig, wait=5)
        held = await self.holding(mint)
        if meta and meta["err"]:
            return Fill(False, lamports=meta["fee"], error="Kauf auf der Blockchain fehlgeschlagen")
        if held > 0:
            paid = meta["preBalances"][0] - meta["postBalances"][0] if meta else stake + self.tx_fee
            return Fill(True, held, paid)
        if meta:                   # bestaetigt, aber der Server zeigt den Bestand noch nicht
            raise RpcError("Kauf bestaetigt, Bestand noch nicht sichtbar")
        return Fill(False, error="Kauf nicht angekommen")

    async def sell(self, pos, tokens, last):
        slip = self.cfg.ausfuehrung.slippage_verkauf
        try:
            held = await self.holding(pos.mint)
            if held == 0 and time.time() - pos.opened < 60:
                return Fill(False, error="Bestand noch nicht sichtbar")
            if held == 0:
                return Fill(True, pos.tokens, 0, "Bestand war schon 0 (selbst verkauft?)")
            full = tokens >= pos.tokens
            amount = "100%" if full else tokens / 1e6
            body = await self.build("sell", pos.mint, amount, False, slip)
        except (RpcError, OSError, asyncio.TimeoutError, ValueError) as e:
            return Fill(False, error=str(e) or type(e).__name__)
        _, meta = await self.send(body)
        left = await self.holding(pos.mint)
        if meta and meta["err"]:
            return Fill(False, lamports=-meta["fee"], error="Verkauf auf der Blockchain fehlgeschlagen")
        if left >= held:
            return Fill(False, error="Verkauf nicht angekommen")
        got = meta["postBalances"][0] - meta["preBalances"][0] if meta else last.sell(held - left) if last else 0
        if left == 0:
            got += await self.close_account(pos.mint)
        return Fill(True, held - left if left else pos.tokens, got)

    async def close_account(self, mint):
        """Leeres Token-Konto schliessen, damit das Pfand (~0,002 SOL) zurueckkommt."""
        me = self.key.pubkey()
        try:
            for prog in (TOKEN_2022, TOKEN):
                acc = token_account(self.owner, mint, prog)
                info = (await self.chain.accounts([acc]))[0]
                if not info or token_amount(raw(info)):
                    continue
                ix = Instruction(prog, bytes([9]), [
                    AccountMeta(Pubkey.from_string(acc), False, True), AccountMeta(me, False, True),
                    AccountMeta(me, True, False)])
                bh = (await self.chain.call("getLatestBlockhash", [{"commitment": "confirmed"}]))["value"]["blockhash"]
                tx = Transaction.new_signed_with_payer([ix], me, [self.key], Hash.from_string(bh))
                await self._broadcast(bytes(tx))
                meta = await self.confirm(str(tx.signatures[0]), bytes(tx), wait=45)
                if meta and not meta["err"]:
                    return meta["postBalances"][0] - meta["preBalances"][0]
        except (RpcError, OSError, asyncio.TimeoutError) as e:
            log.warning("Pfand nicht zurueckgeholt: %s", e)
        return 0
