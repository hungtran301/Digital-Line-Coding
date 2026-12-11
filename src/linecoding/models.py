"""Core data models, enumerations, constants, and validation contracts.

All signal arrays stored in result dataclasses are 1-D NumPy arrays marked
read-only (`flags.writeable == False`) to guarantee immutability across
encoding, spectral analysis, channel simulation, and plotting layers.
"""

from __future__ import annotations

import math
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType

import numpy as np
from numpy.typing import ArrayLike, NDArray

# ---------------------------------------------------------------------------
# Specification constants and bounds (docs/SPEC.md & docs/ALGORITHMS.md)
# ---------------------------------------------------------------------------

DEFAULT_BITSTRING: str = "10110010"
MIN_BITS: int = 1
MAX_BITS: int = 4096

DEFAULT_SEED: int = 42
MIN_SEED: int = 0
MAX_SEED: int = 2**32 - 1
DEFAULT_RUN_LENGTH: int = 8

DEFAULT_BIT_RATE_BPS: float = 1000.0
MIN_BIT_RATE_BPS: float = 10.0
MAX_BIT_RATE_BPS: float = 100_000.0

DEFAULT_AMPLITUDE_V: float = 1.0
MIN_AMPLITUDE_V: float = 0.1
MAX_AMPLITUDE_V: float = 5.0

DEFAULT_SAMPLES_PER_BIT: int = 60
ALLOWED_SAMPLES_PER_BIT: tuple[int, ...] = (24, 60, 120)
SAMPLES_PER_BIT_DIVISOR: int = 6
MAX_GENERATED_SAMPLES: int = 600_000

DEFAULT_DC_THRESHOLD: float = 0.01
MIN_DC_THRESHOLD: float = 0.0
MAX_DC_THRESHOLD: float = 1.0

DEFAULT_TAU_OVER_TB: float = 8.0
MIN_TAU_OVER_TB: float = 0.25
MAX_TAU_OVER_TB: float = 128.0

DEFAULT_CLOCK_PPM: float = 0.0
MIN_CLOCK_PPM: float = -50_000.0
MAX_CLOCK_PPM: float = 50_000.0

DEFAULT_CLOCK_PHASE: float = 0.0
MIN_CLOCK_PHASE: float = -0.49
MAX_CLOCK_PHASE: float = 0.49

DEFAULT_PLOT_MAX_BITS: int = 64


# ---------------------------------------------------------------------------
# Enumerations and exceptions
# ---------------------------------------------------------------------------


class LineCodingScheme(StrEnum):
    """Supported digital line coding schemes."""

    NRZ_L = "NRZ-L"
    NRZ_I = "NRZ-I"
    MANCHESTER = "Manchester"
    DIFF_MANCHESTER = "Differential Manchester"
    TWO_B_ONE_Q = "2B1Q"
    EIGHT_B_SIX_T = "8B6T"
    MLT_3 = "MLT-3"


class BitSourceMode(StrEnum):
    """Input bit source selector for interactive simulations."""

    MANUAL = "manual"
    GENERATOR = "generator"


class BitPatternMode(StrEnum):
    """Deterministic / seeded binary generator modes (FR-02)."""

    RANDOM = "random"
    ALL_ZEROS = "all_zeros"
    ALL_ONES = "all_ones"
    ALTERNATING = "alternating"
    LONG_RUNS = "long_runs"


class PsdWindow(StrEnum):
    """Supported periodogram window functions (FR-12)."""

    BOXCAR = "boxcar"
    HANN = "hann"


class ClockSource(StrEnum):
    """Signal source sampled by the open-loop receiver clock experiment (FR-15)."""

    IDEAL = "ideal"
    BASELINE_DISTORTED = "baseline_distorted"


class CodebookUnavailableError(NotImplementedError):
    """Raised when 8B6T encoding is requested without a verified 100BASE-T4 codebook."""


# ---------------------------------------------------------------------------
# Low-level validation helpers
# ---------------------------------------------------------------------------


def _require_strict_int(value: object, name: str) -> int:
    """Validate that ``value`` is an integer and not a boolean."""
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer, got {type(value).__name__}.")
    return int(value)


def _require_finite_float(value: object, name: str) -> float:
    """Validate that ``value`` is a finite real number and not a boolean."""
    if isinstance(value, bool) or not isinstance(value, (int, float, np.number)):
        raise TypeError(f"{name} must be a real number, got {type(value).__name__}.")
    if isinstance(value, (complex, np.complexfloating)):
        raise TypeError(f"{name} must be a real number, got complex.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite, got {value!r}.")
    return result


def validate_positive_finite(
    value: float,
    name: str,
    *,
    min_value: float | None = None,
    max_value: float | None = None,
) -> float:
    """Validate a strictly positive, finite floating-point parameter."""
    result = _require_finite_float(value, name)
    if result <= 0.0:
        raise ValueError(f"{name} must be positive (> 0), got {result}.")
    if min_value is not None and result < min_value:
        raise ValueError(f"{name} must be >= {min_value}, got {result}.")
    if max_value is not None and result > max_value:
        raise ValueError(f"{name} must be <= {max_value}, got {result}.")
    return result


def validate_range_finite(
    value: float,
    name: str,
    *,
    min_value: float,
    max_value: float,
) -> float:
    """Validate a finite floating-point parameter within ``[min_value, max_value]``."""
    result = _require_finite_float(value, name)
    if result < min_value or result > max_value:
        raise ValueError(f"{name} must be in [{min_value}, {max_value}], got {result}.")
    return result


def validate_bit_length(length: int) -> int:
    """Validate requested bitstream length in ``[MIN_BITS, MAX_BITS]``."""
    n = _require_strict_int(length, "length")
    if n < MIN_BITS or n > MAX_BITS:
        raise ValueError(f"length must be between {MIN_BITS} and {MAX_BITS}, got {n}.")
    return n


def validate_seed(seed: int) -> int:
    """Validate RNG seed in ``[0, 2**32 - 1]``."""
    s = _require_strict_int(seed, "seed")
    if s < MIN_SEED or s > MAX_SEED:
        raise ValueError(f"seed must be between {MIN_SEED} and {MAX_SEED}, got {s}.")
    return s


def validate_run_length(run_length: int, length: int) -> int:
    """Validate long-run pattern length ``L`` in ``[1, length]``."""
    valid_len = validate_bit_length(length)
    run = _require_strict_int(run_length, "run_length")
    if run < 1 or run > valid_len:
        raise ValueError(f"run_length must be between 1 and {valid_len}, got {run}.")
    return run


def validate_samples_per_bit(samples_per_bit: int, *, strict_choices: bool = False) -> int:
    """Validate samples per bit (divisible by 6; optionally restricted to UI choices)."""
    spb = _require_strict_int(samples_per_bit, "samples_per_bit")
    if spb < SAMPLES_PER_BIT_DIVISOR or spb % SAMPLES_PER_BIT_DIVISOR != 0:
        raise ValueError(
            f"samples_per_bit must be a positive multiple of {SAMPLES_PER_BIT_DIVISOR}, got {spb}."
        )
    if strict_choices and spb not in ALLOWED_SAMPLES_PER_BIT:
        allowed = ", ".join(str(x) for x in ALLOWED_SAMPLES_PER_BIT)
        raise ValueError(f"samples_per_bit must be one of ({allowed}), got {spb}.")
    return spb


def validate_sample_budget(padded_bit_count: int, samples_per_bit: int) -> int:
    """Compute total generated sample count and enforce ``MAX_GENERATED_SAMPLES`` cap."""
    bits_n = _require_strict_int(padded_bit_count, "padded_bit_count")
    if bits_n < 1:
        raise ValueError(f"padded_bit_count must be >= 1, got {bits_n}.")
    spb = validate_samples_per_bit(samples_per_bit)
    total_samples = bits_n * spb
    if total_samples > MAX_GENERATED_SAMPLES:
        raise ValueError(
            f"Requested {total_samples} samples exceeds maximum limit of {MAX_GENERATED_SAMPLES}."
        )
    return total_samples


def validate_bit_array(
    bits: ArrayLike,
    *,
    max_length: int = MAX_BITS,
    name: str = "bits",
) -> NDArray[np.uint8]:
    """Validate a 1-D binary integer sequence and return an immutable ``uint8`` copy.

    Strings, booleans, floating-point arrays, multi-dimensional arrays, out-of-range
    lengths, and values outside ``{0, 1}`` are rejected.
    """
    if isinstance(bits, (str, bytes, bytearray)):
        raise TypeError(f"{name} must be a 1-D integer sequence, not {type(bits).__name__}.")

    raw = np.asarray(bits)
    if raw.ndim != 1:
        raise ValueError(f"{name} must be 1-D, got {raw.ndim}-D array.")
    if raw.size < MIN_BITS or raw.size > max_length:
        raise ValueError(
            f"{name} length must be between {MIN_BITS} and {max_length}, got {raw.size}."
        )
    if raw.dtype == np.bool_ or not np.issubdtype(raw.dtype, np.integer):
        raise TypeError(f"{name} elements must be integers 0 or 1, got dtype {raw.dtype}.")
    if not bool(np.all((raw == 0) | (raw == 1))):
        raise ValueError(f"{name} must contain only binary values 0 and 1.")

    out = np.array(raw, dtype=np.uint8, copy=True)
    out.setflags(write=False)
    return out


def _readonly_float64_1d(
    values: ArrayLike,
    name: str,
    *,
    allow_nan: bool = False,
) -> NDArray[np.float64]:
    """Convert ``values`` to an owned, read-only 1-D ``float64`` NumPy array."""
    raw = np.asarray(values)
    if raw.ndim != 1:
        raise ValueError(f"{name} must be 1-D, got {raw.ndim}-D.")
    if raw.size < 1:
        raise ValueError(f"{name} must be non-empty.")
    if raw.dtype == np.bool_ or not np.issubdtype(raw.dtype, np.number):
        raise TypeError(f"{name} must be numeric, got dtype {raw.dtype}.")
    if np.issubdtype(raw.dtype, np.complexfloating):
        raise TypeError(f"{name} must contain real numbers, got complex.")

    out = np.array(raw, dtype=np.float64, copy=True)
    if allow_nan:
        if bool(np.any(np.isinf(out))):
            raise ValueError(f"{name} must not contain infinite values.")
    elif not bool(np.all(np.isfinite(out))):
        raise ValueError(f"{name} must contain only finite values.")

    out.setflags(write=False)
    return out


def _readonly_bool_1d(values: ArrayLike, name: str) -> NDArray[np.bool_]:
    """Convert ``values`` to an owned, read-only 1-D ``bool_`` NumPy array."""
    raw = np.asarray(values)
    if raw.ndim != 1 or raw.size < 1:
        raise ValueError(f"{name} must be a non-empty 1-D boolean array.")
    if raw.dtype != np.bool_:
        raise TypeError(f"{name} must have boolean dtype, got {raw.dtype}.")
    out = np.array(raw, dtype=np.bool_, copy=True)
    out.setflags(write=False)
    return out


def _readonly_int64_1d(values: ArrayLike, name: str) -> NDArray[np.int64]:
    """Convert ``values`` to an owned, read-only 1-D ``int64`` NumPy array."""
    raw = np.asarray(values)
    if raw.ndim != 1 or raw.size < 1:
        raise ValueError(f"{name} must be a non-empty 1-D integer array.")
    if raw.dtype == np.bool_ or not np.issubdtype(raw.dtype, np.integer):
        raise TypeError(f"{name} must have integer dtype, got {raw.dtype}.")
    out = np.array(raw, dtype=np.int64, copy=True)
    out.setflags(write=False)
    return out


# ---------------------------------------------------------------------------
# Scheme specifications and registry metadata
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SchemeSpec:
    """Timing and alphabet metadata for a digital line coding scheme.

    Attributes:
        scheme: Canonical scheme identifier.
        group_bits: Number of input bits consumed per encoded group.
        levels_per_group: Number of discrete chip/symbol intervals emitted per group.
        level_multipliers: Sorted legal voltage multipliers relative to ``A`` (dimensionless).
    """

    scheme: LineCodingScheme
    group_bits: int
    levels_per_group: int
    level_multipliers: tuple[int, ...]

    def padded_bit_length(self, bit_count: int) -> int:
        """Return right-padded bit count as a multiple of ``group_bits``."""
        n = _require_strict_int(bit_count, "bit_count")
        if n < 1:
            raise ValueError(f"bit_count must be >= 1, got {n}.")
        remainder = n % self.group_bits
        return n if remainder == 0 else n + (self.group_bits - remainder)

    def samples_per_symbol(self, samples_per_bit: int) -> int:
        """Return integer sample count per emitted level/chip interval."""
        spb = validate_samples_per_bit(samples_per_bit)
        numerator = spb * self.group_bits
        if numerator % self.levels_per_group != 0:
            raise ValueError(
                f"Incompatible samples_per_bit={spb} for {self.scheme.value} "
                f"({self.levels_per_group} levels per {self.group_bits} bits)."
            )
        return numerator // self.levels_per_group

    def legal_levels_v(self, amplitude_v: float) -> NDArray[np.float64]:
        """Return sorted read-only legal voltage levels in volts (V) for ``amplitude_v``."""
        amp = validate_positive_finite(amplitude_v, "amplitude_v")
        arr = amp * np.asarray(self.level_multipliers, dtype=np.float64)
        arr.setflags(write=False)
        return arr


SCHEME_SPECS: Mapping[LineCodingScheme, SchemeSpec] = MappingProxyType(
    {
        LineCodingScheme.NRZ_L: SchemeSpec(
            scheme=LineCodingScheme.NRZ_L,
            group_bits=1,
            levels_per_group=1,
            level_multipliers=(-1, 1),
        ),
        LineCodingScheme.NRZ_I: SchemeSpec(
            scheme=LineCodingScheme.NRZ_I,
            group_bits=1,
            levels_per_group=1,
            level_multipliers=(-1, 1),
        ),
        LineCodingScheme.MANCHESTER: SchemeSpec(
            scheme=LineCodingScheme.MANCHESTER,
            group_bits=1,
            levels_per_group=2,
            level_multipliers=(-1, 1),
        ),
        LineCodingScheme.DIFF_MANCHESTER: SchemeSpec(
            scheme=LineCodingScheme.DIFF_MANCHESTER,
            group_bits=1,
            levels_per_group=2,
            level_multipliers=(-1, 1),
        ),
        LineCodingScheme.TWO_B_ONE_Q: SchemeSpec(
            scheme=LineCodingScheme.TWO_B_ONE_Q,
            group_bits=2,
            levels_per_group=1,
            level_multipliers=(-3, -1, 1, 3),
        ),
        LineCodingScheme.EIGHT_B_SIX_T: SchemeSpec(
            scheme=LineCodingScheme.EIGHT_B_SIX_T,
            group_bits=8,
            levels_per_group=6,
            level_multipliers=(-1, 0, 1),
        ),
        LineCodingScheme.MLT_3: SchemeSpec(
            scheme=LineCodingScheme.MLT_3,
            group_bits=1,
            levels_per_group=1,
            level_multipliers=(-1, 0, 1),
        ),
    }
)


def parse_scheme(scheme: LineCodingScheme | str) -> LineCodingScheme:
    """Resolve and strictly validate a ``LineCodingScheme`` enum or canonical name."""
    if isinstance(scheme, LineCodingScheme):
        return scheme
    if not isinstance(scheme, str):
        raise TypeError(f"scheme must be LineCodingScheme or str, got {type(scheme).__name__}.")
    try:
        return LineCodingScheme(scheme)
    except ValueError as exc:
        valid = ", ".join(s.value for s in LineCodingScheme)
        raise ValueError(f"Unknown line coding scheme {scheme!r}. Valid schemes: {valid}.") from exc


def get_scheme_spec(scheme: LineCodingScheme | str) -> SchemeSpec:
    """Return immutable ``SchemeSpec`` for a validated ``LineCodingScheme``."""
    return SCHEME_SPECS[parse_scheme(scheme)]


# ---------------------------------------------------------------------------
# Core signal, spectrum, channel, and UI configuration contracts
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LevelEncodingResult:
    """Discrete symbol/chip level sequence produced prior to time-domain oversampling.

    Attributes:
        scheme: Line coding scheme used.
        original_bits: Unpadded input bits (1-D ``uint8``, values in ``{0, 1}``).
        padded_bits: Right-padded input bits (1-D ``uint8``, values in ``{0, 1}``).
        pad_count: Number of trailing zero bits appended (bits).
        levels_v: Emitted voltage per symbol/chip interval in volts (V).
        group_bits: Bits per symbol group.
        levels_per_group: Emitted levels per symbol group.
        amplitude_v: Nominal voltage unit ``A`` in volts (V).
    """

    scheme: LineCodingScheme
    original_bits: NDArray[np.uint8]
    padded_bits: NDArray[np.uint8]
    pad_count: int
    levels_v: NDArray[np.float64]
    group_bits: int
    levels_per_group: int
    amplitude_v: float

    def __post_init__(self) -> None:
        scheme = parse_scheme(self.scheme)
        spec = get_scheme_spec(scheme)
        orig = validate_bit_array(self.original_bits, max_length=MAX_BITS, name="original_bits")
        padded = validate_bit_array(self.padded_bits, max_length=MAX_BITS, name="padded_bits")
        pad_count = _require_strict_int(self.pad_count, "pad_count")
        group_bits = _require_strict_int(self.group_bits, "group_bits")
        levels_per_group = _require_strict_int(self.levels_per_group, "levels_per_group")
        amp = validate_positive_finite(self.amplitude_v, "amplitude_v")
        levels = _readonly_float64_1d(self.levels_v, "levels_v")

        if group_bits != spec.group_bits or levels_per_group != spec.levels_per_group:
            raise ValueError(
                f"Group timing ({group_bits}, {levels_per_group}) does not match {scheme.value}."
            )
        if pad_count < 0 or padded.size != orig.size + pad_count:
            raise ValueError("padded_bits length must equal original_bits length + pad_count.")
        if padded.size % group_bits != 0:
            raise ValueError(f"padded_bits length ({padded.size}) must divide by {group_bits}.")
        if not np.array_equal(padded[: orig.size], orig):
            raise ValueError("padded_bits prefix must match original_bits.")
        if pad_count > 0 and not bool(np.all(padded[orig.size :] == 0)):
            raise ValueError("Right-padding bits must all be zero.")

        expected_levels = (padded.size // group_bits) * levels_per_group
        if levels.size != expected_levels:
            raise ValueError(
                f"levels_v length ({levels.size}) does not match expected {expected_levels}."
            )

        object.__setattr__(self, "scheme", scheme)
        object.__setattr__(self, "original_bits", orig)
        object.__setattr__(self, "padded_bits", padded)
        object.__setattr__(self, "pad_count", pad_count)
        object.__setattr__(self, "levels_v", levels)
        object.__setattr__(self, "group_bits", group_bits)
        object.__setattr__(self, "levels_per_group", levels_per_group)
        object.__setattr__(self, "amplitude_v", amp)


@dataclass(frozen=True, slots=True)
class EncodedSignal:
    """Immutable encoded digital baseband signal representation (docs/ALGORITHMS.md §1).

    Attributes:
        scheme: Line coding scheme identifier.
        original_bits: Original unpadded binary sequence (1-D ``uint8``).
        padded_bits: Zero-right-padded binary sequence (1-D ``uint8``).
        pad_count: Number of appended zero bits (bits).
        levels_v: Discrete chip/symbol voltage levels in volts (V, 1-D ``float64``).
        samples_v: Oversampled waveform voltages in volts (V, 1-D ``float64``).
        time_s: Sample timestamps ``n / sample_rate_hz`` in seconds (s, 1-D ``float64``).
        bit_rate: Bit rate ``Rb`` in bit/s.
        samples_per_bit: Integer samples per input bit ``SPB``.
        sample_rate_hz: Sampling frequency ``Fs = Rb * SPB`` in hertz (Hz).
        samples_per_symbol: Integer samples per chip/symbol level interval.
        symbol_duration_s: Chip/symbol interval duration ``Ts`` in seconds (s).
        amplitude_v: Nominal voltage scale ``A`` in volts (V).
    """

    scheme: LineCodingScheme
    original_bits: NDArray[np.uint8]
    padded_bits: NDArray[np.uint8]
    pad_count: int
    levels_v: NDArray[np.float64]
    samples_v: NDArray[np.float64]
    time_s: NDArray[np.float64]
    bit_rate: float
    samples_per_bit: int
    sample_rate_hz: float
    samples_per_symbol: int
    symbol_duration_s: float
    amplitude_v: float

    def __post_init__(self) -> None:
        scheme = parse_scheme(self.scheme)
        spec = get_scheme_spec(scheme)
        # Note: comparison mode (FR-17) may pad up to multiple of 8 for any scheme,
        # which for <= 4096 bits never exceeds MAX_BITS (4096 = 512 * 8).
        orig = validate_bit_array(self.original_bits, max_length=MAX_BITS, name="original_bits")
        padded = validate_bit_array(self.padded_bits, max_length=MAX_BITS, name="padded_bits")
        pad_count = _require_strict_int(self.pad_count, "pad_count")

        if pad_count < 0 or padded.size != orig.size + pad_count:
            raise ValueError("padded_bits length must equal original_bits length + pad_count.")
        if padded.size % spec.group_bits != 0:
            raise ValueError(
                f"padded_bits length ({padded.size}) must be a multiple of {spec.group_bits}."
            )
        if not np.array_equal(padded[: orig.size], orig):
            raise ValueError("padded_bits prefix must match original_bits.")
        if pad_count > 0 and not bool(np.all(padded[orig.size :] == 0)):
            raise ValueError("Appended padding bits must all be zero.")

        bit_rate = validate_positive_finite(self.bit_rate, "bit_rate")
        amp = validate_positive_finite(self.amplitude_v, "amplitude_v")
        spb = validate_samples_per_bit(self.samples_per_bit)
        expected_total_samples = validate_sample_budget(padded.size, spb)

        expected_sps = spec.samples_per_symbol(spb)
        sps = _require_strict_int(self.samples_per_symbol, "samples_per_symbol")
        if sps != expected_sps:
            raise ValueError(
                f"samples_per_symbol ({sps}) does not match expected {expected_sps} "
                f"for {scheme.value} at SPB={spb}."
            )

        fs = validate_positive_finite(self.sample_rate_hz, "sample_rate_hz")
        expected_fs = bit_rate * spb
        if not math.isclose(fs, expected_fs, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(
                f"sample_rate_hz ({fs}) must equal bit_rate * samples_per_bit ({expected_fs})."
            )

        ts = validate_positive_finite(self.symbol_duration_s, "symbol_duration_s")
        expected_ts = sps / fs
        if not math.isclose(ts, expected_ts, rel_tol=1e-12, abs_tol=1e-15):
            raise ValueError(
                f"symbol_duration_s ({ts}) must equal samples_per_symbol / sample_rate_hz "
                f"({expected_ts})."
            )

        levels = _readonly_float64_1d(self.levels_v, "levels_v")
        expected_levels = (padded.size // spec.group_bits) * spec.levels_per_group
        if levels.size != expected_levels:
            raise ValueError(
                f"levels_v length ({levels.size}) does not match expected {expected_levels}."
            )

        samples = _readonly_float64_1d(self.samples_v, "samples_v")
        time_arr = _readonly_float64_1d(self.time_s, "time_s")
        if samples.size != expected_total_samples or time_arr.size != expected_total_samples:
            raise ValueError(
                f"samples_v ({samples.size}) and time_s ({time_arr.size}) must both have "
                f"length {expected_total_samples}."
            )

        object.__setattr__(self, "scheme", scheme)
        object.__setattr__(self, "original_bits", orig)
        object.__setattr__(self, "padded_bits", padded)
        object.__setattr__(self, "pad_count", pad_count)
        object.__setattr__(self, "levels_v", levels)
        object.__setattr__(self, "samples_v", samples)
        object.__setattr__(self, "time_s", time_arr)
        object.__setattr__(self, "bit_rate", bit_rate)
        object.__setattr__(self, "samples_per_bit", spb)
        object.__setattr__(self, "sample_rate_hz", fs)
        object.__setattr__(self, "samples_per_symbol", sps)
        object.__setattr__(self, "symbol_duration_s", ts)
        object.__setattr__(self, "amplitude_v", amp)

    @property
    def n_samples(self) -> int:
        """Total number of time-domain samples ``N``."""
        return int(self.samples_v.size)

    @property
    def n_levels(self) -> int:
        """Total number of emitted chip/symbol intervals ``M``."""
        return int(self.levels_v.size)

    @property
    def bit_duration_s(self) -> float:
        """Nominal bit period ``Tb = 1 / Rb`` in seconds (s)."""
        return 1.0 / self.bit_rate

    @property
    def original_duration_s(self) -> float:
        """Unpadded input duration ``len(original_bits) / Rb`` in seconds (s)."""
        return float(self.original_bits.size) / self.bit_rate

    @property
    def duration_s(self) -> float:
        """Total observation duration ``N / Fs`` in seconds (s)."""
        return float(self.samples_v.size) / self.sample_rate_hz

    @property
    def symbol_rate_baud(self) -> float:
        """Chip/symbol rate ``1 / Ts`` in baud (intervals/s)."""
        return 1.0 / self.symbol_duration_s

    @property
    def transitions_count(self) -> int:
        """Count of unequal adjacent emitted levels (excluding pre-t=0 initial state)."""
        if self.levels_v.size <= 1:
            return 0
        return int(np.count_nonzero(self.levels_v[1:] != self.levels_v[:-1]))

    @property
    def transitions_per_bit(self) -> float:
        """Observed level transitions per padded bit (dimensionless)."""
        return float(self.transitions_count) / float(self.padded_bits.size)


@dataclass(frozen=True, slots=True)
class DCMetrics:
    """Time-domain DC component metrics (docs/ALGORITHMS.md §4, FR-13).

    Attributes:
        mean_v: Signed sample mean voltage in volts (V).
        dc_power_v2: DC power ``mean_v ** 2`` in square volts (V²).
        total_power_v2: Total average power ``mean(x ** 2)`` in square volts (V²).
        dc_fraction: Ratio ``dc_power_v2 / total_power_v2`` (0 when total power is 0).
        threshold: Configured detection threshold on ``dc_fraction`` in ``[0, 1]``.
        has_dc: True iff ``total_power_v2 > 0`` and ``dc_fraction > threshold``.
    """

    mean_v: float
    dc_power_v2: float
    total_power_v2: float
    dc_fraction: float
    threshold: float
    has_dc: bool

    def __post_init__(self) -> None:
        mean_v = _require_finite_float(self.mean_v, "mean_v")
        dc_p = _require_finite_float(self.dc_power_v2, "dc_power_v2")
        tot_p = _require_finite_float(self.total_power_v2, "total_power_v2")
        frac = _require_finite_float(self.dc_fraction, "dc_fraction")
        thresh = validate_range_finite(
            self.threshold,
            "threshold",
            min_value=MIN_DC_THRESHOLD,
            max_value=MAX_DC_THRESHOLD,
        )
        if dc_p < 0.0 or tot_p < 0.0 or frac < 0.0:
            raise ValueError("Power and DC fraction metrics must be non-negative.")
        if not isinstance(self.has_dc, bool):
            raise TypeError("has_dc must be a bool.")

        object.__setattr__(self, "mean_v", mean_v)
        object.__setattr__(self, "dc_power_v2", dc_p)
        object.__setattr__(self, "total_power_v2", tot_p)
        object.__setattr__(self, "dc_fraction", frac)
        object.__setattr__(self, "threshold", thresh)


@dataclass(frozen=True, slots=True)
class BaselineResult:
    """Causal first-order RC AC-coupling simulation result (docs/ALGORITHMS.md §5, FR-14).

    Attributes:
        baseline_v: Estimated slow baseline offset ``b[n]`` in volts (V).
        received_v: High-pass coupled output ``y[n] = x[n] - b[n]`` in volts (V).
        tau_over_tb: Normalized time constant ``tau / Tb`` (dimensionless).
        tau_s: RC time constant ``tau`` in seconds (s).
        alpha: Discrete-time pole ``exp(-1 / (Fs * tau))`` (dimensionless).
    """

    baseline_v: NDArray[np.float64]
    received_v: NDArray[np.float64]
    tau_over_tb: float
    tau_s: float
    alpha: float

    def __post_init__(self) -> None:
        b = _readonly_float64_1d(self.baseline_v, "baseline_v")
        y = _readonly_float64_1d(self.received_v, "received_v")
        if b.size != y.size:
            raise ValueError("baseline_v and received_v must have identical lengths.")
        tau_ratio = validate_positive_finite(self.tau_over_tb, "tau_over_tb")
        tau_s = validate_positive_finite(self.tau_s, "tau_s")
        alpha = validate_range_finite(self.alpha, "alpha", min_value=0.0, max_value=1.0)

        object.__setattr__(self, "baseline_v", b)
        object.__setattr__(self, "received_v", y)
        object.__setattr__(self, "tau_over_tb", tau_ratio)
        object.__setattr__(self, "tau_s", tau_s)
        object.__setattr__(self, "alpha", alpha)

    def __iter__(self) -> Iterator[NDArray[np.float64]]:
        """Allow unpacking ``baseline_v, received_v = simulate_baseline(...)``."""
        yield self.baseline_v
        yield self.received_v


@dataclass(frozen=True, slots=True)
class ClockDesyncResult:
    """Open-loop receiver clock sampling experiment output (docs/ALGORITHMS.md §6, FR-15).

    Note: ``mismatch_rate`` measures chip/symbol voltage-level decision mismatches
    at planned open-loop sample instants, NOT end-to-end Bit Error Rate (BER).
    """

    nominal_times_s: NDArray[np.float64]
    sample_times_s: NDArray[np.float64]
    valid_mask: NDArray[np.bool_]
    sample_indices: NDArray[np.int64]
    sampled_values_v: NDArray[np.float64]
    decided_levels_v: NDArray[np.float64]
    expected_levels_v: NDArray[np.float64]
    mismatch_mask: NDArray[np.bool_]
    slip_mask: NDArray[np.bool_]
    valid_count: int
    invalid_count: int
    mismatch_count: int
    mismatch_rate: float | None
    slip_count: int
    ppm: float
    phase_offset: float
    nominal_period_s: float
    receiver_period_s: float

    def __post_init__(self) -> None:
        nom_t = _readonly_float64_1d(self.nominal_times_s, "nominal_times_s")
        act_t = _readonly_float64_1d(self.sample_times_s, "sample_times_s")
        valid = _readonly_bool_1d(self.valid_mask, "valid_mask")
        idx = _readonly_int64_1d(self.sample_indices, "sample_indices")
        sampled = _readonly_float64_1d(self.sampled_values_v, "sampled_values_v", allow_nan=True)
        decided = _readonly_float64_1d(self.decided_levels_v, "decided_levels_v", allow_nan=True)
        expected = _readonly_float64_1d(self.expected_levels_v, "expected_levels_v")
        mismatch = _readonly_bool_1d(self.mismatch_mask, "mismatch_mask")
        slip = _readonly_bool_1d(self.slip_mask, "slip_mask")

        m = expected.size
        lengths = {
            nom_t.size,
            act_t.size,
            valid.size,
            idx.size,
            sampled.size,
            decided.size,
            mismatch.size,
            slip.size,
        }
        if lengths != {m}:
            raise ValueError(
                "All per-interval arrays in ClockDesyncResult must have identical size."
            )

        valid_count = _require_strict_int(self.valid_count, "valid_count")
        invalid_count = _require_strict_int(self.invalid_count, "invalid_count")
        mismatch_count = _require_strict_int(self.mismatch_count, "mismatch_count")
        slip_count = _require_strict_int(self.slip_count, "slip_count")

        if valid_count != int(np.count_nonzero(valid)) or invalid_count != m - valid_count:
            raise ValueError("valid_count / invalid_count inconsistent with valid_mask.")
        if mismatch_count != int(np.count_nonzero(mismatch)):
            raise ValueError("mismatch_count inconsistent with mismatch_mask.")
        if slip_count != int(np.count_nonzero(slip)):
            raise ValueError("slip_count inconsistent with slip_mask.")

        if valid_count == 0:
            if self.mismatch_rate is not None:
                raise ValueError("mismatch_rate must be None when valid_count == 0.")
            rate: float | None = None
        else:
            if self.mismatch_rate is None:
                raise ValueError("mismatch_rate must be float when valid_count > 0.")
            rate = validate_range_finite(
                self.mismatch_rate,
                "mismatch_rate",
                min_value=0.0,
                max_value=1.0,
            )

        ppm = _require_finite_float(self.ppm, "ppm")
        phase = _require_finite_float(self.phase_offset, "phase_offset")
        ts = validate_positive_finite(self.nominal_period_s, "nominal_period_s")
        tr = validate_positive_finite(self.receiver_period_s, "receiver_period_s")

        object.__setattr__(self, "nominal_times_s", nom_t)
        object.__setattr__(self, "sample_times_s", act_t)
        object.__setattr__(self, "valid_mask", valid)
        object.__setattr__(self, "sample_indices", idx)
        object.__setattr__(self, "sampled_values_v", sampled)
        object.__setattr__(self, "decided_levels_v", decided)
        object.__setattr__(self, "expected_levels_v", expected)
        object.__setattr__(self, "mismatch_mask", mismatch)
        object.__setattr__(self, "slip_mask", slip)
        object.__setattr__(self, "valid_count", valid_count)
        object.__setattr__(self, "invalid_count", invalid_count)
        object.__setattr__(self, "mismatch_count", mismatch_count)
        object.__setattr__(self, "mismatch_rate", rate)
        object.__setattr__(self, "slip_count", slip_count)
        object.__setattr__(self, "ppm", ppm)
        object.__setattr__(self, "phase_offset", phase)
        object.__setattr__(self, "nominal_period_s", ts)
        object.__setattr__(self, "receiver_period_s", tr)


@dataclass(frozen=True, slots=True)
class SimulationConfig:
    """Validated interactive dashboard simulation configuration (docs/SPEC.md Input contract)."""

    bit_source: BitSourceMode = BitSourceMode.MANUAL
    manual_bits: str = DEFAULT_BITSTRING
    pattern_mode: BitPatternMode = BitPatternMode.RANDOM
    bit_length: int = 16
    seed: int = DEFAULT_SEED
    run_length: int = DEFAULT_RUN_LENGTH
    scheme: LineCodingScheme = LineCodingScheme.NRZ_L
    bit_rate: float = DEFAULT_BIT_RATE_BPS
    amplitude_v: float = DEFAULT_AMPLITUDE_V
    samples_per_bit: int = DEFAULT_SAMPLES_PER_BIT
    psd_window: PsdWindow = PsdWindow.BOXCAR
    dc_threshold: float = DEFAULT_DC_THRESHOLD
    tau_over_tb: float = DEFAULT_TAU_OVER_TB
    clock_ppm: float = DEFAULT_CLOCK_PPM
    clock_phase: float = DEFAULT_CLOCK_PHASE
    clock_source: ClockSource = ClockSource.IDEAL

    def __post_init__(self) -> None:
        bit_source = BitSourceMode(self.bit_source)
        if not isinstance(self.manual_bits, str):
            raise TypeError("manual_bits must be a string.")
        pattern_mode = BitPatternMode(self.pattern_mode)
        bit_length = validate_bit_length(self.bit_length)
        seed = validate_seed(self.seed)
        if bit_source is BitSourceMode.GENERATOR and pattern_mode is BitPatternMode.LONG_RUNS:
            run_length = validate_run_length(self.run_length, bit_length)
        else:
            run_length = validate_bit_length(self.run_length)
        scheme = parse_scheme(self.scheme)
        bit_rate = validate_positive_finite(
            self.bit_rate,
            "bit_rate",
            min_value=MIN_BIT_RATE_BPS,
            max_value=MAX_BIT_RATE_BPS,
        )
        amplitude_v = validate_positive_finite(
            self.amplitude_v,
            "amplitude_v",
            min_value=MIN_AMPLITUDE_V,
            max_value=MAX_AMPLITUDE_V,
        )
        spb = validate_samples_per_bit(self.samples_per_bit, strict_choices=True)
        psd_window = PsdWindow(self.psd_window)
        dc_threshold = validate_range_finite(
            self.dc_threshold,
            "dc_threshold",
            min_value=MIN_DC_THRESHOLD,
            max_value=MAX_DC_THRESHOLD,
        )
        tau_over_tb = validate_positive_finite(
            self.tau_over_tb,
            "tau_over_tb",
            min_value=MIN_TAU_OVER_TB,
            max_value=MAX_TAU_OVER_TB,
        )
        clock_ppm = validate_range_finite(
            self.clock_ppm,
            "clock_ppm",
            min_value=MIN_CLOCK_PPM,
            max_value=MAX_CLOCK_PPM,
        )
        clock_phase = validate_range_finite(
            self.clock_phase,
            "clock_phase",
            min_value=MIN_CLOCK_PHASE,
            max_value=MAX_CLOCK_PHASE,
        )
        clock_source = ClockSource(self.clock_source)

        object.__setattr__(self, "bit_source", bit_source)
        object.__setattr__(self, "pattern_mode", pattern_mode)
        object.__setattr__(self, "bit_length", bit_length)
        object.__setattr__(self, "seed", seed)
        object.__setattr__(self, "run_length", run_length)
        object.__setattr__(self, "scheme", scheme)
        object.__setattr__(self, "bit_rate", bit_rate)
        object.__setattr__(self, "amplitude_v", amplitude_v)
        object.__setattr__(self, "samples_per_bit", spb)
        object.__setattr__(self, "psd_window", psd_window)
        object.__setattr__(self, "dc_threshold", dc_threshold)
        object.__setattr__(self, "tau_over_tb", tau_over_tb)
        object.__setattr__(self, "clock_ppm", clock_ppm)
        object.__setattr__(self, "clock_phase", clock_phase)
        object.__setattr__(self, "clock_source", clock_source)
