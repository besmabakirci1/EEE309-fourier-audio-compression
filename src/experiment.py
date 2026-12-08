"""Runs the full set of measurements on one speech and one music signal and
writes WAV files, figures and metrics that all belong to the same run."""

from __future__ import annotations

import csv
import json
import platform
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from . import codec  # noqa: E402
from .audio_io import sha256_of, write_wav  # noqa: E402

FRACTIONS = [0.01, 0.02, 0.05, 0.10, 0.20, 0.25, 0.30, 0.50, 0.75, 1.00]
AUDIO_FRACTIONS = [0.02, 0.05, 0.10, 0.20, 0.50]
BLOCKING_FRACTION = 0.05

# Colours: first three slots of a colour-blind-checked categorical palette.
COLORS = {"speech": "#257de0", "music": "#f47230",
          "rect": "#257de0", "sqrthann50": "#f47230", "hann50": "#00b894",
          "dft": "#257de0", "dct": "#f47230"}
LABELS = {"rect": "no overlap (rectangular blocks)",
          "sqrthann50": "50% overlap, sqrt-Hann analysis+synthesis",
          "hann50": "50% overlap, Hann analysis only",
          "dft": "DFT", "dct": "DCT-II"}


def _style(ax):
    ax.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999999")


def _pct(p: float) -> str:
    return f"{p * 100:05.1f}".replace(".", "p")  # 0.05 -> "005p0"


def _git_commit(root: Path) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def run(signals: dict, tag: str, results_dir: Path, synthetic: bool,
        sources: dict | None = None, include_dct: bool = True,
        showcase_dir: Path | None = None, seed: int = 0) -> dict:
    """signals: {"speech": (fs, x), "music": (fs, x)}.

    Writes to results_dir/{audio,figures,metrics}/<tag>/ and returns the
    manifest dictionary.
    """
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    kind = "SYNTHETIC" if synthetic else "REAL"
    note = ("SYNTHETIC demo signals - pipeline check, NOT a real recording"
            if synthetic else "Real recordings (inputs listed in run_manifest.json)")
    dirs = {k: results_dir / k / tag for k in ("audio", "figures", "metrics", "listen")}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
        for old in d.iterdir():  # keep each folder = exactly one run
            if old.is_file():
                old.unlink()

    transforms = ["dft"] + (["dct"] if include_dct else [])
    rows, blocking_rows, wav_rows = [], [], []
    store = {}

    for name, (fs, x) in signals.items():
        duration = len(x) / fs
        pcm_bits = len(x) * 16
        for transform in transforms:
            framings = codec.FRAMINGS if transform == "dft" else ("rect",)
            for framing in framings:
                for p in FRACTIONS:
                    r = codec.compress(x, p, transform, framing)
                    store[(name, transform, framing, p)] = r
                    hop = codec.framing_params(framing)[0]
                    front = codec.framing_params(framing)[3]
                    rows.append({
                        "run_id": run_id, "data": kind, "signal": name,
                        "fs_hz": fs, "samples": len(x), "duration_s": round(duration, 4),
                        "transform": transform, "framing": framing,
                        "requested_fraction": p, "k_target_per_block": r.k_target,
                        "blocks": r.n_blocks, "kept_coeffs": r.kept_coeffs,
                        "total_coeffs": r.total_coeffs,
                        "actual_fraction": round(r.actual_fraction, 6),
                        "snr_db": round(codec.snr_db(x, r.y), 4),
                        "parseval_predicted_error": r.parseval_predicted_error,
                        "measured_padded_error": r.padded_error_energy,
                        "edge_jump_ratio": round(codec.edge_jump_ratio(x, r.y, hop, front), 4),
                        "stored_indices": r.stored_indices, "stored_values": r.stored_values,
                        "index_bits": r.index_bits, "value_bits": r.value_bits,
                        "header_bits_per_block": r.header_bits,
                        "coding_bits_total": r.total_bits,
                        "coding_kbit_per_s": round(r.total_bits / duration / 1000, 3),
                        "pcm16_bits_total": pcm_bits,
                        "compression_ratio_vs_pcm16": round(pcm_bits / max(r.total_bits, 1), 3),
                    })

        # ---- listenable WAV files -----------------------------------------
        prefix = f"{kind}_{name}"
        orig_path = dirs["audio"] / f"{prefix}_original.wav"
        write_wav(orig_path, fs, x)
        exports = [(f"{prefix}_dft_rect_keep{_pct(p)}pct.wav", ("dft", "rect", p))
                   for p in AUDIO_FRACTIONS]
        bp = BLOCKING_FRACTION
        exports += [(f"{prefix}_BLOCKING_before_rect_keep{_pct(bp)}pct.wav", ("dft", "rect", bp)),
                    (f"{prefix}_BLOCKING_after_overlap_keep{_pct(bp)}pct.wav", ("dft", "sqrthann50", bp))]
        if include_dct:
            exports.append((f"{prefix}_OPTIONAL_dct_rect_keep{_pct(0.10)}pct.wav", ("dct", "rect", 0.10)))
        wav_rows.append({"run_id": run_id, "file": orig_path.name, "signal": name,
                         "transform": "-", "framing": "-", "requested_fraction": 1.0,
                         "wav_file_bytes": orig_path.stat().st_size,
                         "coding_bits_total": "", "coding_bytes": "",
                         "clipped_samples": 0})
        for fname, (tr, fr, p) in exports:
            r = store[(name, tr, fr, p)]
            path = dirs["audio"] / fname
            clipped = write_wav(path, fs, r.y)
            wav_rows.append({"run_id": run_id, "file": fname, "signal": name, "transform": tr,
                             "framing": fr, "requested_fraction": p,
                             "wav_file_bytes": path.stat().st_size,
                             "coding_bits_total": r.total_bits,
                             "coding_bytes": int(np.ceil(r.total_bits / 8)),
                             "clipped_samples": clipped})

        # ---- blocking comparison at one fraction ----------------------------
        for fr in codec.FRAMINGS:
            r = store[(name, "dft", fr, bp)]
            hop, _, _, front = codec.framing_params(fr)
            blocking_rows.append({
                "run_id": run_id, "data": kind, "signal": name, "framing": fr,
                "requested_fraction_per_block": bp, "blocks": r.n_blocks,
                "snr_db": round(codec.snr_db(x, r.y), 4),
                "edge_jump_ratio": round(codec.edge_jump_ratio(x, r.y, hop, front), 4),
                "coding_kbit_per_s": round(r.total_bits / duration / 1000, 3),
            })
        _plot_blocking(x, fs, store[(name, "dft", "rect", bp)].y,
                       store[(name, "dft", "sqrthann50", bp)].y, name, bp, note,
                       dirs["figures"] / f"{kind}_{name}_blocking_before_after.png")

    # ---- metrics files ------------------------------------------------------
    _write_csv(dirs["metrics"] / "snr_measurements.csv", rows)
    _write_csv(dirs["metrics"] / "blocking_comparison.csv", blocking_rows)
    _write_csv(dirs["metrics"] / "wav_files_vs_coding_cost.csv", wav_rows)

    # ---- figures --------------------------------------------------------------
    _plot_snr_vs_fraction(rows, note, dirs["figures"] / f"{kind}_snr_vs_fraction_speech_vs_music.png")
    _plot_snr_vs_bitrate(rows, signals.keys(), note, dirs["figures"] / f"{kind}_snr_vs_bitrate_overlap_cost.png")
    if include_dct:
        _plot_dft_vs_dct(rows, signals.keys(), note, dirs["figures"] / f"{kind}_OPTIONAL_dft_vs_dct.png")

    # README quiz clips + spectrograms, cut from this run's reconstructions
    from . import readme_assets
    readme = readme_assets.export(signals, store, rows, run_id, kind, note,
                                  dirs["listen"], dirs["figures"], seed)

    manifest = {
        "run_id": run_id,
        "data": kind,
        "note": note,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": _git_commit(results_dir.parent),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "block_length": codec.BLOCK,
        "fractions": FRACTIONS,
        "audio_fractions": AUDIO_FRACTIONS,
        "blocking_fraction": BLOCKING_FRACTION,
        "value_bits": codec.CostModel().value_bits,
        "definition_of_K": "coefficients kept per 1024-sample block out of 1024; "
                           "a DFT conjugate pair counts 2, DC and Nyquist count 1",
        "inputs": sources or {},
        "readme": readme,
        "outputs": {},
    }
    for d in dirs.values():
        for f in sorted(d.iterdir()):
            if f.is_file():
                manifest["outputs"][str(f.relative_to(results_dir))] = sha256_of(f)
    if showcase_dir is not None:
        # live-demo / slide data, exported from THIS run's results (same run_id)
        from . import showcase
        files = showcase.export(signals, store, rows, blocking_rows, run_id, synthetic, note,
                                tag, showcase_dir, BLOCKING_FRACTION, seed)
        manifest["showcase_outputs"] = {str(f.relative_to(results_dir.parent)): sha256_of(f)
                                        for f in files}
    (dirs["metrics"] / "run_manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def _write_csv(path: Path, rows: list[dict]):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _finite(rows, **cond):
    out = [r for r in rows if all(r[k] == v for k, v in cond.items())]
    return [r for r in out if np.isfinite(r["snr_db"]) and r["requested_fraction"] < 1.0]


def _plot_snr_vs_fraction(rows, note, path):
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    for name in ("speech", "music"):
        sel = _finite(rows, signal=name, transform="dft", framing="rect")
        if not sel:
            continue
        xs = [r["actual_fraction"] * 100 for r in sel]
        ys = [r["snr_db"] for r in sel]
        ax.plot(xs, ys, "-o", color=COLORS[name], lw=2, ms=6, label=name)
        ax.annotate(name, (xs[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                    color="#333333", va="center")
    ax.set_xscale("log")
    ax.set_xlabel("Coefficients kept per 1024-sample block (actual %, log scale)")
    ax.set_ylabel("SNR (dB)")
    ax.set_title("SNR vs fraction of DFT coefficients kept (no overlap)\n" + note, fontsize=10)
    ax.legend(frameon=False)
    _style(ax)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def _plot_snr_vs_bitrate(rows, names, note, path):
    names = list(names)
    fig, axes = plt.subplots(1, len(names), figsize=(11, 4.5), dpi=150, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, name in zip(axes, names):
        for fr in codec.FRAMINGS:
            sel = _finite(rows, signal=name, transform="dft", framing=fr)
            ax.plot([r["coding_kbit_per_s"] for r in sel], [r["snr_db"] for r in sel], "-o",
                    color=COLORS[fr], lw=2, ms=5, label=LABELS[fr])
        ax.set_xscale("log")
        ax.set_title(name)
        ax.set_xlabel("Coding cost (kbit/s: indices + values + block headers)")
        _style(ax)
    axes[0].set_ylabel("SNR (dB)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Fair comparison at equal coding cost: 50% overlap has ~2x more blocks, "
                 "so each per-block fraction costs ~2x more bits\n" + note, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def _plot_dft_vs_dct(rows, names, note, path):
    names = list(names)
    fig, axes = plt.subplots(1, len(names), figsize=(11, 4.5), dpi=150, sharey=True)
    axes = np.atleast_1d(axes)
    for ax, name in zip(axes, names):
        for tr in ("dft", "dct"):
            sel = _finite(rows, signal=name, transform=tr, framing="rect")
            ax.plot([r["coding_kbit_per_s"] for r in sel], [r["snr_db"] for r in sel], "-o",
                    color=COLORS[tr], lw=2, ms=5, label=LABELS[tr] + " (no overlap)")
        ax.set_xscale("log")
        ax.set_title(name)
        ax.set_xlabel("Coding cost (kbit/s)")
        _style(ax)
    axes[0].set_ylabel("SNR (dB)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("OPTIONAL: DFT vs DCT at equal coding cost\n" + note, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def _plot_blocking(x, fs, y_rect, y_ola, name, p, note, path):
    n = codec.BLOCK
    edges = np.arange(n, len(x), n)
    if len(edges) == 0:
        return
    # choose the block edge where the no-overlap error jumps the most
    e = y_rect - x
    jumps = np.abs(e[edges] - e[edges - 1])
    c = int(edges[int(np.argmax(jumps))])
    a, b = max(0, c - 160), min(len(x), c + 160)
    t = (np.arange(a, b) - c) / fs * 1000
    fig, axes = plt.subplots(3, 1, figsize=(8, 7), dpi=150, sharex=True)
    for ax, y, fr in ((axes[0], y_rect, "rect"), (axes[1], y_ola, "sqrthann50")):
        ax.plot(t, x[a:b], color="#9c9c9c", lw=2, label="original")
        ax.plot(t, y[a:b], color=COLORS[fr], lw=1.5, label="reconstructed: " + LABELS[fr])
        ax.legend(frameon=False, fontsize=8, loc="upper left")
        ax.set_ylabel("amplitude")
        _style(ax)
    axes[2].plot(t, (y_rect - x)[a:b], color=COLORS["rect"], lw=1.5, label="error, no overlap")
    axes[2].plot(t, (y_ola - x)[a:b], color=COLORS["sqrthann50"], lw=1.5, label="error, 50% overlap")
    axes[2].legend(frameon=False, fontsize=8, loc="upper left")
    axes[2].set_ylabel("error")
    axes[2].set_xlabel(f"time relative to the block edge at sample {c} (ms)")
    _style(axes[2])
    for ax in axes:
        ax.axvline(0, color="#666666", ls="--", lw=1)
    fig.suptitle(f"Blocking at a block edge, {name}, {p * 100:.0f}% of coefficients kept per block\n"
                 + note, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
