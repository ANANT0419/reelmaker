"""Turn images + narration + word timings into a 1080x1920 short with ffmpeg."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image

W, H, FPS = 1080, 1920, 30
WHITE, GOLD = "&H00FFFFFF", "&H003DC8FF"   # ASS colours are &HAABBGGRR
FONT = "Inter Black"


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg failed:\n{' '.join(cmd)}\n{r.stderr[-2500:]}")


def scene_clip(img: Path, dur: float, motion: str, out: Path) -> Path:
    """Slow Ken Burns move on a still: push_in, pull_out, pan_left, pan_right."""
    iw, ih = Image.open(img).size
    s0 = max(W / iw, H / ih)                      # cover the 9:16 frame
    bw, bh = iw * s0, ih * s0
    D = f"{dur:.3f}"
    if motion in ("pan_left", "pan_right") and bw - W < 120:
        motion = "push_in"                         # portrait image: nothing to pan across
    if motion in ("pan_left", "pan_right"):
        z = 1.06
        travel = min(bw * z - W, 520)
        x0 = (bw * z - W - travel) / 2
        x = f"{x0:.1f}+{travel:.1f}*(t/{D})" if motion == "pan_right" else f"{x0 + travel:.1f}-{travel:.1f}*(t/{D})"
        scale = f"scale=w={int(bw * z) // 2 * 2}:h={int(bh * z) // 2 * 2}"
        crop = f"crop={W}:{H}:x='{x}':y='(ih-{H})/2'"
    else:
        zexpr = f"(1+0.13*t/{D})" if motion == "push_in" else f"(1.13-0.13*t/{D})"
        scale = (f"scale=w='trunc({bw:.1f}*{zexpr}/2)*2':h='trunc({bh:.1f}*{zexpr}/2)*2'"
                 f":eval=frame:flags=bicubic")
        crop = f"crop={W}:{H}:x='(iw-{W})/2':y='(ih-{H})/2'"
    vf = (f"{scale},{crop},setsar=1,"
          f"eq=contrast=1.06:saturation=1.12:brightness=-0.02,vignette=PI/5,"
          f"fade=t=in:st=0:d=0.18,format=yuv420p")
    _run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(img),
          "-t", D, "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
          "-pix_fmt", "yuv420p", str(out)])
    return out


def _ts(t: float) -> str:
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def captions_ass(words: list[tuple[str, float, float]], title: list[str], total: float,
                 out: Path) -> Path:
    """Title card at the top for the whole video; 1-3 word captions with the active word in gold."""
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{FONT},86,{WHITE},{WHITE},&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,3,8,60,60,230,1
Style: Cap,{FONT},92,{WHITE},{WHITE},&H00000000,&HA0000000,0,0,0,0,100,100,0,0,1,7,4,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    t1 = title[0].upper()
    t2 = title[1].upper() if len(title) > 1 else ""
    ev.append(f"Dialogue: 1,{_ts(0)},{_ts(total)},Title,,0,0,0,,{{\\fad(250,0)}}{t1}\\N{{\\c{GOLD}}}{t2}")

    # group into chunks of up to 3 words, breaking after punctuation
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ".,!?;:":
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    for ch in chunks:
        for i, (_, s, e) in enumerate(ch):
            end = ch[i + 1][1] if i + 1 < len(ch) else e
            parts = []
            for j, (wj, _, _) in enumerate(ch):
                txt = wj.upper()
                parts.append(f"{{\\c{GOLD}}}{txt}{{\\c{WHITE}}}" if j == i else txt)
            pop = "{\\fscx108\\fscy108\\t(0,90,\\fscx100\\fscy100)}" if i == 0 else ""
            ev.append(f"Dialogue: 0,{_ts(s)},{_ts(end)},Cap,,0,0,0,,{{\\pos({W // 2},1240)}}{pop}{' '.join(parts)}")
    out.write_text(head + "\n".join(ev) + "\n")
    return out


def assemble(clips: list[Path], voice: Path, ass: Path, out: Path, music: Path | None = None) -> Path:
    lst = out.with_suffix(".concat.txt")
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in clips))
    inputs = ["-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice)]
    vf = f"[0:v]ass='{ass.resolve()}'[v]"
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        af = ("[2:a]volume=0.22[m];[m][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
              "[1:a][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        af = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    _run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", f"{vf};{af}",
          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
          "-movflags", "+faststart", "-shortest", str(out)])
    return out
