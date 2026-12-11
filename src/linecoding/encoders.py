"""Digital line coding level encoders and scheme registry (FR-03..FR-09).

Conventions follow ``docs/ALGORITHMS.md`` §2:
- NRZ-L: ``0 -> -A``, ``1 -> +A``.
- NRZ-I: initial state ``-A``; toggle at bit start on ``1``, hold on ``0``.
- Manchester (IEEE polarity): ``0 -> (+A, -A)``, ``1 -> (-A, +A)``.
- Differential Manchester: initial previous end level ``-A``; invert at bit start
  on ``0``, hold at bit start on ``1``, always invert at bit midpoint.
- 2B1Q (Gray mapping, MSB-first): ``00 -> -3A``, ``01 -> -A``, ``11 -> +A``, ``10 -> +3A``.
- 8B6T: IEEE Std 802.3 Clause 23 / Annex 23A 100BASE-T4 data codebook (MSB-first
  octets, leftmost ternary symbol first, initial running disparity ``D = 0``).
- MLT-3: cycle ``[0, +A, 0, -A]`` starting at index ``0`` (``0 V``); advance modulo 4
  before emitting on ``1``, hold on ``0``.
"""

from __future__ import annotations

import csv
import functools
import io
import re
from collections.abc import Callable, Mapping
from importlib import resources
from types import MappingProxyType

import numpy as np
from numpy.typing import ArrayLike, NDArray

from linecoding.bitstream import pad_bits_right
from linecoding.models import (
    DEFAULT_AMPLITUDE_V,
    CodebookUnavailableError,
    LevelEncodingResult,
    LineCodingScheme,
    get_scheme_spec,
    parse_scheme,
    validate_positive_finite,
)

LevelEncoderFn = Callable[[NDArray[np.uint8], float], NDArray[np.float64]]

_EXPECTED_8B6T_HEADER: tuple[str, ...] = ("byte_hex", "s0", "s1", "s2", "s3", "s4", "s5")
_VALID_TRIT_TOKENS: Mapping[str, int] = {"-1": -1, "0": 0, "1": 1, "+1": 1}
_HEX_BYTE_RE = re.compile(r"^[0-9A-Fa-f]{2}$")
_MSB_OCTET_WEIGHTS = np.array([128, 64, 32, 16, 8, 4, 2, 1], dtype=np.int64)


def parse_8b6t_codebook_csv(csv_text: str) -> NDArray[np.int8]:
    """Parse and validate a 256-entry IEEE 802.3 100BASE-T4 8B6T CSV table.

    Args:
        csv_text: CSV string with header ``byte_hex,s0,s1,s2,s3,s4,s5``.

    Returns:
        Read-only ``(256, 6)`` ``np.int8`` lookup array indexed by byte value ``0..255``.

    Raises:
        ValueError: If header, row count, byte keys, ternary values, canonical weights
            (must be ``0`` or ``+1``), or codeword uniqueness invariants fail.
    """
    if not isinstance(csv_text, str) or not csv_text.strip():
        raise ValueError("8B6T codebook CSV text is empty.")

    reader = csv.reader(io.StringIO(csv_text))
    try:
        header = [col.strip() for col in next(reader)]
    except StopIteration as exc:
        raise ValueError("8B6T codebook CSV is missing header row.") from exc

    if tuple(header) != _EXPECTED_8B6T_HEADER:
        raise ValueError(
            f"Invalid 8B6T CSV header {header!r}; expected {list(_EXPECTED_8B6T_HEADER)!r}."
        )

    table = np.zeros((256, 6), dtype=np.int8)
    seen_bytes: set[int] = set()
    seen_codewords: dict[tuple[int, ...], int] = {}

    for line_no, raw_row in enumerate(reader, start=2):
        if not raw_row or all(not cell.strip() for cell in raw_row):
            continue
        if len(raw_row) != 7:
            raise ValueError(
                f"Invalid column count ({len(raw_row)}) on line {line_no} of 8B6T CSV."
            )

        hex_token = raw_row[0].strip()
        if not _HEX_BYTE_RE.match(hex_token):
            raise ValueError(f"Invalid byte_hex key {hex_token!r} on line {line_no}.")
        byte_val = int(hex_token, 16)
        if byte_val in seen_bytes:
            raise ValueError(f"Duplicate byte_hex key {byte_val:02X} on line {line_no}.")

        trits: list[int] = []
        for col_idx, cell in enumerate(raw_row[1:]):
            tok = cell.strip()
            if tok not in _VALID_TRIT_TOKENS:
                raise ValueError(
                    f"Invalid ternary symbol {cell!r} for byte {byte_val:02X} s{col_idx}."
                )
            trits.append(_VALID_TRIT_TOKENS[tok])

        weight = sum(trits)
        if weight not in (0, 1):
            raise ValueError(
                f"Invalid canonical weight {weight} for byte {byte_val:02X}; "
                "IEEE 802.3 Annex 23A data codewords must have weight 0 or +1."
            )

        canonical_tuple = tuple(trits)
        if canonical_tuple in seen_codewords:
            prev = seen_codewords[canonical_tuple]
            raise ValueError(
                f"Invalid 8B6T codebook: duplicate canonical codeword between "
                f"bytes {prev:02X} and {byte_val:02X}."
            )
        seen_codewords[canonical_tuple] = byte_val

        if weight == 1:
            neg_tuple = tuple(-v for v in trits)
            if neg_tuple in seen_codewords:
                prev = seen_codewords[neg_tuple]
                raise ValueError(
                    f"Invalid 8B6T codebook: duplicate negated codeword collision between "
                    f"bytes {prev:02X} and {byte_val:02X}."
                )
            seen_codewords[neg_tuple] = byte_val

        seen_bytes.add(byte_val)
        table[byte_val, :] = trits

    if len(seen_bytes) != 256:
        raise ValueError(
            f"8B6T codebook must contain all 256 byte entries (00..FF), found {len(seen_bytes)}."
        )

    table.setflags(write=False)
    return table


@functools.lru_cache(maxsize=1)
def load_8b6t_codebook() -> NDArray[np.int8]:
    """Load and cache the packaged verified IEEE 802.3 100BASE-T4 8B6T codebook."""
    try:
        csv_resource = resources.files("linecoding").joinpath("data", "codebook_8b6t.csv")
        csv_text = csv_resource.read_text(encoding="utf-8")
    except (FileNotFoundError, ModuleNotFoundError, OSError) as exc:
        raise CodebookUnavailableError(
            "Packaged 8B6T codebook resource 'linecoding/data/codebook_8b6t.csv' is unavailable."
        ) from exc

    try:
        return parse_8b6t_codebook_csv(csv_text)
    except ValueError as exc:
        raise CodebookUnavailableError(f"Packaged 8B6T codebook is invalid: {exc}") from exc


def _encode_nrz_l(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """NRZ-L: ``0 -> -A``, ``1 -> +A`` (V)."""
    return np.where(padded_bits == 1, amplitude_v, -amplitude_v).astype(np.float64, copy=False)


def _encode_nrz_i(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """NRZ-I: initial level ``-A``; toggle on ``1``, hold on ``0`` (V)."""
    toggle_parity = np.cumsum(padded_bits, dtype=np.int64) & 1
    return np.where(toggle_parity == 1, amplitude_v, -amplitude_v).astype(np.float64, copy=False)


def _encode_manchester(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """Manchester (IEEE-style): ``0 -> (+A, -A)``, ``1 -> (-A, +A)`` (V)."""
    first_half = np.where(padded_bits == 0, amplitude_v, -amplitude_v).astype(
        np.float64, copy=False
    )
    levels = np.empty(2 * padded_bits.size, dtype=np.float64)
    levels[0::2] = first_half
    levels[1::2] = -first_half
    return levels


def _encode_diff_manchester(
    padded_bits: NDArray[np.uint8],
    amplitude_v: float,
) -> NDArray[np.float64]:
    """Differential Manchester: initial end level ``-A``, boundary transition on ``0`` (V)."""
    end_parity = np.cumsum(padded_bits, dtype=np.int64) & 1
    second_half = np.where(end_parity == 1, amplitude_v, -amplitude_v).astype(
        np.float64, copy=False
    )
    levels = np.empty(2 * padded_bits.size, dtype=np.float64)
    levels[0::2] = -second_half
    levels[1::2] = second_half
    return levels


def _encode_2b1q(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """2B1Q (MSB-first Gray mapping): ``00->-3A, 01->-A, 11->+A, 10->+3A`` (V)."""
    dibits = padded_bits.reshape(-1, 2)
    index = (dibits[:, 0].astype(np.int64) << 1) | dibits[:, 1].astype(np.int64)
    lut = np.array([-3.0, -1.0, 3.0, 1.0], dtype=np.float64) * amplitude_v
    return lut[index]


def _encode_8b6t(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """8B6T (IEEE 802.3 Clause 23 / Annex 23A): MSB-first octets with DC-balance disparity (V)."""
    codebook = load_8b6t_codebook()
    octets = padded_bits.reshape(-1, 8).astype(np.int64, copy=False)
    byte_indices = octets @ _MSB_OCTET_WEIGHTS
    canonical = codebook[byte_indices]  # shape (num_groups, 6), values in {-1, 0, +1}

    # Clause 23.2.1.2.1 running disparity D starts at 0:
    # - weight 0 groups never change D and are emitted with +1 polarity.
    # - weight +1 groups alternate polarity (+1 on odd occurrence when D=0->1,
    #   -1 on even occurrence when D=1->0).
    group_weights = np.sum(canonical, axis=1, dtype=np.int64)
    positive_occurrence = np.cumsum(group_weights, dtype=np.int64)
    negate_mask = (group_weights == 1) & ((positive_occurrence & 1) == 0)
    group_scales = np.where(negate_mask, -amplitude_v, amplitude_v)

    return (canonical.astype(np.float64) * group_scales[:, None]).reshape(-1)


def _encode_mlt_3(padded_bits: NDArray[np.uint8], amplitude_v: float) -> NDArray[np.float64]:
    """MLT-3: cycle ``[0, +A, 0, -A]`` from index ``0``; advance on ``1``, hold on ``0`` (V)."""
    cycle = np.array([0.0, amplitude_v, 0.0, -amplitude_v], dtype=np.float64)
    state_idx = np.cumsum(padded_bits, dtype=np.int64) & 3
    return cycle[state_idx]


ENCODER_REGISTRY: Mapping[LineCodingScheme, LevelEncoderFn] = MappingProxyType(
    {
        LineCodingScheme.NRZ_L: _encode_nrz_l,
        LineCodingScheme.NRZ_I: _encode_nrz_i,
        LineCodingScheme.MANCHESTER: _encode_manchester,
        LineCodingScheme.DIFF_MANCHESTER: _encode_diff_manchester,
        LineCodingScheme.TWO_B_ONE_Q: _encode_2b1q,
        LineCodingScheme.EIGHT_B_SIX_T: _encode_8b6t,
        LineCodingScheme.MLT_3: _encode_mlt_3,
    }
)


def is_scheme_available(scheme: LineCodingScheme | str) -> bool:
    """Return True if ``scheme`` is operational (including verified 8B6T codebook check)."""
    resolved = parse_scheme(scheme)
    if resolved is LineCodingScheme.EIGHT_B_SIX_T:
        try:
            load_8b6t_codebook()
        except CodebookUnavailableError:
            return False
    return resolved in ENCODER_REGISTRY


def available_schemes(*, include_unavailable: bool = False) -> tuple[LineCodingScheme, ...]:
    """Return canonical tuple of line coding schemes."""
    if include_unavailable:
        return tuple(LineCodingScheme)
    return tuple(s for s in LineCodingScheme if is_scheme_available(s))


def encode_levels(
    bits: ArrayLike,
    scheme: LineCodingScheme | str,
    amplitude_v: float = DEFAULT_AMPLITUDE_V,
    *,
    pad_to_bits: int | None = None,
) -> LevelEncodingResult:
    """Encode a binary sequence into discrete chip/symbol voltage levels (V).

    Args:
        bits: 1-D binary sequence of ``0`` and ``1`` (length ``1..4096``).
        scheme: Target ``LineCodingScheme`` or canonical name.
        amplitude_v: Nominal positive voltage scale ``A`` in volts (V).
        pad_to_bits: Optional common right-padding multiple (must be divisible by
            the scheme's ``group_bits``; defaults to ``spec.group_bits``).

    Returns:
        Immutable ``LevelEncodingResult`` containing original/padded bits and levels in V.
    """
    resolved_scheme = parse_scheme(scheme)
    spec = get_scheme_spec(resolved_scheme)
    amp = validate_positive_finite(amplitude_v, "amplitude_v")

    if pad_to_bits is None:
        pad_multiple = spec.group_bits
    else:
        if isinstance(pad_to_bits, bool) or not isinstance(pad_to_bits, (int, np.integer)):
            raise TypeError(f"pad_to_bits must be an integer, got {type(pad_to_bits).__name__}.")
        pad_multiple = int(pad_to_bits)
        if pad_multiple < spec.group_bits or pad_multiple % spec.group_bits != 0:
            raise ValueError(
                f"pad_to_bits ({pad_multiple}) must be a positive multiple of "
                f"group_bits ({spec.group_bits}) for {resolved_scheme.value}."
            )

    orig_bits, padded_bits, pad_count = pad_bits_right(bits, pad_multiple)
    encoder_fn = ENCODER_REGISTRY[resolved_scheme]
    levels_v = encoder_fn(padded_bits, amp)

    return LevelEncodingResult(
        scheme=resolved_scheme,
        original_bits=orig_bits,
        padded_bits=padded_bits,
        pad_count=pad_count,
        levels_v=levels_v,
        group_bits=spec.group_bits,
        levels_per_group=spec.levels_per_group,
        amplitude_v=amp,
    )
