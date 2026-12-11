"""Pure Matplotlib figure factories for digital line coding visualization (FR-10..15).

All functions instantiate ``matplotlib.figure.Figure`` directly (no ``pyplot`` global
state, no ``plt.show()``, no disk writes, and no recalculation of core DSP formulas).
Meaning is always distinguished by line style, marker geometry, hatching, and text
labels in addition to accessible high-contrast colors.
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray

from linecoding.models import (
    DEFAULT_PLOT_MAX_BITS,
    BaselineResult,
    ClockDesyncResult,
    DCMetrics,
    EncodedSignal,
    LineCodingScheme,
)

TimeUnit = Literal["ms", "s"]

_MAX_BIT_TEXT_LABELS = 32
_MAX_VISIBLE_PLOT_BITS = 128
_MAX_CLOCK_MARKERS = 256
_PSD_DB_FLOOR_V2_HZ = 1e-15

_COMPARISON_STYLES: tuple[tuple[str, str], ...] = (
    ("#0b5394", "-"),
    ("#cc0000", "--"),
    ("#38761d", "-."),
    ("#6a329f", ":"),
    ("#b45f06", "-"),
    ("#134f5c", "--"),
    ("#741b47", "-."),
)


@dataclass(frozen=True, slots=True)
class SchemeComparisonEntry:
    """Pre-computed signal, DC, and PSD results for fair multi-scheme comparison (FR-17)."""

    scheme: LineCodingScheme
    signal: EncodedSignal
    dc: DCMetrics
    psd_freq_hz: NDArray[np.float64]
    psd_v2_hz: NDArray[np.float64]


def _resolve_time_window(
    signal: EncodedSignal,
    start_bit: int,
    max_bits: int,
    time_unit: TimeUnit,
) -> tuple[int, int, int, int, float, str]:
    """Compute bounded ``[start_bit, end_bit)`` and sample slice indices."""
    total_bits = int(signal.padded_bits.size)
    clamped_start = max(0, min(int(start_bit), total_bits - 1))
    clamped_count = max(1, min(int(max_bits), _MAX_VISIBLE_PLOT_BITS))
    end_bit = min(total_bits, clamped_start + clamped_count)

    spb = signal.samples_per_bit
    start_sample = clamped_start * spb
    end_sample = end_bit * spb

    if time_unit == "ms":
        scale = 1e3
        unit_label = "ms"
    elif time_unit == "s":
        scale = 1.0
        unit_label = "s"
    else:
        raise ValueError(f"time_unit must be 'ms' or 's', got {time_unit!r}.")

    return clamped_start, end_bit, start_sample, end_sample, scale, unit_label


def plot_waveform(
    signal: EncodedSignal,
    *,
    start_bit: int = 0,
    max_bits: int = DEFAULT_PLOT_MAX_BITS,
    time_unit: TimeUnit = "ms",
    show_bit_boundaries: bool = True,
    show_symbol_boundaries: bool = False,
    show_bit_labels: bool = True,
) -> Figure:
    """Create a step-waveform figure with bit/symbol boundaries and padding region (FR-10)."""
    b0, b1, s0, s1, scale, unit_lbl = _resolve_time_window(
        signal,
        start_bit=start_bit,
        max_bits=max_bits,
        time_unit=time_unit,
    )
    fs = signal.sample_rate_hz
    rb = signal.bit_rate

    # Append exact right-edge endpoint (s1 / Fs) ONLY to plotted step coordinates
    y_slice = signal.samples_v[s0:s1]
    t_ext = (np.arange(s0, s1 + 1, dtype=np.float64) / fs) * scale
    y_ext = np.append(y_slice, y_slice[-1])

    fig = Figure(figsize=(10.5, 4.0), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)

    ax.step(
        t_ext,
        y_ext,
        where="post",
        color="#0b5394",
        linewidth=1.9,
        linestyle="-",
        label=f"Dạng sóng {signal.scheme.value}",
    )
    ax.axhline(0.0, color="#666666", linewidth=0.8, linestyle=":")

    # Highlight right-padded zero bits if visible in window
    orig_count = int(signal.original_bits.size)
    if signal.pad_count > 0 and b1 > orig_count:
        pad_start_bit = max(b0, orig_count)
        t_pad_0 = (float(pad_start_bit) / rb) * scale
        t_pad_1 = (float(b1) / rb) * scale
        ax.axvspan(
            t_pad_0,
            t_pad_1,
            facecolor="#f4cccc",
            edgecolor="#cc0000",
            alpha=0.28,
            hatch="//",
            label=f"Vùng đệm 0 ({signal.pad_count} bit pad)",
        )

    visible_bits = b1 - b0
    if show_bit_boundaries and visible_bits <= _MAX_VISIBLE_PLOT_BITS:
        bit_edges = (np.arange(b0, b1 + 1, dtype=np.float64) / rb) * scale
        for idx, edge in enumerate(bit_edges):
            ax.axvline(
                float(edge),
                color="#888888",
                linewidth=0.75,
                linestyle="--",
                alpha=0.55,
                label="Ranh giới bit (Tb)" if idx == 0 else None,
            )

    if show_symbol_boundaries and visible_bits <= _MAX_VISIBLE_PLOT_BITS:
        ts = signal.symbol_duration_s
        sym_start = int(np.ceil((float(b0) / rb) / ts - 1e-12))
        sym_end = int(np.floor((float(b1) / rb) / ts + 1e-12))
        if sym_end >= sym_start and (sym_end - sym_start) <= 2 * _MAX_VISIBLE_PLOT_BITS:
            sym_edges = np.arange(sym_start, sym_end + 1, dtype=np.float64) * ts * scale
            for idx, edge in enumerate(sym_edges):
                ax.axvline(
                    float(edge),
                    color="#38761d",
                    linewidth=0.7,
                    linestyle=":",
                    alpha=0.6,
                    label="Ranh giới symbol/chip (Ts)" if idx == 0 else None,
                )

    max_v = max(float(np.max(np.abs(signal.samples_v))), signal.amplitude_v)
    y_top = (
        max_v * 1.32 if show_bit_labels and visible_bits <= _MAX_BIT_TEXT_LABELS else max_v * 1.2
    )
    ax.set_ylim(-max_v * 1.2, y_top)
    ax.set_xlim(float(t_ext[0]), float(t_ext[-1]))

    if show_bit_labels and visible_bits <= _MAX_BIT_TEXT_LABELS:
        y_text = max_v * 1.13
        for bit_idx in range(b0, b1):
            t_center = ((float(bit_idx) + 0.5) / rb) * scale
            bit_val = int(signal.padded_bits[bit_idx])
            is_pad = bit_idx >= orig_count
            lbl = f"{bit_val}p" if is_pad else f"{bit_val}"
            ax.text(
                t_center,
                y_text,
                lbl,
                ha="center",
                va="center",
                fontsize=8.5,
                fontweight="bold" if not is_pad else "normal",
                color="#990000" if is_pad else "#1f1f1f",
            )

    ax.set_title(
        f"Miền thời gian — {signal.scheme.value} (bit {b0}..{b1 - 1} / {signal.padded_bits.size})"
    )
    ax.set_xlabel(f"Thời gian ({unit_lbl})")
    ax.set_ylabel("Điện áp (V)")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.9)
    return fig


def plot_spectrum(
    freq_hz: NDArray[np.float64],
    amplitude_v: NDArray[np.float64],
    psd_freq_hz: NDArray[np.float64],
    density_v2_hz: NDArray[np.float64],
    *,
    bit_rate: float,
    dc: DCMetrics | None = None,
    normalized_freq: bool = False,
    psd_db: bool = False,
    max_rb_multiple: float | None = 6.0,
) -> Figure:
    """Create a 2-panel one-sided FFT amplitude (V) and PSD (V²/Hz or dB) figure (FR-11..13)."""
    if normalized_freq:
        x_amp = freq_hz / bit_rate
        x_psd = psd_freq_hz / bit_rate
        x_label = "Tần số chuẩn hóa (f / Rb)"
        x_cap = max_rb_multiple if max_rb_multiple is not None else float(x_psd[-1])
    else:
        x_amp = freq_hz
        x_psd = psd_freq_hz
        x_label = "Tần số f (Hz)"
        x_cap = max_rb_multiple * bit_rate if max_rb_multiple is not None else float(x_psd[-1])

    x_max = min(float(x_psd[-1]), max(float(x_cap), float(x_psd[1]) if x_psd.size > 1 else 1.0))

    fig = Figure(figsize=(10.5, 6.2), layout="constrained")
    ax_fft, ax_psd = fig.subplots(2, 1, sharex=True)

    # Top panel: One-sided FFT amplitude in V
    ax_fft.plot(
        x_amp,
        amplitude_v,
        color="#1155cc",
        linewidth=1.4,
        linestyle="-",
        label="Biên độ FFT một phía |X(f)| (V)",
    )
    ax_fft.plot(
        [float(x_amp[0])],
        [float(amplitude_v[0])],
        marker="D",
        markersize=6,
        linestyle="None",
        color="#cc0000",
        label=f"Thành phần DC (f=0): {float(amplitude_v[0]):.4g} V",
    )
    ax_fft.set_ylabel("Biên độ (V)")
    dc_note = (
        f" | DC mean = {dc.mean_v:+.4g} V ({dc.dc_fraction * 100.0:.2f}% công suất)"
        if dc is not None
        else ""
    )
    ax_fft.set_title(f"Phổ biên độ một phía FFT (ước lượng bản ghi hữu hạn){dc_note}")
    ax_fft.grid(True, linestyle=":", alpha=0.45)
    ax_fft.legend(loc="upper right", fontsize=8.5)

    # Bottom panel: One-sided PSD periodogram in V^2/Hz or plotting-only dB
    if psd_db:
        # Copy-based floor strictly for logarithmic visualization; density_v2_hz is untouched
        y_psd = 10.0 * np.log10(np.maximum(density_v2_hz, _PSD_DB_FLOOR_V2_HZ))
        y_psd_label = "PSD (dB re 1 V²/Hz)"
        psd_curve_lbl = "Mật độ phổ công suất PSD (dB, sàn vẽ 1e-15 V²/Hz)"
    else:
        y_psd = density_v2_hz
        y_psd_label = "PSD (V²/Hz)"
        psd_curve_lbl = "Mật độ phổ công suất Periodogram (V²/Hz)"

    ax_psd.plot(
        x_psd,
        y_psd,
        color="#38761d",
        linewidth=1.4,
        linestyle="-",
        label=psd_curve_lbl,
    )
    ax_psd.plot(
        [float(x_psd[0])],
        [float(y_psd[0])],
        marker="s",
        markersize=5.5,
        linestyle="None",
        color="#cc0000",
        label="Mật độ tại f = 0 (DC bin)",
    )
    if x_max > 0.0:
        ax_psd.set_xlim(0.0, x_max)
    ax_psd.set_xlabel(x_label)
    ax_psd.set_ylabel(y_psd_label)
    ax_psd.set_title("Mật độ phổ công suất một phía (One-sided Periodogram, không khử DC)")
    ax_psd.grid(True, linestyle=":", alpha=0.45)
    ax_psd.legend(loc="upper right", fontsize=8.5)
    return fig


def plot_baseline(
    signal: EncodedSignal,
    baseline_result: BaselineResult,
    *,
    start_bit: int = 0,
    max_bits: int = DEFAULT_PLOT_MAX_BITS,
    time_unit: TimeUnit = "ms",
) -> Figure:
    """Create an overlay of original waveform, RC baseline wander, and received output (FR-14)."""
    b0, b1, s0, s1, scale, unit_lbl = _resolve_time_window(
        signal,
        start_bit=start_bit,
        max_bits=max_bits,
        time_unit=time_unit,
    )
    fs = signal.sample_rate_hz
    t_ext = (np.arange(s0, s1 + 1, dtype=np.float64) / fs) * scale
    x_slice = signal.samples_v[s0:s1]
    x_ext = np.append(x_slice, x_slice[-1])
    t_slice = signal.time_s[s0:s1] * scale
    base_slice = baseline_result.baseline_v[s0:s1]
    rec_slice = baseline_result.received_v[s0:s1]

    fig = Figure(figsize=(10.5, 4.2), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)

    ax.step(
        t_ext,
        x_ext,
        where="post",
        color="#666666",
        linewidth=1.3,
        linestyle=":",
        label="Tín hiệu gốc x(t) (V)",
    )
    ax.plot(
        t_slice,
        base_slice,
        color="#cc0000",
        linewidth=2.0,
        linestyle="--",
        label=f"Đường nền trôi b(t) (τ/Tb = {baseline_result.tau_over_tb:g})",
    )
    ax.plot(
        t_slice,
        rec_slice,
        color="#0b5394",
        linewidth=1.7,
        linestyle="-",
        label="Tín hiệu thu sau ghép AC y(t) = x(t) − b(t) (V)",
    )
    ax.axhline(0.0, color="#333333", linewidth=0.75, linestyle="-.")

    ax.set_title(
        f"Trôi đường nền RC (Baseline Wandering) — {signal.scheme.value} (bit {b0}..{b1 - 1})"
    )
    ax.set_xlabel(f"Thời gian ({unit_lbl})")
    ax.set_ylabel("Điện áp (V)")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.legend(loc="best", fontsize=8.5, framealpha=0.9)
    return fig


def plot_clock_desync(
    signal: EncodedSignal,
    clock_result: ClockDesyncResult,
    *,
    received: NDArray[np.float64] | None = None,
    start_bit: int = 0,
    max_bits: int = DEFAULT_PLOT_MAX_BITS,
    time_unit: TimeUnit = "ms",
) -> Figure:
    """Create a receiver clock sampling plot showing nominal vs shifted decision points (FR-15)."""
    b0, b1, s0, s1, scale, unit_lbl = _resolve_time_window(
        signal,
        start_bit=start_bit,
        max_bits=max_bits,
        time_unit=time_unit,
    )
    fs = signal.sample_rate_hz
    t_min_s = float(s0) / fs
    t_max_s = float(s1) / fs

    wave_src = signal.samples_v if received is None else received
    t_slice = signal.time_s[s0:s1] * scale
    y_slice = wave_src[s0:s1]

    fig = Figure(figsize=(10.5, 4.3), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)

    if received is None:
        t_ext = (np.arange(s0, s1 + 1, dtype=np.float64) / fs) * scale
        y_ext = np.append(y_slice, y_slice[-1])
        ax.step(
            t_ext,
            y_ext,
            where="post",
            color="#0b5394",
            linewidth=1.5,
            linestyle="-",
            label="Tín hiệu đưa vào bộ lấy mẫu thu",
        )
    else:
        ax.plot(
            t_slice,
            y_slice,
            color="#0b5394",
            linewidth=1.5,
            linestyle="-",
            label="Tín hiệu đưa vào bộ lấy mẫu thu",
        )
    ax.axhline(0.0, color="#666666", linewidth=0.75, linestyle=":")

    # Filter nominal and actual markers to visible time window and cap count for readability
    nom_in = (clock_result.nominal_times_s >= t_min_s) & (clock_result.nominal_times_s <= t_max_s)
    nom_idx = np.flatnonzero(nom_in)[:_MAX_CLOCK_MARKERS]
    if nom_idx.size > 0:
        ax.plot(
            clock_result.nominal_times_s[nom_idx] * scale,
            clock_result.expected_levels_v[nom_idx],
            linestyle="None",
            marker="^",
            markersize=5.5,
            markerfacecolor="none",
            markeredgecolor="#555555",
            label="Tâm lấy mẫu danh định (Nominal)",
        )

    act_in = (
        clock_result.valid_mask
        & (clock_result.sample_times_s >= t_min_s)
        & (clock_result.sample_times_s <= t_max_s)
    )
    ok_idx = np.flatnonzero(act_in & ~clock_result.mismatch_mask)[:_MAX_CLOCK_MARKERS]
    err_idx = np.flatnonzero(act_in & clock_result.mismatch_mask)[:_MAX_CLOCK_MARKERS]

    if ok_idx.size > 0:
        ax.plot(
            clock_result.sample_times_s[ok_idx] * scale,
            clock_result.sampled_values_v[ok_idx],
            linestyle="None",
            marker="o",
            markersize=5.5,
            color="#274e13",
            label="Điểm lấy mẫu hợp lệ (khớp mức)",
        )
    if err_idx.size > 0:
        ax.plot(
            clock_result.sample_times_s[err_idx] * scale,
            clock_result.sampled_values_v[err_idx],
            linestyle="None",
            marker="X",
            markersize=7.5,
            color="#cc0000",
            label="Điểm lấy mẫu sai khác mức quyết định (Mismatch)",
        )

    ax.set_title(
        f"Lấy mẫu xung nhịp vòng hở — ppm={clock_result.ppm:+g}, "
        f"pha={clock_result.phase_offset:+g} Ts (bit {b0}..{b1 - 1})"
    )
    ax.set_xlabel(f"Thời gian ({unit_lbl})")
    ax.set_ylabel("Điện áp (V)")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.legend(loc="best", fontsize=8.5, framealpha=0.9)
    return fig


def plot_psd_comparison(
    entries: Sequence[SchemeComparisonEntry],
    *,
    bit_rate: float,
    normalized_freq: bool = False,
    psd_db: bool = False,
    max_rb_multiple: float | None = 4.0,
) -> Figure:
    """Overlay one-sided PSD curves across schemes under shared Fs and duration (FR-17)."""
    if not entries:
        raise ValueError("entries must contain at least one SchemeComparisonEntry.")

    fig = Figure(figsize=(10.5, 4.6), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)

    x_last = 1.0
    for idx, entry in enumerate(entries):
        color, linestyle = _COMPARISON_STYLES[idx % len(_COMPARISON_STYLES)]
        x_vals = entry.psd_freq_hz / bit_rate if normalized_freq else entry.psd_freq_hz
        x_last = float(x_vals[-1])
        if psd_db:
            y_vals = 10.0 * np.log10(np.maximum(entry.psd_v2_hz, _PSD_DB_FLOOR_V2_HZ))
        else:
            y_vals = entry.psd_v2_hz

        lw = 2.0 if idx >= 4 else 1.5
        ax.plot(
            x_vals,
            y_vals,
            color=color,
            linestyle=linestyle,
            linewidth=lw,
            label=f"{entry.scheme.value} (P={entry.dc.total_power_v2:.3g} V²)",
        )

    if max_rb_multiple is not None:
        cap = max_rb_multiple if normalized_freq else max_rb_multiple * bit_rate
        x_limit = min(x_last, cap)
    else:
        x_limit = x_last
    if x_limit > 0.0:
        ax.set_xlim(0.0, x_limit)

    ax.set_xlabel("Tần số chuẩn hóa (f / Rb)" if normalized_freq else "Tần số f (Hz)")
    ax.set_ylabel("PSD (dB re 1 V²/Hz)" if psd_db else "PSD (V²/Hz)")
    ax.set_title("So sánh mật độ phổ công suất PSD (cùng chuỗi đệm bội 8, cùng Rb, A, Fs)")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.legend(loc="upper right", fontsize=8.5, ncol=2, framealpha=0.9)
    return fig


def figure_to_png_bytes(fig: Figure, *, dpi: int = 150) -> bytes:
    """Serialize a Matplotlib ``Figure`` to in-memory PNG bytes without disk writes (FR-18)."""
    if dpi < 36 or dpi > 600:
        raise ValueError(f"dpi must be between 36 and 600, got {dpi}.")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi)
    return buf.getvalue()
