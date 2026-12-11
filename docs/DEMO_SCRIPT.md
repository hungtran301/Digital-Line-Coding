# KỊCH BẢN TRÌNH DIỄN ỨNG DỤNG 10–15 PHÚT (`DEMO_SCRIPT.md`)

Kịch bản này hướng dẫn trình bày và thao tác trực tiếp trên **Digital Line Coding & Signal Visualizer** trong thời lượng **12–14 phút**. Mọi giá trị kỳ vọng dưới đây đều đã được kiểm chứng trực tiếp từ thực nghiệm thực tế (`EXPERIMENTS.md` và kiểm thử trình duyệt).

---

## Tổng quan phân bổ thời gian

| Phần | Nội dung | Thời lượng dự kiến |
|---|---|---:|
| 1 | Giới thiệu đề tài, mục tiêu & khởi chạy ứng dụng | 1.5 phút |
| 2 | Giới thiệu giao diện & trình diễn 7 kỹ thuật mã hóa + đệm bit | 3.0 phút |
| 3 | Phân tích phổ FFT, PSD & thành phần DC | 2.5 phút |
| 4 | Mô phỏng trôi đường nền RC (Baseline Wandering) | 1.5 phút |
| 5 | Mô phỏng lệch xung nhịp vòng hở (Slips vs Mismatch) | 2.0 phút |
| 6 | So sánh đa mã, xuất CSV/PNG & kiểm thử/hiệu năng | 2.0 phút |
| 7 | Kết luận & giới hạn phạm vi | 1.0 phút |
| **Tổng** | | **13.5 phút** |

---

## Phần 1 — Giới thiệu & Khởi chạy ứng dụng (1.5 phút)

- **Thao tác:** Mở terminal tại thư mục gốc dự án và chạy:
  ```powershell
  .\.venv\Scripts\python.exe -m streamlit run app.py
  ```
- **Lời thuyết minh gợi ý:**
  > "Xin chào hội đồng. Đề tài của chúng tôi là **Digital Line Coding & Signal Visualizer** — hệ thống mô phỏng mã hóa đường truyền số và trực quan hóa tín hiệu xây dựng trên Python 3.12, với lõi tính toán khoa học thuần NumPy tách biệt hoàn toàn khỏi giao diện Streamlit. Mục tiêu của hệ thống là mô phỏng chính xác 7 kỹ thuật mã hóa đường truyền, phân tích phổ FFT/PSD bảo toàn DC thỏa định lý Parseval, đồng thời minh họa định lượng hai suy giảm kênh truyền quan trọng là trôi đường nền RC và lệch xung nhịp thu vòng hở."

---

## Phần 2 — Giao diện & Trình diễn 7 kỹ thuật mã hóa + Đệm bit (3.0 phút)

### Kịch bản 2A: 7 kỹ thuật mã hóa trên chuỗi mặc định 8 bit
- **Cấu hình:** Nguồn `Manual`, chuỗi `10110010`, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$ ($F_s = 60{,}000\,\text{Hz}$, $N = 480$ mẫu, thời lượng `8 ms`).
- **Thao tác:** Lần lượt chọn từng mã trong danh sách `Kỹ thuật mã hóa` và nhấn `Áp dụng / Mô phỏng` ở Tab `1. Dạng sóng` (bật `Hiện ranh giới symbol/chip (Ts)` để thấy rõ độ rộng symbol):
  - `NRZ-L`, `NRZ-I`, `MLT-3`: `1000 baud` (`60` mẫu/mức).
  - `Manchester`, `Differential Manchester`: `2000 baud` (`30` mẫu/chip, luôn đảo mức giữa bit).
  - `2B1Q`: `500 baud` (`120` mẫu/symbol, 4 mức `±1 V, ±3 V`, công suất đo `7.0000 V²`).
  - `8B6T`: `750 baud` (`80` mẫu/symbol tam phân, 6 symbol cho 8 bit).
- **Lời thuyết minh gợi ý:**
  > "Trên cùng chuỗi `10110010` và thời lượng `8 ms`, có thể thấy trực quan sự đánh đổi tốc độ baud: nhóm Manchester tăng gấp đôi lên `2000 baud` để đảm bảo chuyển mức giữa mỗi bit, còn `2B1Q` giảm xuống `500 baud` và `8B6T` là `750 baud`."

### Kịch bản 2B: Minh họa đệm bit phải (`Right-padding`) và đảo cực `8B6T`
- **Cấu hình 1 (Đệm bit):** Nhập chuỗi 9 bit `101100101`, chọn `8B6T`, nhấn `Áp dụng / Mô phỏng`.
  - **Kết quả quan sát:** Hiện hộp thông báo màu xanh `9 -> 16 bit (+7 bit 0)`, thời lượng `16 ms`, vùng `9..16 ms` trên đồ thị có nền gạch chéo đỏ và nhãn `0p`.
- **Cấu hình 2 (Running Disparity 8B6T):** Nhập `01000000 01000000` (hai lần byte `0x40` có trọng số `+1`), giữ `8B6T`, nhấn `Áp dụng / Mô phỏng`.
  - **Kết quả quan sát:** Octet 1 phát `[+1, 0, +1, 0, 0, -1]` (`D: 0 → 1`); octet 2 tự động đảo dấu toàn bộ thành `[-1, 0, -1, 0, 0, +1]` (`D: 1 → 0`), giữ điện áp trung bình DC đúng **`+0.0000 V` (`0.00%`)**.
- **Lời thuyết minh gợi ý:**
  > "Với bảng mã 8B6T chuẩn 256 mục đối chiếu 3 nguồn từ IEEE 802.3 Annex 23A, khi lặp lại cùng byte trọng số dương `0x40`, bộ mã hóa tự động đảo cực khối thứ hai để giữ running disparity bị chặn trong `{0, 1}` và triệt tiêu DC."

---

## Phần 3 — Phân tích phổ FFT, PSD và Thành phần DC (2.5 phút)

- **Cấu hình:** Chuyển nguồn sang `Generator` → `Toàn bit 1 (All Ones)`, độ dài `64` bit, $R_b = 1000\,\text{bit/s}$, $A = 1.0\,\text{V}$, $\text{SPB} = 60$.
- **Thao tác:**
  1. Chọn `NRZ-L`, nhấn `Áp dụng / Mô phỏng`, mở Tab `2. Phổ FFT & PSD`.
     - **Kết quả quan sát:** `DC mean = +1.0000 V`, `P_DC = 1.0000 V²`, tỷ phần DC **`100.00%`** (`Có thành phần DC`), vạch đỏ nổi bật tại `f = 0 Hz`.
  2. Đổi sang `Manchester`, nhấn `Áp dụng / Mô phỏng`, quan sát lại Tab `2. Phổ FFT & PSD`.
     - **Kết quả quan sát:** `DC mean = +0.0000 V`, tỷ phần DC **`0.00%`** (`Không phát hiện DC`), phổ tại `f = 0` bằng `0`, năng lượng dịch sang vùng tần số cao quanh `1 kHz` (`1.0 Rb`). Bật thử checkbox `Hiển thị PSD theo thang dB` và `Chuẩn hóa trục tần số theo f / Rb`.
- **Lời thuyết minh gợi ý:**
  > "Hệ thống tách bạch rõ phổ biên độ FFT một phía (đơn vị Volt) và mật độ phổ công suất Periodogram PSD (đơn vị V²/Hz) không khử trung bình mặc định để bảo toàn hoàn toàn công suất DC. Phép tính PSD đã được kiểm chứng thỏa định lý Parseval rời rạc đến sai số máy $10^{-16}$."

---

## Phần 4 — Mô phỏng trôi đường nền RC (1.5 phút)

- **Cấu hình:** Giữ `Generator` → `All Ones`, độ dài `64` bit, `τ / Tb = 8.0`.
- **Thao tác:**
  1. Chọn `NRZ-L`, nhấn `Áp dụng / Mô phỏng`, mở Tab `3. Trôi đường nền RC`.
     - **Kết quả quan sát:** Đường nền nét đứt đỏ `b(t)` dâng theo hàm mũ lên **`+0.9997 V`** cuối bản ghi (`max |b| = 0.9997 V`), kéo tín hiệu thu `y(t)` suy giảm sát `0.0003 V` (hiện tượng *droop*).
  2. Chuyển sang `Manchester` (giữ `τ / Tb = 8.0`), nhấn `Áp dụng / Mô phỏng`.
     - **Kết quả quan sát:** Đường nền `b(t)` chỉ dao động nhỏ quanh `0 V` (`max |b| = 0.0606 V`, `b(T) = +0.0312 V`), tín hiệu thu bảo toàn tốt biên độ `±1 V`.
- **Lời thuyết minh gợi ý:**
  > "Đây là mô hình lọc thông cao RC bậc nhất nhân quả rời rạc, không phải nhiễu cộng ngẫu nhiên. Kết quả cho thấy trực quan vì sao các đường truyền ghép tụ hoặc biến áp bắt buộc dùng mã cân bằng DC."

---

## Phần 5 — Mô phỏng lệch xung nhịp vòng hở (2.0 phút)

- **Cấu hình:** `Generator` → `Xen kẽ 0101... (Alternating)`, độ dài `128` bit, mã `NRZ-L`, nguồn `Tín hiệu phát lý tưởng x(t)`, pha `0.00`.
- **Thao tác:** Mở Tab `4. Lệch xung nhịp`, lần lượt thử:
  1. `ppm = 0`: `128 / 0` mẫu hợp lệ/ngoài miền, `0` slips, `0` mismatch (`0.00%`).
  2. `ppm = +30000` (thu nhanh hơn +3%): `128 / 0` hợp lệ, **`111` slips**, **`69` mismatch (`53.91%`)**. Các dấu `X` đỏ xuất hiện dày đặc ở nửa sau chuỗi khi pha trượt vượt nửa chu kỳ bit.
  3. Giữ `ppm = +30000`, đổi mẫu chuỗi sang `All Ones` (`128` bit): vẫn có đúng **`111` slips**, nhưng **`0` mismatch (`0.00%`)**!
- **Lời thuyết minh gợi ý:**
  > "Thí nghiệm này minh họa một điểm học thuật rất quan trọng: mô hình của chúng tôi là thí nghiệm lấy mẫu vòng hở không có PLL, nên chỉ số Mismatch đo sai khác mức điện áp quyết định chứ không phải Bit Error Rate (BER). Trên chuỗi toàn bit 1, xung nhịp vẫn trượt 111 ô thời gian nhưng không gây sai mức điện áp vì mọi ô đều là `+1 V`."

---

## Phần 6 — So sánh đa mã, Xuất dữ liệu & Kiểm thử/Hiệu năng (2.0 phút)

- **Thao tác:**
  1. Chuyển `Manual` → `101100101` (9 bit), mở Tab `5. So sánh & Xuất dữ liệu`, tích hộp kiểm `Tính toán bảng so sánh và chồng phổ PSD`.
     - **Kết quả quan sát:** Hệ thống tự động đệm chung `+7` bit thành `16` bit (`16 ms`, `960` mẫu) cho cả 7 mã, hiển thị bảng công suất thực đo (`2B1Q` cao nhất do dùng `±3A`), tỷ phần DC, mật độ chuyển mức và đồ thị chồng PSD.
  2. Bấm nút **`Chuẩn bị tệp CSV`** (minh họa cơ chế lazy export chỉ tạo khi cần) và bật checkbox **`Kết xuất ảnh PNG (150 DPI)`** để hiện các nút tải xuống.
  3. (Tùy chọn) Nhập nhanh chuỗi sai `10102A` → `Áp dụng` để chứng minh hệ thống xóa ngay kết quả cũ và báo lỗi rõ ràng.
- **Lời thuyết minh gợi ý:**
  > "Toàn bộ hệ thống được bảo vệ bởi `207` ca kiểm thử tự động `pytest` (0 lỗi, 0 cảnh báo), đạt chuẩn tĩnh `Ruff`, và đo hiệu năng lõi trên tải cực đại `4096` bit × `120 SPB` (`491,520` mẫu) chỉ mất trung vị `120 ms` — nhanh hơn nhiều ngưỡng phản hồi `2 giây`."

---

## Phần 7 — Kết luận (1.0 phút)

- **Lời thuyết minh gợi ý:**
  > "Tóm lại, ứng dụng đã hoàn thành toàn bộ 18 yêu cầu chức năng `FR-01..FR-18`, kết hợp tính chính xác khoa học (Parseval, bảng mã 8B6T chuẩn IEEE 802.3, số học hữu tỷ cho xung nhịp) với khả năng trực quan hóa tương tác. Hệ thống cũng công khai rõ giới hạn phạm vi giáo dục: 8B6T mô phỏng đơn luồng không gồm phân kênh 3 đôi dây PHY, và lệch xung nhịp là mô hình vòng hở không có PLL/CDR. Xin cảm ơn hội đồng và sẵn sàng trả lời câu hỏi."
