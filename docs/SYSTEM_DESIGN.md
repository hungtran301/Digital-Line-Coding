# PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG (`SYSTEM_DESIGN.md`)

Tài liệu này đặc tả kiến trúc, yêu cầu chức năng/phi chức năng, hợp đồng dữ liệu, kiểm soát tài nguyên, luồng xử lý và kiến trúc kiểm thử của ứng dụng **Digital Line Coding & Signal Visualizer** (`line-coding-visualizer v0.1.0`), phản ánh chính xác mã nguồn hiện có.

---

## 1. Đặt vấn đề và mục tiêu dự án

### 1.1. Đặt vấn đề
Trong giảng dạy và học tập các môn *Truyền số liệu* và *Xử lý tín hiệu số (DSP)*, sinh viên thường gặp khó khăn khi liên kết giữa quy tắc mã hóa đường truyền (trạng thái, cực tính, running disparity), phổ tần số thực tế (phổ biên độ FFT so với mật độ phổ công suất PSD) và các hiện tượng suy giảm vật lý (trôi đường nền do tụ ghép AC, trượt xung nhịp thu vòng hở). Các ví dụ tĩnh trên giáo trình khó cho phép thử nghiệm tương tác trên chuỗi bit tùy ý hoặc kiểm chứng định lượng theo định lý Parseval.

### 1.2. Mục tiêu dự án
1. Xây dựng công cụ mô phỏng khoa học thuần NumPy cho **7 kỹ thuật mã hóa đường truyền**: `NRZ-L`, `NRZ-I`, `Manchester` (IEEE 802.3), `Differential Manchester`, `2B1Q`, `8B6T` (bảng mã chuẩn 256 mục IEEE 802.3 Annex 23A) và `MLT-3`.
2. Phân tích định lượng miền thời gian, phổ biên độ một phía FFT ($\text{V}$), Periodogram PSD bảo toàn DC ($\text{V}^2/\text{Hz}$) thỏa định lý Parseval, và phát hiện thành phần một chiều (DC).
3. Mô phỏng tường minh hai suy giảm kênh truyền giáo dục: trôi đường nền RC bậc nhất nhân quả và lệch xung nhịp vòng hở sử dụng số học hữu tỷ chính xác.
4. Cung cấp bảng điều khiển tương tác tiếng Việt bằng Streamlit hỗ trợ so sánh đa mã công bằng và xuất dữ liệu CSV/PNG trực tiếp trên bộ nhớ.

---

## 2. Yêu cầu chức năng (`FR-01` – `FR-18`) và phi chức năng

### 2.1. Yêu cầu chức năng

| Mã FR | Nhóm | Mô tả yêu cầu | Thành phần đáp ứng |
|---|---|---|---|
| `FR-01` | Đầu vào | Nhập chuỗi bit thủ công ASCII `0`/`1` (bỏ qua khoảng trắng ASCII); từ chối chuỗi rỗng, ký tự lạ, chữ số full-width, vượt `4096` bit. | `bitstream.parse_bits` |
| `FR-02` | Đầu vào | Bộ sinh chuỗi bit xác định (`random`, `all_zeros`, `all_ones`, `alternating`, `long_runs`), độ dài `1..4096`, `seed` cục bộ `0..2³²−1`. | `bitstream.generate_bits` |
| `FR-03` | Mã hóa | `NRZ-L` (`0 → −A`, `1 → +A`). | `encoders._encode_nrz_l` |
| `FR-04` | Mã hóa | `NRZ-I` (khởi tạo `−A`, đảo mức trên `1`, giữ trên `0`). | `encoders._encode_nrz_i` |
| `FR-05` | Mã hóa | `Manchester` (IEEE 802.3: `0 → (+A, −A)`, `1 → (−A, +A)`). | `encoders._encode_manchester` |
| `FR-06` | Mã hóa | `Differential Manchester` (khởi tạo nửa sau `−A`, đảo đầu bit khi `0`, luôn đảo giữa bit). | `encoders._encode_diff_manchester` |
| `FR-07` | Mã hóa | `2B1Q` (mã Gray MSB trước `00→−3A, 01→−A, 11→+A, 10→+3A`, đệm phải `0` khi lẻ bit). | `encoders._encode_2b1q` |
| `FR-08` | Mã hóa | `8B6T` (bảng mã chuẩn 256 mục IEEE 802.3 Annex 23A, running disparity `D ∈ {0, 1}`, đệm phải bội `8`). | `encoders._encode_8b6t`, `codebook_8b6t.csv` |
| `FR-09` | Mã hóa | `MLT-3` (chu trình `[0, +A, 0, −A]` từ chỉ số `0`, tiến khi `1`, giữ khi `0`). | `encoders._encode_mlt_3` |
| `FR-10` | Thời gian | Dạng sóng bậc thang (`s`/`ms`, điện áp `V`), ranh giới `Tb`/`Ts`, vùng đệm gạch chéo, giới hạn `600,000` mẫu. | `waveform.encode`, `plots.plot_waveform` |
| `FR-11` | Phổ | Phổ biên độ FFT một phía (`V`), không cửa sổ, không zero-padding ngầm, xử lý đúng DC và Nyquist. | `spectrum.amplitude_spectrum` |
| `FR-12` | Phổ | Periodogram PSD một phía thuần NumPy (`V²/Hz`), không khử trung bình mặc định, `boxcar`/`hann`, thỏa Parseval. | `spectrum.periodogram` |
| `FR-13` | DC | Điện áp trung bình có dấu (`V`), công suất DC (`V²`), tổng công suất (`V²`), tỷ phần DC, cờ `dc_fraction > threshold`. | `spectrum.dc_metrics` |
| `FR-14` | Kênh | Trôi đường nền RC bậc nhất nhân quả (`τ/Tb ∈ [0.25, 128]`), chồng `x(t)`, `b(t)`, `y(t)`. | `channel.simulate_baseline` |
| `FR-15` | Kênh | Lệch xung nhịp vòng hở (`ppm ∈ [-50000, +50000]`, `φ ∈ [-0.49, 0.49]`), nguồn lý tưởng hoặc sau RC, đếm `slips` và `mismatch` (không gắn nhãn BER). | `channel.simulate_clock` |
| `FR-16` | UI | Bảng điều khiển Streamlit tiếng Việt, biểu mẫu `Áp dụng / Mô phỏng`, xóa kết quả cũ khi lỗi, không ngoại lệ. | `ui.run_app`, `app.py` |
| `FR-17` | So sánh | So sánh nhiều mã trên chuỗi đệm chung bội `8` bit, cùng `Rb`, `A`, `Fs`, thời lượng; bảng công suất và chồng PSD. | `ui.compare_schemes`, `plots.plot_psd_comparison` |
| `FR-18` | Xuất | Xuất CSV kèm siêu dữ liệu/đơn vị (tạo theo yêu cầu — lazy) và PNG `150 DPI` từ `BytesIO`, không ghi tệp tạm lên đĩa máy chủ. | `ui.signal_to_csv_bytes`, `plots.figure_to_png_bytes` |

### 2.2. Yêu cầu phi chức năng
- **Độc lập nền tảng & ngoại tuyến:** Chạy cục bộ trên Windows/Linux/macOS bằng Python 3.12 trong `.venv`, không yêu cầu Internet lúc chạy.
- **Tách biệt tầng kiến trúc:** Các module lõi (`models`, `bitstream`, `encoders`, `waveform`, `spectrum`, `channel`) không import Streamlit hay Matplotlib pyplot; `plots.py` không gọi `plt.show()` và không tính lại công thức DSP.
- **Bất biến dữ liệu:** Mọi dataclass kết quả đều `frozen=True, slots=True` và đặt `flags.writeable = False` trên mọi mảng NumPy đầu ra.
- **Quản lý bộ nhớ & đồ thị:** Kiểm tra giới hạn `600,000` mẫu trước khi cấp phát; đóng mọi Matplotlib `Figure` bằng `plt.close(fig)` trong khối `finally`; mặc định vẽ tối đa `64` bit đầu tiên (tối đa `128` bit trên khung thời gian, nhãn bit khi `≤ 32` bit).
- **Trợ năng trực quan:** Phân biệt đường cong bằng kiểu nét (`-`, `--`, `-.`, `:`), hình dạng điểm đánh dấu (`^`, `o`, `X`, `D`, `s`), mẫu gạch chéo (`hatch="//"`) và nhãn văn bản thay vì chỉ dựa vào màu sắc.

---

## 3. Kiến trúc tổng thể và trách nhiệm các module

```mermaid
flowchart TD
    APP["app.py (Streamlit Entry Point)"] --> UI["src/linecoding/ui.py (Dashboard & Orchestration)"]
    UI --> MOD["src/linecoding/models.py (Dataclasses, Enums, Validators)"]
    UI --> BIT["src/linecoding/bitstream.py (Parser, Seeded Generator, Padding)"]
    UI --> WAV["src/linecoding/waveform.py (encode, build_waveform)"]
    UI --> SPEC["src/linecoding/spectrum.py (FFT, PSD, DC Metrics)"]
    UI --> CHN["src/linecoding/channel.py (RC Baseline, Open-Loop Clock)"]
    UI --> PLT["src/linecoding/plots.py (Pure Matplotlib Figure Factories)"]

    WAV --> ENC["src/linecoding/encoders.py (7 Encoders & Registry)"]
    WAV --> BIT
    WAV --> MOD
    ENC --> BIT
    ENC --> MOD
    ENC --> DATA["src/linecoding/data/codebook_8b6t.csv (IEEE 802.3 Annex 23A)"]
    BIT --> MOD
    SPEC --> MOD
    CHN --> MOD
    PLT --> MOD
```

| Module | Trách nhiệm chính | Phụ thuộc ngoài |
|---|---|---|
| `models.py` | Hằng số đặc tả, Enum, hàm xác thực, `SchemeSpec`, `SCHEME_SPECS`, 6 dataclass bất biến. | `numpy` |
| `bitstream.py` | Phân tích chuỗi ASCII `parse_bits`, bộ sinh xác định `generate_bits`, đệm phải `pad_bits_right`. | `numpy` |
| `encoders.py` | Nạp/kiểm chứng bảng mã `8B6T` qua `importlib.resources`, 7 bộ mã hóa mức, `ENCODER_REGISTRY`, `encode_levels`. | `numpy` |
| `waveform.py` | Xây dựng dạng sóng rời rạc `build_waveform` và điểm vào thống nhất `encode` kèm kiểm tra ngân sách mẫu trước cấp phát. | `numpy` |
| `spectrum.py` | `amplitude_spectrum` (FFT một phía), `periodogram` (PSD `boxcar`/`hann`), `dc_metrics`. | `numpy` |
| `channel.py` | `simulate_baseline` (quét khối $O(N)$ cho RC bậc nhất), `simulate_clock` (số học hữu tỷ `Fraction`). | `numpy` |
| `plots.py` | 5 hàm dựng `matplotlib.figure.Figure` thuần túy + `figure_to_png_bytes`. | `numpy`, `matplotlib` |
| `ui.py` | `execute_simulation`, `compare_schemes`, `signal_to_csv_bytes`, giao diện 5 tab `run_app`. | `streamlit`, `pandas`, `matplotlib`, `numpy` |

---

## 4. Hợp đồng dữ liệu, Xác thực đầu vào và Giới hạn tài nguyên

### 4.1. Hợp đồng dữ liệu cốt lõi
Mọi kết quả truyền qua biên module đều là `@dataclass(frozen=True, slots=True)` với kiểm tra bất biến trong `__post_init__`:
- `LevelEncodingResult`: giữ `scheme`, `original_bits`, `padded_bits`, `pad_count`, `levels_v`, `group_bits`, `levels_per_group`, `amplitude_v`.
- `EncodedSignal`: mở rộng thêm `samples_v`, `time_s`, `bit_rate`, `samples_per_bit`, `sample_rate_hz`, `samples_per_symbol`, `symbol_duration_s` và các thuộc tính dẫn xuất (`n_samples`, `n_levels`, `bit_duration_s`, `original_duration_s`, `duration_s`, `symbol_rate_baud`, `transitions_count`, `transitions_per_bit`).
- `DCMetrics`: `mean_v`, `dc_power_v2`, `total_power_v2`, `dc_fraction`, `threshold`, `has_dc`.
- `BaselineResult`: `baseline_v`, `received_v`, `tau_over_tb`, `tau_s`, `alpha` (hỗ trợ unpacking 2 phần tử).
- `ClockDesyncResult`: các mảng độ dài $M$ (`nominal_times_s`, `sample_times_s`, `valid_mask`, `sample_indices`, `sampled_values_v`, `decided_levels_v`, `expected_levels_v`, `mismatch_mask`, `slip_mask`) và các chỉ số đếm (`valid_count`, `invalid_count`, `mismatch_count`, `mismatch_rate`, `slip_count`, `ppm`, `phase_offset`, `nominal_period_s`, `receiver_period_s`).
- `SimulationConfig` & `SimulationBundle`: đóng gói toàn bộ cấu hình đầu vào và kết quả chạy một phiên mô phỏng.

### 4.2. Giới hạn tài nguyên và quy tắc xác thực
- **Độ dài bit:** `1 .. 4096` (`MIN_BITS..MAX_BITS`); vì `4096` chia hết cho `8`, chuỗi sau đệm bội 2 hoặc bội 8 không bao giờ vượt `4096`.
- **Tốc độ bit `Rb`:** `10 .. 100,000 bit/s` (mặc định `1000`).
- **Biên độ `A`:** `0.1 .. 5.0 V` (mặc định `1.0`).
- **Số mẫu trên bit `SPB`:** `{24, 60, 120}` trên UI (lõi chấp nhận mọi bội dương của `6`).
- **Ngân sách mẫu tối đa:** `MAX_GENERATED_SAMPLES = 600,000` (tải cực đại trên UI là $4096 \times 120 = 491,520$ mẫu). Kiểm tra trước khi cấp phát mảng.
- **Tham số kênh & phổ:** `dc_threshold ∈ [0, 1]`, `tau_over_tb ∈ [0.25, 128]`, `clock_ppm ∈ [-50000, +50000]`, `clock_phase ∈ [-0.49, +0.49]`.
- **An toàn kiểu dữ liệu:** Từ chối `bool`, `complex`/`complexfloating`, `NaN`/`Inf`, mảng không phải 1-D, chuỗi hoặc chữ số Unicode full-width (`０１`).

---

## 5. Luồng xử lý hệ thống (Sơ đồ Mermaid)

### 5.1. Luồng mô phỏng chính (Main Simulation Workflow)

```mermaid
flowchart LR
    U["Người dùng / Sidebar Form"] -->|"Nhấn Áp dụng / Mô phỏng"| V{"Xác thực SimulationConfig & Bits"}
    V -->|"Không hợp lệ"| ERR["Xóa active_bundle & prepared_csv; Hiển thị st.error"]
    V -->|"Hợp lệ"| EXEC["execute_simulation(config)"]
    EXEC --> ENC["encode(bits, scheme, Rb, A, SPB)"]
    ENC --> FFT["amplitude_spectrum(signal)"]
    ENC --> PSD["periodogram(signal, window)"]
    ENC --> DC["dc_metrics(signal, threshold)"]
    ENC --> BASE["simulate_baseline(signal, tau_over_tb)"]
    BASE --> CLK["simulate_clock(signal, ppm, phase, received)"]
    ENC --> CLK
    FFT & PSD & DC & BASE & CLK --> BND["SimulationBundle -> st.session_state"]
    BND --> TABS["Hiển thị Metrics & 5 Tabs Dashboard"]
```

### 5.2. Luồng mã hóa đường truyền (Line Coding Workflow)

```mermaid
flowchart TD
    IN["bits (uint8, 1..4096), scheme, Rb, A, SPB, pad_to_bits"] --> VAL["Kiểm tra scheme, Rb, A, SPB, pad_to_bits % group_bits == 0"]
    VAL --> PAD["pad_bits_right(bits, target_multiple) -> padded_bits, pad_count"]
    PAD --> BUD["validate_sample_budget(len(padded_bits), SPB) <= 600000"]
    BUD --> REG["Tra cứu ENCODER_REGISTRY[scheme]"]
    REG -->|"NRZ-L / NRZ-I / MLT-3"| L1["levels_v (1 mức/bit, sps = SPB)"]
    REG -->|"Manchester / Diff Manchester"| L2["levels_v (2 chip/bit, sps = SPB/2)"]
    REG -->|"2B1Q"| L3["levels_v (1 symbol/2 bit, sps = 2*SPB)"]
    REG -->|"8B6T"| L4["load_8b6t_codebook() + Running Disparity D in {0,1} (6 trit/8 bit, sps = 4*SPB/3)"]
    L1 & L2 & L3 & L4 --> REP["samples_v = np.repeat(levels_v, sps); time_s = arange(N) / Fs"]
    REP --> OUT["EncodedSignal (read-only)"]
```

### 5.3. Luồng xử lý FFT và PSD (FFT & PSD Processing)

```mermaid
flowchart LR
    SIG["EncodedSignal / samples (real 1-D, finite), Fs"] --> EXT["_extract_samples_and_fs"]
    EXT --> F1["amplitude_spectrum: rfft(x), c[k]"]
    F1 --> A1["amp_v = c * |X| / N (V)"]
    EXT --> WIN["_build_window('boxcar' | 'hann' | custom real)"]
    WIN --> F2["periodogram: rfft(x * w), U_w = sum(w^2)"]
    F2 --> P1["psd = c * |Xw|^2 / (Fs * U_w) (V^2/Hz, bảo toàn DC)"]
    EXT --> DC1["dc_metrics (không cửa sổ): mean_v, P_dc, P_tot, dc_fraction > threshold"]
```

### 5.4. Luồng mô phỏng trôi đường nền (Baseline Wandering Simulation)

```mermaid
flowchart LR
    X["EncodedSignal x[0..N-1], Rb, Fs, tau_over_tb"] --> PARAM["Tb = 1/Rb; tau = (tau/Tb)*Tb; alpha = exp(-1/(Fs*tau)); beta = -expm1(-1/(Fs*tau))"]
    PARAM --> EN{"enabled?"}
    EN -->|"False"| DIS["b = zeros(N); y = copy(x)"]
    EN -->|"True"| SCAN{"N <= 256?"}
    SCAN -->|"Có"| SEQ["Truy hồi trực tiếp b[n] = alpha*b[n-1] + beta*x[n]"]
    SCAN -->|"Không"| BLK["Quét song song theo khối 256 mẫu + lan truyền carry giữa các khối O(N)"]
    SEQ & BLK --> SUB["y[n] = x[n] - b[n]"]
    SUB & DIS --> RES["BaselineResult (read-only)"]
```

### 5.5. Luồng mô phỏng lệch xung nhịp (Clock Desynchronization Simulation)

```mermaid
flowchart TD
    IN["EncodedSignal, ppm, phase, received (None | baseline.received_v)"] --> CHK["Kiểm tra 1 + ppm*1e-6 > 0, phase hữu hạn, received thực 1-D"]
    CHK --> RAT["_exact_clock_sample_positions (fractions.Fraction): u_j = (p_a*j + p_b) / q"]
    RAT --> MASK["valid_mask: 0 <= p_a*j + p_b < N*q; sample_indices = (p_a*j + p_b) // q"]
    MASK --> SAMP["Lấy sampled_values_v[valid] = waveform_v[valid_idx] (ngoài miền = NaN)"]
    SAMP --> QUANT["Lượng tử hóa searchsorted(midpoints, side='left') (hòa điểm chọn mức thấp hơn)"]
    QUANT --> MIS["mismatch_mask: !isclose(decided, expected)"]
    MASK --> SLIP["slip_mask: (valid_idx // sps) != j"]
    MIS & SLIP --> OUT["ClockDesyncResult (valid/invalid, slips, mismatch_rate hoặc None)"]
```

### 5.6. Vòng đời xuất CSV theo yêu cầu (Lazy CSV Export Lifecycle)

```mermaid
stateDiagram-v2
    [*] --> Empty: Khởi động phiên (prepared_csv_bytes = None)
    Empty --> Prepared: Người dùng nhấn "Chuẩn bị tệp CSV" -> gọi signal_to_csv_bytes()
    Prepared --> Prepared: Rerun Streamlit với cùng SimulationConfig (tái sử dụng buffer, 0 lần gọi lại)
    Prepared --> Empty: Thay đổi SimulationConfig và nhấn "Áp dụng / Mô phỏng"
    Prepared --> Empty: Gửi cấu hình không hợp lệ (xóa cả active_bundle và prepared_csv_bytes)
```

---

## 6. Cấu trúc Dashboard, Xử lý lỗi và Kiến trúc kiểm thử

### 6.1. Cấu trúc giao diện Streamlit (`src/linecoding/ui.py`)
- **Thanh bên (Sidebar):** Biểu mẫu `st.form("simulation_form")` gồm 3 phân mục (*Nguồn dữ liệu nhị phân*, *Mã đường truyền & lấy mẫu*, *Phổ, đường nền RC & xung nhịp*) kết thúc bằng nút `"Áp dụng / Mô phỏng"` để tránh tính lại trên từng phím gõ; bên dưới là nhóm tùy chọn hiển thị đồ thị (`plot_start_bit`, `plot_max_bits`, đơn vị `ms`/`s`, ranh giới `Tb`/`Ts`, nhãn bit, tần số chuẩn hóa `f/Rb`, thang `dB`).
- **Khu vực chính:** Thông báo đệm bit (nếu `pad_count > 0`), lưới tóm tắt 5 chỉ số (`3 + 2` cột), và 5 tab một hàng:
  1. `1. Dạng sóng`
  2. `2. Phổ FFT & PSD`
  3. `3. Trôi đường nền RC`
  4. `4. Lệch xung nhịp`
  5. `5. So sánh & Xuất dữ liệu`
- **Xử lý lỗi:** Khi có ngoại lệ `(ValueError, TypeError, NotImplementedError)`, ứng dụng xóa ngay `active_bundle`, `prepared_csv_config`, `prepared_csv_bytes` và hiển thị `st.error(...)` tiếng Việt, ngăn chặn hoàn toàn trạng thái kết quả cũ (stale results).

### 6.2. Kiến trúc kiểm thử (`tests/`)
Bộ kiểm thử tự động gồm **207 ca kiểm thử `pytest`** phân bố trên 10 tệp:
- `test_models.py`, `test_bitstream.py`, `test_encoders.py`, `test_codebook.py`, `test_waveform.py`: kiểm thử hợp đồng dữ liệu, vector biết trước tính tay, bất biến trạng thái, xác thực toàn bộ 256 mục `8B6T` và SHA-256.
- `test_spectrum.py`: kiểm thử tín hiệu hằng, sóng sin trùng bin, Nyquist chẵn/lẻ, định lý Parseval và đối chiếu độc lập với `scipy.signal.periodogram(..., detrend=False, scaling='density')`.
- `test_channel.py`: kiểm thử nghiệm giải tích RC $A\alpha^{n+1}$, hướng dịch dấu `ppm`/`phase`, hòa điểm lượng tử hóa, `slips` vs `mismatch`.
- `test_plots.py`, `test_app.py`: kiểm thử dựng figure headless (`Agg`, không rò rỉ figure), kiểm thử giao diện `streamlit.testing.v1.AppTest` (12 ca bao phủ cả 7 mã, phục hồi sau lỗi và vòng đời lazy CSV).
- `test_audit_independent.py`: 88 ca kiểm thử biên và hồi quy độc lập (tải tối đa `491,520` mẫu, số học hữu tỷ biên nguyên `Fraction`, từ chối số phức, vượt mốc `uint8`).
