"""Sample geometry, timing, padding, and resource-cap tests (FR-10)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from linecoding.bitstream import parse_bits
from linecoding.models import ALLOWED_SAMPLES_PER_BIT, LineCodingScheme
from linecoding.waveform import encode

ALL_SCHEMES: tuple[LineCodingScheme, ...] = tuple(LineCodingScheme)


@pytest.mark.parametrize(
    ("scheme", "expected_sps", "expected_levels"),
    [
        (LineCodingScheme.NRZ_L, 60, 8),
        (LineCodingScheme.NRZ_I, 60, 8),
        (LineCodingScheme.MANCHESTER, 30, 16),
        (LineCodingScheme.DIFF_MANCHESTER, 30, 16),
        (LineCodingScheme.TWO_B_ONE_Q, 120, 4),
        (LineCodingScheme.EIGHT_B_SIX_T, 80, 6),
        (LineCodingScheme.MLT_3, 60, 8),
    ],
)
def test_8_bit_sample_geometry_across_all_schemes(
    scheme: LineCodingScheme,
    expected_sps: int,
    expected_levels: int,
) -> None:
    bits = parse_bits("10110010")
    sig = encode(bits, scheme, bit_rate=1000.0, amplitude_v=1.0, samples_per_bit=60)

    assert sig.sample_rate_hz == 60_000.0
    assert sig.n_samples == 480
    assert sig.n_levels == expected_levels
    assert sig.samples_per_symbol == expected_sps
    assert math.isclose(sig.duration_s, 0.008, rel_tol=1e-12, abs_tol=1e-15)
    assert math.isclose(sig.original_duration_s, 0.008, rel_tol=1e-12, abs_tol=1e-15)

    # Time axis starts at 0 and has step 1/Fs with NO extra FFT endpoint sample
    assert sig.time_s[0] == 0.0
    np.testing.assert_allclose(
        sig.time_s,
        np.arange(480, dtype=np.float64) / 60_000.0,
        rtol=1e-12,
        atol=1e-15,
    )
    assert math.isclose(sig.time_s[-1], 479.0 / 60_000.0, rel_tol=1e-12, abs_tol=1e-15)

    # Waveform equals exact piecewise-constant repetition of levels_v
    np.testing.assert_allclose(
        sig.samples_v,
        np.repeat(sig.levels_v, expected_sps),
        rtol=1e-12,
        atol=1e-15,
    )


@pytest.mark.parametrize("spb", ALLOWED_SAMPLES_PER_BIT)
def test_all_allowed_samples_per_bit_and_odd_2b1q_padding(spb: int) -> None:
    bits = parse_bits("101100101")  # 9 bits -> pads to 10 bits for 2B1Q
    sig = encode(
        bits, LineCodingScheme.TWO_B_ONE_Q, bit_rate=2000.0, amplitude_v=1.5, samples_per_bit=spb
    )
    assert sig.pad_count == 1
    assert sig.padded_bits.size == 10
    assert sig.n_levels == 5
    assert sig.samples_per_symbol == 2 * spb
    assert sig.n_samples == 10 * spb
    assert math.isclose(sig.original_duration_s, 9.0 / 2000.0, rel_tol=1e-12)
    assert math.isclose(sig.duration_s, 10.0 / 2000.0, rel_tol=1e-12)


def test_explicit_common_padding_to_8_bits_aligns_duration() -> None:
    bits = parse_bits("101100101")  # 9 bits -> pads to 16 bits when pad_to_bits=8
    durations = []
    for scheme in ALL_SCHEMES:
        sig = encode(
            bits,
            scheme,
            bit_rate=1000.0,
            amplitude_v=1.0,
            samples_per_bit=60,
            pad_to_bits=8,
        )
        assert sig.pad_count == 7
        assert sig.padded_bits.size == 16
        assert sig.n_samples == 960
        durations.append(sig.duration_s)
    assert all(math.isclose(d, 0.016, rel_tol=1e-12) for d in durations)


def test_sample_cap_and_invalid_settings_rejected_before_allocation() -> None:
    max_bits = np.ones(4096, dtype=np.uint8)
    # 4096 * 180 = 737280 > 600000 max samples
    with pytest.raises(ValueError, match="600000"):
        encode(
            max_bits, LineCodingScheme.NRZ_L, bit_rate=1000.0, amplitude_v=1.0, samples_per_bit=180
        )

    for bad_rate in (0.0, -100.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            encode([1, 0], LineCodingScheme.NRZ_L, bit_rate=bad_rate)

    for bad_amp in (0.0, -1.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            encode([1, 0], LineCodingScheme.NRZ_L, amplitude_v=bad_amp)

    for bad_spb in (0, -6, 25, 50):
        with pytest.raises(ValueError):
            encode([1, 0], LineCodingScheme.NRZ_L, samples_per_bit=bad_spb)
