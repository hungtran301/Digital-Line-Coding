# HƯỚNG DẪN SỬ DỤNG ỨNG DỤNG (`USER_GUIDE.md`)

Tài liệu này hướng dẫn chi tiết cách cài đặt, khởi chạy và khai thác toàn bộ tính năng của ứng dụng **Digital Line Coding & Signal Visualizer** (phiên bản phát hành **`v1.0.0`**).

> **Lưu ý phát hành:** Đây là **bản phân phối mã nguồn di động (*portable source distribution*)**, **không** phải tệp thực thi độc lập (`.exe`). **Không cần Antigravity** để cài đặt hay chạy ứng dụng. Lần cài đặt thư viện ban đầu có thể cần kết nối Internet; sau khi tất cả thư viện phụ thuộc đã được cài đặt, ứng dụng chạy cục bộ hoàn toàn ngoại tuyến (*offline*).

---

## 1. Yêu cầu hệ thống

- **Hệ điều hành:** Windows 10/11, Linux hoặc macOS.
- **Python:** Phiên bản `3.12` trở lên (đã kiểm chứng trên `Python 3.12.10`).
- **Bộ nhớ & Trình duyệt:** Tối thiểu `4 GB RAM`, trình duyệt web hiện đại (Chrome, Edge, Firefox) với độ phân giải khuyến nghị từ `1280×800` trở lên (hỗ trợ cả màn hình hẹp `768×900`).
- **Kết nối mạng:** Chỉ cần Internet trong bước cài đặt thư viện; ứng dụng chạy hoàn toàn ngoại tuyến (*offline*) sau khi cài xong.

---

## 2. Cài đặt môi trường và khởi chạy ứng dụng

### 2.1. Cách nhanh trên Windows (khuyến nghị) — Kịch bản `.bat`
Chạy trực tiếp từ thư mục gốc dự án (hỗ trợ đường dẫn có khoảng trắng, ký tự tiếng Việt và chạy từ thư mục làm việc khác):

```cmd
:: Cài đặt .venv cục bộ từ requirements-lock.txt và kiểm chứng import + bảng mã 8B6T
setup.bat

:: Khởi chạy bảng điều khiển tại http://127.0.0.1:8501 (chỉ lắng nghe nội bộ)
run.bat

:: Chạy toàn bộ kiểm thử (pytest, ruff check, ruff format --check, pip check)
test.bat
```

### 2.2. Cài đặt & khởi chạy thủ công trên Windows (PowerShell)
Mở PowerShell tại thư mục gốc của dự án và chạy lần lượt:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

### 2.3. Trên Linux / macOS
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install --no-deps -e .
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

### 2.4. Tái lập bộ thực nghiệm khoa học (`EXP-01`..`EXP-09`)
```powershell
.\.venv\Scripts\python.exe scripts/generate_experiments.py
```

Trình duyệt sẽ mở tại địa chỉ `http://127.0.0.1:8501` (nếu cổng `8501` đang bị chiếm, `run.bat` sẽ báo rõ lỗi và không tự tắt tiến trình khác; bạn có thể chạy thủ công với `--server.port 8502`). Để dừng ứng dụng, nhấn `Ctrl + C` trong cửa sổ terminal.

---

## 3. Tổng quan giao diện bảng điều khiển

Giao diện gồm hai khu vực chính:
1. **Thanh cấu hình bên trái (Sidebar):** Chứa biểu mẫu `Cấu hình mô phỏng` kết thúc bằng nút **`Áp dụng / Mô phỏng`** (giúp tránh tính lại trên từng phím gõ) và nhóm **`Tùy chọn hiển thị đồ thị`** cập nhật tức thì góc nhìn mà không cần chạy lại lõi tính toán.
2. **Khu vực hiển thị chính:** Gồm hộp cảnh báo đệm bit (khi có đệm `0`), lưới 5 chỉ số tóm tắt (`Số bit`, `Thời lượng quan sát`, `Tốc độ Symbol/Chip`, `Điện áp trung bình DC & Công suất`, `Tỷ phần công suất DC`) và 5 tab phân tích.

![Giao diện chính Tab 1 — Dạng sóng miền thời gian NRZ-L mặc định](assets/screenshots/dashboard_tab1_waveform.png)

---

## 4. Hướng dẫn sử dụng các điều khiển cấu hình

### 4.1. Nguồn dữ liệu nhị phân
- **Nhập chuỗi bit thủ công (`Manual`):** Nhập chuỗi gồm ký tự ASCII `0`, `1` và khoảng trắng/xuống dòng (ví dụ `1011 0010`). Độ dài từ `1` đến `4096` bit.
- **Sinh chuỗi bit tự động (`Generator`):** Chọn một trong 5 chế độ:
  - `Ngẫu nhiên có seed (Seeded Random)`: tái lập 100% theo `Random Seed` (`0 .. 2³² − 1`, mặc định `42`).
  - `Toàn bit 0 (All Zeros)` / `Toàn bit 1 (All Ones)`: hữu ích để khảo sát thành phần DC và trôi đường nền.
  - `Xen kẽ 0101... (Alternating)`: khảo sát tần số chuyển mức cao và trượt xung nhịp.
  - `Chuỗi chạy dài L bit 0 / L bit 1 (Long Runs)`: lặp khối $L$ bit `0` và $L$ bit `1` (cắt đúng `Số lượng bit sinh`), dùng minh họa suy giảm droop của bộ lọc RC.

### 4.2. Mã đường truyền và tham số lấy mẫu
- **Kỹ thuật mã hóa:** Chọn 1 trong 7 mã: `NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `8B6T`, `MLT-3`.
- **Tốc độ bit `Rb`:** `10 .. 100,000 bit/s` (mặc định `1000 bit/s`).
- **Biên độ danh định `A`:** `0.1 .. 5.0 V` (mặc định `1.0 V`). Lưu ý `2B1Q` sử dụng 4 mức `±A, ±3A`.
- **Số mẫu trên mỗi bit (`SPB`):** Chọn `24`, `60` (mặc định) hoặc `120`. Tần số lấy mẫu là $F_s = R_b \times \text{SPB}$; tổng số mẫu tối đa cho phép là `600,000`.

### 4.3. Phổ, đường nền RC và lệch xung nhịp
- **Cửa sổ ước lượng PSD:** `Boxcar` (chữ nhật, mặc định) hoặc `Hann` (periodic Hann).
- **Ngưỡng phát hiện DC:** Tỷ phần công suất DC $\theta \in [0, 1]$ (mặc định `0.01`, tức `1%`).
- **Hằng số thời gian chuẩn hóa RC (`τ / Tb`):** `0.25 .. 128.0` (mặc định `8.0`).
- **Sai lệch tần số xung nhịp thu (`ppm`):** `-50,000 .. +50,000 ppm` (mặc định `0`). Giá trị dương nghĩa là xung nhịp thu nhanh hơn phát; giá trị âm là chậm hơn.
- **Độ lệch pha ban đầu `φ`:** `-0.49 .. +0.49` chu kỳ $T_s$ (mặc định `0.00`).
- **Nguồn tín hiệu lấy mẫu xung nhịp:** Chọn `Tín hiệu phát lý tưởng x(t)` hoặc `Tín hiệu sau ghép AC y(t)` để quan sát tác động kết hợp của trôi đường nền và lệch xung nhịp.

> Sau khi điều chỉnh bất kỳ thông số nào trong biểu mẫu trên, hãy nhấn **`Áp dụng / Mô phỏng`** để cập nhật kết quả.

---

## 5. Khai thác 5 tab phân tích

### Tab 1 — `1. Dạng sóng`
Hiển thị quy ước mã hóa tiếng Việt của kỹ thuật đang chọn, dạng sóng bậc thang $x(t)$ (tối đa `64` bit mặc định, mở rộng tới `128` bit), vùng gạch chéo màu đỏ kèm nhãn `0p` nếu có bit đệm (`2B1Q` lẻ bit hoặc `8B6T` không chia hết cho 8), cùng mật độ chuyển mức thực đo. Bạn có thể trượt cửa sổ quan sát bằng `Bit bắt đầu hiển thị` và `Số bit hiển thị tối đa`, đổi đơn vị `ms`/`s`, bật/tắt ranh giới bit ($T_b$), ranh giới symbol/chip ($T_s$) và nhãn bit `0`/`1`.

### Tab 2 — `2. Phổ FFT & PSD`
Hiển thị đồng thời hai đồ thị chung trục tần số:
- **Trên:** Phổ biên độ FFT một phía ($\text{V}$, không cửa sổ), đánh dấu kim cương đỏ tại bin DC ($f = 0$).
- **Dưới:** Mật độ phổ công suất Periodogram PSD ($\text{V}^2/\text{Hz}$ hoặc thang `dB re 1 V²/Hz` khi bật hộp kiểm), bảo toàn thành phần DC.
- **Bảng chỉ số DC:** Hiển thị điện áp trung bình có dấu ($\text{V}$), công suất DC ($\text{V}^2$), tổng công suất ($\text{V}^2$), tỷ phần DC (%), ngưỡng, kết luận DC và độ phân giải tần số $\Delta f$ ($\text{Hz}$).

![Giao diện Tab 2 — Phổ biên độ FFT, Periodogram PSD và bảng chỉ số DC](assets/screenshots/dashboard_tab2_spectrum.png)

### Tab 3 — `3. Trôi đường nền RC`
Vẽ chồng 3 đường phân biệt rõ cả màu sắc và kiểu nét: tín hiệu gốc $x(t)$ (chấm mờ), đường nền trôi $b(t)$ (nét đứt đỏ) và tín hiệu thu sau ghép xoay chiều $y(t) = x(t) - b(t)$ (nét liền xanh). Kèm 3 chỉ số: hằng số thời gian $\tau$, độ lệch nền cực đại $\max|b(t)|$ và giá trị đường nền cuối bản ghi $b(T)$.

### Tab 4 — `4. Lệch xung nhịp`
Hiển thị tín hiệu đầu vào bộ lấy mẫu cùng 3 loại điểm đánh dấu: tâm lấy mẫu danh định (`^`), điểm lấy mẫu hợp lệ khớp mức (`o` xanh) và điểm lấy mẫu sai khác mức quyết định (`X` đỏ). Kèm 4 chỉ số xếp lưới `2 + 2`: `Mẫu hợp lệ / Ngoài miền`, `Sai khác mức quyết định (Mismatch)`, `Trượt ô thời gian (Slips)` và `Chu kỳ lấy mẫu Tr vs Ts`. Lưu ý: chỉ số Mismatch **không phải BER**.

### Tab 5 — `5. So sánh & Xuất dữ liệu`
- **So sánh đa mã:** Đánh dấu hộp kiểm `Tính toán bảng so sánh và chồng phổ PSD cho các mã đã chọn`, chọn các mã cần đối chiếu. Hệ thống tự động đệm chung chuỗi gốc tới bội số của `8` bit để đảm bảo cùng $R_b, A, F_s$ và thời lượng, hiển thị bảng đối chiếu công suất/DC/mật độ chuyển mức và đồ thị chồng phổ PSD.
- **Xuất CSV theo yêu cầu (Lazy Export):** Nhấn nút **`Chuẩn bị tệp CSV (...)`** để tuần tự hóa mẫu dạng sóng và đường nền RC vào bộ nhớ; khi sẵn sàng, nút **`Tải xuống CSV`** sẽ xuất hiện kèm dung lượng tệp. Bộ đệm CSV tự động được xóa khi bạn đổi cấu hình để tránh tải nhầm tệp cũ.
- **Xuất ảnh PNG (`150 DPI`):** Đánh dấu hộp kiểm `Kết xuất ảnh PNG (150 DPI)` để xuất trực tiếp ảnh dạng sóng và ảnh phổ từ bộ nhớ (`BytesIO`).

---

## 6. Thông báo lỗi thường gặp và khắc phục sự cố

| Tình huống / Thông báo lỗi | Nguyên nhân | Cách khắc phục |
|---|---|---|
| `Binary input is empty...` | Ô chuỗi bit thủ công bị trống hoặc chỉ có khoảng trắng. | Nhập ít nhất 1 ký tự `0` hoặc `1` rồi nhấn `Áp dụng / Mô phỏng`. |
| `found invalid character(s)...` | Chuỗi chứa ký tự khác `0`/`1` (chữ cái, số `2`, chữ số full-width `０１`). | Xóa các ký tự không hợp lệ; chỉ dùng `0`, `1` và khoảng trắng ASCII. |
| `exceeds maximum of 4096 bits` | Chuỗi thủ công vượt quá 4096 bit. | Rút ngắn chuỗi xuống `≤ 4096` bit. |
| `run_length must be between 1 and ...` | Ở chế độ `Long Runs`, độ dài khối `L` lớn hơn `Số lượng bit sinh`. | Giảm `L` nhỏ hơn hoặc bằng `Số lượng bit sinh`. |
| Kết quả cũ biến mất khi nhập sai | Thiết kế an toàn chủ động xóa `active_bundle` để tránh hiển thị kết quả cũ gây nhầm lẫn. | Sửa tham số hợp lệ và nhấn lại `Áp dụng / Mô phỏng`; kết quả mới sẽ hiển thị bình thường. |
| Lệnh `streamlit` không nhận diện | Chưa kích hoạt môi trường ảo `.venv` hoặc chưa chạy `setup.bat`. | Chạy `setup.bat` rồi `run.bat`, hoặc dùng trực tiếp `.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501`. |
| `setup.bat` báo thiếu Python 3.12 | Máy chưa cài Python 3.12 hoặc chưa đăng ký `py` launcher. | Cài Python 3.12 từ python.org (chọn *Install launcher* / *Add to PATH*) rồi chạy lại `setup.bat`. |
| `run.bat` báo cổng `8501` bị chiếm | Một ứng dụng khác đang lắng nghe trên `127.0.0.1:8501`. | Đóng ứng dụng đó hoặc chạy thủ công trên cổng khác (`--server.port 8502`). |

---

## 7. Tài liệu học thuật liên quan & Giới hạn khoa học

- **Tài liệu đi kèm:** [Báo cáo khoa học](ACADEMIC_REPORT.md), [Cơ sở lý thuyết](THEORY.md), [Thiết kế hệ thống](SYSTEM_DESIGN.md), [Triển khai](IMPLEMENTATION.md), [Thực nghiệm](EXPERIMENTS.md), [Kịch bản demo](DEMO_SCRIPT.md), [Câu hỏi bảo vệ](DEFENSE_QA.md), [Ghi chú phát hành](../RELEASE_NOTES.md).
- **Giới hạn khoa học:** (1) FFT/PSD tính trên bản ghi hữu hạn, không phải *ensemble PSD* lý thuyết; (2) 8B6T chặn *running disparity* trong $D \in \{0, 1\}$ (không đảm bảo DC bằng `0` tuyệt đối trên mọi chuỗi hữu hạn kết thúc ở $D = 1$) và chỉ mô phỏng luồng dữ liệu đơn luồng, chưa gồm 3 đôi dây xoắn/khung điều khiển của chuẩn 100BASE-T4 PHY đầy đủ; (3) trôi đường nền dùng mạch thông cao RC bậc nhất nhân quả; (4) lệch xung nhịp là mô hình lấy mẫu vòng hở không có PLL/CDR nên `mismatch_rate` không phải BER đầu-cuối.
