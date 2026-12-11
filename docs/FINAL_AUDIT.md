# BÁO CÁO KIỂM TOÁN ĐỘC LẬP KHOA HỌC & PHẦN MỀM (PHASE P8)

- **Dự án:** Digital Line Coding & Signal Visualizer (`line-coding-visualizer v0.1.0`)
- **Ngày kiểm toán:** `2026-12-10`
- **Môi trường kiểm chứng:** Windows 11 (`10.0.22000`), `Python 3.12.10` (`.venv`), `NumPy 2.5.5`, `SciPy 1.18.1`, `Matplotlib 3.11.2`, `Pandas 2.3.3`, `Streamlit 1.68.0`, `pytest 9.2.0`, `Ruff 0.17.6`
- **Phạm vi & Nguyên tắc:** Kiểm toán độc lập toàn bộ tài liệu đặc tả, mã nguồn sản phẩm, bộ kiểm thử, gói cài đặt và bảng điều khiển Streamlit đang chạy thực tế; **không sửa đổi mã nguồn sản phẩm** trong Phase P8.

---

## 1. Tóm tắt điều hành (Executive Summary)

Dự án **Digital Line Coding & Signal Visualizer** có nền tảng khoa học và kiến trúc phần mềm **vững chắc**: toàn bộ 7 bộ mã hóa đường truyền số (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T`, `MLT-3`), bảng mã chuẩn 256 mục `8B6T` (IEEE Std 802.3 Annex 23A) và quy tắc running disparity `D ∈ {0, 1}`, phân tích phổ một phía FFT/PSD thỏa định lý Parseval (đối chiếu độc lập với `scipy.signal.periodogram`), phát hiện DC, mô hình trôi đường nền RC bậc nhất nhân quả và mô hình lệch xung nhịp vòng hở đều được triển khai đúng bản chất toán học, tách biệt rõ lõi thuần NumPy (`src/linecoding/`) khỏi tầng giao diện (`src/linecoding/ui.py`, `app.py`).

Kiểm toán độc lập **không phát hiện lỗi nghiêm trọng (0 Critical)** nào làm sai lệch nguyên lý mã hóa đường truyền hoặc công thức phổ cốt lõi. Tuy nhiên, kiểm toán đã xác nhận **1 vấn đề mức Cao (High)**, **2 vấn đề mức Trung bình (Medium)** và **5 vấn đề mức Thấp (Low)** cần được rà soát và xử lý trước khi phát hành chính thức:

- **Critical:** `0`
- **High:** `1` (`AUD-01`: xuất CSV 32.86 MB / `2.12 s` chạy vô điều kiện trên mọi lần rerun Streamlit ở tải tối đa `491,520` mẫu)
- **Medium:** `2` (`AUD-02`: dung sai tuyệt đối cố định `1e-12` trong `_snap_near_integers` gây lệch `-1` mẫu tại biên nguyên khi `j` lớn và mâu thuẫn giữa `slip_mask` với `sample_indices`; `AUD-03`: `simulate_clock` và `periodogram` chấp nhận mảng số phức kèm `ComplexWarning` thay vì báo `TypeError`)
- **Low:** `5` (`AUD-04`..`AUD-08`: tràn ngầm `uint8` trong `alternating`, cảnh báo `xlim` đơn bin ở `plot_psd_comparison`, thứ tự kiểm tra `pad_to_bits`, UTF-8 BOM trong `requirements-lock.txt`, và một số chi tiết trình bày nhỏ trên UI)

**Kết luận sẵn sàng phát hành:** **PASS WITH CONDITIONS (Đạt có điều kiện — khuyến nghị sửa `AUD-01`, `AUD-02`, `AUD-03` trước khi đóng bản phát hành cuối).**

---

## 2. Đánh giá độ chính xác khoa học (Scientific Correctness Assessment)

| Hạng mục kiểm toán | Kết quả | Phân tích độc lập |
|---|---|---|
| **7 thuật toán mã hóa đường truyền** | **ĐẠT** | Đã kiểm chứng từ nguyên lý gốc cho `NRZ-L`, `NRZ-I`, `Manchester` (IEEE 802.3), `Differential Manchester`, `2B1Q` (Gray MSB-first), `8B6T` và `MLT-3`. Phép vector hóa `cumsum & 1` cho `NRZ-I` và `Differential Manchester` ($e_k = (-A)(-1)^{\sum_{i=0}^k b_i}$, $f_k = -e_k$) tương đương toán học chính xác với máy trạng thái tuần tự. |
| **Quy ước khởi tạo & chuyển trạng thái** | **ĐẠT** | Mỗi lời gọi `encode`/`encode_levels` khởi tạo lại trạng thái độc lập (`NRZ-I: -A`, `Diff Manchester: -A`, `MLT-3: index 0 / 0 V`, `8B6T: D = 0`), không rò rỉ trạng thái giữa các lần gọi. |
| **Bảng mã 8B6T (256 mục) & nguồn gốc** | **ĐẠT** | Tệp `src/linecoding/data/codebook_8b6t.csv` khớp chính xác SHA-256 `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7` ghi trong `provenance.md`. Đã kiểm chứng độc lập cấu trúc đại số: đủ 256 khóa `00..FF`, gồm đúng `134` từ mã trọng số `0` và `122` từ mã trọng số `+1`, tổng cộng `256 + 122 = 378` từ mã phát hợp lệ đôi một phân biệt (0 xung đột), tách rời các từ mã điều khiển (`000000`, `++++++`, `------`, `---+++`). Đã đối chiếu chéo công khai các mẫu chuẩn (`00`, `40`, `80`, `FF`). |
| **Quy tắc Running Disparity 8B6T** | **ĐẠT** | `positive_occurrence = cumsum(group_weights)` đảo cực các nhóm trọng số `+1` ở lần xuất hiện chẵn (`D: 1 → 0`) và giữ nguyên ở lần lẻ (`D: 0 → 1`), không đổi cực nhóm trọng số `0`. Luôn giữ `D ∈ {0, 1}` tại mọi biên khối (đã kiểm chứng trên toàn bộ 256 byte và luồng ngẫu nhiên 4096 bit). |
| **Đệm bit & siêu dữ liệu** | **ĐẠT** | Đệm phải bằng bit `0` tới bội số `group_bits` (`2` cho `2B1Q`, `8` cho `8B6T`), lưu tường minh `original_bits`, `padded_bits`, `pad_count`, `original_duration_s`, `duration_s`. Vì `MAX_BITS = 4096` chia hết cho `8`, mọi đầu vào `1..4096` bit sau đệm đều không vượt `4096`. |
| **Thời lượng bit, symbol, chip & mẫu** | **ĐẠT** | `Tb = 1/Rb`, `Fs = Rb * SPB` (`SPB` chia hết cho `6`), `samples_per_symbol` chính xác (`SPB`, `SPB/2`, `2*SPB`, `4*SPB/3`), `Ts = sps / Fs`, `time_s = arange(N) / Fs`, `duration_s = N / Fs` (không chèn điểm thừa vào mảng phân tích). |
| **Chuẩn hóa phổ biên độ FFT một phía** | **ĐẠT** | `amp = c * |rfft(x)| / N` (đơn vị `V`), không nhân cửa sổ, không zero-padding ngầm; kiểm chứng đúng với tín hiệu hằng số (DC), sóng sin/cos lệch và trúng bin, tần số Nyquist (`N` chẵn không nhân đôi) và bin dương cao nhất (`N` lẻ có nhân đôi), kể cả `N = 1`. |
| **Chuẩn hóa PSD, đơn vị & Parseval** | **ĐẠT** | `P = c * |rfft(x * w)|² / (Fs * sum(w²))` (đơn vị `V²/Hz`), không khử trung bình mặc định để bảo toàn công suất DC. Hỗ trợ `boxcar` và `hann` tuần hoàn (`0.5 - 0.5*cos(2πn/N)`). Thỏa mãn định lý Parseval rời rạc `∑ P[k]·Δf = sum((x*w)²)/sum(w²)` và khớp `scipy.signal.periodogram(..., detrend=False, scaling='density')` tới sai số `1e-11` cho cả `N` chẵn và lẻ (`N = 1..491,520`). |
| **Phát hiện thành phần DC (`dc_metrics`)** | **ĐẠT** | Tính trên tín hiệu không nhân cửa sổ; bảo toàn dấu `mean_v`, so sánh chặt `dc_fraction > threshold`, trả `0.0 / False` không có cảnh báo chia cho 0 khi tổng công suất bằng `0` (ví dụ `MLT-3` trên chuỗi toàn `0`). |
| **Mô hình trôi đường nền RC** | **ĐẠT** | Khớp chính xác phương trình nhân quả `b[n] = α·b[n−1] + β·x[n]`, `y[n] = x[n] − b[n]`, `b[-1] = 0`, `α = exp(-1/(Fs·τ))`, `β = -expm1(-1/(Fs·τ))`. Thuật toán quét theo khối 256 mẫu (`_compute_rc_baseline`) khớp nghiệm truy hồi tuần tự trực tiếp tới `1e-12` qua mọi biên khối (`N = 255, 256, 257, 1000`) và ổn định ở các cực trị `τ/Tb ∈ [0.25, 128]`, `Rb ∈ [10, 100000]`. |
| **Lệch xung nhịp vòng hở & chỉ số slip/mismatch** | **ĐẠT CÓ LƯU Ý (`AUD-02`)** | Công thức `Tr = Ts / (1 + ε)`, `t_j = (j + 0.5)·Tr + φ·Ts`, đánh dấu mẫu ngoài `[0, N/Fs)` không cắt ép, quy tắc hòa điểm chọn mức điện áp thấp hơn, phân biệt rõ `slips` và `mismatch` (không gắn nhãn BER) đều đúng đặc tả. **Tuy nhiên**, cơ chế snap biên `_snap_near_integers` có lỗi dung sai tuyệt đối khi `j` lớn và có thể làm `slip_mask` lệch pha với `sample_indices` (`AUD-02`). |
| **Tính công bằng khi so sánh đa mã** | **ĐẠT** | `compare_schemes` đệm phải chung tới bội số `8` bit cho mọi mã được chọn, dùng chung `Rb`, `A`, `Fs`, `N` và `duration_s`, đồng thời công bố rõ cùng `A` không đồng nghĩa cùng công suất trung bình (hiện bảng công suất thực đo). |

---

## 3. Đánh giá chất lượng phần mềm (Software Quality Assessment)

- **Kiến trúc & tách biệt trách nhiệm:** Rất tốt. Lõi `models`, `bitstream`, `encoders`, `waveform`, `spectrum`, `channel` hoàn toàn không import Streamlit hay Matplotlib pyplot; `plots.py` tạo đối tượng `matplotlib.figure.Figure` thuần không gọi `plt.show()` và không tính lại công thức DSP; `ui.py` điều phối và luôn đóng figure trong khối `finally`.
- **Tính bất biến dữ liệu (Immutability):** Các dataclass cốt lõi đều dùng `@dataclass(frozen=True, slots=True)` và đặt `flags.writeable = False` trên mọi mảng NumPy đầu ra. (`SchemeComparisonEntry` trong `plots.py` không có `__post_init__` kiểm tra `writeable`, nhưng nhận mảng chỉ đọc từ lõi.)
- **Xác thực dữ liệu & xử lý lỗi:** Tốt ở phần lớn API (từ chối `bool`, `NaN`, `Inf`, mảng đa chiều, chữ số Unicode full-width, vượt ngân sách `600,000` mẫu trước khi cấp phát). Phát hiện thiếu sót kiểm tra `np.complexfloating` ở 2 tham số tùy chọn (`AUD-03`) và thứ tự xác thực `pad_to_bits` trong `encode()` (`AUD-06`).
- **Hiệu năng & bộ nhớ:** Lõi tính toán rất nhanh (`491,520` mẫu `8B6T` encode + baseline chỉ `26.6 ms`, trọn chu trình `< 80 ms`). Tuy nhiên, tầng UI có điểm nghẽn nghiêm trọng do dựng chuỗi CSV `32.86 MB` (`2.12 s`) trên **mọi lần rerun** (`AUD-01`).
- **Quản lý phiên Streamlit & vòng đời Matplotlib:** Biểu mẫu `st.form("simulation_form")` tránh tính lại theo từng phím gõ; khi nhập sai sẽ xóa ngay `active_bundle` để không hiển thị kết quả cũ; toàn bộ figure được đóng bằng `plt.close(fig)` trong `finally` (đã xác nhận không rò rỉ số hiệu figure).
- **Đóng gói & tái lập phụ thuộc:** Cài đặt editable và import ngoài thư mục dự án (`$env:TEMP`) hoạt động chuẩn xác, nạp `codebook_8b6t.csv` qua `importlib.resources` không phụ thuộc CWD. `requirements-lock.txt` khớp hoàn toàn danh sách gói trong `.venv` ngoại trừ ký tự UTF-8 BOM ở đầu tệp (`AUD-07`).

---

## 4. Danh sách vấn đề đã xác nhận (Confirmed Issues)

### Mức Cao (High)

#### `AUD-01` — Dựng tệp CSV vô điều kiện trên mọi lần rerun Streamlit gây trễ `> 2.1 s` và tốn `~33 MB` RAM ở tải tối đa
- **Tệp bị ảnh hưởng:** [ui.py](../src/linecoding/ui.py#L803-L811)
- **Mô tả:** Bên trong `with tab_cmp:`, lời gọi `csv_bytes = signal_to_csv_bytes(sig, baseline=bundle.baseline)` chạy trực tiếp trong mọi lần rerun của Streamlit, dù người dùng đang xem Tab 1–4 và không yêu cầu xuất CSV. (Ngược lại, xuất PNG ngay bên dưới tại dòng `813` đã được đặt sau checkbox `enable_png`.)
- **Bước tái hiện & đo thực tế:**
  1. Chạy benchmark với `4096` bit, `SPB = 120` (`N = 491,520` mẫu), mã `8B6T`:
     - `encode` + `simulate_baseline`: **`26.6 ms`**
     - `signal_to_csv_bytes(big_sig, baseline=big_base)`: **`2,117.5 ms`** (tạo bộ đệm **`32.86 MB`** UTF-8).
  2. Trên giao diện Streamlit, mỗi thao tác đổi checkbox hiển thị (ví dụ bật/tắt ranh giới bit ở Tab 1) đều kích hoạt rerun và chịu độ trễ `> 2.1 s` không cần thiết.
- **Đề xuất khắc phục:** Gating xuất CSV sau checkbox yêu cầu (tương tự `enable_png`), hoặc dùng `data=lambda: signal_to_csv_bytes(...)` (Streamlit `st.download_button` hỗ trợ callable/deferred generation ở phiên bản `1.68.0`) kết hợp tùy chọn không tính trước khi người dùng chưa yêu cầu.

---

### Mức Trung bình (Medium)

#### `AUD-02` — Sai lệch làm tròn biên ở `j` lớn và mâu thuẫn `slip_mask` vs `sample_indices` trong `simulate_clock`
- **Tệp bị ảnh hưởng:** [channel.py](../src/linecoding/channel.py#L168-L174), [channel.py](../src/linecoding/channel.py#L249-L290)
- **Mô tả:** `_snap_near_integers` dùng dung sai tuyệt đối cố định `tol = 1e-12` không tỉ lệ theo độ lớn và áp dụng độc lập cho `sample_pos` và `symbol_pos`.
  - Tại `ppm = +50,000` (`1 + ε = 1.05 = 21/20`), `SPB = 120`, `4096` bit: với `j = 21k + 10`, giá trị toán học đúng `t_j·Fs = (20k + 10)·120` là số nguyên chính xác. Từ `j = 115` (`raw = 13199.999999999998`, sai số `1.819e-12 > 1e-12`), hàm không snap nên `floor` cho `13199` thay vì `13200`. Trên `4096` bit có **`71 / 195`** điểm biên nguyên bị lệch `-1` mẫu.
  - Ngoài ra, tại `phase = 0.5 - 1e-13` (`SPB = 60`), `symbol_pos` snap thành `1.0` (`slip_mask[0] = True`), trong khi `sample_pos = 60 - 6e-12` không snap (`sample_indices[0] = 59`, vẫn lấy mẫu ở ô `0`).
- **Tái hiện:** Chạy `tests/test_audit_independent.py::test_xfail_simulate_clock_high_j_exact_boundary_and_slip_consistency`.
- **Đề xuất khắc phục:** Dùng dung sai kết hợp tương đối/tuyệt đối (ví dụ `abs(values - rounded) <= np.maximum(atol, rtol * np.abs(rounded))` với `rtol = 1e-12`) và/hoặc suy dẫn `actual_interval = valid_idx // signal.samples_per_symbol` để đảm bảo `slip_mask` luôn nhất quán 100% với mẫu thực sự được lấy.

#### `AUD-03` — Thiếu kiểm tra từ chối mảng số phức trong `simulate_clock(..., received=...)` và `periodogram(..., window=...)`
- **Tệp bị ảnh hưởng:** [channel.py](../src/linecoding/channel.py#L232-L234), [spectrum.py](../src/linecoding/spectrum.py#L117-L119)
- **Mô tả:** Cả hai nhánh chỉ kiểm tra `not np.issubdtype(dtype, np.number)` mà quên kiểm tra `np.issubdtype(dtype, np.complexfloating)`. Khi truyền mảng `complex128`, NumPy âm thầm cắt bỏ phần ảo kèm `ComplexWarning` thay vì ném `TypeError` như các hàm lõi khác.
- **Tái hiện:** Chạy `tests/test_audit_independent.py::test_xfail_simulate_clock_rejects_complex_received` và `test_xfail_periodogram_rejects_complex_custom_window`.
- **Đề xuất khắc phục:** Bổ sung điều kiện `if np.issubdtype(raw.dtype, np.complexfloating): raise TypeError(...)` ở cả hai vị trí.

---

### Mức Thấp (Low)

#### `AUD-04` — Tràn số `uint8` ngầm trong `generate_bits("alternating", n)` khi `n > 256`
- **Tệp bị ảnh hưởng:** [bitstream.py](../src/linecoding/bitstream.py#L110-L111)
- **Mô tả:** `np.arange(n, dtype=np.uint8) & np.uint8(1)` tràn số modulo 256 khi `n > 256`. Kết quả hiện đúng do `256` chẵn, nhưng dựa vào hành vi wraparound không tường minh.
- **Đề xuất khắc phục:** Thay bằng `out = np.zeros(n, dtype=np.uint8); out[1::2] = 1` (nhanh hơn, rõ ràng, không bao giờ tràn số).

#### `AUD-05` — `plot_psd_comparison` phát `UserWarning` khi mảng tần số chỉ có 1 bin (`x_last == 0.0`)
- **Tệp bị ảnh hưởng:** [plots.py](../src/linecoding/plots.py#L486-L490)
- **Mô tả:** Khác với `plot_spectrum` (dòng `290` kiểm tra `if x_max > 0.0:`), `plot_psd_comparison` gọi thẳng `ax.set_xlim(0.0, min(x_last, cap))`, gây cảnh báo `Attempting to set identical low and high xlims` khi `x_last == 0.0`.
- **Đề xuất khắc phục:** Thêm điều kiện `if x_limit > 0.0: ax.set_xlim(0.0, x_limit)`.

#### `AUD-06` — Thứ tự xác thực `pad_to_bits` và gọi lặp `pad_bits_right` trong `encode()`
- **Tệp bị ảnh hưởng:** [waveform.py](../src/linecoding/waveform.py#L95-L104)
- **Mô tả:** `encode(np.ones(4096, dtype=np.uint8), "2B1Q", pad_to_bits=3)` gọi `pad_bits_right(bits, 3)` trước khi kiểm tra `pad_to_bits % spec.group_bits == 0`, trả về thông báo sai ngữ cảnh (`"exceeds MAX_BITS"`) thay vì báo `pad_to_bits` không chia hết cho `group_bits`. Ngoài ra `pad_bits_right` bị gọi 2 lần.
- **Đề xuất khắc phục:** Kiểm tra hợp lệ `pad_to_bits` trước khi gọi `pad_bits_right`, hoặc tái sử dụng kết quả đệm.

#### `AUD-07` — Tệp `requirements-lock.txt` chứa ký tự UTF-8 BOM (`\ufeff`) ở đầu tệp
- **Tệp bị ảnh hưởng:** [requirements-lock.txt](../requirements-lock.txt#L1)
- **Mô tả:** Dòng 1 bắt đầu bằng `\ufeffaltair==6.4.0` (dấu vết ghi tệp bằng PowerShell mặc định).
- **Đề xuất khắc phục:** Ghi lại tệp ở định dạng UTF-8 không BOM (`utf-8`).

#### `AUD-08` — Một số chi tiết trình bày nhỏ trên giao diện Streamlit (quan sát thực tế)
- **Tệp bị ảnh hưởng:** [ui.py](../src/linecoding/ui.py#L585-L790), [plots.py](../src/linecoding/plots.py#L315-L393)
- **Mô tả quan sát trực tiếp tại `1280×800` và `768×900`:**
  1. Nhãn 5 tab hơi dài khiến Tab 5 (ở `1280×800`) và Tab 4–5 (ở `768×900`) cần cuộn ngang `>`.
  2. Hàng 4 metric ở Tab 4 cắt nhãn bằng `...` (`"Số điểm sai khác mức (..."`, `"Số lần trượt ô thời gian ..."`).
  3. Các `st.metric` ở Tab 3 (`tau`) và Tab 4 không đặt `delta_color="off"`, khiến dòng chú thích hiển thị mũi tên xanh `↑`.
  4. Một số cột bảng DataFrame ở Tab 2 và Tab 5 bị cắt chữ nhẹ ở mép phải nếu không cuộn ngang.
  5. Thông báo lỗi đầu vào ghép chuỗi `ValueError` tiếng Anh vào câu tiếng Việt.
  6. `plot_baseline` và `plot_clock_desync` vẽ tín hiệu bằng `ax.plot` dừng ở `(s1 - 1)/Fs` thay vì `ax.step(..., where="post")` tới `s1/Fs` như `plot_waveform`.
- **Đề xuất khắc phục:** Rút ngắn nhãn tab & nhãn metric (hoặc chia hàng 2+2 ở Tab 4), đặt `delta_color="off"` cho các metric mô tả, dùng `width="stretch"`/cấu hình cột hợp lý và dịch thông báo lỗi phổ biến sang tiếng Việt.

---

## 5. Bằng chứng kiểm thử độc lập (Independent Test Evidence)

### 5.1 Kiểm thử tự động & chất lượng mã nguồn
Đã chạy thực tế từ thư mục gốc bằng môi trường `.venv`:

1. **Bộ kiểm thử sẵn có (113 test) + Bộ kiểm thử độc lập mới [test_audit_independent.py](../tests/test_audit_independent.py) (88 test):**
   - Lệnh: `.\.venv\Scripts\python.exe -m pytest -q`
   - Kết quả thực tế: **`198 passed, 3 xfailed, 2 warnings in 49.61s`** (exit code `0`).
   - 85 test độc lập mới **PASS** bao phủ: đầu vào 1 bit (`0`/`1`) cho cả 7 mã, chuỗi chạy dài (`all_zeros`, `all_ones`, `long_runs`), chuỗi xen kẽ vượt mốc `uint8` (`255, 256, 257, 4096`), tải tối đa `4096` bit × `120` SPB (`491,520` mẫu) + Parseval, nhóm thiếu (`1, 3, 7, 9, 15, 4095`) + so sánh đa mã công bằng, FFT độ dài chẵn/lẻ (`N = 1, 2, 3, 4, 7, 8, 15, 16, 101, 102`) với DC & Nyquist & Hann, đối chiếu quét khối RC với truy hồi tuần tự qua biên `255/256/257/1000`, cực trị `tau/Tb ∈ {0.25, 128}` và `Rb ∈ {10, 100000}`, lệch xung nhịp hai chiều `ppm ∈ [-50000, +50000]` & `phase ∈ [-0.49, +0.49]`, phân bố trọng số `134/122` và `378` từ mã 8B6T, cùng các tham số sai.
   - 3 test `xfail(strict=True)` tái hiện xác thực `AUD-02` và `AUD-03` mà không làm yếu bất kỳ test sẵn có nào.
2. **Kiểm tra Ruff:**
   - `.\.venv\Scripts\python.exe -m ruff check .` → **`All checks passed!`** (exit `0`).
   - `.\.venv\Scripts\python.exe -m ruff format --check .` → **`35 files already formatted`** (exit `0`).
3. **Kiểm tra cài đặt gói & import ngoài thư mục dự án:**
   - `pip show line-coding-visualizer` xác nhận gói `0.1.0` cài đặt editable trong `.venv`, chỉ phụ thuộc runtime `matplotlib, numpy, pandas, streamlit` (không phụ thuộc SciPy).
   - Import từ `$env:TEMP` nạp thành công `load_8b6t_codebook()` với shape `(256, 6)`.

### 5.2 Kiểm tra trực tiếp ứng dụng Streamlit trên trình duyệt
- Khởi chạy máy chủ thực `.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502 --server.headless true` và kiểm tra trực tiếp tại `http://localhost:8502` (được xác nhận bởi `BROWSER_HOST_FACTS`, không có ngoại lệ Streamlit hay lỗi console):
  - **Mặc định (`10110010`, `NRZ-L`, `Rb=1000`, `A=1.0 V`, `SPB=60`):** `8 / 8` bit, `8 ms`, `Fs = 60000 Hz (480 mẫu)`, `1000 baud`, `DC = +0.0000 V`, `P_total = 1.0000 V²`, `0.00%` DC. Cả 5 tab hiển thị đúng đồ thị, đơn vị trục (`ms`, `V`, `Hz`, `V²/Hz`) và bảng số liệu.
  - **Tab 3 (RC baseline, `τ/Tb = 8`):** `max |b(t)| = 0.2104 V`, `b(T) = -0.0584 V`.
  - **Tab 4 (Clock, `0 ppm`, `0 Ts`):** `8 / 0` mẫu hợp lệ/ngoài miền, `0` mismatch (`0.00%`), `0` slips, `Tr = Ts = 1 ms`.
  - **Tab 5 (So sánh 7 mã & xuất CSV/PNG):** Cả 7 mã hiển thị đúng công suất thực đo (`2B1Q: 7.00000 V²`, `8B6T: 0.33333 V²`, `MLT-3: 0.62500 V²`, nhóm `±A: 1.00000 V²`), chồng phổ PSD và đủ 3 nút tải xuống CSV + 2 PNG.
  - **Đệm 9 bit trên `8B6T` (`101100101`):** Hiển thị hộp thông báo đệm `9 -> 16 bit (+7 bit 0)`, cập nhật `16 ms`, `750 baud`, `P_total = 0.5000 V²`, đồ thị Tab 1 hiện rõ vùng gạch chéo `9..16 ms` có nhãn `0p`.
  - **Đầu vào sai (`10102A`) & phục hồi (`10110010` + `Manchester`):** Báo lỗi rõ ràng và xóa hoàn toàn `0` metric / `0` tab / `0` đồ thị cũ; khi áp dụng lại `Manchester`, lỗi biến mất và cập nhật `2000 baud`, `0.00%` DC, `1.250` chuyển mức/bit.
  - **Khung hẹp (`768×900`):** Cụm 5 metric xếp gọn `3 + 2`, đồ thị co giãn ổn định, ghi nhận các điểm nhỏ ở `AUD-08`.

---

## 6. Truy vết yêu cầu (Requirement Traceability — FR-01..FR-18)

| Nhóm yêu cầu | ID | Trạng thái kiểm toán độc lập | Ghi chú / Vấn đề liên quan |
|---|---|---|---|
| Đầu vào & sinh chuỗi bit | `FR-01`, `FR-02` | **PASS** | `AUD-04` (Low, không sai kết quả) |
| 6 mã cơ bản | `FR-03`..`FR-07`, `FR-09` | **PASS** | Khớp 100% vector độc lập & bất biến |
| Mã 8B6T chuẩn 100BASE-T4 | `FR-08` | **PASS** | 256 mục, 378 từ mã hợp lệ, SHA-256 & disparity đạt |
| Miền thời gian & dạng sóng | `FR-10` | **PASS** | `AUD-06` (Low, thứ tự lỗi `pad_to_bits`) |
| FFT, PSD & DC | `FR-11`, `FR-12`, `FR-13` | **PASS** | `AUD-03` (Medium, custom `window` phức) |
| Trôi đường nền RC | `FR-14` | **PASS** | Khớp nghiệm giải tích & truy hồi tuần tự |
| Lệch xung nhịp vòng hở | `FR-15` | **PASS WITH ISSUE** | `AUD-02` (Medium, snap biên ở `j` lớn), `AUD-03` (Medium, `received` phức) |
| Bảng điều khiển Streamlit | `FR-16` | **PASS WITH ISSUE** | `AUD-01` (High, dựng CSV vô điều kiện), `AUD-08` (Low, tinh chỉnh UI) |
| So sánh đa mã (tùy chọn) | `FR-17` | **PASS** | `AUD-05` (Low, cảnh báo `xlim` 1 bin) |
| Xuất CSV/PNG (tùy chọn) | `FR-18` | **PASS WITH ISSUE** | `AUD-01` (High, cần chuyển CSV sang tạo theo yêu cầu) |

---

## 7. Kết luận mức độ sẵn sàng phát hành (Final Release Readiness Verdict)

- **Phán quyết:** **CONDITIONAL PASS (Đạt yêu cầu khoa học cốt lõi — cần khắc phục 3 lỗi `AUD-01`, `AUD-02`, `AUD-03` trước khi chốt bản phát hành cuối).**
- Dự án hoàn toàn không phải giao diện giả lập (mock UI): toàn bộ thuật toán xử lý tín hiệu số, mã hóa đường truyền, bảng mã 8B6T chuẩn IEEE 802.3 và mô hình kênh truyền đều chân thực và kiểm chứng được.
- Khuyến nghị thứ tự xử lý sau khi duyệt báo cáo kiểm toán:
  1. Sửa **`AUD-01`** (chuyển xuất CSV sang cơ chế theo yêu cầu/deferred trong `ui.py`) để khôi phục độ mượt `< 100 ms` ở tải tối đa `491,520` mẫu.
  2. Sửa **`AUD-02`** (dung sai tương đối/tuyệt đối và đồng bộ `actual_interval = valid_idx // sps` trong `channel.py`) và **`AUD-03`** (từ chối `complexfloating` trong `channel.py` & `spectrum.py`), sau đó gỡ bỏ `xfail` ở 3 test trong `tests/test_audit_independent.py` để xác nhận xanh toàn bộ.
  3. Xử lý các điểm mức Thấp **`AUD-04`..`AUD-08`** nếu muốn hoàn thiện trải nghiệm người dùng và đóng gói CI sạch tuyệt đối.
