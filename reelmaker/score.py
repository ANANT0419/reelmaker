"""Original music bed + SFX, synthesised (no samples, no licences), then the final mix.

    python -m reelmaker.score episodes/0002-kailasa-carved.yaml

Matches the reference study's sound design (docs/01, style/stylesheet.yaml audio):
  * soft ambient pad, one key per episode, ~20 dB under the voice
  * swell into the place-name reveal
  * sub-bass booms (45-90 Hz) at section changes
  * master at -14 LUFS
Writes work/<id>/mix.wav
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
rng = np.random.default_rng(7)


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    """One-pole low-pass, run twice (12 dB/oct). Cheap and smooth."""
    a = np.exp(-2 * np.pi * cutoff / SR)
    for _ in range(2):
        y = np.empty_like(x)
        acc = 0.0
        for i in range(0, len(x), 4096):          # chunked python loop is fine at this size
            blk = x[i:i + 4096]
            out = np.empty_like(blk)
            for j, v in enumerate(blk):
                acc = (1 - a) * v + a * acc
                out[j] = acc
            y[i:i + 4096] = out
        x = y
    return x


def pad(total: float) -> np.ndarray:
    """Slow D-dorian pad: Dm9 → Bbmaj7 → Fadd9 → C/E, warm detuned partials."""
    chords = [[50, 57, 60, 64, 65], [46, 53, 57, 60, 62], [41, 53, 57, 60, 67], [40, 52, 55, 60, 64]]
    seg = 7.5
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(int(np.ceil(total / seg)) + 1):
        ch = chords[k % len(chords)]
        s0, s1 = (k * seg - 1.5), (k + 1) * seg + 1.5          # overlap for crossfade
        env = np.clip((t - s0) / 2.5, 0, 1) * np.clip((s1 - t) / 2.5, 0, 1)
        env = env ** 1.5
        if not env.any():
            continue
        for m in ch:
            for det in (-0.07, 0.0, 0.06):                     # chorus
                f = hz(m + det)
                ph = rng.uniform(0, 2 * np.pi)
                tone = (np.sin(2 * np.pi * f * t + ph) + 0.35 * np.sin(4 * np.pi * f * t + ph)
                        + 0.12 * np.sin(6 * np.pi * f * t + ph))
                out += env * tone * (0.6 if m < 48 else 0.35)
    drone = np.sin(2 * np.pi * hz(38) * t) * 0.5                 # low D drone
    out = out + drone
    out *= 1 + 0.08 * np.sin(2 * np.pi * 0.11 * t)               # slow breathing
    out = out / np.max(np.abs(out))
    return out


CHORDS = [[50, 57, 60, 64, 65], [46, 53, 57, 60, 62], [41, 53, 57, 60, 67], [40, 52, 55, 60, 64]]   # pad's chords
SEG = 7.5


def pulse(total: float, drops: list[float], bpm: float = 96) -> np.ndarray:
    """Soft plucked arpeggio on the pad's chord tones (owner OK Dec 11, docs/19 #9): gives the bed a
    pulse like the LENSGRAPHER reels, and drops out for one beat before each payoff in `drops`."""
    n = int(total * SR)
    out = np.zeros(n)
    step = 60 / bpm / 2                                   # eighth notes
    nt = np.arange(int(0.9 * SR)) / SR
    pattern = [0, 2, 1, 3, 2, 4, 1, 3]
    k = 0
    tm = 0.6
    while tm < total - 0.4:
        if not any(d - 60 / bpm - 0.05 < tm < d for d in drops):
            ch = CHORDS[int(tm / SEG) % len(CHORDS)]
            m = ch[pattern[k % 8] % len(ch)] + 12
            f = hz(m)
            accent = 1.0 if k % 4 == 0 else (0.75 if k % 2 == 0 else 0.55)
            tone = (np.sin(2 * np.pi * f * nt) + 0.4 * np.sin(4 * np.pi * f * nt) * np.exp(-nt * 10)
                    + 0.15 * np.sin(6 * np.pi * f * nt) * np.exp(-nt * 18))
            env = (1 - np.exp(-nt * 400)) * np.exp(-nt * 7)
            i = int(tm * SR)
            j = min(n, i + len(nt))
            out[i:j] += (tone * env)[: j - i] * accent
        tm += step
        k += 1
    return lowpass(out / max(1e-9, np.max(np.abs(out))), 3500)


def boom(dur: float = 2.2) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 38 + 34 * np.exp(-t * 3.5)                                # 72 → 38 Hz drop
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 2.2)
    click = rng.normal(0, 1, n) * np.exp(-t * 60) * 0.25
    return body + lowpass(click, 900)


def riser(dur: float = 1.6) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = lowpass(rng.normal(0, 1, n), 2500)
    return noise * (t / dur) ** 2.5 * 0.9


def whoosh(dur: float = 0.9) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = lowpass(rng.normal(0, 1, n), 1800)
    return noise * np.sin(np.pi * t / dur) ** 2 * 0.7


def tick(dur: float = 0.12) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 55) * 0.8


def thud(dur: float = 0.6) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    f = 50 + 60 * np.exp(-t * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return body + lowpass(rng.normal(0, 1, len(t)), 1200) * np.exp(-t * 70) * 0.5


def chisel(taps: int = 3, gap: float = 0.17) -> np.ndarray:
    one_t = np.arange(int(0.25 * SR)) / SR
    one = sum(np.sin(2 * np.pi * f * one_t) * a for f, a in ((2140, .5), (3410, .35), (5230, .2))) * np.exp(-one_t * 28)
    one = one + rng.normal(0, 1, len(one_t)) * np.exp(-one_t * 120) * 0.4
    out = np.zeros(int((taps * gap + 0.3) * SR))
    for k in range(taps):
        i = int(k * gap * SR)
        out[i:i + len(one)] += one * (1 - 0.15 * k)
    return out


def pop(dur: float = 0.14) -> np.ndarray:
    """Soft UI pop for callouts and insets: a quick pitch drop with a little body."""
    t = np.arange(int(dur * SR)) / SR
    f = 900 * np.exp(-t * 30) + 260
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) * 0.9


def place(track: np.ndarray, clip: np.ndarray, at: float, gain_db: float) -> None:
    i = max(0, int(at * SR))
    j = min(len(track), i + len(clip))
    track[i:j] += clip[: j - i] * 10 ** (gain_db / 20)


def main(path: Path) -> None:
    ep = yaml.safe_load(path.read_text())
    work = ROOT / "work" / ep["id"]
    tl = json.loads((work / "timeline.json").read_text())
    total = tl["total"]
    shots = {s["id"]: s for s in tl["shots"]}

    v, vsr = sf.read(work / "voice.wav", dtype="float32")
    n = int(total * SR)
    voice = np.interp(np.linspace(0, len(v) - 1, n), np.arange(len(v)), v)

    music = pad(total) * 10 ** (-24 / 20)
    # music envelope: fade in, swell into the reveal, dip under dense speech, lift at the end
    t = np.arange(n) / SR
    env = np.clip(t / 1.2, 0, 1)
    for s in tl["shots"]:
        yml = next(x for x in ep["shots"] if x["id"] == s["id"])
        if "swell" in yml.get("sfx", []):
            c = s["start"]
            env = env * (1 + 1.4 * np.exp(-((t - (c + 0.6)) / 1.1) ** 2))
    env *= np.clip((total - t) / 1.4, 0, 1) * 0.85 + 0.15 * (t > total - 1.4)
    music *= env
    from reelmaker import edit as _edit
    if ep.get("music", "pulse") == "pulse":                     # owner OK Dec 11
        drops = [s["start"] for s in tl["shots"]
                 if "boom" in next(x for x in ep["shots"] if x["id"] == s["id"]).get("sfx", [])]
        drops.append(tl["shots"][-1]["start"])            # the closing question
        for s in tl["shots"]:
            yml = next(x for x in ep["shots"] if x["id"] == s["id"])
            for h in yml.get("hits", []):
                if h.get("fx") == "boom":
                    key = re.sub(r"[^A-Za-z0-9']", "", h["at"]).upper()
                    ht = next((w["s"] for w in s["words"] if re.sub(r"[^A-Za-z0-9']", "", w["w"]).upper() == key), None)
                    if ht is not None:
                        drops.append(ht)
        music = music + pulse(total, drops) * 10 ** (-27 / 20) * np.clip(t / 0.8, 0, 1) * np.clip((total - t) / 1.0, 0, 1)

    sfx = np.zeros(n)
    for s in tl["shots"]:
        yml = next(x for x in ep["shots"] if x["id"] == s["id"])
        fx = yml.get("sfx", [])
        if "swell" in fx:
            r = riser()
            place(sfx, r, s["start"] - len(r) / SR + 0.05, -20)
        if "boom" in fx:
            place(sfx, boom(), s["start"] - 0.02, -9)
        if yml.get("template") == "map_zoom":
            place(sfx, whoosh(1.4), s["start"] - 0.1, -22)
        for h in yml.get("hits", []):                     # word-anchored hits
            key = re.sub(r"[^A-Za-z0-9']", "", h["at"]).upper()
            ht = next((w["s"] for w in s["words"] if re.sub(r"[^A-Za-z0-9']", "", w["w"]).upper() == key), None)
            if ht is None:
                continue
            gen, gain = {"tick": (tick, -22), "thud": (thud, -12), "chisel": (chisel, -20),
                         "boom": (boom, -11), "whoosh": (lambda: whoosh(0.7), -22)}[h["fx"]]
            place(sfx, gen(), ht - 0.03, gain)
    from reelmaker import edit
    if edit.enabled(ep):          # edit plan v2: sound follows the camera (same plan as compose.py)
        for at, kind in edit.plan(ep, tl)["sfx"]:
            if kind == "whip":
                place(sfx, whoosh(0.5), at, -25)
            elif kind == "swish":
                place(sfx, whoosh(0.4), at, -32)
            elif kind == "pop":
                place(sfx, pop(), at + 0.35, -21)
        cut_gain = -31
        for s in tl["shots"][1:]:
            if edit.plan(ep, tl)["shots"][s["id"]]["transition"] == "dip":
                place(sfx, whoosh(0.6), s["start"] - 0.25, cut_gain)
    else:
        # soft whoosh on every cut keeps the micro-rhythm
        for s in tl["shots"][1:]:
            place(sfx, whoosh(0.6), s["start"] - 0.25, -31)

    mix = voice + music + sfx
    stereo = np.stack([mix, mix], axis=1)
    raw = work / "mix_raw.wav"
    sf.write(raw, stereo / max(1.0, np.max(np.abs(stereo))), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(work / "mix.wav")], check=True)
    print("mix:", work / "mix.wav")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
