"""Digital Line Coding & Signal Visualizer core package."""

from __future__ import annotations

from linecoding.bitstream import generate_bits, pad_bits_right, parse_bits
from linecoding.channel import simulate_baseline, simulate_clock
from linecoding.encoders import (
    available_schemes,
    encode_levels,
    is_scheme_available,
    load_8b6t_codebook,
    parse_8b6t_codebook_csv,
)
from linecoding.models import (
    ALLOWED_SAMPLES_PER_BIT,
    DEFAULT_AMPLITUDE_V,
    DEFAULT_BIT_RATE_BPS,
    DEFAULT_BITSTRING,
    DEFAULT_SAMPLES_PER_BIT,
    DEFAULT_SEED,
    MAX_BITS,
    MAX_GENERATED_SAMPLES,
    SCHEME_SPECS,
    BaselineResult,
    BitPatternMode,
    BitSourceMode,
    ClockDesyncResult,
    ClockSource,
    CodebookUnavailableError,
    DCMetrics,
    EncodedSignal,
    LevelEncodingResult,
    LineCodingScheme,
    PsdWindow,
    SchemeSpec,
    SimulationConfig,
    get_scheme_spec,
    parse_scheme,
)
from linecoding.spectrum import amplitude_spectrum, dc_metrics, periodogram
from linecoding.waveform import build_waveform, encode

__version__ = "1.0.0"

__all__ = [
    "ALLOWED_SAMPLES_PER_BIT",
    "BaselineResult",
    "BitPatternMode",
    "BitSourceMode",
    "ClockDesyncResult",
    "ClockSource",
    "CodebookUnavailableError",
    "DCMetrics",
    "DEFAULT_AMPLITUDE_V",
    "DEFAULT_BITSTRING",
    "DEFAULT_BIT_RATE_BPS",
    "DEFAULT_SAMPLES_PER_BIT",
    "DEFAULT_SEED",
    "EncodedSignal",
    "LevelEncodingResult",
    "LineCodingScheme",
    "MAX_BITS",
    "MAX_GENERATED_SAMPLES",
    "PsdWindow",
    "SCHEME_SPECS",
    "SchemeSpec",
    "SimulationConfig",
    "__version__",
    "amplitude_spectrum",
    "available_schemes",
    "build_waveform",
    "dc_metrics",
    "encode",
    "encode_levels",
    "generate_bits",
    "get_scheme_spec",
    "is_scheme_available",
    "load_8b6t_codebook",
    "pad_bits_right",
    "parse_8b6t_codebook_csv",
    "parse_bits",
    "parse_scheme",
    "periodogram",
    "simulate_baseline",
    "simulate_clock",
]
