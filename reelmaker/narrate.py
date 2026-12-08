"""Narration + exact word timings for an episode.

    python -m reelmaker.narrate episodes/0002-kailasa-carved.yaml

Writes work/<id>/voice.wav and work/<id>/timeline.json:
  {total, shots: [{id, start, end, words: [{w, s, e}]}]}
Shot audio is synthesised line by line (Kokoro), so shot boundaries are exact;
word timings come from faster-whisper run on each line (CPU, int8).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

from . import voice

ROOT = Path(__file__).resolve().parent.parent
LEAD_IN = 0.12      # silence before the first word
GAP = 0.08          # between shots
LONG_GAP = {"pivot": 0.30, "payoff": 0.22}   # breathe before/after the turn
TAIL = 1.3          # hold on the end card


def words_from_whisper(model, wav: Path, text: str) -> list[dict]:
    a, sr = sf.read(wav, dtype="float32")
    n16 = int(len(a) * 16000 / sr)                      # whisper wants 16 kHz mono
    a16 = np.interp(np.linspace(0, len(a) - 1, n16), np.arange(len(a)), a).astype(np.float32)
    segs, _ = model.transcribe(a16, language="en", word_timestamps=True,
                               initial_prompt=text, beam_size=5, vad_filter=False)
    out = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]
    # Display the script's own spelling (numbers as words, punctuation), aligned by order.
    script = text.split()
    if len(script) == len(out):
        for o, sw in zip(out, script):
            o["w"] = sw
    return out


def main(path: Path) -> None:
    from faster_whisper import WhisperModel
    ep = yaml.safe_load(path.read_text())
    work = ROOT / "work" / ep["id"]
    work.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("small.en", device="cpu", compute_type="int8")

    sr = 24000
    pieces = [np.zeros(int(LEAD_IN * sr), dtype=np.float32)]
    t = LEAD_IN
    shots = []
    for sh in ep["shots"]:
        wav = work / f"line_{sh['id']}.wav"
        voice.speak(sh["say"], wav, voice=ep.get("voice", "am_michael"), speed=ep.get("speed", 1.0))
        a, sr = sf.read(wav, dtype="float32")
        # trim TTS lead/tail silence (keep 40 ms) so cuts land tight
        loud = np.flatnonzero(np.abs(a) > 0.01)
        if loud.size:
            pad = int(0.04 * sr)
            a = a[max(0, loud[0] - pad): loud[-1] + pad]
            sf.write(wav, a, sr)
        ws = words_from_whisper(model, wav, sh["say"])
        dur = len(a) / sr
        gap_before = LONG_GAP.get(sh["id"], 0) if shots else 0
        if gap_before:
            pieces.append(np.zeros(int(gap_before * sr), dtype=np.float32))
            t += gap_before
            shots[-1]["end"] = t      # previous shot holds through the breath
        start = t
        pieces.append(a)
        t += dur
        gap = GAP if sh is not ep["shots"][-1] else TAIL
        pieces.append(np.zeros(int(gap * sr), dtype=np.float32))
        t += gap
        shots.append({"id": sh["id"], "start": round(start, 3), "end": round(t, 3),
                      "speech_end": round(start + dur, 3),
                      "words": [{"w": w["w"], "s": round(start + w["s"], 3), "e": round(start + w["e"], 3)} for w in ws]})
        print(f"{sh['id']:>9}: {start:5.2f}–{t:5.2f}s  {len(ws)} words", flush=True)
    shots[0]["start"] = 0.0
    full = np.concatenate(pieces)
    sf.write(work / "voice.wav", full, sr)
    total = round(len(full) / sr, 3)
    (work / "timeline.json").write_text(json.dumps({"total": total, "shots": shots}, indent=1))
    nw = sum(len(s["words"]) for s in shots)
    print(f"total {total:.1f}s, {nw} words, {nw / total:.2f} words/s")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
