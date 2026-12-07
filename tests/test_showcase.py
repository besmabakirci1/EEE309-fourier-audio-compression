"""The live demo / slides must show exactly what the experiment produced."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import codec, experiment, showcase  # noqa: E402


def test_showcase_export_matches_experiment(tmp_path):
    fs = 8000
    rng = np.random.default_rng(1)
    t = np.arange(int(3.2 * fs)) / fs
    sigs = {"speech": (fs, 0.3 * np.sin(2 * np.pi * 220 * t) + 0.01 * rng.standard_normal(len(t))),
            "music": (fs, 0.2 * np.sin(2 * np.pi * 330 * t) + 0.2 * np.sin(2 * np.pi * 523 * t))}
    m = experiment.run(sigs, "t", tmp_path / "results", synthetic=True, include_dct=False,
                       showcase_dir=tmp_path / "showcase" / "data", seed=1)
    d = json.loads((tmp_path / "showcase/data/t/data.json").read_text())
    assert d["run_id"] == m["run_id"]
    assert (tmp_path / "showcase/data/current.js").read_text().strip() == 'window.SHOWCASE_TAG = "t";'
    rows = list(__import__("csv").DictReader(open(tmp_path / "results/metrics/t/snr_measurements.csv")))
    for name, (_, x) in sigs.items():
        s = d["signals"][name]
        # keys are written the way JavaScript prints numbers ("1", "0.5", "0.1")
        assert set(s["stops"]) == {f"{p:g}" for p in showcase.STOPS}
        for key, st in s["stops"].items():
            assert (tmp_path / "showcase/data/t" / st["audio"]).exists()
            r = codec.compress(x, float(key))
            assert st["nkeep"] == r.keep_mask.sum(axis=1).tolist()
            rank = np.array(s["rank"])
            assert np.array_equal(rank < np.array(st["nkeep"])[:, None], r.keep_mask)
            row = next(q for q in rows if q["signal"] == name and q["framing"] == "rect"
                       and float(q["requested_fraction"]) == float(key))
            assert st["actual_fraction"] == float(row["actual_fraction"])
            if st["snr_db"] is not None:
                assert abs(st["snr_db"] - float(row["snr_db"])) < 1e-3
        z = s["blocking"]["zooms"]["largest"]
        assert 1.0 <= z["center_s"] <= s["duration_s"] - 1.0   # >= 1 s of sound around it
        assert len(z["x"]) == len(z["y_rect"]) == len(z["y_ola"])
    assert d["hook"]["answer"] in ("A", "B")
