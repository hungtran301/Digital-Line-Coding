# THUYẾT TRÌNH ĐỒ ÁN: DIGITAL LINE CODING & SIGNAL VISUALIZER

- **Tỷ lệ khung hình:** 16:9 Widescreen
- **Tổng số slide:** 18 slide chính + 5 slide phụ lục phản biện (Backup)
- **Tổng thời lượng dự kiến (trình bày & demo):** 14.0 phút (mục tiêu 13–15 phút)

---

## Slide 01 — Trang bìa (0.5 phút)
- **Tiêu đề chính:** XÂY DỰNG HỆ THỐNG MÔ PHỎNG MÃ HÓA ĐƯỜNG TRUYỀN SỐ VÀ TRỰC QUAN HÓA TÍN HIỆU
- **Tiêu đề tiếng Anh:** Digital Line Coding & Signal Visualizer (`v1.0.0`)
- **Thông tin điền tay:** `[TÊN TRƯỜNG ĐẠI HỌC]` | `[TÊN KHOA]` | Sinh viên: `[HỌ VÀ TÊN SINH VIÊN]` (`[MÃ SỐ SINH VIÊN]`) | Lớp: `[LỚP]` | GVHD: `[HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]` | `[NĂM HỌC / NGÀY BẢO VỆ]`
- **Ghi chú thuyết trình (Speaker Notes):**
  Xin chào quý thầy cô trong hội đồng. Em xin trình bày đồ án "Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu — Digital Line Coding & Signal Visualizer". Phần trình bày và minh họa trực tiếp sẽ kéo dài khoảng 14 phút, đi từ bài toán, cơ sở lý thuyết, kiến trúc phần mềm đến kết quả thực nghiệm tái lập và kiểm chứng. (Thời lượng: 0.5 phút. Chuyển tiếp: Trước hết, em xin trình bày lý do chọn đề tài.)

## Slide 02 — Lý do chọn đề tài (0.5 phút)
- **Nội dung chính:**
  - Mã hóa đường truyền số là nền tảng của Truyền số liệu, Viễn thông và DSP.
  - Hình vẽ tĩnh trong giáo trình chỉ minh họa vài bit mẫu, khó kiểm chứng định lượng phổ FFT/PSD và suy giảm kênh truyền.
  - Nhiều công cụ trực tuyến đơn giản chuẩn hóa sai phổ một phía, tự khử DC trong PSD hoặc giả lập sai bảng mã `8B6T`.
  - Nhu cầu cấp thiết: công cụ vừa trực quan cho giảng dạy, vừa chuẩn xác toán học và tái lập được kết quả.
- **Ghi chú thuyết trình (Speaker Notes):**
  Khi học các môn Truyền số liệu và Xử lý tín hiệu số, sinh viên thường khó hình dung mối liên hệ giữa quy tắc mã hóa, mật độ phổ công suất và các hiện tượng suy giảm như trôi đường nền hay lệch xung nhịp. Các hình tĩnh trong sách chỉ dừng ở vài bit ngắn, còn nhiều mô phỏng trên mạng lại bỏ qua chuẩn hóa Parseval hoặc thay bảng mã 8B6T chuẩn IEEE 802.3 bằng quy tắc tự đặt. Đó là động lực để em xây dựng một hệ thống mô phỏng chuẩn xác khoa học và tương tác trực tiếp. (Thời lượng: 0.5 phút. Chuyển tiếp: Từ thực tế này, đồ án xác định mục tiêu và phạm vi nghiên cứu cụ thể như sau.)

## Slide 03 — Mục tiêu và phạm vi nghiên cứu (0.5 phút)
- **Nội dung chính:**
  - **4 mục tiêu cốt lõi:** Hệ thống hóa lý thuyết 7 mã; Thiết kế kiến trúc lõi thuần NumPy tách rời UI; Triển khai đủ `18/18` FR (`FR-01..FR-18`) với bảng mã `8B6T` chuẩn IEEE 802.3; Xây dựng `10` thực nghiệm tái lập & `207` ca kiểm thử.
  - **Miền thông số:** `1–4096` bit, $R_b \in [10, 100{,}000]\,\text{bit/s}$, $A \in [0.1, 5.0]\,\text{V}$, $\text{SPB} \in \{24, 60, 120\}$, trần `600,000` mẫu.
  - **Ngoài phạm vi (công khai):** Không mô phỏng phần cứng thực, phân kênh 3 đôi dây 100BASE-T4 PHY, AWGN, equalizer, PLL/CDR vòng kín hay đo BER đầu-cuối.
- **Ghi chú thuyết trình (Speaker Notes):**
  Đồ án đặt bốn mục tiêu rõ ràng: hệ thống hóa toán học, xây dựng lõi thuần NumPy tách biệt hoàn toàn với Streamlit, hoàn thiện đủ 18 yêu cầu chức năng từ FR-01 đến FR-18, và kiểm chứng định lượng bằng 10 nhóm thực nghiệm cùng 207 ca kiểm thử tự động. Đồng thời, em xác định rõ phạm vi giáo dục chạy ngoại tuyến, không tuyên bố mô phỏng đầy đủ tầng vật lý PHY hay vòng khóa pha PLL. (Thời lượng: 0.5 phút. Chuyển tiếp: Tiếp theo là tóm lược cơ sở lý thuyết của hệ thống.)

## Slide 04 — Cơ sở lý thuyết mã hóa đường truyền (0.75 phút)
- **Nội dung chính:**
  - Quan hệ tốc độ & lấy mẫu: $R_s = (l/g) R_b$, $T_s = (g/l) T_b$, $F_s = R_b \cdot N_{\text{spb}}$, $N_{\text{sps}} = N_{\text{spb}} \cdot g/l$.
  - Chọn $N_{\text{spb}} \in \{24, 60, 120\}$ chia hết cho `6` để $N_{\text{sps}}$ là số nguyên cho cả `Manchester`, `2B1Q` và `8B6T`.
  - 4 tiêu chí đánh đổi: Cân bằng DC — Mật độ chuyển mức (tự đồng bộ) — Hiệu quả băng thông — Độ phức tạp & SNR.
  - Phân biệt rõ lý thuyết (quá trình vô hạn) với mô phỏng rời rạc trên bản ghi hữu hạn $T_{\text{obs}} = N / F_s$.
- **Ghi chú thuyết trình (Speaker Notes):**
  Về cơ sở lý thuyết, mỗi mã nhóm g bit thành l khoảng mức sẽ có tốc độ ký hiệu Rs bằng l/g lần Rb. Một chi tiết kỹ thuật quan trọng là hệ thống yêu cầu số mẫu trên mỗi bit SPB chia hết cho 6 để số mẫu trên mỗi symbol luôn là số nguyên chính xác cho mọi mã, đặc biệt là Manchester tỷ lệ 1/2 và 8B6T tỷ lệ 4/3. Không có mã đơn lẻ nào tối ưu cả bốn tiêu chí DC, đồng bộ, băng thông và SNR, do đó cần so sánh định lượng từng mã. (Thời lượng: 0.75 phút. Chuyển tiếp: Để hiện thực hóa các mô hình này một cách sạch và dễ kiểm chứng, hệ thống được thiết kế theo kiến trúc phân tầng sau.)

## Slide 05 — Kiến trúc tổng thể hệ thống (0.75 phút)
- **Hình ảnh:** `deliverables/assets/diagrams/diag01_architecture.png`
- **Nội dung chính:**
  - Kiến trúc phân tầng một chiều: `app.py` → `ui.py` → Lõi NumPy (`models`, `bitstream`, `encoders`, `waveform`, `spectrum`, `channel`) & `plots.py`.
  - Tách rời hoàn toàn: không import Streamlit hay `pyplot` trong các module lõi.
  - Mọi kết quả là `@dataclass(frozen=True, slots=True)` với mảng NumPy chỉ đọc (`writeable = False`).
  - Kiểm tra ngân sách `600,000` mẫu trước khi cấp phát; đóng `Figure` trong `try ... finally`.
- **Ghi chú thuyết trình (Speaker Notes):**
  Sơ đồ kiến trúc cho thấy luồng phụ thuộc hoàn toàn một chiều. Tầng lõi trong src/linecoding chỉ phụ thuộc duy nhất NumPy, không hề import Streamlit hay Matplotlib pyplot. Mọi đối tượng kết quả truyền qua biên module đều bất biến và khóa chỉ đọc trên mảng NumPy. Nhờ kiến trúc này, tập lệnh thực nghiệm và bộ 207 ca kiểm thử chạy trực tiếp trên lõi mà không cần khởi động giao diện web. (Thời lượng: 0.75 phút. Chuyển tiếp: Tiếp theo là công nghệ sử dụng và phân chia trách nhiệm các module.)

## Slide 06 — Công nghệ sử dụng và cấu trúc phần mềm (0.75 phút)
- **Nội dung chính:**
  - **Runtime tối giản (`v1.0.0`):** `Python 3.12.10`, `NumPy 2.5.5`, `Matplotlib 3.11.2`, `Pandas 2.3.3`, `Streamlit 1.68.0`.
  - **Dev / Kiểm chứng:** `pytest 9.2.0`, `Ruff 0.17.6`, `SciPy 1.18.1` (chỉ làm oracle kiểm thử, không dùng trong mã sản phẩm).
  - **Đóng gói chuẩn:** `pyproject.toml` + `codebook_8b6t.csv` nạp qua `importlib.resources` (độc lập CWD).
  - **8 module sản phẩm:** `models`, `bitstream`, `encoders`, `waveform`, `spectrum`, `channel`, `plots`, `ui`.
- **Ghi chú thuyết trình (Speaker Notes):**
  Hệ thống sử dụng ngăn xếp Python 3.12 gọn nhẹ, chạy hoàn toàn ngoại tuyến sau khi cài đặt từ requirements-lock.txt. Một điểm nhấn về kỷ luật kỹ thuật là SciPy hoàn toàn không xuất hiện trong mã nguồn sản phẩm; toàn bộ FFT, Periodogram PSD và bộ lọc RC được cài đặt tường minh bằng NumPy, còn SciPy chỉ dùng làm oracle đối chiếu độc lập trong bộ kiểm thử. (Thời lượng: 0.75 phút. Chuyển tiếp: Sau đây là nguyên lý của 7 kỹ thuật mã hóa đã được vector hóa.)

## Slide 07 — Nguyên lý bảy phương pháp mã hóa (1.0 phút)
- **Nội dung chính (Bảng so sánh chỉnh sửa được):**
  - `NRZ-L`: `0→-A, 1→+A` | `{-A,+A}` | `Rs = Rb` | Không đệm
  - `NRZ-I`: Khởi tạo `-A`, đảo khi `1` | `{-A,+A}` | `Rs = Rb` | Không đệm
  - `Manchester` (IEEE 802.3): `0→(+A,-A), 1→(-A,+A)` | `{-A,+A}` | `Rs = 2Rb` | Không đệm
  - `Diff. Manchester`: Đảo đầu khi `0`, luôn đảo giữa | `{-A,+A}` | `Rs = 2Rb` | Không đệm
  - `2B1Q`: Gray `00→-3A, 01→-A, 11→+A, 10→+3A` | `{±A, ±3A}` | `Rs = 0.5Rb` | Đệm bội 2
  - `8B6T`: Bảng 256 mục IEEE 802.3, `D ∈ {0,1}` | `{-A,0,+A}` | `Rs = 0.75Rb` | Đệm bội 8
  - `MLT-3`: Chu trình `[0,+A,0,-A]` tiến khi `1` | `{-A,0,+A}` | `Rs = Rb` | Không đệm
- **Ghi chú thuyết trình (Speaker Notes):**
  Bảng này tổng hợp đầy đủ quy ước của cả 7 mã đường truyền trong hệ thống. Tất cả đều được vector hóa bằng NumPy với độ phức tạp O(Kp), kể cả các mã có trạng thái như NRZ-I, Differential Manchester và MLT-3 thông qua tổng tích lũy cumsum kết hợp phép toán bit. Với 2B1Q và 8B6T, chuỗi không chia hết cho 2 hoặc 8 sẽ được đệm phải bằng bit 0 và công bố tường minh trên giao diện chứ không cắt bỏ dữ liệu. (Thời lượng: 1.0 phút. Chuyển tiếp: Hãy xem kết quả mô phỏng dạng sóng miền thời gian của 7 mã này.)

## Slide 08 — Kết quả mô phỏng dạng sóng (1.0 phút)
- **Hình ảnh:** `docs/assets/waveforms/exp01_waveforms_16bit.png`
- **Nội dung chính:**
  - **Cấu hình EXP-01:** Chuỗi 16 bit `1011001001101001`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$ ($T_{\text{obs}} = 16\,\text{ms}$, $N = 960$).
  - `Manchester` / `Diff. Manchester`: `2000 baud`, mật độ chuyển mức cao nhất (`1.31` & `1.50` chuyển/bit).
  - `2B1Q`: `500 baud` (giảm một nửa), nhưng công suất đo `6.000 V²` (dùng mức `±3 V`).
  - `8B6T` (`750 baud`, `0.583 V²`) & `MLT-3` (`1000 baud`, `0.5625 V²`) có công suất thấp nhờ mức `0 V`.
- **Ghi chú thuyết trình (Speaker Notes):**
  Trên cùng chuỗi 16 bit và thời lượng 16 mili-giây ở hình bên trái, sự khác biệt về nhịp ký hiệu thể hiện rất trực quan. Manchester và Differential Manchester phát 32 chip ở 2000 baud với mật độ chuyển mức cao nhất. Ngược lại, 2B1Q chỉ cần 8 ký hiệu ở 500 baud nhưng tiêu thụ công suất 6 V² do biên độ ±3 V. Lưu ý trên bản ghi ngắn 16 bit này, 8B6T kết thúc ở disparity D = 1 nên còn điện áp trung bình dư nhỏ +0.083 V. (Thời lượng: 1.0 phút. Chuyển tiếp: Chuyển sang miền tần số, ta khảo sát phổ biên độ FFT một phía.)

## Slide 09 — Phân tích phổ FFT (0.75 phút)
- **Hình ảnh:** `docs/assets/spectra/exp02_fft_16bit.png`
- **Nội dung chính:**
  - **Cấu hình EXP-02:** Chuỗi 16 bit, $N = 960$, $F_s = 60\,\text{kHz}$, $\Delta f = 62.5\,\text{Hz}$, không cửa sổ, không zero-padding ngầm.
  - Phổ biên độ một phía: $A_{\text{1-sided}}[k] = c[k]|X[k]|/N$ ($\text{V}$); $c[0]=1$, $c[N/2]=1$ ($N$ chẵn), $c[k]=2$ còn lại.
  - Vạch DC tại $f = 0$ khớp chính xác $|\bar{x}|$: `2B1Q = 1.000 V`, `MLT-3 = 0.1875 V`, `Manchester = 0.000 V`.
  - Đỉnh năng lượng: `2B1Q`/`8B6T`/`MLT-3` ở `0.125–0.188 Rb`; nhóm `Manchester` dịch lên `0.688–0.750 Rb`.
- **Ghi chú thuyết trình (Speaker Notes):**
  Hình phổ biên độ FFT một phía trên cùng bản ghi 16 bit xác nhận chuẩn hóa chính xác tại bin DC và bin Nyquist: giá trị biên độ tại f = 0 khớp tuyệt đối giá trị trung bình miền thời gian. Có thể thấy rõ năng lượng của 2B1Q, 8B6T và MLT-3 tập trung mạnh ở tần số thấp, trong khi nhóm Manchester đẩy phổ lên vùng tần số cao hơn hẳn. (Thời lượng: 0.75 phút. Chuyển tiếp: Để đánh giá định lượng độ rộng băng thông trên chuỗi dài hơn, ta phân tích mật độ phổ công suất PSD.)

## Slide 10 — Phân tích và so sánh PSD (1.0 phút)
- **Hình ảnh:** `docs/assets/spectra/exp03_psd_random_4096_boxcar.png`
- **Nội dung chính:**
  - **Cấu hình EXP-03:** Ngẫu nhiên `4096` bit (`seed=42`), $N = 245{,}760$, $\Delta f = 0.244\,\text{Hz}$, bảo toàn DC (`detrend=False`).
  - **Định lý Parseval:** Sai số tương đối $\le 4.44 \times 10^{-16}$ trên cả `14` tổ hợp mã × cửa sổ (`boxcar`, `hann`).
  - **Băng thông 90% công suất ($\text{BW}_{90\%}/R_b$, `boxcar`):** `2B1Q` (`0.421`) < `MLT-3` (`0.496`) < `NRZ-L/I` (`0.832–0.834`) < `8B6T` (`0.976`) << `Manchester/Diff` (`3.039–3.040`).
  - Lưu ý khoa học: Periodogram hữu hạn $\ne$ *ensemble PSD* lý thuyết; cửa sổ Hann dùng công suất có trọng số $w^2[n]$.
- **Ghi chú thuyết trình (Speaker Notes):**
  Trên chuỗi ngẫu nhiên 4096 bit, ước lượng Periodogram PSD bảo toàn DC của hệ thống thỏa mãn định lý Parseval đến sai số máy 4.44 nhân 10 mũ trừ 16 cho cả hai cửa sổ boxcar và hann. Xét băng thông tích lũy 90% công suất trên bản ghi thử nghiệm này, 2B1Q và MLT-3 nén phổ tốt nhất dưới 0.5 Rb, 8B6T khoảng 0.98 Rb, còn hai mã Manchester rộng nhất khoảng 3.04 Rb. Em cũng nhấn mạnh đây là Periodogram bản ghi hữu hạn chứ không đồng nhất với ensemble PSD lý thuyết. (Thời lượng: 1.0 phút. Chuyển tiếp: Tiếp theo là phân tích định lượng thành phần DC và mật độ chuyển mức.)

## Slide 11 — Thành phần DC và đặc tính chuyển mức (1.0 phút)
- **Hình ảnh:** `docs/assets/experiments/exp04_dc_analysis.png` và `docs/assets/experiments/exp05_transitions.png`
- **Nội dung chính:**
  - **Cấu hình EXP-04 & EXP-05:** Các mẫu chuỗi `256` bit (`all_zeros`, `all_ones`, `alternating`, `long_runs L=16`, `random`).
  - **Thành phần DC:** `Manchester`, `Diff. Manchester` (`0.00%` mọi chuỗi); `8B6T` đo `0.00%` trên 4 mẫu 256b này (do kết thúc $D=0$); `2B1Q` sinh `100%` DC ngay cả trên `0101...`.
  - **Mật độ chuyển mức:** `Manchester`/`Diff` đạt `1.48–1.56` chuyển/bit, max hằng $\le 1.0\,\text{ms}$; `8B6T` luôn có chuyển mức (max hằng `2.67–6.67 ms`).
  - `NRZ-L`, `NRZ-I`, `2B1Q`, `MLT-3` có thể mất hoàn toàn chuyển mức (`0` chuyển/256 ms) trên chuỗi lặp bất lợi.
- **Ghi chú thuyết trình (Speaker Notes):**
  Hai biểu đồ đối chiếu thành phần DC và mật độ chuyển mức trên chuỗi 256 bit. Về DC, Manchester và Differential Manchester luôn đạt 0% cho mọi chuỗi; 8B6T cũng đo được 0.00% trên cả 4 kịch bản 256 bit này vì chúng kết thúc ở D = 0, còn một điểm thú vị là 2B1Q sinh tới 100% DC ngay trên chuỗi xen kẽ 0101 do mọi cặp 01 đều ra mức -1 V. Về chuyển mức, nhóm Manchester giới hạn đoạn phẳng tối đa chỉ 1 chu kỳ bit, còn 8B6T luôn bảo đảm có chuyển mức trong mọi từ mã. (Thời lượng: 1.0 phút. Chuyển tiếp: Thành phần DC lớn sẽ gây ra hậu quả trực tiếp gì trên kênh ghép tụ xoay chiều? Ta xem kết quả mô phỏng trôi đường nền.)

## Slide 12 — Mô phỏng Baseline Wandering (1.0 phút)
- **Hình ảnh:** `docs/assets/experiments/exp06_baseline_scheme_comparison.png`
- **Nội dung chính:**
  - **Mô hình RC bậc nhất nhân quả:** $b[n] = \alpha b[n-1] + (1-\alpha)x[n]$, $y[n] = x[n] - b[n]$, $\alpha = e^{-1/(F_s\tau)}$.
  - **Cấu hình EXP-06:** `64` bit toàn `1`, $\tau / T_b = 8.0$, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$.
  - `NRZ-L`: $b(T) = +0.9997\,\text{V}$, biên độ thu tụt còn `+0.000335 V` (khớp nghiệm giải tích $e^{-8}$).
  - Các mã cân bằng DC giữ $\max|b|$ rất nhỏ: `Manchester` (`0.061 V`), `MLT-3` (`0.118 V`), `8B6T` (`0.154 V`).
- **Ghi chú thuyết trình (Speaker Notes):**
  Khi đưa chuỗi 64 bit toàn 1 qua mạch lọc thông cao RC bậc nhất với hằng số thời gian tau bằng 8 Tb, tín hiệu NRZ-L bị đường nền dâng mũ lên 0.9997 V, kéo điện áp thu tụt gần như về 0 V — khớp tuyệt đối công thức giải tích e mũ trừ 8. Ngược lại, Manchester, MLT-3 và 8B6T khống chế độ trôi đường nền dưới 0.154 V và bảo toàn tốt biên độ tín hiệu thu. (Thời lượng: 1.0 phút. Chuyển tiếp: Suy giảm kênh truyền thứ hai là lệch xung nhịp thu vòng hở.)

## Slide 13 — Mô phỏng Clock Desynchronization (1.0 phút)
- **Hình ảnh:** `docs/assets/experiments/exp07_clock_ppm_sweep.png`
- **Nội dung chính:**
  - **Mô hình vòng hở (không PLL):** $T_r = T_s / (1 + \varepsilon)$, $t_j = (j+0.5)T_r + \varphi T_s$, dùng `fractions.Fraction`.
  - **Cấu hình EXP-07:** `128` bit `NRZ-L` ở `±30,000 ppm`, $\varphi = 0$.
  - **Slips $\ne$ Mismatch:** Ở `+30,000 ppm`, cả `alternating` và `all_ones` đều chịu `111` slips, nhưng `alternating` có `69` mismatch (`53.91%`) còn `all_ones` có **`0` mismatch (`0.00%`)**.
  - Ở `-30,000 ppm`, `4` điểm cuối vượt ngoài $[0, T_{\text{obs}})$ được đánh dấu `invalid` (không cắt ép). Nhấn mạnh: `mismatch_rate` **không phải BER**.
- **Ghi chú thuyết trình (Speaker Notes):**
  Thí nghiệm lệch xung nhịp vòng hở làm rõ một điểm học thuật quan trọng: trượt ô thời gian không đồng nghĩa sai khác mức quyết định, và mismatch rate không phải BER. Cụ thể ở +30,000 ppm trên 128 bit NRZ-L, cả chuỗi xen kẽ lẫn chuỗi toàn 1 đều trượt đúng 111 ô, nhưng chuỗi toàn 1 có 0% mismatch vì mọi ô đều mang điện áp +1 V. Ngoài ra, toàn bộ chỉ số lấy mẫu đều tính bằng số học hữu tỷ Fraction để loại bỏ sai số biên dấu phẩy động. (Thời lượng: 1.0 phút. Chuyển tiếp: Tiếp theo là kiểm chứng chuyên sâu cho thuật toán phức tạp nhất trong hệ thống: 8B6T.)

## Slide 14 — Kiểm chứng thuật toán 8B6T (0.75 phút)
- **Hình ảnh:** `docs/assets/experiments/exp08_8b6t_disparity.png`
- **Nội dung chính:**
  - **Nguồn chuẩn hóa:** Bảng `256` mục IEEE Std 802.3 Annex 23A đối chiếu độc lập 3 nguồn (`0` sai khác trên `1,536` trit), khóa SHA-256.
  - **Cấu trúc bảng mã:** `134` mã trọng số `0`, `122` mã trọng số `+1` → `378` từ mã phát hợp lệ đôi một phân biệt.
  - **Thực nghiệm EXP-08:** Lặp 4 lần `0x40` tự động đảo dấu khối 2 & 4 (`DC = 0.00%`); `9` bit đệm `+7` bit `0`; `512` octet ngẫu nhiên giữ $D \in [0, 1]$ tuyệt đối tại mọi biên khối.
  - **Phạm vi:** Ánh xạ octet đơn luồng + running disparity (không gồm phân kênh 3 đôi dây 100BASE-T4 PHY).
- **Ghi chú thuyết trình (Speaker Notes):**
  Với 8B6T, thay vì tự chế quy tắc, em đã trích xuất và đối chiếu độc lập đủ 256 mục từ ba nguồn tài liệu chuẩn IEEE 802.3 Annex 23A với 0 sai khác. Đồ thị cho thấy khi lặp 4 lần byte 0x40 có trọng số +1, bộ mã hóa tự động đảo dấu ở khối thứ hai và thứ tư; còn trên 512 octet ngẫu nhiên, quỹ đạo running disparity tại mọi biên khối luôn nằm chặt trong tập {0, 1}. (Thời lượng: 0.75 phút. Chuyển tiếp: Hệ thống được bảo vệ bởi bộ kiểm thử tự động và đo hiệu năng ra sao?)

## Slide 15 — Kiểm thử phần mềm và hiệu năng (0.75 phút)
- **Hình ảnh:** `docs/assets/experiments/exp09_performance.png`
- **Nội dung chính:**
  - **Chất lượng phần mềm (EXP-10):** `207/207` ca `pytest` đạt (`0` lỗi, `0` xfail, `0` cảnh báo), `Ruff` & `pip check` sạch, `8/8` vấn đề kiểm toán (`AUD-01..AUD-08`) đã khắc phục.
  - **Hiệu năng lõi (`execute_simulation`):** Tăng tuyến tính từ `1.74 ms` (`480` mẫu) lên **`120.07 ms`** ở tải cực đại `491,520` mẫu (nhanh hơn mục tiêu `2000 ms` > 16 lần).
  - **Tối ưu Lazy CSV Export (`AUD-01`):** Tránh tuần tự hóa `32.1 MiB` (`2.91 s`) trên mỗi lần rerun giao diện.
  - *(Đo trên Windows 11, Intel64 Family 6 Model 141, Python 3.12.10, NumPy 2.5.5.)*
- **Ghi chú thuyết trình (Speaker Notes):**
  Bộ kiểm thử hồi quy gồm 207 ca bao phủ vector tính tay, đối chiếu SciPy periodogram, nghiệm giải tích RC, oracle Fraction và 12 ca Streamlit AppTest đều đạt 100% không cảnh báo. Về hiệu năng, ngay tại tải lớn nhất 491,520 mẫu, lõi tính toán chỉ mất trung vị 120 mili-giây. Đặc biệt, việc chuyển xuất CSV sang cơ chế Lazy Export đã loại bỏ độ trễ gần 3 giây trên mỗi tương tác giao diện. (Thời lượng: 0.75 phút. Chuyển tiếp: Sau đây em xin giới thiệu giao diện thực tế và luồng trình diễn trực tiếp.)

## Slide 16 — Dashboard và trình diễn thực tế (1.0 phút)
- **Hình ảnh:** `docs/assets/screenshots/dashboard_tab1_waveform.png` và `docs/assets/screenshots/dashboard_tab2_spectrum.png`
- **Nội dung chính:**
  - Giao diện Streamlit tiếng Việt (`v1.0.0`), 5 tab một hàng, tương thích `1280×800` & `768×900` (`10/10` kiểm thử trình duyệt đạt).
  - **Kịch bản Demo nhanh:**
    1. Chuỗi `10110010` → đối chiếu 7 mã; `101100101` (`8B6T`) → đệm `+7` bit & `0x40 0x40` → đảo cực.
    2. `All Ones 64b` → so sánh FFT/PSD & DC (`NRZ-L 100%` vs `Manchester 0%`) và RC droop ($\tau/T_b=8$).
    3. `Alternating 128b` vs `All Ones 128b` ở `+30,000 ppm` → chứng minh `Slips ≠ Mismatch`.
    4. Tab 5: so sánh đa mã đệm chung bội 8, Lazy CSV Export & phục hồi an toàn sau lỗi nhập liệu.
- **Ghi chú thuyết trình (Speaker Notes):**
  Đây là ảnh chụp thực tế giao diện bảng điều khiển 5 tab của ứng dụng. Khi trình diễn trực tiếp trên trình duyệt tại địa chỉ 127.0.0.1:8501, em sẽ thao tác bốn kịch bản ngắn: so sánh 7 mã kèm đệm bit và đảo cực 8B6T; phân tích phổ FFT/PSD và trôi đường nền RC giữa NRZ-L và Manchester; minh họa Slips khác Mismatch ở Tab 4; và kết thúc bằng so sánh đa mã cùng Lazy CSV Export ở Tab 5. (Thời lượng: 1.0 phút — hoặc chuyển sang thao tác trực tiếp. Chuyển tiếp: Sau phần trình diễn, em xin tổng hợp các kết quả đạt được và giới hạn phạm vi.)

## Slide 17 — Kết quả đạt được và giới hạn phạm vi (0.5 phút)
- **Nội dung chính:**
  - **Kết quả đạt được:** Hoàn thành `18/18` FR (`FR-01..FR-18`), 7 mã vector hóa, bảng mã `8B6T` 3 nguồn, Parseval $\le 4.44\times10^{-16}$, `207` tests xanh, `8/8` audit resolved, phát hành `v1.0.0` di động (`setup.bat`, `run.bat`, `test.bat`).
  - **Giới hạn khoa học (công khai):**
    - Periodogram hữu hạn $\ne$ *ensemble PSD* lý thuyết.
    - `8B6T` chỉ mô phỏng octet đơn luồng, không gồm 3 đôi dây 100BASE-T4 PHY; $D \in \{0,1\}$ không ép DC = 0 tuyệt đối trên mọi chuỗi hữu hạn.
    - Lệch xung nhịp là mô hình vòng hở không PLL/CDR (`mismatch` $\ne$ BER).
    - Trôi đường nền dùng mạch RC bậc nhất nhân quả; hiệu năng phụ thuộc phần cứng đo.
- **Ghi chú thuyết trình (Speaker Notes):**
  Tóm lại, dự án đã hoàn tất trọn vẹn 18 yêu cầu chức năng và phát hành phiên bản 1.0.0 sẵn sàng cài đặt cục bộ. Song song với kết quả đạt được, báo cáo luôn công khai rõ bốn giới hạn khoa học về Periodogram hữu hạn, phạm vi đơn luồng của 8B6T, mô hình RC bậc nhất và lệch xung nhịp vòng hở để tránh mọi diễn giải vượt quá phạm vi mô phỏng. (Thời lượng: 0.5 phút. Chuyển tiếp: Cuối cùng là phần kết luận và hướng phát triển.)

## Slide 18 — Kết luận và cảm ơn (0.5 phút)
- **Nội dung chính:**
  - Hệ thống **Digital Line Coding & Signal Visualizer (`v1.0.0`)** kết hợp tính chặt chẽ toán học với trực quan hóa tương tác phục vụ giảng dạy và tự học.
  - **Hướng phát triển:** Kênh nhiễu AWGN + lọc *raised-cosine* & biểu đồ mắt (*eye diagram*); mạch khôi phục xung nhịp vòng kín (Gardner/Early-Late CDR); bộ giải mã đo BER theo $E_b/N_0$; mở rộng `4B/5B + MLT-3`, `AMI/HDB3`.
  - **Cảm ơn hội đồng!** Sẵn sàng lắng nghe và trả lời câu hỏi phản biện.
- **Ghi chú thuyết trình (Speaker Notes):**
  Đồ án đã hoàn thành đầy đủ mục tiêu đề ra và có nền tảng kiến trúc sạch để mở rộng thêm kênh nhiễu AWGN, biểu đồ mắt, mạch CDR vòng kín và bộ giải mã đo BER trong tương lai. Em xin chân thành cảm ơn quý thầy cô trong hội đồng đã lắng nghe và rất mong nhận được các câu hỏi, góp ý từ hội đồng. (Thời lượng: 0.5 phút.)

---

## Backup 1 (Slide 19) — Công thức toán học và chuẩn hóa phổ
- FFT một phía: $A_{\text{1-sided}}[k] = c[k]|X[k]|/N$ ($\text{V}$), xử lý chính xác $N$ chẵn (Nyquist không nhân 2), $N$ lẻ (bin cuối nhân 2) và $N=1$.
- Periodogram PSD bảo toàn DC: $P_{xx}[k] = c[k]|\text{rfft}(xw)[k]|^2 / (F_s \sum w^2[n])$ ($\text{V}^2/\text{Hz}$).
- Parseval rời rạc có trọng số cửa sổ: $\sum_k P_{xx}[k]\Delta f = \sum_n (x[n]w[n])^2 / \sum_n w^2[n]$.
- Bộ lọc RC dùng $\beta = -\text{expm1}(-1/(F_s\tau))$ tránh triệt tiêu chữ số ở $F_s\tau$ lớn; quét khối 256 mẫu $O(N)$.

## Backup 2 (Slide 20) — Bảng mã 8B6T và kiểm soát Running Disparity
- Đối chiếu 3 nguồn độc lập (`0` sai khác / 256 mục): IEEE Std 802.3-2012 Annex 23A, IEEE 802.3-2005 Clause 23, Gilbert Held Table 6.3.
- SHA-256: `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`.
- 134 từ mã trọng số `0` + 122 từ mã trọng số `+1` → `378` từ mã phát hợp lệ đôi một phân biệt.
- Vector hóa NumPy: đếm `cumsum` khối `+1`, đảo dấu ở các lần chẵn → $D \in \{0, 1\}$ tại mọi biên khối 6T.

## Backup 3 (Slide 21) — Lấy mẫu xung nhịp bằng số học hữu tỷ chính xác
- Nguyên nhân `AUD-02`: dung sai float `1e-12` gây lệch `-1` mẫu trên `71/195` biên nguyên tại `ppm=+50000`, `SPB=120`, `4096` bit.
- Giải pháp: biểu diễn $u_j = t_j F_s = (p_a j + p_b)/q$ bằng `fractions.Fraction(str(...))` với $q = \text{lcm}(q_a, q_b)$.
- Kiểm tra miền hợp lệ $0 \le p_a j + p_b < Nq$ và chia nguyên `// q` hoàn toàn bằng số nguyên (`195/195` chính xác tuyệt đối).
- Đồng nhất thức `actual_interval = valid_idx // sps` đảm bảo nhất quán 100% giữa `slip_mask` và `sample_indices`.

## Backup 4 (Slide 22) — Kiến trúc phần mềm và kiểm thử hồi quy
- `207` ca `pytest` trên `10` tệp test: vector tính tay, SHA-256 8B6T, `scipy.signal.periodogram` oracle, nghiệm giải tích RC, `Fraction` oracle, `12` ca `Streamlit AppTest`, `88` ca kiểm toán biên độc lập.
- Khắc phục `8/8` vấn đề kiểm toán (`AUD-01..AUD-08`): Lazy CSV, số học `Fraction`, từ chối số phức, tránh tràn `uint8`, bảo vệ `xlim`, tối ưu `encode()`, xóa UTF-8 BOM, chuẩn hóa UI responsive.

## Backup 5 (Slide 23) — Giới hạn khoa học và khả năng ứng dụng thực tế
- **Ứng dụng hiện tại:** Công cụ trực quan hóa và thực hành thí nghiệm số cho môn Truyền số liệu & DSP (chạy offline, tái lập kết quả bằng seed).
- **Giới hạn rõ ràng:** Chưa có kênh AWGN/ISI, chưa có PLL/CDR vòng kín, chưa giải mã đo BER, 8B6T đơn luồng chưa gồm 3 đôi dây 100BASE-T4 PHY.
- **Lộ trình mở rộng:** AWGN + Raised-Cosine + Eye Diagram → Gardner/Early-Late CDR → Full Decoder & BER vs $E_b/N_0$.
