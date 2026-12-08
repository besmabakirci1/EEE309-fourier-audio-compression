"""The README is an interactive experiment: its clips, revealed answer and SNR
values must all belong to the committed demo run (results/metrics/demo)."""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text()
MANIFEST = json.loads((ROOT / "results/metrics/demo/run_manifest.json").read_text())


def _section(start, end):
    a = README.index(start)
    return README[a:README.index(end, a)]


def test_readme_uses_the_committed_run():
    ids = set(re.findall(r"run `([0-9TZ]+-[0-9a-f]{6})`", README))
    assert ids == {MANIFEST["run_id"]}


def test_linked_files_exist_and_belong_to_the_run():
    from src.audio_io import sha256_of
    links = re.findall(r"\]\((results/[^)]+)\)", README)
    assert links
    for rel in links:
        path = ROOT / rel
        assert path.is_file(), rel
        key = rel[len("results/"):]
        if key in MANIFEST["outputs"]:
            assert sha256_of(path) == MANIFEST["outputs"][key], rel
        else:
            assert key == "metrics/demo/run_manifest.json", rel


def test_quiz_is_neutral_and_answer_matches_manifest():
    q = MANIFEST["readme"]["quiz"]
    top = README[:README.index("<details>")]
    assert "[Listen to Clip A](results/listen/demo/clip_A.wav)" in top
    assert "[Listen to Clip B](results/listen/demo/clip_B.wav)" in top
    answer = _section("Reveal the answer", "</details>")
    assert f"Clip {q['compressed_clip']} is the compressed one" in answer
    assert f"{q['excerpt_kept_coeffs']} of {q['excerpt_total_coeffs']} = " \
           f"{q['excerpt_actual_fraction'] * 100:.2f} %" in answer
    assert f"{q['excerpt_snr_db']:.1f} dB" in answer
    assert "SYNTHETIC" in answer
    a, b = (ROOT / "results/listen/demo/clip_A.wav"), (ROOT / "results/listen/demo/clip_B.wav")
    assert a.stat().st_size == b.stat().st_size  # nothing to guess from


def test_comparison_tables_match_csv():
    rows = list(csv.DictReader(open(ROOT / "results/metrics/demo/snr_measurements.csv")))
    for name, title in (("speech", "<b>Speech</b>"), ("music", "<b>Music</b>")):
        sec = _section(title, "</details>")
        for p in (0.05, 0.1, 0.5):
            r = next(r for r in rows if r["signal"] == name and r["transform"] == "dft"
                     and r["framing"] == "rect" and float(r["requested_fraction"]) == p)
            line = next(l for l in sec.splitlines()
                        if f"SYNTHETIC_{name}_dft_rect_keep{p * 100:05.1f}".replace(".", "p") in l)
            assert f"actual {float(r['actual_fraction']) * 100:.2f} %" in line, line
            assert f"**{float(r['snr_db']):.1f} dB**" in line, line
