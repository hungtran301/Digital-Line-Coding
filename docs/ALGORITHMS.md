# Mathematical and API contract

## 1. Representation
Bit order MSB-first inside groups. `EncodedSignal` holds scheme, original_bits, padded_bits, pad_count, levels_v (one per chip/symbol), samples_v, time_s, bit_rate, samples_per_bit, sample_rate_hz, samples_per_symbol, symbol_duration_s, amplitude_v. Arrays 1-D; bits uint8; levels/samples/time float64. Treat outputs as read-only. All encoders start from specified initial state on each independent call. No leading/trailing fake samples. Use an enum or validated names from a single registry.

Let Tb=1/Rb, Fs=Rb*SPB. A positive. Each level is constant during its interval. `samples_v = np.repeat(levels_v, samples_per_symbol)`, `time_s = np.arange(N)/Fs`, observation duration N/Fs (not time_s[-1]). Each bit has SPB samples. Manchester chips are half-bits, 2B1Q symbols span two bits, and 8B6T symbols span 4/3 bits. Boundary times computed from integer indices; plot right edge at N/Fs (step stairs or append endpoint only to plotted arrays, never to analysis).

| Scheme | Levels per group | Group bits | samples_per_symbol |
|---|---:|---:|---:|
| NRZ-L, NRZ-I, MLT-3 | 1 | 1 | SPB |
| Manchester, Differential Manchester | 2 | 1 | SPB/2 |
| 2B1Q | 1 | 2 | 2*SPB |
| 8B6T | 6 | 8 | 4*SPB/3 |

## 2. Line codes
- NRZ-L: 0 -> -A; 1 -> +A. Convention explicitly stated (other textbooks may invert).
- NRZ-I: initial -A; at each bit start toggle on 1, hold on 0; emit current level.
- Manchester (IEEE-style polarity): 0 -> (+A,-A), 1 -> (-A,+A). Mid-bit transition always.
- Differential Manchester: initial previous end level -A; on 0 invert at bit start, on 1 hold; emit first half, invert at midpoint and emit second half; carry end level.
- 2B1Q (chosen Gray mapping): 00 -> -3A, 01 -> -A, 11 -> +A, 10 -> +3A. Right-pad odd length.
- MLT-3: state index 0 at start, cycle [0,+A,0,-A]; increment modulo 4 on 1 before emit, hold on 0. Two zero states are distinct.
- 8B6T: source verified 100BASE-T4 data table (see REFERENCES). Map each byte to six ternary digits, multiply by A. Canonical entries have sum 0 or +1; verify this against source, do not guess. Start running disparity D=0. For zero-sum group emit canonical; for +1 group emit canonical when D=0, its negation when D=1; add emitted sum to D. Thus block-boundary D in {0,1}. Confirm ordering and polarity rule with reference; if canonical source uses a different convention, normalize only when justified and document. Table should be local versioned data in package with provenance; test all 256 keys, six digits, unique canonical tuples and no cross-byte collisions in allowed polarity forms. No 4B3T concatenation or base-3 conversion as substitute. If standard table cannot be obtained, label FR-08 BLOCKED, do not present placeholder as 8B6T. Full PHY not in scope.

## 3. FFT and PSD
Given x, N>=1, Fs>0, finite samples. Default rectangular window (w=1); optional Hann for PSD only, if implemented and sum(w²)>0. `f = np.fft.rfftfreq(N, 1/Fs)`; `X = np.fft.rfft(x)`; one-sided factors c[k]=2 for positive frequencies except Nyquist when N even, c[0]=1, c[-1]=1 only for even N. For N=1 use c=[1]. Amplitude spectrum `amp=c*abs(X)/N` in V. Frequency spacing df=Fs/N. No implicit zero padding or detrending.

PSD periodogram: `Xw=rfft(x*w)`; `P=c*abs(Xw)**2/(Fs*sum(w**2))` in V²/Hz. Rectangular power check: sum(P)*df == mean(x²); for Hann the corresponding window-weighted mean square is sum((x*w)²)/sum(w²). Never multiply DC or Nyquist by 2. Use bin sum, not trapezoid, for Parseval. Frequency-domain DC for rectangular is PSD[0]*df == mean(x)². DC metric always computed from unwindowed samples independent of display window. Show Hz or f/Rb, and linear PSD or dB relative to 1 V²/Hz with a plotting-only positive floor; keep original values unchanged. Distinguish FFT amplitude from power spectral density; finite-record estimate is not theoretical ensemble PSD. Optional occupied bandwidth only with explicit cumulative power definition.

## 4. DC and transitions
mean_v=mean(x), dc_power_v2=mean_v², total_power_v2=mean(x²), dc_fraction=dc_power_v2/total_power_v2 if total>0 else 0. `has_dc = total>0 and dc_fraction > threshold`, default threshold 0.01 (1% power; adjustable 0–1). Distinguish nonzero finite-record DC from inherent DC properties of code. Optional transitions per bit = count of unequal adjacent levels / padded_bit_count; exclude transition from initial state before time 0. All-zero waveform gives zero DC fraction and no DC detected. No divide-by-zero warnings.

## 5. Baseline wandering (educational AC coupling)
RC model, with tau = tau_over_tb*Tb, positive finite, UI default 8, range 0.25–128. `alpha=exp(-1/(Fs*tau))`, `beta=-expm1(-1/(Fs*tau))`; initial baseline b[-1]=0 V. At each sample b[n]=alpha*b[n-1]+beta*x[n]; received y[n]=x[n]-b[n]. Return baseline and received arrays. This is a causal first-order discrete-time model; a sustained +A gives y[n]=A*alpha**(n+1). No artificial ramp added. Show input, baseline and output; explain why constant level droops, and balanced data generally reduces slow offset. Initial transient included and disclosed. If disabled, received=x and baseline=zeros. Avoid quadratic loops; O(N) recurrence acceptable.

## 6. Clock de-sync (open-loop receiver)
One decision per encoder level interval (chip for Manchester). True interval Ts=samples_per_symbol/Fs. Receiver frequency `(1+epsilon)/Ts`, receiver period `Tr=Ts/(1+epsilon)`, epsilon=ppm*1e-6; positive means faster clock. UI epsilon range -50000..50000 ppm (±5% for illustrative stress), phase offset phi in [-0.49,0.49] intervals. Default zero. Planned sample times `t_j=(j+0.5)*Tr+phi*Ts`, j=0..M-1 for M transmitted levels. Valid iff 0<=t_j<N/Fs. Index=floor(t_j*Fs) (guard FP near boundaries, document tie rule), no clipping invalid points into data. Use sampled ideal or baseline-distorted waveform, user-selected. Nearest legal voltage level (fixed alphabet for scheme; exact tie deterministically choose lower level). Compare decision to transmitted levels[j] at intended index. Also count temporal slips where floor(t_j/Ts)!=j among valid samples; report mismatch count, valid count, invalid count, mismatch rate among valid (N/A if none), and slips. Receiver decision mismatch is not BER. This is a fixed-count sampling experiment, not a recovered clock/PLL or full receiver. At epsilon=phi=0 with ideal waveform, all samples valid, no mismatches/slips. Show nominal sample centers, actual centers, invalid count and phase drift; no fake timing failure from altered plotted waveform.
