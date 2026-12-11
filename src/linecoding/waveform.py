"""Shared time-domain sample and timestamp construction for line-coded signals (FR-10)."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike

from linecoding.bitstream import pad_bits_right
from linecoding.encoders import ENCODER_REGISTRY
from linecoding.models import (
    DEFAULT_AMPLITUDE_V,
    DEFAULT_BIT_RATE_BPS,
    DEFAULT_SAMPLES_PER_BIT,
    EncodedSignal,
    LevelEncodingResult,
    LineCodingScheme,
    get_scheme_spec,
    parse_scheme,
    validate_positive_finite,
    validate_sample_budget,
    validate_samples_per_bit,
)


def build_waveform(
    level_result: LevelEncodingResult,
    *,
    bit_rate: float = DEFAULT_BIT_RATE_BPS,
    samples_per_bit: int = DEFAULT_SAMPLES_PER_BIT,
) -> EncodedSignal:
    """Oversample a discrete ``LevelEncodingResult`` into a sampled ``EncodedSignal``.

    Args:
        level_result: Validated symbol/chip level sequence.
        bit_rate: Bit rate ``Rb`` in bit/s (positive finite).
        samples_per_bit: Integer samples per bit ``SPB`` (divisible by 6).

    Returns:
        Immutable ``EncodedSignal`` with ``samples_v`` in V and ``time_s`` in s.
    """
    if not isinstance(level_result, LevelEncodingResult):
        raise TypeError(
            f"level_result must be LevelEncodingResult, got {type(level_result).__name__}."
        )

    rb = validate_positive_finite(bit_rate, "bit_rate")
    spb = validate_samples_per_bit(samples_per_bit)
    total_samples = validate_sample_budget(level_result.padded_bits.size, spb)

    spec = get_scheme_spec(level_result.scheme)
    sps = spec.samples_per_symbol(spb)
    fs = rb * float(spb)
    symbol_duration_s = float(sps) / fs

    samples_v = np.repeat(level_result.levels_v, sps)
    time_s = np.arange(total_samples, dtype=np.float64) / fs

    return EncodedSignal(
        scheme=level_result.scheme,
        original_bits=level_result.original_bits,
        padded_bits=level_result.padded_bits,
        pad_count=level_result.pad_count,
        levels_v=level_result.levels_v,
        samples_v=samples_v,
        time_s=time_s,
        bit_rate=rb,
        samples_per_bit=spb,
        sample_rate_hz=fs,
        samples_per_symbol=sps,
        symbol_duration_s=symbol_duration_s,
        amplitude_v=level_result.amplitude_v,
    )


def encode(
    bits: ArrayLike,
    scheme: LineCodingScheme | str,
    *,
    bit_rate: float = DEFAULT_BIT_RATE_BPS,
    amplitude_v: float = DEFAULT_AMPLITUDE_V,
    samples_per_bit: int = DEFAULT_SAMPLES_PER_BIT,
    pad_to_bits: int | None = None,
) -> EncodedSignal:
    """Encode input bits and construct the sampled time-domain waveform in one step.

    Validates sample budget (``MAX_GENERATED_SAMPLES = 600000``) prior to waveform
    allocation so over-limit requests fail immediately without large memory usage.
    """
    resolved_scheme = parse_scheme(scheme)
    spec = get_scheme_spec(resolved_scheme)
    rb = validate_positive_finite(bit_rate, "bit_rate")
    amp = validate_positive_finite(amplitude_v, "amplitude_v")
    spb = validate_samples_per_bit(samples_per_bit)

    if pad_to_bits is None:
        target_multiple = spec.group_bits
    else:
        if isinstance(pad_to_bits, bool) or not isinstance(pad_to_bits, (int, np.integer)):
            raise TypeError(f"pad_to_bits must be an integer, got {type(pad_to_bits).__name__}.")
        target_multiple = int(pad_to_bits)
        if target_multiple < spec.group_bits or target_multiple % spec.group_bits != 0:
            raise ValueError(
                f"pad_to_bits ({target_multiple}) must be a positive multiple of "
                f"group_bits ({spec.group_bits}) for {resolved_scheme.value}."
            )

    orig_bits, padded_bits, pad_count = pad_bits_right(bits, target_multiple)
    validate_sample_budget(padded_bits.size, spb)

    levels_v = ENCODER_REGISTRY[resolved_scheme](padded_bits, amp)
    level_result = LevelEncodingResult(
        scheme=resolved_scheme,
        original_bits=orig_bits,
        padded_bits=padded_bits,
        pad_count=pad_count,
        levels_v=levels_v,
        group_bits=spec.group_bits,
        levels_per_group=spec.levels_per_group,
        amplitude_v=amp,
    )
    return build_waveform(level_result, bit_rate=rb, samples_per_bit=spb)
