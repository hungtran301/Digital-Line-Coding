# KẾT QUẢ THỰC NGHIỆM TÁI LẬP (`EXPERIMENTS.md`)

Tài liệu này tổng hợp kết quả thực nghiệm đo được trực tiếp từ mã nguồn thực tế của hệ thống **Digital Line Coding & Signal Visualizer** thông qua tập lệnh tái lập độc lập [`scripts/generate_experiments.py`](../scripts/generate_experiments.py) (chạy không cần khởi động Streamlit, seed cố định `42`). Mọi đồ thị và bảng số liệu dưới đây đều xuất tự động vào thư mục `docs/assets/`.

---

## Môi trường thực nghiệm chung

Thông tin môi trường ghi nhận tự động trong [`exp09_environment.json`](assets/experiments/exp09_environment.json):

- **Hệ điều hành:** `Windows-11-10.0.22000-SP0` (`AMD64`)
- **Bộ xử lý:** `Intel64 Family 6 Model 141 Stepping 1, GenuineIntel`
- **Python:** `3.12.10` (môi trường ảo `.venv`)
- **Thư viện chính:** `NumPy 2.5.5`, `Matplotlib 3.11.2`, `Pandas 2.3.3`, `Streamlit 1.68.0`, `SciPy 1.18.1`, `pytest 9.2.0`, `Ruff 0.17.6`
- **Cấu hình chuẩn chung:** $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$ ($F_s = 60{,}000\,\text{Hz}$), `seed = 42`.

---

## EXP-01 — So sánh dạng sóng miền thời gian của 7 kỹ thuật mã hóa

1. **Mục tiêu:** Đối chiếu trực quan và định lượng dạng sóng bậc thang, tốc độ symbol/chip, tập mức điện áp, công suất trung bình và số lần chuyển mức của cả 7 kỹ thuật mã hóa trên cùng một chuỗi bit đầu vào.
2. **Cấu hình thực nghiệm:** Chuỗi 16 bit `1011001001101001` (chia hết cho 8 nên `pad_count = 0` với mọi mã), $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, $F_s = 60{,}000\,\text{Hz}$, $N = 960$ mẫu, thời lượng quan sát chung $16.00\,\text{ms}$.
3. **Phương pháp:** Gọi `encode()` cho cả 7 mã trong `LineCodingScheme`, ghi nhận các thuộc tính từ `EncodedSignal` và `dc_metrics()`, vẽ 7 đồ thị bước `step(..., where="post")` chung trục thời gian.
4. **Kết quả đo thực tế:** Nguồn dữ liệu [`exp01_waveforms_summary.csv`](assets/experiments/exp01_waveforms_summary.csv).

| Mã đường truyền | Số mức $M$ | Mẫu / mức (`sps`) | Tốc độ $R_s$ (baud) | $T_s$ (ms) | Biên độ min/max (V) | Trung bình DC (V) | Công suất $P$ (V²) | Số chuyển mức | Chuyển mức / bit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NRZ-L | 16 | 60 | 1000.00 | 1.0000 | -1.00 / +1.00 | +0.000000 | 1.000000 | 10 | 0.6250 |
| NRZ-I | 16 | 60 | 1000.00 | 1.0000 | -1.00 / +1.00 | +0.125000 | 1.000000 | 7 | 0.4375 |
| Manchester | 32 | 30 | 2000.00 | 0.5000 | -1.00 / +1.00 | +0.000000 | 1.000000 | 21 | 1.3125 |
| Differential Manchester | 32 | 30 | 2000.00 | 0.5000 | -1.00 / +1.00 | +0.000000 | 1.000000 | 24 | 1.5000 |
| 2B1Q | 8 | 120 | 500.00 | 2.0000 | -3.00 / +3.00 | +1.000000 | 6.000000 | 6 | 0.3750 |
| 8B6T | 12 | 80 | 750.00 | 1.3333 | -1.00 / +1.00 | +0.083333 | 0.583333 | 8 | 0.5000 |
| MLT-3 | 16 | 60 | 1000.00 | 1.0000 | -1.00 / +1.00 | -0.187500 | 0.562500 | 7 | 0.4375 |

5. **Đồ thị kết quả:**

![EXP-01: So sánh dạng sóng 7 kỹ thuật mã hóa trên chuỗi 16 bit](assets/waveforms/exp01_waveforms_16bit.png)

6. **Phân tích khoa học:** Trên cùng thời lượng $16\,\text{ms}$, `Manchester` và `Differential Manchester` phát 32 chip ($R_s = 2000\,\text{baud}$, mật độ chuyển mức cao nhất $1.3125$ và $1.5000$ chuyển mức/bit), `2B1Q` giảm tốc độ ký hiệu còn $500\,\text{baud}$ nhưng công suất trung bình đạt $6.0\,\text{V}^2$ do dùng 4 mức $\pm 1, \pm 3\,\text{V}$, còn `8B6T` ($750\,\text{baud}$) và `MLT-3` ($1000\,\text{baud}$) có công suất thấp hơn ($0.583$ và $0.5625\,\text{V}^2$) nhờ tồn tại mức $0\,\text{V}$.
7. **Giới hạn:** Chuỗi 16 bit có thời lượng ngắn nên giá trị trung bình DC và công suất của từng mã phụ thuộc mạnh vào mẫu bit cụ thể (ví dụ `NRZ-L` có đúng 8 bit `0` và 8 bit `1` nên DC bằng `0`, nhưng `8B6T` kết thúc ở trạng thái $D = 1$ nên còn dư $+0.0833\,\text{V}$).

---

## EXP-02 — So sánh phổ biên độ FFT một phía

1. **Mục tiêu:** Quan sát phổ biên độ một phía (đơn vị $\text{V}$) của cả 7 mã trên cùng bản ghi hữu hạn 16 bit, xác định vạch DC và tần số điều hòa nổi trội.
2. **Cấu hình thực nghiệm:** Giống EXP-01 (`1011001001101001`, $N = 960$, $F_s = 60{,}000\,\text{Hz}$, độ phân giải $\Delta f = F_s / N = 62.5\,\text{Hz}$).
3. **Phương pháp:** Gọi `amplitude_spectrum(sig)` không nhân cửa sổ, không zero-padding ngầm; ghi nhận biên độ tại $f = 0$ và đỉnh khác DC lớn nhất trong dải $0..4 R_b$.
4. **Kết quả đo thực tế:** Nguồn dữ liệu [`exp02_fft_summary.csv`](assets/experiments/exp02_fft_summary.csv).

| Mã đường truyền | $\Delta f$ (Hz) | Biên độ DC $f=0$ (V) | Tần số đỉnh khác DC (Hz) | $f_{\text{đỉnh}} / R_b$ | Biên độ đỉnh (V) |
|---|---:|---:|---:|---:|---:|
| NRZ-L | 62.5000 | 0.000000 | 312.50 | 0.3125 | 1.002733 |
| NRZ-I | 62.5000 | 0.125000 | 250.00 | 0.2500 | 0.811557 |
| Manchester | 62.5000 | 0.000000 | 687.50 | 0.6875 | 0.852865 |
| Differential Manchester | 62.5000 | 0.000000 | 750.00 | 0.7500 | 0.653240 |
| 2B1Q | 62.5000 | 1.000000 | 187.50 | 0.1875 | 2.173591 |
| 8B6T | 62.5000 | 0.083333 | 125.00 | 0.1250 | 0.693745 |
| MLT-3 | 62.5000 | 0.187500 | 125.00 | 0.1250 | 0.882246 |

5. **Đồ thị kết quả:**

![EXP-02: Phổ biên độ FFT một phía của 7 kỹ thuật mã hóa (16 bit)](assets/spectra/exp02_fft_16bit.png)

6. **Phân tích khoa học:** Biên độ bin $f = 0$ khớp chính xác $|\text{mean\_v}|$ từ EXP-01 (ví dụ `2B1Q` có vạch DC $1.000\,\text{V}$, `Manchester` và `Diff Manchester` bằng $0.000\,\text{V}$). Năng lượng của `2B1Q`, `8B6T`, `MLT-3` tập trung mạnh ở vùng tần số thấp ($0.125..0.1875\,R_b$), trong khi `Manchester` và `Diff Manchester` đẩy đỉnh năng lượng lên vùng $0.6875..0.75\,R_b$ và trải rộng quá $2 R_b$.
7. **Giới hạn:** Bản ghi 16 bit cho độ phân giải khá thô ($\Delta f = 62.5\,\text{Hz}$); phổ biên độ rời rạc phản ánh khai triển tuần hoàn của đúng chuỗi 16 bit này, có hiệu ứng rò rỉ biên hữu hạn.

---

## EXP-03 — So sánh mật độ phổ công suất (Periodogram PSD) trên chuỗi ngẫu nhiên 4096 bit

1. **Mục tiêu:** Ước lượng phân bố công suất theo tần số của 7 mã trên bản ghi dài, kiểm chứng định lý Parseval cho cả hai cửa sổ `boxcar` và `hann`, đồng thời ước lượng băng thông chiếm dụng 90% công suất (`BW90`).
2. **Cấu hình thực nghiệm:** Chuỗi ngẫu nhiên `generate_bits("random", 4096, seed=42)`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, $F_s = 60{,}000\,\text{Hz}$, $N = 245{,}760$ mẫu, $\Delta f = 0.244141\,\text{Hz}$.
3. **Phương pháp:** Gọi `periodogram(sig, window=win)` với `boxcar` và `hann`; tính tích phân Parseval $\sum_k P_{xx}[k]\Delta f$ và đối chiếu với công suất trung bình có trọng số cửa sổ $P_w = \sum_{n=0}^{N-1} (x[n]w[n])^2 / \sum_{n=0}^{N-1} w^2[n]$ (bằng công suất trung bình chưa cửa sổ khi `boxcar`, và có trọng số $w^2[n]$ khi `hann`); tính $\text{BW}_{90\%}$ là tần số nhỏ nhất tại đó tích phân tích lũy $\sum_{f_k \le f} P_{xx}[k]\Delta f$ trên Periodogram chưa làm mượt đạt $90\%$ tổng công suất tích phân.
4. **Kết quả đo thực tế (trích bảng cửa sổ `boxcar` và `hann` từ [`exp03_psd_summary.csv`](assets/experiments/exp03_psd_summary.csv)):**

| Mã đường truyền | Cửa sổ | PSD tại DC ($\text{V}^2/\text{Hz}$) | Tích phân Parseval ($\text{V}^2$) | Công suất kỳ vọng ($\text{V}^2$) | Sai số tương đối Parseval | $\text{BW}_{90\%} / R_b$ |
|---|---|---:|---:|---:|---:|---:|
| NRZ-L | boxcar | `3.164e-04` | 1.00000000 | 1.00000000 | `2.220e-16` | 0.8320 |
| NRZ-L | hann | `4.837e-05` | 1.00000000 | 1.00000000 | `0.000e+00` | 0.8235 |
| NRZ-I | boxcar | `7.910e-05` | 1.00000000 | 1.00000000 | `2.220e-16` | 0.8337 |
| Manchester | boxcar | `0.000e+00` | 1.00000000 | 1.00000000 | `0.000e+00` | 3.0398 |
| Differential Manchester | boxcar | `0.000e+00` | 1.00000000 | 1.00000000 | `2.220e-16` | 3.0391 |
| 2B1Q | boxcar | `6.250e-03` | 4.99609375 | 4.99609375 | `1.778e-16` | 0.4214 |
| 8B6T | boxcar | `0.000e+00` | 0.64062500 | 0.64062500 | `1.733e-16` | 0.9756 |
| MLT-3 | boxcar | `1.978e-05` | 0.49780273 | 0.49780273 | `1.115e-16` | 0.4958 |

5. **Đồ thị kết quả:**

![EXP-03: So sánh PSD của 7 mã trên chuỗi ngẫu nhiên 4096 bit (Boxcar)](assets/spectra/exp03_psd_random_4096_boxcar.png)

![EXP-03b: Đối chiếu cửa sổ Boxcar và Hann trên NRZ-L và Manchester](assets/spectra/exp03_psd_hann_vs_boxcar.png)

6. **Phân tích khoa học:** Định lý Parseval (theo công suất trung bình có trọng số cửa sổ $P_w$) được thỏa mãn tới độ chính xác dấu phẩy động máy (`<= 4.44e-16`) trên toàn bộ 14 tổ hợp mã × cửa sổ. Băng thông 90% công suất (đo trên bản ghi 4096 bit `seed=42`, cửa sổ `boxcar`) cho thấy rõ ưu thế nén phổ của `2B1Q` ($0.421\,R_b$) và `MLT-3` ($0.496\,R_b$), tiếp đến là nhóm `NRZ` ($\approx 0.83\,R_b$) và `8B6T` ($0.976\,R_b$), trong khi `Manchester` và `Diff Manchester` cần băng thông rộng nhất ($\approx 3.04\,R_b$). Tại $f = 0$, `Manchester`, `Diff Manchester` và `8B6T` đo được `0.000 V²/Hz` (với `boxcar` trên chuỗi thử nghiệm 4096 bit này).
7. **Giới hạn:** Periodogram trên một bản ghi hữu hạn 4096 bit **không phải** mật độ phổ công suất kỳ vọng lý thuyết (*ensemble PSD*); để dễ quan sát các đường cong chồng lấn trên đồ thị, đường vẽ được lấy trung bình trượt theo từng khối 64 bin từ Periodogram thực đo, trong khi toàn bộ bảng số liệu và kiểm chứng Parseval tính trên mảng Periodogram nguyên bản chưa làm mượt.

---

## EXP-04 — Phân tích thành phần một chiều (DC Component Analysis)

1. **Mục tiêu:** Đánh giá khả năng cân bằng DC của 7 mã trên 4 mẫu chuỗi bit đại diện: toàn `0`, toàn `1`, xen kẽ `0101...`, và ngẫu nhiên (`seed=42`).
2. **Cấu hình thực nghiệm:** Độ dài $256$ bit, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, ngưỡng phát hiện DC $\theta = 0.01$ ($1\%$).
3. **Phương pháp:** Gọi `dc_metrics(sig, threshold=0.01)` trên đủ $4 \times 7 = 28$ cấu hình.
4. **Kết quả đo thực tế:** Nguồn dữ liệu [`exp04_dc_analysis.csv`](assets/experiments/exp04_dc_analysis.csv).

| Mã đường truyền | Toàn `0` (`mean` / `%DC`) | Toàn `1` (`mean` / `%DC`) | Xen kẽ `01` (`mean` / `%DC`) | Ngẫu nhiên 256b (`mean` / `%DC`) |
|---|---|---|---|---|
| NRZ-L | `-1.000 V` / **100.00%** (Có) | `+1.000 V` / **100.00%** (Có) | `+0.000 V` / 0.00% | `+0.039 V` / 0.15% |
| NRZ-I | `-1.000 V` / **100.00%** (Có) | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.039 V` / 0.15% |
| Manchester | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| Differential Manchester | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| 2B1Q | `-3.000 V` / **100.00%** (Có) | `+1.000 V` / **100.00%** (Có) | `-1.000 V` / **100.00%** (Có) | `-0.141 V` / 0.42% |
| 8B6T | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| MLT-3 | `+0.000 V` / 0.00% (`P=0`) | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.027 V` / 0.14% |

5. **Đồ thị kết quả:**

![EXP-04: Tỷ phần công suất DC của 7 mã trên 4 loại chuỗi bit](assets/experiments/exp04_dc_analysis.png)

6. **Phân tích khoa học:** Trên bốn cấu hình 256 bit thử nghiệm này, ba mã `Manchester`, `Differential Manchester` và `8B6T` đều đo được tỷ phần DC bằng `0.00%`. Lưu ý sự khác biệt bản chất: `Manchester` và `Differential Manchester` luôn cân bằng đúng `0` trên từng chu kỳ bit nên có DC bằng `0.00%` cho mọi chuỗi hữu hạn, còn `8B6T` chỉ bảo đảm *running disparity* tại biên khối bị chặn trong $\{0, 1\}$ (giá trị `0.00%` ở đây đạt được vì cả 4 mẫu thử 256 bit đều có số khối trọng số $+1$ chẵn nên kết thúc ở $D = 0$; chuỗi hữu hạn kết thúc ở $D = 1$ sẽ có DC dư nhỏ $\le A / M_{\text{symbol}}$ như đã thấy ở EXP-01). Điểm đặc biệt đáng chú ý ở `2B1Q`: ngay cả chuỗi xen kẽ `0101...` cũng sinh **100% công suất DC** (`-1.000 V`) vì mỗi cặp `01` đều ánh xạ cố định vào `-A`. Với `MLT-3` trên chuỗi toàn `0`, tín hiệu giữ nguyên mức khởi tạo `0 V` ($P_{\text{total}} = 0\,\text{V}^2$), hệ thống xử lý an toàn không chia cho 0 và báo `has_dc = False`.
7. **Giới hạn:** Trên chuỗi ngẫu nhiên 256 bit (`seed=42`), chênh lệch hữu hạn tạo ra DC nhỏ (`0.14%..0.42%`, dưới ngưỡng 1%) cho `NRZ-L`, `NRZ-I`, `2B1Q`, `MLT-3` — điều này không đồng nghĩa các mã đó cân bằng DC cố hữu.

---

## EXP-05 — Đặc tính chuyển mức và hàm ý khôi phục xung nhịp

1. **Mục tiêu:** Đo mật độ chuyển mức (`transitions_per_bit`) và độ dài đoạn điện áp không đổi cực đại (`max_constant_duration_ms`) trên các chuỗi lặp dài, chuỗi xen kẽ và chuỗi ngẫu nhiên.
2. **Cấu hình thực nghiệm:** 5 mẫu chuỗi độ dài $256$ bit (`all_zeros`, `all_ones`, `long_runs` với $L=16$, `alternating`, `random` `seed=42`), $R_b = 1000\,\text{bit/s}$.
3. **Phương pháp:** Trích `transitions_count`, `transitions_per_bit` từ `EncodedSignal` và tính chuỗi mức hằng liên tiếp dài nhất.
4. **Kết quả đo thực tế (trích từ [`exp05_transitions.csv`](assets/experiments/exp05_transitions.csv)):**

| Mã đường truyền | Toàn `0` (chuyển/bit \| max hằng) | Toàn `1` (chuyển/bit \| max hằng) | Long Runs $L=16$ (chuyển/bit \| max hằng) | Xen kẽ `01` (chuyển/bit \| max hằng) | Ngẫu nhiên 256b (chuyển/bit \| max hằng) |
|---|---|---|---|---|---|
| NRZ-L | 0.0000 \| 256.0 ms | 0.0000 \| 256.0 ms | 0.0586 \| 16.0 ms | 0.9961 \| 1.0 ms | 0.4375 \| 11.0 ms |
| NRZ-I | 0.0000 \| 256.0 ms | 0.9961 \| 1.0 ms | 0.5000 \| 17.0 ms | 0.5000 \| 2.0 ms | 0.5156 \| 12.0 ms |
| Manchester | **1.9961** \| **0.5 ms** | **1.9961** \| **0.5 ms** | **1.9375** \| **1.0 ms** | 1.0000 \| 1.0 ms | **1.5586** \| **1.0 ms** |
| Diff Manchester | **1.9961** \| **0.5 ms** | 1.0000 \| 1.0 ms | 1.4961 \| 1.0 ms | **1.4961** \| 1.0 ms | 1.4805 \| 1.0 ms |
| 2B1Q | 0.0000 \| 256.0 ms | 0.0000 \| 256.0 ms | 0.0586 \| 16.0 ms | 0.0000 \| 256.0 ms | 0.3359 \| 10.0 ms |
| 8B6T | 0.6211 \| 2.667 ms | 0.6211 \| 2.667 ms | 0.6211 \| 2.667 ms | 0.3750 \| 5.333 ms | 0.5352 \| 6.667 ms |
| MLT-3 | 0.0000 \| 256.0 ms | 0.9961 \| 1.0 ms | 0.5000 \| 17.0 ms | 0.5000 \| 2.0 ms | 0.5156 \| 12.0 ms |

5. **Đồ thị kết quả:**

![EXP-05: Mật độ chuyển mức của 7 kỹ thuật mã hóa trên 5 mẫu chuỗi bit](assets/experiments/exp05_transitions.png)

6. **Phân tích khoa học:** `Manchester` và `Differential Manchester` luôn giới hạn đoạn không chuyển mức tối đa chỉ bằng $1.0\,\text{ms}$ ($= T_b$) trên mọi chuỗi đầu vào, đảm bảo điều kiện lý tưởng cho mạch khôi phục xung nhịp thực tế (CDR/PLL). `8B6T` cũng đảm bảo luôn có chuyển mức (tối đa $2.667\,\text{ms}$ trên toàn `0`/toàn `1` và $6.667\,\text{ms}$ trên chuỗi ngẫu nhiên). Ngược lại, `NRZ-L`, `NRZ-I`, `2B1Q` và `MLT-3` có thể rơi vào trạng thái `0` chuyển mức suốt toàn bộ bản ghi $256\,\text{ms}$ trên các chuỗi lặp bất lợi.
7. **Giới hạn:** Mật độ chuyển mức là chỉ báo cần thiết để phân tích tiềm năng tự đồng bộ; mô phỏng vòng hở của hệ thống trong EXP-07 **không** triển khai mạch khôi phục xung nhịp (PLL/CDR) thực sự.

---

## EXP-06 — Mô phỏng trôi đường nền RC (Baseline Wandering)

1. **Mục tiêu:** Khảo sát ảnh hưởng của hằng số thời gian ghép xoay chiều $\tau / T_b$ và sự khác biệt giữa các kỹ thuật mã hóa trên chuỗi bit lặp dài.
2. **Cấu hình thực nghiệm:** Hai chuỗi thử nghiệm 64 bit: `long_runs_32x2` (32 bit `0` nối tiếp 32 bit `1`) và `all_ones_64` (64 bit `1`), $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, quét $\tau / T_b \in \{2.0, 8.0, 32.0\}$.
3. **Phương pháp:** Gọi `simulate_baseline(sig, tau_over_tb=...)` đo $\max |b(t)|$, $b(T)$, $\min y(t)$ và $\max y(t)$.
4. **Kết quả đo thực tế (trích từ [`exp06_baseline_summary.csv`](assets/experiments/exp06_baseline_summary.csv)):**

| Mẫu chuỗi | Mã | $\tau / T_b$ | $\tau$ (ms) | $\max |b(t)|$ (V) | $b(T)$ (V) | $\min y(t)$ (V) | $\max y(t)$ (V) |
|---|---|---:|---:|---:|---:|---:|---:|
| `long_runs_32x2` | NRZ-L | 2.0 | 2.0 | 1.000000 | +1.000000 | -0.991701 | +1.983402 |
| `long_runs_32x2` | NRZ-L | 8.0 | 8.0 | 0.981684 | +0.963704 | -0.997919 | +1.977560 |
| `long_runs_32x2` | NRZ-L | 32.0 | 32.0 | 0.632121 | +0.399576 | -0.999479 | +1.631271 |
| `all_ones_64` | NRZ-L | 8.0 | 8.0 | **0.999665** | **+0.999665** | +0.000335 | +0.997919 |
| `all_ones_64` | Manchester | 8.0 | 8.0 | **0.060587** | **+0.031229** | -1.029082 | +1.058380 |
| `all_ones_64` | 8B6T | 8.0 | 8.0 | **0.153518** | **-0.061100** | -1.127599 | +1.083855 |
| `all_ones_64` | MLT-3 | 8.0 | 8.0 | **0.117503** | **-0.058276** | -1.101399 | +1.056061 |

5. **Đồ thị kết quả:**

![EXP-06a: Ảnh hưởng của τ/Tb đến trôi đường nền trên NRZ-L](assets/experiments/exp06_baseline_tau_sweep.png)

![EXP-06b: So sánh trôi đường nền RC giữa NRZ-L, Manchester, 8B6T và MLT-3](assets/experiments/exp06_baseline_scheme_comparison.png)

6. **Phân tích khoa học:** Trên `all_ones_64` tại $\tau / T_b = 8$, tín hiệu thu `NRZ-L` suy giảm mũ theo đúng công thức giải tích $y(T) = e^{-64/8} \approx 0.000335\,\text{V}$ (mất gần 100% biên độ), còn trên `long_runs_32x2` khi đảo từ 32 bit `0` sang 32 bit `1`, biên độ vọt lố (*overshoot*) lên tới $+1.978\,\text{V}$ rồi lại tụt nhanh về $0\,\text{V}$. Khi tăng $\tau / T_b$ từ `2` lên `32`, tốc độ suy giảm chậm đi rõ rệt ($\max |b|$ giảm từ `1.000 V` xuống `0.632 V`). Trong khi đó, `Manchester`, `8B6T` và `MLT-3` (trên chuỗi toàn `1`) giữ đường nền dao động rất nhỏ ($\max |b| \le 0.154\,\text{V}$).
7. **Giới hạn:** Mô hình sử dụng bộ lọc thông cao RC bậc nhất nhân quả rời rạc khởi tạo $b[-1] = 0\,\text{V}$, không mô phỏng đáp ứng biến áp lõi từ bão hòa hay bộ cân bằng khôi phục DC (*DC restorer*).

---

## EXP-07 — Mô phỏng lệch xung nhịp thu vòng hở (Clock Desynchronization)

1. **Mục tiêu:** Đánh giá ảnh hưởng của sai lệch tần số `ppm` (0, dương, âm), độ lệch pha ban đầu $\varphi$, nguồn tín hiệu (lý tưởng vs sau ghép RC) và làm rõ sự khác biệt giữa trượt ô thời gian (`slips`) với sai khác mức quyết định (`mismatch`).
2. **Cấu hình thực nghiệm:** Chuỗi 128 bit (`alternating`, `all_ones`, `random` `seed=42`) và 64 bit (`long_runs`), $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, quét `ppm ∈ {0, ±10000, ±30000}`, `phase ∈ {-0.25, 0, +0.25}`.
3. **Phương pháp:** Gọi `simulate_clock(sig, ppm=..., phase=..., received=...)` sử dụng số học hữu tỷ `Fraction`.
4. **Kết quả đo thực tế (trích từ [`exp07_clock_summary.csv`](assets/experiments/exp07_clock_summary.csv)):**

| Mã | Chuỗi | Nguồn | `ppm` | Pha ($T_s$) | $M$ | Hợp lệ / Ngoài miền | `Slips` | `Mismatch` (%) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| NRZ-L | `alternating_128` | ideal | 0 | 0 | 128 | 128 / 0 | 0 | 0 (0.00%) |
| NRZ-L | `alternating_128` | ideal | +10000 | 0 | 128 | 128 / 0 | 77 | 77 (60.16%) |
| NRZ-L | `alternating_128` | ideal | -10000 | 0 | 128 | 127 / **1** | 78 | 78 (61.42%) |
| NRZ-L | `alternating_128` | ideal | +30000 | 0 | 128 | 128 / 0 | 111 | 69 (53.91%) |
| NRZ-L | `alternating_128` | ideal | -30000 | 0 | 128 | 124 / **4** | 108 | 64 (51.61%) |
| NRZ-L | `alternating_128` | ideal | +10000 | +0.25 | 128 | 128 / 0 | 52 | 52 (40.62%) |
| NRZ-L | `all_ones_128` | ideal | +30000 | 0 | 128 | 128 / 0 | **111** | **0 (0.00%)** |
| NRZ-L | `all_ones_128` | ideal | -30000 | 0 | 128 | 124 / **4** | **108** | **0 (0.00%)** |
| Manchester | `random_128` | ideal | +10000 | 0 | 256 | 256 / 0 | 205 | 112 (43.75%) |
| 2B1Q | `random_128` | ideal | +10000 | 0 | 64 | 64 / 0 | 13 | 8 (12.50%) |
| 8B6T | `random_128` | ideal | +10000 | 0 | 96 | 96 / 0 | 45 | 37 (38.54%) |

5. **Đồ thị kết quả:**

![EXP-07a: Lấy mẫu vòng hở tại 0, +30000 và -30000 ppm](assets/experiments/exp07_clock_desync_waveforms.png)

![EXP-07b: So sánh tỷ lệ trượt ô và sai khác mức quyết định theo ppm](assets/experiments/exp07_clock_ppm_sweep.png)

6. **Phân tích khoa học:** Khi `ppm > 0`, chu kỳ thu $T_r < T_s$ làm các điểm lấy mẫu co vào trong cửa sổ $[0, T_{\text{obs}})$ nên `invalid_count = 0`; ngược lại khi `ppm < 0` ($T_r > T_s$), các mẫu cuối trượt vượt quá $T_{\text{obs}}$ và được đánh dấu ngoài miền (`1` mẫu ở `-10000 ppm`, `4` mẫu ở `-30000 ppm`) mà không cắt ép. So sánh `alternating_128` với `all_ones_128` ở `+30000 ppm` chứng minh rõ: cả hai đều có đúng **`111` lần trượt ô**, nhưng `all_ones_128` có **`0` mismatch (`0.00%`)** vì mọi ô đều mang điện áp $+1\,\text{V}$. Ngoài ra, trên cùng chuỗi 128 bit ở `+10000 ppm`, `Manchester` có $M = 256$ chip nên tích lũy tới `205` slips, lớn hơn nhiều so với `2B1Q` ($M = 64$, `13` slips).
7. **Giới hạn:** Chỉ số `mismatch_rate` là tỷ lệ sai khác mức quyết định chip/symbol trong thử nghiệm vòng hở không có PLL/CDR, **tuyệt đối không phải** Bit Error Rate (BER) đầu-cuối của một bộ thu phát hoàn chỉnh.

---

## EXP-08 — Kiểm chứng mã hóa 8B6T, đệm bit và Running Disparity

1. **Mục tiêu:** Chứng minh tính đúng đắn của bảng mã chuẩn 256 mục IEEE 802.3 Annex 23A, cơ chế đệm 8 bit, đảo cực trên byte trọng số $+1$ lặp lại và tính bị chặn của running disparity $D \in \{0, 1\}$ trên chuỗi dài.
2. **Cấu hình thực nghiệm:** Bảng mã đóng gói `src/linecoding/data/codebook_8b6t.csv` (SHA-256 `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`), 4 octet lặp `0x40`, chuỗi 9 bit `101100101`, và chuỗi ngẫu nhiên 4096 bit (`512` octet, `seed=42`).
3. **Phương pháp:** Gọi `load_8b6t_codebook()`, `encode(..., "8B6T")`, `dc_metrics()`, theo dõi tổng trọng số khối và quỹ đạo running disparity.
4. **Kết quả đo thực tế:** Nguồn dữ liệu [`exp08_8b6t_summary.csv`](assets/experiments/exp08_8b6t_summary.csv).
   - Bảng mã chuẩn gồm đúng **134 từ mã trọng số 0** và **122 từ mã trọng số +1** (tổng 256 mục, 378 từ mã phát hợp lệ không xung đột).
   - Các vector chuẩn: `0x00 → [+1, -1, 0, 0, +1, -1]` (tổng `0`), `0x40 → [+1, 0, +1, 0, 0, -1]` (tổng `+1`), `0x80 → [+1, -1, +1, 0, 0, -1]` (tổng `0`), `0xFF → [+1, 0, -1, +1, 0, 0]` (tổng `+1`).
   - Lặp 4 lần byte `0x40`: nhóm 1 và 3 phát nguyên bản (`D: 0 → 1`), nhóm 2 và 4 tự động đảo dấu toàn bộ (`D: 1 → 0`), cho **DC mean = `+0.000000 V` (`0.0000%`)**.
   - Chuỗi 9 bit `101100101`: đệm phải `+7` bit `0` thành 16 bit (`0xB2, 0x80`), 12 mức tam phân, DC mean `+0.000000 V`.
   - Chuỗi ngẫu nhiên 4096 bit (512 octet, `seed=42`): running disparity tại mọi biên khối nằm chặt trong **`[0, 1]`**, tổng tích lũy nội khối nằm trong `[-2, +3]`, kết quả đo DC mean trên bản ghi thử nghiệm này là **`+0.000000 V` (`0.00000%`)** (do bản ghi kết thúc ở $D = 0$; tổng quát một chuỗi hữu hạn bất kỳ kết thúc ở $D = 1$ sẽ có DC dư nhỏ bị chặn bởi $A / M_{\text{symbol}}$).
5. **Đồ thị kết quả:**

![EXP-08: Đảo cực tự động và quỹ đạo Running Disparity của 8B6T](assets/experiments/exp08_8b6t_disparity.png)

6. **Phân tích khoa học:** Kết quả xác nhận thuật toán 8B6T vector hóa tuân thủ chính xác IEEE Std 802.3 Clause 23.2.1.2.1 và Annex 23A, khống chế tuyệt đối thành phần DC dài hạn ngay cả khi dữ liệu đầu vào lặp vô hạn một byte có trọng số dương.
7. **Giới hạn:** Chỉ mô phỏng ánh xạ dữ liệu 8B6T đơn luồng; không mô phỏng phân kênh 3 đôi dây xoắn (`TX_D1`, `BI_D3`, `BI_D4`) hay các từ mã điều khiển khung (`sosa`/`sosb`, `eop1..5`) của chuẩn 100BASE-T4 PHY đầy đủ.

---

## EXP-09 — Đánh giá hiệu năng thực thi (Performance Benchmark)

1. **Mục tiêu:** Đo thời gian thực thi trung vị tách biệt giữa lõi tính toán số, vẽ/xuất ảnh PNG và tuần tự hóa CSV theo quy mô số mẫu $N$.
2. **Cấu hình thực nghiệm:** Các kích thước `8`, `64`, `256`, `1024`, `4096` bit tại `SPB = 60` và tải cực đại `4096` bit tại `SPB = 120` ($N = 491{,}520$ mẫu) trên `8B6T` và `NRZ-L`; mỗi điểm chạy 1 lần làm nóng (*warmup*) và lấy trung vị của 5 lần lặp (`3` lần cho CSV tải lớn).
3. **Phương pháp:** Đo bằng `time.perf_counter()` trên `execute_simulation()`, cặp `plot_waveform` + `plot_spectrum` + `figure_to_png_bytes(dpi=150)`, và `signal_to_csv_bytes()`.
4. **Kết quả đo thực tế:** Nguồn dữ liệu [`exp09_performance.csv`](assets/experiments/exp09_performance.csv).

| Mã | Số bit | `SPB` | Số mẫu $N$ | Lõi tính toán trung vị (ms) | Vẽ 2 đồ thị + PNG (ms) | Xuất CSV trung vị (ms) | Kích thước CSV (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8B6T | 8 | 60 | 480 | **1.74** | 694.87 | 3.42 | 30.9 |
| 8B6T | 64 | 60 | 3,840 | **1.59** | 648.55 | 21.37 | 246.1 |
| 8B6T | 256 | 60 | 15,360 | **2.17** | 775.49 | 82.42 | 987.7 |
| 8B6T | 1024 | 60 | 61,440 | **8.34** | 797.81 | 315.91 | 3,957.7 |
| 8B6T | 4096 | 60 | 245,760 | **57.99** | 896.51 | 1,386.32 | 15,929.1 |
| 8B6T | 4096 | 120 | 491,520 | **120.07** | 903.81 | 2,913.99 | 32,091.9 |
| NRZ-L | 4096 | 120 | 491,520 | **122.76** | 793.97 | 2,619.36 | 31,807.3 |

5. **Đồ thị kết quả:**

![EXP-09: Hiệu năng lõi tính toán, xuất PNG và xuất CSV theo số mẫu N](assets/experiments/exp09_performance.png)

6. **Phân tích khoa học:** Toàn bộ lõi tính toán số (`execute_simulation`) tăng trưởng gần tuyến tính theo $N$ và ngay tại tải cực đại `491,520` mẫu chỉ mất **`120.07 ms`** (thấp hơn mục tiêu `< 2000 ms` hơn 16 lần). Thời gian dựng 2 đồ thị PNG gần như hằng số (`~650–904 ms`) nhờ giới hạn cửa sổ vẽ mặc định 64 bit. Ngược lại, tuần tự hóa CSV 491,520 dòng (`32.1 MiB`) mất `~2.91 s`, chứng minh tính đúng đắn của thiết kế **Lazy CSV Export** (chỉ tạo khi người dùng bấm nút chuẩn bị).
7. **Giới hạn:** Thời gian đo phụ thuộc vào phần cứng, tải nền hệ điều hành và không được coi là tiêu chuẩn kiểm thử đúng/sai logic.

---

## EXP-10 — Kiểm chứng phần mềm và chất lượng mã nguồn

1. **Mục tiêu:** Xác nhận toàn bộ 207 ca kiểm thử hồi quy, chất lượng mã nguồn tĩnh (Ruff) và tính toàn vẹn phụ thuộc gói sau khi hoàn thiện bộ tài liệu và thực nghiệm.
2. **Cấu hình thực nghiệm:** Chạy trực tiếp từ thư mục gốc bằng `.venv\Scripts\python.exe`.
3. **Phương pháp:** Thực thi `pytest -q`, `ruff check .`, `ruff format --check .`, và `pip check`.
4. **Kết quả đo thực tế (đã đối chiếu và xác nhận tại cổng kiểm chứng chất lượng P10 và P11):**
   - `.\.venv\Scripts\python.exe -m pytest -q`: **`207 passed`** (`0 failed`, `0 xfailed`, `0 warnings`) — bao phủ đầy đủ `FR-01`..`FR-18`, đối chiếu `scipy.signal.periodogram`, số học hữu tỷ `Fraction`, bảng mã 8B6T và 12 ca `Streamlit AppTest`.
   - `.\.venv\Scripts\python.exe -m ruff check .`: **`All checks passed!`**
   - `.\.venv\Scripts\python.exe -m ruff format --check .`: **`All files already formatted`**
   - `.\.venv\Scripts\python.exe -m pip check`: **`No broken requirements found.`**
5. **Bảng tổng hợp:** Xem ma trận truy vết đầy đủ `FR-01`..`FR-18` tại [TRACEABILITY.md](TRACEABILITY.md) và biên bản khắc phục kiểm toán tại [AUDIT_REMEDIATION.md](AUDIT_REMEDIATION.md).
6. **Phân tích khoa học:** Toàn bộ bộ kiểm thử dựa trên vector tính tay độc lập và bất biến toán học (Parseval, nghiệm giải tích RC, running disparity 8B6T, số học hữu tỷ), bảo đảm không xảy ra hồi quy trên mã nguồn sản phẩm.
7. **Giới hạn:** Không bao gồm kiểm thử phần cứng vật lý thực hay bộ giải mã PHY hoàn chỉnh; đây là giới hạn phạm vi được đặc tả tường minh trong [SPEC.md](SPEC.md).
