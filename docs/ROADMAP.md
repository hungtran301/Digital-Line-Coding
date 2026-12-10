# Roadmap and phase gates

Work in order except that independent P3/P4 work may proceed if P2 is blocked on external codebook data; final gate remains blocked. Each phase ends with STATUS updated and actual commands reported. Estimate is relative effort, not a deadline: P2/P3/P4 have highest scientific risk.

| Phase | Scope | Deliverables and exit criteria |
|---|---|---|
| P0 Foundation | inspect repo, environment, contracts, tooling | minimal installable package, pyproject, README draft, gitignore, models; smoke imports, lint/tests working; no fake UI |
| P1 Basic encoding | FR-01–07,09,10 core | bitstream + six encoders + waveform; exact vectors, timing, edge cases pass; 8B6T explicitly unavailable until P2 |
| P2 8B6T | FR-08,10 | authoritative local codebook, provenance, all 256 mapping check, disparity and padding tests; no synthetic substitute |
| P3 Spectrum | FR-11–13 | FFT, PSD and DC functions; constant, sine, odd/even, Nyquist, zero and Parseval pass |
| P4 Channel | FR-14–15 | RC baseline and clock open-loop, tests for closed form, offset signs, slips and valid mask |
| P5 Dashboard | FR-10,16 and integration | plots, Streamlit input/controls, tabs, explanation; AppTest, headless plots, browser smoke if available; core scientific tests stay green |
| P6 Optional polish | FR-17–18 | compare/export only if mandatory gates pass; no overengineering; if skipped, mark deferred with reason |
| P7 Release | all mandatory FR | clean environment install, full regression and lint, UI smoke, traceability, README/reference/demo; honest status and remaining issues |

## Execution discipline
For each phase: inspect -> identify relevant FR and tests -> minimal plan -> test -> implement -> run targeted and full regressions -> inspect diff -> update status. Don't re-read entire repository when continuing: start with STATUS and only relevant files. If failed, identify root cause, make small fixes and rerun. After repeated identical failure or unavailable external resource, record blocker and do not loop blindly. Do not mark missing tests as passed. Do not modify successful modules without a specific bug or interface change.

## Demonstration script for P7
1. Default `10110010`, 1000 bit/s, A=1, SPB=60, show all seven encoders and explain symbol timing; try 9-bit input to expose padding.
2. All ones length 64: NRZ-L DC fraction 100%; Manchester approximately zero; compare PSD and baseline droop (tau/Tb=8).
3. All zeros vs alternating/long runs; explain transition density and finite-record results; MLT-3 starts zero and changes on ones only.
4. Alternating bitstream length 128 with NRZ-L, ideal channel, clock 0 ppm then +30000 ppm and phase 0: show accumulated drift and mismatch/slips. Use measured values, not fabricated counts. Compare constant input which can slip without voltage mismatch.
5. 8B6T repeating verified positive-disparity byte: show polarity alternation and explain distinction from complete PHY. Show source provenance.
6. Optional comparison/export; show test report and limitations.
