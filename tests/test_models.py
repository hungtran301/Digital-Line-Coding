"""Foundation and data-contract tests for Phase P0."""

from __future__ import annotations

import math

import matplotlib
import numpy as np
import pytest

import linecoding
from linecoding.models import (
    ALLOWED_SAMPLES_PER_BIT,
    DEFAULT_AMPLITUDE_V,
    DEFAULT_BIT_RATE_BPS,
    DEFAULT_BITSTRING,
    DEFAULT_SAMPLES_PER_BIT,
    DEFAULT_SEED,
    MAX_BITS,
    MAX_GENERATED_SAMPLES,
    MAX_SEED,
    SCHEME_SPECS,
    BaselineResult,
    BitPatternMode,
    BitSourceMode,
    ClockDesyncResult,
    ClockSource,
    CodebookUnavailableError,
    DCMetrics,
    EncodedSignal,
    LevelEncodingResult,
    LineCodingScheme,
    PsdWindow,
    SimulationConfig,
    get_scheme_spec,
    parse_scheme,
    validate_bit_array,
    validate_bit_length,
    validate_positive_finite,
    validate_run_length,
    validate_sample_budget,
    validate_samples_per_bit,
    validate_seed,
)


def test_package_metadata_and_headless_matplotlib_backend() -> None:
    assert linecoding.__version__ == "1.0.0"
    assert matplotlib.get_backend().lower() == "agg"


def test_all_seven_line_coding_schemes_and_timing_ratios() -> None:
    expected = {
        LineCodingScheme.NRZ_L: (1, 1, 60, (-1, 1)),
        LineCodingScheme.NRZ_I: (1, 1, 60, (-1, 1)),
        LineCodingScheme.MANCHESTER: (1, 2, 30, (-1, 1)),
        LineCodingScheme.DIFF_MANCHESTER: (1, 2, 30, (-1, 1)),
        LineCodingScheme.TWO_B_ONE_Q: (2, 1, 120, (-3, -1, 1, 3)),
        LineCodingScheme.EIGHT_B_SIX_T: (8, 6, 80, (-1, 0, 1)),
        LineCodingScheme.MLT_3: (1, 1, 60, (-1, 0, 1)),
    }
    assert set(LineCodingScheme) == set(expected)
    assert set(SCHEME_SPECS) == set(expected)

    for scheme, (group_bits, levels_per_group, sps_at_60, multipliers) in expected.items():
        spec = get_scheme_spec(scheme)
        assert spec.group_bits == group_bits
        assert spec.levels_per_group == levels_per_group
        assert spec.samples_per_symbol(60) == sps_at_60
        assert spec.level_multipliers == multipliers
        for spb in ALLOWED_SAMPLES_PER_BIT:
            sps = spec.samples_per_symbol(spb)
            assert sps * levels_per_group == spb * group_bits

        levels = spec.legal_levels_v(2.0)
        np.testing.assert_allclose(levels, 2.0 * np.array(multipliers, dtype=np.float64))
        assert not levels.flags.writeable

    with pytest.raises(TypeError):
        SCHEME_SPECS[LineCodingScheme.NRZ_L] = get_scheme_spec("NRZ-L")  # type: ignore[index]


def test_parse_scheme_and_padded_bit_length() -> None:
    assert parse_scheme("NRZ-L") is LineCodingScheme.NRZ_L
    assert parse_scheme(LineCodingScheme.EIGHT_B_SIX_T) is LineCodingScheme.EIGHT_B_SIX_T

    for bad in ("", "nrz-l", "AMI", "4B5B", 123):
        with pytest.raises((ValueError, TypeError)):
            parse_scheme(bad)  # type: ignore[arg-type]

    assert get_scheme_spec(LineCodingScheme.TWO_B_ONE_Q).padded_bit_length(1) == 2
    assert get_scheme_spec(LineCodingScheme.TWO_B_ONE_Q).padded_bit_length(8) == 8
    assert get_scheme_spec(LineCodingScheme.EIGHT_B_SIX_T).padded_bit_length(1) == 8
    assert get_scheme_spec(LineCodingScheme.EIGHT_B_SIX_T).padded_bit_length(9) == 16
    assert get_scheme_spec(LineCodingScheme.NRZ_L).padded_bit_length(9) == 9


def test_bit_array_and_generator_parameter_validation() -> None:
    raw = np.array([1, 0, 1, 1], dtype=np.int64)
    validated = validate_bit_array(raw)
    assert validated.dtype == np.uint8
    assert not validated.flags.writeable
    raw[0] = 0
    np.testing.assert_array_equal(validated, np.array([1, 0, 1, 1], dtype=np.uint8))

    for invalid_bits in (
        [],
        [0, 2],
        [-1, 1],
        [0.0, 1.0],
        [True, False],
        [[0, 1]],
        "1010",
        np.zeros(MAX_BITS + 1, dtype=np.uint8),
    ):
        with pytest.raises((ValueError, TypeError)):
            validate_bit_array(invalid_bits)  # type: ignore[arg-type]

    assert validate_bit_length(1) == 1
    assert validate_bit_length(MAX_BITS) == MAX_BITS
    for bad_len in (0, -5, MAX_BITS + 1, True, 8.0):
        with pytest.raises((ValueError, TypeError)):
            validate_bit_length(bad_len)  # type: ignore[arg-type]

    assert validate_seed(0) == 0
    assert validate_seed(MAX_SEED) == MAX_SEED
    for bad_seed in (-1, MAX_SEED + 1, False, 1.5):
        with pytest.raises((ValueError, TypeError)):
            validate_seed(bad_seed)  # type: ignore[arg-type]

    assert validate_run_length(8, 16) == 8
    for bad_run in (0, -1, 17, True):
        with pytest.raises((ValueError, TypeError)):
            validate_run_length(bad_run, 16)  # type: ignore[arg-type]


def test_numeric_and_sample_budget_validators() -> None:
    assert validate_positive_finite(1000, "bit_rate") == 1000.0
    for bad_num in (0.0, -1.0, math.nan, math.inf, -math.inf, True):
        with pytest.raises((ValueError, TypeError)):
            validate_positive_finite(bad_num, "bit_rate")  # type: ignore[arg-type]

    assert validate_samples_per_bit(60, strict_choices=True) == 60
    assert validate_samples_per_bit(180, strict_choices=False) == 180
    with pytest.raises(ValueError):
        validate_samples_per_bit(180, strict_choices=True)
    for bad_spb in (0, -6, 25, 35, True):
        with pytest.raises((ValueError, TypeError)):
            validate_samples_per_bit(bad_spb)  # type: ignore[arg-type]

    assert validate_sample_budget(4096, 120) == 491_520
    assert validate_sample_budget(5000, 120) == MAX_GENERATED_SAMPLES
    with pytest.raises(ValueError, match="600000"):
        validate_sample_budget(4096, 180)


def test_encoded_signal_immutability_and_derived_properties() -> None:
    orig = np.array([1, 0, 1], dtype=np.uint8)
    padded = np.array([1, 0, 1, 0], dtype=np.uint8)
    levels = np.array([3.0, 3.0], dtype=np.float64)
    sps = 120
    samples = np.repeat(levels, sps)
    fs = 60_000.0
    time_s = np.arange(samples.size, dtype=np.float64) / fs

    level_res = LevelEncodingResult(
        scheme=LineCodingScheme.TWO_B_ONE_Q,
        original_bits=orig,
        padded_bits=padded,
        pad_count=1,
        levels_v=levels,
        group_bits=2,
        levels_per_group=1,
        amplitude_v=1.0,
    )
    assert not level_res.levels_v.flags.writeable

    sig = EncodedSignal(
        scheme=LineCodingScheme.TWO_B_ONE_Q,
        original_bits=orig,
        padded_bits=padded,
        pad_count=1,
        levels_v=levels,
        samples_v=samples,
        time_s=time_s,
        bit_rate=1000.0,
        samples_per_bit=60,
        sample_rate_hz=fs,
        samples_per_symbol=sps,
        symbol_duration_s=0.002,
        amplitude_v=1.0,
    )

    assert sig.n_samples == 240
    assert sig.n_levels == 2
    assert math.isclose(sig.duration_s, 0.004, rel_tol=1e-12)
    assert math.isclose(sig.original_duration_s, 0.003, rel_tol=1e-12)
    assert math.isclose(sig.bit_duration_s, 0.001, rel_tol=1e-12)
    assert math.isclose(sig.symbol_rate_baud, 500.0, rel_tol=1e-12)
    assert sig.transitions_count == 0
    assert sig.transitions_per_bit == 0.0

    for arr in (sig.original_bits, sig.padded_bits, sig.levels_v, sig.samples_v, sig.time_s):
        assert not arr.flags.writeable
        with pytest.raises(ValueError):
            arr[0] = 0

    # Inconsistent sample count must fail contract construction
    with pytest.raises(ValueError):
        EncodedSignal(
            scheme=LineCodingScheme.TWO_B_ONE_Q,
            original_bits=orig,
            padded_bits=padded,
            pad_count=1,
            levels_v=levels,
            samples_v=samples[:-1],
            time_s=time_s[:-1],
            bit_rate=1000.0,
            samples_per_bit=60,
            sample_rate_hz=fs,
            samples_per_symbol=sps,
            symbol_duration_s=0.002,
            amplitude_v=1.0,
        )


def test_analysis_and_channel_result_contracts() -> None:
    dc = DCMetrics(
        mean_v=-1.0,
        dc_power_v2=1.0,
        total_power_v2=1.0,
        dc_fraction=1.0,
        threshold=0.01,
        has_dc=True,
    )
    assert dc.has_dc is True

    baseline = BaselineResult(
        baseline_v=np.array([0.1, 0.2], dtype=np.float64),
        received_v=np.array([0.9, 0.8], dtype=np.float64),
        tau_over_tb=8.0,
        tau_s=0.008,
        alpha=0.99,
    )
    b_arr, y_arr = baseline
    assert not b_arr.flags.writeable
    assert not y_arr.flags.writeable

    clock = ClockDesyncResult(
        nominal_times_s=np.array([0.5, 1.5], dtype=np.float64),
        sample_times_s=np.array([0.5, 2.5], dtype=np.float64),
        valid_mask=np.array([True, False]),
        sample_indices=np.array([0, -1], dtype=np.int64),
        sampled_values_v=np.array([1.0, np.nan], dtype=np.float64),
        decided_levels_v=np.array([1.0, np.nan], dtype=np.float64),
        expected_levels_v=np.array([1.0, -1.0], dtype=np.float64),
        mismatch_mask=np.array([False, False]),
        slip_mask=np.array([False, False]),
        valid_count=1,
        invalid_count=1,
        mismatch_count=0,
        mismatch_rate=0.0,
        slip_count=0,
        ppm=0.0,
        phase_offset=0.0,
        nominal_period_s=1.0,
        receiver_period_s=1.0,
    )
    assert clock.valid_count == 1
    assert clock.invalid_count == 1
    assert not clock.valid_mask.flags.writeable


def test_simulation_config_defaults_and_bounds() -> None:
    cfg = SimulationConfig()
    assert cfg.bit_source is BitSourceMode.MANUAL
    assert cfg.manual_bits == DEFAULT_BITSTRING
    assert cfg.pattern_mode is BitPatternMode.RANDOM
    assert cfg.seed == DEFAULT_SEED
    assert cfg.bit_rate == DEFAULT_BIT_RATE_BPS
    assert cfg.amplitude_v == DEFAULT_AMPLITUDE_V
    assert cfg.samples_per_bit == DEFAULT_SAMPLES_PER_BIT
    assert cfg.psd_window is PsdWindow.BOXCAR
    assert cfg.clock_source is ClockSource.IDEAL

    short_random_cfg = SimulationConfig(
        bit_source=BitSourceMode.GENERATOR,
        pattern_mode=BitPatternMode.RANDOM,
        bit_length=4,
    )
    assert short_random_cfg.bit_length == 4
    with pytest.raises(ValueError):
        SimulationConfig(
            bit_source=BitSourceMode.GENERATOR,
            pattern_mode=BitPatternMode.LONG_RUNS,
            bit_length=4,
            run_length=8,
        )

    with pytest.raises(ValueError):
        SimulationConfig(bit_rate=5.0)
    with pytest.raises(ValueError):
        SimulationConfig(amplitude_v=10.0)
    with pytest.raises(ValueError):
        SimulationConfig(samples_per_bit=30)
    with pytest.raises(ValueError):
        SimulationConfig(tau_over_tb=0.1)
    with pytest.raises(ValueError):
        SimulationConfig(clock_ppm=60_000.0)
    with pytest.raises(ValueError):
        SimulationConfig(clock_phase=0.5)
    with pytest.raises(ValueError):
        SimulationConfig(dc_threshold=1.5)

    assert issubclass(CodebookUnavailableError, NotImplementedError)
