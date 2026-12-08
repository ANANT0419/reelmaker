"""Offline narration with Kokoro (82M params, Apache-2.0) via ONNX Runtime. CPU is fine."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

MODELS = Path(__file__).resolve().parent.parent / "models"


@lru_cache(maxsize=1)
def _engine():
    from kokoro_onnx import Kokoro
    return Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))


def speak(text: str, out: Path, voice: str = "am_michael", speed: float = 1.0,
          lang: str = "en-us") -> tuple[float, list[tuple[str, float, float]]]:
    """Render `text` to `out` (wav). Returns (duration, word_timings).

    Kokoro-onnx gives no word timestamps, so we synthesise sentence by sentence
    (exact sentence boundaries) and spread each sentence's words by character
    weight, with extra weight on punctuation pauses. Accurate to within a word
    or so, which is enough for 3-word caption chunks.
    """
    k = _engine()
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
    chunks, words, t = [], [], 0.0
    sr = 24000
    for s in sentences:
        audio, sr = k.create(s, voice=voice, speed=speed, lang=lang)
        audio = _trim(audio, sr)
        dur = len(audio) / sr
        toks = s.split()
        weights = [len(w) + 2 + (4 if w[-1] in ",;:" else 0) + (6 if w[-1] in ".!?" else 0)
                   for w in toks]
        total = sum(weights)
        cur = t
        for w, wt in zip(toks, weights):
            d = dur * wt / total
            words.append((w, cur, cur + d))
            cur += d
        gap = np.zeros(int(0.18 * sr), dtype=audio.dtype)  # breath between sentences
        chunks += [audio, gap]
        t += dur + len(gap) / sr
    full = np.concatenate(chunks)
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, full, sr)
    return len(full) / sr, words


def _trim(a: np.ndarray, sr: int, thresh: float = 0.01) -> np.ndarray:
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        return a
    pad = int(0.04 * sr)
    return a[max(0, idx[0] - pad): idx[-1] + pad]
