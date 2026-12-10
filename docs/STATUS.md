# Project status (living checkpoint)

Current phase: P0 PASS. Next mandatory phase: P1 (Basic encoding).

| Phase | Status |
|---|---|
| P0 | PASS |
| P1 | NOT_STARTED |
| P2 | NOT_STARTED (codebook not acquired/verified yet) |
| P3 | NOT_STARTED |
| P4 | NOT_STARTED |
| P5 | NOT_STARTED |
| P6 | NOT_STARTED / optional |
| P7 | NOT_STARTED |

Allowed states: NOT_STARTED, IN_PROGRESS, PASS, FAIL, BLOCKED, DEFERRED (optional only).

## Last work
- Phase / date / status: P0 Foundation / 2026-12-10 / PASS.
- Implemented FR and changed files:
  - Foundation contracts supporting FR-01..FR-16 (no encoder/spectrum/channel/UI implementation yet per P0 gate).
  - Created: `.gitignore`, `pyproject.toml`, `requirements-lock.txt`, `README.md`, `src/linecoding/__init__.py`, `src/linecoding/models.py`, `tests/conftest.py`, `tests/test_models.py`.
  - Updated: `docs/STATUS.md`.
- Commands actually run and output summary:
  - `py -3.12 -m venv .venv` -> created local Python 3.12.10 virtual environment.
  - `.\.venv\Scripts\python.exe -m pip install -e ".[dev]"` -> exit 0 (installed `numpy==2.5.5`, `matplotlib==3.11.2`, `pandas==2.3.3`, `streamlit==1.68.0`, `pytest==9.2.0`, `pytest-cov==7.1.0`, `ruff==0.17.6`, `scipy==1.18.1`).
  - Pre-implementation TDD check `python -m pytest -q` -> failed as expected (`ModuleNotFoundError: No module named 'linecoding.models'`).
  - `python -m pytest -q` (active `.venv`) -> `8 passed`.
  - `python -m ruff check .` (active `.venv`) -> `All checks passed!`.
  - `python -m ruff format --check .` (active `.venv`) -> `16 files already formatted` (exit 0).
  - Out-of-repo import check from `$env:TEMP` -> imported `linecoding 0.1.0` cleanly with 7 scheme specs and zero `streamlit`/`matplotlib` imports in core.
- Acceptance evidence / unrun tests:
  - Verified installable `src/` package, immutable read-only NumPy result contracts (`EncodedSignal`, `LevelEncodingResult`, `DCMetrics`, `BaselineResult`, `ClockDesyncResult`, `SimulationConfig`), all 7 `LineCodingScheme` timing ratios and alphabets, sample cap (`600000`) pre-allocation guard, and headless `Agg` backend in `tests/conftest.py`.
  - UI/AppTest and algorithm vector tests are intentionally unrun/not created yet (scheduled for P1–P5).
- Deviations and blockers:
  - Local Git repository initialized after Git 2.56.1 installation (local-only, no remote). No functional blockers for P0/P1.
- Next phase / exact next action:
  - Execute **Phase P1 (Basic encoding)**: read `docs/ALGORITHMS.md` §§1–2 and `docs/TEST_PLAN.md` §§A–B; create `tests/test_bitstream.py`, `tests/test_encoders.py`, `tests/test_waveform.py`; implement `src/linecoding/bitstream.py`, `src/linecoding/encoders.py` (6 basic encoders; keep 8B6T explicitly raising `CodebookUnavailableError`), and `src/linecoding/waveform.py`.
