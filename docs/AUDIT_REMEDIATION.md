# BÁO CÁO KHẮC PHỤC KIỂM TOÁN & CỦNG CỐ PHÁT HÀNH (PHASE P8.1)

- **Dự án:** Digital Line Coding & Signal Visualizer (`line-coding-visualizer v0.1.0`)
- **Ngày hoàn tất:** `2026-12-10`
- **Tài liệu nguồn kiểm toán:** [FINAL_AUDIT.md](FINAL_AUDIT.md) (giữ nguyên làm hồ sơ kiểm toán gốc Phase P8)
- **Trạng thái Phase P8.1:** **PASS (8/8 vấn đề `AUD-01`..`AUD-08` đã RESOLVED, `207 passed, 0 xfailed, 0 warnings`)**

---

## 1. Bảng tổng hợp xử lý `AUD-01` .. `AUD-08`

| Mã | Mức độ gốc | Tóm tắt nguyên nhân gốc | Tệp thay đổi | Bằng chứng kiểm thử | Trạng thái |
|---|---|---|---|---|---|
| **AUD-01** | High | `ui.py` gọi `signal_to_csv_bytes` vô điều kiện trên mọi rerun Streamlit (`~2.9 s`, `32.86 MB` ở `491,520` mẫu). | `src/linecoding/ui.py` | `tests/test_app.py::test_app_lazy_csv_export_lifecycle_invalidation_and_recovery` + Browser check | **RESOLVED** |
| **AUD-02** | Medium | `_snap_near_integers` dùng dung sai tuyệt đối cố định `1e-12` gây lệch `-1` mẫu ở `j` lớn (`71/195` biên) và lệch `slip_mask` vs `sample_indices`. | `src/linecoding/channel.py` | `tests/test_audit_independent.py::test_simulate_clock_exact_rational_boundaries_high_j_and_slip_consistency` | **RESOLVED** |
| **AUD-03** | Medium | `simulate_clock(..., received=...)` và `periodogram(..., window=...)` thiếu kiểm tra `np.complexfloating`, âm thầm cắt phần ảo kèm `ComplexWarning`. | `src/linecoding/channel.py`, `src/linecoding/spectrum.py` | `tests/test_audit_independent.py::test_simulate_clock_rejects_complex_received_arrays_and_lists`, `test_periodogram_rejects_complex_custom_window_arrays_and_lists` | **RESOLVED** |
| **AUD-04** | Low | `np.arange(n, dtype=np.uint8) & 1` tràn ngầm modulo 256 khi `n > 256`. | `src/linecoding/bitstream.py` | `tests/test_audit_independent.py::test_alternating_generator_exact_beyond_uint8_boundary` | **RESOLVED** |
| **AUD-05** | Low | `plot_psd_comparison` không kiểm tra `x_limit > 0.0`, phát `UserWarning` trục `xlim` suy biến trên PSD 1 bin. | `src/linecoding/plots.py` | `tests/test_audit_independent.py::test_aud05_plot_psd_comparison_single_bin_has_no_xlim_warning` | **RESOLVED** |
| **AUD-06** | Low | `encode()` gọi `pad_bits_right` trước khi kiểm tra `pad_to_bits % group_bits == 0` và gọi trùng 2 lần. | `src/linecoding/waveform.py` | `tests/test_audit_independent.py::test_aud06_encode_validates_pad_to_bits_before_padding_or_budget` | **RESOLVED** |
| **AUD-07** | Low | `requirements-lock.txt` có ký tự UTF-8 BOM (`\ufeff`) ở đầu dòng 1. | `requirements-lock.txt` | `tests/test_audit_independent.py::test_aud07_requirements_lock_has_no_utf8_bom` | **RESOLVED** |
| **AUD-08** | Low | Nhãn 5 tab tràn ngang ở `1280×800`, 4 metric Tab 4 bị cắt `...`, mũi tên xanh `↑` cho delta mô tả, đồ thị `x(t)` ở Tab 3/4 dùng `ax.plot` dừng ở `(s1-1)/Fs`. | `src/linecoding/ui.py`, `src/linecoding/plots.py` | Live browser verification (`1280×800` & `768×900`) + `tests/test_plots.py` + `tests/test_app.py` | **RESOLVED** |

---

## 2. Chi tiết kỹ thuật trước và sau khắc phục

### `AUD-01` (High) — Xuất CSV theo yêu cầu (On-Demand Lazy CSV Export)
- **Nguyên nhân gốc:** Lời gọi `signal_to_csv_bytes(sig, baseline=bundle.baseline)` nằm trực tiếp trong thân `with tab_cmp:`, chạy lại ở mọi tương tác Streamlit bất kể người dùng có yêu cầu xuất CSV hay không.
- **Giải pháp triển khai:** Trong `src/linecoding/ui.py`, thay bằng quy trình hai bước tường minh dùng `st.session_state`:
  - Lưu cặp `(prepared_csv_config, prepared_csv_bytes)` tối đa 1 bộ đệm cho phiên hiện tại (không dùng global cache không giới hạn).
  - Chỉ gọi `signal_to_csv_bytes` khi người dùng bấm nút `"Chuẩn bị tệp CSV (...)"` (`key="prepare_csv"`) và chưa có bộ đệm sẵn cho cấu hình hiện tại.
  - Tái sử dụng `prepared_csv_bytes` cho các lần rerun hoặc tải lại khi `bundle.config` không đổi.
  - Tự động xóa (`None`) ngay khi cấu hình mô phỏng thay đổi hoặc khi nhập đầu vào không hợp lệ, không bao giờ lộ tệp CSV cũ/lệch cấu hình.
- **Trước & sau:** Trước khắc phục, mọi rerun ở `491,520` mẫu đều tốn thêm `~2.93 s` và `32.86 MB` để tuần tự hóa CSV; sau khắc phục, rerun thông thường gọi `signal_to_csv_bytes` đúng **`0` lần** (`0 ms`, `0 B` cho CSV).

### `AUD-02` (Medium) — Số học hữu tỷ chính xác cho chỉ số mẫu xung nhịp (`simulate_clock`)
- **Nguyên nhân gốc:** `_snap_near_integers` dùng dung sai tuyệt đối cố định `tol = 1e-12` trên cả `sample_pos` và `symbol_pos` tách biệt, khiến sai số dấu phẩy động ở `j ≥ 115` vượt `1e-12` và gây lệch `-1` mẫu trên `71/195` biên nguyên, đồng thời làm `slip_mask` có thể khác với ô chứa `sample_indices`.
- **Giải pháp triển khai:** Loại bỏ `_snap_near_integers` trong `src/linecoding/channel.py`, thay bằng `_exact_clock_sample_positions` sử dụng `fractions.Fraction(str(ppm_val))` và `Fraction(str(phase_val))`:
  - Biểu diễn chính xác `u_j = t_j * Fs = (p_a * j + p_b) / q` với mẫu số chung `q = lcm(den_a, den_b)`.
  - Kiểm tra biên hợp lệ chính xác bằng số nguyên `0 <= p_a * j + p_b < n_samples * q` và chia nguyên `// q` (vector hóa `int64` khi an toàn `< 2^62`, tự động chuyển sang số nguyên độ chính xác tùy ý khi mẫu số rất lớn).
  - Áp dụng đồng nhất thức toán học `floor((t_j * Fs) / sps) == floor(t_j * Fs) // sps` nên `actual_interval = valid_idx // sps_int` luôn khớp 100% với `sample_indices`.
- **Trước & sau:** Trước khắc phục: `71/195` biên nguyên sai tại `ppm = +50000, SPB = 120, 4096 bit`; sau khắc phục: **`195/195` chính xác tuyệt đối**, khớp hoàn toàn với oracle `Fraction` trên mọi tổ hợp `ppm` âm/dương/0, pha âm/dương, ngay trước/tại/sau biên và biên cuối bản ghi `t_j == N/Fs`.

### `AUD-03` (Medium) — Từ chối nghiêm ngặt mảng số phức
- **Nguyên nhân gốc:** Kiểm tra `np.issubdtype(dtype, np.number)` trong `channel.py` (`received`) và `spectrum.py` (custom `window`) cho qua `complex64`/`complex128`.
- **Giải pháp triển khai:** Kiểm tra tường minh `np.issubdtype(dtype, np.complexfloating)` trước khi ép kiểu `float64` và ném `TypeError` theo đúng hợp đồng API.
- **Trước & sau:** Trước khắc phục: chấp nhận số phức kèm `ComplexWarning`; sau khắc phục: ném `TypeError` với `0` cảnh báo cho `complex64`, `complex128` và danh sách `complex` Python.

### `AUD-04` .. `AUD-08` (Low)
- **`AUD-04` (`bitstream.py`):** Thay `np.arange(n, dtype=np.uint8) & 1` bằng `out = np.zeros(n, dtype=np.uint8); out[1::2] = 1`, loại bỏ hoàn toàn tràn ngầm `uint8`.
- **`AUD-05` (`plots.py`):** Thêm bảo vệ `if x_limit > 0.0:` trước `ax.set_xlim(0.0, x_limit)` trong `plot_psd_comparison`.
- **`AUD-06` (`waveform.py`):** Kiểm tra tính hợp lệ và chia hết của `pad_to_bits` với `spec.group_bits` trước khi đệm và gọi `pad_bits_right` duy nhất 1 lần trước khi kiểm tra ngân sách mẫu `600,000`.
- **`AUD-07` (`requirements-lock.txt`):** Chuẩn hóa tệp sang UTF-8 không BOM (`857 B → 854 B`, giữ nguyên 50 dòng gói phụ thuộc).
- **`AUD-08` (`ui.py`, `plots.py`):** Rút gọn nhãn 5 tab vừa khít một hàng ở `1280×800`; đổi lưới metric Tab 4 sang `2 + 2` để không cắt nhãn `...`; thêm `delta_color="off"` cho các metric mô tả ở Tab 3/4; bật `width="stretch"` cho DataFrame Tab 2/5; dùng `ax.step(..., where="post")` tới `s1/Fs` cho dạng sóng gốc bậc thang trong `plot_baseline` và `plot_clock_desync` (khi `received is None`).

---

## 3. Đo hiệu năng tải tối đa (4096 bit, SPB = 120, N = 491,520 mẫu, 8B6T)

- **Phương pháp đo:** Môi trường Windows 11, `Python 3.12.10`, `NumPy 2.5.5`, `Streamlit 1.68.0`, lặp lại nhiều lần bằng `time.perf_counter()` trên `SimulationConfig(bit_source=GENERATOR, pattern_mode=RANDOM, bit_length=4096, seed=42, scheme=8B6T, Rb=1000, A=1.0, SPB=120)`.
- **Kết quả đo thực tế (tách biệt từng thành phần):**
  - Lõi tính toán `execute_simulation` (5 lần): trung vị **`120.5 ms`** (`[131.8, 123.8, 120.5, 111.9, 107.6] ms`).
  - Tuần tự hóa CSV `signal_to_csv_bytes` (3 lần, kích thước `32.86 MB`): trung vị **`2,928.9 ms`** (`[2754.9, 2970.4, 2928.9] ms`). *(Bản thân tốc độ tuần tự hóa CSV không đổi khi người dùng chủ động yêu cầu xuất.)*
  - Rerun giao diện thông thường qua `AppTest` **không chuẩn bị CSV** (3 lần bật/tắt checkbox hiển thị, bao gồm vẽ lại toàn bộ 4 đồ thị Matplotlib): trung vị **`2,578.1 ms`** (`[2578.1, 2606.6, 2393.5] ms`), gọi `signal_to_csv_bytes` **`0` lần** (`prepared_csv_bytes is None`).
  - Rerun khi bấm `"Chuẩn bị tệp CSV"` lần đầu: **`6,875.2 ms`** (gồm vẽ UI + `~2.93 s` tạo CSV `32.86 MB` + đóng gói nút tải xuống).
  - Rerun tiếp theo sau khi CSV đã chuẩn bị (cấu hình không đổi): **`3,119.2 ms`** (tái sử dụng `prepared_csv_bytes`, không gọi lại `signal_to_csv_bytes`).

---

## 4. Cổng chất lượng & Xác minh trình duyệt

- `.\.venv\Scripts\python.exe -m pytest -q` → **`207 passed in 79.72s`** (`0 failed`, `0 xfailed`, `0 warnings`).
- `.\.venv\Scripts\python.exe -m ruff check .` → **`All checks passed!`**
- `.\.venv\Scripts\python.exe -m ruff format --check .` → **`36 files already formatted`**
- `.\.venv\Scripts\python.exe -m pip check` → **`No broken requirements found.`**
- Kiểm tra import ngoài thư mục dự án (`$env:TEMP`): nạp thành công `linecoding.load_8b6t_codebook()` shape `(256, 6)` với SHA-256 nguyên vẹn `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`.
- Kiểm tra trình duyệt trực tiếp (`http://localhost:8502`, xác nhận bởi `BROWSER_HOST_FACTS`): đạt 6/6 kịch bản ở cả `1280×800` và `768×900` (`0` ngoại lệ, 5 tab không tràn ngang, Tab 3/4 không mũi tên xanh và không cắt nhãn, Tab 5 chuẩn bị CSV theo yêu cầu và tự xóa khi đổi sang `8B6T` 9 bit, nhập lỗi `10102A` xóa sạch trạng thái cũ và phục hồi mượt sang `Manchester`).
