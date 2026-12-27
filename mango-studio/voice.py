"""Patois voices: Kokoro TTS driven by hand-written IPA instead of spelling.

English TTS voices read Patois spelling with an American accent. Kokoro takes
phonemes directly, so the accent is written down sound by sound in each story
("table" -> t'iebl, "glass" -> gl'a:s, "morning" -> m'a:nin). On top of that the
pitch curve is moved to the character's register and widened, which gives the
sing-song melody.
"""
import sys
import types

import numpy as np
import torch
from huggingface_hub import hf_hub_download
from scipy.signal import resample_poly

# kokoro's text front end (misaki) is never used here and drags in spaCy.
try:
    from kokoro.model import KModel
except ImportError:
    import importlib.util

    for name in [n for n in sys.modules if n.startswith("kokoro")]:
        del sys.modules[name]
    spec = importlib.util.find_spec("kokoro")
    pkg = types.ModuleType("kokoro")
    pkg.__path__ = list(spec.submodule_search_locations)
    sys.modules["kokoro"] = pkg
    from kokoro.model import KModel

SR = 24000
REPO = "hexgrad/Kokoro-82M"

# voice blend, median pitch in Hz, melody width, speed, how small the speaker sounds
CAST = {
    "mango": dict(blend={"pm_alex": 0.4, "bm_fable": 0.3, "am_puck": 0.3}, f0=236, width=1.7, speed=0.95, small=1.15),
    "mommy": dict(blend={"bf_emma": 0.35, "af_bella": 0.35, "if_sara": 0.3}, f0=300, width=1.4, speed=0.98),
}


class Voice:
    def __init__(self):
        get = lambda f: hf_hub_download(REPO, f)
        self.model = KModel(config=get("config.json"), model=get("kokoro-v1_0.pth")).eval()
        self.packs = {
            who: sum(w * torch.load(get(f"voices/{v}.pt"), weights_only=True) for v, w in c["blend"].items())
            for who, c in CAST.items()
        }
        self.f0 = None
        predict = self.model.predictor.F0Ntrain

        def shaped(en, s):
            f, n = predict(en, s)
            if self.f0:
                target, width = self.f0
                voiced = f > 40
                med = f[voiced].median()
                f = torch.where(voiced, target * (f.clamp(min=1) / med) ** width, f)
                f = f.clamp(max=target * 2.6)
            return f, n

        self.model.predictor.F0Ntrain = shaped

    def say(self, who, ipa, f0=1.0, width=1.0, speed=1.0):
        c = CAST[who]
        missing = {p for p in ipa if p not in self.model.vocab}
        assert not missing, f"sounds unknown to the model in {ipa!r}: {missing}"
        # "small" > 1 shrinks the speaker: spoken low and slow, then played back
        # faster, so the throat resonances rise with the pitch (cartoon voice).
        small = c.get("small", 1.0)
        self.f0 = (c["f0"] * f0 / small, c["width"] * width)
        y = self.model(ipa, self.packs[who][len(ipa) - 1], speed=c["speed"] * speed / small).numpy()
        if small != 1.0:
            y = resample_poly(y, 100, round(100 * small))
        return hush_tail(trim(y), ipa)


def trim(y, floor=0.012, pad=0.03):
    loud = np.flatnonzero(np.abs(y) > floor)
    a = max(0, loud[0] - int(pad * SR))
    b = min(len(y), loud[-1] + int(pad * 2 * SR))
    y = y[a:b].copy()
    n = int(0.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    n = int(0.06 * SR)
    y[-n:] *= np.linspace(1, 0, n)
    return y / (np.abs(y).max() + 1e-9) * 0.8


def hush_tail(y, ipa):
    """Fade the hiss Kokoro often leaves after a final vowel ("mami" -> "mamis").

    The length is kept, so timing does not change. Lines that really end in a
    voiceless consonant are left alone.
    """
    last = [p for p in ipa if p.isalpha()][-1]
    if last in "sʃfθptkʧ":
        return y
    n = int(0.01 * SR)
    frames = y[: len(y) // n * n].reshape(-1, n)
    spec = np.abs(np.fft.rfft(frames * np.hanning(n), 512)) ** 2
    low = spec[:, : int(1000 / SR * 512)].sum(1)
    high = spec[:, int(2500 / SR * 512) :].sum(1)
    end = (np.flatnonzero((low > low.max() * 0.012) & (low > 2 * high))[-1] + 1) * n
    fade = int(0.03 * SR)
    y = y.copy()
    tail = y[end : end + fade]
    tail *= np.linspace(1, 0, fade)[: len(tail)]
    y[end + fade :] = 0
    return y
