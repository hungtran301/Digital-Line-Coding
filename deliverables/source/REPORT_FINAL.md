# TÓM TẮT

Trong truyền thông số băng gốc (*baseband digital communications*), mã hóa đường truyền đóng vai trò quyết định đến hiệu quả sử dụng băng thông, khả năng triệt tiêu thành phần một chiều (DC) trên các kênh ghép xoay chiều và mật độ chuyển mức phục vụ khôi phục xung nhịp tại máy thu. Báo cáo này trình bày quá trình phân tích, thiết kế, triển khai và đánh giá thực nghiệm hệ thống **Digital Line Coding & Signal Visualizer** (phiên bản phát hành `v1.0.0`) — một công cụ mô phỏng khoa học mã nguồn mở xây dựng trên Python 3.12 với lõi tính toán thuần NumPy tách biệt hoàn toàn khỏi tầng trực quan hóa Matplotlib và bảng điều khiển tương tác Streamlit.

Hệ thống cài đặt đầy đủ bảy kỹ thuật mã hóa đường truyền gồm `NRZ-L`, `NRZ-I`, `Manchester` (quy ước IEEE 802.3), `Differential Manchester`, `2B1Q`, `8B6T` (sử dụng bảng mã chuẩn 256 mục đối chiếu độc lập ba nguồn từ IEEE Std 802.3 Clause 23 / Annex 23A cùng thuật toán kiểm soát *running disparity*) và `MLT-3`. Bên cạnh trực quan hóa dạng sóng bậc thang miền thời gian, phần mềm thực hiện phân tích phổ biên độ một phía FFT, ước lượng mật độ phổ công suất Periodogram PSD bảo toàn thành phần DC thỏa mãn định lý Parseval rời rạc, phát hiện thành phần DC, mô phỏng trôi đường nền qua mạch thông cao RC bậc nhất nhân quả và thí nghiệm lệch xung nhịp thu vòng hở sử dụng số học hữu tỷ chính xác (`fractions.Fraction`).

Kết quả thực nghiệm tái lập trên các chuỗi 16 bit, 256 bit và 4096 bit xác nhận tính đúng đắn toán học cao: sai số tương đối định lý Parseval $\le 4.44 \times 10^{-16}$ trên cả 14 tổ hợp mã $\times$ cửa sổ, quỹ đạo *running disparity* của `8B6T` bị chặn tuyệt đối trong $\{0, 1\}$, nghiệm bộ lọc RC khớp nghiệm giải tích $A\alpha^{n+1}$, và hiệu năng lõi đạt trung vị `120.07 ms` ở tải cực đại `491,520` mẫu (nhanh hơn mục tiêu `2000 ms` hơn 16 lần). Toàn bộ hệ thống đáp ứng đầy đủ `18/18` yêu cầu chức năng (`FR-01`..`FR-18`), khắc phục triệt để `8/8` vấn đề kiểm toán (`AUD-01`..`AUD-08`) và vượt qua `207/207` ca kiểm thử tự động với `0` lỗi và `0` cảnh báo.

**Từ khóa:** Mã hóa đường truyền số; Xử lý tín hiệu số; 8B6T; Biến đổi Fourier nhanh (FFT); Mật độ phổ công suất (PSD); Trôi đường nền; Lệch xung nhịp; Python; NumPy; Streamlit.

# ABSTRACT

In baseband digital communications, line coding directly governs spectral efficiency, direct-current (DC) balance over AC-coupled channels, and transition density for receiver clock recovery. This report presents the analysis, design, implementation, and reproducible experimental evaluation of **Digital Line Coding & Signal Visualizer** (release `v1.0.0`), an open-source scientific simulation tool developed in Python 3.12 with a pure-NumPy computational core strictly decoupled from its Matplotlib visualization layer and interactive Streamlit dashboard.

The system implements seven line coding schemes: `NRZ-L`, `NRZ-I`, `Manchester` (IEEE 802.3 polarity), `Differential Manchester`, `2B1Q`, `8B6T` (backed by a three-way verified 256-entry IEEE Std 802.3 Clause 23 / Annex 23A codebook with running disparity control), and `MLT-3`. Beyond time-domain step-waveform visualization, the software computes unwindowed one-sided FFT amplitude spectra, DC-preserving one-sided Periodogram PSD estimates satisfying discrete Parseval's theorem, signed DC metrics, causal first-order RC baseline wandering, and an open-loop receiver clock desynchronization experiment driven by exact rational arithmetic (`fractions.Fraction`).

Reproducible experiments on 16-bit, 256-bit, and 4096-bit sequences verify mathematical accuracy (Parseval relative error $\le 4.44 \times 10^{-16}$ across all 14 scheme $\times$ window combinations, 8B6T block-boundary running disparity strictly bounded in $\{0, 1\}$, causal RC step response matching the analytic solution $A\alpha^{n+1}$), achieving a core median latency of `120.07 ms` at the maximum load of `491,520` samples (more than 16 times faster than the `2000 ms` responsiveness target). The system fulfills all `18/18` functional requirements (`FR-01`..`FR-18`), resolves `8/8` independent audit findings (`AUD-01`..`AUD-08`), and passes all `207` automated regression tests with zero failures and zero warnings.

**Keywords:** Digital Line Coding; Digital Signal Processing; 8B6T; Fast Fourier Transform (FFT); Power Spectral Density (PSD); Baseline Wandering; Clock Desynchronization; Python; NumPy; Streamlit.

[[FRONT_MATTER_LISTS]]

# DANH MỤC CHỮ VIẾT TẮT

| Chữ viết tắt | Tiếng Anh | Nghĩa tiếng Việt |
|---|---|---|
| AC / DC | Alternating Current / Direct Current | Dòng xoay chiều / Dòng một chiều |
| BER | Bit Error Rate | Tỷ lệ lỗi bit |
| CDR | Clock and Data Recovery | Khôi phục xung nhịp và dữ liệu |
| CSV / PNG | Comma-Separated Values / Portable Network Graphics | Tệp dữ liệu bảng phân tách dấu phẩy / Ảnh raster |
| DFT / FFT | Discrete / Fast Fourier Transform | Biến đổi Fourier rời rạc / nhanh |
| DSP | Digital Signal Processing | Xử lý tín hiệu số |
| EMI | Electromagnetic Interference | Nhiễu điện từ |
| FR | Functional Requirement | Yêu cầu chức năng |
| MLT-3 | Multi-Level Transmit 3 | Mã hóa truyền đa mức 3 trạng thái |
| MSB | Most Significant Bit | Bit có trọng số lớn nhất |
| NRZ-L / NRZ-I | Non-Return-to-Zero Level / Inverted | Không trở về không theo mức / đảo |
| PHY | Physical Layer | Tầng vật lý |
| PLL | Phase-Locked Loop | Vòng khóa pha |
| PSD | Power Spectral Density | Mật độ phổ công suất |
| RC | Resistor–Capacitor | Mạch điện trở – tụ điện |
| SPB | Samples Per Bit | Số mẫu trên mỗi chu kỳ bit |

# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI

## 1.1. Lý do chọn đề tài

Mã hóa đường truyền số (*digital line coding*) là một nội dung cốt lõi của các học phần Truyền số liệu, Hệ thống viễn thông và Xử lý tín hiệu số. Trong thực tế giảng dạy và học tập, người học cần hiểu rõ mối liên hệ chặt chẽ giữa quy tắc ánh xạ bit sang mức điện áp, sự đánh đổi giữa tốc độ ký hiệu và độ rộng phổ tần số, cơ chế cân bằng thành phần một chiều (DC) thông qua biến *running disparity* trong các mã khối như `8B6T`, cũng như các hiện tượng suy giảm vật lý trên kênh truyền như trôi đường nền (*baseline wandering*) do tụ ghép xoay chiều hay trượt xung nhịp thu (*clock desynchronization*).

Tuy nhiên, việc tiếp cận các khái niệm này chỉ dựa trên các hình vẽ minh họa tĩnh trong giáo trình thường bị giới hạn ở vài bit mẫu và không cho phép kiểm chứng định lượng trên chuỗi bit tùy ý. Mặt khác, nhiều công cụ mô phỏng trực tuyến đơn giản lại thiếu độ chặt chẽ khoa học: chuẩn hóa sai hệ số một phía tại bin DC và bin Nyquist, tự động khử thành phần trung bình khi tính mật độ phổ công suất làm biến mất thông tin DC, hoặc thay thế bảng mã `8B6T` chuẩn IEEE 802.3 bằng các thuật toán giả lập không đúng chuẩn. Từ thực tế đó, đề tài hướng tới xây dựng một hệ thống mô phỏng vừa trực quan, tương tác dễ sử dụng, vừa đảm bảo độ chính xác toán học nghiêm ngặt và có khả năng tái lập thực nghiệm định lượng.

## 1.2. Mục tiêu nghiên cứu

Đề tài đặt ra bốn mục tiêu cụ thể như sau:

1. Nghiên cứu, hệ thống hóa cơ sở toán học của bảy kỹ thuật mã hóa đường truyền số tiêu biểu (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T`, `MLT-3`), các phép phân tích phổ FFT/PSD, chỉ số thành phần DC và mô hình suy giảm kênh truyền rời rạc.
2. Thiết kế kiến trúc phần mềm phân tầng rõ ràng, tách biệt hoàn toàn lõi tính toán số thuần NumPy khỏi tầng dựng đồ thị Matplotlib và bảng điều khiển tương tác Streamlit, đảm bảo tính bất biến dữ liệu và kiểm soát chặt chẽ tài nguyên bộ nhớ.
3. Triển khai hoàn chỉnh ứng dụng đáp ứng đầy đủ `18/18` yêu cầu chức năng (`FR-01` đến `FR-18`), bao gồm bảng mã `8B6T` chuẩn hóa 256 mục đã đối chiếu độc lập ba nguồn từ IEEE Std 802.3 Annex 23A, phân tích phổ FFT/PSD thỏa mãn định lý Parseval rời rạc, mô phỏng trôi đường nền RC bậc nhất nhân quả, mô phỏng lệch xung nhịp vòng hở chính xác bằng số học hữu tỷ, so sánh đa mã công bằng và xuất dữ liệu CSV/PNG trên bộ nhớ.
4. Xây dựng bộ thực nghiệm tái lập tự động (`EXP-01`..`EXP-10`), bộ kiểm thử hồi quy tự động (`207` ca kiểm thử) và quy trình kiểm toán độc lập để đánh giá định lượng độ chính xác khoa học cũng như hiệu năng thực thi của hệ thống.

## 1.3. Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu của đề tài là các tín hiệu băng gốc rời rạc tạo bởi bảy phương pháp mã hóa đường truyền (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T`, `MLT-3`) trên chuỗi bit nhị phân có độ dài từ `1` đến `4096` bit, tốc độ bit $R_b \in [10, 100{,}000]\,\text{bit/s}$, biên độ danh định $A \in [0.1, 5.0]\,\text{V}$ và mật độ lấy mẫu $\text{SPB} \in \{24, 60, 120\}$ (tổng số mẫu tối đa $N \le 600{,}000$).

Về phạm vi, hệ thống tập trung vào mô phỏng tầng mã hóa đường truyền và phân tích tín hiệu phục vụ giáo dục, chạy cục bộ ngoại tuyến trên máy tính cá nhân sau khi cài đặt thư viện phụ thuộc. Hệ thống công khai rõ các giới hạn ngoài phạm vi nghiên cứu: không mô phỏng phần cứng thu phát thực tế, không triển khai phân luồng 3 đôi dây xoắn (`TX_D1`/`BI_D3`/`BI_D4`) hay từ mã điều khiển khung của chuẩn 100BASE-T4 PHY đầy đủ, không tích hợp nhiễu AWGN, mạch cân bằng kênh (*equalizer*), vòng khóa pha khôi phục xung nhịp vòng kín (PLL/CDR) hay bộ giải mã đầu-cuối để đo tỷ lệ lỗi bit (BER).

## 1.4. Phương pháp thực hiện

Đề tài áp dụng quy trình kỹ thuật phần mềm dựa trên đặc tả và kiểm chứng định lượng theo từng pha độc lập. Trước hết, toàn bộ quy ước toán học, đơn vị vật lý và hợp đồng dữ liệu được đặc tả thống nhất nhằm loại trừ mâu thuẫn giữa các giáo trình. Tiếp theo, bảng mã `8B6T` chuẩn 256 mục được trích xuất và đối chiếu độc lập từ ba nguồn tài liệu chuẩn hóa, khóa bằng mã băm SHA-256. Các phân hệ lõi được triển khai tuần tự bằng thuần NumPy kèm bộ kiểm thử đơn vị sử dụng vector tính tay, nghiệm giải tích đóng (bộ lọc RC), chuẩn đối chiếu độc lập (`scipy.signal.periodogram` ở chế độ không khử trung bình) và số học hữu tỷ chính xác (`fractions.Fraction`). Cuối cùng, giao diện tương tác Streamlit được tích hợp, tiến hành kiểm toán độc lập (`AUD-01`..`AUD-08`), chạy bộ thực nghiệm tái lập tự động và đóng gói phát hành phiên bản `v1.0.0`.

## 1.5. Bố cục báo cáo

Ngoài phần mở đầu, tài liệu tham khảo và phụ lục, nội dung báo cáo được tổ chức thành sáu chương: Chương 1 giới thiệu tổng quan, mục tiêu và phạm vi đề tài; Chương 2 trình bày cơ sở lý thuyết về mã hóa đường truyền, phân tích phổ và mô hình suy giảm kênh truyền; Chương 3 trình bày phân tích yêu cầu, kiến trúc phân tầng, hợp đồng dữ liệu và các luồng xử lý hệ thống; Chương 4 mô tả chi tiết triển khai các module phần mềm và tối ưu độ chính xác số học; Chương 5 phân tích toàn diện kết quả thực nghiệm, kiểm thử và đánh giá hiệu năng; Chương 6 tổng kết các kết quả đạt được và đề xuất hướng phát triển trong tương lai.

# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT

## 2.1. Tổng quan truyền thông số băng gốc

Trong một hệ thống truyền thông số băng gốc, dữ liệu nguồn sau khi số hóa được biểu diễn thành chuỗi bit nhị phân rời rạc $b = (b_0, b_1, \dots, b_{K-1})$ với $b_k \in \{0, 1\}$. Chuỗi bit logic này được ánh xạ thành dạng sóng điện áp theo thời gian $x(t)$ trước khi truyền lên môi trường vật lý như cáp đồng xoắn đôi hay đường truyền mạch in.

Gọi $R_b$ ($\text{bit/s}$) là tốc độ bit và $T_b = 1/R_b$ ($\text{s}$) là chu kỳ bit. Khi một kỹ thuật mã hóa nhóm mỗi $g$ bit đầu vào thành $l$ khoảng mức điện áp liên tiếp, tốc độ ký hiệu hoặc tốc độ chip $R_s$ ($\text{baud}$) và chu kỳ ký hiệu $T_s$ ($\text{s}$) thỏa mãn quan hệ:

$$
R_s = \frac{l}{g} R_b, \qquad T_s = \frac{1}{R_s} = \frac{g}{l} T_b
$$

Trong mô phỏng số rời rạc với $N_{\text{spb}}$ mẫu trên mỗi bit (`SPB`), tần số lấy mẫu và bước thời gian được xác định bởi:

$$
F_s = R_b \cdot N_{\text{spb}} \quad (\text{Hz}), \qquad \Delta t = \frac{1}{F_s} \quad (\text{s})
$$

Khi đó, số mẫu trên mỗi khoảng ký hiệu/chip là $N_{\text{sps}} = N_{\text{spb}} \cdot g / l$. Để $N_{\text{sps}}$ luôn là số nguyên chính xác cho toàn bộ bảy mã — bao gồm `Manchester` ($g/l = 1/2$), `2B1Q` ($g/l = 2$) và `8B6T` ($g/l = 4/3$) — hệ thống yêu cầu $N_{\text{spb}}$ phải chia hết cho $6$ (giao diện cung cấp các mức `24`, `60`, `120`). Với chuỗi sau đệm gồm $K_p$ bit và tổng số mẫu $N = K_p \cdot N_{\text{spb}}$, lưới thời gian rời rạc là $t[n] = n / F_s$ ($n = 0, 1, \dots, N-1$) và tổng thời lượng quan sát đúng bằng $T_{\text{obs}} = N / F_s = K_p T_b$.

## 2.2. Vai trò và tiêu chí đánh giá mã hóa đường truyền

Một kỹ thuật mã hóa đường truyền phù hợp cho kênh vật lý cần dung hòa bốn tiêu chí kỹ thuật cốt lõi: (1) cân bằng thành phần một chiều (DC) để tương thích với các kênh ghép tụ xoay chiều hoặc biến áp cách ly, hạn chế trôi đường nền; (2) duy trì mật độ chuyển mức cao và giới hạn độ dài chuỗi không chuyển mức nhằm hỗ trợ mạch khôi phục xung nhịp tại máy thu; (3) nâng cao hiệu quả băng thông phổ bằng cách giảm tốc độ ký hiệu hoặc giảm tần số biến thiên cơ bản; và (4) giữ độ phức tạp bộ thu và yêu cầu tỷ số tín hiệu trên nhiễu (SNR) ở mức hợp lý. Do không tồn tại một mã đơn lẻ nào tối ưu đồng thời cả bốn tiêu chí, các chuẩn truyền dẫn thực tế lựa chọn những họ mã khác nhau tùy theo đặc tính kênh truyền.

## 2.3. Quy ước toán học của bảy phương pháp mã hóa đường truyền

Vì các giáo trình truyền thông số có thể khác nhau về quy ước phân cực (ví dụ quy ước Manchester G.E. Thomas so với IEEE 802.3), toàn bộ hệ thống tuân thủ nhất quán quy ước chuẩn hóa với biên độ danh định $A > 0\,\text{V}$ được tổng hợp trong Bảng 2.1 và phân tích chi tiết dưới đây.

| Kỹ thuật mã hóa | Quy tắc mã hóa và trạng thái khởi tạo | Tập mức ($\text{V}$) | $R_s / R_b$ | Đệm bit |
|---|---|---|---|---|
| **NRZ-L** | $0 \mapsto -A,\; 1 \mapsto +A$ (không nhớ) | $\{-A, +A\}$ | $1$ | Không |
| **NRZ-I** | Khởi tạo $a_{-1} = -A$; đảo mức khi gặp `1`, giữ khi gặp `0` | $\{-A, +A\}$ | $1$ | Không |
| **Manchester** | Quy ước IEEE 802.3: $0 \mapsto (+A, -A),\; 1 \mapsto (-A, +A)$ | $\{-A, +A\}$ | $2$ | Không |
| **Diff. Manchester** | Khởi tạo $e_{-1} = -A$; đảo đầu bit khi `0`, giữ khi `1`, luôn đảo giữa bit | $\{-A, +A\}$ | $2$ | Không |
| **2B1Q** | Mã Gray MSB trước: `00`$\mapsto -3A$, `01`$\mapsto -A$, `11`$\mapsto +A$, `10`$\mapsto +3A$ | $\{\pm A, \pm 3A\}$ | $1/2$ | Bội 2 |
| **8B6T** | Bảng 256 mục IEEE 802.3 Annex 23A; $D_0=0$; khối $+1$ luân phiên đảo cực giữ $D \in \{0,1\}$ | $\{-A, 0, +A\}$ | $3/4$ | Bội 8 |
| **MLT-3** | Chu trình $[0, +A, 0, -A]$ từ chỉ số $0$; tiến modulo 4 khi gặp `1`, giữ khi gặp `0` | $\{-A, 0, +A\}$ | $1$ | Không |

: Bảng 2.1. Tổng hợp quy ước toán học, tập mức điện áp và tỷ số tốc độ của bảy kỹ thuật mã hóa đường truyền.

### 2.3.1. Nhóm mã hai mức NRZ-L và NRZ-I

`NRZ-L` (*Non-Return-to-Zero Level*) là mã cực tính không nhớ, ánh xạ trực tiếp $a_k = (2b_k - 1)A$ trong suốt chu kỳ bit $T_b$:

$$
x(t) = \sum_{k=0}^{K-1} a_k \, p_{T_b}(t - k T_b)
$$

với $p_T(t) = 1$ khi $0 \le t < T$ và bằng $0$ ở nơi khác. Dù đơn giản và có búp chính phổ lý thuyết đến $R_b$, `NRZ-L` không cân bằng DC và dễ mất chuyển mức trên chuỗi bit lặp dài. `NRZ-I` (*Non-Return-to-Zero Inverted*) cải thiện tính miễn nhiễm đảo cực tính dây dẫn bằng cách mã hóa thông tin vào sự chuyển mức tại đầu bit khi gặp bit `1` ($a_{-1} = -A$):

$$
a_k = (-1)^{b_k} a_{k-1} = (-A)(-1)^{\sum_{i=0}^{k} b_i}
$$

Tuy nhiên, `NRZ-I` vẫn không giải quyết được tình trạng mất chuyển mức và phát sinh thành phần DC trên chuỗi bit `0` kéo dài.

### 2.3.2. Nhóm mã hai pha Manchester và Differential Manchester

`Manchester` (quy ước IEEE 802.3) chia mỗi chu kỳ bit thành hai nửa chu kỳ (*chip*) dài $T_s = T_b/2$, ánh xạ $0 \mapsto (+A, -A)$ và $1 \mapsto (-A, +A)$:

$$
x(t) = \sum_{k=0}^{K-1} (1 - 2b_k)A \left[ p_{T_b/2}(t - kT_b) - p_{T_b/2}\left(t - kT_b - \frac{T_b}{2}\right) \right]
$$

Do luôn có sườn chuyển mức tại chính giữa mỗi bit và tổng tích phân điện áp trên từng chu kỳ bit bằng đúng $0$, `Manchester` vừa tự đồng bộ tốt vừa triệt tiêu tuyệt đối thành phần DC trên mọi chuỗi hữu hạn, đổi lại tốc độ chip và độ rộng phổ tăng gấp đôi ($R_s = 2 R_b$). `Differential Manchester` kết hợp thêm mã hóa vi sai ở đầu bit (đảo khi gặp `0`, giữ khi gặp `1`, khởi tạo nửa sau $e_{-1} = -A$):

$$
e_k = (-A)(-1)^{\sum_{i=0}^{k} b_i}, \qquad f_k = -e_k
$$

với $f_k$ là mức nửa đầu và $e_k$ là mức nửa sau của bit $k$, giúp đạt đồng thời cân bằng DC tuyệt đối, mật độ chuyển mức cao và miễn nhiễm đảo cực tính.

### 2.3.3. Nhóm mã đa mức và mã khối: 2B1Q, 8B6T và MLT-3

`2B1Q` (*2 Binary 1 Quaternary*) nhóm mỗi 2 bit (MSB trước, đệm phải 1 bit `0` nếu lẻ) thành một ký hiệu PAM-4 theo mã Gray $\{-3A, -A, +A, +3A\}$ với $R_s = 0.5 R_b$. Mã Gray giúp hai mức kề nhau chỉ khác nhau đúng 1 bit nhằm giảm lỗi khi nhiễu nhỏ làm nhầm mức lân cận. Lưu ý rằng ở cùng biên độ đơn vị $A$, công suất trung bình kỳ vọng của `2B1Q` trên bit ngẫu nhiên đều là $\frac{9 + 1 + 1 + 9}{4} A^2 = 5 A^2$, cao gấp 5 lần so với nhóm NRZ/Manchester ($A^2$).

`8B6T` (*8 Binary 6 Ternary*, chuẩn IEEE Std 802.3 Clause 23 / Annex 23A dùng cho 100BASE-T4) ánh xạ từng octet 8 bit (đệm phải tới bội 8 nếu cần) thành 6 ký hiệu tam phân $\{-A, 0, +A\}$ với $R_s = 0.75 R_b$ và $T_s = \frac{4}{3} T_b$. Trong 256 từ mã chuẩn tắc (*canonical*), có đúng 134 từ mã có trọng số $w_m = 0$ và 122 từ mã có trọng số $w_m = +1$. Theo quy tắc kiểm soát *running disparity* (Clause 23.2.1.2.1) với $D_0 = 0$: các khối có $w_m = 0$ phát nguyên bản và giữ $D_{m+1} = D_m$; các khối có $w_m = +1$ phát nguyên bản khi $D_m = 0$ ($D_{m+1} = 1$) và bị đảo dấu toàn bộ thành $-A \cdot c_m$ khi $D_m = 1$ ($D_{m+1} = 0$). Nhờ đó, tại mọi biên khối 6T, biến *running disparity* luôn bị chặn chặt trong $D_m \in \{0, 1\}$.

`MLT-3` (*Multi-Level Transmit 3*) sử dụng máy trạng thái hữu hạn 4 trạng thái theo chu trình $C = [0, +A, 0, -A]$ khởi tạo tại chỉ số $q_{-1} = 0$. Khi gặp bit `1`, chỉ số tiến lên $q_k = (q_{k-1} + 1) \bmod 4$; khi gặp bit `0`, chỉ số giữ nguyên. Hai trạng thái $0\,\text{V}$ (chỉ số 0 và 2) mang hướng chuyển tiếp khác nhau nên không được gộp chung. Trên chuỗi toàn bit `1`, `MLT-3` tạo chu kỳ $4 T_b$ (tần số cơ bản $R_b/4$, bằng một nửa `NRZ-I`), giúp giảm đáng kể phổ cao tần và nhiễu điện từ (EMI), dù vẫn cần cơ chế phụ trợ (như 4B/5B và scrambler trong 100BASE-TX) để tránh chuỗi `0` kéo dài.

## 2.4. Phân tích tín hiệu miền thời gian và miền tần số (FFT & PSD)

Trên miền thời gian, bản ghi rời rạc $x[n]$ ($n = 0, \dots, N-1$) nhận giá trị hằng trên mỗi khoảng $N_{\text{sps}}$ mẫu. Khi vẽ đồ thị bậc thang (*step stairs*), điểm kết thúc phải tại $T_{\text{obs}} = N / F_s$ chỉ được bổ sung trên mảng tọa độ hiển thị để giữ trọn độ rộng ký hiệu cuối cùng mà không làm thay đổi số mẫu $N$ đưa vào phân tích phổ.

Trên miền tần số, phép biến đổi Fourier rời rạc thực (`numpy.fft.rfft`) tính $X[k] = \sum_{n=0}^{N-1} x[n] e^{-j 2\pi k n / N}$ tại các bin $k = 0, 1, \dots, \lfloor N/2 \rfloor$ ứng với tần số $f_k = k \Delta f$ và độ phân giải $\Delta f = F_s / N$ ($\text{Hz}$). Do tính đối xứng liên hợp của tín hiệu thực, hệ số trọng số một phía $c[k]$ được định nghĩa chính xác như sau:

$$
c[k] = \begin{cases}
1, & k = 0 \text{ (DC)} \\
1, & k = N/2 \text{ khi } N \text{ chẵn (Nyquist)} \\
2, & \text{các bin tần số dương ghép cặp còn lại}
\end{cases}
$$

(với trường hợp biên $N = 1$ thì $c = [1]$). Phổ biên độ một phía không nhân cửa sổ và không *zero-padding* ngầm có đơn vị Volt ($\text{V}$):

$$
A_{\text{1-sided}}[k] = \frac{c[k] \cdot |X[k]|}{N} \quad (\text{V})
$$

Để đánh giá phân bố công suất trên mỗi đơn vị băng thông ($\text{V}^2/\text{Hz}$), hệ thống sử dụng ước lượng **Periodogram PSD một phía bảo toàn DC** (không khử trung bình mặc định). Với cửa sổ thực $w[n]$ (`boxcar` $w[n] = 1$ hoặc `hann` tuần hoàn $w[n] = 0.5 - 0.5\cos(2\pi n / N)$) có năng lượng $U_w = \sum_{n=0}^{N-1} w^2[n] > 0$:

$$
P_{xx}[k] = \frac{c[k] \cdot |\text{rfft}(x \cdot w)[k]|^2}{F_s \sum_{n=0}^{N-1} w^2[n]} \quad \left(\frac{\text{V}^2}{\text{Hz}}\right)
$$

Biểu thức chuẩn hóa này thỏa mãn chính xác **định lý Parseval rời rạc** theo tổng bin có trọng số cửa sổ:

$$
\sum_{k=0}^{\lfloor N/2 \rfloor} P_{xx}[k] \cdot \Delta f = \frac{\sum_{n=0}^{N-1} (x[n]w[n])^2}{\sum_{n=0}^{N-1} w^2[n]}
$$

Khi dùng cửa sổ chữ nhật (`boxcar`), vế phải chính là công suất trung bình thực đo $\frac{1}{N}\sum_{n=0}^{N-1} x^2[n]$; còn khi dùng cửa sổ `hann`, vế phải là công suất trung bình có trọng số $w^2[n]$ chứ không đồng nhất với công suất chưa nhân cửa sổ. Về bản chất thống kê, cần phân biệt rõ rằng Periodogram trên một bản ghi hữu hạn là một ước lượng ngẫu nhiên có phương sai nội tại và rò rỉ phổ biên, **không phải** mật độ phổ công suất kỳ vọng lý thuyết (*ensemble PSD*) trên quá trình ngẫu nhiên vô hạn.

## 2.5. Phân tích thành phần một chiều (DC)

Các chỉ số thành phần một chiều luôn được tính trực tiếp trên bản ghi gốc chưa nhân cửa sổ $x[0 \dots N-1]$ để không bị sai lệch bởi trọng số biên của cửa sổ Hann. Các đại lượng gồm điện áp trung bình có dấu $\bar{x} = \frac{1}{N}\sum_{n=0}^{N-1} x[n]$ ($\text{V}$), công suất DC $P_{\text{DC}} = \bar{x}^2$ ($\text{V}^2$), tổng công suất trung bình $P_{\text{total}} = \frac{1}{N}\sum_{n=0}^{N-1} x^2[n]$ ($\text{V}^2$), và tỷ phần công suất DC:

$$
\eta_{\text{DC}} = \begin{cases}
\dfrac{P_{\text{DC}}}{P_{\text{total}}}, & P_{\text{total}} > 0 \\
0, & P_{\text{total}} = 0
\end{cases}
$$

Hệ thống kết luận tín hiệu có thành phần DC đáng kể khi thỏa điều kiện chặt $(P_{\text{total}} > 0) \land (\eta_{\text{DC}} > \theta)$, với ngưỡng mặc định $\theta = 0.01$ ($1\%$). Nhánh bảo vệ $P_{\text{total}} = 0$ giúp xử lý an toàn trường hợp `MLT-3` trên chuỗi toàn bit `0` mà không phát sinh cảnh báo chia cho 0.

## 2.6. Mô hình trôi đường nền RC (Baseline Wandering)

Mạch ghép xoay chiều (tụ nối tầng hoặc biến áp cách ly) hoạt động như một bộ lọc thông cao RC bậc nhất với hằng số thời gian $\tau = (\tau / T_b) \cdot T_b$ ($\text{s}$). Trong miền thời gian rời rạc tại tần số lấy mẫu $F_s$, mô hình nhân quả bậc nhất với điều kiện đầu $b[-1] = 0\,\text{V}$ được biểu diễn bởi:

$$
\alpha = e^{-1 / (F_s \tau)}, \qquad \beta = 1 - \alpha = -\text{expm1}\left(-\frac{1}{F_s \tau}\right)
$$

$$
b[n] = \alpha \, b[n-1] + \beta \, x[n], \qquad y[n] = x[n] - b[n]
$$

trong đó $b[n]$ là đường nền tích lũy ước lượng và $y[n]$ là tín hiệu thu sau ghép xoay chiều. Khi đầu vào duy trì mức hằng $x[n] = +A$, nghiệm giải tích đóng là $b[n] = A(1 - \alpha^{n+1})$ và $y[n] = A\alpha^{n+1}$, phản ánh trực tiếp hiện tượng suy giảm mũ biên độ (*droop*) trên các chuỗi bit lặp dài và vọt lố (*overshoot*) khi tín hiệu đảo dấu đột ngột.

## 2.7. Mô hình lệch xung nhịp vòng hở (Clock Desynchronization)

Tại máy thu lý tưởng, tín hiệu được lấy mẫu tại chính giữa mỗi khoảng ký hiệu/chip $t_j^{\text{nom}} = (j + 0.5) T_s$ ($j = 0, \dots, M-1$). Khi bộ dao động thu có sai lệch tần số tương đối $\varepsilon = \text{ppm} \times 10^{-6}$ ($\varepsilon > -1$) và sai lệch pha ban đầu $\varphi$ (theo phần của $T_s$), chu kỳ lấy mẫu thu là:

$$
T_r = \frac{T_s}{1 + \varepsilon}, \qquad t_j = (j + 0.5) T_r + \varphi T_s
$$

Trong mô hình **lấy mẫu vòng hở số điểm cố định** (không có vòng khóa pha PLL/CDR), chỉ những thời điểm thỏa mãn $0 \le t_j < T_{\text{obs}}$ mới được coi là hợp lệ (`valid`), các điểm ngoài miền được đánh dấu `invalid` mà không cắt ép về biên. Với mỗi điểm hợp lệ, chỉ số mẫu $n_j = \lfloor t_j F_s \rfloor$ được dùng để đọc điện áp và lượng tử hóa về mức gần nhất trong bảng chữ cái điện áp của mã (khi hòa điểm giữa hai mức, quy ước chọn mức thấp hơn). Hai chỉ số đo được tách bạch tuyệt đối: **trượt ô thời gian** (`slips`: $\lfloor t_j / T_s \rfloor \ne j$) và **sai khác mức quyết định** (`mismatch`: mức lượng tử hóa khác mức phát dự kiến $v_j$). Cần nhấn mạnh rằng trượt ô thời gian không nhất thiết gây sai khác mức quyết định, và tỷ lệ sai khác mức quyết định **không phải** là tỷ lệ lỗi bit (BER) đầu-cuối của một bộ thu phát hoàn chỉnh.

# CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

## 3.1. Phân tích yêu cầu chức năng và phi chức năng

Hệ thống được đặc tả bởi `18` yêu cầu chức năng (`FR-01` đến `FR-18`, chi tiết ma trận truy vết tại Phụ lục B) chia thành năm nhóm chính:

- **Nhóm đầu vào (`FR-01`..`FR-02`):** Nhập chuỗi bit thủ công ASCII `0`/`1` (bỏ qua khoảng trắng ASCII, từ chối chuỗi rỗng, ký tự lạ, chữ số full-width Unicode và vượt quá `4096` bit) cùng bộ sinh chuỗi xác định 5 chế độ (`random`, `all_zeros`, `all_ones`, `alternating`, `long_runs`) sử dụng `seed` cục bộ `0..2³²−1`.
- **Nhóm mã hóa đường truyền (`FR-03`..`FR-09`):** Cài đặt đủ bảy mã `NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T` (bảng mã chuẩn 256 mục IEEE 802.3 Annex 23A) và `MLT-3` với quy tắc đệm phải tường minh không cắt bỏ dữ liệu.
- **Nhóm thời gian, phổ và DC (`FR-10`..`FR-13`):** Dạng sóng bậc thang (`ms`/`s`, ranh giới $T_b$/$T_s$, tô gạch chéo vùng đệm), phổ biên độ một phía FFT ($\text{V}$), Periodogram PSD bảo toàn DC ($\text{V}^2/\text{Hz}$) và phát hiện DC theo ngưỡng tùy chỉnh.
- **Nhóm suy giảm kênh truyền (`FR-14`..`FR-15`):** Mô phỏng trôi đường nền RC bậc nhất nhân quả ($\tau/T_b \in [0.25, 128]$) và mô phỏng lệch xung nhịp vòng hở (`ppm` $\in [-50{,}000, +50{,}000]$, pha $\varphi \in [-0.49, +0.49]$) hỗ trợ cả nguồn lý tưởng và nguồn sau ghép RC.
- **Nhóm giao diện, so sánh và xuất dữ liệu (`FR-16`..`FR-18`):** Bảng điều khiển Streamlit tiếng Việt chống hiển thị kết quả cũ khi lỗi, so sánh đa mã công bằng dùng chung đệm bội 8 bit, và xuất tệp CSV (tạo theo yêu cầu — *lazy*) cùng ảnh PNG `150 DPI` hoàn toàn trên bộ nhớ.

Các yêu cầu phi chức năng trọng tâm gồm khả năng vận hành cục bộ ngoại tuyến đa nền tảng, tách biệt tầng kiến trúc (không import Streamlit hay Matplotlib `pyplot` trong các module lõi), bất biến dữ liệu ở mọi biên module, kiểm soát ngân sách tối đa `600,000` mẫu trước khi cấp phát bộ nhớ, đóng mọi đối tượng `Figure` sau khi kết xuất để chống rò rỉ bộ nhớ, và thiết kế trợ năng trực quan không chỉ dựa vào màu sắc.

## 3.2. Kiến trúc tổng thể và phân chia module

Hệ thống áp dụng kiến trúc phân tầng một chiều (Hình 3.1). Điểm khởi chạy `app.py` chỉ gọi hàm `run_app()` trong `src/linecoding/ui.py`. Tầng giao diện `ui.py` điều phối các module lõi thuần NumPy (`models.py`, `bitstream.py`, `waveform.py`, `spectrum.py`, `channel.py`) và tầng dựng đồ thị thuần túy `plots.py`. Toàn bộ lõi tính toán không phụ thuộc Streamlit, cho phép kiểm thử tự động độc lập và thực thi hàng loạt thí nghiệm qua tập lệnh dòng lệnh.

![Hình 3.1. Kiến trúc phân tầng và quan hệ phụ thuộc giữa các module hệ thống.](../assets/diagrams/diag01_architecture.png)

Trách nhiệm cụ thể của từng module sản phẩm được tổng hợp trong Bảng 3.1.

| Module | Trách nhiệm chính | Phụ thuộc ngoài |
|---|---|---|
| `models.py` | Hằng số đặc tả, 5 `StrEnum`, hàm xác thực, `SCHEME_SPECS`, 6 dataclass bất biến | `numpy` |
| `bitstream.py` | Phân tích chuỗi ASCII `parse_bits`, bộ sinh xác định `generate_bits`, đệm phải `pad_bits_right` | `numpy` |
| `encoders.py` | Nạp và kiểm chứng bảng mã `8B6T` qua `importlib.resources`, 7 bộ mã hóa mức, `ENCODER_REGISTRY` | `numpy` |
| `waveform.py` | Xây dựng dạng sóng `build_waveform` và điểm vào thống nhất `encode` kèm kiểm tra ngân sách mẫu | `numpy` |
| `spectrum.py` | Phổ biên độ `amplitude_spectrum`, Periodogram PSD `periodogram`, chỉ số `dc_metrics` | `numpy` |
| `channel.py` | Quét khối RC $O(N)$ `simulate_baseline`, lấy mẫu xung nhịp hữu tỷ `simulate_clock` | `numpy` |
| `plots.py` | 5 hàm dựng đối tượng `matplotlib.figure.Figure` thuần túy và `figure_to_png_bytes` | `numpy`, `matplotlib` |
| `ui.py` | Điều phối `execute_simulation`, `compare_schemes`, `signal_to_csv_bytes`, giao diện 5 tab | `streamlit`, `pandas`, `matplotlib`, `numpy` |

: Bảng 3.1. Phân chia trách nhiệm và phụ thuộc của các module sản phẩm trong gói `linecoding`.

## 3.3. Thiết kế hợp đồng dữ liệu và kiểm soát tài nguyên

Mọi cấu trúc kết quả truyền qua biên module đều được khai báo bằng `@dataclass(frozen=True, slots=True)` kèm kiểm tra bất biến ngay trong `__post_init__`: `LevelEncodingResult`, `EncodedSignal`, `DCMetrics`, `BaselineResult`, `ClockDesyncResult`, `SimulationConfig` và `SimulationBundle`. Toàn bộ mảng NumPy lưu trong các đối tượng kết quả được sao chép sở hữu độc lập và đánh dấu chỉ đọc (`flags.writeable = False`), loại trừ triệt để rủi ro đột biến dữ liệu ngoài ý muốn giữa các tầng.

Để bảo vệ bộ nhớ và độ ổn định số học, tầng xác thực áp dụng các ngưỡng cứng: độ dài bit `1..4096` (vì `4096` chia hết cho `8` nên đệm phải không bao giờ vượt trần), $R_b \in [10, 100{,}000]\,\text{bit/s}$, $A \in [0.1, 5.0]\,\text{V}$, ngân sách mẫu tối đa `MAX_GENERATED_SAMPLES = 600,000` (tải cực đại trên giao diện là $4096 \times 120 = 491{,}520$ mẫu) được kiểm tra trước khi cấp phát mảng. Mọi đầu vào kiểu `bool`, số phức (`complex`/`complexfloating`), `NaN`/`Inf`, mảng khác 1 chiều hoặc chữ số Unicode full-width (`０１`) đều bị từ chối tường minh bằng `TypeError` hoặc `ValueError`.

## 3.4. Thiết kế các luồng xử lý hệ thống

Luồng xử lý tổng thể của một phiên mô phỏng được minh họa ở Hình 3.2. Mọi tham số cấu hình trên thanh bên đều đi qua biểu mẫu `st.form("simulation_form")` và chỉ kích hoạt tính toán khi người dùng nhấn nút `"Áp dụng / Mô phỏng"`. Nếu dữ liệu đầu vào không hợp lệ, hệ thống lập tức xóa sạch kết quả cũ (`active_bundle = None`) và bộ đệm CSV đã chuẩn bị (`prepared_csv_bytes = None`), sau đó chỉ hiển thị thông báo lỗi tiếng Việt nhằm ngăn chặn hoàn toàn tình trạng hiển thị nhầm kết quả cũ (*stale results*).

![Hình 3.2. Luồng xử lý mô phỏng chính từ biểu mẫu đầu vào tới 5 tab bảng điều khiển.](../assets/diagrams/diag02_main_workflow.png)

Bên trong hàm `encode()` (Hình 3.3), chuỗi bit đầu vào được kiểm tra tính chia hết của `pad_to_bits` với `group_bits`, đệm phải đúng một lần, đối chiếu ngân sách `600,000` mẫu trước khi cấp phát, tra cứu bảng đăng ký `ENCODER_REGISTRY` cho bảy mã đường truyền và mở rộng thành chuỗi mẫu thời gian $x[n]$ chỉ đọc.

![Hình 3.3. Luồng mã hóa đường truyền, kiểm soát đệm bit và tạo dạng sóng rời rạc.](../assets/diagrams/diag03_line_coding_flow.png)

Đối với phân tích miền tần số và thành phần DC (Hình 3.4), cả ba hàm `amplitude_spectrum`, `periodogram` và `dc_metrics` đều sử dụng chung bộ trích xuất `_extract_samples_and_fs` bảo đảm tính thực và hữu hạn của mảng đầu vào, đồng thời tách bạch nhánh không cửa sổ (cho FFT biên độ và chỉ số DC) với nhánh nhân cửa sổ `boxcar`/`hann` (cho Periodogram PSD bảo toàn DC).

![Hình 3.4. Luồng phân tích phổ biên độ FFT, Periodogram PSD và chỉ số thành phần DC.](../assets/diagrams/diag04_fft_psd_flow.png)

Luồng mô phỏng trôi đường nền RC (Hình 3.5) tự động chọn giữa truy hồi trực tiếp (khi $N \le 256$) và thuật toán quét song song theo khối 256 mẫu kèm lan truyền giá trị nhớ (*carry*) giữa các khối khi $N > 256$, giữ độ phức tạp $O(N)$ nhưng tăng tốc đáng kể trong Python thuần NumPy.

![Hình 3.5. Luồng mô phỏng trôi đường nền RC bậc nhất nhân quả bằng kỹ thuật quét khối.](../assets/diagrams/diag05_baseline_flow.png)

Luồng mô phỏng lệch xung nhịp vòng hở (Hình 3.6) chuyển đổi chính xác `ppm` và `phase` sang phân số hữu tỷ `fractions.Fraction`, thực hiện so sánh biên $[0, Nq)$ và chia nguyên `// q` hoàn toàn trên số nguyên để đảm bảo chỉ số trượt ô `valid_idx // sps` nhất quán 100% với mẫu điện áp thực sự đọc được.

![Hình 3.6. Luồng mô phỏng lệch xung nhịp thu vòng hở sử dụng số học hữu tỷ chính xác.](../assets/diagrams/diag06_clock_flow.png)

Cuối cùng, vòng đời xuất tệp CSV theo yêu cầu (*Lazy CSV Export*, Hình 3.7) được thiết kế dưới dạng máy trạng thái trong `st.session_state`: chỉ tuần tự hóa dữ liệu khi người dùng chủ động nhấn `"Chuẩn bị tệp CSV"`, tái sử dụng bộ đệm duy nhất khi cấu hình không đổi và tự động hủy bỏ ngay khi cấu hình thay đổi hoặc phát sinh lỗi xác thực.

![Hình 3.7. Sơ đồ trạng thái vòng đời xuất tệp CSV theo yêu cầu (Lazy CSV Export).](../assets/diagrams/diag07_lazy_csv_lifecycle.png)

## 3.5. Thiết kế giao diện tương tác

Giao diện tiếng Việt bố trí theo dạng hai cột (`layout="wide"`). Thanh bên chứa biểu mẫu cấu hình mô phỏng gồm ba phân mục (*Nguồn dữ liệu nhị phân*, *Mã đường truyền & lấy mẫu*, *Phổ, đường nền RC & xung nhịp*) và nhóm tùy chọn khung nhìn đồ thị cập nhật tức thì mà không cần chạy lại lõi DSP. Khu vực chính hiển thị thông báo đệm bit (nếu có), lưới 5 chỉ số tóm tắt bố trí `3 + 2` cột (bảo đảm không cắt chữ ngay cả trên màn hình hẹp `768×900`) và 5 tab một hàng: `1. Dạng sóng`, `2. Phổ FFT & PSD`, `3. Trôi đường nền RC`, `4. Lệch xung nhịp`, và `5. So sánh & Xuất dữ liệu`. Hình 3.8 minh họa giao diện thực tế của bảng điều khiển tại Tab 1.

![Hình 3.8. Giao diện thực tế bảng điều khiển Streamlit tại Tab 1 — Dạng sóng miền thời gian.](../../docs/assets/screenshots/dashboard_tab1_waveform.png)

# CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG

## 4.1. Công nghệ sử dụng và đóng gói phần mềm

Hệ thống được triển khai trên `Python 3.12.10` theo chuẩn bố cục `src/` và tệp cấu hình `pyproject.toml` (`setuptools >= 68`), đóng gói phiên bản phát hành **`v1.0.0`** kèm dữ liệu nội bộ `codebook_8b6t.csv` nạp qua `importlib.resources` để chạy độc lập với thư mục làm việc hiện tại. Tập thư viện runtime được giữ tối giản và khóa phiên bản trong `requirements-lock.txt`: `numpy==2.5.5`, `matplotlib==3.11.2`, `pandas==2.3.3` và `streamlit==1.68.0`. Các công cụ kiểm thử và đối chiếu (`pytest==9.2.0`, `ruff==0.17.6`, `scipy==1.18.1`) chỉ nằm trong nhóm phụ thuộc phát triển; mã nguồn sản phẩm tuyệt đối không import `scipy`.

## 4.2. Triển khai bộ sinh chuỗi bit và bảy bộ mã hóa vector hóa

Trong `bitstream.py`, hàm `parse_bits` loại bỏ khoảng trắng ASCII, từ chối mọi ký tự ngoài `{'0', '1'}` (bao gồm cả chữ số Unicode full-width) và chuyển đổi trực tiếp sang mảng `uint8` bằng `np.frombuffer` với độ phức tạp $O(K)$. Hàm `generate_bits` sử dụng bộ sinh ngẫu nhiên cục bộ `np.random.default_rng(seed)` không ảnh hưởng trạng thái toàn cục, đồng thời cấp phát chế độ `alternating` bằng `out = np.zeros(n, dtype=np.uint8); out[1::2] = 1` để tránh tràn số `uint8` khi độ dài vượt quá 256 bit (khắc phục lỗi kiểm toán `AUD-04`).

Trong `encoders.py`, toàn bộ bảy bộ mã hóa đều được vector hóa bằng NumPy với độ phức tạp $O(K_p)$ và luôn đặt lại trạng thái khởi tạo ở mỗi lời gọi độc lập:

- `NRZ-L` và `Manchester` sử dụng ánh xạ vector `np.where` và ghi xen kẽ hai nửa chip (`levels[0::2]`, `levels[1::2]`).
- `NRZ-I`, `Differential Manchester` và `MLT-3` khai thác tổng tích lũy `np.cumsum(padded_bits, dtype=np.int64)` kết hợp phép toán bit (`& 1` cho tính chẵn lẻ đảo cực và `& 3` cho chu trình 4 trạng thái MLT-3), tương đương toán học chính xác 100% với máy trạng thái tuần tự nhưng không cần vòng lặp Python.
- `2B1Q` định hình mảng thành `(-1, 2)` và tra bảng ánh xạ Gray `[-3A, -A, +3A, +A]`.
- `8B6T` nạp và lưu đệm bảng mã `codebook_8b6t.csv` (kiểm tra tự động đủ 256 khóa `00..FF`, phân bố trọng số `134` mã trọng số `0` và `122` mã trọng số `+1`, cùng tính duy nhất của toàn bộ `378` từ mã phát hợp lệ). Cơ chế kiểm soát *running disparity* được vector hóa bằng cách tính tổng tích lũy số lần xuất hiện của các khối trọng số `+1`: các khối có trọng số `+1` rơi vào lần xuất hiện chẵn sẽ tự động nhân hệ số `-amplitude_v`, đảm bảo $D \in \{0, 1\}$ tại mọi biên khối.

## 4.3. Triển khai bộ tạo dạng sóng, phân tích phổ và chỉ số DC

Hàm `encode()` trong `waveform.py` xác thực điều kiện `pad_to_bits % spec.group_bits == 0` trước khi đệm phải duy nhất một lần và kiểm tra ngân sách $N \le 600{,}000$ trước khi cấp phát bộ nhớ (khắc phục `AUD-06`). Dạng sóng rời rạc được tạo bằng `np.repeat(levels_v, sps)` và lưới thời gian `np.arange(N, dtype=np.float64) / Fs`.

Module `spectrum.py` cài đặt `amplitude_spectrum` và `periodogram` trên nền `np.fft.rfft` và `np.fft.rfftfreq` với độ phức tạp $O(N \log N)$. Hàm `_onesided_factors` xử lý chính xác cả $N$ chẵn (bin Nyquist không nhân đôi), $N$ lẻ (bin cao nhất có cặp đối xứng nên nhân đôi) và trường hợp biên $N = 1$. Hàm `periodogram` từ chối nghiêm ngặt mảng cửa sổ số phức (khắc phục `AUD-03`), không khử trung bình mặc định để bảo toàn hoàn toàn công suất DC và hỗ trợ cả cửa sổ `boxcar` lẫn `hann` tuần hoàn.

## 4.4. Triển khai mô phỏng kênh truyền với độ chính xác số học cao

Trong `channel.py`, bộ lọc thông cao RC sử dụng `beta = -math.expm1(-1.0 / (fs * tau))` thay cho `1.0 - math.exp(...)` để tránh triệt tiêu chữ số có nghĩa (*catastrophic cancellation*) khi hằng số thời gian $F_s \tau$ rất lớn. Với $N > 256$, hàm `_compute_rc_baseline` chia dữ liệu thành các khối 256 mẫu, tính quét vector hóa nội khối trước rồi lan truyền giá trị nhớ qua tối đa $\lceil 600{,}000 / 256 \rceil = 2{,}344$ bước vô hướng, cho kết quả khớp nghiệm tuần tự trực tiếp đến $10^{-12}$ mà vẫn duy trì tốc độ cao trong Python thuần NumPy.

Đối với lệch xung nhịp vòng hở, kiểm toán độc lập `AUD-02` trước đây từng phát hiện phép làm tròn dấu phẩy động với dung sai `1e-12` gây sai lệch `-1` mẫu trên `71/195` điểm biên nguyên ở cấu hình `ppm = +50,000`, `SPB = 120`, `4096` bit. Phiên bản hiện tại giải quyết triệt để vấn đề này trong `_exact_clock_sample_positions` bằng số học hữu tỷ chính xác `fractions.Fraction(str(...))`: biểu diễn tọa độ mẫu dưới dạng $u_j = t_j F_s = (p_a j + p_b) / q$ với $q = \text{lcm}(q_a, q_b)$, sau đó thực hiện kiểm tra miền hợp lệ $0 \le p_a j + p_b < N q$ và chia nguyên `// q` hoàn toàn trên số nguyên (vector hóa `int64` khi an toàn, tự động chuyển sang số nguyên độ chính xác tùy ý khi mẫu số rất lớn). Từ đồng nhất thức $\lfloor (t_j F_s) / N_{\text{sps}} \rfloor = \lfloor t_j F_s \rfloor \text{ div } N_{\text{sps}}$, chỉ số trượt ô luôn nhất quán 100% với mẫu điện áp đọc được.

## 4.5. Triển khai trực quan hóa, so sánh đa mã và xuất dữ liệu

Mọi hàm dựng đồ thị trong `plots.py` khởi tạo trực tiếp `matplotlib.figure.Figure` (không sử dụng trạng thái toàn cục `pyplot`), dùng `ax.step(..., where="post")` có điểm kết thúc phải tại `s1 / Fs` và áp dụng sàn vẽ logarit `_PSD_DB_FLOOR_V2_HZ = 1e-15` chỉ trên bản sao hiển thị mà không làm biến đổi mảng PSD gốc. Trong `ui.py`, mọi lệnh kết xuất đồ thị đều nằm trong khối `try ... finally: plt.close(fig)` nhằm triệt tiêu rò rỉ bộ nhớ. Chức năng so sánh đa mã (`compare_schemes`) áp dụng đệm phải chung tới bội số của 8 bit để đảm bảo công bằng tuyệt đối về thời lượng và lưới tần số. Xuất CSV áp dụng cơ chế *Lazy CSV Export* (khắc phục `AUD-01`) chỉ tạo bộ đệm khi người dùng nhấn nút chuẩn bị, còn ảnh PNG `150 DPI` được kết xuất trực tiếp qua `io.BytesIO()` không ghi tệp tạm xuống đĩa. Hình 4.1 thể hiện giao diện thực tế Tab 2 hiển thị đồng thời phổ FFT, Periodogram PSD và bảng chỉ số DC.

![Hình 4.1. Giao diện thực tế Tab 2 — Phổ biên độ FFT, Periodogram PSD và bảng chỉ số thành phần DC.](../../docs/assets/screenshots/dashboard_tab2_spectrum.png)

# CHƯƠNG 5. KẾT QUẢ THỰC NGHIỆM VÀ ĐÁNH GIÁ

## 5.1. Môi trường và thiết kế thực nghiệm tái lập

Toàn bộ bộ thực nghiệm gồm `10` nhóm (`EXP-01` đến `EXP-10`) được thực thi tự động không qua Streamlit bằng tập lệnh `scripts/generate_experiments.py` trên máy `Windows 11 (10.0.22000, AMD64, Intel64 Family 6 Model 141)`, `Python 3.12.10`, `NumPy 2.5.5`, `Matplotlib 3.11.2`, `Pandas 2.3.3`, `Streamlit 1.68.0` và `SciPy 1.18.1`. Cấu hình chuẩn mặc định là $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$ ($F_s = 60{,}000\,\text{Hz}$) và `seed = 42`. Tất cả 12 hình vẽ khoa học và 9 bảng CSV tổng hợp đều được lưu trữ tái lập trong `docs/assets/`.

## 5.2. Kết quả mô phỏng dạng sóng miền thời gian (EXP-01)

Trên chuỗi 16 bit `1011001001101001` (chia hết cho 8 nên `pad_count = 0`, thời lượng chung $16.00\,\text{ms}$, $N = 960$ mẫu), Hình 5.1 và Bảng 5.1 đối chiếu trực quan cũng như định lượng bảy kỹ thuật mã hóa.

![Hình 5.1. So sánh dạng sóng miền thời gian của 7 kỹ thuật mã hóa trên chuỗi 16 bit `1011001001101001`.](../../docs/assets/waveforms/exp01_waveforms_16bit.png)

| Mã đường truyền | Số mức $M$ | Mẫu/mức (`sps`) | $R_s$ (baud) | $T_s$ (ms) | Trung bình DC (V) | Công suất $P$ ($\text{V}^2$) | Số chuyển mức | Chuyển/bit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NRZ-L | 16 | 60 | 1000.00 | 1.0000 | +0.000000 | 1.000000 | 10 | 0.6250 |
| NRZ-I | 16 | 60 | 1000.00 | 1.0000 | +0.125000 | 1.000000 | 7 | 0.4375 |
| Manchester | 32 | 30 | 2000.00 | 0.5000 | +0.000000 | 1.000000 | 21 | 1.3125 |
| Diff. Manchester | 32 | 30 | 2000.00 | 0.5000 | +0.000000 | 1.000000 | 24 | 1.5000 |
| 2B1Q | 8 | 120 | 500.00 | 2.0000 | +1.000000 | 6.000000 | 6 | 0.3750 |
| 8B6T | 12 | 80 | 750.00 | 1.3333 | +0.083333 | 0.583333 | 8 | 0.5000 |
| MLT-3 | 16 | 60 | 1000.00 | 1.0000 | -0.187500 | 0.562500 | 7 | 0.4375 |

: Bảng 5.1. Kết quả đo dạng sóng miền thời gian trên chuỗi 16 bit (`exp01_waveforms_summary.csv`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$).

Kết quả cho thấy rõ sự đánh đổi giữa tốc độ ký hiệu, mật độ chuyển mức và công suất phát: `Manchester` và `Differential Manchester` đạt tốc độ $2000\,\text{baud}$ cùng mật độ chuyển mức cao nhất (`1.3125` và `1.5000` chuyển/bit); `2B1Q` giảm tốc độ ký hiệu còn một nửa ($500\,\text{baud}$) nhưng công suất thực đo lên tới `6.000 V²` do sử dụng các mức $\pm 3\,\text{V}$; trong khi `8B6T` ($750\,\text{baud}$) và `MLT-3` ($1000\,\text{baud}$) có công suất thấp hơn (`0.583 V²` và `0.5625 V²`) nhờ sử dụng mức $0\,\text{V}$. Đáng chú ý, trên bản ghi ngắn 16 bit này, `8B6T` kết thúc ở trạng thái $D = 1$ nên vẫn tồn tại điện áp trung bình dư nhỏ `+0.083333 V`, minh họa chính xác rằng *running disparity* bị chặn trong $\{0, 1\}$ không đồng nghĩa DC bằng đúng `0` cho mọi chuỗi hữu hạn bất kỳ.

## 5.3. Kết quả phân tích phổ biên độ FFT và mật độ phổ công suất PSD (EXP-02 & EXP-03)

Trên cùng chuỗi 16 bit ($\Delta f = 62.5\,\text{Hz}$), Hình 5.2 trình bày phổ biên độ FFT một phía không nhân cửa sổ. Biên độ tại bin $f = 0\,\text{Hz}$ khớp chính xác tuyệt đối với $|\bar{x}|$ từ EXP-01 (ví dụ `2B1Q` có vạch DC `1.000 V`, `MLT-3` là `0.1875 V`, còn `Manchester` và `Differential Manchester` bằng `0.000 V`). Trong khi `2B1Q`, `8B6T` và `MLT-3` tập trung đỉnh phổ ở vùng tần số thấp (`0.125..0.1875 Rb`), nhóm `Manchester` đẩy đỉnh phổ lên vùng `0.6875..0.75 Rb` và trải rộng quá `2 Rb`.

![Hình 5.2. Phổ biên độ FFT một phía của 7 kỹ thuật mã hóa trên chuỗi 16 bit (`exp02_fft_16bit.png`).](../../docs/assets/spectra/exp02_fft_16bit.png)

Để đánh giá phân bố công suất trên bản ghi dài hơn, EXP-03 sử dụng chuỗi ngẫu nhiên `4096` bit (`seed = 42`, $N = 245{,}760$ mẫu, $\Delta f = 0.244141\,\text{Hz}$). Hình 5.3 so sánh Periodogram PSD cửa sổ `boxcar` của bảy mã, Hình 5.4 đối chiếu tác động của cửa sổ `boxcar` và `hann` trên `NRZ-L` và `Manchester`, và Bảng 5.2 trích số liệu kiểm chứng định lý Parseval cùng băng thông tích lũy 90% công suất ($\text{BW}_{90\%}$).

![Hình 5.3. So sánh mật độ phổ công suất Periodogram PSD của 7 mã trên chuỗi ngẫu nhiên 4096 bit (cửa sổ Boxcar).](../../docs/assets/spectra/exp03_psd_random_4096_boxcar.png)

![Hình 5.4. Đối chiếu Periodogram PSD giữa cửa sổ Boxcar và Hann trên NRZ-L và Manchester (4096 bit).](../../docs/assets/spectra/exp03_psd_hann_vs_boxcar.png)

| Mã đường truyền | Cửa sổ | PSD tại DC ($\text{V}^2/\text{Hz}$) | Tích phân Parseval ($\text{V}^2$) | Công suất kỳ vọng $P_w$ ($\text{V}^2$) | Sai số tương đối Parseval | $\text{BW}_{90\%} / R_b$ |
|---|---|---:|---:|---:|---:|---:|
| NRZ-L | boxcar | `3.164e-04` | 1.00000000 | 1.00000000 | `2.220e-16` | 0.8320 |
| NRZ-L | hann | `4.837e-05` | 1.00000000 | 1.00000000 | `0.000e+00` | 0.8235 |
| NRZ-I | boxcar | `7.910e-05` | 1.00000000 | 1.00000000 | `2.220e-16` | 0.8337 |
| Manchester | boxcar | `0.000e+00` | 1.00000000 | 1.00000000 | `0.000e+00` | 3.0398 |
| Diff. Manchester | boxcar | `0.000e+00` | 1.00000000 | 1.00000000 | `2.220e-16` | 3.0391 |
| 2B1Q | boxcar | `6.250e-03` | 4.99609375 | 4.99609375 | `1.778e-16` | 0.4214 |
| 2B1Q | hann | `1.912e-03` | 4.91913518 | 4.91913518 | `0.000e+00` | 0.4385 |
| 8B6T | boxcar | `0.000e+00` | 0.64062500 | 0.64062500 | `1.733e-16` | 0.9756 |
| MLT-3 | boxcar | `1.978e-05` | 0.49780273 | 0.49780273 | `1.115e-16` | 0.4958 |

: Bảng 5.2. Kiểm chứng định lý Parseval có trọng số cửa sổ và băng thông tích lũy 90% công suất trên chuỗi ngẫu nhiên 4096 bit (`exp03_psd_summary.csv`).

Kết quả xác nhận định lý Parseval rời rạc đạt độ chính xác dấu phẩy động máy ($\le 4.44 \times 10^{-16}$) trên toàn bộ 14 tổ hợp mã $\times$ cửa sổ. Đặc biệt, với cửa sổ `hann` trên `2B1Q`, tích phân Parseval bằng đúng `4.91913518 V²` khớp tuyệt đối công suất trung bình có trọng số cửa sổ $P_w = \sum (x[n]w[n])^2 / \sum w^2[n]$ (khác với công suất chưa nhân cửa sổ `4.99609375 V²`). Về hiệu quả nén phổ đo từ Periodogram `boxcar` chưa làm mượt trên bản ghi 4096 bit này, `2B1Q` hẹp nhất (`0.4214 Rb`), tiếp đến là `MLT-3` (`0.4958 Rb`), `NRZ-L` (`0.8320 Rb`), `NRZ-I` (`0.8337 Rb`), `8B6T` (`0.9756 Rb`), và rộng nhất là `Differential Manchester` (`3.0391 Rb`) cùng `Manchester` (`3.0398 Rb`).

## 5.4. Phân tích thành phần DC và mật độ chuyển mức (EXP-04 & EXP-05)

Khảo sát thành phần DC trên bốn mẫu chuỗi 256 bit (`all_zeros`, `all_ones`, `alternating`, `random` `seed=42`, ngưỡng $\theta = 0.01$) cho kết quả minh họa tại Hình 5.5 và Bảng 5.3.

![Hình 5.5. Tỷ phần công suất thành phần DC của 7 kỹ thuật mã hóa trên 4 mẫu chuỗi 256 bit (`exp04_dc_analysis.png`).](../../docs/assets/experiments/exp04_dc_analysis.png)

| Mã đường truyền | Toàn `0` (`mean` / `%DC`) | Toàn `1` (`mean` / `%DC`) | Xen kẽ `01` (`mean` / `%DC`) | Ngẫu nhiên 256b (`mean` / `%DC`) |
|---|---|---|---|---|
| NRZ-L | `-1.000 V` / **100.00%** | `+1.000 V` / **100.00%** | `+0.000 V` / 0.00% | `+0.039 V` / 0.15% |
| NRZ-I | `-1.000 V` / **100.00%** | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.039 V` / 0.15% |
| Manchester | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| Diff. Manchester | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| 2B1Q | `-3.000 V` / **100.00%** | `+1.000 V` / **100.00%** | `-1.000 V` / **100.00%** | `-0.141 V` / 0.42% |
| 8B6T | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% |
| MLT-3 | `+0.000 V` / 0.00% ($P=0$) | `+0.000 V` / 0.00% | `+0.000 V` / 0.00% | `+0.027 V` / 0.14% |

: Bảng 5.3. Điện áp trung bình và tỷ phần công suất DC trên 4 mẫu chuỗi 256 bit (`exp04_dc_analysis.csv`, $\theta = 0.01$).

Trên bốn kịch bản 256 bit thử nghiệm này, `Manchester`, `Differential Manchester` và `8B6T` đều cho kết quả đo tỷ phần DC bằng `0.00%`. Tuy nhiên, cần phân biệt bản chất khoa học: nhóm `Manchester` luôn cân bằng đúng `0` trên từng chu kỳ bit nên có DC bằng `0.00%` cho mọi bản ghi hữu hạn; còn `8B6T` đạt `0.00%` trên bốn cấu hình 256 bit này vì số khối trọng số `+1` đều chẵn (kết thúc ở $D = 0$), trong khi một bản ghi hữu hạn bất kỳ kết thúc ở $D = 1$ vẫn có thể tồn tại DC dư nhỏ bị chặn bởi $A / M_{\text{symbol}}$. Đặc biệt, `2B1Q` sinh tới `100.00%` công suất DC ngay cả trên chuỗi xen kẽ `0101...` vì mọi cặp `01` đều ánh xạ cố định thành `-1.0 V`. Với `MLT-3` trên chuỗi toàn `0`, tổng công suất bằng `0 V²` và được xử lý an toàn không báo lỗi.

Song song đó, EXP-05 khảo sát mật độ chuyển mức và đoạn điện áp hằng dài nhất trên năm mẫu chuỗi 256 bit (Hình 5.6). `Manchester` và `Differential Manchester` luôn giới hạn đoạn không chuyển mức tối đa chỉ bằng $1.0\,\text{ms}$ ($= T_b$) và đạt mật độ chuyển mức cao nhất (`1.5586` và `1.4805` chuyển/bit trên chuỗi ngẫu nhiên). `8B6T` cũng đảm bảo luôn có chuyển mức (tối đa `2.667 ms` trên chuỗi toàn `0`/toàn `1` và `6.667 ms` trên chuỗi ngẫu nhiên), trong khi `NRZ-L`, `NRZ-I`, `2B1Q` và `MLT-3` đều có thể rơi vào trạng thái `0` chuyển mức suốt toàn bộ `256 ms` trên các chuỗi lặp bất lợi.

![Hình 5.6. Mật độ chuyển mức của 7 kỹ thuật mã hóa trên 5 mẫu chuỗi 256 bit (`exp05_transitions.png`).](../../docs/assets/experiments/exp05_transitions.png)

## 5.5. Kết quả mô phỏng trôi đường nền RC (EXP-06)

EXP-06 khảo sát hai chuỗi 64 bit (`long_runs_32x2` và `all_ones_64`) với $\tau/T_b \in \{2.0, 8.0, 32.0\}$. Hình 5.7 minh họa ảnh hưởng rõ rệt của hằng số thời gian $\tau/T_b$ trên `NRZ-L`: khi giảm $\tau/T_b$ từ `32` xuống `2`, độ lệch đường nền cực đại $\max|b(t)|$ tăng từ `0.632 V` lên `1.000 V`, và tại thời điểm chuyển từ 32 bit `0` sang 32 bit `1`, điện áp thu vọt lố lên tới `+1.983 V` trước khi tụt nhanh về `0 V`.

![Hình 5.7. Ảnh hưởng của hằng số thời gian τ/Tb đến trôi đường nền RC trên NRZ-L (chuỗi long runs 32×2).](../../docs/assets/experiments/exp06_baseline_tau_sweep.png)

So sánh trực tiếp giữa các mã trên chuỗi 64 bit toàn `1` tại $\tau/T_b = 8.0$ (Hình 5.8 và Bảng 5.4) khẳng định ưu thế vượt trội của các mã cân bằng DC: `NRZ-L` bị đường nền dâng mũ lên `+0.999665 V` khiến biên độ thu tụt còn `+0.000335 V` (khớp nghiệm giải tích $e^{-64/8}$), trong khi `Manchester` ($\max|b| = 0.060587\,\text{V}$), `MLT-3` ($\max|b| = 0.117503\,\text{V}$) và `8B6T` ($\max|b| = 0.153518\,\text{V}$) bảo toàn rất tốt biên độ tín hiệu thu.

![Hình 5.8. So sánh trôi đường nền RC giữa NRZ-L, Manchester, 8B6T và MLT-3 (64 bit toàn 1, τ/Tb = 8).](../../docs/assets/experiments/exp06_baseline_scheme_comparison.png)

| Mẫu chuỗi | Mã | $\tau / T_b$ | $\max |b(t)|$ (V) | $b(T)$ (V) | $\min y(t)$ (V) | $\max y(t)$ (V) |
|---|---|---:|---:|---:|---:|---:|
| `long_runs_32x2` | NRZ-L | 2.0 | 1.000000 | +1.000000 | -0.991701 | +1.983402 |
| `long_runs_32x2` | NRZ-L | 8.0 | 0.981684 | +0.963704 | -0.997919 | +1.977560 |
| `long_runs_32x2` | NRZ-L | 32.0 | 0.632121 | +0.399576 | -0.999479 | +1.631271 |
| `all_ones_64` | NRZ-L | 8.0 | **0.999665** | **+0.999665** | +0.000335 | +0.997919 |
| `all_ones_64` | Manchester | 8.0 | **0.060587** | **+0.031229** | -1.029082 | +1.058380 |
| `all_ones_64` | 8B6T | 8.0 | **0.153518** | **-0.061100** | -1.127599 | +1.083855 |
| `all_ones_64` | MLT-3 | 8.0 | **0.117503** | **-0.058276** | -1.101399 | +1.056061 |

: Bảng 5.4. Kết quả đo trôi đường nền RC trên các hằng số thời gian và kỹ thuật mã hóa (`exp06_baseline_summary.csv`).

## 5.6. Kết quả mô phỏng lệch xung nhịp thu vòng hở (EXP-07)

EXP-07 khảo sát mô hình lấy mẫu vòng hở trên chuỗi 128 bit (`alternating`, `all_ones`, `random` `seed=42`). Hình 5.9 minh họa sự dịch chuyển dần của các điểm lấy mẫu khi `ppm = +30,000` (thu nhanh hơn, co vào trong cửa sổ $[0, T_{\text{obs}})$ nên `0` mẫu ngoài miền) và `ppm = -30,000` (thu chậm hơn, `4` điểm cuối vượt ra ngoài cửa sổ và được đánh dấu ngoài miền không cắt ép).

![Hình 5.9. Lấy mẫu vòng hở trên NRZ-L tại 0, +30,000 và -30,000 ppm (`exp07_clock_desync_waveforms.png`).](../../docs/assets/experiments/exp07_clock_desync_waveforms.png)

Hình 5.10 và Bảng 5.5 làm nổi bật sự khác biệt khoa học giữa trượt ô thời gian (`slips`) và sai khác mức quyết định (`mismatch`): tại `+30,000 ppm`, cả chuỗi xen kẽ `alternating_128` và chuỗi toàn `1` (`all_ones_128`) đều chịu đúng **`111` lần trượt ô**, nhưng `alternating_128` ghi nhận **`69` điểm sai khác mức (`53.91%`)** còn `all_ones_128` ghi nhận **`0` điểm sai khác (`0.00%`)** vì mọi ô đều mang cùng mức điện áp `+1 V`. Đồng thời, trên cùng chuỗi ngẫu nhiên 128 bit ở `+10,000 ppm`, `Manchester` ($M = 256$ chip) tích lũy tới `205` slips, cao hơn nhiều so với `8B6T` ($M = 96$, `45` slips) và `2B1Q` ($M = 64$, `13` slips).

![Hình 5.10. So sánh tỷ lệ trượt ô thời gian và sai khác mức quyết định theo độ lệch ppm (`exp07_clock_ppm_sweep.png`).](../../docs/assets/experiments/exp07_clock_ppm_sweep.png)

| Mã | Chuỗi | `ppm` | Pha ($T_s$) | $M$ | Hợp lệ / Ngoài miền | `Slips` | `Mismatch` (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| NRZ-L | `alternating_128` | 0 | 0 | 128 | 128 / 0 | 0 | 0 (0.00%) |
| NRZ-L | `alternating_128` | +10000 | 0 | 128 | 128 / 0 | 77 | 77 (60.16%) |
| NRZ-L | `alternating_128` | -10000 | 0 | 128 | 127 / **1** | 78 | 78 (61.42%) |
| NRZ-L | `alternating_128` | +30000 | 0 | 128 | 128 / 0 | 111 | 69 (53.91%) |
| NRZ-L | `alternating_128` | -30000 | 0 | 128 | 124 / **4** | 108 | 64 (51.61%) |
| NRZ-L | `all_ones_128` | +30000 | 0 | 128 | 128 / 0 | **111** | **0 (0.00%)** |
| Manchester | `random_128` | +10000 | 0 | 256 | 256 / 0 | 205 | 112 (43.75%) |
| 2B1Q | `random_128` | +10000 | 0 | 64 | 64 / 0 | 13 | 8 (12.50%) |
| 8B6T | `random_128` | +10000 | 0 | 96 | 96 / 0 | 45 | 37 (38.54%) |

: Bảng 5.5. Tổng hợp kết quả mô phỏng lệch xung nhịp thu vòng hở trên nguồn lý tưởng (`exp07_clock_summary.csv`).

## 5.7. Kiểm chứng thuật toán 8B6T và Running Disparity (EXP-08)

EXP-08 xác minh toàn diện bảng mã `codebook_8b6t.csv` (SHA-256 `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`) với đúng 134 từ mã trọng số `0`, 122 từ mã trọng số `+1` và 378 từ mã phát hợp lệ không xung đột. Khi lặp 4 lần byte `0x40` (trọng số `+1`), bộ mã hóa tự động đảo cực ở khối thứ 2 và thứ 4, đưa điện áp trung bình DC về `+0.000000 V`. Trên chuỗi ngẫu nhiên 4096 bit (512 octet, `seed = 42`, Hình 5.11), quỹ đạo *running disparity* tại mọi biên khối 6T bị chặn tuyệt đối trong **`[0, 1]`**, tổng tích lũy nội khối nằm trong `[-2, +3]` và bản ghi thử nghiệm này kết thúc ở $D = 0$ nên đạt DC đo `0.00000%`.

![Hình 5.11. Đảo cực tự động trên byte `0x40` lặp lại và quỹ đạo Running Disparity của 8B6T trên 512 octet.](../../docs/assets/experiments/exp08_8b6t_disparity.png)

## 5.8. Tổng hợp so sánh đa tiêu chí bảy kỹ thuật mã hóa

Bảng 5.6 tổng hợp đặc tính thực đo của bảy kỹ thuật mã hóa từ các thí nghiệm EXP-03, EXP-04, EXP-05 và EXP-06, giúp người học nhìn thấy rõ sự đánh đổi giữa băng thông, cân bằng DC và khả năng tự đồng bộ.

| Mã | $R_s / R_b$ | $\text{BW}_{90\%} / R_b$ (4096b) | Cân bằng DC cố hữu | Mật độ chuyển mức (ngẫu nhiên 256b) | Chống trôi nền (`all_ones`, $\tau/T_b=8$) |
|---|---:|---:|---|---:|---|
| **NRZ-L** | 1.00 | 0.832 | Không (100% trên toàn 0/1) | 0.438 / bit | Kém ($\max|b| = 1.000\,\text{V}$) |
| **NRZ-I** | 1.00 | 0.834 | Không (100% trên toàn 0) | 0.516 / bit | Tốt trên toàn 1, kém trên toàn 0 |
| **Manchester** | 2.00 | 3.040 | **Có (0.00% mọi chuỗi)** | **1.559 / bit** | **Rất tốt** ($\max|b| = 0.061\,\text{V}$) |
| **Diff. Manchester** | 2.00 | 3.039 | **Có (0.00% mọi chuỗi)** | **1.481 / bit** | **Rất tốt** ($\max|b| = 0.064\,\text{V}$) |
| **2B1Q** | **0.50** | **0.421** | Không (100% trên toàn 0/1/01) | 0.336 / bit | Kém ($\max|b| = 1.000\,\text{V}$) |
| **8B6T** | 0.75 | 0.976 | **Bị chặn ($D \in \{0,1\}$; đo 0.00% trên 4 chuỗi 256b)** | 0.535 / bit | **Tốt** ($\max|b| = 0.154\,\text{V}$) |
| **MLT-3** | 1.00 | 0.496 | Không hoàn toàn (phụ thuộc chuỗi 0) | 0.516 / bit | Tốt trên toàn 1 ($\max|b| = 0.118\,\text{V}$) |

: Bảng 5.6. Tổng hợp so sánh đa tiêu chí thực đo của bảy kỹ thuật mã hóa đường truyền ($\text{BW}_{90\%}$ đo từ Periodogram `boxcar` 4096 bit `seed=42`).

## 5.9. Đánh giá hiệu năng và chất lượng kiểm thử phần mềm (EXP-09 & EXP-10)

Đo hiệu năng lặp lại (Hình 5.12 và Bảng 5.7) cho thấy thời gian thực thi trung vị của lõi tính toán `execute_simulation` tăng gần tuyến tính từ `1.74 ms` (`480` mẫu) lên **`120.07 ms`** ở tải cực đại (`4096` bit $\times$ `120 SPB` = `491,520` mẫu trên `8B6T`) — nhanh hơn ngưỡng mục tiêu `< 2000 ms` hơn 16 lần. Thời gian dựng 2 đồ thị PNG `150 DPI` ổn định quanh `649–904 ms` nhờ giới hạn cửa sổ vẽ mặc định 64 bit. Ngược lại, tuần tự hóa tệp CSV `32.1 MiB` mất `2.91 s`, khẳng định giá trị thực tiễn của kiến trúc *Lazy CSV Export*. Cần lưu ý rằng các con số hiệu năng này phụ thuộc trực tiếp vào cấu hình phần cứng và môi trường đã ghi nhận ở Mục 5.1.

![Hình 5.12. Thời gian thực thi trung vị của lõi tính toán, xuất PNG và xuất CSV theo quy mô số mẫu N (`exp09_performance.png`).](../../docs/assets/experiments/exp09_performance.png)

| Mã | Số bit | `SPB` | Số mẫu $N$ | Lõi tính toán (ms) | Vẽ 2 đồ thị + PNG (ms) | Xuất CSV (ms) | Dung lượng CSV (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8B6T | 8 | 60 | 480 | **1.74** | 694.87 | 3.42 | 30.9 |
| 8B6T | 64 | 60 | 3,840 | **1.59** | 648.55 | 21.37 | 246.1 |
| 8B6T | 256 | 60 | 15,360 | **2.17** | 775.49 | 82.42 | 987.7 |
| 8B6T | 1024 | 60 | 61,440 | **8.34** | 797.81 | 315.91 | 3,957.7 |
| 8B6T | 4096 | 60 | 245,760 | **57.99** | 896.51 | 1,386.32 | 15,929.1 |
| 8B6T | 4096 | 120 | 491,520 | **120.07** | 903.81 | 2,913.99 | 32,091.9 |
| NRZ-L | 4096 | 120 | 491,520 | **122.76** | 793.97 | 2,619.36 | 31,807.3 |

: Bảng 5.7. Hiệu năng trung vị của lõi tính toán, dựng đồ thị PNG và xuất CSV theo số mẫu $N$ (`exp09_performance.csv`).

Về kiểm chứng chất lượng phần mềm (EXP-10), toàn bộ 10 tệp kiểm thử đạt **`207 passed, 0 failed, 0 xfailed, 0 warnings`** (bao gồm đối chiếu độc lập `scipy.signal.periodogram`, oracle `Fraction`, nghiệm giải tích RC, 21 ca kiểm chứng bảng mã `8B6T` và 12 ca `Streamlit AppTest`), đồng thời vượt qua kiểm tra tĩnh `ruff check`, `ruff format --check`, `pip check` và kiểm thử trực tiếp trên trình duyệt web ở cả độ phân giải `1280×800` và `768×900` (`10/10` kịch bản đạt, `0` ngoại lệ).

## 5.10. Giới hạn phạm vi khoa học

Hệ thống công khai đầy đủ các giới hạn khoa học nhằm bảo đảm diễn giải kết quả trung thực: (1) Periodogram trên bản ghi hữu hạn không phải *ensemble PSD* lý thuyết và đẳng thức Parseval cho cửa sổ Hann phải dùng chuẩn hóa công suất có trọng số cửa sổ; (2) *running disparity* bị chặn $D \in \{0, 1\}$ của `8B6T` không đồng nghĩa DC bằng `0` tuyệt đối cho mọi chuỗi hữu hạn bất kỳ, và các giá trị `0.00%` đo được chỉ áp dụng cho cấu hình thử nghiệm và độ chính xác số học đã công bố; (3) bộ mã hóa `8B6T` chỉ mô phỏng ánh xạ octet dữ liệu đơn luồng, không phải tầng vật lý 100BASE-T4 3 đôi dây hoàn chỉnh; (4) mô hình trôi đường nền là bộ lọc thông cao RC bậc nhất nhân quả; và (5) mô hình lệch xung nhịp là phép thử vòng hở không có PLL/CDR, trong đó trượt ô thời gian không nhất thiết gây sai khác mức quyết định và `mismatch_rate` không phải tỷ lệ lỗi bit BER.

# CHƯƠNG 6. KẾT LUẬN

Đề tài đã hoàn thành việc nghiên cứu, thiết kế, triển khai và kiểm chứng hệ thống **Digital Line Coding & Signal Visualizer** (`v1.0.0`), đáp ứng trọn vẹn `18/18` yêu cầu chức năng (`FR-01`..`FR-18`) và các yêu cầu phi chức năng đề ra. Điểm mạnh nổi bật của hệ thống là sự kết hợp chặt chẽ giữa nền tảng toán học chuẩn xác (bảy bộ mã hóa vector hóa, bảng mã `8B6T` chuẩn IEEE 802.3 đối chiếu độc lập ba nguồn, chuẩn hóa FFT/PSD bảo toàn DC thỏa định lý Parseval đến $4.44 \times 10^{-16}$, bộ lọc RC quét khối $O(N)$ và số học hữu tỷ chính xác cho lệch xung nhịp) với kiến trúc phần mềm phân tầng sạch, giao diện tiếng Việt trực quan và hiệu năng lõi `120.07 ms` ở tải cực đại `491,520` mẫu. Toàn bộ `8/8` vấn đề kiểm toán độc lập đã được xử lý triệt để và bảo vệ bởi `207` ca kiểm thử tự động không lỗi hay cảnh báo.

Trong tương lai, hệ thống có thể được mở rộng theo các hướng nghiên cứu và ứng dụng thực tiễn gồm: bổ sung kênh nhiễu cộng Gauss trắng (AWGN) kết hợp bộ lọc định dạng xung *raised-cosine* và biểu đồ mắt (*eye diagram*); xây dựng mạch khôi phục xung nhịp vòng kín (Gardner hoặc Early-Late CDR/PLL); phát triển bộ giải mã đầy đủ cho bảy mã đường truyền nhằm đo đường cong BER thực theo $E_b/N_0$; và mở rộng hỗ trợ tổ hợp `4B/5B + MLT-3` (100BASE-TX) cũng như các mã lưỡng cực `AMI` và `HDB3`.

# TÀI LIỆU THAM KHẢO

[1] IEEE Computer Society, *IEEE Std 802.3-2012 (Revision of IEEE Std 802.3-2008): IEEE Standard for Ethernet, Section Two*, Clause 23 & Annex 23A (*100BASE-T4 8B6T code tables 23A-1a and 23A-1b*).

[2] IEEE Computer Society, *IEEE Std 802.3-2005: Section Two*, Clause 23.2.1.2.1 (*DC balance encoding rules*) & Annex 23A (*Tables 23A-1a and 23A-1b*).

[3] Gilbert Held, *Ethernet Networks: Design, Implementation, Operation, Management*, 4th ed., Chapter 6, Table 6.3 (*8B6T Encoding*).

[4] NumPy Developers, *Discrete Fourier Transform (`numpy.fft`)*, https://numpy.org/doc/stable/reference/routines.fft.html.

[5] SciPy Developers, *`scipy.signal.periodogram` & Signal Processing Tutorial*, https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html.

[6] Matplotlib Developers, *`matplotlib.pyplot.stairs` & Figure API*, https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.stairs.html.

[7] Streamlit Developers, *App Testing (`streamlit.testing.v1.AppTest`)*, https://docs.streamlit.io/develop/concepts/app-testing.

# PHỤ LỤC

## Phụ lục A. Thông số cấu hình chuẩn và giới hạn hệ thống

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

: Bảng A.1. Bảng tổng hợp thông số cấu hình mặc định và miền giới hạn hệ thống.

## Phụ lục B. Ma trận truy vết yêu cầu chức năng (`FR-01`..`FR-18`)

| Mã FR | Tóm tắt yêu cầu | Module triển khai chính | Trạng thái |
|---|---|---|---|
| `FR-01` | Nhập chuỗi bit thủ công ASCII `0`/`1`, từ chối lỗi & vượt 4096 bit | `bitstream.parse_bits` | PASS |
| `FR-02` | Bộ sinh chuỗi bit 5 chế độ tái lập theo `seed` cục bộ | `bitstream.generate_bits` | PASS |
| `FR-03` | Mã hóa `NRZ-L` (`0 -> -A`, `1 -> +A`) | `encoders._encode_nrz_l` | PASS |
| `FR-04` | Mã hóa `NRZ-I` (khởi tạo `-A`, đảo mức trên `1`) | `encoders._encode_nrz_i` | PASS |
| `FR-05` | Mã hóa `Manchester` (quy ước IEEE 802.3) | `encoders._encode_manchester` | PASS |
| `FR-06` | Mã hóa `Differential Manchester` (vi sai đầu bit, đảo giữa bit) | `encoders._encode_diff_manchester` | PASS |
| `FR-07` | Mã hóa `2B1Q` (mã Gray 4 mức, đệm phải bội 2) | `encoders._encode_2b1q` | PASS |
| `FR-08` | Mã hóa `8B6T` (bảng chuẩn 256 mục IEEE 802.3, $D \in \{0,1\}$, đệm bội 8) | `encoders._encode_8b6t`, `codebook_8b6t.csv` | PASS |
| `FR-09` | Mã hóa `MLT-3` (chu trình `[0, +A, 0, -A]`) | `encoders._encode_mlt_3` | PASS |
| `FR-10` | Dạng sóng bậc thang (`ms`/`s`, $T_b$/$T_s$, vùng đệm, trần `600,000` mẫu) | `waveform.encode`, `plots.plot_waveform` | PASS |
| `FR-11` | Phổ biên độ FFT một phía ($\text{V}$, chuẩn hóa đúng DC/Nyquist) | `spectrum.amplitude_spectrum` | PASS |
| `FR-12` | Periodogram PSD một phía bảo toàn DC ($\text{V}^2/\text{Hz}$, thỏa Parseval) | `spectrum.periodogram` | PASS |
| `FR-13` | Chỉ số thành phần DC có dấu, công suất DC và ngưỡng phát hiện | `spectrum.dc_metrics` | PASS |
| `FR-14` | Mô phỏng trôi đường nền RC bậc nhất nhân quả ($\tau/T_b$) | `channel.simulate_baseline` | PASS |
| `FR-15` | Mô phỏng lệch xung nhịp vòng hở chính xác (`Fraction`, `slips` vs `mismatch`) | `channel.simulate_clock` | PASS |
| `FR-16` | Bảng điều khiển tương tác tiếng Việt 5 tab, chống kết quả cũ khi lỗi | `ui.run_app`, `app.py` | PASS |
| `FR-17` | So sánh đa mã công bằng (đệm chung bội 8 bit, bảng & chồng PSD) | `ui.compare_schemes`, `plots.plot_psd_comparison` | PASS |
| `FR-18` | Xuất CSV theo yêu cầu (lazy) và ảnh PNG `150 DPI` từ bộ nhớ | `ui.signal_to_csv_bytes`, `plots.figure_to_png_bytes` | PASS |

: Bảng B.1. Ma trận truy vết đầy đủ 18 yêu cầu chức năng (`FR-01`..`FR-18`).

## Phụ lục C. Danh mục tài liệu kỹ thuật và tệp thực nghiệm đi kèm

| Tài liệu / Tệp dữ liệu | Mô tả nội dung | Đường dẫn tương đối |
|---|---|---|
| Tập lệnh tái lập thực nghiệm | Sinh toàn bộ 12 đồ thị PNG & 9 bảng CSV `EXP-01..EXP-09` | `scripts/generate_experiments.py` |
| Tập lệnh xuất tài liệu học thuật | Sinh DOCX báo cáo, PPTX thuyết trình & tài liệu phụ trợ | `scripts/export_deliverables.py` |
| Cơ sở lý thuyết chi tiết | Đầy đủ dẫn xuất toán học và ví dụ tính tay 7 mã | `docs/THEORY.md` |
| Thiết kế hệ thống & sơ đồ Mermaid | Kiến trúc, hợp đồng dữ liệu & 7 sơ đồ Mermaid gốc | `docs/SYSTEM_DESIGN.md` |
| Chi tiết triển khai mã nguồn | Phân tích toàn bộ module sản phẩm & độ phức tạp | `docs/IMPLEMENTATION.md` |
| Báo cáo thực nghiệm chi tiết | 10 nhóm thực nghiệm `EXP-01..EXP-10` & bảng dữ liệu CSV | `docs/EXPERIMENTS.md` |
| Hồ sơ kiểm toán & khắc phục | 8 vấn đề `AUD-01..AUD-08` đã xử lý hoàn toàn | `docs/FINAL_AUDIT.md`, `docs/AUDIT_REMEDIATION.md` |
| Hồ sơ kiểm chứng bảng mã 8B6T | Đối chiếu 3 nguồn & mã băm SHA-256 bảng mã | `src/linecoding/data/provenance.md` |
| Hướng dẫn sử dụng & Kịch bản demo | Hướng dẫn cài đặt/vận hành & kịch bản trình diễn 13.5 phút | `docs/USER_GUIDE.md`, `docs/DEMO_SCRIPT.md` |
| Bộ câu hỏi bảo vệ | 38 câu hỏi & trả lời học thuật/kỹ thuật | `docs/DEFENSE_QA.md` |

: Bảng C.1. Danh mục tài liệu kỹ thuật, mã nguồn thực nghiệm và hồ sơ kiểm chứng của dự án.
