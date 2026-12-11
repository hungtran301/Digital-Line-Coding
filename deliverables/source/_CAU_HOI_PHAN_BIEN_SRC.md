# BỘ 38 CÂU HỎI VÀ TRẢ LỜI PHẢN BIỆN ĐỒ ÁN

**Đề tài:** Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu (*Digital Line Coding & Signal Visualizer*, `v1.0.0`).

Tài liệu này tổng hợp đầy đủ **38 câu hỏi phản biện học thuật và kỹ thuật** đã được kiểm chứng từ `docs/DEFENSE_QA.md`, sắp xếp thành 7 nhóm chủ đề trọng tâm nhằm phục vụ công tác chuẩn bị bảo vệ đồ án trước hội đồng.

## Chủ đề 1. Nền tảng khoa học và lựa chọn công nghệ

### Câu 1. Tại sao cần xây dựng ứng dụng này thay vì dùng các hình minh họa tĩnh trong giáo trình?

**Trả lời:** Hình minh họa tĩnh chỉ thể hiện được vài bit mẫu và không cho phép người học kiểm chứng định lượng phổ FFT/PSD, tác động của hằng số thời gian $\tau/T_b$ hay sự khác biệt giữa trượt ô (`slips`) và sai khác mức (`mismatch`) trên chuỗi bit bất kỳ. Ứng dụng cung cấp môi trường thực nghiệm tương tác nhưng vẫn giữ chuẩn xác công thức toán học và khả năng tái lập.

### Câu 2. Tại sao chọn Python + NumPy + Matplotlib + Streamlit thay vì MATLAB hay React + backend riêng?

**Trả lời:** Python và NumPy là hệ sinh thái mã nguồn mở phổ biến trong DSP/khoa học dữ liệu, chạy ngoại tuyến đa nền tảng mà không tốn bản quyền. Streamlit cho phép xây dựng giao diện tương tác khoa học gọn nhẹ trong cùng ngôn ngữ Python mà không cần thêm tầng JavaScript/REST API, trong khi lõi `src/linecoding/` vẫn tách biệt hoàn toàn khỏi Streamlit để dễ kiểm thử và tái sử dụng.

### Câu 3. Tại sao SciPy chỉ nằm trong `dev` dependencies mà không dùng trong mã nguồn sản phẩm?

**Trả lời:** Theo yêu cầu thiết kế, toàn bộ lõi DSP (FFT, Periodogram PSD, bộ lọc RC, mã hóa) được tự cài đặt tường minh bằng thuần NumPy để kiểm soát chặt quy ước chuẩn hóa và bảo toàn DC. SciPy (`scipy.signal.periodogram(..., detrend=False, scaling='density')`) chỉ dùng trong `tests/test_spectrum.py` như một chuẩn đối chiếu độc lập (*independent oracle*).

### Câu 4. Sự khác nhau cơ bản giữa tốc độ bit ($R_b$) và tốc độ symbol/chip ($R_s$) là gì?

**Trả lời:** $R_b$ ($\text{bit/s}$) là số bit thông tin truyền mỗi giây, còn $R_s$ ($\text{baud}$) là số khoảng mức điện áp rời rạc phát mỗi giây. Nếu một mã nhóm $g$ bit thành $l$ mức thì $R_s = (l/g) R_b$: Manchester/Diff Manchester có $R_s = 2 R_b$, NRZ/MLT-3 có $R_s = R_b$, 8B6T có $R_s = 0.75 R_b$, và 2B1Q có $R_s = 0.5 R_b$.

### Câu 5. Tại sao số mẫu trên mỗi bit (`SPB`) trong hệ thống phải chia hết cho 6?

**Trả lời:** Số mẫu trên mỗi khoảng mức là $N_{\text{sps}} = \text{SPB} \cdot g / l$. Với Manchester ($g/l = 1/2$) cần SPB chia hết cho 2; với 8B6T ($g/l = 4/3$) cần SPB chia hết cho 3. Bội chung nhỏ nhất là 6, nên mọi `SPB` chia hết cho 6 (UI cho chọn `24, 60, 120`) đảm bảo $N_{\text{sps}}$ luôn là số nguyên chính xác cho cả 7 mã.

## Chủ đề 2. Mã hóa đường truyền và bảng mã 8B6T

### Câu 6. Quy ước cực tính NRZ-L và Manchester trong dự án có phải là duy nhất trên thế giới không?

**Trả lời:** Không. Một số giáo trình quy ước ngược lại (ví dụ G.E. Thomas quy ước Manchester `0 → (-A, +A)` thay vì IEEE 802.3 `0 → (+A, -A)`). Dự án công bố tường minh quy ước đã chọn trong `docs/ALGORITHMS.md`, `README.md` và ngay trên Tab 1 của giao diện để tránh nhầm lẫn.

### Câu 7. Tại sao NRZ-I và Differential Manchester miễn nhiễm với hiện tượng đảo dây tín hiệu (*polarity inversion*)?

**Trả lời:** Vì thông tin được mã hóa vào **sự chuyển mức** (có hay không đổi dấu điện áp tại đầu chu kỳ bit) chứ không phụ thuộc cực tính tuyệt đối `+A` hay `-A`. Nếu hai dây truyền bị đấu ngược làm toàn bộ tín hiệu đổi dấu, các vị trí chuyển mức vẫn giữ nguyên nên bộ giải mã vi sai vẫn đọc đúng bit.

### Câu 8. Công thức vector hóa `np.cumsum(bits) & 1` cho Differential Manchester có tương đương hoàn toàn với máy trạng thái tuần tự không?

**Trả lời:** Có. Theo quy tắc Differential Manchester, mỗi bit luôn đảo mức tại giữa bit ($e_k = -f_k$). Nếu $b_k = 0$, mức đảo ở đầu bit ($f_k = -e_{k-1}$) rồi đảo lại ở giữa bit nên $e_k = e_{k-1}$; nếu $b_k = 1$, mức giữ ở đầu bit ($f_k = e_{k-1}$) rồi đảo ở giữa bit nên $e_k = -e_{k-1}$. Do đó $e_k = (-A)(-1)^{\sum_{i=0}^k b_i}$ và $f_k = -e_k$ khớp 100% với máy trạng thái tuần tự (đã kiểm chứng bằng test đối chiếu bit-by-bit).

### Câu 9. Tại sao 2B1Q dùng mã Gray (`00→-3A, 01→-A, 11→+A, 10→+3A`) thay vì thứ tự nhị phân tự nhiên?

**Trả lời:** Trong mã Gray, hai mức điện áp kề nhau chỉ khác nhau đúng 1 bit (ví dụ `-A` là `01`, `+A` là `11`). Khi nhiễu nhỏ đẩy tín hiệu sang mức quyết định lân cận, bộ thu chỉ bị sai 1 bit thay vì 2 bit.

### Câu 10. Tại sao ở cùng biên độ danh định $A = 1\,\text{V}$, công suất trung bình của 2B1Q cao gấp ~5 lần NRZ-L trên chuỗi ngẫu nhiên?

**Trả lời:** Vì 2B1Q sử dụng tập mức $\{-3A, -A, +A, +3A\}$, nên với 4 cặp bit đồng xác suất, công suất kỳ vọng là $\frac{(-3)^2 + (-1)^2 + 1^2 + 3^2}{4} A^2 = 5 A^2$, còn NRZ-L chỉ dùng $\{-A, +A\}$ có công suất $A^2$. Trong EXP-03 (4096 bit ngẫu nhiên), công suất đo được của 2B1Q là `4.996 V²` so với `1.000 V²` của NRZ-L. Do đó bảng so sánh luôn công bố công suất thực đo thay vì giả định bằng công suất.

### Câu 11. Vì sao hai trạng thái `0 V` trong chu trình MLT-3 `[0, +A, 0, -A]` không được gộp thành một trạng thái duy nhất?

**Trả lời:** Vì hướng chuyển mức tiếp theo khi gặp bit `1` phụ thuộc vào cực tính trước đó: trạng thái `0` ở chỉ số `0` sẽ chuyển lên `+A`, còn trạng thái `0` ở chỉ số `2` sẽ chuyển xuống `-A`. Nếu gộp làm một, tín hiệu sẽ mất tính đối xứng hai cực và tạo thành phần DC lớn.

### Câu 12. Tại sao trên chuỗi toàn bit `1`, MLT-3 lại giảm một nửa tần số cơ bản so với NRZ-I?

**Trả lời:** Trên chuỗi toàn bit `1`, NRZ-I dao động `+A, -A, +A, -A` với chu kỳ $2 T_b$ (tần số cơ bản $R_b/2$), còn MLT-3 đi qua đủ 4 mức `+A, 0, -A, 0` mới lặp lại chu kỳ $4 T_b$ (tần số cơ bản $R_b/4$).

### Câu 13. Bảng mã 8B6T trong dự án lấy từ nguồn nào và được kiểm chứng ra sao?

**Trả lời:** Bảng mã 256 mục (`src/linecoding/data/codebook_8b6t.csv`) được trích xuất và đối chiếu độc lập 3 nguồn với **0 sai khác** trên cả 256 mục (1,536 ký hiệu tam phân): *IEEE Std 802.3-2012 Annex 23A (Tables 23A-1a/1b)*, *IEEE Std 802.3-2005 Clause 23 / Annex 23A*, và *Gilbert Held (Table 6.3)*. Tệp được khóa mã băm SHA-256 và kiểm tra tự động trong `tests/test_codebook.py`.

### Câu 14. Tại sao bảng mã 8B6T chuẩn chỉ chọn các từ mã chuẩn tắc có tổng trọng số `0` hoặc `+1`?

**Trả lời:** Trong $3^6 = 729$ tổ hợp 6 ký hiệu tam phân, IEEE 802.3 Annex 23A chọn đúng **134 từ mã trọng số `0`** và **122 từ mã trọng số `+1`** (loại `000000` và các từ mã điều khiển). Khi kết hợp với dạng đảo dấu của 122 từ mã trọng số `+1`, tổng cộng có `256 + 122 = 378` từ mã phát hợp lệ đôi một phân biệt — vừa giải mã đơn trị được ở phía thu, vừa cho phép luân phiên trọng số `+1` và `-1` để triệt tiêu DC.

### Câu 15. Quy tắc Running Disparity trong 8B6T đảm bảo cân bằng DC như thế nào?

**Trả lời:** Khởi tạo $D = 0$. Các khối trọng số `0` giữ nguyên $D$. Với các khối trọng số `+1`, khối lẻ thứ 1, 3, 5... phát nguyên bản ($D: 0 \to 1$), khối chẵn thứ 2, 4, 6... bị đảo dấu toàn bộ thành trọng số `-1` ($D: 1 \to 0$). Do đó tại mọi biên khối 6T, tổng tích lũy luôn thỏa $D \in \{0, 1\}$, nên điện áp trung bình tiến về $0$ với tốc độ $O(1/M)$ khi số khối $M$ tăng.

### Câu 16. Tại sao ứng dụng không âm thầm cắt bỏ các bit lẻ thừa ở 2B1Q và 8B6T mà chọn đệm phải bằng bit `0`?

**Trả lời:** Cắt bỏ bit sẽ làm mất dữ liệu đầu vào của người dùng một cách âm thầm. Đệm phải bằng bit `0` bảo toàn trọn vẹn chuỗi gốc, đồng thời hệ thống lưu tường minh `original_bits`, `padded_bits`, `pad_count`, hiển thị hộp thông báo đệm bit và tô vùng gạch chéo đỏ `0p` ngay trên đồ thị thời gian.

## Chủ đề 3. Phân tích phổ FFT, Periodogram PSD và thành phần DC

### Câu 17. Tại sao công thức phổ biên độ FFT một phía lại không nhân đôi bin DC ($k=0$) và bin Nyquist ($k=N/2$ khi $N$ chẵn)?

**Trả lời:** Vì trong DFT của tín hiệu thực, mọi bin tần số dương $0 < k < N/2$ đều có một bin đối xứng liên hợp $N - k$ mang cùng biên độ nên phải nhân `2` khi gộp về phổ một phía. Riêng bin DC ($k=0$) và bin Nyquist ($k = N/2$ khi $N$ chẵn) là duy nhất (không có cặp đối xứng khác), nên hệ số một phía bắt buộc là `1`.

### Câu 18. Khi độ dài bản ghi $N$ là số lẻ, bin tần số cao nhất có được nhân `2` không?

**Trả lời:** Có. Khi $N$ lẻ, tần số Nyquist $F_s / 2$ không trùng với bất kỳ bin nào; bin cao nhất $k = (N - 1)/2$ vẫn có cặp đối xứng $N - k = (N + 1)/2$, nên hệ số một phía là `2` (đã có test kiểm chứng riêng trong `test_spectrum.py`).

### Câu 19. Khác biệt cốt lõi giữa phổ biên độ FFT (`V`) và mật độ phổ công suất PSD (`V²/Hz`) là gì?

**Trả lời:** Phổ biên độ FFT đo biên độ từng thành phần điều hòa rời rạc theo đơn vị Volt (`V`), phụ thuộc vào từng vạch tần số cụ thể. PSD đo công suất phân bố trên mỗi đơn vị tần số (`V²/Hz`) sao cho tổng công suất trên toàn băng tần bằng $\sum P_{xx}[k]\Delta f$, thích hợp để so sánh đặc tính phổ của các mã có năng lượng phân bố liên tục.

### Câu 20. Tại sao hàm `periodogram` trong dự án tắt khử trung bình mặc định (khác với `scipy.signal.periodogram`)?

**Trả lời:** Mặc định `scipy.signal.periodogram` dùng `detrend='constant'`, tức là trừ đi giá trị trung bình trước khi tính FFT — điều này sẽ **xóa sạch thành phần DC** của tín hiệu NRZ-L hoặc 2B1Q! Trong nghiên cứu mã hóa đường truyền, việc quan sát công suất tại $f = 0$ là yêu cầu bắt buộc, nên dự án không khử trung bình mặc định và đối chiếu với SciPy ở chế độ `detrend=False`.

### Câu 21. Làm thế nào hệ thống kiểm chứng tính đúng đắn của chuẩn hóa PSD theo Định lý Parseval?

**Trả lời:** Hệ thống kiểm tra trực tiếp đẳng thức tổng bin $\sum_k P_{xx}[k] \cdot (F_s / N) = \frac{\sum_n (x[n]w[n])^2}{\sum_n w^2[n]}$ (không dùng quy tắc hình thang). Trong EXP-03 trên 4096 bit ($245{,}760$ mẫu), sai số tương đối đạt $\le 4.44 \times 10^{-16}$ cho cả cửa sổ `boxcar` và `hann`.

### Câu 22. Tại sao không được đồng nhất Periodogram tính trên 4096 bit với mật độ phổ công suất lý thuyết (*ensemble PSD*)?

**Trả lời:** Periodogram là ước lượng ngẫu nhiên từ **một** bản ghi hữu hạn, nên có phương sai nội tại lớn (các bin kề nhau dao động mạnh quanh đường cong kỳ vọng mượt) và chịu rò rỉ phổ do độ dài hữu hạn. Nó chỉ phản ánh xấp xỉ hình dạng phổ lý thuyết chứ không đồng nhất toán học với kỳ vọng tập hợp vô hạn.

### Câu 23. Tại sao khi vẽ PSD ở thang dB lại dùng sàn `_PSD_DB_FLOOR_V2_HZ = 1e-15` chỉ trên bản sao hiển thị?

**Trả lời:** Vì `log10(0)` sinh `-inf` làm hỏng trục đồ thị (ví dụ tại $f = 0$ của Manchester). Kẹp sàn `1e-15` trên bản sao vẽ giúp hiển thị đẹp ở thang dB mà **tuyệt đối không làm biến đổi** mảng `density_v2_hz` gốc dùng cho tính toán và kiểm chứng Parseval.

### Câu 24. Tại sao `dc_metrics` luôn tính trên tín hiệu chưa nhân cửa sổ ngay cả khi người dùng chọn cửa sổ Hann cho PSD?

**Trả lời:** Cửa sổ Hann làm giảm trọng số ở hai đầu bản ghi, dẫn đến ước lượng trung bình bị lệch so với điện áp một chiều thực sự của tín hiệu. Do đó `dc_metrics` luôn tính trực tiếp từ $x[n]$ nguyên bản để đảm bảo ý nghĩa vật lý nhất quán.

### Câu 25. Điều gì xảy ra với `dc_metrics` khi tín hiệu có công suất bằng 0 (ví dụ MLT-3 trên chuỗi toàn bit `0`)?

**Trả lời:** Khi $P_{\text{total}} = 0$, công thức $P_{\text{DC}} / P_{\text{total}}$ sẽ gây chia cho 0 nếu không bảo vệ. Hệ thống kiểm tra `if total_power_v2 > 0.0` trước khi chia; nếu bằng 0 thì trả `dc_fraction = 0.0`, `has_dc = False` và không phát bất kỳ cảnh báo `RuntimeWarning` nào.

## Chủ đề 4. Mô phỏng suy giảm kênh truyền (RC Baseline & Clock Desync)

### Câu 26. Giải thích cơ chế vật lý của hiện tượng trôi đường nền (*baseline wandering*) trong mô hình RC của hệ thống.

**Trả lời:** Mạch ghép xoay chiều RC chặn thành phần DC (tần số thấp). Khi tín hiệu duy trì điện áp dương $+A$ kéo dài, tụ ghép nạp dần điện áp trung bình $b[n] = \alpha b[n-1] + (1-\alpha) x[n]$ tiến về $+A$, làm điện áp đầu ra sau tụ $y[n] = x[n] - b[n] = A\alpha^{n+1}$ tụt dần về $0\,\text{V}$ (*droop*). Khi tín hiệu bất ngờ đổi sang $-A$, điện áp ra bị vọt xuống gần $-2A$ trước khi lại tụt về $0$.

### Câu 27. Tại sao thuật toán tính bộ lọc RC trong `channel.py` dùng `beta = -math.expm1(exponent)` thay vì `1.0 - math.exp(exponent)`?

**Trả lời:** Khi $F_s \tau$ rất lớn (ví dụ $R_b = 100\,\text{kHz}$, $\text{SPB} = 120$, $\tau/T_b = 128$), đại lượng $-1/(F_s \tau)$ rất nhỏ nên `exp(exponent)` gần sát `1.0`, phép trừ `1.0 - exp(...)` sẽ bị triệt tiêu chữ số có nghĩa (*catastrophic cancellation*). Hàm `math.expm1` duy trì độ chính xác đầy đủ cho mọi cực trị.

### Câu 28. Tại sao `_compute_rc_baseline` chia khối 256 mẫu thay vì dùng vòng lặp Python thuần hay SciPy `lfilter`?

**Trả lời:** Dự án không phụ thuộc SciPy ở runtime. Với tải tối đa `600,000` mẫu, vòng lặp Python thuần 600,000 bước tốn hàng trăm mili-giây. Quét vector hóa theo khối 256 mẫu giảm số bước vô hướng Python xuống tối đa `2,344` bước (vẫn $O(N)$), giúp tăng tốc gấp nhiều lần trong khi khớp nghiệm tuần tự trực tiếp đến $10^{-12}$.

### Câu 29. Tại sao `simulate_clock` lại cần dùng số học hữu tỷ `fractions.Fraction` thay vì làm tròn dấu phẩy động với dung sai `1e-12`?

**Trả lời:** Trong kiểm toán `AUD-02`, chúng tôi phát hiện ở `ppm = +50000`, `SPB = 120`, `4096` bit, sai số làm tròn dấu phẩy động ở chỉ số lớn ($j \ge 115$) vượt quá `1e-12`, làm `71 / 195` điểm biên nguyên bị lệch `-1` mẫu và gây mâu thuẫn giữa `slip_mask` với `sample_indices`. Biểu diễn chính xác $u_j = (p_a j + p_b) / q$ bằng `Fraction` và chia nguyên `// q` loại bỏ hoàn toàn sai số này và đảm bảo `actual_interval = valid_idx // sps` nhất quán 100%.

### Câu 30. Tại sao chỉ số `mismatch_rate` trong `simulate_clock` không được phép gọi là BER (Bit Error Rate)?

**Trả lời:** Có hai lý do: (1) Một lỗi mức ở mã đa mức (`2B1Q`, `8B6T`) hoặc mã 2 chip (`Manchester`) không tương ứng 1-1 với một lỗi bit sau giải mã; (2) Trong thí nghiệm vòng hở không có bộ khôi phục khung/PLL, một chuỗi hằng (như 128 bit `1` ở NRZ-L) dù trượt tới 111 ô thời gian (`slips = 111`) vẫn cho `0` sai khác mức (`mismatch = 0%`).

### Câu 31. Tại sao các điểm lấy mẫu vượt ra ngoài $[0, N/F_s)$ được đánh dấu `invalid` thay vì cắt ép (*clip*) về biên?

**Trả lời:** Cắt ép các điểm ngoài miền về mẫu đầu hoặc mẫu cuối sẽ làm sai lệch bản chất thí nghiệm (lấy lặp lại cùng một mẫu biên nhiều lần để tính quyết định giả). Đánh dấu `valid_mask = False` và không đưa vào mẫu số của `mismatch_rate` đảm bảo thống kê trung thực (trả `None` / `N/A` nếu `valid_count == 0`).

## Chủ đề 5. Kiến trúc phần mềm và thiết kế giao diện

### Câu 32. Làm thế nào hệ thống ngăn chặn việc hiển thị kết quả cũ (*stale results*) khi người dùng nhập tham số sai?

**Trả lời:** Mọi đầu vào cấu hình đi qua biểu mẫu `st.form("simulation_form")`. Khi nhấn `Áp dụng / Mô phỏng`, nếu `_build_config_from_widgets()` hoặc `execute_simulation()` phát sinh lỗi xác thực, nhánh `except` xóa ngay `active_bundle = None` và `prepared_csv_bytes = None`, sau đó dừng render các tab kết quả và chỉ hiển thị thông báo lỗi `st.error`.

### Câu 33. Tại sao phải thiết kế cơ chế Lazy CSV Export (`Chuẩn bị tệp CSV`) trong Tab 5?

**Trả lời:** Ở tải cực đại (`491,520` mẫu), việc tuần tự hóa CSV `32.1 MiB` mất trung vị `2.91 s`. Nếu gọi vô điều kiện trên mọi lần rerun Streamlit (như lỗi `AUD-01` trước kiểm toán), mọi thao tác đơn giản như bật/tắt lưới trên Tab 1 cũng bị chậm gần 3 giây. Cơ chế tạo theo yêu cầu kết hợp lưu duy nhất 1 bộ đệm gắn với `SimulationConfig` giúp rerun thường gọi `signal_to_csv_bytes` đúng `0` lần.

### Câu 34. Làm thế nào đảm bảo công bằng khi so sánh nhiều mã đường truyền ở Tab 5 (`FR-17`)?

**Trả lời:** `compare_schemes` áp dụng chung chiến lược đệm phải tới bội số của `8` bit (`pad_to_bits=8`) cho tất cả các mã được chọn, giữ nguyên cùng chuỗi bit gốc, $R_b$, $A$, `SPB` ($F_s$) và thời lượng quan sát $T_{\text{obs}}$; không bao giờ co giãn trục thời gian của mã này để khớp mã khác.

### Câu 35. Làm thế nào ngăn chặn rò rỉ bộ nhớ Matplotlib trong ứng dụng web chạy lâu dài?

**Trả lời:** Mọi hàm trong `plots.py` tạo đối tượng `matplotlib.figure.Figure` trực tiếp mà không đụng trạng thái toàn cục `pyplot`, và mọi lời gọi `st.pyplot(fig)` hoặc `figure_to_png_bytes(fig)` trong `ui.py` đều bọc trong `try ... finally: plt.close(fig)`. Điều này được kiểm chứng tự động trong `tests/test_plots.py`.

## Chủ đề 6. Kiểm thử hồi quy và đánh giá hiệu năng

### Câu 36. Bộ kiểm thử 207 ca đã kiểm chứng những gì và có nguy cơ "tự kiểm tra chính mình" không?

**Trả lời:** Không. Các kiểm thử mã hóa dùng vector tính tay độc lập; kiểm thử 8B6T đối chiếu SHA-256 và bảng chuẩn 3 nguồn; kiểm thử PSD đối chiếu với `scipy.signal.periodogram` độc lập và bất biến Parseval; kiểm thử RC đối chiếu nghiệm giải tích $A\alpha^{n+1}$; kiểm thử xung nhịp đối chiếu oracle `Fraction`; và kiểm thử UI dùng `Streamlit AppTest`.

## Chủ đề 7. Giới hạn thực tế và hướng phát triển

### Câu 37. Những giới hạn chính của phần mềm hiện tại so với một hệ thống thu phát tầng vật lý (PHY) thực tế là gì?

**Trả lời:** (1) Chưa có nhiễu AWGN, xuyên nhiễu ký hiệu (ISI) từ kênh hạn băng thực, mạch cân bằng (*equalizer*) và bộ giải mã đầu-cuối để đo BER thực; (2) Chưa có vòng khóa pha (PLL/CDR) bám xung nhịp vòng kín; (3) Mã `8B6T` chỉ mô phỏng ánh xạ octet đơn luồng, không mô phỏng phân luồng 3 đôi dây xoắn và khung điều khiển của chuẩn 100BASE-T4 PHY đầy đủ.

### Câu 38. Nếu mở rộng dự án trong tương lai, hướng phát triển khả thi nhất là gì?

**Trả lời:** Có thể bổ sung mô hình kênh AWGN + bộ lọc nâng cosin (*raised-cosine*) kèm biểu đồ mắt (*eye diagram*), mạch khôi phục xung nhịp vòng kín (Gardner/Early-Late CDR), bộ giải mã đầy đủ cho cả 7 mã để đo đường cong BER theo $E_b/N_0$, và hỗ trợ thêm mã `4B/5B + MLT-3` (100BASE-TX) hoặc `AMI / HDB3`.
