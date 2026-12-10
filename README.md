# Digital Line Coding & Signal Visualizer

Ứng dụng mô phỏng và trực quan hóa mã đường truyền số (**Digital Line Coding**) phục vụ học tập và kiểm chứng xử lý tín hiệu số, xây dựng bằng **Python 3.12**, **NumPy**, **Matplotlib**, **Pandas** và **Streamlit**.

> **Trạng thái hiện tại (Bản nháp Phase P0 — Foundation):** Dự án đã khởi tạo cấu trúc gói `linecoding`, cấu hình đóng gói `pyproject.toml`, môi trường ảo Python 3.12, hợp đồng kiểu dữ liệu (`src/linecoding/models.py`) và kiểm thử nền tảng. Các thuật toán mã hóa, phân tích phổ (FFT/PSD/DC), mô phỏng kênh (Baseline Wandering, Clock De-sync) và giao diện Streamlit (`app.py`) sẽ được triển khai tuần tự ở các phase P1–P5 theo `docs/ROADMAP.md`.

## Phạm vi kỹ thuật mục tiêu

- **Nguồn dữ liệu nhị phân (FR-01, FR-02):** Nhập chuỗi bit thủ công (`0`/`1`) hoặc sinh tự động có `seed` tái lập được (`random`, `all_zeros`, `all_ones`, `alternating`, `long_runs`), độ dài `1–4096` bit.
- **7 kỹ thuật mã hóa đường truyền (FR-03..FR-09):**
  - `NRZ-L`: `0 -> -A`, `1 -> +A`.
  - `NRZ-I`: trạng thái đầu `-A`; đảo mức ở đầu chu kỳ bit khi gặp `1`, giữ nguyên khi gặp `0`.
  - `Manchester` (quy ước phân cực kiểu IEEE): `0 -> (+A, -A)`, `1 -> (-A, +A)` (luôn chuyển mức giữa bit).
  - `Differential Manchester`: mức cuối trước thời điểm 0 là `-A`; đảo mức đầu bit khi gặp `0`, giữ mức đầu bit khi gặp `1`, luôn đảo mức ở giữa bit.
  - `2B1Q` (mã Gray): `00 -> -3A`, `01 -> -A`, `11 -> +A`, `10 -> +3A` (đệm `0` bên phải nếu lẻ bit).
  - `8B6T`: ánh xạ dữ liệu 100BASE-T4 (IEEE Std 802.3 Clause 23 / Annex 23A) với quy tắc running disparity `D` và đệm `0` bên phải tới bội số của 8 bit (triển khai ở Phase P2 sau khi xác minh bảng mã gốc 256 mục).
  - `MLT-3`: chu trình trạng thái `[0, +A, 0, -A]` bắt đầu ở chỉ số `0` (`0 V`); tiến 1 trạng thái khi gặp `1`, giữ nguyên khi gặp `0`.
- **Phân tích miền thời gian & miền tần số (FR-10..FR-13):** Dạng sóng bậc thang chính xác theo `Rb` và `SPB`, phổ biên độ một phía (**One-sided FFT Amplitude Spectrum**, đơn vị `V`), mật độ phổ công suất (**One-sided Periodogram PSD**, đơn vị `V²/Hz`, bảo toàn thành phần DC), và phát hiện thành phần một chiều (**DC Detection**).
- **Mô phỏng suy giảm kênh truyền (FR-14, FR-15):**
  - **Baseline Wandering:** Mô hình ghép xoay chiều thông cao RC rời rạc nhân quả theo tỷ số hằng số thời gian `tau / Tb`.
  - **Clock De-synchronization:** Mô hình lấy mẫu bộ thu vòng hở (**open-loop receiver sampling**) với sai lệch tần số (`ppm`) và pha ban đầu (`phase`), thống kê số điểm hợp lệ/ngoài miền, số lần trượt ô thời gian (**temporal slips**) và tỷ lệ sai khác quyết định mức điện áp symbol/chip.

## Cài đặt môi trường

Yêu cầu **Python 3.12**.

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

### Linux / macOS (POSIX)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Kiểm thử và kiểm tra chất lượng mã nguồn

Chạy từ thư mục gốc dự án khi đã kích hoạt `.venv`:

```powershell
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

> Lưu ý: Điểm vào giao diện `python -m streamlit run app.py` sẽ được kích hoạt từ **Phase P5** sau khi hoàn tất và kiểm chứng toàn bộ lõi tính toán khoa học.

## Giới hạn phạm vi (Scope & Limitations)

- Một số giáo trình viễn thông có thể dùng quy ước đảo cực cho `NRZ-L`, `Manchester` hoặc bảng ánh xạ khác cho `2B1Q`; ứng dụng này cố định và công khai quy ước trong `docs/ALGORITHMS.md`.
- Mô phỏng `8B6T` (khi hoàn tất ở P2) chỉ bao phủ bảng mã hóa dữ liệu 100BASE-T4 và quy tắc disparity, **không** mô phỏng toàn bộ tầng vật lý Ethernet PHY (framing, scrambling, phân chia đa đôi dây hay mã điều khiển).
- Mô phỏng `Baseline Wandering` và `Clock De-sync` là mô hình giáo dục có công thức giải tích tường minh (bộ lọc RC bậc nhất nhân quả và bộ lấy mẫu vòng hở không có PLL/CDR hay bộ cân bằng), trong đó sai khác mức quyết định là **symbol/chip level decision mismatch**, **không phải** Bit Error Rate (BER) của bộ thu hoàn chỉnh.

## Tài liệu đặc tả nội bộ

- Đặc tả yêu cầu: `docs/SPEC.md`
- Công thức toán học & hợp đồng API: `docs/ALGORITHMS.md`
- Kiến trúc mô-đun: `docs/ARCHITECTURE.md`
- Kế hoạch kiểm thử: `docs/TEST_PLAN.md`
- Lộ trình & trạng thái: `docs/ROADMAP.md`, `docs/STATUS.md`
- Nguồn tham khảo kỹ thuật: `docs/REFERENCES.md`
