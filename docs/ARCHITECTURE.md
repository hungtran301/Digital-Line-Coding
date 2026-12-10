# Architecture and implementation conventions

## Target repository
```text
line-coding-visualizer/
├── AGENTS.md
├── START_HERE.md
├── docs/                    # this kit; keep as source of truth
├── prompts/
├── README.md                # generated during P0, finalized P7
├── pyproject.toml            # build metadata, deps, pytest, Ruff
├── requirements-lock.txt     # tested resolved deps, generated from clean venv
├── .gitignore
├── app.py                    # Streamlit entry point only
├── src/linecoding/
│   ├── __init__.py
│   ├── models.py             # dataclasses, enum, validation
│   ├── bitstream.py          # parser and seeded generator
│   ├── encoders.py           # seven level encoders + registry
│   ├── waveform.py           # shared sample/time construction
│   ├── spectrum.py           # amplitude FFT, PSD, DC
│   ├── channel.py            # baseline RC and clock simulation
│   ├── plots.py              # pure Matplotlib figure factories
│   ├── data/
│   │   ├── codebook_8b6t.csv # verified standard mapping
│   │   └── provenance.md
│   └── ui.py                # Streamlit components/orchestration
└── tests/
    ├── test_bitstream.py
    ├── test_encoders.py
    ├── test_codebook.py
    ├── test_waveform.py
    ├── test_spectrum.py
    ├── test_channel.py
    ├── test_plots.py
    └── test_app.py
```

## Module boundaries and API
Public signatures are proposed contracts; define concrete dataclasses and types in P0 and keep callers synchronized. No imports from UI to core in reverse. `models.py` imports only standard library/NumPy; encoders and waveform may use models; spectrum/channel accept arrays or EncodedSignal; plots take results, never recalculate formulas; UI coordinates. No circular imports.

| Function | Return / responsibility |
|---|---|
| `parse_bits(text: str)` | 1-D uint8, strict input validation |
| `generate_bits(mode, length, *, seed=42, run_length=8)` | 1-D uint8, deterministic, local RNG |
| `encode(bits, scheme, *, bit_rate, amplitude_v, samples_per_bit)` | EncodedSignal (waveform builder invoked through one public entry) |
| `encode_levels(bits, scheme, amplitude_v)` | validated padded bits, levels and samples-per-symbol ratio; no UI |
| `amplitude_spectrum(samples, fs)` | frequency_hz, amplitude_v arrays |
| `periodogram(samples, fs, window='boxcar')` | frequency_hz, density_v2_hz arrays |
| `dc_metrics(samples, threshold=0.01)` | typed metrics with signed mean, powers, flag |
| `simulate_baseline(signal, tau_over_tb)` | estimated baseline and received arrays |
| `simulate_clock(signal, *, ppm=0, phase=0, received=None)` | decision values, expected levels, nominal/actual times, valid masks, counts |
| `plot_waveform(signal, ...)` etc. | Matplotlib Figure, no show(), no disk writes |

Use numpy.typing.NDArray annotations as useful; no unnecessary plugin architecture. Validate core inputs independent of UI. `encode_levels` can be private if a clean public `encode` is sufficient; document actual signatures. Resources via `importlib.resources`; include CSV in wheel and test clean install/import outside repo. Avoid CWD-relative resource access.

## UI layout
- Header: title + short explanation. Sidebar/form: source (manual/random/all 0/all 1/alternating/long runs), length/seed/run length, code, Rb, A, SPB. Use explicit Apply/Simulate form to avoid recomputation per keystroke; each submitted valid change updates output. Keep random seed stable. Invalid submission clears results or explicitly labels previous output stale.
- Summary: original/padded bits, duration, symbol/chip rate, measured DC and power.
- Tabs/sections: waveform; FFT & PSD; baseline; clock; optional comparison. Each plot has axes/units, legend and succinct interpretation. Use shared bit time axis; optional normalized f/Rb. Default plot 64 bits; user can select start and count with capped marker/label counts. Use st.pyplot and close each figure in finally. Core no pyplot side effects.
- Baseline: tau/Tb, overlay original/baseline/received; show droop on long runs; not additive noise. Clock: ppm, phase, source ideal/received, show planned vs actual points, valid/invalid, mismatch/slips and explanation. Both independently available.
- Optional compare: same padded sequence, A, Rb, SPB; metrics table and PSD overlay; calculate only on request and release arrays/figures. CSV metadata/units and PNG from BytesIO (optional).
- No unnecessary custom CSS or extra JS. Wide layout but readable on narrower screens. No network at runtime. Do not add animations or other features before scientific gates.

## Tooling
Use Python 3.12 in venv; declare compatible dependency ranges in pyproject, resolve and record actual tested versions from a clean environment (do not invent version pin values). Build with setuptools or another minimal backend, include package data. Runtime: numpy, matplotlib, streamlit, pandas. Dev extras: pytest, ruff, optionally pytest-cov and SciPy for independent PSD oracle only. Set pytest testpaths and headless Agg backend in tests. Ruff lint and format, clear errors. `python -m pip install -e '.[dev]'` (PowerShell: `python -m pip install -e ".[dev]"`). `python -m streamlit run app.py`; tests: `python -m pytest -q`. Ensure Windows commands and POSIX equivalents in README. No global installs, network deployments, credentials or auto git commits unless requested.
