# CHI TIẾT TRIỂN KHAI PHẦN MỀM (`IMPLEMENTATION.md`)

Tài liệu này mô tả chi tiết cấu trúc mã nguồn thực tế của gói `line-coding-visualizer` (`v0.1.0`), các lớp dữ liệu, hàm công khai, thuật toán toán học, độ chính xác số học, độ phức tạp tính toán và cơ chế tích hợp giao diện/kiểm thử.

---

## 1. Cấu trúc gói Python và các thư viện phụ thuộc

Dự án tuân theo bố cục `src/` đóng gói chuẩn `pyproject.toml` (`setuptools >= 68`, `requires-python >= 3.12`):

- `app.py`: điểm khởi chạy duy nhất cho Streamlit (`from linecoding.ui import run_app; run_app()`).
- `src/linecoding/__init__.py`: tái xuất API công khai (`__version__ = "0.1.0"`, `__all__` gồm 41 biểu tượng).
- `src/linecoding/models.py`: hằng số, 5 `StrEnum`, ngoại lệ `CodebookUnavailableError`, bộ kiểm tra đầu vào, `SchemeSpec`, `SCHEME_SPECS`, 6 dataclass bất biến (`LevelEncodingResult`, `EncodedSignal`, `DCMetrics`, `BaselineResult`, `ClockDesyncResult`, `SimulationConfig`).
- `src/linecoding/bitstream.py`: `parse_bits`, `generate_bits`, `pad_bits_right`.
- `src/linecoding/encoders.py`: `parse_8b6t_codebook_csv`, `load_8b6t_codebook`, 7 hàm mã hóa `_encode_*`, `ENCODER_REGISTRY`, `is_scheme_available`, `available_schemes`, `encode_levels`.
- `src/linecoding/waveform.py`: `build_waveform`, `encode`.
- `src/linecoding/spectrum.py`: `amplitude_spectrum`, `periodogram`, `dc_metrics`.
- `src/linecoding/channel.py`: `simulate_baseline`, `_compute_rc_baseline`, `_exact_clock_sample_positions`, `simulate_clock`.
- `src/linecoding/plots.py`: `SchemeComparisonEntry`, `plot_waveform`, `plot_spectrum`, `plot_baseline`, `plot_clock_desync`, `plot_psd_comparison`, `figure_to_png_bytes`.
- `src/linecoding/ui.py`: `SimulationBundle`, `execute_simulation`, `compare_schemes`, `signal_to_csv_bytes`, `run_app`.
- `src/linecoding/data/codebook_8b6t.csv` & `provenance.md`: dữ liệu gói (`package-data`) nạp qua `importlib.resources` (độc lập thư mục làm việc CWD).

**Thư viện phụ thuộc (đã kiểm chứng trong `.venv` / `requirements-lock.txt`):**
- Runtime: `numpy==2.5.5`, `matplotlib==3.11.2`, `pandas==2.3.3`, `streamlit==1.68.0`.
- Dev / Kiểm thử: `pytest==9.2.0`, `pytest-cov==7.1.0`, `ruff==0.17.6`, `scipy==1.18.1` (chỉ dùng làm oracle độc lập trong `tests/test_spectrum.py`, không import trong mã nguồn sản phẩm).

---

## 2. Chi tiết triển khai từng module lõi

### 2.1. `models.py` — Hợp đồng dữ liệu và xác thực nghiêm ngặt
Mọi dataclass đều dùng `@dataclass(frozen=True, slots=True)` và xác thực ngay trong `__post_init__`. Các mảng NumPy đầu ra được sao chép sở hữu riêng và khóa chỉ đọc (`out.setflags(write=False)`). Các hàm trợ giúp `_require_strict_int`, `_require_finite_float`, `_readonly_float64_1d` từ chối tường minh `bool`, `complex`/`np.complexfloating`, `NaN`/`Inf` và mảng khác 1-D.

`SCHEME_SPECS` (bọc bởi `MappingProxyType`) khai báo siêu dữ liệu bất biến cho cả 7 mã:

| `LineCodingScheme` | `group_bits` | `levels_per_group` | `level_multipliers` | `samples_per_symbol(SPB)` |
|---|---:|---:|---|---|
| `NRZ-L`, `NRZ-I` | 1 | 1 | `(-1, 1)` | `SPB` |
| `Manchester`, `Differential Manchester` | 1 | 2 | `(-1, 1)` | `SPB // 2` |
| `2B1Q` | 2 | 1 | `(-3, -1, 1, 3)` | `2 * SPB` |
| `8B6T` | 8 | 6 | `(-1, 0, 1)` | `4 * SPB // 3` |
| `MLT-3` | 1 | 1 | `(-1, 0, 1)` | `SPB` |

### 2.2. `bitstream.py` — Phân tích chuỗi bit, sinh chuỗi và đệm phải
- `parse_bits(text: str) -> NDArray[np.uint8]`: loại bỏ khoảng trắng ASCII bằng `str.maketrans("", "", " \t\n\r\v\f")`, kiểm tra rỗng, giới hạn `4096` bit và tập ký tự chỉ gồm `{'0', '1'}` (tự động từ chối chữ số full-width Unicode như `０１`), sau đó chuyển nhanh sang `uint8` bằng `np.frombuffer(compact.encode("ascii"), dtype=np.uint8) - ord("0")`. Độ phức tạp $O(K)$ thời gian và bộ nhớ.
- `generate_bits(mode, length, *, seed=42, run_length=8)`: dùng bộ sinh cục bộ `np.random.default_rng(s)` (không đụng trạng thái toàn cục `np.random`), đảm bảo tái lập tuyệt đối. Chế độ `alternating` cấp phát `out = np.zeros(n, dtype=np.uint8); out[1::2] = 1` tránh tràn `uint8` khi $n > 256$. Chế độ `long_runs` lặp chu kỳ `[0]*L + [1]*L` và cắt đúng `length`.
- `pad_bits_right(bits, multiple)`: đệm phải bằng `0` tới bội số `multiple` (không vượt `MAX_BITS = 4096`), trả về `(original_bits, padded_bits, pad_count)`.

### 2.3. `encoders.py` — 7 bộ mã hóa vector hóa & Bảng mã 8B6T
Tất cả 7 bộ mã hóa đều được vector hóa thuần NumPy (độ phức tạp $O(K_p)$ thời gian và bộ nhớ) và luôn khởi tạo lại trạng thái ban đầu trên mỗi lời gọi độc lập:

- **NRZ-L:** `np.where(padded_bits == 1, A, -A)`.
- **NRZ-I:** Sử dụng tính chẵn lẻ tổng tích lũy bit `1`: `toggle_parity = np.cumsum(padded_bits, dtype=np.int64) & 1`, tương đương toán học chính xác với máy trạng thái khởi tạo `-A` đảo mức khi gặp `1`.
- **Manchester (IEEE 802.3):** Nửa đầu `first_half = np.where(padded_bits == 0, A, -A)`, ghi xen kẽ vào `levels[0::2]` và `-first_half` vào `levels[1::2]`.
- **Differential Manchester:** Vì nửa sau $e_k$ chỉ đổi dấu so với $e_{k-1}$ khi $b_k = 1$ (còn khi $b_k = 0$ thì đảo ở đầu bit rồi đảo lại ở giữa bit nên $e_k = e_{k-1}$), hàm tính `end_parity = np.cumsum(padded_bits, dtype=np.int64) & 1`, đặt `levels[1::2] = second_half` và `levels[0::2] = -second_half`.
- **2B1Q:** Định hình `(-1, 2)`, ghép chỉ số `(b0 << 1) | b1` và tra bảng `lut = [-3A, -A, +3A, +A]`.
- **MLT-3:** `state_idx = np.cumsum(padded_bits, dtype=np.int64) & 3` tra trực tiếp chu trình `[0, +A, 0, -A]`.
- **8B6T:** `load_8b6t_codebook()` (cache `@functools.lru_cache(maxsize=1)`) đọc `linecoding/data/codebook_8b6t.csv` qua `importlib.resources` và xác thực toàn bộ 256 khóa `00..FF`, trọng số chuẩn tắc $\in \{0, +1\}$, cùng tính duy nhất của toàn bộ `378` từ mã phát hợp lệ. Thuật toán running disparity `D ∈ {0, 1}` vector hóa như sau:

```python
octets = padded_bits.reshape(-1, 8).astype(np.int64, copy=False)
byte_indices = octets @ _MSB_OCTET_WEIGHTS
canonical = codebook[byte_indices]  # shape (num_groups, 6)
group_weights = np.sum(canonical, axis=1, dtype=np.int64)
positive_occurrence = np.cumsum(group_weights, dtype=np.int64)
negate_mask = (group_weights == 1) & ((positive_occurrence & 1) == 0)
group_scales = np.where(negate_mask, -amplitude_v, amplitude_v)
return (canonical.astype(np.float64) * group_scales[:, None]).reshape(-1)
```

### 2.4. `waveform.py` — Xây dựng dạng sóng và kiểm soát ngân sách bộ nhớ
`encode(bits, scheme, *, bit_rate, amplitude_v, samples_per_bit, pad_to_bits=None)` kiểm tra hợp lệ `pad_to_bits % spec.group_bits == 0`, gọi `pad_bits_right` một lần duy nhất, sau đó gọi `validate_sample_budget(padded_bits.size, spb)` kiểm tra $N \le 600{,}000$ **trước khi cấp phát** mảng dạng sóng. `build_waveform` dựng `samples_v = np.repeat(levels_v, sps)` và `time_s = np.arange(N, dtype=np.float64) / Fs` trong thời gian và bộ nhớ $O(N)$.

### 2.5. `spectrum.py` — FFT một phía, Periodogram PSD và DC Metrics
- `_onesided_factors(n_samples, n_bins)` gán hệ số $c[0] = 1$, $c[-1] = 1$ nếu $N$ chẵn, và $c[k] = 2$ cho các bin dương ghép cặp ($N = 1 \Rightarrow c = [1]$).
- `amplitude_spectrum(samples, fs)`: dùng `np.fft.rfftfreq(n, d=1.0/fs)` và `c * np.abs(np.fft.rfft(x)) / n`. Độ phức tạp $O(N \log N)$ thời gian, $O(N)$ bộ nhớ.
- `periodogram(samples, fs, window="boxcar")`: hỗ trợ `boxcar`, `hann` tuần hoàn (`0.5 - 0.5*cos(2*pi*n/N)`) hoặc mảng cửa sổ thực tùy chọn (từ chối `complexfloating`, `bool`, `NaN`/`Inf`, hoặc $\sum w^2 \le 0$). Tính `c * (np.abs(np.fft.rfft(x * w)) ** 2) / (fs * sum(w**2))`, không khử trung bình mặc định để bảo toàn công suất DC.
- `dc_metrics(samples, threshold=0.01)`: luôn tính trên tín hiệu chưa nhân cửa sổ; bảo vệ nhánh `total_power_v2 == 0` để tránh cảnh báo chia cho 0; kẹp sai số làm tròn `dc_fraction` vào `[0.0, 1.0]` và đánh giá so sánh chặt `dc_fraction > threshold`.

### 2.6. `channel.py` — Quét khối RC $O(N)$ và Số học hữu tỷ chính xác cho xung nhịp

#### a) Trôi đường nền RC (`simulate_baseline` & `_compute_rc_baseline`)
Tính chính xác $\alpha = e^{-1/(F_s\tau)}$ và $\beta = -\text{expm1}(-1/(F_s\tau))$ (dùng `math.expm1` tránh mất chữ số có nghĩa khi $1/(F_s\tau)$ rất nhỏ). Với $N > 256$, thay vì vòng lặp Python $N$ bước chậm chạp, `_compute_rc_baseline` chia mảng thành các khối 256 mẫu, quét vector hóa song song bên trong các khối trước rồi lan truyền giá trị nhớ (*inter-block carry*) qua tối đa $\lceil 600{,}000 / 256 \rceil = 2{,}344$ bước vô hướng, sau đó cộng ngược `carry_in[:, None] * alpha**[1..256]`. Độ phức tạp vẫn là $O(N)$ thời gian và bộ nhớ nhưng nhanh hơn hàng chục lần trong Python và khớp nghiệm tuần tự trực tiếp đến $10^{-12}$.

#### b) Lấy mẫu xung nhịp bằng số học hữu tỷ chính xác (`_exact_clock_sample_positions`)
Để loại bỏ hoàn toàn sai số làm tròn dấu phẩy động tại các biên nguyên khi chỉ số $j$ lớn (đã phát hiện và khắc phục trong kiểm toán `AUD-02`), hàm biểu diễn `ppm` và `phase` bằng `fractions.Fraction(str(...))`:

```python
eps_frac = Fraction(str(ppm_val)) / 1_000_000
rate_frac = 1 + eps_frac
a_frac = Fraction(sps, 1) / rate_frac
b_frac = Fraction(sps, 2) / rate_frac + Fraction(str(phase_val)) * sps
q = math.lcm(a_frac.denominator, b_frac.denominator)
p_a = a_frac.numerator * (q // a_frac.denominator)
p_b = b_frac.numerator * (q // b_frac.denominator)
```

Mọi điểm lấy mẫu có tọa độ mẫu chính xác $u_j = t_j F_s = (p_a \cdot j + p_b) / q$. Điều kiện hợp lệ $0 \le p_a j + p_b < N q$ và phép lấy phần nguyên `// q` được thực hiện hoàn toàn bằng số nguyên (vector hóa `int64` khi biên độ $< 2^{62}$, tự động dự phòng sang `int` độ chính xác tùy ý khi mẫu số rất lớn). Từ đồng nhất thức $\lfloor (t_j F_s) / N_{\text{sps}} \rfloor = \lfloor t_j F_s \rfloor \mathbin{//} N_{\text{sps}}$, chỉ số trượt ô `actual_interval = valid_idx // sps_int` nhất quán 100% với mẫu điện áp thực sự đọc được. Lượng tử hóa về mức hợp lệ gần nhất dùng `np.searchsorted(midpoints, valid_samples, side="left")` để trường hợp hòa điểm luôn chọn mức điện áp thấp hơn một cách tất định. Độ phức tạp $O(M)$ với $M$ là số mức phát.

### 2.7. `plots.py` và `ui.py` — Trực quan hóa thuần Matplotlib & Xuất CSV theo yêu cầu
- **Matplotlib không trạng thái toàn cục:** Mọi hàm trong `plots.py` khởi tạo trực tiếp `Figure(...)` (không dùng `plt.figure()`), chỉ thêm điểm kết thúc phải `s1 / Fs` lên mảng tọa độ vẽ `ax.step(..., where="post")` mà không sửa đổi mảng phân tích. Sàn vẽ logarit PSD `_PSD_DB_FLOOR_V2_HZ = 1e-15` chỉ áp dụng trên bản sao hiển thị.
- **Vòng đời figure trong Streamlit:** `_render_figure(fig)` luôn gọi `st.pyplot(fig)` trong khối `try` và `plt.close(fig)` trong `finally` để chống rò rỉ bộ nhớ.
- **Xuất CSV theo yêu cầu (Lazy CSV Export):** Trong Tab 5 của `ui.py`, `signal_to_csv_bytes` chỉ được gọi khi người dùng nhấn nút `"Chuẩn bị tệp CSV"`, lưu duy nhất 1 bộ đệm `(prepared_csv_config, prepared_csv_bytes)` trong `st.session_state` và tự động hủy khi cấu hình `SimulationConfig` thay đổi hoặc đầu vào không hợp lệ. Ảnh PNG (`150 DPI`) kết xuất trực tiếp vào `io.BytesIO()` chỉ khi bật hộp kiểm `enable_png_export`.

---

## 3. Chiến lược kiểm thử hồi quy (`tests/`)

Toàn bộ 10 tệp kiểm thử trong `tests/` thiết lập backend `Agg` headless trong `conftest.py` và kiểm chứng 207 ca kiểm thử tự động bao phủ:
1. **Vector biết trước tính tay:** kiểm tra chính xác đầu ra của 7 mã, bộ đệm `2B1Q`/`8B6T`, không rò rỉ trạng thái giữa các lần gọi và tính bất biến đầu vào.
2. **Xác thực bảng mã 8B6T (`test_codebook.py`):** đối chiếu SHA-256 tệp CSV, 256 mục, phân bố trọng số `134/122`, `378` từ mã hợp lệ không xung đột, và running disparity $D \in \{0, 1\}$.
3. **Bất biến toán học & Oracle độc lập:** định lý Parseval sai số $< 10^{-11}$, đối chiếu `scipy.signal.periodogram(..., detrend=False, scaling='density')`, nghiệm giải tích RC $A\alpha^{n+1}$, và đối chiếu `simulate_clock` với oracle `Fraction`.
4. **Tích hợp giao diện (`test_app.py`):** 12 ca `streamlit.testing.v1.AppTest` xác minh khởi động, chuyển đổi 7 mã, xóa trạng thái cũ khi lỗi, so sánh đa mã và vòng đời lazy CSV.
