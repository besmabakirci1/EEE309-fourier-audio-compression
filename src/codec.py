"""Block transform coding: keep the largest coefficients of each block.

Definitions used everywhere in this project
-------------------------------------------
* Block length N = 1024 samples (the value required by the project brief).
* K = number of transform coefficients kept in one block, out of N.
  For the DFT, the N-point DFT of a real block has N complex coefficients
  X[0..N-1]. X[k] and X[N-k] are complex conjugates, so they are always kept
  or dropped together and a kept pair counts as 2 towards K. X[0] (DC) and
  X[N/2] (Nyquist) are real and count as 1 each. Hence K = N means "keep
  everything".
  For the (optional) DCT-II, there are N real coefficients and each counts 1.
* Requested fraction p: the user asks for K_target = round(p * N) per block.
* Actual fraction: because a conjugate pair costs 2, the kept count can be
  one below K_target. We always store the actual fraction
  (kept coefficients / total coefficients over all blocks) next to p.
* Selection: coefficients are ranked by magnitude |X[k]| and the longest
  prefix of that ranking whose cost fits into K_target is kept.

Framing options
---------------
* "rect"        non-overlapping blocks (hop N), no window. Required method.
* "sqrthann50"  50 % overlap (hop N/2), sqrt-Hann analysis AND synthesis
                window. Their product is a periodic Hann window, whose copies
                shifted by N/2 sum to exactly one (COLA), so the chain is
                perfect-reconstruction when nothing is discarded. The synthesis
                window also fades the coding error to zero at block edges.
* "hann50"      50 % overlap, periodic Hann analysis window only (the literal
                hint in the brief). Perfect reconstruction as well, but the
                coding error is not faded at block edges.

Overlap-add output is divided by the summed window product (the overlap-add
normalisation), which is 1 everywhere inside the signal for these windows; the
division makes the reconstruction exact also if a non-COLA window is tried.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import scipy.fft

BLOCK = 1024
FRAMINGS = ("rect", "sqrthann50", "hann50")
TRANSFORMS = ("dft", "dct")


# --------------------------------------------------------------------------
# Windows and framing
# --------------------------------------------------------------------------
def periodic_hann(n: int) -> np.ndarray:
    """Periodic Hann window: w[n] = 0.5 - 0.5 cos(2 pi n / N). Copies shifted
    by N/2 sum to exactly 1."""
    return 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)


def framing_params(framing: str, n: int = BLOCK):
    """Return (hop, analysis_window, synthesis_window, front_pad)."""
    if framing == "rect":
        return n, np.ones(n), np.ones(n), 0
    if framing == "sqrthann50":
        w = np.sqrt(periodic_hann(n))
        return n // 2, w, w, n // 2
    if framing == "hann50":
        return n // 2, periodic_hann(n), np.ones(n), n // 2
    raise ValueError(f"unknown framing {framing!r}; choose from {FRAMINGS}")


def split_into_blocks(x: np.ndarray, n: int, hop: int, front_pad: int):
    """Zero-pad x and cut it into blocks of n samples with the given hop.

    Returns (blocks [B, n], padded_signal). For overlapping framings the signal
    is padded by `front_pad` zeros on both sides so that every original sample
    is covered by two blocks. The last, incomplete block is zero-padded.
    """
    xp = np.concatenate([np.zeros(front_pad), x, np.zeros(front_pad)])
    if len(xp) <= n:
        n_blocks = 1
    else:
        n_blocks = int(np.ceil((len(xp) - n) / hop)) + 1
    total = (n_blocks - 1) * hop + n
    xp = np.concatenate([xp, np.zeros(total - len(xp))])
    idx = np.arange(n)[None, :] + hop * np.arange(n_blocks)[:, None]
    return xp[idx], xp


def overlap_add(blocks: np.ndarray, hop: int, total: int) -> np.ndarray:
    y = np.zeros(total)
    n = blocks.shape[1]
    for b, blk in enumerate(blocks):
        y[b * hop : b * hop + n] += blk
    return y


# --------------------------------------------------------------------------
# Transforms
# --------------------------------------------------------------------------
def coefficient_costs(transform: str, n: int = BLOCK) -> np.ndarray:
    """How many of the N coefficients each stored position represents.

    DFT: positions are rfft bins 0..N/2. Bin 0 and bin N/2 represent one real
    coefficient; bins 1..N/2-1 represent a conjugate pair (2 coefficients).
    DCT: N positions, one coefficient each.
    """
    if transform == "dft":
        c = np.full(n // 2 + 1, 2, dtype=int)
        c[0] = 1
        if n % 2 == 0:
            c[-1] = 1
        return c
    if transform == "dct":
        return np.ones(n, dtype=int)
    raise ValueError(f"unknown transform {transform!r}; choose from {TRANSFORMS}")


def forward(blocks: np.ndarray, transform: str) -> np.ndarray:
    if transform == "dft":
        return np.fft.rfft(blocks, axis=1)
    return scipy.fft.dct(blocks, type=2, norm="ortho", axis=1)


def inverse(coeffs: np.ndarray, transform: str, n: int = BLOCK) -> np.ndarray:
    if transform == "dft":
        return np.fft.irfft(coeffs, n=n, axis=1)
    return scipy.fft.idct(coeffs, type=2, norm="ortho", axis=1)


def coefficient_energy(coeffs: np.ndarray, transform: str, n: int = BLOCK) -> np.ndarray:
    """Time-domain energy carried by each stored position (Parseval).

    DFT (numpy convention, no 1/N in the forward transform):
        sum |x[n]|^2 = (1/N) sum_{k=0}^{N-1} |X[k]|^2,
    and a conjugate pair contributes 2 |X[k]|^2 / N.
    Orthonormal DCT: sum |x[n]|^2 = sum c[k]^2.
    """
    if transform == "dft":
        return coefficient_costs("dft", n)[None, :] * np.abs(coeffs) ** 2 / n
    return coeffs**2


def magnitude_order(coeffs: np.ndarray) -> np.ndarray:
    """Positions of each block sorted from largest to smallest |coefficient|
    (stable, so ties keep the lower frequency first)."""
    return np.argsort(-np.abs(coeffs), axis=1, kind="stable")


def magnitude_rank(coeffs: np.ndarray) -> np.ndarray:
    """rank[b, k] = 0 for the largest coefficient of block b, 1 for the next...
    The kept set of `select_largest` is always {k : rank < number kept}."""
    order = magnitude_order(coeffs)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(order.shape[1])[None, :], axis=1)
    return rank


def select_largest(coeffs: np.ndarray, k_target: int, transform: str, n: int = BLOCK) -> np.ndarray:
    """Boolean mask of kept positions, per block, with at most k_target
    coefficients kept per block (conjugate pairs count 2)."""
    costs = coefficient_costs(transform, n)
    order = magnitude_order(coeffs)
    cum = np.cumsum(costs[order], axis=1)
    keep_sorted = cum <= k_target
    mask = np.zeros(coeffs.shape, dtype=bool)
    np.put_along_axis(mask, order, keep_sorted, axis=1)
    return mask


# --------------------------------------------------------------------------
# Full coder / decoder
# --------------------------------------------------------------------------
@dataclass
class CostModel:
    """Bits needed to store the kept coefficients (no entropy coding).

    value_bits: bits per stored real number (real part, imaginary part, or
    DCT value). The reconstruction itself is NOT quantised; this is an
    accounting model of what a simple file format would need.
    """

    value_bits: int = 16

    def per_block_bits(self, transform: str, n: int = BLOCK):
        positions = len(coefficient_costs(transform, n))
        index_bits = int(np.ceil(np.log2(positions)))
        header_bits = int(np.ceil(np.log2(positions + 1)))  # how many are kept
        return index_bits, header_bits


@dataclass
class CodecResult:
    y: np.ndarray                 # reconstruction, same length as input
    transform: str
    framing: str
    requested_fraction: float
    k_target: int                 # per block
    n_blocks: int
    kept_coeffs: int              # over all blocks
    total_coeffs: int             # n_blocks * N
    stored_indices: int           # number of stored positions (indices)
    stored_values: int            # number of stored real numbers
    index_bits: int
    header_bits: int
    value_bits: int
    parseval_predicted_error: float | None  # only for "rect"
    padded_error_energy: float | None       # only for "rect": error over all padded blocks
    blocks_kept: np.ndarray = field(repr=False)
    keep_mask: np.ndarray = field(repr=False, default=None)  # [blocks, positions]

    @property
    def actual_fraction(self) -> float:
        return self.kept_coeffs / self.total_coeffs

    @property
    def total_bits(self) -> int:
        return (
            self.n_blocks * self.header_bits
            + self.stored_indices * self.index_bits
            + self.stored_values * self.value_bits
        )


def compress(
    x: np.ndarray,
    fraction: float,
    transform: str = "dft",
    framing: str = "rect",
    n: int = BLOCK,
    cost: CostModel | None = None,
) -> CodecResult:
    """Keep the largest round(fraction*n) coefficients of every block and
    reconstruct. Output has exactly len(x) samples."""
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("fraction must be in [0, 1]")
    cost = cost or CostModel()
    x = np.asarray(x, dtype=np.float64)
    hop, wa, ws, front = framing_params(framing, n)
    blocks, xp = split_into_blocks(x, n, hop, front)
    coeffs = forward(blocks * wa[None, :], transform)
    k_target = int(round(fraction * n))
    mask = select_largest(coeffs, k_target, transform, n)
    kept = np.where(mask, coeffs, 0)

    rec_blocks = inverse(kept, transform, n) * ws[None, :]
    total = len(xp)
    y_padded = overlap_add(rec_blocks, hop, total)
    norm = overlap_add(np.tile(wa * ws, (len(blocks), 1)), hop, total)
    good = norm > 1e-12
    y_padded[good] /= norm[good]
    y_padded[~good] = 0.0
    y = y_padded[front : front + len(x)]

    costs = coefficient_costs(transform, n)
    kept_per_block = (mask * costs[None, :]).sum(axis=1)
    n_positions = int(mask.sum())
    if transform == "dft":
        real_only = np.zeros(mask.shape[1], dtype=bool)
        real_only[0] = True
        if n % 2 == 0:
            real_only[-1] = True
        n_values = int((mask * np.where(real_only, 1, 2)[None, :]).sum())
    else:
        n_values = n_positions

    predicted = None
    if framing == "rect":
        discarded = coefficient_energy(np.where(mask, 0, coeffs), transform, n)
        predicted = float(discarded.sum())
    index_bits, header_bits = cost.per_block_bits(transform, n)
    return CodecResult(
        y=y,
        transform=transform,
        framing=framing,
        requested_fraction=float(fraction),
        k_target=k_target,
        n_blocks=len(blocks),
        kept_coeffs=int(kept_per_block.sum()),
        total_coeffs=len(blocks) * n,
        stored_indices=n_positions,
        stored_values=n_values,
        index_bits=index_bits,
        header_bits=header_bits,
        value_bits=cost.value_bits,
        parseval_predicted_error=predicted,
        # For overlapping framings the padded edges are covered by one window
        # only, so an error measured there says nothing; report it for "rect".
        padded_error_energy=float(np.sum((xp - y_padded) ** 2)) if framing == "rect" else None,
        blocks_kept=kept_per_block,
        keep_mask=mask,
    )


# --------------------------------------------------------------------------
# Quality measures
# --------------------------------------------------------------------------
def snr_db(x: np.ndarray, y: np.ndarray) -> float:
    """10 log10(signal energy / error energy).

    Returns +inf for a perfect reconstruction and nan for a silent input
    (SNR is undefined when there is no signal)."""
    sig = float(np.sum(np.asarray(x) ** 2))
    err = float(np.sum((np.asarray(x) - np.asarray(y)) ** 2))
    if sig == 0.0:
        return float("nan")
    if err == 0.0:
        return float("inf")
    return 10.0 * np.log10(sig / err)


def edge_jump_ratio(x: np.ndarray, y: np.ndarray, hop: int, front_pad: int = 0) -> float:
    """How much larger the sample-to-sample jump of the error is at block
    edges than elsewhere. About 1 means no visible blocking; much larger than
    1 means the error 'steps' at block edges."""
    e = np.asarray(y) - np.asarray(x)
    d = np.abs(np.diff(e))  # d[i] = |e[i+1] - e[i]|
    edges = np.arange(hop - front_pad, len(e), hop)
    edges = edges[(edges >= 1) & (edges < len(e))]
    if len(edges) == 0:
        return float("nan")
    at_edge = d[edges - 1]
    others = np.delete(d, edges - 1)
    if others.mean() == 0:
        return float("nan")
    return float(at_edge.mean() / others.mean())
