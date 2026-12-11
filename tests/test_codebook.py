"""Verification tests for IEEE 802.3 100BASE-T4 8B6T codebook and encoder (FR-08, FR-10)."""

from __future__ import annotations

import hashlib
import math
from importlib import resources

import numpy as np
import pytest

from linecoding.bitstream import generate_bits, parse_bits
from linecoding.encoders import (
    encode_levels,
    is_scheme_available,
    load_8b6t_codebook,
    parse_8b6t_codebook_csv,
)
from linecoding.models import ALLOWED_SAMPLES_PER_BIT, CodebookUnavailableError, LineCodingScheme
from linecoding.waveform import encode


def test_packaged_8b6t_codebook_resource_and_provenance_exist() -> None:
    data_pkg = resources.files("linecoding").joinpath("data")
    csv_res = data_pkg.joinpath("codebook_8b6t.csv")
    prov_res = data_pkg.joinpath("provenance.md")

    assert csv_res.is_file()
    assert prov_res.is_file()

    csv_bytes = csv_res.read_bytes()
    sha256_hex = hashlib.sha256(csv_bytes).hexdigest()
    prov_text = prov_res.read_text(encoding="utf-8")
    # Provenance document must record the exact SHA-256 digest of the verified CSV
    assert sha256_hex in prov_text
    assert "23A" in prov_text
    assert "802.3" in prov_text


def test_8b6t_codebook_all_256_entries_structure_weights_and_uniqueness() -> None:
    table = load_8b6t_codebook()
    assert table.shape == (256, 6)
    assert table.dtype == np.int8
    assert not table.flags.writeable

    # Values strictly ternary {-1, 0, +1}
    assert set(np.unique(table).tolist()) == {-1, 0, 1}

    # Every canonical 100BASE-T4 data codeword has weight 0 or +1 (Clause 23.2.1.2.1)
    weights = np.sum(table, axis=1)
    assert set(np.unique(weights).tolist()) == {0, 1}

    # All 256 canonical 6-tuples must be distinct
    canonical_tuples = [tuple(int(x) for x in row) for row in table]
    assert len(set(canonical_tuples)) == 256

    # Allowed transmitted forms: canonical for weight 0, canonical and negated for weight +1.
    # Verify zero cross-byte collisions across all allowed transmitted codewords.
    seen_codewords: dict[tuple[int, ...], int] = {}
    for byte_val, tup in enumerate(canonical_tuples):
        assert tup not in seen_codewords, f"Collision on canonical tuple for byte {byte_val:#04x}"
        seen_codewords[tup] = byte_val
        if sum(tup) == 1:
            neg_tup = tuple(-x for x in tup)
            assert neg_tup not in seen_codewords, (
                f"Negated {byte_val:#04x} collides with {seen_codewords[neg_tup]:#04x}"
            )
            seen_codewords[neg_tup] = byte_val

    # Special non-data codewords (zero_code, eop1, eop4, bad_code) must not appear
    forbidden = {
        (0, 0, 0, 0, 0, 0),
        (1, 1, 1, 1, 1, 1),
        (-1, -1, -1, -1, -1, -1),
        (-1, -1, -1, 1, 1, 1),
    }
    assert forbidden.isdisjoint(seen_codewords)


@pytest.mark.parametrize(
    ("byte_hex", "expected_trits"),
    [
        ("00", [1, -1, 0, 0, 1, -1]),
        ("01", [0, 1, -1, 1, -1, 0]),
        ("1F", [0, -1, 1, 0, 1, -1]),
        ("20", [0, 0, -1, 1, 1, -1]),
        ("27", [-1, -1, 1, 1, 1, -1]),
        ("40", [1, 0, 1, 0, 0, -1]),
        ("48", [0, 0, 0, 1, 0, 0]),
        ("7F", [0, 0, 1, -1, -1, 1]),
        ("80", [1, -1, 1, 0, 0, -1]),
        ("88", [0, 1, 0, 0, 0, -1]),
        ("9E", [0, 1, 0, 1, -1, -1]),
        ("A0", [0, -1, 0, 1, 1, -1]),
        ("C0", [1, -1, 1, 0, 1, -1]),
        ("E0", [1, -1, 0, 1, 1, -1]),
        ("FF", [1, 0, -1, 1, 0, 0]),
    ],
)
def test_known_authoritative_ieee_23a_byte_vectors(
    byte_hex: str,
    expected_trits: list[int],
) -> None:
    byte_val = int(byte_hex, 16)
    bits = parse_bits(f"{byte_val:08b}")
    res = encode_levels(bits, LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=1.0)
    assert res.pad_count == 0
    np.testing.assert_allclose(res.levels_v, np.array(expected_trits, dtype=np.float64))


def test_8b6t_running_disparity_alternation_and_zero_weight_preservation() -> None:
    # 0x40 ('01000000') has canonical [+1, 0, +1, 0, 0, -1] (weight +1).
    # 0x00 ('00000000') has canonical [+1, -1, 0, 0, +1, -1] (weight 0).
    # Sequence: 0x40 (D: 0->1), 0x00 (D: 1->1, unchanged), 0x40 (D: 1->0, neg), 0x40 (D: 0->1)
    bits = parse_bits("01000000 00000000 01000000 01000000")
    res = encode_levels(bits, LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=2.0)

    c40 = np.array([1.0, 0.0, 1.0, 0.0, 0.0, -1.0]) * 2.0
    c00 = np.array([1.0, -1.0, 0.0, 0.0, 1.0, -1.0]) * 2.0
    expected = np.concatenate([c40, c00, -c40, c40])
    np.testing.assert_allclose(res.levels_v, expected, rtol=1e-12, atol=1e-12)


def test_8b6t_right_padding_single_bit_and_nine_bits() -> None:
    # Single '1' right-pads with 7 zeros -> '10000000' (0x80 -> [+1, -1, +1, 0, 0, -1])
    res_1 = encode_levels(parse_bits("1"), LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=1.0)
    assert res_1.pad_count == 7
    np.testing.assert_array_equal(
        res_1.padded_bits,
        np.array([1, 0, 0, 0, 0, 0, 0, 0], dtype=np.uint8),
    )
    np.testing.assert_allclose(res_1.levels_v, np.array([1.0, -1.0, 1.0, 0.0, 0.0, -1.0]))

    # 9 bits right-pad to 16 bits -> 12 ternary levels
    sig_9 = encode(
        parse_bits("101100101"),
        LineCodingScheme.EIGHT_B_SIX_T,
        bit_rate=1000.0,
        amplitude_v=1.0,
        samples_per_bit=60,
    )
    assert sig_9.pad_count == 7
    assert sig_9.n_levels == 12
    assert sig_9.samples_per_symbol == 80
    assert sig_9.n_samples == 960
    assert math.isclose(sig_9.duration_s, 0.016, rel_tol=1e-12)


def test_8b6t_running_disparity_bounded_across_all_bytes_and_long_random_stream() -> None:
    assert is_scheme_available(LineCodingScheme.EIGHT_B_SIX_T) is True

    # Concatenate all 256 possible bytes (2048 bits) and verify block-boundary D in {0, 1}
    all_bytes_bits = np.unpackbits(np.arange(256, dtype=np.uint8))
    res_all = encode_levels(all_bytes_bits, LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=1.0)
    groups_all = res_all.levels_v.reshape(256, 6)
    cum_disparity_all = np.cumsum(np.sum(groups_all, axis=1))
    assert set(np.unique(cum_disparity_all.astype(int)).tolist()).issubset({0, 1})

    # Maximum length 4096-bit seeded random stream (512 bytes)
    rand_bits = generate_bits("random", 4096, seed=2026)
    res_rand = encode_levels(rand_bits, LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=1.5)
    groups_rand = (res_rand.levels_v / 1.5).reshape(512, 6)
    cum_disparity_rand = np.cumsum(np.round(np.sum(groups_rand, axis=1)).astype(int))
    assert np.all((cum_disparity_rand == 0) | (cum_disparity_rand == 1))

    for spb in ALLOWED_SAMPLES_PER_BIT:
        sig = encode(parse_bits("10110010"), LineCodingScheme.EIGHT_B_SIX_T, samples_per_bit=spb)
        assert sig.n_samples == 8 * spb
        assert sig.samples_per_symbol == (4 * spb) // 3


def test_malformed_8b6t_csv_rejected() -> None:
    # Bad header
    with pytest.raises(ValueError, match="header"):
        parse_8b6t_codebook_csv("hex,a,b,c,d,e,f\n00,1,-1,0,0,1,-1\n")

    # Incomplete row count (< 256)
    with pytest.raises(ValueError, match="256"):
        parse_8b6t_codebook_csv("byte_hex,s0,s1,s2,s3,s4,s5\n00,1,-1,0,0,1,-1\n")

    # Construct 256 rows with an out-of-range symbol (+2)
    table = load_8b6t_codebook()
    lines = ["byte_hex,s0,s1,s2,s3,s4,s5"]
    for i in range(256):
        row = [int(x) for x in table[i]]
        if i == 5:
            row[0] = 2
        lines.append(f"{i:02X}," + ",".join(str(v) for v in row))
    with pytest.raises(ValueError):
        parse_8b6t_codebook_csv("\n".join(lines))

    # Construct 256 rows with invalid canonical weight (-1)
    lines_bad_weight = ["byte_hex,s0,s1,s2,s3,s4,s5"]
    for i in range(256):
        row = [int(x) for x in table[i]]
        if i == 0x40:
            row = [-x for x in row]  # weight -1
        lines_bad_weight.append(f"{i:02X}," + ",".join(str(v) for v in row))
    with pytest.raises(ValueError, match="weight"):
        parse_8b6t_codebook_csv("\n".join(lines_bad_weight))

    # Construct 256 rows with duplicate canonical mapping (permuted/duplicated row)
    lines_dup = ["byte_hex,s0,s1,s2,s3,s4,s5"]
    for i in range(256):
        src_idx = 0 if i == 1 else i
        row = [int(x) for x in table[src_idx]]
        lines_dup.append(f"{i:02X}," + ",".join(str(v) for v in row))
    with pytest.raises(ValueError, match="duplicate"):
        parse_8b6t_codebook_csv("\n".join(lines_dup))


def test_8b6t_vectorized_disparity_matches_step_by_step_reference_and_missing_file_guard(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    table = load_8b6t_codebook()
    rand_bits = generate_bits("random", 512, seed=99)
    amp = 1.25

    # Explicit step-by-step Clause 23.2.1.2.1 reference implementation
    disparity = 0
    ref_levels: list[float] = []
    for g in range(rand_bits.size // 8):
        octet_bits = rand_bits[8 * g : 8 * (g + 1)]
        byte_val = int("".join(str(int(b)) for b in octet_bits), 2)
        trits = [int(x) for x in table[byte_val]]
        w = sum(trits)
        if w == 0:
            emitted = trits
        elif disparity == 0:
            emitted = trits
            disparity = 1
        else:
            emitted = [-x for x in trits]
            disparity = 0
        ref_levels.extend(float(x) * amp for x in emitted)

    actual = encode_levels(rand_bits, LineCodingScheme.EIGHT_B_SIX_T, amplitude_v=amp)
    np.testing.assert_allclose(
        actual.levels_v,
        np.array(ref_levels, dtype=np.float64),
        rtol=1e-12,
        atol=1e-12,
    )

    # Simulate missing packaged CSV resource
    load_8b6t_codebook.cache_clear()

    def _missing_files(pkg: str):
        raise FileNotFoundError(pkg)

    monkeypatch.setattr(resources, "files", _missing_files)
    try:
        assert is_scheme_available(LineCodingScheme.EIGHT_B_SIX_T) is False
        with pytest.raises(CodebookUnavailableError):
            encode_levels(parse_bits("10110010"), LineCodingScheme.EIGHT_B_SIX_T)
    finally:
        load_8b6t_codebook.cache_clear()
