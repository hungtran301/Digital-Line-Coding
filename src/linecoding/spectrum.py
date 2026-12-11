"""Pure-NumPy one-sided FFT amplitude spectrum, PSD periodogram, and DC metrics (FR-11..13).

Formulas and scaling strictly follow ``docs/ALGORITHMS.md`` §§3–4:
- No implicit mean removal (detrending) or zero padding; DC power is preserved.
- One-sided bin factors ``c[k]``: ``c[0] = 1``, ``c[-1] = 1`` when ``N`` is even
  (Nyquist bin), and ``c[k] = 2`` for all strictly paired positive frequencies.
  For ``N == 1``, ``c = [1]``.
- Amplitude spectrum: ``amp_v = c * abs(rfft(x)) / N`` in volts (V).
- PSD periodogram: ``psd = c * abs(rfft(x * w))**2 / (Fs * sum(w**2))`` in V²/Hz.
- DC metrics: computed from unwindowed samples ``x``.
"""

from __future__ import annotations

import math

import numpy as np
from numpy.typing import ArrayLike, NDArray

from linecoding.models import (
    DEFAULT_DC_THRESHOLD,
    MAX_DC_THRESHOLD,
    MIN_DC_THRESHOLD,
    DCMetrics,
    EncodedSignal,
    PsdWindow,
    validate_positive_finite,
    validate_range_finite,
)


def _extract_samples_and_fs(
    samples: ArrayLike | EncodedSignal,
    fs: float | None,
    *,
    require_fs: bool = True,
) -> tuple[NDArray[np.float64], float | None]:
    """Validate and extract a 1-D finite ``float64`` sample array and sample rate."""
    if isinstance(samples, EncodedSignal):
        x = samples.samples_v
        sig_fs = samples.sample_rate_hz
        if fs is not None:
            checked_fs = validate_positive_finite(fs, "fs")
            if not math.isclose(checked_fs, sig_fs, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"Provided fs ({checked_fs}) conflicts with signal fs ({sig_fs}).")
        return x, sig_fs

    if isinstance(samples, (str, bytes, bytearray)):
        raise TypeError(f"samples must be a 1-D numeric sequence, got {type(samples).__name__}.")

    raw = np.asarray(samples)
    if raw.ndim != 1:
        raise ValueError(f"samples must be 1-D, got {raw.ndim}-D.")
    if raw.size < 1:
        raise ValueError("samples must contain at least 1 sample.")
    if raw.dtype == np.bool_ or not np.issubdtype(raw.dtype, np.number):
        raise TypeError(f"samples must be numeric, got dtype {raw.dtype}.")
    if np.issubdtype(raw.dtype, np.complexfloating):
        raise TypeError("samples must contain real numbers, got complex.")

    x = np.asarray(raw, dtype=np.float64)
    if not bool(np.all(np.isfinite(x))):
        raise ValueError("samples must contain only finite numbers.")

    if require_fs:
        if fs is None:
            raise TypeError("fs (sampling frequency in Hz) is required when samples is an array.")
        valid_fs: float | None = validate_positive_finite(fs, "fs")
    else:
        valid_fs = None if fs is None else validate_positive_finite(fs, "fs")

    return x, valid_fs


def _onesided_factors(n_samples: int, n_bins: int) -> NDArray[np.float64]:
    """Return one-sided spectral scaling weights ``c`` of length ``n_bins``."""
    factors = np.ones(n_bins, dtype=np.float64)
    if n_samples <= 1:
        return factors
    if n_samples % 2 == 0:
        # Even N: DC (index 0) and Nyquist (index -1) are unique; interior bins doubled
        if n_bins > 2:
            factors[1:-1] = 2.0
    else:
        # Odd N: DC (index 0) is unique; all positive frequency bins (including top bin) doubled
        factors[1:] = 2.0
    return factors


def _build_window(window: PsdWindow | str | ArrayLike, n_samples: int) -> NDArray[np.float64]:
    """Construct a validated 1-D real window vector ``w`` with ``sum(w**2) > 0``."""
    if isinstance(window, PsdWindow):
        win_enum: PsdWindow | None = window
    elif isinstance(window, str):
        lower = window.strip().lower()
        if lower in ("boxcar", "rectangular", "rect"):
            win_enum = PsdWindow.BOXCAR
        elif lower == "hann":
            win_enum = PsdWindow.HANN
        else:
            raise ValueError(f"Unsupported PSD window {window!r}; choose 'boxcar' or 'hann'.")
    else:
        win_enum = None

    if win_enum is PsdWindow.BOXCAR:
        w = np.ones(n_samples, dtype=np.float64)
    elif win_enum is PsdWindow.HANN:
        # Periodic (DFT-even) Hann window w[n] = 0.5 - 0.5 * cos(2 * pi * n / N)
        n = np.arange(n_samples, dtype=np.float64)
        w = 0.5 - 0.5 * np.cos(2.0 * np.pi * n / float(n_samples))
    else:
        raw_w = np.asarray(window)
        if raw_w.ndim != 1 or raw_w.size != n_samples:
            raise ValueError(
                f"Custom window must be 1-D with length {n_samples}, got shape {raw_w.shape}."
            )
        if raw_w.dtype == np.bool_ or not np.issubdtype(raw_w.dtype, np.number):
            raise TypeError(f"Custom window must be real numeric, got dtype {raw_w.dtype}.")
        if np.issubdtype(raw_w.dtype, np.complexfloating):
            raise TypeError(f"Custom window must be real numeric, got complex ({raw_w.dtype}).")
        w = np.asarray(raw_w, dtype=np.float64)
        if not bool(np.all(np.isfinite(w))):
            raise ValueError("Custom window must contain only finite values.")

    win_energy = float(np.sum(w * w))
    if not math.isfinite(win_energy) or win_energy <= 0.0:
        raise ValueError(
            f"PSD window energy sum(w**2) must be positive (got {win_energy} for N={n_samples})."
        )
    return w


def amplitude_spectrum(
    samples: ArrayLike | EncodedSignal,
    fs: float | None = None,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compute the one-sided unwindowed FFT amplitude spectrum in volts (V) (FR-11).

    Args:
        samples: 1-D sample voltage array in V (``N >= 1``) or ``EncodedSignal``.
        fs: Sampling frequency ``Fs`` in Hz (optional when ``samples`` is ``EncodedSignal``).

    Returns:
        Tuple ``(frequency_hz, amplitude_v)`` of read-only 1-D ``float64`` arrays.
    """
    x, fs_hz = _extract_samples_and_fs(samples, fs, require_fs=True)
    assert fs_hz is not None
    n = x.size

    frequency_hz = np.array(np.fft.rfftfreq(n, d=1.0 / fs_hz), dtype=np.float64, copy=True)
    spectrum = np.fft.rfft(x)
    factors = _onesided_factors(n, spectrum.size)
    amplitude_v = np.array(factors * np.abs(spectrum) / float(n), dtype=np.float64, copy=True)

    frequency_hz.setflags(write=False)
    amplitude_v.setflags(write=False)
    return frequency_hz, amplitude_v


def periodogram(
    samples: ArrayLike | EncodedSignal,
    fs: float | None = None,
    window: PsdWindow | str | ArrayLike = PsdWindow.BOXCAR,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Compute the DC-preserving one-sided power spectral density in V²/Hz (FR-12).

    Satisfies Parseval identity ``sum(density_v2_hz) * (Fs / N) == sum((x*w)**2) / sum(w**2)``.

    Args:
        samples: 1-D sample voltage array in V (``N >= 1``) or ``EncodedSignal``.
        fs: Sampling frequency ``Fs`` in Hz (optional when ``samples`` is ``EncodedSignal``).
        window: Window type (``'boxcar'`` default or ``'hann'``) or custom 1-D window array.

    Returns:
        Tuple ``(frequency_hz, density_v2_hz)`` of read-only 1-D ``float64`` arrays.
    """
    x, fs_hz = _extract_samples_and_fs(samples, fs, require_fs=True)
    assert fs_hz is not None
    n = x.size

    w = _build_window(window, n)
    win_energy = float(np.sum(w * w))

    frequency_hz = np.array(np.fft.rfftfreq(n, d=1.0 / fs_hz), dtype=np.float64, copy=True)
    xw_fft = np.fft.rfft(x * w)
    factors = _onesided_factors(n, xw_fft.size)
    mag_sq = np.abs(xw_fft) ** 2
    density_v2_hz = np.array(
        factors * mag_sq / (fs_hz * win_energy),
        dtype=np.float64,
        copy=True,
    )

    frequency_hz.setflags(write=False)
    density_v2_hz.setflags(write=False)
    return frequency_hz, density_v2_hz


def dc_metrics(
    samples: ArrayLike | EncodedSignal,
    threshold: float = DEFAULT_DC_THRESHOLD,
) -> DCMetrics:
    """Compute signed DC mean, DC power, total average power, and DC detection flag (FR-13).

    Always operates on unwindowed time-domain samples ``x``. When ``total_power_v2 == 0``,
    ``dc_fraction`` is ``0.0`` and ``has_dc`` is ``False`` without divide-by-zero warnings.

    Args:
        samples: 1-D sample voltage array in V (``N >= 1``) or ``EncodedSignal``.
        threshold: Threshold in ``[0, 1]`` compared via strict ``dc_fraction > threshold``.

    Returns:
        Immutable ``DCMetrics`` instance.
    """
    x, _ = _extract_samples_and_fs(samples, None, require_fs=False)
    thresh = validate_range_finite(
        threshold,
        "threshold",
        min_value=MIN_DC_THRESHOLD,
        max_value=MAX_DC_THRESHOLD,
    )

    mean_v = float(np.mean(x))
    dc_power_v2 = mean_v * mean_v
    total_power_v2 = float(np.mean(x * x))

    if total_power_v2 > 0.0:
        raw_fraction = dc_power_v2 / total_power_v2
        dc_fraction = min(1.0, max(0.0, raw_fraction))
        has_dc = bool(dc_fraction > thresh)
    else:
        dc_fraction = 0.0
        has_dc = False

    return DCMetrics(
        mean_v=mean_v,
        dc_power_v2=dc_power_v2,
        total_power_v2=total_power_v2,
        dc_fraction=dc_fraction,
        threshold=thresh,
        has_dc=has_dc,
    )
