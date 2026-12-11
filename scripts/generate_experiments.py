"""Reproducible academic experiment generator for Digital Line Coding & Signal Visualizer.

Runs EXP-01 through EXP-09 using the project's existing public APIs without starting
Streamlit, producing publication-quality PNG figures and compact CSV summary tables
under ``docs/assets/``.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.metadata
import importlib.resources
import json
import platform
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from linecoding import (
    BitPatternMode,
    BitSourceMode,
    ClockSource,
    LineCodingScheme,
    PsdWindow,
    SimulationConfig,
    amplitude_spectrum,
    dc_metrics,
    encode,
    generate_bits,
    load_8b6t_codebook,
    parse_bits,
    periodogram,
    simulate_baseline,
    simulate_clock,
)
from linecoding.plots import (
    figure_to_png_bytes,
    plot_spectrum,
    plot_waveform,
)
from linecoding.ui import execute_simulation, signal_to_csv_bytes

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "docs" / "assets"
WAVEFORMS_DIR = ASSETS_DIR / "waveforms"
SPECTRA_DIR = ASSETS_DIR / "spectra"
EXPERIMENTS_DIR = ASSETS_DIR / "experiments"
DIAGRAMS_DIR = ASSETS_DIR / "diagrams"
SCREENSHOTS_DIR = ASSETS_DIR / "screenshots"

ALL_SCHEMES: tuple[LineCodingScheme, ...] = tuple(LineCodingScheme)
SCHEME_COLORS: dict[LineCodingScheme, str] = {
    LineCodingScheme.NRZ_L: "#0b5394",
    LineCodingScheme.NRZ_I: "#cc0000",
    LineCodingScheme.MANCHESTER: "#38761d",
    LineCodingScheme.DIFF_MANCHESTER: "#6a329f",
    LineCodingScheme.TWO_B_ONE_Q: "#b45f06",
    LineCodingScheme.EIGHT_B_SIX_T: "#134f5c",
    LineCodingScheme.MLT_3: "#741b47",
}
SCHEME_STYLES: dict[LineCodingScheme, str] = {
    LineCodingScheme.NRZ_L: "-",
    LineCodingScheme.NRZ_I: "--",
    LineCodingScheme.MANCHESTER: "-.",
    LineCodingScheme.DIFF_MANCHESTER: ":",
    LineCodingScheme.TWO_B_ONE_Q: "-",
    LineCodingScheme.EIGHT_B_SIX_T: "--",
    LineCodingScheme.MLT_3: "-.",
}

EXP01_BITSTRING = "1011001001101001"  # 16 bits (multiple of 8 -> zero padding for all 7 schemes)
COMMON_RB = 1000.0
COMMON_AMPLITUDE = 1.0
COMMON_SPB = 60
COMMON_SEED = 42
DPI = 180


def _ensure_dirs() -> None:
    for directory in (
        WAVEFORMS_DIR,
        SPECTRA_DIR,
        EXPERIMENTS_DIR,
        DIAGRAMS_DIR,
        SCREENSHOTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)


def _save_fig(fig: Figure, path: Path) -> None:
    try:
        fig.savefig(path, format="png", dpi=DPI)
    finally:
        plt.close(fig)


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _max_constant_run(levels: np.ndarray) -> int:
    """Return the longest run of consecutive equal emitted level intervals."""
    if levels.size == 0:
        return 0
    best = 1
    current = 1
    for idx in range(1, levels.size):
        if np.isclose(levels[idx], levels[idx - 1], rtol=1e-12, atol=1e-12):
            current += 1
            if current > best:
                best = current
        else:
            current = 1
    return best


def run_exp01_waveforms() -> dict[LineCodingScheme, Any]:
    """EXP-01: Compare all 7 encoding schemes on the same 16-bit sequence."""
    bits = parse_bits(EXP01_BITSTRING)
    signals = {
        scheme: encode(
            bits,
            scheme,
            bit_rate=COMMON_RB,
            amplitude_v=COMMON_AMPLITUDE,
            samples_per_bit=COMMON_SPB,
        )
        for scheme in ALL_SCHEMES
    }

    fig = Figure(figsize=(11.5, 11.2), layout="constrained")
    axes = fig.subplots(len(ALL_SCHEMES), 1, sharex=True)

    bit_edges_ms = np.arange(bits.size + 1, dtype=np.float64) * (1e3 / COMMON_RB)

    for idx, (scheme, ax) in enumerate(zip(ALL_SCHEMES, axes, strict=True)):
        sig = signals[scheme]
        t_ext = (np.arange(sig.n_samples + 1, dtype=np.float64) / sig.sample_rate_hz) * 1e3
        y_ext = np.append(sig.samples_v, sig.samples_v[-1])

        ax.step(
            t_ext,
            y_ext,
            where="post",
            color=SCHEME_COLORS[scheme],
            linewidth=1.7,
            label=f"{scheme.value} (Rs = {sig.symbol_rate_baud:g} baud, {sig.n_levels} mức)",
        )
        ax.axhline(0.0, color="#777777", linewidth=0.7, linestyle=":")
        for edge in bit_edges_ms:
            ax.axvline(float(edge), color="#bbbbbb", linewidth=0.6, linestyle="--", alpha=0.65)

        max_v = max(float(np.max(np.abs(sig.samples_v))), COMMON_AMPLITUDE)
        y_top = max_v * 1.42 if idx == 0 else max_v * 1.25
        ax.set_ylim(-max_v * 1.25, y_top)
        ax.set_ylabel("V", fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.35)
        ax.legend(loc="upper right", fontsize=8.2, framealpha=0.92)

        if idx == 0:
            for bit_idx, bit_val in enumerate(bits):
                ax.text(
                    (bit_idx + 0.5) * (1e3 / COMMON_RB),
                    max_v * 1.2,
                    str(int(bit_val)),
                    ha="center",
                    va="center",
                    fontsize=8.5,
                    fontweight="bold",
                    color="#1f1f1f",
                )

    axes[-1].set_xlim(0.0, float(bit_edges_ms[-1]))
    axes[-1].set_xlabel("Thời gian (ms)", fontsize=10)
    fig.suptitle(
        f"EXP-01: So sánh dạng sóng miền thời gian của 7 kỹ thuật mã hóa\n"
        f"Chuỗi 16 bit: {EXP01_BITSTRING} | Rb = {COMMON_RB:g} bit/s, "
        f"A = {COMMON_AMPLITUDE:g} V, SPB = {COMMON_SPB} (Fs = {COMMON_RB * COMMON_SPB:g} Hz)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig, WAVEFORMS_DIR / "exp01_waveforms_16bit.png")

    rows = []
    for scheme in ALL_SCHEMES:
        sig = signals[scheme]
        dc = dc_metrics(sig)
        rows.append(
            {
                "scheme": scheme.value,
                "original_bits": sig.original_bits.size,
                "padded_bits": sig.padded_bits.size,
                "pad_count": sig.pad_count,
                "n_levels": sig.n_levels,
                "samples_per_symbol": sig.samples_per_symbol,
                "symbol_rate_baud": f"{sig.symbol_rate_baud:.2f}",
                "symbol_duration_ms": f"{sig.symbol_duration_s * 1e3:.4f}",
                "duration_ms": f"{sig.duration_s * 1e3:.2f}",
                "n_samples": sig.n_samples,
                "min_v": f"{float(np.min(sig.levels_v)):.2f}",
                "max_v": f"{float(np.max(sig.levels_v)):.2f}",
                "mean_v": f"{dc.mean_v:+.6f}",
                "total_power_v2": f"{dc.total_power_v2:.6f}",
                "transitions_count": sig.transitions_count,
                "transitions_per_bit": f"{sig.transitions_per_bit:.4f}",
            }
        )
    _write_csv(
        EXPERIMENTS_DIR / "exp01_waveforms_summary.csv",
        list(rows[0].keys()),
        rows,
    )
    return signals


def run_exp02_fft(signals: dict[LineCodingScheme, Any]) -> None:
    """EXP-02: One-sided FFT amplitude spectrum comparison on the 16-bit sequence."""
    fig = Figure(figsize=(11.5, 9.8), layout="constrained")
    axes = fig.subplots(len(ALL_SCHEMES), 1, sharex=True)

    rows = []
    for scheme, ax in zip(ALL_SCHEMES, axes, strict=True):
        sig = signals[scheme]
        freq_hz, amp_v = amplitude_spectrum(sig)
        df_hz = sig.sample_rate_hz / float(sig.n_samples)
        dc_amp = float(amp_v[0])
        non_dc_idx = int(np.argmax(amp_v[1:])) + 1
        dom_freq_hz = float(freq_hz[non_dc_idx])
        dom_amp_v = float(amp_v[non_dc_idx])

        mask = freq_hz <= 4.0 * COMMON_RB
        ax.stem(
            freq_hz[mask] / 1e3,
            amp_v[mask],
            linefmt=SCHEME_COLORS[scheme],
            markerfmt=" ",
            basefmt=" ",
        )
        ax.plot(
            freq_hz[mask] / 1e3,
            amp_v[mask],
            color=SCHEME_COLORS[scheme],
            linewidth=1.1,
            alpha=0.85,
            label=(
                f"{scheme.value} | DC={dc_amp:.3f} V | "
                f"Đỉnh f={dom_freq_hz:g} Hz ({dom_amp_v:.3f} V)"
            ),
        )
        ax.plot([0.0], [dc_amp], marker="D", markersize=5, color="#cc0000", linestyle="None")
        ax.set_ylabel("Biên độ (V)", fontsize=8.5)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

        rows.append(
            {
                "scheme": scheme.value,
                "n_samples": sig.n_samples,
                "df_hz": f"{df_hz:.4f}",
                "dc_amplitude_v": f"{dc_amp:.6f}",
                "dominant_non_dc_freq_hz": f"{dom_freq_hz:.2f}",
                "dominant_non_dc_norm_f_rb": f"{dom_freq_hz / COMMON_RB:.4f}",
                "dominant_non_dc_amp_v": f"{dom_amp_v:.6f}",
            }
        )

    axes[-1].set_xlim(0.0, 4.0)
    axes[-1].set_xlabel(
        "Tần số f (kHz) [tương ứng f / Rb từ 0 đến 4 với Rb = 1000 bit/s]", fontsize=9.5
    )
    fig.suptitle(
        f"EXP-02: Phổ biên độ FFT một phía (One-sided, không cửa sổ, N = 960, Δf = 62.5 Hz)\n"
        f"Cùng chuỗi 16 bit ({EXP01_BITSTRING}), Rb = 1000 bit/s, A = 1.0 V, Fs = 60 kHz",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig, SPECTRA_DIR / "exp02_fft_16bit.png")
    _write_csv(EXPERIMENTS_DIR / "exp02_fft_summary.csv", list(rows[0].keys()), rows)


def run_exp03_psd() -> None:
    """EXP-03: PSD periodogram comparison on a 4096-bit deterministic random bitstream."""
    bits = generate_bits(BitPatternMode.RANDOM, 4096, seed=COMMON_SEED)
    signals = {
        scheme: encode(
            bits,
            scheme,
            bit_rate=COMMON_RB,
            amplitude_v=COMMON_AMPLITUDE,
            samples_per_bit=COMMON_SPB,
        )
        for scheme in ALL_SCHEMES
    }

    rows = []
    # Plot both linear and dB scale using actual periodogram output (not ensemble PSD).
    fig = Figure(figsize=(11.5, 7.6), layout="constrained")
    ax_lin, ax_db = fig.subplots(2, 1, sharex=True)

    # Downsample display by taking bin-block average ONLY for visual envelope? Better: plot
    # exact periodogram with thin alpha or plot each scheme cleanly. With 4096 bits, 0..4 Rb has
    # 4000 / 0.24414 = 16,384 bins; plotting raw values directly works well in Agg!
    for scheme in ALL_SCHEMES:
        sig = signals[scheme]
        df_hz = sig.sample_rate_hz / float(sig.n_samples)
        for win in (PsdWindow.BOXCAR, PsdWindow.HANN):
            f_hz, psd = periodogram(sig, window=win)
            parseval_integral = float(np.sum(psd) * df_hz)
            if win is PsdWindow.BOXCAR:
                expected_power = float(np.mean(sig.samples_v**2))
            else:
                n = np.arange(sig.n_samples, dtype=np.float64)
                w = 0.5 - 0.5 * np.cos(2.0 * np.pi * n / float(sig.n_samples))
                expected_power = float(np.sum((sig.samples_v * w) ** 2) / np.sum(w**2))
            rel_err = abs(parseval_integral - expected_power) / max(expected_power, 1e-15)
            peak_idx = int(np.argmax(psd))
            # Compute 90% cumulative power frequency (explicit finite-record occupied bandwidth)
            cum_power = np.cumsum(psd) * df_hz
            bw90_idx = int(np.searchsorted(cum_power, 0.90 * parseval_integral))
            bw90_idx = min(bw90_idx, f_hz.size - 1)
            bw90_hz = float(f_hz[bw90_idx])

            rows.append(
                {
                    "scheme": scheme.value,
                    "window": win.value,
                    "n_samples": sig.n_samples,
                    "df_hz": f"{df_hz:.6f}",
                    "dc_psd_v2_hz": f"{float(psd[0]):.6e}",
                    "peak_freq_hz": f"{float(f_hz[peak_idx]):.4f}",
                    "peak_psd_v2_hz": f"{float(psd[peak_idx]):.6e}",
                    "parseval_integral_v2": f"{parseval_integral:.8f}",
                    "expected_windowed_power_v2": f"{expected_power:.8f}",
                    "parseval_rel_error": f"{rel_err:.3e}",
                    "bw_90pct_hz": f"{bw90_hz:.2f}",
                    "bw_90pct_f_rb": f"{bw90_hz / COMMON_RB:.4f}",
                }
            )

            if win is PsdWindow.BOXCAR:
                mask = f_hz <= 4.0 * COMMON_RB
                # Group 64 adjacent bins for clean visual curve overlay (explicitly noted in title)
                # while keeping exact raw periodogram for single-scheme comparison below.
                f_sub = f_hz[mask]
                p_sub = psd[mask]
                blk = 64
                m_blk = f_sub.size // blk
                f_avg = f_sub[: m_blk * blk].reshape(m_blk, blk).mean(axis=1) / COMMON_RB
                p_avg = p_sub[: m_blk * blk].reshape(m_blk, blk).mean(axis=1)
                p_db = 10.0 * np.log10(np.maximum(p_avg, 1e-15))

                ax_lin.plot(
                    f_avg,
                    p_avg,
                    color=SCHEME_COLORS[scheme],
                    linestyle=SCHEME_STYLES[scheme],
                    linewidth=1.5,
                    label=(
                        f"{scheme.value} (P={expected_power:.3f} V², "
                        f"BW90={bw90_hz / COMMON_RB:.2f} Rb)"
                    ),
                )
                ax_db.plot(
                    f_avg,
                    p_db,
                    color=SCHEME_COLORS[scheme],
                    linestyle=SCHEME_STYLES[scheme],
                    linewidth=1.5,
                    label=scheme.value,
                )

    ax_lin.set_ylabel("PSD (V²/Hz)", fontsize=9.5)
    ax_lin.set_title(
        "Thang tuyến tính (trung bình từng khối 64 bin từ Periodogram hữu hạn để dễ quan sát)"
    )
    ax_lin.grid(True, linestyle=":", alpha=0.4)
    ax_lin.legend(loc="upper right", fontsize=8.0, ncol=2, framealpha=0.92)

    ax_db.set_xlim(0.0, 4.0)
    ax_db.set_ylim(-75.0, 5.0)
    ax_db.set_xlabel("Tần số chuẩn hóa (f / Rb)", fontsize=10)
    ax_db.set_ylabel("PSD (dB re 1 V²/Hz)", fontsize=9.5)
    ax_db.set_title("Thang logarit dB (re 1 V²/Hz, sàn vẽ 1e-15 V²/Hz)")
    ax_db.grid(True, linestyle=":", alpha=0.4)
    ax_db.legend(loc="upper right", fontsize=8.0, ncol=4, framealpha=0.92)

    fig.suptitle(
        "EXP-03: So sánh mật độ phổ công suất (Periodogram PSD, cửa sổ Boxcar)\n"
        "Chuỗi ngẫu nhiên 4096 bit (seed = 42), Rb = 1000 bit/s, A = 1.0 V, SPB = 60 "
        "(N = 245,760, Δf = 0.244 Hz)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig, SPECTRA_DIR / "exp03_psd_random_4096_boxcar.png")

    # Second figure: Boxcar vs Hann comparison on NRZ-L & Manchester (raw finite periodogram)
    fig2 = Figure(figsize=(11.0, 5.2), layout="constrained")
    ax1, ax2 = fig2.subplots(1, 2, sharey=True)
    for ax, scheme in zip(
        (ax1, ax2), (LineCodingScheme.NRZ_L, LineCodingScheme.MANCHESTER), strict=True
    ):
        sig = signals[scheme]
        for win, color, style in (
            (PsdWindow.BOXCAR, "#0b5394", "-"),
            (PsdWindow.HANN, "#cc0000", "--"),
        ):
            f_hz, psd = periodogram(sig, window=win)
            mask = f_hz <= 4.0 * COMMON_RB
            f_sub = f_hz[mask]
            p_sub = psd[mask]
            blk = 64
            m_blk = f_sub.size // blk
            f_avg = f_sub[: m_blk * blk].reshape(m_blk, blk).mean(axis=1) / COMMON_RB
            p_avg = p_sub[: m_blk * blk].reshape(m_blk, blk).mean(axis=1)
            p_db = 10.0 * np.log10(np.maximum(p_avg, 1e-15))
            ax.plot(
                f_avg,
                p_db,
                color=color,
                linestyle=style,
                linewidth=1.5,
                label=f"Cửa sổ {win.value}",
            )
        ax.set_xlim(0.0, 4.0)
        ax.set_ylim(-80.0, 5.0)
        ax.set_title(f"{scheme.value} (4096 bit, seed = 42)")
        ax.set_xlabel("Tần số chuẩn hóa (f / Rb)")
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="upper right", fontsize=8.5)
    ax1.set_ylabel("PSD (dB re 1 V²/Hz)")
    fig2.suptitle(
        "EXP-03b: Đối chiếu cửa sổ Boxcar và Hann trên ước lượng Periodogram hữu hạn",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig2, SPECTRA_DIR / "exp03_psd_hann_vs_boxcar.png")

    _write_csv(EXPERIMENTS_DIR / "exp03_psd_summary.csv", list(rows[0].keys()), rows)


def run_exp04_dc() -> None:
    """EXP-04: DC component analysis across 4 bitstream patterns and all 7 schemes."""
    patterns = (
        ("all_zeros", BitPatternMode.ALL_ZEROS, "Toàn bit 0"),
        ("all_ones", BitPatternMode.ALL_ONES, "Toàn bit 1"),
        ("alternating", BitPatternMode.ALTERNATING, "Xen kẽ 0101..."),
        ("random_s42", BitPatternMode.RANDOM, "Ngẫu nhiên (seed=42)"),
    )
    length = 256
    rows = []
    dc_frac_matrix = np.zeros((len(ALL_SCHEMES), len(patterns)), dtype=np.float64)

    for p_idx, (p_key, p_mode, _p_lbl) in enumerate(patterns):
        bits = generate_bits(p_mode, length, seed=COMMON_SEED)
        for s_idx, scheme in enumerate(ALL_SCHEMES):
            sig = encode(
                bits,
                scheme,
                bit_rate=COMMON_RB,
                amplitude_v=COMMON_AMPLITUDE,
                samples_per_bit=COMMON_SPB,
            )
            dc = dc_metrics(sig, threshold=0.01)
            dc_frac_matrix[s_idx, p_idx] = dc.dc_fraction * 100.0
            rows.append(
                {
                    "pattern": p_key,
                    "scheme": scheme.value,
                    "bit_length": length,
                    "mean_v": f"{dc.mean_v:+.6f}",
                    "dc_power_v2": f"{dc.dc_power_v2:.6f}",
                    "total_power_v2": f"{dc.total_power_v2:.6f}",
                    "dc_fraction_pct": f"{dc.dc_fraction * 100.0:.4f}",
                    "has_dc": str(dc.has_dc),
                }
            )

    fig = Figure(figsize=(11.5, 5.4), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)
    x = np.arange(len(ALL_SCHEMES), dtype=np.float64)
    width = 0.2
    bar_colors = ("#0b5394", "#cc0000", "#38761d", "#b45f06")
    bar_hatches = ("", "//", "..", "xx")

    for p_idx, (_p_key, _p_mode, p_lbl) in enumerate(patterns):
        offset = (p_idx - 1.5) * width
        ax.bar(
            x + offset,
            dc_frac_matrix[:, p_idx],
            width=width,
            color=bar_colors[p_idx],
            hatch=bar_hatches[p_idx],
            edgecolor="#222222",
            linewidth=0.6,
            label=p_lbl,
        )

    ax.axhline(
        1.0, color="#cc0000", linestyle="--", linewidth=1.0, label="Ngưỡng phát hiện DC (1%)"
    )
    ax.set_xticks(x)
    ax.set_xticklabels([s.value for s in ALL_SCHEMES], fontsize=9)
    ax.set_ylabel("Tỷ phần công suất DC (%)", fontsize=10)
    ax.set_ylim(0.0, 112.0)
    ax.set_title(
        "EXP-04: Tỷ phần công suất thành phần DC của 7 kỹ thuật mã hóa trên 4 loại chuỗi (256 bit)",
        fontsize=11,
        fontweight="bold",
    )
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="upper right", fontsize=8.5, ncol=2)
    _save_fig(fig, EXPERIMENTS_DIR / "exp04_dc_analysis.png")
    _write_csv(EXPERIMENTS_DIR / "exp04_dc_analysis.csv", list(rows[0].keys()), rows)


def run_exp05_transitions() -> None:
    """EXP-05: Transition density and longest constant-voltage run comparison."""
    patterns = (
        ("all_zeros", BitPatternMode.ALL_ZEROS, "Toàn bit 0"),
        ("all_ones", BitPatternMode.ALL_ONES, "Toàn bit 1"),
        ("long_runs_L16", BitPatternMode.LONG_RUNS, "Long Runs (L=16)"),
        ("alternating", BitPatternMode.ALTERNATING, "Xen kẽ 0101..."),
        ("random_s42", BitPatternMode.RANDOM, "Ngẫu nhiên (seed=42)"),
    )
    length = 256
    rows = []
    density_mat = np.zeros((len(ALL_SCHEMES), len(patterns)), dtype=np.float64)

    for p_idx, (p_key, p_mode, _p_lbl) in enumerate(patterns):
        bits = generate_bits(p_mode, length, seed=COMMON_SEED, run_length=16)
        for s_idx, scheme in enumerate(ALL_SCHEMES):
            sig = encode(
                bits,
                scheme,
                bit_rate=COMMON_RB,
                amplitude_v=COMMON_AMPLITUDE,
                samples_per_bit=COMMON_SPB,
            )
            max_run = _max_constant_run(sig.levels_v)
            density_mat[s_idx, p_idx] = sig.transitions_per_bit
            rows.append(
                {
                    "pattern": p_key,
                    "scheme": scheme.value,
                    "bit_length": length,
                    "n_levels": sig.n_levels,
                    "transitions_count": sig.transitions_count,
                    "transitions_per_bit": f"{sig.transitions_per_bit:.4f}",
                    "max_constant_level_run": max_run,
                    "max_constant_duration_ms": f"{max_run * sig.symbol_duration_s * 1e3:.3f}",
                }
            )

    fig = Figure(figsize=(11.5, 5.4), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)
    x = np.arange(len(ALL_SCHEMES), dtype=np.float64)
    width = 0.16
    colors = ("#0b5394", "#cc0000", "#6a329f", "#38761d", "#b45f06")
    for p_idx, (_k, _m, p_lbl) in enumerate(patterns):
        offset = (p_idx - 2.0) * width
        ax.bar(
            x + offset,
            density_mat[:, p_idx],
            width=width,
            color=colors[p_idx],
            edgecolor="#222222",
            linewidth=0.5,
            label=p_lbl,
        )

    ax.set_xticks(x)
    ax.set_xticklabels([s.value for s in ALL_SCHEMES], fontsize=9)
    ax.set_ylabel("Mật độ chuyển mức (chuyển mức / bit)", fontsize=10)
    ax.set_ylim(0.0, 2.25)
    ax.set_title(
        "EXP-05: Mật độ chuyển mức của 7 kỹ thuật mã hóa trên các mẫu chuỗi bit (256 bit)",
        fontsize=11,
        fontweight="bold",
    )
    ax.grid(True, axis="y", linestyle=":", alpha=0.45)
    ax.legend(loc="upper right", fontsize=8.5, ncol=3)
    _save_fig(fig, EXPERIMENTS_DIR / "exp05_transitions.png")
    _write_csv(EXPERIMENTS_DIR / "exp05_transitions.csv", list(rows[0].keys()), rows)


def run_exp06_baseline() -> None:
    """EXP-06: Baseline wandering under causal RC AC coupling across tau/Tb and schemes."""
    bits_long = generate_bits(BitPatternMode.LONG_RUNS, 64, run_length=32)  # 32 zeros + 32 ones
    bits_ones = generate_bits(BitPatternMode.ALL_ONES, 64)
    taus = (2.0, 8.0, 32.0)

    rows = []
    # Figure 1: NRZ-L on 32 zeros + 32 ones for tau/Tb = 2, 8, 32
    sig_nrzl = encode(
        bits_long,
        LineCodingScheme.NRZ_L,
        bit_rate=COMMON_RB,
        amplitude_v=COMMON_AMPLITUDE,
        samples_per_bit=COMMON_SPB,
    )
    fig1 = Figure(figsize=(11.0, 7.8), layout="constrained")
    axes1 = fig1.subplots(len(taus), 1, sharex=True)

    t_ext = (np.arange(sig_nrzl.n_samples + 1, dtype=np.float64) / sig_nrzl.sample_rate_hz) * 1e3
    x_ext = np.append(sig_nrzl.samples_v, sig_nrzl.samples_v[-1])
    t_ms = sig_nrzl.time_s * 1e3

    for tau_ratio, ax in zip(taus, axes1, strict=True):
        res = simulate_baseline(sig_nrzl, tau_over_tb=tau_ratio)
        ax.step(
            t_ext,
            x_ext,
            where="post",
            color="#777777",
            linestyle=":",
            linewidth=1.2,
            label="Tín hiệu gốc x(t)",
        )
        ax.plot(
            t_ms,
            res.baseline_v,
            color="#cc0000",
            linestyle="--",
            linewidth=1.8,
            label=(
                f"Đường nền b(t) (τ/Tb={tau_ratio:g}, "
                f"max|b|={np.max(np.abs(res.baseline_v)):.3f} V)"
            ),
        )
        ax.plot(
            t_ms,
            res.received_v,
            color="#0b5394",
            linestyle="-",
            linewidth=1.5,
            label="Tín hiệu thu y(t)=x(t)−b(t)",
        )
        ax.axhline(0.0, color="#333333", linewidth=0.7, linestyle="-.")
        ax.set_ylabel("Điện áp (V)", fontsize=9)
        ax.set_ylim(-2.15, 2.15)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="upper right", fontsize=8.2, framealpha=0.92)

    axes1[-1].set_xlim(0.0, 64.0)
    axes1[-1].set_xlabel("Thời gian (ms)", fontsize=10)
    fig1.suptitle(
        "EXP-06a: Ảnh hưởng của hằng số thời gian τ/Tb đến trôi đường nền RC "
        "(NRZ-L, 32 bit 0 + 32 bit 1)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig1, EXPERIMENTS_DIR / "exp06_baseline_tau_sweep.png")

    # Figure 2: Compare NRZ-L, Manchester, 8B6T, MLT-3 at tau/Tb = 8.0 on all_ones (64 bits)
    compare_set = (
        LineCodingScheme.NRZ_L,
        LineCodingScheme.MANCHESTER,
        LineCodingScheme.EIGHT_B_SIX_T,
        LineCodingScheme.MLT_3,
    )
    fig2 = Figure(figsize=(11.0, 8.6), layout="constrained")
    axes2 = fig2.subplots(len(compare_set), 1, sharex=True)
    for scheme, ax in zip(compare_set, axes2, strict=True):
        sig = encode(
            bits_ones,
            scheme,
            bit_rate=COMMON_RB,
            amplitude_v=COMMON_AMPLITUDE,
            samples_per_bit=COMMON_SPB,
        )
        res = simulate_baseline(sig, tau_over_tb=8.0)
        t_e = (np.arange(sig.n_samples + 1, dtype=np.float64) / sig.sample_rate_hz) * 1e3
        x_e = np.append(sig.samples_v, sig.samples_v[-1])
        ax.step(t_e, x_e, where="post", color="#888888", linestyle=":", linewidth=1.1, label="x(t)")
        ax.plot(
            sig.time_s * 1e3,
            res.baseline_v,
            color="#cc0000",
            linestyle="--",
            linewidth=1.8,
            label=(
                f"b(t) (max|b|={np.max(np.abs(res.baseline_v)):.4f} V, "
                f"b(T)={res.baseline_v[-1]:+.4f} V)"
            ),
        )
        ax.plot(
            sig.time_s * 1e3,
            res.received_v,
            color=SCHEME_COLORS[scheme],
            linewidth=1.3,
            label=f"y(t) — {scheme.value}",
        )
        ax.axhline(0.0, color="#333333", linewidth=0.7, linestyle="-.")
        ax.set_ylabel("V", fontsize=9)
        ax.set_ylim(-1.35, 1.35)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="upper right", fontsize=8.2, framealpha=0.92)

    axes2[-1].set_xlim(0.0, 64.0)
    axes2[-1].set_xlabel("Thời gian (ms)", fontsize=10)
    fig2.suptitle(
        "EXP-06b: So sánh trôi đường nền RC giữa các kỹ thuật mã hóa "
        "(chuỗi 64 bit toàn 1, τ/Tb = 8.0)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig2, EXPERIMENTS_DIR / "exp06_baseline_scheme_comparison.png")

    # Summary CSV across all 7 schemes for long_runs(32) and all_ones(64) at tau/Tb in {2, 8, 32}
    for p_name, bits in (("long_runs_32x2", bits_long), ("all_ones_64", bits_ones)):
        for scheme in ALL_SCHEMES:
            sig = encode(
                bits,
                scheme,
                bit_rate=COMMON_RB,
                amplitude_v=COMMON_AMPLITUDE,
                samples_per_bit=COMMON_SPB,
            )
            for tau_ratio in taus:
                res = simulate_baseline(sig, tau_over_tb=tau_ratio)
                rows.append(
                    {
                        "pattern": p_name,
                        "scheme": scheme.value,
                        "tau_over_tb": f"{tau_ratio:.2f}",
                        "tau_ms": f"{res.tau_s * 1e3:.3f}",
                        "alpha": f"{res.alpha:.8f}",
                        "max_abs_baseline_v": f"{float(np.max(np.abs(res.baseline_v))):.6f}",
                        "end_baseline_v": f"{float(res.baseline_v[-1]):+.6f}",
                        "min_received_v": f"{float(np.min(res.received_v)):+.6f}",
                        "max_received_v": f"{float(np.max(res.received_v)):+.6f}",
                    }
                )
    _write_csv(EXPERIMENTS_DIR / "exp06_baseline_summary.csv", list(rows[0].keys()), rows)


def run_exp07_clock() -> None:
    """EXP-07: Open-loop clock desynchronization across ppm, phase, patterns, and sources."""
    bits_alt = generate_bits(BitPatternMode.ALTERNATING, 128)
    bits_ones = generate_bits(BitPatternMode.ALL_ONES, 128)
    bits_rand = generate_bits(BitPatternMode.RANDOM, 128, seed=COMMON_SEED)
    bits_long = generate_bits(BitPatternMode.LONG_RUNS, 64, run_length=32)

    # Figure 1: NRZ-L alternating 128-bit zoomed (bits 16..48) at 0, +30000, -30000 ppm
    sig_alt = encode(
        bits_alt,
        LineCodingScheme.NRZ_L,
        bit_rate=COMMON_RB,
        amplitude_v=COMMON_AMPLITUDE,
        samples_per_bit=COMMON_SPB,
    )
    ppm_cases = (0.0, 30_000.0, -30_000.0)
    fig1 = Figure(figsize=(11.2, 7.6), layout="constrained")
    axes1 = fig1.subplots(len(ppm_cases), 1, sharex=True)
    b0, b1 = 16, 48
    s0, s1 = b0 * COMMON_SPB, b1 * COMMON_SPB
    t_min_s, t_max_s = s0 / sig_alt.sample_rate_hz, s1 / sig_alt.sample_rate_hz
    t_ext = (np.arange(s0, s1 + 1, dtype=np.float64) / sig_alt.sample_rate_hz) * 1e3
    y_ext = np.append(sig_alt.samples_v[s0:s1], sig_alt.samples_v[s1 - 1])

    for ppm, ax in zip(ppm_cases, axes1, strict=True):
        clk = simulate_clock(sig_alt, ppm=ppm, phase=0.0)
        ax.step(t_ext, y_ext, where="post", color="#0b5394", linewidth=1.3, label="NRZ-L x(t)")

        nom_in = (clk.nominal_times_s >= t_min_s) & (clk.nominal_times_s <= t_max_s)
        ax.plot(
            clk.nominal_times_s[nom_in] * 1e3,
            clk.expected_levels_v[nom_in],
            linestyle="None",
            marker="^",
            markersize=5.5,
            markerfacecolor="none",
            markeredgecolor="#555555",
            label="Tâm danh định",
        )
        act_in = clk.valid_mask & (clk.sample_times_s >= t_min_s) & (clk.sample_times_s <= t_max_s)
        ok_m = act_in & ~clk.mismatch_mask
        err_m = act_in & clk.mismatch_mask
        if np.any(ok_m):
            ax.plot(
                clk.sample_times_s[ok_m] * 1e3,
                clk.sampled_values_v[ok_m],
                linestyle="None",
                marker="o",
                markersize=5,
                color="#274e13",
                label="Khớp mức",
            )
        if np.any(err_m):
            ax.plot(
                clk.sample_times_s[err_m] * 1e3,
                clk.sampled_values_v[err_m],
                linestyle="None",
                marker="X",
                markersize=7,
                color="#cc0000",
                label="Sai khác mức (Mismatch)",
            )

        rate_pct = 0.0 if clk.mismatch_rate is None else clk.mismatch_rate * 100.0
        ax.set_title(
            f"ppm = {ppm:+g} | Hợp lệ/Ngoài miền: {clk.valid_count}/{clk.invalid_count} | "
            f"Slips = {clk.slip_count} | Mismatch = {clk.mismatch_count} ({rate_pct:.2f}%)",
            fontsize=9.5,
        )
        ax.set_ylabel("V", fontsize=9)
        ax.set_ylim(-1.45, 1.45)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(loc="lower right", fontsize=8.0, ncol=4)

    axes1[-1].set_xlim(float(b0), float(b1))
    axes1[-1].set_xlabel(
        "Thời gian (ms) — cửa sổ bit 16..47 trong chuỗi 128 bit xen kẽ", fontsize=9.5
    )
    fig1.suptitle(
        "EXP-07a: Lấy mẫu vòng hở khi lệch tần số xung nhịp (NRZ-L, 128 bit xen kẽ, φ = 0)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig1, EXPERIMENTS_DIR / "exp07_clock_desync_waveforms.png")

    # Figure 2: Sweep ppm from -30000 to +30000 for NRZ-L (alternating vs all_ones) & Manchester
    ppm_grid = np.linspace(-30_000.0, 30_000.0, 25)
    sig_ones = encode(
        bits_ones,
        LineCodingScheme.NRZ_L,
        bit_rate=COMMON_RB,
        amplitude_v=COMMON_AMPLITUDE,
        samples_per_bit=COMMON_SPB,
    )
    sig_man_alt = encode(
        bits_alt,
        LineCodingScheme.MANCHESTER,
        bit_rate=COMMON_RB,
        amplitude_v=COMMON_AMPLITUDE,
        samples_per_bit=COMMON_SPB,
    )

    fig2 = Figure(figsize=(11.0, 4.8), layout="constrained")
    ax_s, ax_m = fig2.subplots(1, 2, sharex=True)

    series = (
        ("NRZ-L (Xen kẽ 128 bit)", sig_alt, "#0b5394", "-", "o"),
        ("NRZ-L (Toàn bit 1, 128 bit)", sig_ones, "#cc0000", "--", "s"),
        ("Manchester (Xen kẽ 128 bit)", sig_man_alt, "#38761d", "-.", "^"),
    )
    for label, sig, color, style, marker in series:
        slips = []
        mismatches = []
        for ppm in ppm_grid:
            res = simulate_clock(sig, ppm=float(ppm), phase=0.0)
            slips.append(res.slip_count / sig.n_levels * 100.0)
            mismatches.append((res.mismatch_rate or 0.0) * 100.0)
        ax_s.plot(
            ppm_grid / 1e3,
            slips,
            color=color,
            linestyle=style,
            marker=marker,
            markersize=4,
            label=label,
        )
        ax_m.plot(
            ppm_grid / 1e3,
            mismatches,
            color=color,
            linestyle=style,
            marker=marker,
            markersize=4,
            label=label,
        )

    ax_s.set_title("Tỷ lệ trượt ô thời gian (Slips / M)")
    ax_s.set_xlabel("Độ lệch tần số xung nhịp (×10³ ppm)")
    ax_s.set_ylabel("Tỷ lệ trượt ô (%)")
    ax_s.grid(True, linestyle=":", alpha=0.45)
    ax_s.legend(loc="lower center", fontsize=8.2)

    ax_m.set_title("Tỷ lệ sai khác mức quyết định (Mismatch — KHÔNG phải BER)")
    ax_m.set_xlabel("Độ lệch tần số xung nhịp (×10³ ppm)")
    ax_m.set_ylabel("Mismatch rate (%)")
    ax_m.grid(True, linestyle=":", alpha=0.45)
    ax_m.legend(loc="lower center", fontsize=8.2)

    fig2.suptitle(
        "EXP-07b: Phân biệt trượt ô thời gian (Slips) và sai khác mức quyết định "
        "(Mismatch) theo ppm",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig2, EXPERIMENTS_DIR / "exp07_clock_ppm_sweep.png")

    # Summary table covering 0, +-10000, +-30000 ppm, phase offsets, and baseline-distorted source
    rows = []
    configs = [
        ("NRZ-L", "alternating_128", bits_alt, 0.0, 0.0, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, 10_000.0, 0.0, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, -10_000.0, 0.0, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, 30_000.0, 0.0, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, -30_000.0, 0.0, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, 0.0, 0.25, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, 0.0, -0.25, "ideal"),
        ("NRZ-L", "alternating_128", bits_alt, 10_000.0, 0.25, "ideal"),
        ("NRZ-L", "all_ones_128", bits_ones, 30_000.0, 0.0, "ideal"),
        ("NRZ-L", "all_ones_128", bits_ones, -30_000.0, 0.0, "ideal"),
        ("Manchester", "random_128", bits_rand, 0.0, 0.0, "ideal"),
        ("Manchester", "random_128", bits_rand, 10_000.0, 0.0, "ideal"),
        ("2B1Q", "random_128", bits_rand, 10_000.0, 0.0, "ideal"),
        ("8B6T", "random_128", bits_rand, 10_000.0, 0.0, "ideal"),
        ("NRZ-L", "long_runs_64", bits_long, 0.0, 0.0, "baseline_tau8"),
        ("NRZ-L", "long_runs_64", bits_long, 10_000.0, 0.0, "baseline_tau8"),
    ]
    for scheme_name, pat_name, bits_arr, ppm, phase, src in configs:
        sig = encode(
            bits_arr,
            scheme_name,
            bit_rate=COMMON_RB,
            amplitude_v=COMMON_AMPLITUDE,
            samples_per_bit=COMMON_SPB,
        )
        rec = simulate_baseline(sig, tau_over_tb=8.0).received_v if src == "baseline_tau8" else None
        clk = simulate_clock(sig, ppm=ppm, phase=phase, received=rec)
        first_t_ms = float(clk.sample_times_s[0] * 1e3)
        last_t_ms = float(clk.sample_times_s[-1] * 1e3)
        rows.append(
            {
                "scheme": scheme_name,
                "pattern": pat_name,
                "source": src,
                "ppm": f"{ppm:+g}",
                "phase_ts": f"{phase:+g}",
                "n_levels": sig.n_levels,
                "valid_count": clk.valid_count,
                "invalid_count": clk.invalid_count,
                "slip_count": clk.slip_count,
                "mismatch_count": clk.mismatch_count,
                "mismatch_rate_pct": (
                    "N/A" if clk.mismatch_rate is None else f"{clk.mismatch_rate * 100.0:.2f}"
                ),
                "first_sample_ms": f"{first_t_ms:.4f}",
                "last_sample_ms": f"{last_t_ms:.4f}",
            }
        )
    _write_csv(EXPERIMENTS_DIR / "exp07_clock_summary.csv", list(rows[0].keys()), rows)


def run_exp08_8b6t() -> None:
    """EXP-08: 8B6T byte mapping, padding, running disparity, and polarity inversion."""
    codebook = load_8b6t_codebook()
    weights = np.sum(codebook, axis=1)
    n_weight0 = int(np.count_nonzero(weights == 0))
    n_weight1 = int(np.count_nonzero(weights == 1))

    # 1) Repeated +1-weight byte 0x40 (4 times = 32 bits)
    bits_0x40x4 = parse_bits("01000000 01000000 01000000 01000000")
    sig_40 = encode(
        bits_0x40x4,
        LineCodingScheme.EIGHT_B_SIX_T,
        bit_rate=COMMON_RB,
        amplitude_v=1.0,
        samples_per_bit=COMMON_SPB,
    )
    dc_40 = dc_metrics(sig_40)

    # 2) Padding test: 9-bit input 101100101 -> padded to 16 bits (0xB2, 0x80)
    bits_9 = parse_bits("101100101")
    sig_9 = encode(
        bits_9,
        LineCodingScheme.EIGHT_B_SIX_T,
        bit_rate=COMMON_RB,
        amplitude_v=1.0,
        samples_per_bit=COMMON_SPB,
    )
    dc_9 = dc_metrics(sig_9)

    # 3) Long random 4096-bit (512 octets) running disparity trajectory
    bits_4096 = generate_bits(BitPatternMode.RANDOM, 4096, seed=COMMON_SEED)
    sig_4096 = encode(
        bits_4096,
        LineCodingScheme.EIGHT_B_SIX_T,
        bit_rate=COMMON_RB,
        amplitude_v=1.0,
        samples_per_bit=COMMON_SPB,
    )
    dc_4096 = dc_metrics(sig_4096)

    groups_4096 = sig_4096.levels_v.reshape(-1, 6)
    group_sums = np.sum(groups_4096, axis=1)
    running_disparity = np.cumsum(group_sums)
    symbol_cumsum = np.cumsum(sig_4096.levels_v)

    fig = Figure(figsize=(11.2, 7.2), layout="constrained")
    ax1, ax2 = fig.subplots(2, 1)

    # Top panel: Polarity alternation on 4x 0x40
    t_ext = (np.arange(sig_40.n_samples + 1, dtype=np.float64) / sig_40.sample_rate_hz) * 1e3
    y_ext = np.append(sig_40.samples_v, sig_40.samples_v[-1])
    ax1.step(
        t_ext,
        y_ext,
        where="post",
        color="#134f5c",
        linewidth=1.8,
        label="8B6T trên 4 × byte 0x40 (01000000)",
    )
    ax1.axhline(0.0, color="#666666", linewidth=0.8, linestyle=":")
    for g_idx in range(5):
        ax1.axvline(g_idx * 8.0, color="#cc0000", linestyle="--", linewidth=0.9, alpha=0.7)
    labels_40 = [
        "Octet 1 (0x40): +1\n[+1,0,+1,0,0,-1] (D: 0→1)",
        "Octet 2 (0x40): đảo cực -1\n[-1,0,-1,0,0,+1] (D: 1→0)",
        "Octet 3 (0x40): +1\n[+1,0,+1,0,0,-1] (D: 0→1)",
        "Octet 4 (0x40): đảo cực -1\n[-1,0,-1,0,0,+1] (D: 1→0)",
    ]
    for g_idx, txt in enumerate(labels_40):
        ax1.text(
            g_idx * 8.0 + 4.0, 1.24, txt, ha="center", va="center", fontsize=8.0, color="#1f1f1f"
        )
    ax1.set_xlim(0.0, 32.0)
    ax1.set_ylim(-1.35, 1.55)
    ax1.set_xlabel("Thời gian (ms)")
    ax1.set_ylabel("Điện áp (V)")
    ax1.set_title(
        f"Đảo cực tự động trên byte trọng số +1 lặp lại (4 × 0x40): DC mean = {dc_40.mean_v:+.4f} V"
    )
    ax1.grid(True, linestyle=":", alpha=0.4)
    ax1.legend(loc="lower right", fontsize=8.5)

    # Bottom panel: Running disparity across first 128 octets (of 512) on 4096-bit random stream
    k_show = 128
    ax2.step(
        np.arange(1, k_show + 1),
        running_disparity[:k_show],
        where="post",
        color="#0b5394",
        linewidth=1.6,
        label=(
            f"Running Disparity D tại biên khối 6T "
            f"(min={int(np.min(running_disparity))}, max={int(np.max(running_disparity))} "
            f"trên 512 octet)"
        ),
    )
    ax2.axhline(0.0, color="#38761d", linestyle="--", linewidth=0.9, label="Giới hạn dưới D = 0")
    ax2.axhline(1.0, color="#cc0000", linestyle="--", linewidth=0.9, label="Giới hạn trên D = 1")
    ax2.set_xlim(1, k_show)
    ax2.set_ylim(-0.4, 1.6)
    ax2.set_xlabel(
        "Chỉ số khối octet (1..128 đầu tiên trong chuỗi 512 octet = 4096 bit, seed = 42)"
    )
    ax2.set_ylabel("Running Disparity D")
    ax2.set_title(
        f"Quỹ đạo Running Disparity 8B6T: luôn bị chặn trong {{0, 1}}, "
        f"DC mean (4096 bit) = {dc_4096.mean_v:+.6f} V ({dc_4096.dc_fraction * 100:.5f}% công suất)"
    )
    ax2.grid(True, linestyle=":", alpha=0.4)
    ax2.legend(loc="upper right", fontsize=8.2)

    fig.suptitle(
        f"EXP-08: Đặc tính mã hóa 8B6T (Bảng mã chuẩn IEEE 802.3 Annex 23A: "
        f"{n_weight0} từ mã trọng số 0, {n_weight1} từ mã trọng số +1)",
        fontsize=11,
        fontweight="bold",
    )
    _save_fig(fig, EXPERIMENTS_DIR / "exp08_8b6t_disparity.png")

    csv_path = importlib.resources.files("linecoding").joinpath("data", "codebook_8b6t.csv")
    sha256 = hashlib.sha256(csv_path.read_bytes()).hexdigest()

    rows = [
        {
            "case": "codebook_stats",
            "detail": f"256 entries: {n_weight0} weight-0, {n_weight1} weight-+1; SHA256={sha256}",
            "pad_count": 0,
            "n_levels": 256 * 6,
            "dc_mean_v": "0.000000",
            "dc_fraction_pct": "0.0000",
            "disparity_bounds": "canonical in {0,+1}",
        },
        {
            "case": "byte_0x00_canonical",
            "detail": str(codebook[0x00].tolist()),
            "pad_count": 0,
            "n_levels": 6,
            "dc_mean_v": f"{float(np.mean(codebook[0x00])):+.6f}",
            "dc_fraction_pct": "0.0000",
            "disparity_bounds": f"sum={int(np.sum(codebook[0x00]))}",
        },
        {
            "case": "byte_0x40_canonical",
            "detail": str(codebook[0x40].tolist()),
            "pad_count": 0,
            "n_levels": 6,
            "dc_mean_v": f"{float(np.mean(codebook[0x40])):+.6f}",
            "dc_fraction_pct": f"{dc_metrics(codebook[0x40]).dc_fraction * 100.0:.4f}",
            "disparity_bounds": f"sum={int(np.sum(codebook[0x40]))}",
        },
        {
            "case": "byte_0x80_canonical",
            "detail": str(codebook[0x80].tolist()),
            "pad_count": 0,
            "n_levels": 6,
            "dc_mean_v": f"{float(np.mean(codebook[0x80])):+.6f}",
            "dc_fraction_pct": f"{dc_metrics(codebook[0x80]).dc_fraction * 100.0:.4f}",
            "disparity_bounds": f"sum={int(np.sum(codebook[0x80]))}",
        },
        {
            "case": "byte_0xFF_canonical",
            "detail": str(codebook[0xFF].tolist()),
            "pad_count": 0,
            "n_levels": 6,
            "dc_mean_v": f"{float(np.mean(codebook[0xFF])):+.6f}",
            "dc_fraction_pct": f"{dc_metrics(codebook[0xFF]).dc_fraction * 100.0:.4f}",
            "disparity_bounds": f"sum={int(np.sum(codebook[0xFF]))}",
        },
        {
            "case": "4x_0x40_polarity_inversion",
            "detail": "4 repeated 0x40 octets -> alternating +1 / -1 polarity",
            "pad_count": sig_40.pad_count,
            "n_levels": sig_40.n_levels,
            "dc_mean_v": f"{dc_40.mean_v:+.6f}",
            "dc_fraction_pct": f"{dc_40.dc_fraction * 100.0:.4f}",
            "disparity_bounds": "D in {0, 1}, end D=0",
        },
        {
            "case": "9bit_padding_101100101",
            "detail": "padded to 16 bits (0xB2, 0x80) with +7 zeros",
            "pad_count": sig_9.pad_count,
            "n_levels": sig_9.n_levels,
            "dc_mean_v": f"{dc_9.mean_v:+.6f}",
            "dc_fraction_pct": f"{dc_9.dc_fraction * 100.0:.4f}",
            "disparity_bounds": f"end sum={int(np.sum(sig_9.levels_v))}",
        },
        {
            "case": "random_4096bits_seed42",
            "detail": (
                f"512 octets; intra-symbol RDS in "
                f"[{int(np.min(symbol_cumsum))}, {int(np.max(symbol_cumsum))}]"
            ),
            "pad_count": sig_4096.pad_count,
            "n_levels": sig_4096.n_levels,
            "dc_mean_v": f"{dc_4096.mean_v:+.6f}",
            "dc_fraction_pct": f"{dc_4096.dc_fraction * 100.0:.5f}",
            "disparity_bounds": (
                f"block D in [{int(np.min(running_disparity))}, {int(np.max(running_disparity))}]"
            ),
        },
    ]
    _write_csv(EXPERIMENTS_DIR / "exp08_8b6t_summary.csv", list(rows[0].keys()), rows)


def run_exp09_performance() -> None:
    """EXP-09: Reproducible performance benchmark (median of repeated runs)."""
    cases = [
        (8, 60, LineCodingScheme.EIGHT_B_SIX_T),
        (64, 60, LineCodingScheme.EIGHT_B_SIX_T),
        (256, 60, LineCodingScheme.EIGHT_B_SIX_T),
        (1024, 60, LineCodingScheme.EIGHT_B_SIX_T),
        (4096, 60, LineCodingScheme.EIGHT_B_SIX_T),
        (4096, 120, LineCodingScheme.EIGHT_B_SIX_T),
        (4096, 120, LineCodingScheme.NRZ_L),
    ]
    repeats = 5
    rows = []

    for bit_len, spb, scheme in cases:
        cfg = SimulationConfig(
            bit_source=BitSourceMode.GENERATOR,
            pattern_mode=BitPatternMode.RANDOM,
            bit_length=bit_len,
            seed=COMMON_SEED,
            scheme=scheme,
            bit_rate=COMMON_RB,
            amplitude_v=COMMON_AMPLITUDE,
            samples_per_bit=spb,
            psd_window=PsdWindow.BOXCAR,
            tau_over_tb=8.0,
            clock_ppm=10_000.0,
            clock_phase=0.0,
            clock_source=ClockSource.IDEAL,
        )
        # Warmup
        bundle = execute_simulation(cfg)

        core_times_ms = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            bundle = execute_simulation(cfg)
            core_times_ms.append((time.perf_counter() - t0) * 1e3)

        plot_times_ms = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            fw = plot_waveform(bundle.signal)
            try:
                _ = figure_to_png_bytes(fw, dpi=150)
            finally:
                plt.close(fw)
            fs = plot_spectrum(
                bundle.fft_freq_hz,
                bundle.fft_amp_v,
                bundle.psd_freq_hz,
                bundle.psd_v2_hz,
                bit_rate=bundle.signal.bit_rate,
                dc=bundle.dc,
            )
            try:
                _ = figure_to_png_bytes(fs, dpi=150)
            finally:
                plt.close(fs)
            plot_times_ms.append((time.perf_counter() - t0) * 1e3)

        csv_repeats = 3 if bundle.signal.n_samples >= 200_000 else repeats
        csv_times_ms = []
        csv_size_bytes = 0
        for _ in range(csv_repeats):
            t0 = time.perf_counter()
            data = signal_to_csv_bytes(bundle.signal, baseline=bundle.baseline)
            csv_times_ms.append((time.perf_counter() - t0) * 1e3)
            csv_size_bytes = len(data)

        rows.append(
            {
                "scheme": scheme.value,
                "bit_length": bit_len,
                "spb": spb,
                "n_samples": bundle.signal.n_samples,
                "core_median_ms": f"{statistics.median(core_times_ms):.2f}",
                "plot_2figs_png_median_ms": f"{statistics.median(plot_times_ms):.2f}",
                "csv_median_ms": f"{statistics.median(csv_times_ms):.2f}",
                "csv_size_kib": f"{csv_size_bytes / 1024.0:.1f}",
            }
        )

    _write_csv(EXPERIMENTS_DIR / "exp09_performance.csv", list(rows[0].keys()), rows)

    # Plot scaling for 8B6T (SPB=60 from 8 to 4096 bits + 4096x120)
    sub_rows = [r for r in rows if r["scheme"] == "8B6T"]
    n_vals = np.array([int(r["n_samples"]) for r in sub_rows], dtype=np.float64)
    core_vals = np.array([float(r["core_median_ms"]) for r in sub_rows], dtype=np.float64)
    plot_vals = np.array([float(r["plot_2figs_png_median_ms"]) for r in sub_rows], dtype=np.float64)
    csv_vals = np.array([float(r["csv_median_ms"]) for r in sub_rows], dtype=np.float64)

    fig = Figure(figsize=(10.5, 5.2), layout="constrained")
    ax = fig.add_subplot(1, 1, 1)
    ax.loglog(
        n_vals,
        core_vals,
        marker="o",
        linewidth=1.8,
        color="#0b5394",
        label="Lõi tính toán (execute_simulation)",
    )
    ax.loglog(
        n_vals,
        plot_vals,
        marker="s",
        linewidth=1.8,
        linestyle="--",
        color="#38761d",
        label="Vẽ 2 đồ thị + xuất PNG (150 DPI)",
    )
    ax.loglog(
        n_vals,
        csv_vals,
        marker="^",
        linewidth=1.8,
        linestyle="-.",
        color="#cc0000",
        label="Tuần tự hóa CSV (signal_to_csv_bytes)",
    )
    ax.axhline(
        2000.0,
        color="#666666",
        linestyle=":",
        linewidth=1.0,
        label="Ngưỡng mục tiêu lõi (< 2000 ms)",
    )
    ax.set_xlabel("Tổng số mẫu thời gian N (thang log)", fontsize=10)
    ax.set_ylabel("Thời gian trung vị (ms, thang log)", fontsize=10)
    ax.set_title(
        "EXP-09: Hiệu năng thực thi theo quy mô số mẫu N (mã 8B6T, trung vị nhiều lần đo)",
        fontsize=11,
        fontweight="bold",
    )
    ax.grid(True, which="both", linestyle=":", alpha=0.4)
    ax.legend(loc="upper left", fontsize=8.5)
    _save_fig(fig, EXPERIMENTS_DIR / "exp09_performance.png")

    env_info = {
        "os": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": sys.version.split()[0],
        "packages": {
            pkg: importlib.metadata.version(pkg)
            for pkg in ("numpy", "matplotlib", "pandas", "streamlit", "scipy", "pytest", "ruff")
        },
        "common_config": {
            "bit_rate_bps": COMMON_RB,
            "amplitude_v": COMMON_AMPLITUDE,
            "samples_per_bit": COMMON_SPB,
            "seed": COMMON_SEED,
        },
    }
    (EXPERIMENTS_DIR / "exp09_environment.json").write_text(
        json.dumps(env_info, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    _ensure_dirs()
    print("[EXP-01] Generating time-domain waveform comparison...")
    signals_16 = run_exp01_waveforms()
    print("[EXP-02] Generating one-sided FFT amplitude spectra...")
    run_exp02_fft(signals_16)
    print("[EXP-03] Generating 4096-bit PSD periodograms (boxcar & hann)...")
    run_exp03_psd()
    print("[EXP-04] Running DC component analysis...")
    run_exp04_dc()
    print("[EXP-05] Running transition density analysis...")
    run_exp05_transitions()
    print("[EXP-06] Running RC baseline wandering experiments...")
    run_exp06_baseline()
    print("[EXP-07] Running open-loop clock desynchronization experiments...")
    run_exp07_clock()
    print("[EXP-08] Running 8B6T codebook, padding & running disparity experiments...")
    run_exp08_8b6t()
    print("[EXP-09] Running median performance benchmarks...")
    run_exp09_performance()
    print("All experiments EXP-01..EXP-09 completed successfully.")


if __name__ == "__main__":
    main()
