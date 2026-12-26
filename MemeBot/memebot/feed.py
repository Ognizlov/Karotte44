import asyncio
import json
import logging

import websockets

log = logging.getLogger("memebot")
FEED_URL = "wss://pumpportal.fun/api/data"


async def new_coins(on_event):
    """Meldet jeden neu erstellten Coin; verbindet sich nach Abbruechen neu."""
    wait = 2
    while True:
        try:
            async with websockets.connect(FEED_URL, open_timeout=20) as ws:
                await ws.send(json.dumps({"method": "subscribeNewToken"}))
                log.info("Mit dem Live-Feed verbunden")
                async for text in ws:
                    wait = 2
                    try:
                        m = json.loads(text)
                    except ValueError:
                        continue
                    if isinstance(m, dict) and m.get("txType") == "create" and all(
                            m.get(k) for k in ("mint", "traderPublicKey", "bondingCurveKey")):
                        on_event(m)
        except (OSError, asyncio.TimeoutError, websockets.WebSocketException) as e:
            log.warning("Feed getrennt (%s), neuer Versuch in %ss", type(e).__name__, wait)
        await asyncio.sleep(wait)
        wait = min(wait * 2, 60)
