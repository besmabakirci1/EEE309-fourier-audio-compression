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


def _dft_rect_rows():
    rows = csv.DictReader(open(ROOT / "results/metrics/demo/snr_measurements.csv"))
    return {(r["signal"], float(r["requested_fraction"])): float(r["snr_db"]) for r in rows
            if r["transform"] == "dft" and r["framing"] == "rect"}


def test_second_guess_answer_matches_csv():
    snr = _dft_rect_rows()
    fracs = sorted(p for (_, p) in snr if p < 1)
    assert all(snr[("music", p)] < snr[("speech", p)] for p in fracs)  # "every keep rate"
    assert f"from {fracs[0] * 100:.0f} % to {fracs[-1] * 100:.0f} %" in README
    sec = _section("**Second guess.**", "</details>")
    assert "which had the larger reconstruction" in sec and "**Music.**" in sec
    for p in (0.05, 0.1, 0.5):
        line = next(l for l in sec.splitlines() if l.startswith(f"| {p * 100:.0f} % |"))
        cells = [c.strip() for c in line.strip("|").split("|")]
        for name, (c_snr, c_err) in (("speech", cells[1:3]), ("music", cells[3:5])):
            s = snr[(name, p)]
            assert c_snr == f"{s:.1f} dB", line
            err = 100 * 10 ** (-s / 10)
            assert abs(float(c_err.rstrip(" %")) - err) <= 0.5 * 10 ** -(len(c_err.split(".")[1]) - 2), line


def test_video_is_built_from_the_committed_clips():
    from src.audio_io import sha256_of
    info = json.loads((ROOT / "docs/video/which_clip_is_compressed.json").read_text())
    video = ROOT / "docs/video" / info["video"]
    assert info["run_id"] == MANIFEST["run_id"]
    assert sha256_of(video) == info["sha256"]
    for key, h in info["source_clips_sha256"].items():
        assert MANIFEST["outputs"][key] == h == sha256_of(ROOT / "results" / key)
    # the README links no video until the upload; never a repo-relative video link
    assert ".mp4)" not in README and "<video" not in README


def test_task_table_matches_team_todo():
    table = _section("## 3. Pick a team task", "\n---\n")
    assert "Comment on an issue to claim it" in table
    rows = [l for l in table.splitlines() if re.search(r"\| \[#\d\]", l)]
    assert [re.search(r"#(\d)", l).group(1) for l in rows] == list("12345")
    assert all("Ready to start" in l for l in rows[:2])
    assert not any("Ready to start" in l for l in rows[2:])
    todo = README[README.index("## Team TODO"):]
    for n in "12345":
        assert f"[#{n}](https://github.com/besmabakirci1/eee309-fourier-audio-compression/issues/{n})" in todo
