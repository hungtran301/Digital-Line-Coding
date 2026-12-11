"""Independent P8 audit regression and edge-case tests.

These tests independently verify scientific invariants, edge cases, and
reproduce confirmed P8 audit findings without modifying production code.
"""

from __future__ import annotations

import math
import warnings
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.channel import simulate_baseline, simulate_clock
from linecoding.encoders import load_8b6t_codebook
from linecoding.models import (
    ALLOWED_SAMPLES_PER_BIT,
    MAX_AMPLITUDE_V,
    MAX_BIT_RATE_BPS,
    MAX_BITS,
    MAX_CLOCK_PHASE,
    MAX_CLOCK_PPM,
    MAX_TAU_OVER_TB,
    MIN_AMPLITUDE_V,
    MIN_BIT_RATE_BPS,
    MIN_CLOCK_PHASE,
    MIN_CLOCK_PPM,
    MIN_TAU_OVER_TB,
    LineCodingScheme,
    PsdWindow,
    SimulationConfig,
)
from linecoding.plots import (
    SchemeComparisonEntry,
    figure_to_png_bytes,
    plot_psd_comparison,
    plot_waveform,
)
from linecoding.spectrum import amplitude_spectrum, dc_metrics, periodogram
from linecoding.ui import compare_schemes, signal_to_csv_bytes
from linecoding.waveform import encode

ALL_SCHEMES: tuple[LineCodingScheme, ...] = tuple(LineCodingScheme)


@pytest.mark.parametrize("bit_str", ["0", "1"])
@pytest.mark.parametrize("scheme", ALL_SCHEMES)
def test_single_bit_input_end_to_end_across_all_schemes(
    bit_str: str,
    scheme: LineCodingScheme,
) -> None:
    bits = parse_bits(bit_str)
    sig = encode(bits, scheme, bit_rate=1000.0, amplitude_v=1.0, samples_per_bit=24)

    if scheme is LineCodingScheme.TWO_B_ONE_Q:
        assert sig.pad_count == 1
        assert sig.padded_bits.size == 2
    elif scheme is LineCodingScheme.EIGHT_B_SIX_T:
        assert sig.pad_count == 7
        assert sig.padded_bits.size == 8
    else:
        assert sig.pad_count == 0
        assert sig.padded_bits.size == 1

    assert sig.n_samples == sig.padded_bits.size * 24
    assert math.isclose(sig.duration_s, sig.padded_bits.size / 1000.0, rel_tol=1e-12)

    # Full analysis pipeline must succeed cleanly on single-bit input
    f_amp, amp = amplitude_spectrum(sig)
    f_psd, psd = periodogram(sig, window=PsdWindow.BOXCAR)
    dc = dc_metrics(sig)
    base = simulate_baseline(sig, tau_over_tb=8.0)
    clk = simulate_clock(sig, ppm=0.0, phase=0.0)

    assert f_amp.size == f_psd.size
    assert np.all(np.isfinite(amp))
    assert np.all(np.isfinite(psd))
    assert math.isclose(
        float(np.sum(psd) * (sig.sample_rate_hz / sig.n_samples)),
        dc.total_power_v2,
        rel_tol=1e-11,
        abs_tol=1e-12,
    )
    assert np.all(np.isfinite(base.received_v))
    assert clk.valid_count == sig.n_levels
    assert clk.mismatch_count == 0
    assert clk.slip_count == 0


@pytest.mark.parametrize("length", [1, 2, 255, 256, 257, 513, MAX_BITS])
def test_alternating_generator_exact_beyond_uint8_boundary(length: int) -> None:
    bits = generate_bits("alternating", length)
    expected = np.array([i % 2 for i in range(length)], dtype=np.uint8)
    np.testing.assert_array_equal(bits, expected)
    assert not bits.flags.writeable


@pytest.mark.parametrize("scheme", ALL_SCHEMES)
def test_max_permitted_4096_bits_at_spb_120_and_parseval(scheme: LineCodingScheme) -> None:
    bits = generate_bits("random", MAX_BITS, seed=7)
    sig = encode(bits, scheme, bit_rate=10_000.0, amplitude_v=1.0, samples_per_bit=120)

    assert sig.pad_count == 0
    assert sig.n_samples == 4096 * 120
    assert math.isclose(sig.duration_s, 4096.0 / 10_000.0, rel_tol=1e-12)

    _, psd = periodogram(sig, window=PsdWindow.BOXCAR)
    dc = dc_metrics(sig)
    df = sig.sample_rate_hz / float(sig.n_samples)
    assert math.isclose(float(np.sum(psd) * df), dc.total_power_v2, rel_tol=1e-10, abs_tol=1e-12)


@pytest.mark.parametrize("length", [1, 3, 7, 9, 15, 4095])
def test_incomplete_groups_padding_and_comparison_fairness(length: int) -> None:
    bits = generate_bits("alternating", length)

    sig_2b1q = encode(bits, LineCodingScheme.TWO_B_ONE_Q, samples_per_bit=24)
    assert sig_2b1q.pad_count == (2 - (length % 2)) % 2
    assert sig_2b1q.padded_bits.size == length + sig_2b1q.pad_count
    assert sig_2b1q.padded_bits.size <= MAX_BITS

    sig_8b6t = encode(bits, LineCodingScheme.EIGHT_B_SIX_T, samples_per_bit=24)
    assert sig_8b6t.pad_count == (8 - (length % 8)) % 8
    assert sig_8b6t.padded_bits.size == length + sig_8b6t.pad_count
    assert sig_8b6t.padded_bits.size <= MAX_BITS

    # Fair comparison pads all schemes identically to multiple of 8
    entries = compare_schemes(
        bits, ALL_SCHEMES, bit_rate=1000.0, amplitude_v=1.0, samples_per_bit=24
    )
    assert len(entries) == 7
    expected_padded = sig_8b6t.padded_bits.size
    for entry in entries:
        assert entry.signal.padded_bits.size == expected_padded
        assert entry.signal.pad_count == sig_8b6t.pad_count
        assert entry.signal.n_samples == expected_padded * 24
        assert math.isclose(entry.signal.duration_s, expected_padded / 1000.0, rel_tol=1e-12)


@pytest.mark.parametrize("n_len", [1, 2, 3, 4, 7, 8, 15, 16, 101, 102])
def test_odd_and_even_fft_lengths_dc_nyquist_and_parseval(n_len: int) -> None:
    fs = float(n_len) * 10.0
    df = fs / float(n_len)

    # Pure DC signal
    x_dc = np.full(n_len, -1.75, dtype=np.float64)
    f_amp, amp = amplitude_spectrum(x_dc, fs)
    _, psd = periodogram(x_dc, fs, window=PsdWindow.BOXCAR)
    dc = dc_metrics(x_dc)

    assert f_amp.size == (n_len // 2) + 1
    assert math.isclose(float(amp[0]), 1.75, rel_tol=1e-12, abs_tol=1e-12)
    if amp.size > 1:
        np.testing.assert_allclose(amp[1:], 0.0, atol=1e-12)
    assert math.isclose(float(psd[0] * df), dc.dc_power_v2, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(float(np.sum(psd) * df), dc.total_power_v2, rel_tol=1e-12, abs_tol=1e-12)

    # Even N >= 2: pure Nyquist signal (-1)^n * 2.5
    if n_len >= 2 and n_len % 2 == 0:
        x_nyq = 2.5 * np.where((np.arange(n_len) & 1) == 0, 1.0, -1.0)
        f_n, amp_n = amplitude_spectrum(x_nyq, fs)
        _, psd_n = periodogram(x_nyq, fs, window=PsdWindow.BOXCAR)
        assert math.isclose(float(f_n[-1]), fs / 2.0, rel_tol=1e-12)
        assert math.isclose(float(amp_n[-1]), 2.5, rel_tol=1e-12, abs_tol=1e-12)
        assert math.isclose(float(psd_n[-1] * df), 2.5**2, rel_tol=1e-12, abs_tol=1e-12)

    # Hann Parseval for N >= 2
    if n_len >= 2:
        rng = np.random.default_rng(100 + n_len)
        x_rand = rng.normal(loc=0.5, scale=1.2, size=n_len)
        w = 0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(n_len) / float(n_len))
        _, psd_h = periodogram(x_rand, fs, window=PsdWindow.HANN)
        expected_p = float(np.sum((x_rand * w) ** 2) / np.sum(w**2))
        assert math.isclose(float(np.sum(psd_h) * df), expected_p, rel_tol=1e-11, abs_tol=1e-12)


@pytest.mark.parametrize("n_samples", [255, 256, 257, 1000])
@pytest.mark.parametrize("tau_over_tb", [MIN_TAU_OVER_TB, 8.0, MAX_TAU_OVER_TB])
def test_baseline_blocked_scan_matches_direct_scalar_recurrence_across_block_boundaries(
    n_samples: int,
    tau_over_tb: float,
) -> None:
    rng = np.random.default_rng(n_samples)
    x = rng.choice([-3.0, -1.0, 0.0, 1.0, 3.0], size=n_samples)
    rb = 1000.0
    fs = 60_000.0

    res = simulate_baseline(x, tau_over_tb=tau_over_tb, bit_rate=rb, fs=fs)

    # Independent direct scalar recurrence reference
    tau_s = tau_over_tb / rb
    exponent = -1.0 / (fs * tau_s)
    alpha = math.exp(exponent)
    beta = -math.expm1(exponent)
    b_ref = np.empty(n_samples, dtype=np.float64)
    prev = 0.0
    for i in range(n_samples):
        prev = alpha * prev + beta * float(x[i])
        b_ref[i] = prev
    y_ref = x - b_ref

    np.testing.assert_allclose(res.baseline_v, b_ref, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(res.received_v, y_ref, rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("rb", [MIN_BIT_RATE_BPS, MAX_BIT_RATE_BPS])
@pytest.mark.parametrize("spb", ALLOWED_SAMPLES_PER_BIT)
@pytest.mark.parametrize("tau_over_tb", [MIN_TAU_OVER_TB, MAX_TAU_OVER_TB])
def test_baseline_extreme_supported_rates_spb_and_tau(
    rb: float,
    spb: int,
    tau_over_tb: float,
) -> None:
    bits = generate_bits("long_runs", 32, run_length=16)
    sig = encode(
        bits, LineCodingScheme.NRZ_L, bit_rate=rb, amplitude_v=MAX_AMPLITUDE_V, samples_per_bit=spb
    )
    res = simulate_baseline(sig, tau_over_tb=tau_over_tb)

    assert np.all(np.isfinite(res.baseline_v))
    assert np.all(np.isfinite(res.received_v))
    np.testing.assert_allclose(
        res.baseline_v + res.received_v, sig.samples_v, rtol=1e-12, atol=1e-12
    )


@pytest.mark.parametrize("ppm", [MIN_CLOCK_PPM, -1000.0, 0.0, 1000.0, MAX_CLOCK_PPM])
@pytest.mark.parametrize("phase", [MIN_CLOCK_PHASE, 0.0, MAX_CLOCK_PHASE])
def test_clock_both_directions_and_extreme_ui_bounds(ppm: float, phase: float) -> None:
    bits = generate_bits("alternating", 64)
    sig = encode(
        bits,
        LineCodingScheme.MANCHESTER,
        bit_rate=1000.0,
        amplitude_v=MIN_AMPLITUDE_V,
        samples_per_bit=60,
    )
    clk = simulate_clock(sig, ppm=ppm, phase=phase)

    assert clk.valid_count + clk.invalid_count == sig.n_levels
    assert clk.valid_count == int(np.count_nonzero(clk.valid_mask))
    assert clk.mismatch_count == int(np.count_nonzero(clk.mismatch_mask))
    assert clk.slip_count == int(np.count_nonzero(clk.slip_mask))

    # Invalid samples must never be clipped or counted as mismatches/slips
    assert np.all(clk.sample_indices[~clk.valid_mask] == -1)
    assert np.all(np.isnan(clk.sampled_values_v[~clk.valid_mask]))
    assert np.all(np.isnan(clk.decided_levels_v[~clk.valid_mask]))
    assert not np.any(clk.mismatch_mask[~clk.valid_mask])
    assert not np.any(clk.slip_mask[~clk.valid_mask])

    if clk.valid_count > 0:
        assert clk.mismatch_rate == pytest.approx(clk.mismatch_count / clk.valid_count)
        assert np.all(clk.sample_indices[clk.valid_mask] >= 0)
        assert np.all(clk.sample_indices[clk.valid_mask] < sig.n_samples)
    else:
        assert clk.mismatch_rate is None


def test_8b6t_codebook_exact_weight_distribution_and_378_unique_transmitted_words() -> None:
    table = load_8b6t_codebook()
    weights = np.sum(table, axis=1)
    assert int(np.count_nonzero(weights == 0)) == 134
    assert int(np.count_nonzero(weights == 1)) == 122

    allowed: set[tuple[int, ...]] = set()
    for row in table:
        tup = tuple(int(v) for v in row)
        allowed.add(tup)
        if sum(tup) == 1:
            allowed.add(tuple(-v for v in tup))
    assert len(allowed) == 256 + 122


def test_invalid_parameters_across_config_export_and_compare() -> None:
    with pytest.raises(ValueError):
        compare_schemes([1, 0], [])
    with pytest.raises(ValueError):
        compare_schemes([1, 0], ["NOT_A_SCHEME"])

    sig = encode(parse_bits("10110010"), LineCodingScheme.NRZ_L)
    fig = plot_waveform(sig)
    try:
        with pytest.raises(ValueError):
            figure_to_png_bytes(fig, dpi=10)
        with pytest.raises(ValueError):
            figure_to_png_bytes(fig, dpi=1000)
    finally:
        plt.close(fig)

    # CSV without baseline omits baseline columns
    csv_no_base = signal_to_csv_bytes(sig).decode("utf-8")
    data_lines = [ln for ln in csv_no_base.splitlines() if ln and not ln.startswith("#")]
    assert data_lines[0] == "sample_index,time_s,waveform_v"
    assert len(data_lines) == sig.n_samples + 1

    # SimulationConfig rejects non-finite / out-of-range values
    with pytest.raises(ValueError):
        SimulationConfig(bit_rate=math.nan)
    with pytest.raises(ValueError):
        SimulationConfig(amplitude_v=0.05)
    with pytest.raises(ValueError):
        SimulationConfig(clock_ppm=-50_001.0)
    with pytest.raises(ValueError):
        SimulationConfig(clock_phase=0.50)


@pytest.mark.parametrize("dtype", [np.complex64, np.complex128])
def test_simulate_clock_rejects_complex_received_arrays_and_lists(dtype: type) -> None:
    sig = encode(parse_bits("1010"), LineCodingScheme.NRZ_L)
    complex_arr = np.ones(sig.n_samples, dtype=dtype) * (1.0 + 1.0j)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(TypeError, match="complex"):
            simulate_clock(sig, received=complex_arr)

    py_complex_list = [1.0 + 0.5j] * sig.n_samples
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(TypeError, match="complex"):
            simulate_clock(sig, received=py_complex_list)


@pytest.mark.parametrize("dtype", [np.complex64, np.complex128])
def test_periodogram_rejects_complex_custom_window_arrays_and_lists(dtype: type) -> None:
    sig = encode(parse_bits("1010"), LineCodingScheme.NRZ_L)
    complex_win = np.ones(sig.n_samples, dtype=dtype) * (1.0 + 1.0j)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(TypeError, match="complex"):
            periodogram(sig, window=complex_win)

    py_complex_list = [1.0 + 0.0j] * sig.n_samples
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(TypeError, match="complex"):
            periodogram(sig, window=py_complex_list)


def test_simulate_clock_exact_rational_boundaries_high_j_and_slip_consistency() -> None:
    # AUD-02: Verify ALL 195 exact integer boundaries at ppm=+50000, SPB=120, 4096 bits.
    # 1 + eps = 21/20, so at j = 21k + 10: u_j = (21k + 10.5) * 120 * 20/21 = (20k + 10) * 120.
    bits_4096 = generate_bits("alternating", MAX_BITS)
    sig_4096 = encode(bits_4096, LineCodingScheme.NRZ_L, bit_rate=1000.0, samples_per_bit=120)
    clk_pos = simulate_clock(sig_4096, ppm=50_000.0, phase=0.0)

    exact_js = np.arange(10, MAX_BITS, 21)
    expected_idx = (np.arange(exact_js.size, dtype=np.int64) * 20 + 10) * 120
    np.testing.assert_array_equal(clk_pos.sample_indices[exact_js], expected_idx)

    # Verify full rational oracle agreement for positive & negative ppm and nonzero phase
    for ppm_val, phase_val in [
        (50_000.0, 0.0),
        (-50_000.0, 0.0),
        (25_000.0, 0.25),
        (-25_000.0, -0.49),
        (0.0, 0.5 - 1e-13),
        (0.0, 0.5),
        (0.0, 0.5 + 1e-13),
    ]:
        sig_sub = encode(
            generate_bits("alternating", 256), LineCodingScheme.NRZ_L, samples_per_bit=60
        )
        clk = simulate_clock(sig_sub, ppm=ppm_val, phase=phase_val)
        rate_f = 1 + Fraction(str(ppm_val)) / 1_000_000
        phase_f = Fraction(str(phase_val))
        sps = sig_sub.samples_per_symbol
        for j in range(sig_sub.n_levels):
            u_j = (Fraction(j) + Fraction(1, 2)) * sps / rate_f + phase_f * sps
            if 0 <= u_j < sig_sub.n_samples:
                exp_i = int(u_j // 1)
                assert bool(clk.valid_mask[j]) is True
                assert int(clk.sample_indices[j]) == exp_i
                assert bool(clk.slip_mask[j]) == ((exp_i // sps) != j)
            else:
                assert bool(clk.valid_mask[j]) is False
                assert int(clk.sample_indices[j]) == -1
                assert bool(clk.slip_mask[j]) is False

    # Immediately before vs at vs after true boundary + end-of-signal exact boundary
    sig2 = encode(parse_bits("10"), LineCodingScheme.NRZ_L, bit_rate=1000.0, samples_per_bit=60)
    clk_before = simulate_clock(sig2, ppm=0.0, phase=0.5 - 1e-13)
    assert int(clk_before.sample_indices[0]) == 59
    assert bool(clk_before.slip_mask[0]) is False
    assert bool(clk_before.valid_mask[1]) is True
    assert int(clk_before.sample_indices[1]) == 119

    clk_exact = simulate_clock(sig2, ppm=0.0, phase=0.5)
    assert int(clk_exact.sample_indices[0]) == 60
    assert bool(clk_exact.slip_mask[0]) is True
    # j=1 falls at exact end-of-signal t_1 == N/Fs -> must be invalid (not clipped)
    assert bool(clk_exact.valid_mask[1]) is False
    assert int(clk_exact.sample_indices[1]) == -1


def test_aud05_plot_psd_comparison_single_bin_has_no_xlim_warning() -> None:
    sig = encode(parse_bits("1"), LineCodingScheme.NRZ_L, bit_rate=1000.0, samples_per_bit=24)
    dc = dc_metrics(sig)
    entry = SchemeComparisonEntry(
        scheme=LineCodingScheme.NRZ_L,
        signal=sig,
        dc=dc,
        psd_freq_hz=np.array([0.0], dtype=np.float64),
        psd_v2_hz=np.array([1.0], dtype=np.float64),
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        fig = plot_psd_comparison([entry], bit_rate=1000.0)
    plt.close(fig)


def test_aud06_encode_validates_pad_to_bits_before_padding_or_budget() -> None:
    with pytest.raises(ValueError, match="group_bits"):
        encode(np.ones(MAX_BITS, dtype=np.uint8), LineCodingScheme.TWO_B_ONE_Q, pad_to_bits=3)
    with pytest.raises(TypeError, match="pad_to_bits"):
        encode([1, 0], LineCodingScheme.NRZ_L, pad_to_bits=True)  # type: ignore[arg-type]


def test_aud07_requirements_lock_has_no_utf8_bom() -> None:
    lock_path = Path(__file__).resolve().parents[1] / "requirements-lock.txt"
    raw = lock_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert len(raw.decode("utf-8").splitlines()) >= 40
