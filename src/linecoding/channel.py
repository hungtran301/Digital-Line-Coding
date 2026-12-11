"""Educational AC-coupling baseline wandering and open-loop clock de-sync models (FR-14, FR-15).

Models and disclaimers strictly follow ``docs/ALGORITHMS.md`` §§5–6:
- ``simulate_baseline``: causal first-order discrete-time RC high-pass recurrence
  ``b[n] = alpha * b[n-1] + beta * x[n]``, ``y[n] = x[n] - b[n]`` with ``b[-1] = 0 V``,
  ``alpha = exp(-1 / (Fs * tau))``, ``beta = -expm1(-1 / (Fs * tau))``, ``tau = (tau/Tb) * Tb``.
- ``simulate_clock``: fixed-count open-loop receiver sampling experiment at planned
  instants ``t_j = (j + 0.5) * Tr + phi * Ts`` (NOT a PLL/CDR or end-to-end BER decoder).
  Exact voltage-midpoint ties deterministically select the lower legal voltage level.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
from numpy.typing import ArrayLike, NDArray

from linecoding.models import (
    DEFAULT_CLOCK_PHASE,
    DEFAULT_CLOCK_PPM,
    DEFAULT_TAU_OVER_TB,
    BaselineResult,
    ClockDesyncResult,
    EncodedSignal,
    get_scheme_spec,
    validate_positive_finite,
)

_RC_SCAN_BLOCK = 256
_INT64_SAFE_LIMIT = 1 << 62


def _extract_waveform_and_rates(
    signal: EncodedSignal | ArrayLike,
    *,
    bit_rate: float | None,
    fs: float | None,
) -> tuple[NDArray[np.float64], float, float]:
    """Extract 1-D finite ``float64`` samples, bit rate ``Rb``, and sample rate ``Fs``."""
    if isinstance(signal, EncodedSignal):
        x = signal.samples_v
        rb = signal.bit_rate
        fs_hz = signal.sample_rate_hz
        if bit_rate is not None:
            checked_rb = validate_positive_finite(bit_rate, "bit_rate")
            if not math.isclose(checked_rb, rb, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"bit_rate ({checked_rb}) conflicts with signal ({rb}).")
        if fs is not None:
            checked_fs = validate_positive_finite(fs, "fs")
            if not math.isclose(checked_fs, fs_hz, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"fs ({checked_fs}) conflicts with signal ({fs_hz}).")
        return x, rb, fs_hz

    if isinstance(signal, (str, bytes, bytearray)):
        raise TypeError(f"signal must be EncodedSignal or 1-D array, got {type(signal).__name__}.")
    raw = np.asarray(signal)
    if raw.ndim != 1 or raw.size < 1:
        raise ValueError("signal array must be a non-empty 1-D numeric sequence.")
    if raw.dtype == np.bool_ or not np.issubdtype(raw.dtype, np.number):
        raise TypeError(f"signal array must be real numeric, got {raw.dtype}.")
    if np.issubdtype(raw.dtype, np.complexfloating):
        raise TypeError("signal array must be real numeric, got complex.")

    x = np.asarray(raw, dtype=np.float64)
    if not bool(np.all(np.isfinite(x))):
        raise ValueError("signal array must contain only finite values.")
    if bit_rate is None or fs is None:
        raise TypeError("bit_rate and fs are required when signal is a raw sample array.")

    return x, validate_positive_finite(bit_rate, "bit_rate"), validate_positive_finite(fs, "fs")


def _compute_rc_baseline(
    x: NDArray[np.float64],
    alpha: float,
    beta: float,
) -> NDArray[np.float64]:
    """Evaluate ``b[n] = alpha * b[n-1] + beta * x[n]`` (``b[-1] = 0``) in O(N) time."""
    n = x.size
    if n <= _RC_SCAN_BLOCK:
        b = np.empty(n, dtype=np.float64)
        prev = 0.0
        for i in range(n):
            prev = alpha * prev + beta * float(x[i])
            b[i] = prev
        return b

    block = _RC_SCAN_BLOCK
    num_blocks = (n + block - 1) // block
    padded_len = num_blocks * block
    if padded_len == n:
        x_blocks = x.reshape(num_blocks, block)
    else:
        buf = np.zeros(padded_len, dtype=np.float64)
        buf[:n] = x
        x_blocks = buf.reshape(num_blocks, block)

    # Stage 1: vectorized scan inside all blocks simultaneously assuming zero initial carry
    local_b = np.empty((num_blocks, block), dtype=np.float64)
    acc = np.zeros(num_blocks, dtype=np.float64)
    for k in range(block):
        acc = alpha * acc + beta * x_blocks[:, k]
        local_b[:, k] = acc

    # Stage 2: propagate inter-block carry (at most ceil(600000 / 256) = 2344 scalar steps)
    alpha_block = alpha**block
    carry_in = np.empty(num_blocks, dtype=np.float64)
    carry = 0.0
    block_ends = local_b[:, -1]
    for m in range(num_blocks):
        carry_in[m] = carry
        carry = alpha_block * carry + float(block_ends[m])

    powers = alpha ** np.arange(1, block + 1, dtype=np.float64)
    full_b = (local_b + carry_in[:, None] * powers[None, :]).ravel()
    return np.array(full_b[:n], dtype=np.float64, copy=True)


def simulate_baseline(
    signal: EncodedSignal | ArrayLike,
    tau_over_tb: float = DEFAULT_TAU_OVER_TB,
    *,
    bit_rate: float | None = None,
    fs: float | None = None,
    enabled: bool = True,
) -> BaselineResult:
    """Simulate first-order causal RC AC-coupling baseline wander (FR-14).

    Args:
        signal: ``EncodedSignal`` or 1-D sample array in volts (V).
        tau_over_tb: Normalized RC time constant ``tau / Tb`` (positive finite).
        bit_rate: Bit rate ``Rb`` in bit/s (required only when ``signal`` is an array).
        fs: Sampling frequency ``Fs`` in Hz (required only when ``signal`` is an array).
        enabled: When ``False``, returns zero baseline and unaltered input as received.

    Returns:
        Immutable ``BaselineResult`` containing ``baseline_v`` and ``received_v`` in V.
    """
    if not isinstance(enabled, bool):
        raise TypeError(f"enabled must be a bool, got {type(enabled).__name__}.")

    x, rb, fs_hz = _extract_waveform_and_rates(signal, bit_rate=bit_rate, fs=fs)
    ratio = validate_positive_finite(tau_over_tb, "tau_over_tb")
    tb_s = 1.0 / rb
    tau_s = ratio * tb_s

    exponent = -1.0 / (fs_hz * tau_s)
    alpha = math.exp(exponent)
    beta = -math.expm1(exponent)

    if not enabled:
        baseline_v = np.zeros(x.size, dtype=np.float64)
        received_v = np.array(x, dtype=np.float64, copy=True)
    else:
        baseline_v = _compute_rc_baseline(x, alpha, beta)
        received_v = np.array(x - baseline_v, dtype=np.float64, copy=False)

    return BaselineResult(
        baseline_v=baseline_v,
        received_v=received_v,
        tau_over_tb=ratio,
        tau_s=tau_s,
        alpha=alpha,
    )


def _exact_clock_sample_positions(
    m_levels: int,
    n_samples: int,
    sps: int,
    ppm_val: float,
    phase_val: float,
) -> tuple[NDArray[np.bool_], NDArray[np.int64], NDArray[np.float64]]:
    """Compute exact valid mask, sample indices, and float sample positions via rational arithmetic.

    Uses ``fractions.Fraction`` from exact decimal string representations of ``ppm_val`` and
    ``phase_val`` to evaluate ``u_j = t_j * Fs = (j + 0.5) * sps / (1 + ppm * 1e-6) + phase * sps``
    as an exact rational linear sequence ``(p_a * j + p_b) / q``. Valid indices satisfy
    ``0 <= p_a * j + p_b < n_samples * q`` with exact integer floor division ``// q``, eliminating
    floating-point boundary drift at large ``j`` and guaranteeing consistency with
    ``actual_interval = valid_idx // sps``.
    """
    eps_frac = Fraction(str(ppm_val)) / 1_000_000
    rate_frac = 1 + eps_frac
    phase_frac = Fraction(str(phase_val))

    a_frac = Fraction(sps, 1) / rate_frac
    b_frac = Fraction(sps, 2) / rate_frac + phase_frac * sps

    q = math.lcm(a_frac.denominator, b_frac.denominator)
    p_a = a_frac.numerator * (q // a_frac.denominator)
    p_b = b_frac.numerator * (q // b_frac.denominator)
    n_limit = n_samples * q

    max_abs = max(abs(p_b), abs(p_a * (m_levels - 1) + p_b), n_limit)
    if max_abs < _INT64_SAFE_LIMIT:
        j_int = np.arange(m_levels, dtype=np.int64)
        nums = p_a * j_int + p_b
        valid_mask = (nums >= 0) & (nums < n_limit)
        sample_indices = np.full(m_levels, -1, dtype=np.int64)
        if bool(np.any(valid_mask)):
            sample_indices[valid_mask] = nums[valid_mask] // q
        sample_pos_f64 = nums.astype(np.float64) / float(q)
        return valid_mask, sample_indices, sample_pos_f64

    valid_mask = np.zeros(m_levels, dtype=np.bool_)
    sample_indices = np.full(m_levels, -1, dtype=np.int64)
    sample_pos_f64 = np.empty(m_levels, dtype=np.float64)
    q_float = float(q)
    for idx in range(m_levels):
        num = p_a * idx + p_b
        sample_pos_f64[idx] = float(num) / q_float
        if 0 <= num < n_limit:
            valid_mask[idx] = True
            sample_indices[idx] = num // q
    return valid_mask, sample_indices, sample_pos_f64


def simulate_clock(
    signal: EncodedSignal,
    *,
    ppm: float = DEFAULT_CLOCK_PPM,
    phase: float = DEFAULT_CLOCK_PHASE,
    received: ArrayLike | None = None,
) -> ClockDesyncResult:
    """Run the open-loop receiver clock sampling experiment across all transmitted levels (FR-15).

    Planned sample times are ``t_j = (j + 0.5) * Tr + phase * Ts`` for ``j = 0 .. M-1``,
    where ``Ts = samples_per_symbol / Fs`` and ``Tr = Ts / (1 + ppm * 1e-6)``.
    Samples outside ``[0, N / Fs)`` are marked invalid without clipping.
    Valid samples are quantized to the nearest legal voltage level of ``signal.scheme``
    with exact midpoint ties deterministically assigned to the lower voltage level.

    Args:
        signal: Reference ``EncodedSignal``.
        ppm: Receiver clock frequency offset in parts per million (``> -1_000_000``).
        phase: Initial phase offset ``phi`` in fractions of ``Ts`` (dimensionless).
        received: Optional distorted 1-D sample array in V (length ``signal.n_samples``);
            defaults to ``signal.samples_v`` (ideal channel).

    Returns:
        Immutable ``ClockDesyncResult`` (note: ``mismatch_rate`` is symbol/chip decision
        mismatch rate among valid samples, NOT Bit Error Rate).
    """
    if not isinstance(signal, EncodedSignal):
        raise TypeError(f"signal must be EncodedSignal, got {type(signal).__name__}.")

    if isinstance(ppm, bool) or not isinstance(ppm, (int, float, np.number)):
        raise TypeError(f"ppm must be a real number, got {type(ppm).__name__}.")
    ppm_val = float(ppm)
    if not math.isfinite(ppm_val):
        raise ValueError(f"ppm must be finite, got {ppm!r}.")
    epsilon = ppm_val * 1e-6
    if 1.0 + epsilon <= 0.0:
        raise ValueError(
            f"ppm ({ppm_val}) yields non-positive receiver clock rate (1 + epsilon <= 0)."
        )

    if isinstance(phase, bool) or not isinstance(phase, (int, float, np.number)):
        raise TypeError(f"phase must be a real number, got {type(phase).__name__}.")
    phase_val = float(phase)
    if not math.isfinite(phase_val):
        raise ValueError(f"phase must be finite, got {phase!r}.")

    n_samples = signal.n_samples
    if received is None:
        waveform_v = signal.samples_v
    else:
        raw_rec = np.asarray(received)
        if raw_rec.ndim != 1 or raw_rec.size != n_samples:
            raise ValueError(
                f"received array must be 1-D with length {n_samples}, got shape {raw_rec.shape}."
            )
        if raw_rec.dtype == np.bool_ or not np.issubdtype(raw_rec.dtype, np.number):
            raise TypeError(f"received array must be real numeric, got {raw_rec.dtype}.")
        if np.issubdtype(raw_rec.dtype, np.complexfloating):
            raise TypeError(f"received array must be real numeric, got complex ({raw_rec.dtype}).")
        waveform_v = np.asarray(raw_rec, dtype=np.float64)
        if not bool(np.all(np.isfinite(waveform_v))):
            raise ValueError("received array must contain only finite values.")

    m_levels = signal.n_levels
    fs_hz = signal.sample_rate_hz
    sps_int = signal.samples_per_symbol
    sps = float(sps_int)
    ts = sps / fs_hz
    tr = ts / (1.0 + epsilon)

    j = np.arange(m_levels, dtype=np.float64)
    nominal_times_s = (j + 0.5) * ts

    valid_mask, sample_indices, sample_pos = _exact_clock_sample_positions(
        m_levels=m_levels,
        n_samples=n_samples,
        sps=sps_int,
        ppm_val=ppm_val,
        phase_val=phase_val,
    )
    sample_times_s = sample_pos / fs_hz

    sampled_values_v = np.full(m_levels, np.nan, dtype=np.float64)
    decided_levels_v = np.full(m_levels, np.nan, dtype=np.float64)
    mismatch_mask = np.zeros(m_levels, dtype=np.bool_)
    slip_mask = np.zeros(m_levels, dtype=np.bool_)

    valid_count = int(np.count_nonzero(valid_mask))
    invalid_count = m_levels - valid_count

    if valid_count > 0:
        valid_idx = sample_indices[valid_mask]

        valid_samples = waveform_v[valid_idx]
        sampled_values_v[valid_mask] = valid_samples

        # Sorted ascending legal levels; searchsorted(..., side='left') on midpoints
        # assigns exact midpoint ties (v == midpoint) to the lower index/level.
        spec = get_scheme_spec(signal.scheme)
        legal_levels = spec.legal_levels_v(signal.amplitude_v)
        midpoints = 0.5 * (legal_levels[:-1] + legal_levels[1:])
        chosen_idx = np.searchsorted(midpoints, valid_samples, side="left")
        valid_decisions = legal_levels[chosen_idx]
        decided_levels_v[valid_mask] = valid_decisions

        expected_valid = signal.levels_v[valid_mask]
        mismatch_mask[valid_mask] = ~np.isclose(
            valid_decisions,
            expected_valid,
            rtol=1e-12,
            atol=1e-12,
        )

        # Exact mathematical identity: floor((t_j * Fs) / sps) == floor(t_j * Fs) // sps
        actual_interval = valid_idx // sps_int
        intended_interval = np.arange(m_levels, dtype=np.int64)[valid_mask]
        slip_mask[valid_mask] = actual_interval != intended_interval

    mismatch_count = int(np.count_nonzero(mismatch_mask))
    slip_count = int(np.count_nonzero(slip_mask))
    mismatch_rate: float | None = (
        None if valid_count == 0 else float(mismatch_count) / float(valid_count)
    )

    return ClockDesyncResult(
        nominal_times_s=nominal_times_s,
        sample_times_s=sample_times_s,
        valid_mask=valid_mask,
        sample_indices=sample_indices,
        sampled_values_v=sampled_values_v,
        decided_levels_v=decided_levels_v,
        expected_levels_v=signal.levels_v,
        mismatch_mask=mismatch_mask,
        slip_mask=slip_mask,
        valid_count=valid_count,
        invalid_count=invalid_count,
        mismatch_count=mismatch_count,
        mismatch_rate=mismatch_rate,
        slip_count=slip_count,
        ppm=ppm_val,
        phase_offset=phase_val,
        nominal_period_s=ts,
        receiver_period_s=tr,
    )
