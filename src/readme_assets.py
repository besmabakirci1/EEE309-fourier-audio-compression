"""Files for the interactive README ("Can you hear the missing frequencies?").

Nothing here compresses sound on its own. The two quiz clips and every
spectrogram are cut from the CodecResult objects of the SAME experiment run
(src/experiment.py), so the README's sound, pictures and SNR numbers all carry
one run_id and are listed with their SHA-256 in that run's run_manifest.json.

* results/listen/<tag>/clip_A.wav, clip_B.wav -- the same short speech excerpt,
  once original and once with ~5 % of the DFT coefficients kept. Neutral names;
  which one is which is decided by the run's seed and stored only in the
  manifest (and revealed in the README's collapsed answer).
* results/listen/<tag>/spectra.png -- before/after spectrogram of that excerpt.
* results/figures/<tag>/<KIND>_<signal>_spectrogram_keep_levels.png --
  original vs 50 / 10 / 5 % kept, for the README's "Try another comparison".

Both clips are written with the same fixed scale as every other WAV of the
run (float [-1, 1] -> 16-bit PCM, no per-file normalisation) and get the same
10 ms fade in/out, so any loudness difference you hear is caused by the coder.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.signal import spectrogram  # noqa: E402

from . import codec  # noqa: E402
from .audio_io import write_wav  # noqa: E402

QUIZ_SIGNAL = "speech"
QUIZ_FRACTION = 0.05
QUIZ_SECONDS = 3.0
COMPARE_FRACTIONS = [0.50, 0.10, 0.05]
FADE_S = 0.010
DYN_RANGE_DB = 80.0


def _spec_db(x, fs, ref):
    f, t, s = spectrogram(x, fs=fs, window="hann", nperseg=512, noverlap=384,
                          scaling="spectrum", mode="psd")
    return f, t, 10 * np.log10(np.maximum(s, 1e-30) / ref)


def _ref(x, fs):
    """0 dB = loudest spectrogram cell of the ORIGINAL excerpt (shared by all panels)."""
    return float(np.max(10 ** (_spec_db(x, fs, 1.0)[2] / 10)))


def _draw(ax, x, fs, ref, t0, title):
    f, t, db = _spec_db(x, fs, ref)
    im = ax.pcolormesh(t + t0, f / 1000, db, cmap="magma", vmin=-DYN_RANGE_DB, vmax=0,
                       shading="auto", rasterized=True)
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlabel("time (s)")
    return im


def _best_excerpt(x, fs):
    """Start sample (on a block edge) of the loudest QUIZ_SECONDS window."""
    n = codec.BLOCK
    nb = int(round(QUIZ_SECONDS * fs / n))
    full = len(x) // n
    if full <= nb:
        return 0, min(len(x), nb * n)
    e = np.array([np.sum(x[b * n:(b + 1) * n] ** 2) for b in range(full)])
    win = np.convolve(e, np.ones(nb), mode="valid")
    b0 = int(np.argmax(win))
    return b0 * n, (b0 + nb) * n


def _fade(y, fs):
    y = y.copy()
    m = min(int(FADE_S * fs), len(y) // 2)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(m) / m)
    y[:m] *= ramp
    y[len(y) - m:] *= ramp[::-1]
    return y


def export(signals: dict, store: dict, rows: list, run_id: str, kind: str, note: str,
           listen_dir: Path, figures_dir: Path, seed: int) -> dict:
    info = {"run_id": run_id}
    snr = {(r["signal"], r["requested_fraction"]): r for r in rows
           if r["transform"] == "dft" and r["framing"] == "rect"}

    # ---- the A/B quiz -------------------------------------------------------
    fs, x = signals[QUIZ_SIGNAL]
    r = store[(QUIZ_SIGNAL, "dft", "rect", QUIZ_FRACTION)]
    a, b = _best_excerpt(x, fs)
    n = codec.BLOCK
    b0, b1 = a // n, b // n
    kept = int(r.blocks_kept[b0:b1].sum())
    total = (b1 - b0) * n
    x_ex, y_ex = x[a:b], r.y[a:b]
    compressed = "A" if np.random.default_rng(seed).integers(2) == 0 else "B"
    clips = {"A": y_ex if compressed == "A" else x_ex,
             "B": x_ex if compressed == "A" else y_ex}
    clipped = {k: write_wav(listen_dir / f"clip_{k}.wav", fs, _fade(v, fs)) for k, v in clips.items()}
    ex_snr = codec.snr_db(x_ex, y_ex)
    info["quiz"] = {
        "signal": QUIZ_SIGNAL, "compressed_clip": compressed,
        "original_clip": "B" if compressed == "A" else "A",
        "excerpt_start_s": round(a / fs, 4), "excerpt_end_s": round(b / fs, 4),
        "blocks": [b0, b1], "requested_fraction": QUIZ_FRACTION,
        "excerpt_kept_coeffs": kept, "excerpt_total_coeffs": total,
        "excerpt_actual_fraction": round(kept / total, 6),
        "excerpt_snr_db": round(float(ex_snr), 4),
        "whole_signal_actual_fraction": round(r.actual_fraction, 6),
        "whole_signal_snr_db": snr[(QUIZ_SIGNAL, QUIZ_FRACTION)]["snr_db"],
        "clipped_samples": clipped,
        "scale": "same fixed scale for both clips (16-bit PCM of the float signal, no normalisation); "
                 f"identical {FADE_S * 1000:.0f} ms fade in/out on both",
    }

    ref = _ref(x_ex, fs)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), dpi=130, sharey=True)
    t0 = a / fs
    _draw(axes[0], x_ex, fs, ref, t0, f"BEFORE: clip {info['quiz']['original_clip']} (original)")
    im = _draw(axes[1], y_ex, fs, ref, t0,
               f"AFTER: clip {compressed} ({kept / total * 100:.2f}% of coefficients kept, "
               f"SNR {ex_snr:.1f} dB)")
    axes[0].set_ylabel("frequency (kHz)")
    fig.colorbar(im, ax=axes, label="level (dB, same scale)", fraction=0.04, pad=0.02)
    fig.suptitle(f"Same {b / fs - a / fs:.1f} s {QUIZ_SIGNAL} excerpt, same colour scale  -  "
                 f"{note}  -  run {run_id}", fontsize=8, y=0.995)
    fig.savefig(listen_dir / "spectra.png", bbox_inches="tight")
    plt.close(fig)

    # ---- "Try another comparison": original vs 50 / 10 / 5 % per signal -----
    info["compare"] = {}
    for name, (fs, x) in signals.items():
        a, b = _best_excerpt(x, fs)
        x_ex = x[a:b]
        ref = _ref(x_ex, fs)
        fig, axes = plt.subplots(1, 1 + len(COMPARE_FRACTIONS), figsize=(13, 3.4), dpi=120,
                                 sharey=True)
        _draw(axes[0], x_ex, fs, ref, a / fs, "original")
        for ax, p in zip(axes[1:], COMPARE_FRACTIONS):
            row = snr[(name, p)]
            im = _draw(ax, store[(name, "dft", "rect", p)].y[a:b], fs, ref, a / fs,
                       f"{row['actual_fraction'] * 100:.2f}% kept, SNR {row['snr_db']:.1f} dB")
        axes[0].set_ylabel("frequency (kHz)")
        fig.colorbar(im, ax=axes, label="level (dB)", fraction=0.03, pad=0.01)
        fig.suptitle(f"{name}: spectrogram of {a / fs:.2f}-{b / fs:.2f} s, same colour scale "
                     f"(SNR = whole signal)  -  {note}  -  run {run_id}", fontsize=8, y=0.995)
        fname = f"{kind}_{name}_spectrogram_keep_levels.png"
        fig.savefig(figures_dir / fname, bbox_inches="tight")
        plt.close(fig)
        info["compare"][name] = {"figure": fname, "excerpt_s": [round(a / fs, 4), round(b / fs, 4)]}
    return info
