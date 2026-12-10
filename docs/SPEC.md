# Specification v1.0

## Source and scope
Original topic: Digital Line Coding & Signal Visualizer. Python application (NumPy, Matplotlib) for arbitrary bitstreams, NRZ-L, NRZ-I, Manchester, Differential Manchester, 2B1Q, 8B6T, MLT-3; time-domain waveforms, Fourier-based PSD, baseline wandering on long runs, FFT, DC detection, interactive UI and clock de-sync. The following acceptance rules are implementation decisions to make that scope testable.

## Requirements and acceptance
| ID | Requirement | Acceptance |
|---|---|---|
| FR-01 | Manual binary input | Accept ASCII 0/1 and whitespace; reject other characters and empty input with clear error. |
| FR-02 | Generator | Seeded random, all zeros, all ones, alternating 01, long runs of zeros/ones; length 1–4096; seed reproducible. |
| FR-03 | NRZ-L | ALGORITHMS convention + exact known vectors. |
| FR-04 | NRZ-I | Correct transition on 1 and initial state. |
| FR-05 | Manchester | Mid-bit transition, correct polarity convention. |
| FR-06 | Differential Manchester | Mid-bit transition; boundary transition for 0. |
| FR-07 | 2B1Q | Correct 2-bit mapping, padding metadata, symbol rate. |
| FR-08 | 8B6T | Verified 256-entry 100BASE-T4 data mapping; running disparity; 8-bit padding; provenance and independent vectors. |
| FR-09 | MLT-3 | Cycle 0,+A,0,-A on ones, hold on zeros. |
| FR-10 | Time domain | Accurate seconds/ms and voltage axes; bit and symbol boundaries selectable; padding shown; step waveform. |
| FR-11 | FFT | One-sided amplitude spectrum in V; correct frequency bins and DC/Nyquist treatment. |
| FR-12 | PSD | NumPy one-sided periodogram in V²/Hz; no default mean removal; power consistency tested. |
| FR-13 | DC | Signed mean, DC power, fraction of total power and configurable detection threshold. |
| FR-14 | Baseline | RC high-pass model: original, estimated baseline, received signal; adjustable tau/Tb; long-run droop demonstrable. |
| FR-15 | Clock de-sync | Receiver frequency error and initial phase controls; nominal vs shifted sample markers; mismatch/invalid counts; disclose open-loop model. |
| FR-16 | Dashboard | Interactive inputs, individual and simulation views; no exceptions for valid inputs, clear errors otherwise. |
| FR-17 | Compare (optional) | Same input, Rb, A, Fs and observation duration; compare DC, PSD and transition density; fair padding strategy. |
| FR-18 | Export (optional) | CSV with units/metadata, PNG of plots; no server-side permanent writes. |

FR-01–16 are required; FR-17–18 only after core PASS. No hardware, real-time network stack, physical Ethernet lane distribution, framing/control codewords, equalization, PLL, authentication, deployment infrastructure, or full BER decoder required. Clock metric is chip/symbol decision mismatch, NOT bit error rate. Do not claim a PHY-compliant implementation.

## Input contract
- Rb default 1000 bit/s; 10–100000 bit/s. Amplitude A default 1 V; 0.1–5 V; 2B1Q uses ±A, ±3A. Same A means same nominal unit, not equal average power. Show measured power.
- Samples per bit (SPB) default 60; choices 24, 60, 120; always divisible by 6. Fs = Rb × SPB. Max 600000 generated samples per encoder; reject over-limit requests before allocation. Max 4096 original bits. Require finite values, positive rates and A, nonnegative integer seed up to 2^32−1, valid enum values.
- Right-pad with zeros to multiple of 2/8 for 2B1Q/8B6T; store original bits and padded bits, count, durations; never silently drop input. Other codes no pad. Include padding in spectra and metrics in individual mode; disclose in UI.
- Comparison uses explicit common right-padding to multiple of 8 for all selected encoders; report extra bits; shared Fs and duration. Never rescale symbol timings to fit plot.
- Long-run generator: repeat pattern of L zeros then L ones, truncate to requested length; L positive, <= length. Default example `10110010`. Default random seed 42.

## User journey
1. Select/enter bits, rate, amplitude and SPB; view original/padded length.
2. Choose encoding; view bit/symbol timeline and waveform.
3. Inspect FFT amplitude, PSD and DC metrics.
4. Simulate baseline and clock (independently or clock sampling on baseline-distorted signal with explicit source selector).
5. Optional compare and export. Any control change updates results deterministically; invalid controls never show stale results as new.

## Nonfunctional
Local Windows/Linux/macOS, no internet required at runtime after dependencies installed. Matplotlib figures close after render. Plot at most first 64 bits by default; selectable bounded time window; full signal for analysis. Avoid plotting all sample markers or text labels for thousands of bits. Target responsive default < 2 s core computation on typical laptop, but record machine and actual benchmark rather than guarantee. Accessible labels, readable axes, legends and units, no meaning conveyed by color alone. Provide install/run/test commands and limitations in README.
