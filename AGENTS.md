# Agent instructions

## Mission
Build a scientifically correct Digital Line Coding & Signal Visualizer, not a mock UI. All seven encoders and all mandatory FRs must be operational before claiming completion.

## Source of truth and context budget
- Read this file, `docs/SPEC.md`, `docs/ROADMAP.md`, `docs/STATUS.md` first. Then read only relevant sections of ALGORITHMS, ARCHITECTURE, TEST_PLAN, REFERENCES. Inspect existing files before editing. User's explicit new instruction prevails; record changes to specs and tests. If docs conflict, stop the affected part and document the conflict; proceed on independent work.
- Preserve existing code and user changes; no destructive git commands, unrelated rewrites, or fabricated results. No secrets or network services. Do not install unnecessary packages. Use a local virtual environment.
- Prefer simple pure NumPy functions, type hints, docstrings with units, explicit initial states and immutable result conventions. No Streamlit imports in core. No duplicated formula implementations in UI. Avoid premature abstraction, custom CSS frameworks, React, databases, and background workers.
- Keep code and tests in English; UI and user-facing README in Vietnamese with technical terms. No placeholder algorithms, random fabricated data, fake charts, or `pass` in required paths. Explicitly mark unsupported features.
- Use actual tests: write/extend a test, demonstrate relevant failure where possible, implement, run targeted test, then regression suite. Never weaken a test merely to pass. Do not claim commands ran unless they ran. For 8B6T, do not invent a codebook or claim standards compliance without evidence.
- Work on one phase at a time unless AUTOPILOT is explicitly requested. Do not require user approval for ordinary local edits; do not proceed through failed gates. If a blocker is external, record it and continue independent tasks without marking the blocked phase passed.
- After every phase, update STATUS with changed files, exact test commands/results, actual blockers, next action; keep <= 120 lines, archive only if necessary. Report succinctly in Vietnamese. Avoid reprinting whole files when editing directly in workspace. If no file/terminal tools exist, provide patches and explicitly mark tests unrun.

## Quality gates
Run from root with active environment: `python -m pytest -q`, `python -m ruff check .`, `python -m ruff format --check .`. For finished UI also run AppTest and a manual browser smoke test when possible. Check `git diff` or equivalent. A phase is PASS only when its scope and tests meet ROADMAP and TEST_PLAN. Final delivery must include working installation/run instructions, references, known limitations and actual verification.
