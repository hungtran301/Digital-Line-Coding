"""Tests for causal RC baseline wandering and open-loop clock de-sync (FR-14, FR-15)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.channel import simulate_baseline, simulate_clock
from linecoding.models import LineCodingScheme
from linecoding.waveform import encode


def test_baseline_constant_step_response_matches_analytic_closed_form() -> None:
    sig = encode(
        generate_bits("all_ones", 32),
        LineCodingScheme.NRZ_L,
        bit_rate=1000.0,
        amplitude_v=2.5,
        samples_per_bit=60,
    )
    snapshot = sig.samples_v.copy()
    tau_over_tb = 8.0
    res = simulate_baseline(sig, tau_over_tb=tau_over_tb)

    # Analytical closed form: y[n] = A * alpha**(n + 1), b[n] = x[n] - y[n]
    tau_s = tau_over_tb / sig.bit_rate
    alpha = math.exp(-1.0 / (sig.sample_rate_hz * tau_s))
    n = np.arange(sig.n_samples, dtype=np.float64)
    expected_received = 2.5 * (alpha ** (n + 1.0))
    expected_baseline = sig.samples_v - expected_received

    np.testing.assert_allclose(res.received_v, expected_received, rtol=1e-11, atol=1e-12)
    np.testing.assert_allclose(res.baseline_v, expected_baseline, rtol=1e-11, atol=1e-12)
    np.testing.assert_allclose(
        res.baseline_v + res.received_v, sig.samples_v, rtol=1e-12, atol=1e-12
    )

    # Tuple unpacking and immutability
    b_unpacked, y_unpacked = res
    assert not b_unpacked.flags.writeable
    assert not y_unpacked.flags.writeable
    np.testing.assert_array_equal(sig.samples_v, snapshot)


def test_baseline_tau_monotonicity_zero_input_disabled_and_extreme_settings() -> None:
    sig = encode(generate_bits("all_ones", 16), LineCodingScheme.NRZ_L, amplitude_v=1.0)
    small_tau = simulate_baseline(sig, tau_over_tb=2.0)
    large_tau = simulate_baseline(sig, tau_over_tb=32.0)

    # Larger tau means slower baseline buildup and less output droop at the same sample
    assert float(large_tau.received_v[-1]) > float(small_tau.received_v[-1])
    assert float(large_tau.baseline_v[-1]) < float(small_tau.baseline_v[-1])

    # All-zero MLT-3 signal -> identically zero baseline and output
    sig_zero = encode(generate_bits("all_zeros", 16), LineCodingScheme.MLT_3, amplitude_v=1.0)
    zero_res = simulate_baseline(sig_zero, tau_over_tb=8.0)
    np.testing.assert_allclose(zero_res.baseline_v, 0.0, atol=1e-15)
    np.testing.assert_allclose(zero_res.received_v, 0.0, atol=1e-15)

    # Disabled flag passes input through with zero baseline
    disabled_res = simulate_baseline(sig, tau_over_tb=8.0, enabled=False)
    np.testing.assert_allclose(disabled_res.baseline_v, 0.0, atol=1e-15)
    np.testing.assert_allclose(disabled_res.received_v, sig.samples_v, rtol=1e-12, atol=1e-15)

    # Valid extreme tau/Tb values produce finite results without NaN/Inf
    for extreme_tau in (0.25, 128.0, 1e-3, 1e4):
        ext_res = simulate_baseline(sig, tau_over_tb=extreme_tau)
        assert np.all(np.isfinite(ext_res.baseline_v))
        assert np.all(np.isfinite(ext_res.received_v))


def test_baseline_long_run_nrzl_vs_manchester_end_offset_behavior() -> None:
    ones_64 = generate_bits("all_ones", 64)
    nrz_sig = encode(ones_64, LineCodingScheme.NRZ_L, amplitude_v=1.0, samples_per_bit=60)
    man_sig = encode(ones_64, LineCodingScheme.MANCHESTER, amplitude_v=1.0, samples_per_bit=60)

    nrz_base = simulate_baseline(nrz_sig, tau_over_tb=8.0)
    man_base = simulate_baseline(man_sig, tau_over_tb=8.0)

    # Sustained +1 V NRZ-L accumulates baseline near +1 V (exp(-8) droop);
    # DC-balanced Manchester keeps end-of-record baseline magnitude near zero.
    assert float(nrz_base.baseline_v[-1]) > 0.99
    assert abs(float(man_base.baseline_v[-1])) < 0.05


@pytest.mark.parametrize("scheme", list(LineCodingScheme))
def test_clock_zero_offset_ideal_channel_recovers_all_levels_across_all_seven_codes(
    scheme: LineCodingScheme,
) -> None:
    bits = generate_bits("random", 64, seed=42)
    sig = encode(bits, scheme, bit_rate=1000.0, amplitude_v=1.2, samples_per_bit=60)
    clk = simulate_clock(sig, ppm=0.0, phase=0.0)

    assert clk.valid_count == sig.n_levels
    assert clk.invalid_count == 0
    assert clk.mismatch_count == 0
    assert clk.mismatch_rate == 0.0
    assert clk.slip_count == 0
    assert np.all(clk.valid_mask)
    np.testing.assert_allclose(clk.nominal_times_s, clk.sample_times_s, rtol=1e-12, atol=1e-15)
    np.testing.assert_allclose(clk.decided_levels_v, sig.levels_v, rtol=1e-12, atol=1e-12)


def test_clock_ppm_sign_directions_slips_and_constant_vs_alternating_nrzl() -> None:
    alt_bits = generate_bits("alternating", 128)
    sig_alt = encode(
        alt_bits, LineCodingScheme.NRZ_L, bit_rate=1000.0, amplitude_v=1.0, samples_per_bit=60
    )

    # Positive ppm -> faster receiver clock -> Tr < Ts -> samples progressively EARLIER
    fast = simulate_clock(sig_alt, ppm=30_000.0, phase=0.0)
    assert fast.receiver_period_s < fast.nominal_period_s
    assert np.all(np.diff(fast.sample_times_s - fast.nominal_times_s) < 0.0)
    assert fast.valid_count == 128
    assert fast.invalid_count == 0
    assert fast.slip_count > 0
    assert fast.mismatch_count > 0
    assert fast.mismatch_rate is not None and fast.mismatch_rate > 0.0

    # Negative ppm -> slower receiver clock -> Tr > Ts -> samples progressively LATER,
    # pushing late planned samples beyond observation duration N/Fs (invalid, NOT clipped!)
    slow = simulate_clock(sig_alt, ppm=-30_000.0, phase=0.0)
    assert slow.receiver_period_s > slow.nominal_period_s
    assert np.all(np.diff(slow.sample_times_s - slow.nominal_times_s) > 0.0)
    assert slow.invalid_count > 0
    assert slow.valid_count + slow.invalid_count == 128
    assert np.all(slow.sample_indices[~slow.valid_mask] == -1)
    assert np.all(np.isnan(slow.decided_levels_v[~slow.valid_mask]))
    assert slow.mismatch_rate == pytest.approx(slow.mismatch_count / slow.valid_count)

    # Constant all-ones NRZ-L at +30000 ppm experiences temporal slips with ZERO voltage mismatch
    sig_const = encode(
        generate_bits("all_ones", 128),
        LineCodingScheme.NRZ_L,
        bit_rate=1000.0,
        amplitude_v=1.0,
        samples_per_bit=60,
    )
    const_fast = simulate_clock(sig_const, ppm=30_000.0, phase=0.0)
    assert const_fast.slip_count == fast.slip_count
    assert const_fast.slip_count > 0
    assert const_fast.mismatch_count == 0
    assert const_fast.mismatch_rate == 0.0


def test_clock_phase_signs_tie_breaking_zero_valid_and_baseline_distorted_source() -> None:
    sig_2b1q = encode(parse_bits("00011110"), LineCodingScheme.TWO_B_ONE_Q, amplitude_v=0.3)

    # Exact midpoint ties between (-3A, -A, +A, +3A) are (-2A, 0, +2A).
    # Deterministic tie rule must choose the LOWER legal level: -2A -> -3A, 0 -> -A, +2A -> +A.
    tie_wave = np.empty(sig_2b1q.n_samples, dtype=np.float64)
    sps = sig_2b1q.samples_per_symbol
    tie_wave[0:sps] = -2.0 * 0.3
    tie_wave[sps : 2 * sps] = 0.0
    tie_wave[2 * sps : 3 * sps] = 2.0 * 0.3
    tie_wave[3 * sps : 4 * sps] = 3.0 * 0.3

    tie_res = simulate_clock(sig_2b1q, ppm=0.0, phase=0.0, received=tie_wave)
    np.testing.assert_allclose(
        tie_res.decided_levels_v,
        np.array([-0.9, -0.3, 0.3, 0.9], dtype=np.float64),
        rtol=1e-12,
        atol=1e-12,
    )

    # Negative phase pushing first sample before t=0 marks first sample invalid
    neg_phase = simulate_clock(sig_2b1q, ppm=0.0, phase=-0.6)
    assert bool(neg_phase.valid_mask[0]) is False
    assert neg_phase.invalid_count == 1
    assert neg_phase.valid_count == 3

    # Positive phase pushing last sample past duration marks last sample invalid
    pos_phase = simulate_clock(sig_2b1q, ppm=0.0, phase=0.6)
    assert bool(pos_phase.valid_mask[-1]) is False
    assert pos_phase.invalid_count == 1

    # All samples outside [0, N/Fs) -> valid_count == 0 and mismatch_rate is None (N/A)
    none_valid = simulate_clock(sig_2b1q, ppm=0.0, phase=10.0)
    assert none_valid.valid_count == 0
    assert none_valid.invalid_count == 4
    assert none_valid.mismatch_count == 0
    assert none_valid.mismatch_rate is None
    assert none_valid.slip_count == 0

    # Baseline-distorted ternary MLT-3 signal: sustained +A droops toward 0 V -> mismatch!
    # '1' followed by 31 '0's keeps MLT-3 at +A; under tau_over_tb=2, received droops ~0 V.
    mlt_bits = np.zeros(32, dtype=np.uint8)
    mlt_bits[0] = 1
    sig_mlt = encode(mlt_bits, LineCodingScheme.MLT_3, amplitude_v=1.0, samples_per_bit=60)
    base_mlt = simulate_baseline(sig_mlt, tau_over_tb=2.0)

    ideal_clk = simulate_clock(sig_mlt, ppm=0.0, phase=0.0)
    distorted_clk = simulate_clock(sig_mlt, ppm=0.0, phase=0.0, received=base_mlt.received_v)
    assert ideal_clk.mismatch_count == 0
    assert distorted_clk.mismatch_count > 20


def test_channel_functions_reject_invalid_inputs() -> None:
    sig = encode(parse_bits("1010"), LineCodingScheme.NRZ_L)

    for bad_tau in (0.0, -1.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            simulate_baseline(sig, tau_over_tb=bad_tau)

    for bad_ppm in (-1_000_000.0, -2_000_000.0, math.nan, math.inf):
        with pytest.raises(ValueError):
            simulate_clock(sig, ppm=bad_ppm)

    for bad_phase in (math.nan, math.inf):
        with pytest.raises(ValueError):
            simulate_clock(sig, phase=bad_phase)

    with pytest.raises(ValueError):
        simulate_clock(sig, received=np.zeros(sig.n_samples - 1))
    with pytest.raises(ValueError):
        simulate_clock(sig, received=np.full(sig.n_samples, math.nan))
