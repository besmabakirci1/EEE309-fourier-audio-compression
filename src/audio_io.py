"""Reading and writing WAV files.

Everything inside the project works on mono float64 signals in the range
[-1, 1]. This module converts to and from that representation.
"""

from __future__ import annotations

import hashlib
import warnings
from pathlib import Path

import numpy as np
from scipy.io import wavfile


def read_wav(path: str | Path, start_s: float = 0.0, duration_s: float | None = None):
    """Read a WAV file and return (fs, x) with x mono float64 in [-1, 1].

    Stereo files are averaged to mono. Integer PCM formats are scaled by their
    full-scale value. `start_s` / `duration_s` optionally cut out a section.
    """
    path = Path(path)
    if path.suffix.lower() != ".wav":
        raise ValueError(
            f"{path.name} is not a .wav file. Convert it first, for example on macOS:\n"
            f"  afconvert -f WAVE -d LEI16 '{path}' '{path.with_suffix('.wav')}'"
        )
    with warnings.catch_warnings():
        # macOS afconvert adds a harmless 'FLLR' padding chunk that SciPy skips
        warnings.simplefilter("ignore", wavfile.WavFileWarning)
        fs, data = wavfile.read(path)
    data = np.asarray(data)
    if data.dtype == np.uint8:  # 8-bit WAV is unsigned with offset 128
        x = (data.astype(np.float64) - 128.0) / 128.0
    elif np.issubdtype(data.dtype, np.integer):
        x = data.astype(np.float64) / float(np.iinfo(data.dtype).max + 1)
    else:
        x = data.astype(np.float64)
    if x.ndim == 2:  # (samples, channels) -> mono
        x = x.mean(axis=1)
    first = int(round(start_s * fs))
    last = len(x) if duration_s is None else first + int(round(duration_s * fs))
    x = x[first:last]
    if len(x) == 0:
        raise ValueError(f"{path.name}: the selected section is empty.")
    return int(fs), x


def write_wav(path: str | Path, fs: int, x: np.ndarray) -> int:
    """Write x as 16-bit PCM WAV. Returns the number of clipped samples."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = int(np.sum(np.abs(x) > 1.0))
    pcm = np.round(np.clip(x, -1.0, 32767 / 32768) * 32768).astype(np.int16)
    wavfile.write(path, fs, pcm)
    return clipped


def sha256_of(path: str | Path) -> str:
    """SHA-256 of a file, used to tie metrics to the exact input/output files."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
