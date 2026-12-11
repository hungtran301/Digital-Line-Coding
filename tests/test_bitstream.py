"""Tests for binary input parsing and deterministic bitstream generation (FR-01, FR-02)."""

from __future__ import annotations

import numpy as np
import pytest

from linecoding.bitstream import generate_bits, pad_bits_right, parse_bits
from linecoding.models import MAX_BITS, MAX_SEED, BitPatternMode


def test_parse_bits_accepts_ascii_binary_with_whitespace() -> None:
    bits = parse_bits(" 10\n01\t\r ")
    assert bits.dtype == np.uint8
    assert not bits.flags.writeable
    np.testing.assert_array_equal(bits, np.array([1, 0, 0, 1], dtype=np.uint8))

    single = parse_bits("0")
    np.testing.assert_array_equal(single, np.array([0], dtype=np.uint8))

    max_str = "10" * (MAX_BITS // 2)
    assert parse_bits(max_str).size == MAX_BITS


@pytest.mark.parametrize(
    "invalid_input",
    [
        "",
        "   \n\t\r  ",
        "102",
        "01a",
        "0b101",
        "０１",  # full-width Unicode digits must be rejected
        "10\u00a001",  # non-ASCII NBSP must be rejected
        "1_0",
        "1" * (MAX_BITS + 1),
    ],
)
def test_parse_bits_rejects_invalid_strings(invalid_input: str) -> None:
    with pytest.raises(ValueError):
        parse_bits(invalid_input)


def test_parse_bits_rejects_non_string_types() -> None:
    for non_str in (None, 1011, [1, 0, 1, 1], b"1011"):
        with pytest.raises(TypeError):
            parse_bits(non_str)  # type: ignore[arg-type]


def test_generate_bits_seeded_random_reproducibility() -> None:
    a = generate_bits(BitPatternMode.RANDOM, 64, seed=42)
    b = generate_bits("random", 64, seed=42)
    c = generate_bits("random", 64, seed=43)

    assert a.dtype == np.uint8
    assert not a.flags.writeable
    np.testing.assert_array_equal(a, b)
    assert not np.array_equal(a, c)
    assert set(np.unique(a)).issubset({0, 1})

    # Short lengths < default run_length (8) must work for non-long-run modes
    short = generate_bits("random", 3, seed=0)
    assert short.size == 3

    max_seed_bits = generate_bits("random", 16, seed=MAX_SEED)
    assert max_seed_bits.size == 16


def test_generate_bits_deterministic_patterns() -> None:
    zeros = generate_bits(BitPatternMode.ALL_ZEROS, 7)
    np.testing.assert_array_equal(zeros, np.zeros(7, dtype=np.uint8))

    ones = generate_bits(BitPatternMode.ALL_ONES, 5)
    np.testing.assert_array_equal(ones, np.ones(5, dtype=np.uint8))

    alt = generate_bits(BitPatternMode.ALTERNATING, 7)
    np.testing.assert_array_equal(alt, np.array([0, 1, 0, 1, 0, 1, 0], dtype=np.uint8))

    long_runs = generate_bits(BitPatternMode.LONG_RUNS, 10, run_length=3)
    np.testing.assert_array_equal(
        long_runs,
        np.array([0, 0, 0, 1, 1, 1, 0, 0, 0, 1], dtype=np.uint8),
    )

    exact_run = generate_bits("long_runs", 4, run_length=4)
    np.testing.assert_array_equal(exact_run, np.array([0, 0, 0, 0], dtype=np.uint8))


def test_generate_bits_rejects_invalid_parameters() -> None:
    with pytest.raises(ValueError):
        generate_bits("unknown_mode", 8)
    with pytest.raises(ValueError):
        generate_bits("random", 0)
    with pytest.raises(ValueError):
        generate_bits("random", MAX_BITS + 1)
    with pytest.raises(ValueError):
        generate_bits("random", 8, seed=-1)
    with pytest.raises(ValueError):
        generate_bits("random", 8, seed=MAX_SEED + 1)
    with pytest.raises(ValueError):
        generate_bits("long_runs", 8, run_length=0)
    with pytest.raises(ValueError):
        generate_bits("long_runs", 8, run_length=9)
    with pytest.raises(TypeError):
        generate_bits("random", True)  # type: ignore[arg-type]


def test_pad_bits_right_preserves_original_and_appends_zeros() -> None:
    orig, padded, count = pad_bits_right([1, 0, 1], 8)
    assert count == 5
    np.testing.assert_array_equal(orig, np.array([1, 0, 1], dtype=np.uint8))
    np.testing.assert_array_equal(padded, np.array([1, 0, 1, 0, 0, 0, 0, 0], dtype=np.uint8))
    assert not orig.flags.writeable
    assert not padded.flags.writeable

    orig2, padded2, count2 = pad_bits_right([1, 1, 0, 0], 2)
    assert count2 == 0
    np.testing.assert_array_equal(orig2, padded2)
