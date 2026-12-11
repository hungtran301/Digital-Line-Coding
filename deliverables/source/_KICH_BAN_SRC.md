# KỊCH BẢN THUYẾT TRÌNH VÀ TRÌNH DIỄN ĐỒ ÁN

**Đề tài:** Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu (*Digital Line Coding & Signal Visualizer*, `v1.0.0`).

**Tổng số slide chính:** `18` slide (+ `5` slide phụ lục phản biện không tính vào thời lượng trình bày).  
**Tổng thời lượng dự kiến:** **`14.0 phút`** (nằm trong khung mục tiêu `13–15 phút`, đồng bộ 100% với ghi chú người trình bày trong `THUYET_TRINH_DO_AN.pptx` và `docs/DEMO_SCRIPT.md`).

## 1. Bảng phân bổ thời gian theo 18 slide chính

| Slide | Nội dung chính | Thời lượng (phút) | Tích lũy (phút) |
|---:|---|---:|---:|
| 01 | Trang bìa | 0.50 | 0.50 |
| 02 | Lý do chọn đề tài | 0.50 | 1.00 |
| 03 | Mục tiêu và phạm vi nghiên cứu | 0.50 | 1.50 |
| 04 | Cơ sở lý thuyết mã hóa đường truyền | 0.75 | 2.25 |
| 05 | Kiến trúc tổng thể hệ thống | 0.75 | 3.00 |
| 06 | Công nghệ sử dụng và cấu trúc phần mềm | 0.75 | 3.75 |
| 07 | Nguyên lý bảy phương pháp mã hóa | 1.00 | 4.75 |
| 08 | Kết quả mô phỏng dạng sóng | 1.00 | 5.75 |
| 09 | Phân tích phổ FFT | 0.75 | 6.50 |
| 10 | Phân tích và so sánh PSD | 1.00 | 7.50 |
| 11 | Thành phần DC và đặc tính chuyển mức | 1.00 | 8.50 |
| 12 | Mô phỏng Baseline Wandering | 1.00 | 9.50 |
| 13 | Mô phỏng Clock Desynchronization | 1.00 | 10.50 |
| 14 | Kiểm chứng thuật toán 8B6T | 0.75 | 11.25 |
| 15 | Kiểm thử phần mềm và hiệu năng | 0.75 | 12.00 |
| 16 | Dashboard và trình diễn thực tế | 1.00 | 13.00 |
| 17 | Kết quả đạt được và giới hạn phạm vi | 0.50 | 13.50 |
| 18 | Kết luận và cảm ơn | 0.50 | 14.00 |
| **Tổng** | **Toàn bộ bài trình bày & trình diễn** | **14.00** | **14.00** |

## 2. Kịch bản chi tiết từng slide và thao tác trình diễn

### Slide 01 — Trang bìa (0.50 phút)

- **Lời thuyết minh:** Xin chào quý thầy cô trong hội đồng. Em xin trình bày đồ án 'Xây dựng hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu — Digital Line Coding & Signal Visualizer' phiên bản 1.0.0. Phần trình bày và trình diễn trực tiếp kéo dài khoảng 14 phút, gồm 6 phần chính từ đặt vấn đề, cơ sở lý thuyết, kiến trúc phần mềm, kết quả thực nghiệm đến trình diễn trực tiếp trên dashboard.
- **Tham số / Thao tác trình diễn:** Chạy sẵn terminal tại thư mục gốc dự án (`run.bat` hoặc `streamlit run app.py`).
- **Kết quả quan sát kỳ vọng:** Hiển thị trang bìa đồ án, giới thiệu đề tài và cấu trúc trình bày 14 phút.
- **Câu chuyển tiếp:** Trước hết, em xin trình bày lý do chọn đề tài và bài toán đặt ra.

### Slide 02 — Lý do chọn đề tài (0.50 phút)

- **Lời thuyết minh:** Mã hóa đường truyền số là kiến thức nền tảng của môn Truyền số liệu và Xử lý tín hiệu số. Tuy nhiên, hình vẽ tĩnh trong giáo trình chỉ thể hiện vài bit mẫu, khó giúp người học kiểm chứng định lượng phổ FFT/PSD hay hiện tượng trôi đường nền và trượt xung nhịp. Nhiều công cụ trực tuyến đơn giản lại chuẩn hóa sai phổ một phía, tự động khử DC trong PSD hoặc giả lập sai bảng mã 8B6T. Từ đó đặt ra nhu cầu xây dựng một công cụ mô phỏng vừa trực quan tương tác, vừa chặt chẽ toán học và tái lập được kết quả.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Nêu rõ khoảng trống giữa hình vẽ tĩnh giáo trình và các mô phỏng trực tuyến thiếu chuẩn xác.
- **Câu chuyển tiếp:** Từ động cơ đó, đồ án xác định bốn mục tiêu và phạm vi nghiên cứu rõ ràng ở slide tiếp theo.

### Slide 03 — Mục tiêu và phạm vi nghiên cứu (0.50 phút)

- **Lời thuyết minh:** Đồ án đặt bốn mục tiêu: hệ thống hóa cơ sở toán học của 7 mã đường truyền; thiết kế kiến trúc phân tầng với lõi thuần NumPy tách rời giao diện; triển khai đủ 18 yêu cầu chức năng từ FR-01 đến FR-18 với bảng mã 8B6T chuẩn IEEE 802.3; và xây dựng 10 thực nghiệm tái lập cùng 207 ca kiểm thử tự động. Hệ thống chạy hoàn toàn ngoại tuyến và công khai rõ phạm vi giáo dục, không tuyên bố mô phỏng tầng vật lý 100BASE-T4 3 đôi dây hay mạch PLL/CDR.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Khẳng định hoàn thành 18/18 FR, 207 ca kiểm thử và công khai phạm vi giáo dục.
- **Câu chuyển tiếp:** Tiếp theo, em xin tóm lược cơ sở lý thuyết cốt lõi của hệ thống.

### Slide 04 — Cơ sở lý thuyết mã hóa đường truyền (0.75 phút)

- **Lời thuyết minh:** Khi một mã nhóm g bit thành l khoảng mức điện áp, tốc độ ký hiệu là Rs = (l/g)Rb và số mẫu trên mỗi ký hiệu là Nsps = SPB * g / l. Hệ thống quy định SPB thuộc tập {24, 60, 120} chia hết cho 6 để Nsps luôn là số nguyên chính xác cho cả Manchester (tỷ lệ 1/2), 2B1Q (tỷ lệ 2) và 8B6T (tỷ lệ 4/3). Trong thiết kế mã đường truyền luôn có sự đánh đổi giữa cân bằng DC, mật độ chuyển mức, hiệu quả băng thông và yêu cầu SNR.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Làm rõ quan hệ Rs = (l/g)Rb, lý do SPB chia hết cho 6 và 4 tiêu chí đánh đổi.
- **Câu chuyển tiếp:** Để hiện thực hóa các mô hình toán học này một cách sạch và dễ kiểm chứng, hệ thống áp dụng kiến trúc phân tầng sau.

### Slide 05 — Kiến trúc tổng thể hệ thống (0.75 phút)

- **Lời thuyết minh:** Sơ đồ kiến trúc minh họa cấu trúc phân tầng một chiều: app.py chỉ khởi chạy ui.py, còn toàn bộ 6 module lõi (models, bitstream, encoders, waveform, spectrum, channel) chỉ phụ thuộc duy nhất NumPy, hoàn toàn không import Streamlit hay Matplotlib pyplot. Mọi đối tượng kết quả là frozen dataclass kèm mảng NumPy chỉ đọc, kiểm soát trần 600,000 mẫu trước khi cấp phát và luôn đóng Figure trong khối try...finally.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Trình bày sơ đồ kiến trúc phân tầng 1 chiều từ app.py -> ui.py -> lõi thuần NumPy.
- **Câu chuyển tiếp:** Kế tiếp là ngăn xếp công nghệ và phân chia trách nhiệm các module phần mềm.

### Slide 06 — Công nghệ sử dụng và cấu trúc phần mềm (0.75 phút)

- **Lời thuyết minh:** Phần mềm phát hành phiên bản 1.0.0 trên Python 3.12.10 với tập thư viện runtime tối giản gồm NumPy 2.5.5, Matplotlib 3.11.2, Pandas 2.3.3 và Streamlit 1.68.0. Đáng chú ý, SciPy không được import trong mã sản phẩm mà chỉ dùng trong bộ kiểm thử như một chuẩn đối chiếu độc lập cho Periodogram PSD. Bảng mã 8B6T được đóng gói bên trong package và nạp bằng importlib.resources nên chạy độc lập với thư mục làm việc.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Nhấn mạnh Python 3.12, NumPy 2.5.5, khóa phiên bản requirements-lock.txt và vai trò oracle của SciPy.
- **Câu chuyển tiếp:** Sau đây là nguyên lý và quy ước toán học của bảy phương pháp mã hóa đã triển khai.

### Slide 07 — Nguyên lý bảy phương pháp mã hóa (1.00 phút)

- **Lời thuyết minh:** Bảng tổng hợp đầy đủ quy ước của cả 7 mã: NRZ-L, NRZ-I, Manchester theo chuẩn IEEE 802.3, Differential Manchester, 2B1Q mã Gray 4 mức, 8B6T dùng bảng chuẩn 256 mục và MLT-3 chu trình 4 trạng thái. Tất cả đều được vector hóa bằng NumPy với độ phức tạp tuyến tính O(Kp), kể cả các mã có trạng thái thông qua tổng tích lũy cumsum và phép toán bit. Với 2B1Q và 8B6T, hệ thống đệm phải bit 0 và công bố rõ vùng đệm thay vì âm thầm cắt bỏ bit đầu vào.
- **Tham số / Thao tác trình diễn:** Chuẩn bị chuỗi mặc định `10110010` trên Tab 1 khi chuyển sang demo.
- **Kết quả quan sát kỳ vọng:** Trình bày rõ tập mức, tỷ số Rs/Rb, trạng thái khởi tạo và quy tắc đệm phải không cắt bỏ dữ liệu.
- **Câu chuyển tiếp:** Hãy quan sát kết quả mô phỏng dạng sóng miền thời gian của 7 mã này trong thực nghiệm EXP-01.

### Slide 08 — Kết quả mô phỏng dạng sóng (1.00 phút)

- **Lời thuyết minh:** Trên cùng chuỗi 16 bit dài 16 mili-giây, đồ thị dạng sóng bậc thang cho thấy rõ sự khác biệt về nhịp chuyển mức và biên độ. Manchester và Differential Manchester đạt 2000 baud với mật độ chuyển mức cao nhất. 2B1Q giảm tốc độ ký hiệu còn 500 baud nhưng công suất đo lên tới 6 V² do dùng mức ±3 V. Một chi tiết khoa học quan trọng là trên chuỗi ngắn 16 bit này, 8B6T kết thúc ở disparity D = 1 nên vẫn còn trung bình DC dư +0.083 V.
- **Tham số / Thao tác trình diễn:** EXP-01: chuỗi 16 bit `1011001001101001`, Rb = 1000 bit/s, A = 1.0 V, SPB = 60, N = 960 mẫu.
- **Kết quả quan sát kỳ vọng:** Manchester 2000 baud (1.31–1.50 chuyển/bit), 2B1Q 500 baud (P = 6.0 V²), 8B6T 750 baud (DC dư +0.083 V do kết thúc D=1).
- **Câu chuyển tiếp:** Chuyển sang miền tần số, ta phân tích phổ biên độ FFT một phía trên cùng bản ghi này.

### Slide 09 — Phân tích phổ FFT (0.75 phút)

- **Lời thuyết minh:** Phổ biên độ một phía tính bằng rfft với hệ số c[k] bằng 1 tại bin DC và bin Nyquist (khi N chẵn), bằng 2 ở các bin dương ghép cặp. Kết quả thực nghiệm xác nhận biên độ tại f = 0 khớp chính xác giá trị trung bình miền thời gian. Năng lượng của 2B1Q, 8B6T và MLT-3 tập trung ở dải tần thấp 0.125 đến 0.188 Rb, trong khi nhóm Manchester đẩy đỉnh phổ lên vùng tần số cao hơn hẳn.
- **Tham số / Thao tác trình diễn:** EXP-02: chuỗi 16 bit, Fs = 60 kHz, Δf = 62.5 Hz, không cửa sổ, không zero-padding ngầm.
- **Kết quả quan sát kỳ vọng:** Bin DC f=0 khớp chính xác |mean_v| (2B1Q = 1.0 V, Manchester = 0.0 V); đỉnh phổ Manchester dịch lên 0.69–0.75 Rb.
- **Câu chuyển tiếp:** Để đo băng thông chiếm dụng và kiểm chứng định lý Parseval trên chuỗi dài, ta sang thực nghiệm PSD.

### Slide 10 — Phân tích và so sánh PSD (1.00 phút)

- **Lời thuyết minh:** Trên chuỗi ngẫu nhiên 4096 bit, Periodogram PSD bảo toàn DC của hệ thống đạt sai số Parseval nhỏ hơn hoặc bằng 4.44 nhân 10 mũ trừ 16 cho cả hai cửa sổ boxcar và hann — trong đó cửa sổ hann được kiểm chứng theo đúng công suất có trọng số cửa sổ. Biểu đồ thanh BW90/Rb cho thấy 2B1Q và MLT-3 nén phổ tốt nhất dưới 0.5 Rb, còn hai mã Manchester cần băng thông rộng nhất khoảng 3.04 Rb. Em cũng nhấn mạnh đây là Periodogram hữu hạn, không phải ensemble PSD lý thuyết.
- **Tham số / Thao tác trình diễn:** EXP-03: chuỗi ngẫu nhiên 4096 bit (seed=42), N = 245,760, Δf = 0.244 Hz, cửa sổ Boxcar & Hann.
- **Kết quả quan sát kỳ vọng:** Sai số Parseval <= 4.44e-16 trên 14 tổ hợp; BW90/Rb: 2B1Q (0.421) < MLT-3 (0.496) < NRZ (0.83) < 8B6T (0.976) << Manchester (3.04).
- **Câu chuyển tiếp:** Tiếp theo, ta đối chiếu trực tiếp thành phần DC và mật độ chuyển mức trên chuỗi 256 bit.

### Slide 11 — Thành phần DC và đặc tính chuyển mức (1.00 phút)

- **Lời thuyết minh:** Hai biểu đồ đối chiếu thành phần DC và mật độ chuyển mức trên chuỗi 256 bit. Manchester và Differential Manchester đảm bảo DC bằng 0% tuyệt đối trên mọi chuỗi và giới hạn đoạn phẳng tối đa 1 mili-giây. 8B6T đo được 0.00% trên cả 4 kịch bản 256 bit này vì số khối trọng số dương chẵn nên kết thúc ở D = 0, đồng thời luôn có chuyển mức. Đáng chú ý, 2B1Q sinh tới 100% công suất DC ngay cả trên chuỗi xen kẽ 0101 vì mỗi cặp 01 đều ánh xạ về -1 V.
- **Tham số / Thao tác trình diễn:** EXP-04 & EXP-05: 5 mẫu chuỗi 256 bit (all_zeros, all_ones, alternating, long_runs L=16, random), ngưỡng DC = 1%.
- **Kết quả quan sát kỳ vọng:** Manchester/Diff 0% DC mọi chuỗi, max hằng <= 1 ms; 8B6T đo 0% trên 4 chuỗi 256b (D=0); 2B1Q 100% DC cả trên 0101.
- **Câu chuyển tiếp:** Thành phần DC lớn gây ra trôi đường nền nghiêm trọng thế nào trên kênh ghép tụ? Ta xem kết quả EXP-06.

### Slide 12 — Mô phỏng Baseline Wandering (1.00 phút)

- **Lời thuyết minh:** Khi đưa chuỗi 64 bit toàn 1 qua bộ lọc thông cao RC bậc nhất với hằng số thời gian tau bằng 8 Tb, đường nền b(t) của NRZ-L dâng mũ lên +0.9997 V, kéo tín hiệu thu tụt xuống chỉ còn 0.000335 V — khớp nghiệm giải tích e mũ trừ 8. Ngược lại, Manchester, MLT-3 và 8B6T giữ độ lệch đường nền nhỏ dưới 0.154 V, bảo toàn tốt biên độ tín hiệu thu. Về mặt cài đặt, hệ thống dùng kỹ thuật quét khối 256 mẫu O(N) và hàm math.expm1 để giữ độ chính xác số học cao.
- **Tham số / Thao tác trình diễn:** EXP-06: 64 bit toàn 1, τ/Tb = 8.0, Rb = 1000 bit/s, A = 1.0 V (mô hình RC bậc nhất nhân quả).
- **Kết quả quan sát kỳ vọng:** NRZ-L: b(T) = +0.9997 V, y(T) tụt còn +0.000335 V (khớp e^-8); Manchester max|b|=0.061 V, 8B6T 0.154 V.
- **Câu chuyển tiếp:** Suy giảm kênh truyền thứ hai là mô phỏng lệch xung nhịp thu vòng hở ở slide tiếp theo.

### Slide 13 — Mô phỏng Clock Desynchronization (1.00 phút)

- **Lời thuyết minh:** Thí nghiệm lệch xung nhịp vòng hở minh họa sự khác biệt căn bản giữa trượt ô thời gian và sai khác mức quyết định. Tại +30,000 ppm trên 128 bit NRZ-L, cả chuỗi xen kẽ lẫn chuỗi toàn 1 đều trượt đúng 111 ô, nhưng chuỗi toàn 1 cho 0% mismatch vì mọi ô đều có điện áp +1 V. Tại -30,000 ppm, 4 điểm cuối vượt ngoài cửa sổ quan sát và được đánh dấu ngoài miền mà không cắt ép. Em nhấn mạnh đây là mô hình vòng hở không PLL, nên mismatch rate không phải BER.
- **Tham số / Thao tác trình diễn:** EXP-07: 128 bit NRZ-L (alternating vs all_ones), ppm = ±30,000, pha = 0, nguồn lý tưởng.
- **Kết quả quan sát kỳ vọng:** +30,000 ppm: cả hai đều 111 slips, nhưng alternating 69 mismatch (53.91%) còn all_ones 0 mismatch (0.00%); -30,000 ppm có 4 điểm invalid.
- **Câu chuyển tiếp:** Tiếp theo là phần kiểm chứng chuyên sâu cho thuật toán 8B6T và quỹ đạo running disparity.

### Slide 14 — Kiểm chứng thuật toán 8B6T (0.75 phút)

- **Lời thuyết minh:** Bảng mã 8B6T 256 mục của dự án được trích xuất và đối chiếu độc lập ba nguồn từ IEEE 802.3 Annex 23A và sách Gilbert Held với 0 sai khác trên toàn bộ 1,536 ký hiệu tam phân, khóa bằng mã băm SHA-256. Thực nghiệm xác nhận khi lặp 4 lần byte 0x40 trọng số dương, khối 2 và 4 tự động đảo cực đưa DC về 0%, và trên 512 octet ngẫu nhiên quỹ đạo running disparity tại mọi biên khối luôn bị chặn tuyệt đối trong {0, 1}.
- **Tham số / Thao tác trình diễn:** EXP-08: 4x byte 0x40, chuỗi 9 bit `101100101`, chuỗi ngẫu nhiên 4096 bit (512 octet, seed=42).
- **Kết quả quan sát kỳ vọng:** 256 mục (134 w=0, 122 w=+1, 378 từ mã phát duy nhất); lặp 0x40 tự đảo cực cho DC=0%; 512 octet giữ D in {0,1}.
- **Câu chuyển tiếp:** Toàn bộ thuật toán này được kiểm chứng tự động và đo hiệu năng ra sao? Ta sang slide tiếp theo.

### Slide 15 — Kiểm thử phần mềm và hiệu năng (0.75 phút)

- **Lời thuyết minh:** Bộ kiểm thử tự động gồm 207 ca pytest trên 10 tệp đạt 100% không lỗi hay cảnh báo, kết hợp Ruff và pip check sạch. Tất cả 8 vấn đề kiểm toán độc lập từ AUD-01 đến AUD-08 đã được khắc phục triệt để, tiêu biểu là số học hữu tỷ Fraction cho xung nhịp và cơ chế Lazy CSV Export. Đo hiệu năng cho thấy lõi tính toán tại tải cực đại 491,520 mẫu chỉ mất trung vị 120.07 mili-giây, nhanh hơn mục tiêu 2 giây hơn 16 lần.
- **Tham số / Thao tác trình diễn:** EXP-09 & EXP-10: pytest -q, ruff check, benchmark 480..491,520 mẫu trên 8B6T & NRZ-L.
- **Kết quả quan sát kỳ vọng:** 207 passed, 0 failed/warnings; 8/8 audit resolved; lõi 120.07 ms @ 491,520 mẫu; Lazy CSV tránh trễ 2.91 s.
- **Câu chuyển tiếp:** Sau đây em xin giới thiệu giao diện thực tế và tiến hành trình diễn trực tiếp trên trình duyệt.

### Slide 16 — Dashboard và trình diễn thực tế (1.00 phút)

- **Lời thuyết minh:** Đây là ảnh chụp thực tế giao diện bảng điều khiển tiếng Việt 5 tab, đã được kiểm thử trực tiếp trên trình duyệt ở cả độ phân giải 1280x800 và 768x900 đạt 10/10 kịch bản. Trong phần demo trực tiếp, em thao tác nhanh 4 tình huống: chuyển đổi 7 mã và đệm bit 8B6T trên Tab 1; đối chiếu phổ FFT/PSD và trôi nền RC giữa NRZ-L với Manchester trên Tab 2-3; chứng minh Slips khác Mismatch trên Tab 4; và so sánh đa mã cùng Lazy CSV Export ở Tab 5.
- **Tham số / Thao tác trình diễn:** Demo trực tiếp tại http://127.0.0.1:8501: (1) `10110010` 7 mã & `101100101` 8B6T đệm +7 bit & `0x40 0x40`; (2) `All Ones 64b` NRZ-L vs Manchester trên Tab 2 & Tab 3 (τ/Tb=8); (3) `Alternating 128b` vs `All Ones 128b` ở +30,000 ppm trên Tab 4; (4) Tab 5 so sánh đa mã, bấm `Chuẩn bị tệp CSV` & thử nhập lỗi `10102A`.
- **Kết quả quan sát kỳ vọng:** 5 tab một hàng mượt mà, không ngoại lệ, xóa trạng thái cũ ngay khi nhập `10102A`.
- **Câu chuyển tiếp:** Sau phần trình diễn trực tiếp, em xin tổng kết kết quả đạt được và các giới hạn phạm vi.

### Slide 17 — Kết quả đạt được và giới hạn phạm vi (0.50 phút)

- **Lời thuyết minh:** Đồ án đã hoàn thiện đầy đủ 18/18 yêu cầu chức năng, đóng gói phiên bản 1.0.0 di động với bộ kịch bản cài đặt setup.bat, run.bat, test.bat đã kiểm chứng trên môi trường sạch. Đồng thời, báo cáo công khai minh bạch bốn giới hạn khoa học về Periodogram hữu hạn, 8B6T đơn luồng, bộ lọc RC bậc nhất và lệch xung nhịp vòng hở.
- **Tham số / Thao tác trình diễn:** Không thao tác demo.
- **Kết quả quan sát kỳ vọng:** Tóm tắt đối chiếu 18/18 FR, v1.0.0 di động và 4 giới hạn khoa học minh bạch.
- **Câu chuyển tiếp:** Cuối cùng, em xin trình bày kết luận và hướng phát triển của đề tài.

### Slide 18 — Kết luận và cảm ơn (0.50 phút)

- **Lời thuyết minh:** Hệ thống Digital Line Coding & Signal Visualizer v1.0.0 đã đáp ứng trọn vẹn mục tiêu khoa học và kỹ thuật đề ra, sẵn sàng phục vụ giảng dạy và tự học. Trong tương lai, hệ thống có thể mở rộng thêm kênh nhiễu AWGN, bộ lọc raised-cosine kèm biểu đồ mắt, mạch khôi phục xung nhịp vòng kín và bộ giải mã đo BER. Em xin chân thành cảm ơn quý thầy cô trong hội đồng và sẵn sàng trả lời các câu hỏi phản biện.
- **Tham số / Thao tác trình diễn:** Giữ sẵn ứng dụng chạy nền nếu hội đồng yêu cầu thử nghiệm thêm khi hỏi đáp.
- **Kết quả quan sát kỳ vọng:** Kết thúc đúng khung 14 phút, mời hội đồng đặt câu hỏi (sẵn sàng 5 slide backup).
- **Câu chuyển tiếp:** (Chuyển sang phần hỏi đáp — sử dụng Slide Backup 19–23 khi cần minh họa sâu.)

## 3. Danh mục 5 slide phụ lục phản biện (Backup Slides — Không tính vào thời lượng chính)

- **Backup 1 (Slide 19):** Công thức toán học và chuẩn hóa phổ (FFT, Periodogram PSD, Parseval có trọng số Hann, `math.expm1`).
- **Backup 2 (Slide 20):** Bảng mã 8B6T đối chiếu 3 nguồn (IEEE 802.3 Annex 23A, SHA-256) và vector hóa Running Disparity.
- **Backup 3 (Slide 21):** Lấy mẫu xung nhịp bằng số học hữu tỷ chính xác `fractions.Fraction` (khắc phục `AUD-02`).
- **Backup 4 (Slide 22):** Kiến trúc kiểm thử 207 ca `pytest` và tổng hợp khắc phục `8/8` vấn đề kiểm toán (`AUD-01..AUD-08`).
- **Backup 5 (Slide 23):** Giới hạn khoa học, khả năng ứng dụng thực tế và lộ trình mở rộng tương lai.
