import tomllib
from pathlib import Path
from types import SimpleNamespace

PUBLIC_RPC = "https://api.mainnet-beta.solana.com"
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def load(path=DEFAULT_PATH):
    with open(path, "rb") as f:
        raw = tomllib.load(f)
    cfg = SimpleNamespace(**{k: SimpleNamespace(**v) for k, v in raw.items()})
    r = cfg.risiko
    if r.einsatz_sol <= 0 or r.max_tagesverlust_sol <= 0 or r.max_offene_coins < 1:
        raise ValueError("Einsatz, Tagesverlust und max_offene_coins muessen groesser als 0 sein")
    if r.einsatz_sol > r.max_tagesverlust_sol:
        raise ValueError("einsatz_sol ist groesser als max_tagesverlust_sol: der Bot wuerde nie kaufen")
    if not 0 < cfg.ausstieg.stop_loss < 100:
        raise ValueError("stop_loss muss zwischen 0 und 100 liegen")
    if not 0 < cfg.ausstieg.teilverkauf_menge < 100:
        raise ValueError("teilverkauf_menge muss zwischen 0 und 100 liegen")
    if cfg.verbindung.poll_sekunden < 1:
        raise ValueError("poll_sekunden unter 1 fuehrt zu Sperren durch den Server")
    return cfg
