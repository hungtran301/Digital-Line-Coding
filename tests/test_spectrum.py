"""Tests for one-sided FFT amplitude spectrum, PSD periodogram, and DC metrics (FR-11..13)."""

from __future__ import annotations

import math
import warnings

import numpy as np
import pytest
from scipy.signal import get_window
from scipy.signal import periodogram as scipy_periodogram

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.models import LineCodingScheme, PsdWindow
from linecoding.spectrum import amplitude_spectrum, dc_metrics, periodogram
from linecoding.waveform import encode


def test_constant_positive_and_negative_signals_fft_psd_and_dc() -> None:
    x = np.full(8, 2.0, dtype=np.float64)
    fs = 8.0

    freqs, amp = amplitude_spectrum(x, fs)
    assert not freqs.flags.writeable
    assert not amp.flags.writeable
    np.testing.assert_allclose(freqs, np.array([0.0, 1.0, 2.0, 3.0, 4.0]))
    np.testing.assert_allclose(amp, np.array([2.0, 0.0, 0.0, 0.0, 0.0]), rtol=1e-12, atol=1e-12)

    p_freqs, psd = periodogram(x, fs, window="boxcar")
    np.testing.assert_allclose(p_freqs, freqs)
    # df = Fs / N = 1 Hz -> PSD[0] = 4 V^2/Hz, PSD[0] * df = 4 V^2 = mean(x)^2
    np.testing.assert_allclose(psd, np.array([4.0, 0.0, 0.0, 0.0, 0.0]), rtol=1e-12, atol=1e-12)

    dc = dc_metrics(x, threshold=0.01)
    assert math.isclose(dc.mean_v, 2.0, rel_tol=1e-12)
    assert math.isclose(dc.dc_power_v2, 4.0, rel_tol=1e-12)
    assert math.isclose(dc.total_power_v2, 4.0, rel_tol=1e-12)
    assert math.isclose(dc.dc_fraction, 1.0, rel_tol=1e-12)
    assert dc.has_dc is True

    # Negative constant gives negative signed mean and identical power
    dc_neg = dc_metrics(-x)
    assert math.isclose(dc_neg.mean_v, -2.0, rel_tol=1e-12)
    assert math.isclose(dc_neg.dc_power_v2, 4.0, rel_tol=1e-12)
    assert math.isclose(dc_neg.total_power_v2, 4.0, rel_tol=1e-12)
    assert math.isclose(dc_neg.dc_fraction, 1.0, rel_tol=1e-12)
    assert dc_neg.has_dc is True


def test_bin_centered_sine_wave_amplitude_and_integrated_psd() -> None:
    n = np.arange(100, dtype=np.float64)
    fs = 100.0
    x = 2.0 * np.sin(2.0 * np.pi * 5.0 * n / 100.0)

    freqs, amp = amplitude_spectrum(x, fs)
    idx_5hz = int(np.argmin(np.abs(freqs - 5.0)))
    assert math.isclose(float(freqs[idx_5hz]), 5.0, rel_tol=1e-12)
    assert math.isclose(float(amp[idx_5hz]), 2.0, rel_tol=1e-12, abs_tol=1e-12)

    other_mask = np.ones(amp.size, dtype=bool)
    other_mask[idx_5hz] = False
    np.testing.assert_allclose(amp[other_mask], 0.0, atol=1e-12)

    _, psd = periodogram(x, fs)
    df = fs / float(x.size)
    integrated_power = float(np.sum(psd) * df)
    # Mean square of 2*sin(...) is 2^2 / 2 = 2.0 V^2
    assert math.isclose(integrated_power, 2.0, rel_tol=1e-12, abs_tol=1e-12)

    dc = dc_metrics(x)
    assert abs(dc.mean_v) < 1e-12
    assert dc.dc_fraction < 1e-20
    assert dc.has_dc is False


def test_nyquist_even_length_not_doubled_and_odd_length_top_bin_doubled() -> None:
    # Nyquist alternating (-1)^n, even N=8, Fs=8 -> f_nyq = 4 Hz, amp[-1] = 1 V, PSD[-1] = 1 V^2/Hz
    n_even = np.arange(8, dtype=np.float64)
    x_nyq = np.where((n_even.astype(int) & 1) == 0, 1.0, -1.0)
    freqs_e, amp_e = amplitude_spectrum(x_nyq, 8.0)
    _, psd_e = periodogram(x_nyq, 8.0)

    assert math.isclose(float(freqs_e[-1]), 4.0, rel_tol=1e-12)
    assert math.isclose(float(amp_e[-1]), 1.0, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(float(psd_e[-1]), 1.0, rel_tol=1e-12, abs_tol=1e-12)
    np.testing.assert_allclose(amp_e[:-1], 0.0, atol=1e-12)
    np.testing.assert_allclose(psd_e[:-1], 0.0, atol=1e-12)

    # Odd N=9 bin-centered cosine at highest positive bin k=4 (f=4 Hz when Fs=9 Hz)
    n_odd = np.arange(9, dtype=np.float64)
    x_odd = 3.0 * np.cos(2.0 * np.pi * 4.0 * n_odd / 9.0)
    freqs_o, amp_o = amplitude_spectrum(x_odd, 9.0)
    _, psd_o = periodogram(x_odd, 9.0)

    assert freqs_o.size == 5
    assert math.isclose(float(freqs_o[-1]), 4.0, rel_tol=1e-12)
    assert math.isclose(float(amp_o[-1]), 3.0, rel_tol=1e-12, abs_tol=1e-12)
    # Total power of 3*cos(...) over full cycle is 3^2 / 2 = 4.5 V^2
    assert math.isclose(float(np.sum(psd_o) * (9.0 / 9.0)), 4.5, rel_tol=1e-12, abs_tol=1e-12)


def test_single_sample_and_all_zero_signals() -> None:
    # N=1
    x1 = np.array([3.5], dtype=np.float64)
    f1, amp1 = amplitude_spectrum(x1, 10.0)
    pf1, psd1 = periodogram(x1, 10.0)
    np.testing.assert_allclose(f1, np.array([0.0]))
    np.testing.assert_allclose(amp1, np.array([3.5]))
    np.testing.assert_allclose(pf1, np.array([0.0]))
    # df = Fs / 1 = 10 Hz; PSD[0] * df == 3.5^2 == 12.25 -> PSD[0] == 1.225 V^2/Hz
    np.testing.assert_allclose(psd1, np.array([3.5**2 / 10.0]))

    # Hann on N=1 has zero window energy -> must raise clean ValueError, not NaN
    with pytest.raises(ValueError, match="window"):
        periodogram(x1, 10.0, window=PsdWindow.HANN)

    # All-zero signal produces zero metrics without NaN or divide-by-zero RuntimeWarning
    zeros = np.zeros(32, dtype=np.float64)
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        _, amp_z = amplitude_spectrum(zeros, 64.0)
        _, psd_z = periodogram(zeros, 64.0)
        dc_z = dc_metrics(zeros, threshold=0.0)

    np.testing.assert_allclose(amp_z, 0.0)
    np.testing.assert_allclose(psd_z, 0.0)
    assert dc_z.mean_v == 0.0
    assert dc_z.dc_power_v2 == 0.0
    assert dc_z.total_power_v2 == 0.0
    assert dc_z.dc_fraction == 0.0
    assert dc_z.has_dc is False


@pytest.mark.parametrize("n_samples", [63, 64, 127, 256])
@pytest.mark.parametrize("win", [PsdWindow.BOXCAR, PsdWindow.HANN])
def test_parseval_consistency_and_scipy_periodogram_oracle(
    n_samples: int,
    win: PsdWindow,
) -> None:
    rng = np.random.default_rng(2026 + n_samples)
    # Non-zero mean random array to ensure DC preservation is tested!
    x = rng.normal(loc=1.35, scale=2.1, size=n_samples)
    fs = 1200.0
    df = fs / float(n_samples)

    freqs, psd = periodogram(x, fs, window=win)

    if win is PsdWindow.BOXCAR:
        expected_power = float(np.mean(x * x))
        assert math.isclose(
            float(psd[0] * df), float(np.mean(x) ** 2), rel_tol=1e-12, abs_tol=1e-12
        )
        scipy_win = get_window("boxcar", n_samples, fftbins=True)
    else:
        scipy_win = get_window("hann", n_samples, fftbins=True)
        expected_power = float(np.sum((x * scipy_win) ** 2) / np.sum(scipy_win**2))

    assert math.isclose(float(np.sum(psd) * df), expected_power, rel_tol=1e-11, abs_tol=1e-12)

    # Compare against independent SciPy oracle with detrend=False, scaling='density'
    f_ref, psd_ref = scipy_periodogram(
        x,
        fs=fs,
        window=scipy_win,
        nfft=n_samples,
        detrend=False,
        return_onesided=True,
        scaling="density",
    )
    np.testing.assert_allclose(freqs, f_ref, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(psd, psd_ref, rtol=1e-11, atol=1e-12)


def test_dc_threshold_strict_inequality_and_encoded_signal_convenience() -> None:
    # Signal with exact DC fraction = 0.25: [3, -1] -> mean = 1 (dc_p = 1), mean(x^2) = 5?
    # Choose [2, 0]: mean = 1 -> dc_power = 1; total_power = (4 + 0)/2 = 2 -> dc_fraction = 0.5
    x = np.array([2.0, 0.0], dtype=np.float64)
    dc_equal = dc_metrics(x, threshold=0.5)
    assert math.isclose(dc_equal.dc_fraction, 0.5, rel_tol=1e-12)
    assert dc_equal.has_dc is False  # strict '>' per ALGORITHMS §4

    dc_below = dc_metrics(x, threshold=0.499999)
    assert dc_below.has_dc is True

    # Accept EncodedSignal directly without requiring separate fs argument
    sig_ones = encode(generate_bits("all_ones", 64), LineCodingScheme.NRZ_L)
    f_amp, amp = amplitude_spectrum(sig_ones)
    f_psd, psd = periodogram(sig_ones)
    dc_ones = dc_metrics(sig_ones)
    assert f_amp.size == f_psd.size
    assert math.isclose(float(amp[0]), 1.0, rel_tol=1e-12)
    assert math.isclose(dc_ones.dc_fraction, 1.0, rel_tol=1e-12)
    assert dc_ones.has_dc is True

    sig_man = encode(parse_bits("10110010"), LineCodingScheme.MANCHESTER)
    dc_man = dc_metrics(sig_man)
    assert abs(dc_man.mean_v) < 1e-12
    assert dc_man.has_dc is False


def test_spectrum_functions_reject_invalid_inputs() -> None:
    for bad_arr in ([], [[1.0, 2.0]], [1.0, math.nan], [1.0, math.inf], "123"):
        with pytest.raises((ValueError, TypeError)):
            amplitude_spectrum(bad_arr, 100.0)  # type: ignore[arg-type]
        with pytest.raises((ValueError, TypeError)):
            periodogram(bad_arr, 100.0)  # type: ignore[arg-type]
        with pytest.raises((ValueError, TypeError)):
            dc_metrics(bad_arr)  # type: ignore[arg-type]

    for bad_fs in (None, 0.0, -10.0, math.nan, math.inf):
        with pytest.raises((ValueError, TypeError)):
            amplitude_spectrum([1.0, -1.0], bad_fs)  # type: ignore[arg-type]
        with pytest.raises((ValueError, TypeError)):
            periodogram([1.0, -1.0], bad_fs)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        periodogram([1.0, -1.0], 10.0, window="blackman")
    with pytest.raises(ValueError):
        dc_metrics([1.0, -1.0], threshold=-0.01)
    with pytest.raises(ValueError):
        dc_metrics([1.0, -1.0], threshold=1.01)
