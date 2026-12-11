# Project status (living checkpoint)

Current phase: P11 Final Release and Academic Submission Package PASS (`v1.0.0`, portable source archive `release/Digital-Line-Coding-v1.0.0.zip` verified via clean install + live browser smoke test; `P8.2` and `P9` SKIPPED BY USER).

| Phase | Status |
|---|---|
| P0 | PASS |
| P1 | PASS |
| P2 | PASS |
| P3 | PASS |
| P4 | PASS |
| P5 | PASS |
| P6 | PASS |
| P7 | PASS |
| P8 | PASS (Independent Audit Report in `docs/FINAL_AUDIT.md`) |
| P8.1 | PASS (All `AUD-01`..`AUD-08` Resolved in `docs/AUDIT_REMEDIATION.md`) |
| P8.2 | SKIPPED BY USER |
| P9 | SKIPPED BY USER |
| P10 | PASS (Academic documentation & reproducible experiments EXP-01..EXP-10 complete) |
| P11 | PASS (Final Release `v1.0.0`, Windows scripts, clean ZIP install & browser verified) |

Allowed states: NOT_STARTED, IN_PROGRESS, PASS, FAIL, BLOCKED, DEFERRED, SKIPPED BY USER.

## Last work
- Phase / date / status: P11 Final Release and Academic Submission Package / 2026-12-10 / PASS.
- Core freeze respected: zero modifications to line coding algorithms, FFT/PSD/DC, RC baseline, exact rational clock sampling, `ui.py`, `app.py`, or `codebook_8b6t.csv` (SHA-256 unchanged: `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`).
- Created / updated files:
  - Version metadata bumped to `1.0.0`: `pyproject.toml`, `src/linecoding/__init__.py`, `tests/test_models.py`.
  - Release & user docs: `CHANGELOG.md`, `RELEASE_NOTES.md`, `docs/RELEASE_CHECKLIST.md`, `README.md`, `docs/USER_GUIDE.md`, `docs/STATUS.md`, `.gitignore`.
  - Academic consistency refinements: `docs/ACADEMIC_REPORT.md`, `docs/EXPERIMENTS.md`.
  - Windows scripts (CRLF, UTF-8 no BOM): `setup.bat`, `run.bat`, `test.bat`.
  - Release package (outside Git via `.gitignore`): `release/Digital-Line-Coding-v1.0.0.zip` and `release/SHA256SUMS.txt`.
- Commands actually run and output summary:
  - Workspace `setup.bat` from `$env:TEMP` -> exit `0` (`linecoding 1.0.0`, codebook `(256, 6)`).
  - Workspace `test.bat` from `$env:TEMP` -> exit `0` (`207 passed in 68.24s`, `ruff check` OK, `ruff format --check` OK, `pip check` OK).
  - Clean ZIP extraction to `Kiểm thử phát hành v1.0.0\Digital-Line-Coding-v1.0.0`:
    - `setup.bat` -> exit `0` (fresh Python `3.12.10` `.venv`, 50 locked deps + editable `--no-deps`, `pip check` OK).
    - `test.bat` -> exit `0` (`207 passed in 79.29s`, `ruff check` OK, `ruff format --check` OK, `pip check` OK).
    - `run.bat` + live browser smoke test on `http://127.0.0.1:8501` -> `10/10 PASS` (verified by `BROWSER_HOST_FACTS`, `0` exceptions).
- Deviations, limitations, and blockers:
  - `P8.2` and `P9` explicitly marked `SKIPPED BY USER`.
  - No `LICENSE` file added without owner authorization; technical release readiness is distinguished from public redistribution authorization in `RELEASE_NOTES.md` and `docs/RELEASE_CHECKLIST.md`.
- Next action:
  - Project complete at `v1.0.0` (final phase P11 finished; no P12). Owner may fill personal placeholders in `docs/ACADEMIC_REPORT.md` and optionally commit/tag `v1.0.0`.
