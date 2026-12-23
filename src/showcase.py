"""Export data for the live demo (showcase/) and the slides (presentation/).

Nothing here compresses sound on its own: every WAV, SNR value and
kept/discarded flag is taken from the CodecResult objects of the SAME
experiment run (src/experiment.py) and carries that run's run_id. The block
spectra are computed with the same codec functions (split_into_blocks,
forward, magnitude_rank) that the coder uses, and the export checks that the
highlighted "kept" set equals the coder's own keep-mask.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import codec
from .audio_io import write_wav

STOPS = [1.00, 0.50, 0.25, 0.10, 0.05, 0.01]
DB_FLOOR = -120.0
HOOK_FRACTION = 0.10
METHOD_FRACTION = 0.10


def _pct(p: float) -> str:
    return f"{p * 100:05.1f}".replace(".", "p")


def _round(a, nd=5):
    return [round(float(v), nd) for v in a]


def _snr_json(v: float):
    """JSON has no infinity: return (value or None, label)."""
    if np.isinf(v):
        return None, "infinite (error is exactly zero)"
    return round(float(v), 3), None


def _block_db(x: np.ndarray):
    hop, wa, _, front = codec.framing_params("rect")
    blocks, _ = codec.split_into_blocks(x, codec.BLOCK, hop, front)
    X = codec.forward(blocks * wa[None, :], "dft")
    mag = np.abs(X) / (codec.BLOCK / 2)  # full-scale sine -> 0 dB
    db = np.maximum(20 * np.log10(np.maximum(mag, 1e-30)), DB_FLOOR)
    return blocks, X, db, codec.magnitude_rank(X)


def _zoom(x, y_rect, y_ola, fs, center):
    half = int(min(600, max(80, round(0.010 * fs))))
    a, b = max(0, center - half), min(len(x), center + half)
    t = (np.arange(a, b) - center) / fs * 1000
    return {"center_sample": int(center), "center_s": round(center / fs, 4),
            "t_ms": _round(t, 3), "x": _round(x[a:b]), "y_rect": _round(y_rect[a:b]),
            "y_ola": _round(y_ola[a:b])}


def export(signals: dict, store: dict, rows: list, blocking_rows: list, run_id: str,
           synthetic: bool, note: str, tag: str, out_root: Path, blocking_fraction: float,
           seed: int) -> list[Path]:
    out = out_root / tag
    audio = out / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    for f in audio.glob("*.wav"):
        f.unlink()
    rng = np.random.default_rng(seed)
    kind = "SYNTHETIC" if synthetic else "REAL"
    data = {"run_id": run_id, "data": kind, "synthetic": synthetic, "note": note,
            "block_length": codec.BLOCK, "stops": STOPS, "db_floor": DB_FLOOR,
            "blocking_fraction": blocking_fraction, "signals": {}}

    for name, (fs, x) in signals.items():
        blocks, X, db, rank = _block_db(x)
        sig = {"fs": fs, "samples": len(x), "duration_s": round(len(x) / fs, 4),
               "n_blocks": int(len(blocks)), "freq_step_hz": fs / codec.BLOCK,
               "db10": (np.round(db * 10)).astype(int).tolist(),
               "rank": rank.astype(int).tolist(), "stops": {}}
        orig = audio / f"{kind}_{name}_original.wav"
        write_wav(orig, fs, x)
        sig["original_audio"] = f"audio/{orig.name}"

        for p in STOPS:
            r = store[(name, "dft", "rect", p)]
            nkeep = r.keep_mask.sum(axis=1)
            # the highlighted set in the demo must be exactly the coder's set
            assert np.array_equal(rank < nkeep[:, None], r.keep_mask)
            row = next(q for q in rows if q["signal"] == name and q["transform"] == "dft"
                       and q["framing"] == "rect" and q["requested_fraction"] == p)
            wav = audio / f"{kind}_{name}_dft_rect_keep{_pct(p)}pct.wav"
            clipped = write_wav(wav, fs, r.y)
            snr, snr_label = _snr_json(row["snr_db"])
            sig["stops"][f"{p:g}"] = {
                "requested_fraction": p, "actual_fraction": row["actual_fraction"],
                "snr_db": snr, "snr_label": snr_label,
                "coding_kbit_per_s": row["coding_kbit_per_s"],
                "compression_ratio_vs_pcm16": row["compression_ratio_vs_pcm16"],
                "nkeep": nkeep.astype(int).tolist(), "audio": f"audio/{wav.name}",
                "clipped_samples": clipped}

        sig["snr_curve"] = []
        for q in rows:
            if q["signal"] == name and q["transform"] == "dft" and q["framing"] == "rect":
                snr, lab = _snr_json(q["snr_db"])
                sig["snr_curve"].append({"requested_fraction": q["requested_fraction"],
                                         "actual_fraction": q["actual_fraction"],
                                         "snr_db": snr, "snr_label": lab})

        # ---- block boundary section --------------------------------------
        bp = blocking_fraction
        yr = store[(name, "dft", "rect", bp)].y
        yo = store[(name, "dft", "sqrthann50", bp)].y
        files = {}
        for key, y, fr in (("rect", yr, "rect"), ("overlap", yo, "sqrthann50")):
            w = audio / f"{kind}_{name}_BLOCKING_{fr}_keep{_pct(bp)}pct.wav"
            write_wav(w, fs, y)
            files[key] = f"audio/{w.name}"
        edges = np.arange(codec.BLOCK, len(x), codec.BLOCK)
        margin = int(1.0 * fs)  # leave >= 1 s of sound around the marked boundary
        inner = edges[(edges >= margin) & (edges <= len(x) - margin)]
        if len(inner):
            edges = inner
        zooms = {}
        if len(edges):
            e = yr - x
            jumps = np.abs(e[edges] - e[edges - 1])
            zooms["largest"] = _zoom(x, yr, yo, fs, int(edges[int(np.argmax(jumps))]))
            win = codec.BLOCK // 4
            level = np.array([np.sqrt(np.mean(x[max(0, c - win):c + win] ** 2)) for c in edges])
            active = level >= 0.25 * level.max() if level.max() > 0 else np.ones(len(edges), bool)
            cand = np.where(active)[0]
            med = np.median(jumps[cand])
            zooms["typical"] = _zoom(x, yr, yo, fs, int(edges[cand[np.argmin(np.abs(jumps[cand] - med))]]))
        sig["blocking"] = {
            "fraction": bp, "audio_rect": files["rect"], "audio_overlap": files["overlap"],
            "metrics": {q["framing"]: {"snr_db": q["snr_db"], "edge_jump_ratio": q["edge_jump_ratio"],
                                       "coding_kbit_per_s": q["coding_kbit_per_s"], "blocks": q["blocks"]}
                        for q in blocking_rows if q["signal"] == name},
            "zooms": zooms}

        # ---- one block for the method animation (slide 2) ------------------
        energy = (blocks**2).sum(axis=1)
        b = int(np.argmax(energy))
        rm = store[(name, "dft", "rect", METHOD_FRACTION)]
        start = b * codec.BLOCK
        y_block = np.zeros(codec.BLOCK)
        seg = rm.y[start:start + codec.BLOCK]
        y_block[:len(seg)] = seg
        sig["method_block"] = {"block": b, "fraction": METHOD_FRACTION,
                               "x": _round(blocks[b]), "y": _round(y_block)}
        data["signals"][name] = sig

    # ---- listening test result (real recordings only) ----------------------
    summary = Path(__file__).resolve().parents[1] / "listening_test" / "results_summary.json"
    if not synthetic and summary.exists():
        data["listening"] = json.loads(summary.read_text())

    # ---- hook: original vs 10 % in random order (answer stored here) ------
    hook_sig = "music" if "music" in signals else next(iter(signals))
    pair = [("original", data["signals"][hook_sig]["original_audio"]),
            ("10% kept", data["signals"][hook_sig]["stops"][f"{HOOK_FRACTION:g}"]["audio"])]
    if rng.random() < 0.5:
        pair.reverse()
    data["hook"] = {"signal": hook_sig, "fraction": HOOK_FRACTION,
                    "A": pair[0][1], "B": pair[1][1],
                    "answer": "A" if pair[0][0] != "original" else "B"}

    js = out / "data.js"
    payload = json.dumps(data, separators=(",", ":"))
    js.write_text(f"window.SHOWCASE_DATA = {payload};\n")
    (out / "data.json").write_text(payload)
    (out_root / "current.js").write_text(f'window.SHOWCASE_TAG = "{tag}";\n')
    return sorted(p for p in out.rglob("*") if p.is_file())
