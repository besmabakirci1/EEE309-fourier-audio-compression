"""Checks that the coding chain does what the report claims.

Run with:  python -m pytest
"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import codec, listening  # noqa: E402
from src.audio_io import read_wav, write_wav  # noqa: E402

N = codec.BLOCK
rng = np.random.default_rng(0)


def noise(n):
    return rng.standard_normal(n) * 0.3


# ---- 1. keeping every coefficient gives the input back -----------------------
@pytest.mark.parametrize("transform", codec.TRANSFORMS)
@pytest.mark.parametrize("framing", codec.FRAMINGS)
def test_full_retention_is_lossless(transform, framing):
    x = noise(5 * N + 137)
    r = codec.compress(x, 1.0, transform, framing)
    assert len(r.y) == len(x)
    assert np.max(np.abs(r.y - x)) < 1e-10
    assert r.actual_fraction == 1.0


# ---- 2. Parseval: error energy == energy of discarded coefficients --------------
@pytest.mark.parametrize("transform", codec.TRANSFORMS)
@pytest.mark.parametrize("p", [0.01, 0.05, 0.3, 0.77])
def test_parseval_error_energy(transform, p):
    x = noise(4 * N + 300)
    r = codec.compress(x, p, transform, "rect")
    assert r.parseval_predicted_error == pytest.approx(r.padded_error_energy, rel=1e-9)
    # error inside the real signal can only be <= the padded total
    assert np.sum((x - r.y) ** 2) <= r.padded_error_energy * (1 + 1e-12)


def test_parseval_single_block_by_hand():
    x = noise(N)
    X = np.fft.fft(x)
    assert np.sum(x**2) == pytest.approx(np.sum(np.abs(X) ** 2) / N)


# ---- 3. conjugate pairs, DC, Nyquist and K bookkeeping --------------------------
def test_output_is_real_and_pairs_kept_together():
    x = noise(N)
    r = codec.compress(x, 0.1, "dft", "rect")
    assert np.isrealobj(r.y)
    # the full-length DFT of the output must have conjugate-symmetric support
    Y = np.fft.fft(r.y)
    nz = np.abs(Y) > 1e-9
    assert np.array_equal(nz[1:], nz[1:][::-1])
    assert nz.sum() <= r.k_target


def test_dc_and_nyquist_cost_one():
    costs = codec.coefficient_costs("dft", N)
    assert costs[0] == 1 and costs[-1] == 1 and costs.sum() == N
    # a block that is only DC + Nyquist needs K = 2 to be exact
    n = np.arange(N)
    x = 0.4 + 0.2 * (-1.0) ** n
    r = codec.compress(x, 2 / N, "dft", "rect")
    assert np.allclose(r.y, x)
    assert r.kept_coeffs == 2
    assert r.stored_values == 2  # both are real numbers


def test_single_sinusoid_needs_one_pair():
    n = np.arange(4 * N)
    x = np.cos(2 * np.pi * 37 * n / N)  # exactly on bin 37 of every block
    r = codec.compress(x, 2 / N, "dft", "rect")
    assert np.allclose(r.y, x, atol=1e-9)
    assert r.stored_indices == 4 and r.stored_values == 8  # index + re + im per block


def test_actual_fraction_never_exceeds_request():
    x = noise(3 * N)
    for p in [0.001, 0.0015, 0.01, 0.333, 0.5]:
        r = codec.compress(x, p, "dft", "rect")
        assert all(k <= r.k_target for k in r.blocks_kept)
        assert r.k_target - 1 <= min(r.blocks_kept)  # at most one below (pair rounding)


def test_more_coefficients_never_hurt_snr():
    x = noise(6 * N)
    snrs = [codec.snr_db(x, codec.compress(x, p, "dft", "rect").y) for p in [0.02, 0.1, 0.4, 0.8]]
    assert snrs == sorted(snrs)


# ---- 4. silent input and short / incomplete last block --------------------------
@pytest.mark.parametrize("framing", codec.FRAMINGS)
def test_silent_signal(framing):
    x = np.zeros(3 * N + 10)
    r = codec.compress(x, 0.1, "dft", framing)
    assert np.all(r.y == 0) and len(r.y) == len(x)
    assert np.isnan(codec.snr_db(x, r.y))


@pytest.mark.parametrize("length", [1, 100, N - 1, N, N + 1, 3 * N + 500])
@pytest.mark.parametrize("framing", codec.FRAMINGS)
def test_incomplete_last_block_and_length(length, framing):
    x = noise(length)
    r = codec.compress(x, 1.0, "dft", framing)
    assert len(r.y) == length
    assert np.allclose(r.y, x, atol=1e-10)
    r = codec.compress(x, 0.1, "dft", framing)
    assert len(r.y) == length and np.all(np.isfinite(r.y))


def test_block_count_rect():
    assert codec.compress(noise(3 * N), 0.5).n_blocks == 3
    assert codec.compress(noise(3 * N + 1), 0.5).n_blocks == 4


# ---- 5. overlap-add ------------------------------------------------------------
@pytest.mark.parametrize("framing", ["sqrthann50", "hann50"])
def test_overlap_windows_sum_to_one(framing):
    hop, wa, ws, _ = codec.framing_params(framing)
    prod = wa * ws
    assert hop == N // 2
    assert np.allclose(prod[:hop] + prod[hop:], 1.0)


def test_overlap_reduces_blocking():
    t = np.arange(8 * N) / 16000
    x = np.sin(2 * np.pi * 440 * t) * (1 + 0.5 * np.sin(2 * np.pi * 3 * t)) + 0.01 * noise(len(t))
    jumps = {}
    for fr in ("rect", "sqrthann50"):
        hop, _, _, front = codec.framing_params(fr)
        y = codec.compress(x, 0.03, "dft", fr).y
        jumps[fr] = codec.edge_jump_ratio(x, y, hop, front)
    assert jumps["sqrthann50"] < jumps["rect"]


def test_overlap_doubles_block_count_and_cost():
    x = noise(20 * N)
    a = codec.compress(x, 0.1, "dft", "rect")
    b = codec.compress(x, 0.1, "dft", "sqrthann50")
    assert b.n_blocks == 2 * a.n_blocks + 1
    assert 1.9 < b.total_bits / a.total_bits < 2.2


def test_cost_model_counts_index_and_values():
    x = noise(2 * N)
    r = codec.compress(x, 0.1, "dft", "rect")
    assert r.index_bits == 10  # 513 positions
    expected = r.n_blocks * r.header_bits + r.stored_indices * 10 + r.stored_values * 16
    assert r.total_bits == expected


# ---- 6. WAV input/output ----------------------------------------------------------
def test_wav_roundtrip_and_stereo(tmp_path):
    from scipy.io import wavfile
    x = 0.5 * np.sin(np.linspace(0, 100, 5000))
    write_wav(tmp_path / "a.wav", 8000, x)
    fs, y = read_wav(tmp_path / "a.wav")
    assert fs == 8000 and np.max(np.abs(y - x)) < 1e-4
    st = (np.stack([x, -x * 0], axis=1) * 32767).astype(np.int16)
    wavfile.write(tmp_path / "s.wav", 8000, st)
    _, m = read_wav(tmp_path / "s.wav")
    assert m.ndim == 1 and np.allclose(m, x / 2, atol=1e-4)
    with pytest.raises(ValueError):
        read_wav(tmp_path / "a.m4a")


# ---- 7. listening-test scoring (made-up FIXTURE answers, not real data) ------------
def test_listening_score(tmp_path):
    key = tmp_path / "key.csv"
    key.write_text("session,clip_code,signal,condition,requested_fraction,synthetic\n"
                   "s,A1,speech,catch,1.0,True\ns,A2,speech,coded,0.05,True\n"
                   "s,A3,speech,coded,0.5,True\n")
    resp = tmp_path / "r.csv"
    head = ",".join(listening.FORM_COLUMNS) + "\n"
    resp.write_text(head + "P1,1,A1,ref,no,3,\nP1,2,A2,ref,yes,5,\nP1,3,A3,ref,no,2,\n"
                    "P2,1,A1,ref,yes,1,\nP2,2,A2,ref,yes,4,\nP2,3,A3,ref,,,\n")
    rows, thr = listening.score(key, [resp])
    assert thr["speech"]["largest_fraction_heard_by_half"] == 0.05
    assert thr["speech"]["false_alarm_rate"] == 0.5
    assert sum(r["answers"] for r in rows) == 5  # the empty answer is skipped
