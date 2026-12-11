"""Interactive Streamlit dashboard orchestration for Digital Line Coding (FR-16).

UI text and explanations are written in Vietnamese with standard English DSP terms.
All signal processing and metrics delegate strictly to core modules (`bitstream`,
`encoders`, `waveform`, `spectrum`, `channel`, and `plots`).
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.figure import Figure
from numpy.typing import ArrayLike

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.channel import simulate_baseline, simulate_clock
from linecoding.models import (
    ALLOWED_SAMPLES_PER_BIT,
    DEFAULT_AMPLITUDE_V,
    DEFAULT_BIT_RATE_BPS,
    DEFAULT_BITSTRING,
    DEFAULT_CLOCK_PHASE,
    DEFAULT_CLOCK_PPM,
    DEFAULT_DC_THRESHOLD,
    DEFAULT_PLOT_MAX_BITS,
    DEFAULT_RUN_LENGTH,
    DEFAULT_SAMPLES_PER_BIT,
    DEFAULT_SEED,
    DEFAULT_TAU_OVER_TB,
    MAX_AMPLITUDE_V,
    MAX_BIT_RATE_BPS,
    MAX_BITS,
    MAX_CLOCK_PHASE,
    MAX_CLOCK_PPM,
    MAX_DC_THRESHOLD,
    MAX_SEED,
    MAX_TAU_OVER_TB,
    MIN_AMPLITUDE_V,
    MIN_BIT_RATE_BPS,
    MIN_BITS,
    MIN_CLOCK_PHASE,
    MIN_CLOCK_PPM,
    MIN_DC_THRESHOLD,
    MIN_SEED,
    MIN_TAU_OVER_TB,
    BaselineResult,
    BitPatternMode,
    BitSourceMode,
    ClockDesyncResult,
    ClockSource,
    DCMetrics,
    EncodedSignal,
    LineCodingScheme,
    PsdWindow,
    SimulationConfig,
)
from linecoding.plots import (
    SchemeComparisonEntry,
    TimeUnit,
    figure_to_png_bytes,
    plot_baseline,
    plot_clock_desync,
    plot_psd_comparison,
    plot_spectrum,
    plot_waveform,
)
from linecoding.spectrum import amplitude_spectrum, dc_metrics, periodogram
from linecoding.waveform import encode

_BIT_SOURCE_LABELS: dict[str, str] = {
    BitSourceMode.MANUAL.value: "Nhập chuỗi bit thủ công (Manual)",
    BitSourceMode.GENERATOR.value: "Sinh chuỗi bit tự động (Generator)",
}

_PATTERN_LABELS: dict[str, str] = {
    BitPatternMode.RANDOM.value: "Ngẫu nhiên có seed (Seeded Random)",
    BitPatternMode.ALL_ZEROS.value: "Toàn bit 0 (All Zeros)",
    BitPatternMode.ALL_ONES.value: "Toàn bit 1 (All Ones)",
    BitPatternMode.ALTERNATING.value: "Xen kẽ 0101... (Alternating)",
    BitPatternMode.LONG_RUNS.value: "Chuỗi chạy dài L bit 0 / L bit 1 (Long Runs)",
}

_WINDOW_LABELS: dict[str, str] = {
    PsdWindow.BOXCAR.value: "Chữ nhật (Rectangular / Boxcar — mặc định)",
    PsdWindow.HANN.value: "Hann (Periodic Hann)",
}

_CLOCK_SOURCE_LABELS: dict[str, str] = {
    ClockSource.IDEAL.value: "Tín hiệu phát lý tưởng x(t)",
    ClockSource.BASELINE_DISTORTED.value: "Tín hiệu sau ghép AC y(t) (Baseline-distorted)",
}

_SCHEME_CONVENTIONS_VI: dict[LineCodingScheme, str] = {
    LineCodingScheme.NRZ_L: (
        "**NRZ-L (Non-Return-to-Zero Level):** `0 → −A`, `1 → +A`. Không tự mang thông tin "
        "xung nhịp trên chuỗi bit lặp dài và có thành phần DC lớn khi mất cân bằng bit `0`/`1`."
    ),
    LineCodingScheme.NRZ_I: (
        "**NRZ-I (Non-Return-to-Zero Inverted):** Trạng thái khởi đầu trước `t = 0` là `−A`; "
        "đảo mức ở đầu chu kỳ bit khi gặp bit `1`, giữ nguyên mức khi gặp bit `0`."
    ),
    LineCodingScheme.MANCHESTER: (
        "**Manchester (quy ước phân cực IEEE 802.3):** `0 → (+A, −A)`, `1 → (−A, +A)`. "
        "Luôn có sườn chuyển mức ở chính giữa mỗi chu kỳ bit, triệt tiêu DC trên từng bit "
        "nhưng tốc độ chip gấp đôi tốc độ bit (`2 × Rb`)."
    ),
    LineCodingScheme.DIFF_MANCHESTER: (
        "**Differential Manchester:** Mức nửa sau trước `t = 0` khởi tạo `−A`; đảo mức ở đầu "
        "chu kỳ bit khi gặp `0`, giữ mức đầu bit khi gặp `1`, và luôn đảo mức ở giữa bit."
    ),
    LineCodingScheme.TWO_B_ONE_Q: (
        "**2B1Q (2 Binary 1 Quaternary — mã Gray, MSB trước):** `00 → −3A`, `01 → −A`, "
        "`11 → +A`, `10 → +3A`. Ghép 2 bit vào 1 symbol (`Rs = Rb / 2`); tự động đệm `0` bên phải "
        "nếu chuỗi đầu vào có độ dài lẻ."
    ),
    LineCodingScheme.EIGHT_B_SIX_T: (
        "**8B6T (100BASE-T4 — IEEE Std 802.3 Clause 23 / Annex 23A):** Ánh xạ mỗi octet 8 bit "
        "(MSB trước) sang 6 symbol tam phân (`−A, 0, +A`, `Rs = 3/4 Rb`) với running disparity "
        "`D ∈ {0, 1}` khởi tạo `D = 0`: từ mã trọng số `0` giữ nguyên cực; từ mã trọng số `+1` "
        "phát nguyên bản khi `D = 0` (`D → 1`) và đảo dấu toàn bộ khi `D = 1` (`D → 0`). "
        "*(Chỉ mô phỏng mã hóa dữ liệu 8B6T đơn luồng, không mô phỏng phân kênh 3 đôi dây PHY)*."
    ),
    LineCodingScheme.MLT_3: (
        "**MLT-3 (Multi-Level Transmit 3):** Chu trình trạng thái `[0, +A, 0, −A]` bắt đầu từ "
        "chỉ số `0` (`0 V`); tiến 1 bước khi gặp bit `1`, giữ nguyên mức khi gặp bit `0`."
    ),
}


@dataclass(frozen=True, slots=True)
class SimulationBundle:
    """Complete deterministic output bundle for a single validated ``SimulationConfig``."""

    config: SimulationConfig
    signal: EncodedSignal
    fft_freq_hz: np.ndarray
    fft_amp_v: np.ndarray
    psd_freq_hz: np.ndarray
    psd_v2_hz: np.ndarray
    dc: DCMetrics
    baseline: BaselineResult
    clock: ClockDesyncResult


def execute_simulation(config: SimulationConfig) -> SimulationBundle:
    """Run core encoding, spectral analysis, and channel simulations for ``config``."""
    if config.bit_source is BitSourceMode.MANUAL:
        bits = parse_bits(config.manual_bits)
    else:
        bits = generate_bits(
            config.pattern_mode,
            config.bit_length,
            seed=config.seed,
            run_length=config.run_length,
        )

    signal = encode(
        bits,
        config.scheme,
        bit_rate=config.bit_rate,
        amplitude_v=config.amplitude_v,
        samples_per_bit=config.samples_per_bit,
    )
    fft_freq_hz, fft_amp_v = amplitude_spectrum(signal)
    psd_freq_hz, psd_v2_hz = periodogram(signal, window=config.psd_window)
    dc = dc_metrics(signal, threshold=config.dc_threshold)
    baseline = simulate_baseline(signal, tau_over_tb=config.tau_over_tb)

    clock_waveform = (
        baseline.received_v if config.clock_source is ClockSource.BASELINE_DISTORTED else None
    )
    clock = simulate_clock(
        signal,
        ppm=config.clock_ppm,
        phase=config.clock_phase,
        received=clock_waveform,
    )

    return SimulationBundle(
        config=config,
        signal=signal,
        fft_freq_hz=fft_freq_hz,
        fft_amp_v=fft_amp_v,
        psd_freq_hz=psd_freq_hz,
        psd_v2_hz=psd_v2_hz,
        dc=dc,
        baseline=baseline,
        clock=clock,
    )


def _render_figure(fig: Figure) -> None:
    """Render a Matplotlib ``Figure`` in Streamlit and always close it afterward."""
    try:
        st.pyplot(fig)
    finally:
        plt.close(fig)


def compare_schemes(
    bits: ArrayLike,
    schemes: Sequence[LineCodingScheme | str],
    *,
    bit_rate: float = DEFAULT_BIT_RATE_BPS,
    amplitude_v: float = DEFAULT_AMPLITUDE_V,
    samples_per_bit: int = DEFAULT_SAMPLES_PER_BIT,
    psd_window: PsdWindow = PsdWindow.BOXCAR,
    dc_threshold: float = DEFAULT_DC_THRESHOLD,
) -> list[SchemeComparisonEntry]:
    """Compare selected line codes under shared 8-bit common right-padding (FR-17)."""
    if not schemes:
        raise ValueError("Select at least one line coding scheme for comparison.")

    results: list[SchemeComparisonEntry] = []
    seen: set[LineCodingScheme] = set()
    for raw_scheme in schemes:
        resolved = LineCodingScheme(raw_scheme)
        if resolved in seen:
            continue
        seen.add(resolved)

        sig = encode(
            bits,
            resolved,
            bit_rate=bit_rate,
            amplitude_v=amplitude_v,
            samples_per_bit=samples_per_bit,
            pad_to_bits=8,
        )
        dc = dc_metrics(sig, threshold=dc_threshold)
        psd_freq_hz, psd_v2_hz = periodogram(sig, window=psd_window)
        results.append(
            SchemeComparisonEntry(
                scheme=resolved,
                signal=sig,
                dc=dc,
                psd_freq_hz=psd_freq_hz,
                psd_v2_hz=psd_v2_hz,
            )
        )
    return results


def signal_to_csv_bytes(
    signal: EncodedSignal,
    *,
    baseline: BaselineResult | None = None,
) -> bytes:
    """Export sampled waveform (and optional RC baseline) to UTF-8 CSV bytes (FR-18)."""
    header_comments = [
        "# Digital Line Coding & Signal Visualizer — Sampled Signal Export",
        f"# scheme={signal.scheme.value}",
        f"# bit_rate_bps={signal.bit_rate:g}",
        f"# amplitude_v={signal.amplitude_v:g}",
        f"# samples_per_bit={signal.samples_per_bit}",
        f"# sample_rate_hz={signal.sample_rate_hz:g}",
        f"# samples_per_symbol={signal.samples_per_symbol}",
        f"# symbol_duration_s={signal.symbol_duration_s:.9g}",
        f"# original_bit_count={signal.original_bits.size}",
        f"# padded_bit_count={signal.padded_bits.size}",
        f"# pad_count={signal.pad_count}",
        f"# duration_s={signal.duration_s:.9g}",
    ]
    data_cols: dict[str, np.ndarray] = {
        "sample_index": np.arange(signal.n_samples, dtype=np.int64),
        "time_s": signal.time_s,
        "waveform_v": signal.samples_v,
    }
    if baseline is not None:
        header_comments.append(f"# baseline_tau_over_tb={baseline.tau_over_tb:g}")
        data_cols["baseline_v"] = baseline.baseline_v
        data_cols["received_v"] = baseline.received_v

    buf = io.StringIO()
    buf.write("\n".join(header_comments) + "\n")
    pd.DataFrame(data_cols).to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue().encode("utf-8")


def _build_config_from_widgets() -> SimulationConfig:
    """Construct and validate ``SimulationConfig`` from current sidebar widget values."""
    return SimulationConfig(
        bit_source=BitSourceMode(st.session_state["bit_source"]),
        manual_bits=str(st.session_state["manual_bits"]),
        pattern_mode=BitPatternMode(st.session_state["pattern_mode"]),
        bit_length=int(st.session_state["bit_length"]),
        seed=int(st.session_state["seed"]),
        run_length=int(st.session_state["run_length"]),
        scheme=LineCodingScheme(st.session_state["scheme"]),
        bit_rate=float(st.session_state["bit_rate"]),
        amplitude_v=float(st.session_state["amplitude_v"]),
        samples_per_bit=int(st.session_state["samples_per_bit"]),
        psd_window=PsdWindow(st.session_state["psd_window"]),
        dc_threshold=float(st.session_state["dc_threshold"]),
        tau_over_tb=float(st.session_state["tau_over_tb"]),
        clock_ppm=float(st.session_state["clock_ppm"]),
        clock_phase=float(st.session_state["clock_phase"]),
        clock_source=ClockSource(st.session_state["clock_source"]),
    )


def run_app() -> None:
    """Render the Digital Line Coding & Signal Visualizer Streamlit application."""
    st.set_page_config(
        page_title="Digital Line Coding & Signal Visualizer",
        layout="wide",
    )

    st.title("Digital Line Coding & Signal Visualizer")
    st.caption(
        "Công cụ mô phỏng mã hóa đường truyền số (NRZ-L, NRZ-I, Manchester, Differential "
        "Manchester, 2B1Q, 8B6T, MLT-3), phân tích phổ FFT/PSD/DC và suy giảm kênh truyền."
    )

    if "initialized" not in st.session_state:
        default_cfg = SimulationConfig()
        st.session_state["active_bundle"] = execute_simulation(default_cfg)
        st.session_state["sim_error"] = None
        st.session_state["prepared_csv_config"] = None
        st.session_state["prepared_csv_bytes"] = None
        st.session_state["initialized"] = True

    with st.sidebar:
        st.header("Cấu hình mô phỏng")
        with st.form("simulation_form"):
            st.subheader("1. Nguồn dữ liệu nhị phân")
            st.radio(
                "Chế độ nguồn bit",
                options=[m.value for m in BitSourceMode],
                format_func=lambda v: _BIT_SOURCE_LABELS[v],
                index=0,
                key="bit_source",
            )
            st.text_area(
                "Chuỗi bit thủ công (chỉ gồm 0, 1 và khoảng trắng)",
                value=DEFAULT_BITSTRING,
                height=80,
                key="manual_bits",
            )
            st.selectbox(
                "Mẫu sinh tự động (khi chọn Generator)",
                options=[m.value for m in BitPatternMode],
                format_func=lambda v: _PATTERN_LABELS[v],
                index=0,
                key="pattern_mode",
            )
            st.number_input(
                "Số lượng bit sinh (1..4096)",
                min_value=MIN_BITS,
                max_value=MAX_BITS,
                value=16,
                step=1,
                key="bit_length",
            )
            st.number_input(
                "Random Seed (0..2³²−1)",
                min_value=MIN_SEED,
                max_value=MAX_SEED,
                value=DEFAULT_SEED,
                step=1,
                key="seed",
            )
            st.number_input(
                "Độ dài chuỗi lặp L (cho chế độ Long Runs)",
                min_value=MIN_BITS,
                max_value=MAX_BITS,
                value=DEFAULT_RUN_LENGTH,
                step=1,
                key="run_length",
            )

            st.subheader("2. Mã đường truyền & lấy mẫu")
            st.selectbox(
                "Kỹ thuật mã hóa (Line Coding Scheme)",
                options=[s.value for s in LineCodingScheme],
                index=0,
                key="scheme",
            )
            st.number_input(
                "Tốc độ bit Rb (bit/s)",
                min_value=MIN_BIT_RATE_BPS,
                max_value=MAX_BIT_RATE_BPS,
                value=DEFAULT_BIT_RATE_BPS,
                step=100.0,
                key="bit_rate",
            )
            st.number_input(
                "Biên độ danh định A (V)",
                min_value=MIN_AMPLITUDE_V,
                max_value=MAX_AMPLITUDE_V,
                value=DEFAULT_AMPLITUDE_V,
                step=0.1,
                key="amplitude_v",
            )
            st.selectbox(
                "Số mẫu trên mỗi bit (SPB)",
                options=list(ALLOWED_SAMPLES_PER_BIT),
                index=list(ALLOWED_SAMPLES_PER_BIT).index(DEFAULT_SAMPLES_PER_BIT),
                key="samples_per_bit",
            )

            st.subheader("3. Phổ, đường nền RC & xung nhịp")
            st.selectbox(
                "Cửa sổ ước lượng PSD",
                options=[w.value for w in PsdWindow],
                format_func=lambda v: _WINDOW_LABELS[v],
                index=0,
                key="psd_window",
            )
            st.number_input(
                "Ngưỡng phát hiện DC (tỷ phần công suất 0..1)",
                min_value=MIN_DC_THRESHOLD,
                max_value=MAX_DC_THRESHOLD,
                value=DEFAULT_DC_THRESHOLD,
                step=0.01,
                format="%.3f",
                key="dc_threshold",
            )
            st.number_input(
                "Hằng số thời gian chuẩn hóa RC (τ / Tb)",
                min_value=MIN_TAU_OVER_TB,
                max_value=MAX_TAU_OVER_TB,
                value=DEFAULT_TAU_OVER_TB,
                step=0.5,
                key="tau_over_tb",
            )
            st.number_input(
                "Sai lệch tần số xung nhịp thu (ppm)",
                min_value=MIN_CLOCK_PPM,
                max_value=MAX_CLOCK_PPM,
                value=DEFAULT_CLOCK_PPM,
                step=500.0,
                key="clock_ppm",
            )
            st.number_input(
                "Độ lệch pha ban đầu φ (theo chu kỳ Ts)",
                min_value=MIN_CLOCK_PHASE,
                max_value=MAX_CLOCK_PHASE,
                value=DEFAULT_CLOCK_PHASE,
                step=0.05,
                format="%.2f",
                key="clock_phase",
            )
            st.radio(
                "Nguồn tín hiệu đưa vào bộ lấy mẫu xung nhịp",
                options=[c.value for c in ClockSource],
                format_func=lambda v: _CLOCK_SOURCE_LABELS[v],
                index=0,
                key="clock_source",
            )

            submitted = st.form_submit_button(
                "Áp dụng / Mô phỏng",
                key="apply_simulation",
            )

        st.subheader("Tùy chọn hiển thị đồ thị")
        plot_start_bit = int(
            st.number_input(
                "Bit bắt đầu hiển thị",
                min_value=0,
                max_value=MAX_BITS - 1,
                value=0,
                step=1,
                key="plot_start_bit",
            )
        )
        plot_max_bits = int(
            st.number_input(
                "Số bit hiển thị tối đa trên khung thời gian",
                min_value=1,
                max_value=128,
                value=DEFAULT_PLOT_MAX_BITS,
                step=8,
                key="plot_max_bits",
            )
        )
        time_unit: TimeUnit = st.radio(
            "Đơn vị trục thời gian",
            options=["ms", "s"],
            index=0,
            horizontal=True,
            key="time_unit",
        )  # type: ignore[assignment]
        show_bit_boundaries = st.checkbox(
            "Hiện ranh giới bit (Tb)",
            value=True,
            key="show_bit_boundaries",
        )
        show_symbol_boundaries = st.checkbox(
            "Hiện ranh giới symbol/chip (Ts)",
            value=False,
            key="show_symbol_boundaries",
        )
        show_bit_labels = st.checkbox(
            "Hiện nhãn bit 0/1 (khi ≤ 32 bit hiển thị)",
            value=True,
            key="show_bit_labels",
        )
        norm_freq = st.checkbox(
            "Chuẩn hóa trục tần số theo f / Rb",
            value=False,
            key="norm_freq",
        )
        psd_db = st.checkbox(
            "Hiển thị PSD theo thang dB (re 1 V²/Hz)",
            value=False,
            key="psd_db",
        )

    if submitted:
        try:
            cfg = _build_config_from_widgets()
            prev_bundle: SimulationBundle | None = st.session_state.get("active_bundle")
            st.session_state["active_bundle"] = execute_simulation(cfg)
            st.session_state["sim_error"] = None
            if prev_bundle is None or prev_bundle.config != cfg:
                st.session_state["prepared_csv_config"] = None
                st.session_state["prepared_csv_bytes"] = None
        except (ValueError, TypeError, NotImplementedError) as exc:
            # Never leave stale simulation or export results visible after an invalid apply
            st.session_state["active_bundle"] = None
            st.session_state["sim_error"] = str(exc)
            st.session_state["prepared_csv_config"] = None
            st.session_state["prepared_csv_bytes"] = None

    if st.session_state.get("sim_error"):
        st.error(
            f"Lỗi dữ liệu/tham số đầu vào: {st.session_state['sim_error']} — "
            "Kết quả cũ đã được xóa để tránh nhầm lẫn. Vui lòng chỉnh lại tham số và nhấn "
            "'Áp dụng / Mô phỏng'."
        )
        return

    bundle: SimulationBundle | None = st.session_state.get("active_bundle")
    if bundle is None:
        return

    sig = bundle.signal
    dc = bundle.dc

    # Padding disclosure
    if sig.pad_count > 0:
        st.info(
            f"**Thông báo đệm bit (Right-padding Disclosure):** Chuỗi gốc gồm "
            f"`{sig.original_bits.size}` bit (`{sig.original_duration_s * 1e3:.4g} ms`) "
            f"đã đệm thêm **`{sig.pad_count}` bit `0`** ở cuối thành `{sig.padded_bits.size}` bit "
            f"(`{sig.duration_s * 1e3:.4g} ms`) để tròn nhóm cho mã **{sig.scheme.value}**. "
            f"Các phép đo công suất, DC và phổ ở chế độ đơn lẻ tính trên toàn bộ tín hiệu đã đệm."
        )

    # Top summary metrics arranged in 3 + 2 grid so values never truncate on narrow viewports
    row1_c1, row1_c2, row1_c3 = st.columns(3)
    row1_c1.metric(
        "Số bit (Gốc / Đã đệm)",
        f"{sig.original_bits.size} / {sig.padded_bits.size}",
        delta=f"+{sig.pad_count} bit đệm" if sig.pad_count > 0 else "Không đệm",
        delta_color="off",
    )
    row1_c2.metric(
        "Thời lượng quan sát",
        f"{sig.duration_s * 1e3:.4g} ms",
        delta=f"Fs = {sig.sample_rate_hz:g} Hz ({sig.n_samples} mẫu)",
        delta_color="off",
    )
    row1_c3.metric(
        "Tốc độ Symbol / Chip",
        f"{sig.symbol_rate_baud:g} baud",
        delta=f"{sig.samples_per_symbol} mẫu / khoảng mức",
        delta_color="off",
    )

    row2_c1, row2_c2 = st.columns(2)
    row2_c1.metric(
        "Điện áp trung bình DC & Công suất",
        f"{dc.mean_v:+.4f} V",
        delta=f"P_total = {dc.total_power_v2:.4f} V²",
        delta_color="off",
    )
    row2_c2.metric(
        "Tỷ phần công suất DC",
        f"{dc.dc_fraction * 100.0:.2f}%",
        delta="Phát hiện DC" if dc.has_dc else "Dưới ngưỡng DC",
        delta_color="inverse" if dc.has_dc else "off",
    )

    tab_wave, tab_spec, tab_base, tab_clk, tab_cmp = st.tabs(
        [
            "1. Dạng sóng",
            "2. Phổ FFT & PSD",
            "3. Trôi đường nền RC",
            "4. Lệch xung nhịp",
            "5. So sánh & Xuất dữ liệu",
        ]
    )

    with tab_wave:
        st.markdown(_SCHEME_CONVENTIONS_VI[sig.scheme])
        fig_w = plot_waveform(
            sig,
            start_bit=plot_start_bit,
            max_bits=plot_max_bits,
            time_unit=time_unit,
            show_bit_boundaries=show_bit_boundaries,
            show_symbol_boundaries=show_symbol_boundaries,
            show_bit_labels=show_bit_labels,
        )
        _render_figure(fig_w)

        preview_bits = "".join(str(int(b)) for b in sig.padded_bits[:64])
        suffix = "..." if sig.padded_bits.size > 64 else ""
        st.caption(
            f"Chuỗi bit sau đệm (tối đa 64 bit đầu): `{preview_bits}{suffix}` | "
            f"Mật độ chuyển mức quan sát: `{sig.transitions_per_bit:.3f}` chuyển mức/bit "
            f"(`{sig.transitions_count}` lần chuyển mức giữa các khoảng kề nhau)."
        )

    with tab_spec:
        fig_s = plot_spectrum(
            bundle.fft_freq_hz,
            bundle.fft_amp_v,
            bundle.psd_freq_hz,
            bundle.psd_v2_hz,
            bit_rate=sig.bit_rate,
            dc=dc,
            normalized_freq=norm_freq,
            psd_db=psd_db,
        )
        _render_figure(fig_s)

        df_hz = sig.sample_rate_hz / float(sig.n_samples)
        dc_table = pd.DataFrame(
            [
                {
                    "Điện áp trung bình (V)": f"{dc.mean_v:+.6f}",
                    "Công suất DC (V²)": f"{dc.dc_power_v2:.6f}",
                    "Tổng công suất trung bình (V²)": f"{dc.total_power_v2:.6f}",
                    "Tỷ phần DC (%)": f"{dc.dc_fraction * 100.0:.4f}",
                    "Ngưỡng phát hiện (%)": f"{dc.threshold * 100.0:.2f}",
                    "Kết luận DC": "Có thành phần DC" if dc.has_dc else "Không phát hiện DC",
                    "Độ phân giải Δf (Hz)": f"{df_hz:.4f}",
                }
            ]
        )
        st.dataframe(dc_table, hide_index=True, width="stretch")
        st.caption(
            "**Giải thích kỹ thuật:** Phổ biên độ FFT (đơn vị `V`) đo biên độ điều hòa rời rạc "
            "của bản ghi hữu hạn không nhân cửa sổ; Periodogram PSD (đơn vị `V²/Hz`, không khử "
            "trung bình để bảo toàn DC) đo phân bố công suất trên đơn vị tần số thỏa định lý "
            "Parseval `∑ PSD[k] · Δf = P_windowed`. Lưu ý: ước lượng trên một bản ghi hữu hạn "
            "khác với PSD kỳ vọng lý thuyết trên tập hợp ngẫu nhiên vô hạn (ensemble PSD); một "
            "chuỗi hữu hạn không cân bằng vẫn có thể xuất hiện DC khác 0 dù mã không có DC cố hữu."
        )

    with tab_base:
        fig_b = plot_baseline(
            sig,
            bundle.baseline,
            start_bit=plot_start_bit,
            max_bits=plot_max_bits,
            time_unit=time_unit,
        )
        _render_figure(fig_b)

        b_col1, b_col2, b_col3 = st.columns(3)
        b_col1.metric(
            "Hằng số thời gian τ",
            f"{bundle.baseline.tau_s * 1e3:.4g} ms",
            delta=f"τ / Tb = {bundle.baseline.tau_over_tb:g}",
            delta_color="off",
        )
        b_col2.metric(
            "Độ lệch nền lớn nhất max |b(t)|",
            f"{float(np.max(np.abs(bundle.baseline.baseline_v))):.4f} V",
        )
        b_col3.metric(
            "Đường nền cuối bản ghi b(T)",
            f"{float(bundle.baseline.baseline_v[-1]):+.4f} V",
        )
        st.caption(
            "**Mô hình ghép xoay chiều (Educational RC AC-Coupling):** `b[n] = α·b[n−1] + β·x[n]`, "
            "`y[n] = x[n] − b[n]` với `b[−1] = 0 V` (gồm quá độ ban đầu). Khi chuỗi có điện áp "
            "một chiều kéo dài (như chuỗi toàn `1` ở NRZ-L), tụ ghép nạp dần làm đường nền `b(t)` "
            "dâng lên và biên độ thu `y(t)` suy giảm mũ (`A·α^(n+1)` — droop), không phải nhiễu "
            "cộng ngẫu nhiên. Các mã cân bằng DC (Manchester, 8B6T) hạn chế tích lũy `b(t)`."
        )

    with tab_clk:
        clk = bundle.clock
        clk_wave = (
            bundle.baseline.received_v
            if bundle.config.clock_source is ClockSource.BASELINE_DISTORTED
            else None
        )
        fig_c = plot_clock_desync(
            sig,
            clk,
            received=clk_wave,
            start_bit=plot_start_bit,
            max_bits=plot_max_bits,
            time_unit=time_unit,
        )
        _render_figure(fig_c)

        rate_text = (
            "N/A (0 mẫu hợp lệ)"
            if clk.mismatch_rate is None
            else f"{clk.mismatch_rate * 100.0:.2f}%"
        )
        c_row1_1, c_row1_2 = st.columns(2)
        c_row1_1.metric(
            "Mẫu hợp lệ / Ngoài miền",
            f"{clk.valid_count} / {clk.invalid_count}",
            delta=f"Tổng {sig.n_levels} khoảng mức",
            delta_color="off",
        )
        c_row1_2.metric(
            "Sai khác mức quyết định (Mismatch)",
            f"{clk.mismatch_count}",
            delta=f"Tỷ lệ: {rate_text}",
            delta_color="off",
        )
        c_row2_1, c_row2_2 = st.columns(2)
        c_row2_1.metric(
            "Trượt ô thời gian (Slips)",
            f"{clk.slip_count}",
            delta="floor(t_j / Ts) ≠ j",
            delta_color="off",
        )
        c_row2_2.metric(
            "Chu kỳ lấy mẫu Tr vs Ts",
            f"{clk.receiver_period_s * 1e3:.5g} ms",
            delta=f"Ts = {clk.nominal_period_s * 1e3:.5g} ms",
            delta_color="off",
        )
        st.caption(
            "**Công khai mô hình vòng hở (Open-Loop Sampling Disclosure):** Phép thử lấy đúng "
            "`M` thời điểm dự kiến `t_j = (j + 0.5)·Tr + φ·Ts` mà **không** có mạch khôi phục xung "
            "nhịp (PLL/CDR). Các điểm rơi ra ngoài `[0, N/Fs)` được đánh dấu ngoài miền (không cắt "
            "ép vào biên). Chỉ số **Mismatch** đo tỷ lệ quyết định sai mức điện áp chip/symbol "
            "trên mẫu hợp lệ (hòa điểm chọn mức thấp hơn) — **KHÔNG phải Bit Error Rate (BER)** "
            "của bộ giải mã hoàn chỉnh; ví dụ chuỗi hằng số có thể trượt ô thời gian (`slips > 0`) "
            "nhưng không sai khác mức điện áp."
        )

    with tab_cmp:
        st.subheader("So sánh đa kỹ thuật mã hóa (cùng chuỗi đệm bội 8, cùng Rb, A, Fs)")
        enable_cmp = st.checkbox(
            "Tính toán bảng so sánh và chồng phổ PSD cho các mã đã chọn",
            value=False,
            key="enable_comparison",
        )
        selected_schemes = st.multiselect(
            "Các kỹ thuật mã hóa đưa vào so sánh",
            options=[s.value for s in LineCodingScheme],
            default=[s.value for s in LineCodingScheme],
            key="compare_schemes_select",
        )
        if enable_cmp:
            if not selected_schemes:
                st.warning("Vui lòng chọn ít nhất một kỹ thuật mã hóa để so sánh.")
            else:
                entries = compare_schemes(
                    sig.original_bits,
                    selected_schemes,
                    bit_rate=sig.bit_rate,
                    amplitude_v=sig.amplitude_v,
                    samples_per_bit=sig.samples_per_bit,
                    psd_window=bundle.config.psd_window,
                    dc_threshold=bundle.config.dc_threshold,
                )
                common_pad = entries[0].signal.pad_count
                common_bits = entries[0].signal.padded_bits.size
                dur_ms = entries[0].signal.duration_s * 1e3
                n_cmp = entries[0].signal.n_samples
                st.info(
                    f"**Chiến lược đệm công bằng (Common 8-bit Right-Padding):** Chuỗi gốc "
                    f"`{sig.original_bits.size}` bit được đệm chung **`+{common_pad}` bit `0`** "
                    f"thành `{common_bits}` bit (`{dur_ms:.4g} ms`, `{n_cmp}` mẫu tại "
                    f"`Fs = {sig.sample_rate_hz:g} Hz`) cho mọi mã được chọn. Cùng biên độ "
                    f"danh định `A = {sig.amplitude_v:g} V` **không** đồng nghĩa bằng công suất "
                    f"trung bình (ví dụ 2B1Q dùng `±A, ±3A`); bảng hiển thị công suất thực đo."
                )
                rows = [
                    {
                        "Mã đường truyền": e.scheme.value,
                        "Tốc độ Symbol/Chip (baud)": f"{e.signal.symbol_rate_baud:g}",
                        "Bit đệm chung": e.signal.pad_count,
                        "DC Mean (V)": f"{e.dc.mean_v:+.5f}",
                        "Công suất DC (V²)": f"{e.dc.dc_power_v2:.5f}",
                        "Tổng công suất (V²)": f"{e.dc.total_power_v2:.5f}",
                        "Tỷ phần DC (%)": f"{e.dc.dc_fraction * 100.0:.2f}",
                        "Phát hiện DC": "Có" if e.dc.has_dc else "Không",
                        "Chuyển mức / bit": f"{e.signal.transitions_per_bit:.3f}",
                    }
                    for e in entries
                ]
                st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

                fig_cmp = plot_psd_comparison(
                    entries,
                    bit_rate=sig.bit_rate,
                    normalized_freq=norm_freq,
                    psd_db=psd_db,
                )
                _render_figure(fig_cmp)
                del entries

        st.divider()
        st.subheader("Xuất dữ liệu mẫu CSV & ảnh đồ thị PNG (trên bộ nhớ)")
        slug = sig.scheme.value.lower().replace(" ", "_")

        if st.session_state.get("prepared_csv_config") != bundle.config:
            st.session_state["prepared_csv_config"] = None
            st.session_state["prepared_csv_bytes"] = None

        if (
            st.button(
                f"Chuẩn bị tệp CSV ({sig.scheme.value}, {sig.n_samples} mẫu)",
                key="prepare_csv",
            )
            and st.session_state.get("prepared_csv_bytes") is None
        ):
            st.session_state["prepared_csv_bytes"] = signal_to_csv_bytes(
                sig, baseline=bundle.baseline
            )
            st.session_state["prepared_csv_config"] = bundle.config

        prepared_csv: bytes | None = st.session_state.get("prepared_csv_bytes")
        if (
            prepared_csv is not None
            and st.session_state.get("prepared_csv_config") == bundle.config
        ):
            st.caption(
                f"Đã chuẩn bị sẵn CSV ({len(prepared_csv) / 1024.0:.1f} KiB) cho cấu hình hiện tại."
            )
            st.download_button(
                label=f"Tải xuống CSV mẫu dạng sóng & đường nền ({sig.scheme.value})",
                data=prepared_csv,
                file_name=f"linecoding_{slug}_samples.csv",
                mime="text/csv",
                key="download_csv",
            )

        enable_png = st.checkbox(
            "Kết xuất ảnh PNG (150 DPI) cho đồ thị dạng sóng và phổ hiện tại",
            value=False,
            key="enable_png_export",
        )
        if enable_png:
            p_col1, p_col2 = st.columns(2)
            fig_w_exp = plot_waveform(
                sig,
                start_bit=plot_start_bit,
                max_bits=plot_max_bits,
                time_unit=time_unit,
                show_bit_boundaries=show_bit_boundaries,
                show_symbol_boundaries=show_symbol_boundaries,
                show_bit_labels=show_bit_labels,
            )
            try:
                png_wave = figure_to_png_bytes(fig_w_exp)
            finally:
                plt.close(fig_w_exp)

            fig_s_exp = plot_spectrum(
                bundle.fft_freq_hz,
                bundle.fft_amp_v,
                bundle.psd_freq_hz,
                bundle.psd_v2_hz,
                bit_rate=sig.bit_rate,
                dc=dc,
                normalized_freq=norm_freq,
                psd_db=psd_db,
            )
            try:
                png_spec = figure_to_png_bytes(fig_s_exp)
            finally:
                plt.close(fig_s_exp)

            p_col1.download_button(
                label="Tải ảnh PNG — Dạng sóng miền thời gian",
                data=png_wave,
                file_name=f"linecoding_{slug}_waveform.png",
                mime="image/png",
                key="download_png_waveform",
            )
            p_col2.download_button(
                label="Tải ảnh PNG — Phổ FFT & PSD",
                data=png_spec,
                file_name=f"linecoding_{slug}_spectrum.png",
                mime="image/png",
                key="download_png_spectrum",
            )
