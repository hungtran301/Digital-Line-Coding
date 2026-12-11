"""Hand-derived vector and invariant tests for the six basic line encoders (FR-03..07, FR-09)."""

from __future__ import annotations

import numpy as np
import pytest

from linecoding.bitstream import parse_bits
from linecoding.encoders import available_schemes, encode_levels
from linecoding.models import LineCodingScheme


@pytest.mark.parametrize(
    ("scheme", "expected"),
    [
        (LineCodingScheme.NRZ_L, [1.0, -1.0, 1.0, 1.0]),
        (LineCodingScheme.NRZ_I, [1.0, 1.0, -1.0, 1.0]),
        (LineCodingScheme.MANCHESTER, [-1.0, 1.0, 1.0, -1.0, -1.0, 1.0, -1.0, 1.0]),
        (
            LineCodingScheme.DIFF_MANCHESTER,
            [-1.0, 1.0, -1.0, 1.0, 1.0, -1.0, -1.0, 1.0],
        ),
        (LineCodingScheme.TWO_B_ONE_Q, [3.0, 1.0]),
        (LineCodingScheme.MLT_3, [1.0, 1.0, 0.0, -1.0]),
    ],
)
def test_known_vectors_for_1011_at_unit_amplitude(
    scheme: LineCodingScheme,
    expected: list[float],
) -> None:
    bits = parse_bits("1011")
    result = encode_levels(bits, scheme, amplitude_v=1.0)
    assert result.pad_count == 0
    np.testing.assert_array_equal(result.original_bits, bits)
    np.testing.assert_array_equal(result.padded_bits, bits)
    np.testing.assert_allclose(
        result.levels_v, np.array(expected, dtype=np.float64), rtol=1e-12, atol=1e-12
    )


def test_amplitude_scaling_and_state_reset_between_calls() -> None:
    bits = np.array([1, 0, 1, 1], dtype=np.uint8)
    for scheme in (
        LineCodingScheme.NRZ_L,
        LineCodingScheme.NRZ_I,
        LineCodingScheme.MANCHESTER,
        LineCodingScheme.DIFF_MANCHESTER,
        LineCodingScheme.TWO_B_ONE_Q,
        LineCodingScheme.MLT_3,
    ):
        first = encode_levels(bits, scheme, amplitude_v=2.5)
        second = encode_levels(bits, scheme, amplitude_v=2.5)
        unit = encode_levels(bits, scheme, amplitude_v=1.0)
        np.testing.assert_allclose(first.levels_v, second.levels_v, rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(first.levels_v, 2.5 * unit.levels_v, rtol=1e-12, atol=1e-12)


def test_nrzi_all_zeros_holds_initial_negative_level() -> None:
    res = encode_levels(parse_bits("0000"), LineCodingScheme.NRZ_I, amplitude_v=1.5)
    np.testing.assert_allclose(res.levels_v, np.array([-1.5, -1.5, -1.5, -1.5]))


def test_manchester_and_diff_manchester_midpoint_transitions_and_zero_mean() -> None:
    bits = parse_bits("001101001011")
    for scheme in (LineCodingScheme.MANCHESTER, LineCodingScheme.DIFF_MANCHESTER):
        res = encode_levels(bits, scheme, amplitude_v=2.0)
        pairs = res.levels_v.reshape(-1, 2)
        # Every bit must transition between opposite polarities at midpoint
        np.testing.assert_allclose(pairs[:, 0], -pairs[:, 1], rtol=1e-12, atol=1e-12)
        assert abs(float(np.mean(res.levels_v))) <= 1e-12


def test_2b1q_all_dibits_and_odd_length_right_padding() -> None:
    # 00 -> -3A, 01 -> -A, 11 -> +A, 10 -> +3A
    res = encode_levels(parse_bits("00011110"), LineCodingScheme.TWO_B_ONE_Q, amplitude_v=1.0)
    assert res.pad_count == 0
    np.testing.assert_allclose(res.levels_v, np.array([-3.0, -1.0, 1.0, 3.0]))

    odd = encode_levels(parse_bits("1"), LineCodingScheme.TWO_B_ONE_Q, amplitude_v=1.0)
    assert odd.pad_count == 1
    np.testing.assert_array_equal(odd.original_bits, np.array([1], dtype=np.uint8))
    np.testing.assert_array_equal(odd.padded_bits, np.array([1, 0], dtype=np.uint8))
    np.testing.assert_allclose(odd.levels_v, np.array([3.0]))


def test_mlt3_five_ones_cycle_and_all_zeros() -> None:
    ones = encode_levels(parse_bits("11111"), LineCodingScheme.MLT_3, amplitude_v=1.0)
    np.testing.assert_allclose(ones.levels_v, np.array([1.0, 0.0, -1.0, 0.0, 1.0]))

    zeros = encode_levels(parse_bits("0000"), LineCodingScheme.MLT_3, amplitude_v=2.0)
    np.testing.assert_allclose(zeros.levels_v, np.zeros(4, dtype=np.float64))


def test_input_array_not_mutated_by_encoders() -> None:
    bits = np.array([1, 0, 1], dtype=np.uint8)
    snapshot = bits.copy()
    res = encode_levels(bits, LineCodingScheme.TWO_B_ONE_Q, amplitude_v=1.0)
    np.testing.assert_array_equal(bits, snapshot)
    assert res.pad_count == 1


def test_all_seven_schemes_registered_and_available() -> None:
    assert available_schemes() == tuple(LineCodingScheme)


def test_stateful_encoders_match_explicit_bit_by_bit_reference() -> None:
    rng = np.random.default_rng(12345)
    bits = rng.integers(0, 2, size=256, dtype=np.uint8)
    amp = 1.75

    # Reference NRZ-I: initial -A, toggle on 1, hold on 0
    nrzi_ref = []
    cur = -amp
    for b in bits:
        if b == 1:
            cur = -cur
        nrzi_ref.append(cur)
    np.testing.assert_allclose(
        encode_levels(bits, LineCodingScheme.NRZ_I, amplitude_v=amp).levels_v,
        np.array(nrzi_ref, dtype=np.float64),
        rtol=1e-12,
        atol=1e-12,
    )

    # Reference Diff Manchester: initial -A; invert start on 0, hold on 1, invert mid
    dm_ref = []
    prev_end = -amp
    for b in bits:
        first = -prev_end if b == 0 else prev_end
        second = -first
        dm_ref.extend([first, second])
        prev_end = second
    np.testing.assert_allclose(
        encode_levels(bits, LineCodingScheme.DIFF_MANCHESTER, amplitude_v=amp).levels_v,
        np.array(dm_ref, dtype=np.float64),
        rtol=1e-12,
        atol=1e-12,
    )

    # Reference MLT-3: cycle [0, +A, 0, -A], state 0 at start, increment mod 4 on 1
    cycle = [0.0, amp, 0.0, -amp]
    idx = 0
    mlt3_ref = []
    for b in bits:
        if b == 1:
            idx = (idx + 1) % 4
        mlt3_ref.append(cycle[idx])
    np.testing.assert_allclose(
        encode_levels(bits, LineCodingScheme.MLT_3, amplitude_v=amp).levels_v,
        np.array(mlt3_ref, dtype=np.float64),
        rtol=1e-12,
        atol=1e-12,
    )
