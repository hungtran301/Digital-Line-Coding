"""Headless Matplotlib figure factory tests (FR-10, FR-11..15, TEST_PLAN §E)."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.channel import simulate_baseline, simulate_clock
from linecoding.models import LineCodingScheme
from linecoding.plots import (
    figure_to_png_bytes,
    plot_baseline,
    plot_clock_desync,
    plot_psd_comparison,
    plot_spectrum,
    plot_waveform,
)
from linecoding.spectrum import amplitude_spectrum, dc_metrics, periodogram
from linecoding.waveform import encode


def test_plot_waveform_step_endpoint_axes_padding_and_no_pyplot_leak() -> None:
    before_figs = set(plt.get_fignums())

    # 9-bit input in 8B6T pads to 16 bits -> duration = 0.016 s = 16.0 ms
    sig = encode(
        parse_bits("101100101"),
        LineCodingScheme.EIGHT_B_SIX_T,
        bit_rate=1000.0,
        amplitude_v=1.0,
        samples_per_bit=60,
    )
    assert sig.n_samples == 960  # no extra FFT sample in core array

    fig_s = plot_waveform(
        sig,
        start_bit=0,
        max_bits=64,
        time_unit="s",
        show_bit_boundaries=True,
        show_symbol_boundaries=True,
        show_bit_labels=True,
    )
    ax_s = fig_s.axes[0]
    assert "(s)" in ax_s.get_xlabel()
    assert "(V)" in ax_s.get_ylabel()

    # Step waveform line must end cleanly at observation duration N/Fs = 0.016 s
    step_xdata = ax_s.lines[0].get_xdata()
    assert math.isclose(float(step_xdata[0]), 0.0, abs_tol=1e-15)
    assert math.isclose(float(step_xdata[-1]), sig.duration_s, rel_tol=1e-12)

    # Legend includes padded region disclosure when pad_count > 0
    _, legend_labels = ax_s.get_legend_handles_labels()
    assert any("pad" in lbl.lower() or "đệm" in lbl.lower() for lbl in legend_labels)

    # Bounded window test on 512-bit stream: default plots at most 64 bits
    long_sig = encode(generate_bits("random", 512, seed=42), LineCodingScheme.MANCHESTER)
    fig_ms = plot_waveform(long_sig, start_bit=10, max_bits=32, time_unit="ms")
    ax_ms = fig_ms.axes[0]
    assert "(ms)" in ax_ms.get_xlabel()
    x_ms = ax_ms.lines[0].get_xdata()
    assert math.isclose(float(x_ms[0]), 10.0, rel_tol=1e-12)
    assert math.isclose(float(x_ms[-1]), 42.0, rel_tol=1e-12)

    plt.close(fig_s)
    plt.close(fig_ms)
    assert set(plt.get_fignums()) == before_figs


def test_plot_spectrum_linear_and_db_preserves_input_arrays() -> None:
    before_figs = set(plt.get_fignums())
    sig = encode(generate_bits("all_ones", 32), LineCodingScheme.NRZ_L)
    f_amp, amp = amplitude_spectrum(sig)
    f_psd, psd = periodogram(sig)
    dc = dc_metrics(sig)

    psd_snapshot = psd.copy()
    fig_lin = plot_spectrum(
        f_amp,
        amp,
        f_psd,
        psd,
        bit_rate=sig.bit_rate,
        dc=dc,
        normalized_freq=False,
        psd_db=False,
    )
    assert len(fig_lin.axes) == 2
    assert "Hz" in fig_lin.axes[1].get_xlabel()
    assert "V²/Hz" in fig_lin.axes[1].get_ylabel()

    fig_db = plot_spectrum(
        f_amp,
        amp,
        f_psd,
        psd,
        bit_rate=sig.bit_rate,
        dc=dc,
        normalized_freq=True,
        psd_db=True,
    )
    assert "f / Rb" in fig_db.axes[1].get_xlabel()
    assert "dB" in fig_db.axes[1].get_ylabel()
    # Original PSD array must remain completely unmodified (no in-place dB floor mutation)
    np.testing.assert_array_equal(psd, psd_snapshot)

    plt.close(fig_lin)
    plt.close(fig_db)
    assert set(plt.get_fignums()) == before_figs


def test_plot_baseline_and_clock_desync_distinct_styles_and_no_leak() -> None:
    before_figs = set(plt.get_fignums())
    sig = encode(generate_bits("alternating", 64), LineCodingScheme.NRZ_L)
    base = simulate_baseline(sig, tau_over_tb=8.0)
    clk = simulate_clock(sig, ppm=30_000.0, phase=0.0, received=base.received_v)

    fig_b = plot_baseline(sig, base, start_bit=0, max_bits=32, time_unit="ms")
    ax_b = fig_b.axes[0]
    assert len(ax_b.lines) >= 3
    linestyles = {ln.get_linestyle() for ln in ax_b.lines[:3]}
    # Must use distinct line styles so meaning does not depend on color alone
    assert len(linestyles) >= 3

    fig_c = plot_clock_desync(
        sig,
        clk,
        received=base.received_v,
        start_bit=0,
        max_bits=32,
        time_unit="ms",
    )
    ax_c = fig_c.axes[0]
    assert "(V)" in ax_c.get_ylabel()
    _, labels_c = ax_c.get_legend_handles_labels()
    assert len(labels_c) >= 2

    plt.close(fig_b)
    plt.close(fig_c)
    assert set(plt.get_fignums()) == before_figs


def test_multi_scheme_comparison_common_padding_and_in_memory_exports() -> None:
    from linecoding.ui import compare_schemes, signal_to_csv_bytes

    before_figs = set(plt.get_fignums())
    # 9-bit input must be common-padded to 16 bits (pad_count=7) for every compared scheme
    bits = parse_bits("101100101")
    entries = compare_schemes(
        bits,
        [
            LineCodingScheme.NRZ_L,
            LineCodingScheme.MANCHESTER,
            LineCodingScheme.TWO_B_ONE_Q,
            LineCodingScheme.EIGHT_B_SIX_T,
        ],
        bit_rate=1000.0,
        amplitude_v=1.0,
        samples_per_bit=60,
    )
    assert len(entries) == 4
    durations = {round(e.signal.duration_s, 12) for e in entries}
    sample_counts = {e.signal.n_samples for e in entries}
    pad_counts = {e.signal.pad_count for e in entries}
    assert durations == {0.016}
    assert sample_counts == {960}
    assert pad_counts == {7}
    # 2B1Q uses +-A, +-3A so its measured power differs from +-A codes at the same nominal A=1 V
    powers = {e.scheme: e.dc.total_power_v2 for e in entries}
    assert powers[LineCodingScheme.TWO_B_ONE_Q] > powers[LineCodingScheme.NRZ_L]

    fig_cmp = plot_psd_comparison(entries, bit_rate=1000.0, normalized_freq=True, psd_db=True)
    ax_cmp = fig_cmp.axes[0]
    assert len(ax_cmp.lines) == 4
    assert "f / Rb" in ax_cmp.get_xlabel()

    # PNG export from BytesIO produces valid PNG magic header without disk writes
    png_bytes = figure_to_png_bytes(fig_cmp)
    assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(png_bytes) > 1000

    # CSV export includes metadata comments, explicit units header, and exact N rows
    base = simulate_baseline(entries[0].signal, tau_over_tb=8.0)
    csv_text = signal_to_csv_bytes(entries[0].signal, baseline=base).decode("utf-8")
    csv_lines = [ln for ln in csv_text.strip().splitlines() if ln]
    comment_lines = [ln for ln in csv_lines if ln.startswith("#")]
    data_lines = [ln for ln in csv_lines if not ln.startswith("#")]
    assert any("scheme=NRZ-L" in ln for ln in comment_lines)
    assert any("sample_rate_hz=60000" in ln for ln in comment_lines)
    assert data_lines[0] == "sample_index,time_s,waveform_v,baseline_v,received_v"
    assert len(data_lines) == entries[0].signal.n_samples + 1

    plt.close(fig_cmp)
    assert set(plt.get_fignums()) == before_figs
