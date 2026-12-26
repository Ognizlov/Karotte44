"""Zugriff auf die Solana-Blockchain ueber JSON-RPC."""
import asyncio
import base64
import struct

from solders.pubkey import Pubkey

from . import curve

TOKEN = Pubkey.from_string("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")
TOKEN_2022 = Pubkey.from_string("TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb")
ATA_PROGRAM = Pubkey.from_string("ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL")


class RpcError(Exception):
    pass


def token_account(owner, mint, program=TOKEN_2022):
    seeds = [bytes(Pubkey.from_string(owner)), bytes(program), bytes(Pubkey.from_string(mint))]
    return str(Pubkey.find_program_address(seeds, ATA_PROGRAM)[0])


def raw(account):
    return base64.b64decode(account["data"][0]) if account else b""


def token_amount(data):
    return struct.unpack_from("<Q", data, 64)[0] if len(data) >= 72 else 0


class Chain:
    def __init__(self, session, url):
        self.session, self.url = session, url

    async def call(self, method, params, tries=3):
        err = None
        for i in range(tries):
            if i:
                await asyncio.sleep(0.7 * 2**i)
            try:
                body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
                async with self.session.post(self.url, json=body, timeout=10) as r:
                    j = await r.json(content_type=None)
                if "result" in j:
                    return j["result"]
                err = j.get("error")
                if r.status != 429 and r.status < 500:
                    break
            except (OSError, asyncio.TimeoutError, ValueError) as e:
                err = type(e).__name__
        raise RpcError(f"{method}: {err}")

    async def accounts(self, keys, tries=3):
        r = await self.call("getMultipleAccounts", [keys, {"encoding": "base64", "commitment": "processed"}], tries)
        return r["value"]

    async def states(self, items):
        """items: (mint, curve_key, creator). Liefert {mint: (Curve, Bestand des Erstellers)}.

        Kurve und Ersteller-Konto stehen immer in derselben Abfrage, damit beide zum gleichen Block gehoeren."""
        async def part(chunk):
            keys = []
            for mint, key, creator in chunk:
                keys += [key, token_account(creator, mint), token_account(creator, mint, TOKEN)]
            acc = await self.accounts(keys, tries=2)
            out = {}
            for i, (mint, _, _) in enumerate(chunk):
                c = curve.decode(raw(acc[3 * i]))
                if c:
                    out[mint] = c, token_amount(raw(acc[3 * i + 1])) + token_amount(raw(acc[3 * i + 2]))
            return out

        res = await asyncio.gather(*(part(items[i:i + 33]) for i in range(0, len(items), 33)),
                                   return_exceptions=True)
        out = {}
        for r in res:
            if isinstance(r, dict):
                out.update(r)
            elif not isinstance(r, RpcError):
                raise r
        return out

    async def trade_count(self, curve_key):
        r = await self.call("getSignaturesForAddress", [curve_key, {"limit": 100, "commitment": "confirmed"}])
        return sum(1 for x in r if not x["err"])

    async def top10_percent(self, mint, curve_key):
        r = await self.call("getTokenLargestAccounts", [mint, {"commitment": "confirmed"}])
        own = {token_account(curve_key, mint), token_account(curve_key, mint, TOKEN)}
        top = sorted((int(x["amount"]) for x in r["value"] if x["address"] not in own), reverse=True)[:10]
        return 100 * sum(top) / curve.TOTAL_SUPPLY
