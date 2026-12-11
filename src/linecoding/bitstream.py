"""Binary input parsing, padding, and reproducible bitstream generation (FR-01, FR-02)."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from linecoding.models import (
    DEFAULT_RUN_LENGTH,
    DEFAULT_SEED,
    MAX_BITS,
    MIN_BITS,
    BitPatternMode,
    validate_bit_array,
    validate_bit_length,
    validate_run_length,
    validate_seed,
)

_ASCII_WHITESPACE_TABLE = str.maketrans("", "", " \t\n\r\v\f")


def parse_bits(text: str) -> NDArray[np.uint8]:
    """Parse an ASCII binary string containing ``'0'``, ``'1'``, and ASCII whitespace.

    Args:
        text: User-supplied binary string (whitespace ignored).

    Returns:
        Read-only 1-D ``np.uint8`` array of ``0`` and ``1`` values (length ``1..4096``).

    Raises:
        TypeError: If ``text`` is not a ``str``.
        ValueError: If ``text`` is empty after stripping ASCII whitespace, contains
            any non-binary or non-ASCII character (such as full-width digits), or
            exceeds ``MAX_BITS`` (4096).
    """
    if not isinstance(text, str):
        raise TypeError(f"text must be a str, got {type(text).__name__}.")

    compact = text.translate(_ASCII_WHITESPACE_TABLE)
    if not compact:
        raise ValueError("Binary input is empty; enter at least one '0' or '1'.")
    if len(compact) > MAX_BITS:
        raise ValueError(
            f"Binary input length ({len(compact)}) exceeds maximum of {MAX_BITS} bits."
        )

    invalid_chars = set(compact) - {"0", "1"}
    if invalid_chars:
        sample = ", ".join(repr(ch) for ch in sorted(invalid_chars)[:4])
        raise ValueError(
            f"Binary input must contain only ASCII '0', '1', and whitespace; "
            f"found invalid character(s): {sample}."
        )

    raw_bytes = np.frombuffer(compact.encode("ascii"), dtype=np.uint8)
    out = np.array(raw_bytes - ord("0"), dtype=np.uint8, copy=True)
    out.setflags(write=False)
    return out


def generate_bits(
    mode: BitPatternMode | str,
    length: int,
    *,
    seed: int = DEFAULT_SEED,
    run_length: int = DEFAULT_RUN_LENGTH,
) -> NDArray[np.uint8]:
    """Generate a deterministic 1-D ``uint8`` bitstream using an isolated local RNG.

    Args:
        mode: Generator pattern mode (``random``, ``all_zeros``, ``all_ones``,
            ``alternating``, or ``long_runs``).
        length: Number of bits to generate (``1..4096``).
        seed: Non-negative integer seed in ``0..2**32 - 1`` used for ``random`` mode.
        run_length: Consecutive zero/one block length ``L`` for ``long_runs`` mode
            (``1 <= L <= length``).

    Returns:
        Read-only 1-D ``np.uint8`` array of length ``length``.
    """
    if isinstance(mode, BitPatternMode):
        resolved_mode = mode
    elif isinstance(mode, str):
        try:
            resolved_mode = BitPatternMode(mode)
        except ValueError as exc:
            valid = ", ".join(m.value for m in BitPatternMode)
            raise ValueError(f"Unknown generator mode {mode!r}. Valid modes: {valid}.") from exc
    else:
        raise TypeError(f"mode must be BitPatternMode or str, got {type(mode).__name__}.")

    n = validate_bit_length(length)
    s = validate_seed(seed)

    if isinstance(run_length, bool) or not isinstance(run_length, (int, np.integer)):
        raise TypeError(f"run_length must be an integer, got {type(run_length).__name__}.")
    if int(run_length) < MIN_BITS:
        raise ValueError(f"run_length must be >= 1, got {run_length}.")

    if resolved_mode is BitPatternMode.RANDOM:
        rng = np.random.default_rng(s)
        out = rng.integers(0, 2, size=n, dtype=np.uint8)
    elif resolved_mode is BitPatternMode.ALL_ZEROS:
        out = np.zeros(n, dtype=np.uint8)
    elif resolved_mode is BitPatternMode.ALL_ONES:
        out = np.ones(n, dtype=np.uint8)
    elif resolved_mode is BitPatternMode.ALTERNATING:
        out = np.zeros(n, dtype=np.uint8)
        out[1::2] = 1
    elif resolved_mode is BitPatternMode.LONG_RUNS:
        run = validate_run_length(int(run_length), n)
        cycle = np.concatenate((np.zeros(run, dtype=np.uint8), np.ones(run, dtype=np.uint8)))
        repeats = (n + cycle.size - 1) // cycle.size
        out = np.tile(cycle, repeats)[:n].astype(np.uint8, copy=True)
    else:  # pragma: no cover - exhaustive enum guard
        raise ValueError(f"Unsupported mode: {resolved_mode}")

    out.setflags(write=False)
    return out


def pad_bits_right(
    bits: ArrayLike,
    multiple: int,
) -> tuple[NDArray[np.uint8], NDArray[np.uint8], int]:
    """Right-pad a validated bit sequence with zeros to a positive integer multiple.

    Args:
        bits: Input 1-D binary sequence (length ``1..4096``).
        multiple: Target group size multiple (e.g., ``1``, ``2``, or ``8``).

    Returns:
        Tuple ``(original_bits, padded_bits, pad_count)`` where arrays are read-only
        ``np.uint8`` arrays and ``pad_count`` is the number of appended zeros.
    """
    if isinstance(multiple, bool) or not isinstance(multiple, (int, np.integer)):
        raise TypeError(f"multiple must be an integer, got {type(multiple).__name__}.")
    m = int(multiple)
    if m < 1 or m > MAX_BITS:
        raise ValueError(f"multiple must be between 1 and {MAX_BITS}, got {m}.")

    orig = validate_bit_array(bits, max_length=MAX_BITS, name="bits")
    remainder = orig.size % m
    pad_count = 0 if remainder == 0 else (m - remainder)
    if pad_count == 0:
        return orig, orig, 0

    if orig.size + pad_count > MAX_BITS:
        raise ValueError(
            f"Right-padding {orig.size} bits to multiple of {m} exceeds MAX_BITS ({MAX_BITS})."
        )

    padded = np.concatenate((orig, np.zeros(pad_count, dtype=np.uint8)))
    padded.setflags(write=False)
    return orig, padded, pad_count
