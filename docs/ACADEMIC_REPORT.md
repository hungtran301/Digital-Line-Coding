# BÁO CÁO KHOA HỌC ĐỒ ÁN

**Cơ sở đào tạo:** `[TÊN TRƯỜNG ĐẠI HỌC / KHOA]`  
**Đề tài tiếng Việt:** **XÂY DỰNG HỆ THỐNG MÔ PHỎNG MÃ HÓA ĐƯỜNG TRUYỀN SỐ VÀ TRỰC QUAN HÓA TÍN HIỆU**  
**Đề tài tiếng Anh:** *Digital Line Coding & Signal Visualizer*  
**Sinh viên thực hiện:** `[HỌ VÀ TÊN SINH VIÊN]` — MSSV: `[MÃ SỐ SINH VIÊN]`  
**Giảng viên hướng dẫn:** `[HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]`  
**Năm thực hiện:** 2026

---

## TÓM TẮT

Trong truyền thông số băng gốc, mã hóa đường truyền đóng vai trò quyết định đến hiệu quả sử dụng băng thông, khả năng triệt tiêu thành phần một chiều (DC) trên các kênh ghép xoay chiều và mật độ chuyển mức phục vụ khôi phục xung nhịp tại máy thu. Báo cáo này trình bày quá trình phân tích, thiết kế, triển khai và thực nghiệm hệ thống **Digital Line Coding & Signal Visualizer** — một công cụ mô phỏng khoa học mã nguồn mở xây dựng bằng Python 3.12 với lõi tính toán thuần NumPy tách biệt hoàn toàn khỏi tầng trực quan hóa Matplotlib và bảng điều khiển tương tác Streamlit. Hệ thống cài đặt đầy đủ bảy kỹ thuật mã hóa đường truyền gồm `NRZ-L`, `NRZ-I`, `Manchester` (quy ước IEEE 802.3), `Differential Manchester`, `2B1Q`, `8B6T` (sử dụng bảng mã chuẩn 256 mục đối chiếu độc lập ba nguồn từ IEEE Std 802.3 Clause 23 / Annex 23A cùng thuật toán cân bằng *running disparity*) và `MLT-3`. Bên cạnh trực quan hóa dạng sóng miền thời gian, hệ thống thực hiện phân tích phổ biên độ một phía FFT, ước lượng mật độ phổ công suất Periodogram PSD bảo toàn thành phần DC thỏa mãn định lý Parseval rời rạc, phát hiện thành phần DC, mô phỏng trôi đường nền qua mạch thông cao RC bậc nhất nhân quả và thí nghiệm lệch xung nhịp thu vòng hở sử dụng số học hữu tỷ chính xác. Kết quả thực nghiệm tái lập trên chuỗi 16 bit, 256 bit và 4096 bit xác nhận tính đúng đắn toán học (sai số Parseval $\le 4.44 \times 10^{-16}$, quỹ đạo running disparity 8B6T bị chặn tuyệt đối trong $\{0, 1\}$), hiệu năng lõi đạt trung vị `120.07 ms` ở tải cực đại `491,520` mẫu, và vượt qua toàn bộ `207` ca kiểm thử tự động không có lỗi hay cảnh báo.

## ABSTRACT

In baseband digital communications, line coding directly governs spectral efficiency, direct-current (DC) balance over AC-coupled channels, and transition density for receiver clock recovery. This report presents the analysis, design, implementation, and reproducible experimental evaluation of **Digital Line Coding & Signal Visualizer**, an open-source scientific simulation tool developed in Python 3.12 with a pure-NumPy computational core strictly decoupled from its Matplotlib visualization layer and interactive Streamlit dashboard. The system implements seven line coding schemes: `NRZ-L`, `NRZ-I`, `Manchester` (IEEE 802.3 polarity), `Differential Manchester`, `2B1Q`, `8B6T` (backed by a three-way verified 256-entry IEEE Std 802.3 Clause 23 / Annex 23A codebook with running disparity control), and `MLT-3`. Beyond time-domain step-waveform visualization, the software computes one-sided unwindowed FFT amplitude spectra, DC-preserving one-sided Periodogram PSD estimates satisfying discrete Parseval's theorem, signed DC metrics, causal first-order RC baseline wandering, and an open-loop receiver clock desynchronization experiment driven by exact rational arithmetic. Reproducible experiments on 16-bit, 256-bit, and 4096-bit sequences verify mathematical accuracy (Parseval relative error $\le 4.44 \times 10^{-16}$, 8B6T block-boundary running disparity bounded in $\{0, 1\}$), core execution median latency of `120.07 ms` at the maximum load of `491,520` samples, and `207` passing automated regression tests with zero failures and zero warnings.

**Từ khóa:** Mã hóa đường truyền số; Xử lý tín hiệu số; 8B6T; Biến đổi Fourier nhanh (FFT); Mật độ phổ công suất (PSD); Trôi đường nền; Lệch xung nhịp; Python; NumPy; Streamlit.

**Keywords:** Digital Line Coding; Digital Signal Processing; 8B6T; Fast Fourier Transform (FFT); Power Spectral Density (PSD); Baseline Wandering; Clock Desynchronization; Python; NumPy; Streamlit.

---

## DANH MỤC CHỮ VIẾT TẮT

| Chữ viết tắt | Tiếng Anh | Nghĩa tiếng Việt |
|---|---|---|
| AC / DC | Alternating Current / Direct Current | Dòng xoay chiều / Dòng một chiều |
| BER | Bit Error Rate | Tỷ lệ lỗi bit |
| CDR | Clock and Data Recovery | Khôi phục xung nhịp và dữ liệu |
| CSV / PNG | Comma-Separated Values / Portable Network Graphics | Tệp dữ liệu bảng phân tách dấu phẩy / Ảnh raster |
| DFT / FFT | Discrete / Fast Fourier Transform | Biến đổi Fourier rời rạc / nhanh |
| DSP | Digital Signal Processing | Xử lý tín hiệu số |
| FR | Functional Requirement | Yêu cầu chức năng |
| MLT-3 | Multi-Level Transmit 3 | Mã hóa truyền đa mức 3 trạng thái |
| MSB | Most Significant Bit | Bit có trọng số lớn nhất |
| NRZ-L / NRZ-I | Non-Return-to-Zero Level / Inverted | Không trở về không theo mức / đảo |
| PHY | Physical Layer | Tầng vật lý |
| PLL | Phase-Locked Loop | Vòng khóa pha |
| PSD | Power Spectral Density | Mật độ phổ công suất |
| RC | Resistor–Capacitor | Mạch điện trở – tụ điện |
| SPB | Samples Per Bit | Số mẫu trên mỗi chu kỳ bit |

---

## CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI

### 1.1. Lý do chọn đề tài

Mã hóa đường truyền số (*digital line coding*) là một nội dung nền tảng của các học phần Truyền số liệu, Hệ thống viễn thông và Xử lý tín hiệu số. Tuy nhiên, việc tiếp cận các khái niệm như sự đánh đổi giữa tốc độ ký hiệu và băng thông phổ, cơ chế cân bằng một chiều bằng *running disparity* trong mã khối 8B6T, hay sự suy giảm biên độ tín hiệu (*droop*) do mạch ghép tụ xoay chiều thường gặp khó khăn khi chỉ dựa trên hình vẽ tĩnh. Nhiều công cụ mô phỏng trực quan đơn giản trên mạng lại thiếu chính xác về chuẩn hóa phổ một phía, tự động khử thành phần DC trong PSD, hoặc thay thế bảng mã 8B6T chuẩn IEEE 802.3 bằng các thuật toán giả lập không đúng chuẩn. Từ thực tế đó, đề tài hướng tới xây dựng một hệ thống mô phỏng vừa trực quan cho người học, vừa đạt độ chặt chẽ khoa học và có thể kiểm chứng định lượng bằng các bất biến toán học.

### 1.2. Mục tiêu nghiên cứu

Đề tài đặt ra bốn mục tiêu cụ thể: (1) nghiên cứu và hệ thống hóa cơ sở toán học của bảy kỹ thuật mã hóa đường truyền số cùng các phép phân tích phổ và mô hình suy giảm kênh truyền; (2) thiết kế kiến trúc phần mềm phân tầng rõ ràng giữa lõi tính toán số thuần NumPy và tầng giao diện hiển thị; (3) triển khai hoàn chỉnh ứng dụng đáp ứng đầy đủ 18 yêu cầu chức năng (`FR-01` đến `FR-18`), bao gồm bảng mã 8B6T chuẩn hóa đã kiểm chứng nguồn gốc, phân tích FFT/PSD thỏa định lý Parseval, mô phỏng trôi đường nền RC và lệch xung nhịp vòng hở chính xác; và (4) xây dựng bộ thực nghiệm tái lập cùng bộ kiểm thử tự động để đánh giá định lượng độ chính xác và hiệu năng của hệ thống.

### 1.3. Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu là các tín hiệu băng gốc rời rạc tạo bởi bảy phương pháp mã hóa đường truyền (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T`, `MLT-3`) trên chuỗi bit nhị phân có độ dài từ `1` đến `4096` bit, tốc độ bit $R_b \in [10, 100{,}000]\,\text{bit/s}$, biên độ danh định $A \in [0.1, 5.0]\,\text{V}$ và mật độ lấy mẫu $\text{SPB} \in \{24, 60, 120\}$ (tối đa `600,000` mẫu). Về phạm vi, hệ thống tập trung vào mô phỏng tầng mã hóa và phân tích tín hiệu giáo dục chạy cục bộ ngoại tuyến; không nằm trong phạm vi nghiên cứu là phần cứng thu phát thực, phân chia 3 đôi dây xoắn của chuẩn 100BASE-T4 PHY đầy đủ, mạch cân bằng kênh hay vòng khóa pha (PLL/CDR) khôi phục xung nhịp vòng kín.

### 1.4. Phương pháp thực hiện

Đề tài áp dụng quy trình kỹ thuật phần mềm dựa trên đặc tả và kiểm thử định lượng: trước tiên chuẩn hóa toàn bộ quy ước toán học và hợp đồng dữ liệu; tiếp theo thu thập và đối chiếu độc lập ba nguồn cho bảng mã 8B6T chuẩn IEEE 802.3; sau đó triển khai lần lượt từng phân hệ lõi kèm kiểm thử đơn vị bằng vector tính tay và các chuẩn đối chiếu độc lập (`scipy.signal.periodogram`, nghiệm giải tích RC, số học hữu tỷ `Fraction`); cuối cùng tích hợp giao diện Streamlit, thực hiện kiểm toán độc lập và chạy bộ thực nghiệm tái lập tự động.

### 1.5. Bố cục báo cáo

Ngoài phần mở đầu, tài liệu tham khảo và phụ lục, báo cáo gồm sáu chương: Chương 1 trình bày tổng quan đề tài; Chương 2 tóm lược cơ sở lý thuyết; Chương 3 trình bày phân tích và thiết kế hệ thống; Chương 4 mô tả chi tiết triển khai mã nguồn; Chương 5 phân tích kết quả thực nghiệm, kiểm thử và đánh giá; và Chương 6 nêu kết luận cùng hướng phát triển.

---

## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

*(Các dẫn xuất chi tiết và ví dụ tính tay từng mã được trình bày đầy đủ tại tài liệu tham khảo nội bộ [THEORY.md](THEORY.md).)*

### 2.1. Tổng quan truyền thông số

Trong truyền thông số băng gốc, chuỗi bit nhị phân $b = (b_0, \dots, b_{K-1})$ với $b_k \in \{0, 1\}$ và tốc độ bit $R_b$ ($\text{bit/s}$, chu kỳ $T_b = 1/R_b$) được chuyển đổi thành dạng sóng điện áp rời rạc $x(t)$ trước khi đưa lên kênh vật lý. Khi mỗi nhóm $g$ bit tạo ra $l$ khoảng mức liên tiếp, tốc độ ký hiệu/chip là $R_s = (l/g) R_b$ ($\text{baud}$) và chu kỳ ký hiệu là $T_s = (g/l) T_b$. Trong mô phỏng số với $N_{\text{spb}}$ mẫu trên mỗi bit, tần số lấy mẫu là $F_s = R_b \cdot N_{\text{spb}}$ ($\text{Hz}$) và mỗi khoảng mức chứa $N_{\text{sps}} = N_{\text{spb}} \cdot g / l$ mẫu nguyên khi $N_{\text{spb}}$ chia hết cho $6$.

### 2.2. Mã hóa đường truyền

Một kỹ thuật mã hóa đường truyền phù hợp cần cân bằng giữa bốn tiêu chí kỹ thuật: triệt tiêu hoặc giới hạn thành phần một chiều để tương thích kênh ghép xoay chiều, đảm bảo mật độ chuyển mức cao phục vụ đồng bộ xung nhịp, tiết kiệm băng thông phổ, và giữ độ phức tạp bộ thu hợp lý. Không có một mã đơn lẻ nào tối ưu đồng thời cả bốn tiêu chí, dẫn đến sự tồn tại của nhiều họ mã khác nhau trong các chuẩn truyền dẫn thực tế.

### 2.3. Các phương pháp mã hóa

Bảng 2.1 tổng hợp các quy ước toán học của bảy kỹ thuật mã hóa được triển khai nhất quán trong hệ thống (với đơn vị biên độ danh định $A > 0\,\text{V}$).

*Bảng 2.1. Tổng hợp quy ước, tập mức điện áp và tỷ số tốc độ của bảy kỹ thuật mã hóa đường truyền.*

| Kỹ thuật mã hóa | Quy tắc mã hóa và trạng thái khởi tạo | Tập mức ($\text{V}$) | $R_s / R_b$ | Đệm bit |
|---|---|---|---|---|
| **NRZ-L** | $0 \mapsto -A,\; 1 \mapsto +A$ (không nhớ) | $\{-A, +A\}$ | $1$ | Không |
| **NRZ-I** | Khởi tạo $a_{-1} = -A$; đảo mức khi gặp $1$, giữ khi gặp $0$ | $\{-A, +A\}$ | $1$ | Không |
| **Manchester** | Quy ước IEEE 802.3: $0 \mapsto (+A, -A),\; 1 \mapsto (-A, +A)$ | $\{-A, +A\}$ | $2$ | Không |
| **Diff. Manchester** | Khởi tạo $e_{-1} = -A$; đảo đầu bit khi $0$, giữ khi $1$, luôn đảo giữa bit | $\{-A, +A\}$ | $2$ | Không |
| **2B1Q** | Mã Gray MSB trước: `00`$\mapsto -3A$, `01`$\mapsto -A$, `11`$\mapsto +A$, `10`$\mapsto +3A$ | $\{\pm A, \pm 3A\}$ | $1/2$ | Bội 2 |
| **8B6T** | Bảng 256 mục IEEE 802.3 Annex 23A; $D_0=0$; khối $+1$ luân phiên đảo cực giữ $D \in \{0,1\}$ | $\{-A, 0, +A\}$ | $3/4$ | Bội 8 |
| **MLT-3** | Chu trình $[0, +A, 0, -A]$ từ chỉ số $0$; tiến modulo 4 khi gặp $1$, giữ khi gặp $0$ | $\{-A, 0, +A\}$ | $1$ | Không |

### 2.4. Phân tích tín hiệu trong miền thời gian

Dạng sóng băng gốc rời rạc $x[n]$ ($n = 0, \dots, N-1$) nhận giá trị hằng trên mỗi khoảng $N_{\text{sps}}$ mẫu, ứng với lưới thời gian $t[n] = n / F_s$ và thời lượng quan sát đúng bằng $T_{\text{obs}} = N / F_s$. Khi biểu diễn đồ thị bậc thang (*step stairs*), điểm kết thúc phải tại $T_{\text{obs}}$ chỉ được bổ sung trên mảng tọa độ vẽ, không làm thay đổi số mẫu $N$ đưa vào phân tích phổ.

### 2.5. FFT và phân tích miền tần số

Phổ biên độ một phía không nhân cửa sổ của bản ghi thực $x[0 \dots N-1]$ được định nghĩa từ phép biến đổi Fourier thực $X[k] = \text{rfft}(x)[k]$ ($k = 0, \dots, \lfloor N/2 \rfloor$, độ phân giải $\Delta f = F_s / N$):

$$
A_{\text{1-sided}}[k] = \frac{c[k] \cdot |X[k]|}{N} \quad (\text{V})
$$

trong đó hệ số một phía $c[0] = 1$, $c[N/2] = 1$ nếu $N$ chẵn (bin Nyquist không có cặp đối xứng), và $c[k] = 2$ cho tất cả các bin tần số dương ghép cặp còn lại.

### 2.6. Mật độ phổ công suất

Mật độ phổ công suất một phía theo phương pháp Periodogram bảo toàn DC (không khử trung bình mặc định) với cửa sổ thực $w[n]$ (`boxcar` hoặc `hann` tuần hoàn) có năng lượng $U_w = \sum_{n=0}^{N-1} w^2[n] > 0$ được xác định bởi:

$$
P_{xx}[k] = \frac{c[k] \cdot |\text{rfft}(x \cdot w)[k]|^2}{F_s \sum_{n=0}^{N-1} w^2[n]} \quad \left(\frac{\text{V}^2}{\text{Hz}}\right)
$$

Biểu thức này thỏa mãn chính xác định lý Parseval rời rạc $\sum_{k} P_{xx}[k] \cdot \Delta f = \sum_n (x[n]w[n])^2 / \sum_n w^2[n]$. Cần phân biệt rõ Periodogram trên một bản ghi hữu hạn với mật độ phổ công suất kỳ vọng lý thuyết (*ensemble PSD*) trên quá trình ngẫu nhiên vô hạn.

### 2.7. Thành phần DC

Các chỉ số DC luôn tính trên chuỗi mẫu chưa nhân cửa sổ: điện áp trung bình có dấu $\bar{x} = \frac{1}{N}\sum x[n]$ ($\text{V}$), công suất DC $P_{\text{DC}} = \bar{x}^2$ ($\text{V}^2$), tổng công suất $P_{\text{total}} = \frac{1}{N}\sum x^2[n]$ ($\text{V}^2$), và tỷ phần DC $\eta_{\text{DC}} = P_{\text{DC}} / P_{\text{total}}$ (bằng $0$ nếu $P_{\text{total}} = 0$). Tín hiệu bị cảnh báo có DC khi $P_{\text{total}} > 0$ và $\eta_{\text{DC}} > \theta$ (mặc định $\theta = 0.01$).

### 2.8. Baseline Wandering

Hiện tượng trôi đường nền do ghép xoay chiều được mô hình hóa bằng bộ lọc thông cao RC rời rạc bậc nhất nhân quả với $\tau = (\tau / T_b) T_b$, $\alpha = e^{-1/(F_s\tau)}$, $\beta = 1 - \alpha$ và điều kiện đầu $b[-1] = 0\,\text{V}$:

$$
b[n] = \alpha b[n-1] + \beta x[n], \qquad y[n] = x[n] - b[n]
$$

Với tín hiệu đầu vào giữ hằng $+A$, đầu ra suy giảm mũ theo nghiệm giải tích $y[n] = A\alpha^{n+1}$, minh họa rõ cơ chế *droop* trên các chuỗi bit lặp dài.

### 2.9. Clock Desynchronization

Trong thí nghiệm lệch xung nhịp vòng hở không có PLL, chu kỳ lấy mẫu thu là $T_r = T_s / (1 + \varepsilon)$ với $\varepsilon = \text{ppm} \times 10^{-6}$ và thời điểm lấy mẫu dự kiến là $t_j = (j + 0.5)T_r + \varphi T_s$ ($j = 0, \dots, M-1$). Các điểm nằm ngoài $[0, T_{\text{obs}})$ được đánh dấu không hợp lệ mà không cắt ép. Hệ thống phân biệt rạch ròi giữa số lần trượt ô thời gian (`slips`: $\lfloor t_j / T_s \rfloor \ne j$) và tỷ lệ sai khác mức quyết định (`mismatch_rate` trên các mẫu hợp lệ, không phải BER).

---

## CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

*(Các sơ đồ luồng Mermaid đầy đủ và ma trận yêu cầu chi tiết lưu tại [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md) và [TRACEABILITY.md](TRACEABILITY.md).)*

### 3.1. Phân tích yêu cầu

Hệ thống được đặc tả bởi 18 yêu cầu chức năng chia làm năm nhóm: nhập và sinh chuỗi bit tái lập (`FR-01`..`FR-02`), bảy bộ mã hóa đường truyền (`FR-03`..`FR-09`), biểu diễn dạng sóng và phân tích phổ/DC (`FR-10`..`FR-13`), mô phỏng suy giảm kênh truyền (`FR-14`..`FR-15`), và giao diện tương tác, so sánh đa mã công bằng, xuất CSV/PNG trên bộ nhớ (`FR-16`..`FR-18`). Các yêu cầu phi chức năng cốt lõi gồm chạy ngoại tuyến đa nền tảng, bất biến dữ liệu, giới hạn ngân sách `600,000` mẫu trước khi cấp phát, đóng mọi đối tượng đồ thị Matplotlib để tránh rò rỉ bộ nhớ và hỗ trợ trợ năng bằng kiểu nét/ký hiệu độc lập với màu sắc.

### 3.2. Kiến trúc tổng thể

Hệ thống áp dụng kiến trúc phân tầng một chiều: điểm khởi chạy `app.py` gọi tầng điều phối `ui.py`; `ui.py` sử dụng các hàm lõi trong `models.py`, `bitstream.py`, `waveform.py`, `spectrum.py`, `channel.py` và tầng dựng hình thuần túy `plots.py`. Toàn bộ tầng lõi hoàn toàn không phụ thuộc Streamlit hay Matplotlib `pyplot`, bảo đảm tính tách rời (*separation of concerns*) và khả năng thực thi độc lập qua tập lệnh thực nghiệm.

### 3.3. Thiết kế các module chức năng

Mỗi module đảm nhận một trách nhiệm duy nhất: `models.py` định nghĩa Enum, hằng số, quy tắc kiểm tra và các dataclass bất biến; `bitstream.py` chuẩn hóa chuỗi ASCII và sinh chuỗi theo `np.random.default_rng`; `encoders.py` quản lý bảng đăng ký 7 bộ mã hóa và trình nạp bảng mã 8B6T qua `importlib.resources`; `waveform.py` kiểm soát ngân sách mẫu và tạo chuỗi thời gian; `spectrum.py` thực hiện FFT, Periodogram PSD và DC; `channel.py` cài đặt bộ lọc RC quét khối và mô hình xung nhịp hữu tỷ; `plots.py` tạo đối tượng `Figure` thuần túy; và `ui.py` điều phối bảng điều khiển 5 tab.

### 3.4. Thiết kế mô hình dữ liệu

Mọi cấu trúc kết quả (`LevelEncodingResult`, `EncodedSignal`, `DCMetrics`, `BaselineResult`, `ClockDesyncResult`, `SimulationConfig`, `SimulationBundle`) đều là `@dataclass(frozen=True, slots=True)` kèm kiểm tra bất biến trong `__post_init__`. Toàn bộ mảng NumPy lưu trong các đối tượng này được sao chép sở hữu độc lập và đánh dấu chỉ đọc (`flags.writeable = False`), loại trừ rủi ro đột biến dữ liệu ngoài ý muốn giữa các tầng.

### 3.5. Thiết kế luồng xử lý

Mọi thay đổi tham số trên thanh bên đều đi qua biểu mẫu `st.form("simulation_form")` và chỉ thực thi khi người dùng nhấn `"Áp dụng / Mô phỏng"`. Nếu dữ liệu đầu vào không hợp lệ, hệ thống chủ động xóa sạch kết quả cũ (`active_bundle = None`) và bộ đệm CSV đã chuẩn bị để không bao giờ hiển thị nhầm kết quả cũ. Trong chế độ so sánh đa mã (`FR-17`), mọi mã được chọn đều dùng chung chiến lược đệm phải tới bội số của 8 bit để đảm bảo cùng thời lượng và lưới tần số.

### 3.6. Thiết kế giao diện

Giao diện tiếng Việt bố trí theo dạng hai cột (`layout="wide"`): thanh bên chứa các tham số cấu hình và tùy chọn hiển thị đồ thị; khu vực chính hiển thị thông báo đệm bit (khi có), lưới tóm tắt 5 chỉ số (`3 + 2` cột giúp không cắt chữ trên màn hình hẹp `768×900`) và 5 tab một hàng gồm *Dạng sóng*, *Phổ FFT & PSD*, *Trôi đường nền RC*, *Lệch xung nhịp*, và *So sánh & Xuất dữ liệu*.

---

## CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG

*(Chi tiết chữ ký hàm và trích đoạn mã nguồn được trình bày tại [IMPLEMENTATION.md](IMPLEMENTATION.md).)*

### 4.1. Công nghệ sử dụng

Hệ thống được xây dựng trên `Python 3.12.10` với tập phụ thuộc tối giản (`numpy==2.5.5`, `matplotlib==3.11.2`, `pandas==2.3.3`, `streamlit==1.68.0`) và công cụ phát triển/kiểm chứng (`pytest==9.2.0`, `ruff==0.17.6`, `scipy==1.18.1` chỉ dùng làm oracle trong bộ kiểm thử). Dự án đóng gói theo chuẩn `pyproject.toml` kèm dữ liệu gói `codebook_8b6t.csv`.

### 4.2. Bộ sinh chuỗi bit

Hàm `parse_bits` lọc khoảng trắng ASCII, từ chối chuỗi rỗng, ký tự ngoài `{'0', '1'}` (kể cả chữ số full-width Unicode) và giới hạn tối đa `4096` bit. Hàm `generate_bits` khởi tạo bộ sinh cục bộ `np.random.default_rng(seed)` cho chế độ `random`, và cấp phát trực tiếp mảng `uint8` cho các chế độ `all_zeros`, `all_ones`, `alternating` (không tràn `uint8` khi vượt 256 bit) và `long_runs`.

### 4.3. Bộ mã hóa đường truyền

Cả bảy bộ mã hóa trong `encoders.py` đều được vector hóa hoàn toàn bằng NumPy với độ phức tạp $O(K_p)$. Các mã có trạng thái (`NRZ-I`, `Differential Manchester`, `MLT-3`) khai thác tổng tích lũy `np.cumsum` kết hợp phép toán bit (`& 1`, `& 3`), tương đương toán học với máy trạng thái tuần tự. Riêng `8B6T` nạp và lưu đệm bảng mã `codebook_8b6t.csv` (kiểm tra đủ 256 khóa `00..FF`, trọng số $\in \{0, +1\}$ và tính duy nhất của `378` từ mã hợp lệ), sau đó vector hóa biến đếm lần xuất hiện của các khối trọng số `+1` để tự động đảo dấu ở các lần chẵn, giữ $D \in \{0, 1\}$.

### 4.4. Bộ tạo dạng sóng

Hàm `encode` trong `waveform.py` xác thực `pad_to_bits` chia hết cho `group_bits`, đệm phải đúng một lần, kiểm tra ngân sách `N <= 600,000` trước khi cấp phát bộ nhớ, rồi gọi `build_waveform` sử dụng `np.repeat(levels_v, sps)` và `np.arange(N) / Fs` để tạo `EncodedSignal`.

### 4.5. Bộ phân tích FFT, PSD và DC

Module `spectrum.py` dùng `np.fft.rfft` và `np.fft.rfftfreq`, áp dụng trọng số một phía `_onesided_factors` xử lý chính xác cả $N$ chẵn, $N$ lẻ và trường hợp biên $N = 1$. Hàm `periodogram` từ chối mảng cửa sổ số phức, bảo toàn DC và hỗ trợ `boxcar` cùng `hann` tuần hoàn. Hàm `dc_metrics` xử lý an toàn trường hợp công suất bằng `0` không gây cảnh báo chia cho 0.

### 4.6. Bộ mô phỏng kênh truyền

Trong `channel.py`, `_compute_rc_baseline` chia mảng lớn ($N > 256$) thành các khối 256 mẫu để quét vector hóa nội khối kết hợp lan truyền giá trị nhớ giữa các khối trong thời gian $O(N)$, đồng thời dùng `math.expm1` để bảo toàn độ chính xác số học ở hằng số thời gian lớn. Trong `simulate_clock`, hàm `_exact_clock_sample_positions` biểu diễn chính xác $u_j = t_j F_s = (p_a j + p_b) / q$ bằng `fractions.Fraction` và thực hiện so sánh biên cũng như chia nguyên `// q` hoàn toàn trên số nguyên, loại bỏ triệt để sai số làm tròn dấu phẩy động tại các biên nguyên ở chỉ số $j$ lớn và đảm bảo `actual_interval = valid_idx // sps` nhất quán 100%.

### 4.7. Dashboard tương tác

`ui.py` quản lý phiên qua `st.session_state`, kết xuất các đối tượng `Figure` từ `plots.py` trong khối `try ... finally: plt.close(fig)` để chống rò rỉ bộ nhớ, và tách biệt rõ biểu mẫu cấu hình với các tùy chọn khung nhìn đồ thị.

### 4.8. Chức năng so sánh và xuất dữ liệu

`compare_schemes` thực hiện đệm chung bội 8 bit cho mọi mã được chọn và xuất bảng đối chiếu công suất/DC/chuyển mức kèm chồng phổ PSD. Để tránh nghẽn hiệu năng khi tải lớn (`491,520` mẫu tương ứng `32.1 MiB` CSV), xuất CSV áp dụng cơ chế tạo theo yêu cầu (*Lazy CSV Export*): chỉ gọi `signal_to_csv_bytes` khi người dùng bấm `"Chuẩn bị tệp CSV"`, tái sử dụng bộ đệm khi cấu hình không đổi và tự động hủy khi cấu hình thay đổi hoặc phát sinh lỗi. Ảnh PNG `150 DPI` được kết xuất trực tiếp qua `io.BytesIO()` không ghi tệp tạm lên đĩa.

---

## CHƯƠNG 5. KẾT QUẢ THỰC NGHIỆM VÀ ĐÁNH GIÁ

*(Toàn bộ tập lệnh tái lập `scripts/generate_experiments.py`, bảng dữ liệu CSV và báo cáo chi tiết 10 thực nghiệm được lưu tại [EXPERIMENTS.md](EXPERIMENTS.md).)*

### 5.1. Môi trường thực nghiệm

Toàn bộ thực nghiệm được chạy tự động không qua Streamlit trên máy `Windows 11 (10.0.22000, AMD64, Intel64 Family 6 Model 141)`, `Python 3.12.10`, `NumPy 2.5.5`, `Matplotlib 3.11.2`, `Pandas 2.3.3`, `Streamlit 1.68.0`, `SciPy 1.18.1`, với tham số chuẩn $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$ ($F_s = 60{,}000\,\text{Hz}$) và `seed = 42`.

### 5.2. Kết quả mô phỏng mã hóa

Trên chuỗi 16 bit `1011001001101001` (thời lượng chung $16.00\,\text{ms}$, $N = 960$ mẫu, `pad_count = 0`), Hình 5.1 minh họa rõ sự khác biệt về nhịp chuyển mức và tập biên độ của bảy kỹ thuật mã hóa. Nhóm `Manchester` và `Differential Manchester` đạt tốc độ $2000\,\text{baud}$ với mật độ chuyển mức cao nhất (`1.3125` và `1.5000` chuyển mức/bit); `2B1Q` giảm tốc độ ký hiệu xuống $500\,\text{baud}$ nhưng có công suất trung bình đạt `6.000 V²` do dùng mức $\pm 3\,\text{V}$; `8B6T` ($750\,\text{baud}$) và `MLT-3` ($1000\,\text{baud}$) có công suất thấp hơn (`0.583 V²` và `0.5625 V²`) nhờ có mức $0\,\text{V}$.

![Hình 5.1. So sánh dạng sóng miền thời gian của 7 kỹ thuật mã hóa trên chuỗi 16 bit](assets/waveforms/exp01_waveforms_16bit.png)

### 5.3. Kết quả phân tích phổ

Trên chuỗi ngẫu nhiên 4096 bit (`seed = 42`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$, $N = 245{,}760$ mẫu, $\Delta f = 0.244\,\text{Hz}$), Hình 5.2 đối chiếu ước lượng Periodogram PSD hữu hạn (cửa sổ `boxcar`) của cả bảy mã. Kết quả xác nhận định lý Parseval theo công suất trung bình có trọng số cửa sổ $\sum_k P_{xx}[k]\Delta f = \sum_n (x[n]w[n])^2 / \sum_n w^2[n]$ đạt sai số tương đối $\le 4.44 \times 10^{-16}$ cho cả 14 tổ hợp mã × cửa sổ (`boxcar` và `hann`). Về hiệu quả phổ, định nghĩa băng thông tích lũy 90% công suất $\text{BW}_{90\%}$ là tần số nhỏ nhất tại đó tích phân tích lũy Periodogram một phía chưa làm mượt (cửa sổ `boxcar`) đạt $90\%$ tổng công suất tích phân trên bản ghi thử nghiệm 4096 bit này: `2B1Q` hẹp nhất (`0.421 Rb`), tiếp đến là `MLT-3` (`0.496 Rb`), `NRZ-L` (`0.832 Rb`), `NRZ-I` (`0.834 Rb`), `8B6T` (`0.976 Rb`), và rộng nhất là `Differential Manchester` (`3.039 Rb`) cùng `Manchester` (`3.040 Rb`).

![Hình 5.2. So sánh mật độ phổ công suất Periodogram PSD trên chuỗi ngẫu nhiên 4096 bit](assets/spectra/exp03_psd_random_4096_boxcar.png)

### 5.4. Phân tích thành phần DC

Khảo sát trên bốn mẫu chuỗi 256 bit thử nghiệm (`all_zeros`, `all_ones`, `alternating`, `random` `seed=42`) cho thấy ba mã `Manchester`, `Differential Manchester` và `8B6T` đều cho kết quả đo tỷ phần công suất DC bằng `0.00%` trên cả bốn kịch bản này (Hình 5.3). Cần phân biệt rõ về mặt lý thuyết: `Manchester` và `Differential Manchester` đảm bảo trung bình bằng `0` trên từng bit nên luôn có DC chính xác `0.00%` cho mọi chuỗi hữu hạn; trong khi đó `8B6T` chặn biến *running disparity* tại biên khối trong $D \in \{0, 1\}$, nên trên chuỗi hữu hạn bất kỳ kết thúc ở $D = 1$ vẫn có thể tồn tại sai lệch DC dư nhỏ bị chặn bởi $A / (6 N_{\text{octet}})$ (như giá trị `+0.0833 V` đo được trên chuỗi 16 bit ở EXP-01), còn giá trị `0.00%` ở đây là kết quả đo thực tế trên bốn cấu hình 256 bit kết thúc ở $D = 0$. Đáng chú ý, `2B1Q` sinh tới `100.00%` DC ngay cả trên chuỗi xen kẽ `0101...` (vì mọi cặp `01` đều ánh xạ thành `-1.0 V`), trong khi `MLT-3` trên chuỗi toàn `0` giữ `0.0 V` ($P_{\text{total}} = 0\,\text{V}^2$) và được xử lý an toàn không báo lỗi chia cho 0.

![Hình 5.3. Tỷ phần công suất thành phần DC của 7 kỹ thuật mã hóa trên 4 loại chuỗi bit (256 bit)](assets/experiments/exp04_dc_analysis.png)

### 5.5. Mô phỏng Baseline Wandering

Trên chuỗi 64 bit toàn `1` tại $\tau / T_b = 8.0$ (Hình 5.4), đường nền `b(t)` của `NRZ-L` tăng mũ lên `+0.9997 V` khiến biên độ tín hiệu thu `y(T)` tụt xuống chỉ còn `+0.000335 V` (khớp nghiệm giải tích $e^{-8}$). Ngược lại, các mã cân bằng DC như `Manchester` ($\max|b| = 0.0606\,\text{V}$) và `8B6T` ($\max|b| = 0.1535\,\text{V}$) giới hạn trôi đường nền rất nhỏ và bảo toàn biên độ tín hiệu thu.

![Hình 5.4. So sánh trôi đường nền RC giữa NRZ-L, Manchester, 8B6T và MLT-3 (64 bit toàn 1, τ/Tb = 8)](assets/experiments/exp06_baseline_scheme_comparison.png)

### 5.6. Mô phỏng Clock Desynchronization

Thử nghiệm lấy mẫu vòng hở trên 128 bit `NRZ-L` ở `+30,000 ppm` (Hình 5.5) cho thấy sự khác biệt căn bản giữa trượt ô thời gian và sai khác mức quyết định: cả chuỗi xen kẽ `0101...` và chuỗi toàn `1` đều chịu đúng `111` lần trượt ô (`slips`), nhưng chuỗi xen kẽ có `69` điểm sai khác mức (`53.91%`) còn chuỗi toàn `1` có `0` điểm sai khác (`0.00%`). Khi `ppm = -30,000`, `4` điểm cuối rơi ra ngoài $[0, T_{\text{obs}})$ và được đánh dấu ngoài miền mà không cắt ép.

![Hình 5.5. So sánh tỷ lệ trượt ô thời gian và sai khác mức quyết định theo độ lệch ppm](assets/experiments/exp07_clock_ppm_sweep.png)

### 5.7. So sánh các phương pháp mã hóa

Bảng 5.1 tổng hợp đánh giá đa tiêu chí dựa trên số liệu thực nghiệm đo được từ các thí nghiệm EXP-03, EXP-04, EXP-05 và EXP-06.

*Bảng 5.1. Tổng hợp so sánh đặc tính thực đo của bảy kỹ thuật mã hóa đường truyền.*

| Mã | $R_s / R_b$ | $\text{BW}_{90\%} / R_b$ (4096b) | Cân bằng DC cố hữu | Mật độ chuyển mức (ngẫu nhiên 256b) | Khả năng chống trôi nền (`all_ones`, $\tau/T_b=8$) |
|---|---:|---:|---|---:|---|
| **NRZ-L** | 1.00 | 0.832 | Không (100% trên toàn 0/1) | 0.438 / bit | Kém ($\max\|b\| = 1.000\,\text{V}$) |
| **NRZ-I** | 1.00 | 0.834 | Không (100% trên toàn 0) | 0.516 / bit | Tốt trên toàn 1, kém trên toàn 0 |
| **Manchester** | 2.00 | 3.040 | **Có (0.00% mọi chuỗi)** | **1.559 / bit** | **Rất tốt** ($\max\|b\| = 0.061\,\text{V}$) |
| **Diff. Manchester** | 2.00 | 3.039 | **Có (0.00% mọi chuỗi)** | **1.481 / bit** | **Rất tốt** ($\max\|b\| = 0.064\,\text{V}$) |
| **2B1Q** | **0.50** | **0.421** | Không (100% trên toàn 0/1/01) | 0.336 / bit | Kém ($\max\|b\| = 1.000\,\text{V}$) |
| **8B6T** | 0.75 | 0.976 | **Bị chặn ($D \in \{0,1\}$; đo 0.00% trên 4 chuỗi 256b)** | 0.535 / bit | **Tốt** ($\max\|b\| = 0.154\,\text{V}$) |
| **MLT-3** | 1.00 | 0.496 | Không hoàn toàn (phụ thuộc chuỗi 0) | 0.516 / bit | Tốt trên toàn 1 ($\max\|b\| = 0.118\,\text{V}$) |

*Ghi chú Bảng 5.1:* $\text{BW}_{90\%}/R_b$ là băng thông tích lũy 90% công suất đo từ Periodogram một phía (cửa sổ `boxcar`, chưa làm mượt) trên chuỗi ngẫu nhiên 4096 bit (`seed=42`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$). Các giá trị `0.00%` của `8B6T` là kết quả đo trên các cấu hình thử nghiệm kết thúc ở $D = 0$, không hàm ý DC bằng `0` tuyệt đối cho mọi chuỗi hữu hạn bất kỳ.

### 5.8. Kiểm thử và đánh giá hiệu năng

Bộ kiểm thử tự động `pytest` đạt **`207 passed, 0 failed, 0 xfailed, 0 warnings`**, kết hợp kiểm tra tĩnh `Ruff` (`check` và `format --check`) cùng `pip check` đều vượt qua hoàn toàn. Đo hiệu năng lặp lại (Hình 5.6) ghi nhận thời gian trung vị lõi tính toán `execute_simulation` tăng từ `1.74 ms` (`8` bit, `480` mẫu) lên `120.07 ms` ở tải cực đại (`4096` bit × `120 SPB` = `491,520` mẫu) — nhanh hơn mục tiêu `< 2000 ms` hơn 16 lần. Trong khi đó, tuần tự hóa CSV `32.1 MiB` mất `2.91 s`, khẳng định giá trị thực tiễn của cơ chế Lazy CSV Export.

![Hình 5.6. Thời gian thực thi trung vị của lõi tính toán, xuất PNG và xuất CSV theo quy mô số mẫu N](assets/experiments/exp09_performance.png)

### 5.9. Đánh giá mức độ hoàn thành yêu cầu

Toàn bộ `18/18` yêu cầu chức năng (`FR-01` đến `FR-18`, bao gồm cả hai nhóm tính năng tùy chọn so sánh đa mã và xuất CSV/PNG trên bộ nhớ) cùng các yêu cầu phi chức năng đã được hoàn thiện, xác minh bằng kiểm thử tự động và kiểm chứng trực tiếp trên trình duyệt Streamlit (xem [TRACEABILITY.md](TRACEABILITY.md)).

### 5.10. Giới hạn phạm vi mô phỏng

Hệ thống công khai bốn giới hạn khoa học nhằm tránh diễn giải vượt quá phạm vi: (1) FFT và Periodogram PSD tính trên bản ghi hữu hạn, không đồng nhất với *ensemble PSD* lý thuyết; (2) bộ mã hóa 8B6T chỉ mô phỏng ánh xạ octet dữ liệu đơn luồng và running disparity, chưa gồm phân kênh 3 đôi dây xoắn và khung điều khiển của chuẩn 100BASE-T4 PHY đầy đủ; (3) mô hình trôi đường nền dùng bộ lọc thông cao RC bậc nhất nhân quả; và (4) mô hình lệch xung nhịp là phép thử vòng hở không có PLL/CDR nên chỉ số sai khác mức quyết định không phải BER đầu-cuối.

---

## CHƯƠNG 6. KẾT LUẬN

Đề tài đã hoàn thành việc xây dựng hệ thống **Digital Line Coding & Signal Visualizer** đáp ứng đầy đủ mục tiêu nghiên cứu và toàn bộ 18 yêu cầu chức năng `FR-01`..`FR-18`. Hệ thống kết hợp chặt chẽ giữa nền tảng toán học chuẩn xác (bảy bộ mã hóa vector hóa, bảng mã 8B6T chuẩn IEEE 802.3 kiểm chứng ba nguồn, chuẩn hóa FFT/PSD bảo toàn DC thỏa định lý Parseval, bộ lọc RC quét khối và số học hữu tỷ chính xác cho lệch xung nhịp) với giao diện tương tác Streamlit thân thiện tiếng Việt. Các thực nghiệm tái lập và bộ 207 ca kiểm thử tự động chứng minh hệ thống vận hành ổn định, đạt hiệu năng cao và sẵn sàng phục vụ giảng dạy, học tập và trình diễn thực nghiệm. Trong tương lai, hệ thống có thể mở rộng thêm nhiễu AWGN, bộ lọc định dạng xung *raised-cosine*, biểu đồ mắt (*eye diagram*), vòng khóa pha khôi phục xung nhịp vòng kín và bộ giải mã đo BER hoàn chỉnh.

---

## TÀI LIỆU THAM KHẢO

1. IEEE Computer Society, *IEEE Std 802.3-2012 (Revision of IEEE Std 802.3-2008): IEEE Standard for Ethernet, Section Two*, Clause 23 & Annex 23A (*100BASE-T4 8B6T code tables 23A-1a and 23A-1b*).
2. IEEE Computer Society, *IEEE Std 802.3-2005: Section Two*, Clause 23.2.1.2.1 (*DC balance encoding rules*) & Annex 23A (*Tables 23A-1a and 23A-1b*).
3. Gilbert Held, *Ethernet Networks: Design, Implementation, Operation, Management* (4th ed.), Chapter 6, Table 6.3 (*8B6T Encoding*).
4. NumPy Developers, *Discrete Fourier Transform (`numpy.fft`)*, https://numpy.org/doc/stable/reference/routines.fft.html.
5. SciPy Developers, *`scipy.signal.periodogram` & Signal Processing Tutorial*, https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html.
6. Matplotlib Developers, *`matplotlib.pyplot.stairs` & Figure API*, https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.stairs.html.
7. Streamlit Developers, *App Testing (`streamlit.testing.v1.AppTest`)*, https://docs.streamlit.io/develop/concepts/app-testing.

---

## PHỤ LỤC

### Phụ lục A. Danh mục tệp dữ liệu thực nghiệm và tài liệu kỹ thuật kèm theo

| Tài liệu / Tệp dữ liệu | Mô tả nội dung | Đường dẫn tương đối |
|---|---|---|
| Tập lệnh tái lập thực nghiệm | Sinh toàn bộ đồ thị & bảng CSV EXP-01..EXP-09 | `../scripts/generate_experiments.py` |
| Cơ sở lý thuyết chi tiết | Đầy đủ công thức & ví dụ tính tay 7 mã | `THEORY.md` |
| Thiết kế hệ thống & Mermaid | Kiến trúc, hợp đồng dữ liệu & 7 sơ đồ Mermaid | `SYSTEM_DESIGN.md` |
| Chi tiết triển khai mã nguồn | Giải thích toàn bộ module sản phẩm & độ phức tạp | `IMPLEMENTATION.md` |
| Báo cáo thực nghiệm chi tiết | 10 thực nghiệm EXP-01..EXP-10 & bảng số liệu | `EXPERIMENTS.md` |
| Hướng dẫn sử dụng & Kịch bản demo | Hướng dẫn cài đặt/vận hành & kịch bản 10–15 phút | `USER_GUIDE.md`, `DEMO_SCRIPT.md` |
| Bộ câu hỏi bảo vệ | 38 câu hỏi & trả lời học thuật/kỹ thuật | `DEFENSE_QA.md` |
| Hồ sơ kiểm chứng 8B6T | Đối chiếu 3 nguồn & mã băm SHA-256 bảng mã | `../src/linecoding/data/provenance.md` |
| Dữ liệu bảng thực nghiệm (CSV/JSON) | 9 tệp CSV + 1 tệp môi trường JSON | `assets/experiments/` |

### Phụ lục B. Tóm tắt thông số cấu hình chuẩn và giới hạn hệ thống

| Tham số | Giá trị mặc định | Miền hợp lệ |
|---|---|---|
| Chuỗi bit thủ công | `10110010` | `1 .. 4096` bit ASCII `0`/`1` |
| `Random Seed` | `42` | `0 .. 2³² − 1` |
| Tốc độ bit $R_b$ | `1000 bit/s` | `10 .. 100,000 bit/s` |
| Biên độ danh định $A$ | `1.0 V` | `0.1 .. 5.0 V` |
| Số mẫu trên bit (`SPB`) | `60` | `{24, 60, 120}` (lõi: bội dương của `6`) |
| Tổng số mẫu tối đa $N$ | — | `600,000` mẫu |
| Ngưỡng phát hiện DC $\theta$ | `0.01` (`1%`) | `[0.0, 1.0]` |
| Hằng số thời gian RC $\tau/T_b$ | `8.0` | `[0.25, 128.0]` |
| Lệch tần số xung nhịp (`ppm`) | `0` | `[-50,000, +50,000]` |
| Lệch pha ban đầu $\varphi$ | `0.00` | `[-0.49, +0.49]` ($T_s$) |
