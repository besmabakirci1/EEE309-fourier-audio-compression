"""Short MP4 for the top of the README: "Which clip is compressed?"

The video plays the committed quiz clips of the demo run one after the other
(results/listen/<tag>/clip_A.wav, a short silence, clip_B.wav) over the SAME
neutral screen with a moving progress line. It shows no spectrogram, no keep
rate and no SNR, so it gives nothing away; the answer stays in the README's
collapsed "Reveal the answer".

Nothing is recomputed: the clips are read from disk and their SHA-256 must
match the run's run_manifest.json, otherwise the script stops. A sidecar JSON
next to the MP4 records the run_id, the clip hashes and the timeline, and
tests/test_readme.py checks it against the manifest.

Audio path: 16-bit WAV (16 kHz) -> float, no gain change -> 3x polyphase
upsampling to 48 kHz (identical filter for both clips) -> AAC 192 kbit/s.
AAC is itself a lossy coder, so the WAV links stay the reference.

Encoding uses macOS AVFoundation through src/encode_mp4.swift (needs the Xcode
command-line tools: `xcode-select --install`), so no ffmpeg is required.

    python run.py readme-video
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

from .audio_io import read_wav, sha256_of, write_wav  # noqa: E402

FPS = 30
SIZE = (1280, 720)
LEAD_S, GAP_S, TAIL_S = 0.6, 1.5, 2.5
UP = 3                      # 16 kHz -> 48 kHz
TITLE = "Which clip is compressed?"
BG, FG, MUTED, TRACK, FILL = "#f3f3f1", "#1f1f1f", "#6b6b6b", "#d4d4d0", "#1f1f1f"


def _clip_paths(results: Path, tag: str):
    return {k: results / "listen" / tag / f"clip_{k}.wav" for k in "AB"}


def _check_run(results: Path, tag: str):
    manifest = json.loads((results / "metrics" / tag / "run_manifest.json").read_text())
    hashes = {}
    for k, p in _clip_paths(results, tag).items():
        key = str(p.relative_to(results))
        want = manifest["outputs"].get(key)
        got = sha256_of(p)
        if want != got:
            raise ValueError(f"{key} does not match run {manifest['run_id']} "
                             f"(re-run `python run.py demo` first)")
        hashes[key] = got
    return manifest, hashes


def _soundtrack(clips: dict):
    """lead + A + gap + B + tail at the clips' own sample rate, no gain change."""
    (fs, a), (fs_b, b) = clips["A"], clips["B"]
    if fs != fs_b or len(a) != len(b):
        raise ValueError("clip A and clip B must have the same rate and length")
    z = lambda s: np.zeros(int(round(s * fs)))  # noqa: E731
    parts = [z(LEAD_S), a, z(GAP_S), b, z(TAIL_S)]
    y = np.concatenate(parts)
    t_a = LEAD_S
    t_b = (len(parts[0]) + len(a) + len(parts[2])) / fs
    return fs, y, {"A": t_a, "B": t_b}, len(a) / fs


def _render_frames(out_dir: Path, total_s: float, starts: dict, dur: float, note: str):
    w, h = SIZE
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    ax.text(w / 2, h - 110, TITLE, ha="center", va="center", fontsize=40, color=FG,
            fontweight="bold")
    label = ax.text(w / 2, h / 2 + 50, "", ha="center", va="center", fontsize=72, color=FG,
                    fontweight="bold")
    step = ax.text(w / 2, h / 2 - 30, "", ha="center", va="center", fontsize=22, color=MUTED)
    x0, x1, yb = 240, w - 240, h / 2 - 130
    track, = ax.plot([x0, x1], [yb, yb], color=TRACK, lw=10, solid_capstyle="round")
    done, = ax.plot([x0, x0], [yb, yb], color=FILL, lw=10, solid_capstyle="round")
    head, = ax.plot([x0, x0], [yb - 28, yb + 28], color=FILL, lw=4)
    clock = ax.text(w / 2, yb - 60, "", ha="center", va="center", fontsize=20, color=MUTED)
    ax.text(w / 2, 50, note, ha="center", va="center", fontsize=15, color=MUTED)

    n = int(round(total_s * FPS))
    for i in range(n):
        t = i / FPS
        if t < starts["B"] - GAP_S / 2:                 # lead-in + clip A
            name, k, p = "Clip A", "1 of 2", (t - starts["A"]) / dur
        elif t < starts["B"] + dur:                      # second half of the gap + clip B
            name, k, p = "Clip B", "2 of 2", (t - starts["B"]) / dur
        else:                                            # end card
            name, k, p = None, None, None
        if name is None:
            label.set_text("A or B?")
            step.set_text("The answer is under “Reveal the answer” below the video")
            for art in (track, done, head, clock):
                art.set_visible(False)
        else:
            p = float(np.clip(p, 0, 1))
            xp = x0 + p * (x1 - x0)
            label.set_text(name)
            step.set_text(k)
            done.set_data([x0, xp], [yb, yb])
            done.set_visible(p > 0)
            head.set_data([xp, xp], [yb - 28, yb + 28])
            clock.set_text(f"{p * dur:.1f} s / {dur:.1f} s")
        fig.savefig(out_dir / f"frame_{i:05d}.png", facecolor=BG)
    plt.close(fig)
    return n


def build(root: Path, tag: str = "demo", out: Path | None = None) -> dict:
    results = root / "results"
    out = out or root / "docs" / "video" / "which_clip_is_compressed.mp4"
    manifest, hashes = _check_run(results, tag)
    clips = {k: read_wav(p) for k, p in _clip_paths(results, tag).items()}
    fs, y, starts, dur = _soundtrack(clips)
    total_s = len(y) / fs
    swift = shutil.which("swift")
    if not swift:
        raise FileNotFoundError("`swift` not found: install the Xcode command-line tools "
                                "(xcode-select --install); macOS only")
    note = ("SYNTHETIC speech-like example (not a recording)  ·  "
            "same volume scale for both clips  ·  headphones help")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        y48 = resample_poly(y, UP, 1)
        if np.max(np.abs(y48)) >= 1.0:
            raise ValueError("upsampled soundtrack would clip; refusing to change the gain")
        write_wav(tmp / "soundtrack.wav", fs * UP, y48)
        frames = _render_frames(tmp, total_s, starts, dur, note)
        subprocess.run([swift, str(Path(__file__).with_name("encode_mp4.swift")), str(tmp),
                        str(FPS), str(tmp / "soundtrack.wav"), str(out)], check=True)
    info = {
        "video": out.name,
        "sha256": sha256_of(out),
        "run_id": manifest["run_id"],
        "title": TITLE,
        "source_clips_sha256": hashes,
        "timeline_s": {"clip_A_start": round(starts["A"], 4), "clip_B_start": round(starts["B"], 4),
                       "clip_length": round(dur, 4), "total": round(total_s, 4)},
        "frames": frames, "fps": FPS, "size": list(SIZE),
        "audio": f"clips at {fs} Hz, no gain change, polyphase x{UP} to {fs * UP} Hz, AAC 192 kbit/s mono",
        "video_codec": "H.264 High, 1.5 Mbit/s, moov at start (AVFoundation, src/encode_mp4.swift)",
        "shows": "neutral screen + progress line only; no spectrogram, keep rate or SNR",
    }
    out.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
    return info
