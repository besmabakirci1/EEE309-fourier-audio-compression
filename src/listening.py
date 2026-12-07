"""Blind listening test: make coded stimuli, and score the answers.

Design (simple "same / different" test against a known reference):
* For each signal (speech, music) the listener has a reference clip (the
  original) and several coded clips. Each coded clip is either the original
  again (a "catch" trial, to measure false alarms) or a version that keeps a
  given fraction of DFT coefficients (no overlap).
* Clip names are random codes, so the listener cannot know the condition.
  The answer key is written to listening_test/private/ (never shared with
  listeners, git-ignored).
* Listener answers: heard_difference = yes/no, confidence 1-5.
* Score: detection rate per fraction. Threshold definition used in this
  project: the LARGEST kept fraction at which at least half of the answers
  say "different". The catch-trial false-alarm rate is reported next to it.
"""

from __future__ import annotations

import csv
import secrets
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from . import codec
from .audio_io import write_wav

TEST_FRACTIONS = [0.02, 0.05, 0.10, 0.20, 0.30, 0.50]
CATCH_TRIALS_PER_SIGNAL = 2
CLIP_SECONDS = 5.0
FORM_COLUMNS = ["participant_id", "trial", "clip_code", "compare_with_reference",
                "heard_difference_yes_no", "confidence_1_to_5", "comment"]


def prepare(signals: dict, out_dir: Path, synthetic: bool, n_forms: int = 10) -> dict:
    """Write stimuli, one randomised form per participant, and the private key."""
    rng = np.random.default_rng(secrets.randbits(64))
    session = datetime.now().strftime("%Y%m%d-%H%M%S")
    stim = out_dir / "stimuli" / session
    private = out_dir / "private"
    stim.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    tag = "SYNTHETIC_" if synthetic else ""

    used, key_rows = set(), []

    def new_code():
        while True:
            c = f"{rng.choice(list('BCDFGHJKMNPQRSTVWXZ'))}{rng.integers(100, 1000)}"
            if c not in used:
                used.add(c)
                return c

    for name, (fs, x) in signals.items():
        x = x[: int(CLIP_SECONDS * fs)]
        write_wav(stim / f"{tag}REFERENCE_{name}.wav", fs, x)
        conds = [("catch", 1.0)] * CATCH_TRIALS_PER_SIGNAL + [("coded", p) for p in TEST_FRACTIONS]
        for kind, p in conds:
            code = new_code()
            y = x if kind == "catch" else codec.compress(x, p, "dft", "rect").y
            write_wav(stim / f"{tag}clip_{code}.wav", fs, y)
            key_rows.append({"session": session, "clip_code": code, "signal": name,
                             "condition": kind, "requested_fraction": p,
                             "synthetic": synthetic})

    key_path = private / f"answer_key_{session}.csv"
    with open(key_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(key_rows[0].keys()))
        w.writeheader()
        w.writerows(key_rows)

    forms = out_dir / "stimuli" / session / "forms"
    forms.mkdir(exist_ok=True)
    for i in range(1, n_forms + 1):
        order = rng.permutation(len(key_rows))
        with open(forms / f"form_P{i:02d}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FORM_COLUMNS)
            for t, j in enumerate(order, 1):
                k = key_rows[j]
                w.writerow([f"P{i:02d}", t, k["clip_code"], f"{tag}REFERENCE_{k['signal']}.wav",
                            "", "", ""])
    return {"session": session, "stimuli": stim, "key": key_path, "forms": forms,
            "n_clips": len(key_rows)}


def score(key_path: Path, response_paths: list[Path]) -> tuple[list[dict], dict]:
    """Return (per-condition rows, thresholds per signal)."""
    key = {}
    with open(key_path) as f:
        for r in csv.DictReader(f):
            key[r["clip_code"]] = r
    counts = defaultdict(lambda: [0, 0])  # (signal, condition, fraction) -> [yes, total]
    for rp in response_paths:
        with open(rp) as f:
            for r in csv.DictReader(f):
                ans = r["heard_difference_yes_no"].strip().lower()
                if ans not in ("yes", "no", "y", "n"):
                    continue  # unanswered row
                k = key.get(r["clip_code"].strip())
                if k is None:
                    raise ValueError(f"{rp}: unknown clip code {r['clip_code']!r}")
                c = counts[(k["signal"], k["condition"], float(k["requested_fraction"]))]
                c[0] += ans.startswith("y")
                c[1] += 1
    rows = []
    for (sig, cond, p), (yes, n) in sorted(counts.items()):
        rows.append({"signal": sig, "condition": cond, "requested_fraction": p,
                     "answers": n, "said_different": yes, "detection_rate": round(yes / n, 3)})
    thresholds = {}
    for sig in sorted({r["signal"] for r in rows}):
        coded = [r for r in rows if r["signal"] == sig and r["condition"] == "coded"]
        heard = [r["requested_fraction"] for r in coded if r["detection_rate"] >= 0.5]
        catch = [r for r in rows if r["signal"] == sig and r["condition"] == "catch"]
        thresholds[sig] = {
            "largest_fraction_heard_by_half": max(heard) if heard else None,
            "false_alarm_rate": catch[0]["detection_rate"] if catch else None,
        }
    return rows, thresholds
