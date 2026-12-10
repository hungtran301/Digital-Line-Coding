# Phase prompts — copy a single fenced block at a time

The master prompt is only needed at the start of a new agent conversation. These prompts are intentionally short; the repository specs hold the detail. Do not paste all phases at once unless using AUTOPILOT.

## P0 — Foundation
```text
Read AGENTS.md, SPEC, ROADMAP, STATUS and the relevant ARCHITECTURE sections. Execute P0 only: inspect the existing repo and local Python environment; initialize the minimal installable src package, pyproject, local environment/dependencies, data models/contracts, gitignore and README draft. Create meaningful import/validation smoke tests, run pytest and Ruff, and update STATUS with real results. Do not build the dashboard or implement all encoders in this phase. Stop at the P0 gate.
```

## P1 — Bitstream and six basic encoders
```text
Execute P1 from ROADMAP. Read ALGORITHMS sections 1–2 and TEST_PLAN A–B. Implement validated manual/seeded/generated bitstreams, NRZ-L, NRZ-I, Manchester, Differential Manchester, 2B1Q and MLT-3, plus shared waveform sampling. Use hand-derived test vectors and exact symbol timing/padding; keep 8B6T explicitly unavailable until P2. Run targeted tests and full regression/lint; update STATUS. Do not work on UI or spectrum yet.
```

## P2 — Standard 8B6T
```text
Execute P2. Read ALGORITHMS 8B6T section, REFERENCES and TEST_PLAN A–B. Retrieve authoritative 100BASE-T4 data mapping and disparity rule; independently check all 256 rows and document provenance. Create packaged CSV and validation tests (known byte vectors, allowed inverse forms, running disparity, padding and resource loading). Integrate into existing registry with no synthetic substitute or claims of full PHY compliance. If source access/verification fails, record BLOCKED and keep other code usable; do not fabricate a table. Run targeted and regression checks, update STATUS and report verification evidence.
```

## P3 — FFT, PSD, DC
```text
Execute P3. Implement NumPy amplitude spectrum, one-sided PSD and DC metrics per ALGORITHMS 3–4. Use independent tests for constant, bin-centered sine, Nyquist, N=1, odd/even lengths, zero input, DC threshold and Parseval. Preserve DC (no implicit detrending), correct units and endpoint scaling. Run targeted/full tests and lint; update STATUS. Do not modify proven encoder logic unless a documented bug requires it.
```

## P4 — Baseline and clock
```text
Execute P4. Implement the causal RC baseline recurrence and open-loop receiver clock model from ALGORITHMS 5–6. Verify analytic step response, offset direction, ideal zero error, slips, invalid samples, tie rules and actual baseline source. Keep voltage-level decision mismatch distinct from BER. Test numerical extremes and input immutability. Run targeted/full tests and lint; update STATUS. No fake waveform distortion or PLL claims.
```

## P5 — Interactive dashboard
```text
Execute P5. Read SPEC, ARCHITECTURE UI, ALGORITHMS units and TEST_PLAN E. Implement Matplotlib figure factories and a Streamlit dashboard using the tested core APIs. Include bit source/code/rate/amplitude/SPB controls, waveform, FFT/PSD/DC, baseline tau, clock ppm/phase/source, legends and explanations; disclose padding and finite-record scope. Bound plotting and close figures. Add AppTest and headless plot checks; manually smoke-test desktop/narrow browser if available. Keep any blocked feature clearly labeled. Run full tests/lint, update STATUS; no optional scope creep.
```

## P6 — Optional comparison/export
```text
Execute P6 only if mandatory P0–P5 gates pass. Add comparison under shared padding/time/rate/amplitude/sampling, and CSV/PNG export if feasible. Show measured power rather than claiming equal energy across code schemes. Add tests and regression checks. If not justified by scope/time, mark P6 DEFERRED with rationale and proceed to P7. Do not destabilize the MVP.
```

## P7 — Release audit and handoff
```text
Execute P7. Audit FR-01–16 against actual implementation and independent tests; verify 8B6T provenance, spectral units, clock semantics, sample cap, and UI data flow. Fix concrete issues with regression tests. Verify clean-environment installation, package data, pytest/Ruff, AppTest and manual smoke if available. Finalize README (Vietnamese; Windows/POSIX setup, run, test, usage, conventions, source links, limitations), demo procedure, dependency lock and FR traceability in STATUS or linked report. Report actual command results and unverified checks; do not claim release PASS while any mandatory FR is missing/blocked.
```

## AUTOPILOT — explicitly opt into all phases
```text
Enable AUTOPILOT for this session. Follow AGENTS.md, ROADMAP and STATUS; start at first incomplete mandatory phase, execute each phase with its tests and gate, update STATUS after each, and continue without asking for routine approval. If a phase is blocked by external data/tooling, record it and continue independent work only; never mark it PASS. Skip optional P6 unless all mandatory implementation gates pass and it is low-risk. Stop when P7 is complete or no safe independent work remains. Report actual results and blockers, not future promises. Do not fabricate execution or delete user files.
```

## RESUME — new context/model/session
```text
Resume this project. Read AGENTS.md and docs/STATUS.md first, then ROADMAP, relevant SPEC/ALGORITHMS/TEST_PLAN sections and changed files/diff. Confirm checkpoint against actual code/tests; do not blindly trust old status. Continue the first incomplete mandatory phase (or independent phase if an earlier one is externally blocked). Avoid redoing passed work or rewriting architecture. Run relevant regressions, update STATUS, stop at the next gate.
```

## REVIEW — independent QA agent, optional
```text
Act as an independent digital communications and Python QA reviewer. Do not assume previous agent claims are correct. Read specifications and inspect code/tests. Focus on 8B6T provenance and byte mapping, grouped symbol timings, Manchester/MLT-3 state, FFT/PSD units and one-sided scaling, DC preservation, baseline recurrence, receiver clock sampling and mismatch versus BER, validation, UI stale state and resource bounds. Run tests and add independent adversarial tests where appropriate. Report findings by severity with file/function, reproduction, expected vs observed, and minimal fix. Do not edit application code unless asked; distinguish confirmed bugs from unverified concerns. Do not claim unrun tests passed.
```
