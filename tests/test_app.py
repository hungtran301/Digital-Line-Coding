"""Streamlit AppTest integration tests for dashboard orchestration (FR-16..18, TEST_PLAN §E)."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from linecoding.models import BitPatternMode, BitSourceMode, ClockSource, LineCodingScheme

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_app_default_startup_has_no_exceptions_and_renders_metrics() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    assert not at.exception
    assert len(at.error) == 0
    assert len(at.metric) >= 4


@pytest.mark.parametrize("scheme", [s.value for s in LineCodingScheme])
def test_app_supports_all_seven_line_coding_schemes_and_odd_padding(scheme: str) -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # Enter 9-bit manual input to exercise padding disclosure on 2B1Q and 8B6T
    at.text_area(key="manual_bits").set_value("101100101")
    at.selectbox(key="scheme").select(scheme)
    at.button(key="apply_simulation").click()
    at.run()

    assert not at.exception
    assert len(at.error) == 0
    if scheme in (LineCodingScheme.TWO_B_ONE_Q.value, LineCodingScheme.EIGHT_B_SIX_T.value):
        assert any("pad" in info.value.lower() or "đệm" in info.value.lower() for info in at.info)


def test_app_invalid_manual_bits_clears_stale_results_and_recovers_on_valid_input() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    assert len(at.metric) >= 4

    # Submit invalid characters -> must display clear error and hide/clear stale metrics
    at.text_area(key="manual_bits").set_value("10102A")
    at.button(key="apply_simulation").click()
    at.run()

    assert not at.exception
    assert len(at.error) == 1
    assert len(at.metric) == 0

    # Recover with valid binary input -> error disappears and fresh metrics render
    at.text_area(key="manual_bits").set_value("11001100")
    at.button(key="apply_simulation").click()
    at.run()

    assert not at.exception
    assert len(at.error) == 0
    assert len(at.metric) >= 4


def test_app_seeded_generator_and_baseline_clock_controls() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    at.radio(key="bit_source").set_value(BitSourceMode.GENERATOR.value)
    at.selectbox(key="pattern_mode").select(BitPatternMode.ALTERNATING.value)
    at.number_input(key="bit_length").set_value(128)
    at.number_input(key="seed").set_value(42)
    at.selectbox(key="scheme").select(LineCodingScheme.NRZ_L.value)
    at.number_input(key="tau_over_tb").set_value(4.0)
    at.number_input(key="clock_ppm").set_value(30000.0)
    at.number_input(key="clock_phase").set_value(0.1)
    at.radio(key="clock_source").set_value(ClockSource.BASELINE_DISTORTED.value)
    at.button(key="apply_simulation").click()
    at.run()

    assert not at.exception
    assert len(at.error) == 0
    assert len(at.metric) >= 4


def test_app_optional_comparison_and_export_on_request() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    at.text_area(key="manual_bits").set_value("101100101")
    at.button(key="apply_simulation").click()
    at.run()
    assert not at.exception

    at.checkbox(key="enable_comparison").check()
    at.checkbox(key="enable_png_export").check()
    at.run()

    assert not at.exception
    assert len(at.error) == 0
    assert len(at.dataframe) >= 2


def test_app_lazy_csv_export_lifecycle_invalidation_and_recovery(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import linecoding.ui as ui_mod

    call_count = 0
    original_fn = ui_mod.signal_to_csv_bytes

    def _counting_csv(signal, *, baseline=None) -> bytes:
        nonlocal call_count
        call_count += 1
        return original_fn(signal, baseline=baseline)

    monkeypatch.setattr(ui_mod, "signal_to_csv_bytes", _counting_csv)

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    # Ordinary initial render must NOT serialize CSV
    assert call_count == 0
    assert at.session_state["prepared_csv_bytes"] is None

    # Ordinary display interaction rerun must NOT serialize CSV
    at.checkbox(key="show_bit_boundaries").uncheck()
    at.run()
    assert not at.exception
    assert call_count == 0

    # Explicit CSV preparation runs serialization exactly once
    at.button(key="prepare_csv").click()
    at.run()
    assert not at.exception
    assert call_count == 1
    assert at.session_state["prepared_csv_bytes"] is not None
    assert b"scheme=NRZ-L" in at.session_state["prepared_csv_bytes"]

    # Repeated rerun / repeated prepare click for unchanged config reuses prepared CSV
    at.checkbox(key="norm_freq").check()
    at.run()
    assert call_count == 1
    at.button(key="prepare_csv").click()
    at.run()
    assert call_count == 1

    # Changing simulation config invalidates prepared CSV immediately
    at.selectbox(key="scheme").select(LineCodingScheme.MANCHESTER.value)
    at.button(key="apply_simulation").click()
    at.run()
    assert not at.exception
    assert call_count == 1
    assert at.session_state["prepared_csv_bytes"] is None

    # Re-preparing produces fresh CSV matching the new scheme
    at.button(key="prepare_csv").click()
    at.run()
    assert call_count == 2
    assert b"scheme=Manchester" in at.session_state["prepared_csv_bytes"]

    # Invalid input clears prepared CSV so stale export data is never exposed
    at.text_area(key="manual_bits").set_value("102X")
    at.button(key="apply_simulation").click()
    at.run()
    assert not at.exception
    assert len(at.error) == 1
    assert at.session_state["prepared_csv_bytes"] is None

    # Valid recovery stays lazy until explicitly requested again
    at.text_area(key="manual_bits").set_value("11001100")
    at.button(key="apply_simulation").click()
    at.run()
    assert not at.exception
    assert len(at.error) == 0
    assert call_count == 2
    assert at.session_state["prepared_csv_bytes"] is None
