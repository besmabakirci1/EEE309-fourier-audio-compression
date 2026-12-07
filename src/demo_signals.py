"""SYNTHETIC test signals, used only while real phone recordings are missing.

These are NOT recordings and NOT experimental results. They let the whole
pipeline run end to end. Every file made from them carries 'SYNTHETIC' in its
name.

* speech-like: a pulse train with gliding pitch (like the vocal folds) passed
  through three vowel-like resonances (formants), cut into "syllables" with
  short pauses, plus a little noise for consonant-like bursts.
* music-like: a sequence of piano-like notes and chords (harmonic partials
  with decaying envelopes) plus short noise "drum" hits.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import lfilter

DEMO_FS = 16000
DEMO_SECONDS = 6.0
DEMO_SEED = 309  # fixed seed -> the demo is exactly reproducible


def _resonator(x, f0, bw, fs):
    """Two-pole resonance at f0 Hz with bandwidth bw Hz."""
    r = np.exp(-np.pi * bw / fs)
    a = [1.0, -2 * r * np.cos(2 * np.pi * f0 / fs), r * r]
    return lfilter([1.0 - r], a, x)


def synthetic_speech(fs: int = DEMO_FS, seconds: float = DEMO_SECONDS, seed: int = DEMO_SEED):
    rng = np.random.default_rng(seed)
    n = int(fs * seconds)
    t = np.arange(n) / fs
    # pitch glides between ~100 and ~180 Hz like an intonation contour
    f0 = 140 + 40 * np.sin(2 * np.pi * 0.35 * t) + 10 * np.sin(2 * np.pi * 2.1 * t)
    phase = np.cumsum(f0 / fs)
    pulses = (np.diff(np.floor(phase), prepend=0) > 0).astype(float)
    vowels = [(730, 1090, 2440), (270, 2290, 3010), (300, 870, 2240), (530, 1840, 2480)]
    y = np.zeros(n)
    syl = int(0.32 * fs)
    gap = int(0.08 * fs)
    pos, v = 0, 0
    while pos < n:
        seg = slice(pos, min(pos + syl, n))
        # glottal-like source: pulse train with a -12 dB/octave tilt + breath noise
        src = lfilter([1.0], [1.0, -1.9, 0.9025], pulses[seg])
        src = src / (np.max(np.abs(src)) + 1e-12) + 0.003 * rng.standard_normal(seg.stop - seg.start)
        out = sum(_resonator(src, f, 80 + 0.05 * f, fs) * g
                  for f, g in zip(vowels[v % 4], (1.0, 0.6, 0.3)))
        m = seg.stop - seg.start
        env = np.sin(np.pi * np.arange(m) / m) ** 0.6
        y[seg] = out * env
        burst = min(int(0.03 * fs), n - seg.stop)  # consonant-like noise
        if burst > 0:
            y[seg.stop : seg.stop + burst] = 0.04 * rng.standard_normal(burst) * np.hanning(burst)
        pos += syl + gap
        v += 1
    y = y / np.max(np.abs(y)) * 0.7
    return y + 0.0005 * rng.standard_normal(n)  # background noise floor


def synthetic_music(fs: int = DEMO_FS, seconds: float = DEMO_SECONDS, seed: int = DEMO_SEED):
    rng = np.random.default_rng(seed + 1)
    n = int(fs * seconds)
    y = np.zeros(n)
    beat = 0.375  # seconds
    chords = [[261.63, 329.63, 392.00], [220.00, 261.63, 329.63],
              [174.61, 220.00, 261.63], [196.00, 246.94, 293.66]]
    melody = [523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25, 493.88]
    note_len = int(beat * fs)
    for i in range(int(seconds / beat)):
        start = i * note_len
        m = min(int(1.5 * beat * fs), n - start)
        if m <= 0:
            break
        tt = np.arange(m) / fs
        env = np.exp(-tt * 3.5) * (1 - np.exp(-tt * 400))
        freqs = [melody[i % len(melody)]]
        if i % 2 == 0:
            freqs += chords[(i // 4) % 4]
        for f in freqs:
            for h in range(1, 7):  # harmonic partials, slightly inharmonic
                fh = f * h * (1 + 0.0004 * h * h)
                if fh < fs / 2:
                    y[start : start + m] += env * np.sin(2 * np.pi * fh * tt) / h**1.3
        if i % 2 == 1:  # drum-like noise hit
            d = min(int(0.06 * fs), n - start)
            y[start : start + d] += 0.8 * rng.standard_normal(d) * np.exp(-np.arange(d) / (0.012 * fs))
    y += 0.002 * rng.standard_normal(n)
    return y / np.max(np.abs(y)) * 0.7
