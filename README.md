# Digital Line Coding & Signal Visualizer (`v1.0.0`)

Ứng dụng mô phỏng, phân tích phổ và trực quan hóa mã hóa đường truyền số (**Digital Line Coding & Signal Visualizer**, phiên bản phát hành **`v1.0.0`**) phục vụ giảng dạy, học tập và thực nghiệm Xử lý tín hiệu số / Truyền số liệu. Ứng dụng được xây dựng bằng **Python 3.12**, **NumPy**, **Matplotlib**, **Pandas** và **Streamlit**, tách biệt hoàn toàn giữa lõi tính toán khoa học thuần NumPy (`src/linecoding/`) và tầng giao diện hiển thị (`app.py`, `src/linecoding/ui.py`).

> **Hình thức phát hành:** Đây là **bản phân phối mã nguồn di động (*portable source distribution*)**, **không** phải tệp thực thi độc lập (`.exe`). **Không cần Antigravity** để cài đặt, chạy hoặc kiểm thử ứng dụng. Lần cài đặt thư viện đầu tiên có thể cần kết nối Internet; sau khi tất cả thư viện phụ thuộc đã được cài vào `.venv`, ứng dụng chạy hoàn toàn cục bộ không cần Internet (*offline*).
>
> **Lưu ý quan trọng về bản công khai trên GitHub (`codebook_8b6t.csv`):** Do chưa có ủy quyền pháp lý chính thức để phân phối lại bảng tra cứu trích xuất từ tiêu chuẩn có bản quyền *IEEE Std 802.3*, tệp `src/linecoding/data/codebook_8b6t.csv` **không được đưa lên kho GitHub công khai này**. Khi nhân bản (`git clone`) từ GitHub mà chưa tự cung cấp tệp bảng mã này, **6/7 kỹ thuật mã hóa** (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `MLT-3`) hoạt động đầy đủ; riêng **`8B6T`**, bước kiểm chứng 8B6T trong `setup.bat`, các ca kiểm thử phụ thuộc 8B6T trong `pytest`/`test.bat`, và `scripts/generate_experiments.py` yêu cầu người dùng tự bổ sung tệp `src/linecoding/data/codebook_8b6t.csv` khớp đặc tả và mã băm SHA-256 ghi tại [src/linecoding/data/provenance.md](src/linecoding/data/provenance.md).

## Tính năng đã triển khai (`FR-01`..`FR-18`)

1. **Nguồn dữ liệu nhị phân (`FR-01`, `FR-02`):**
   - Nhập chuỗi bit ASCII `0`/`1` thủ công (bỏ qua khoảng trắng ASCII; từ chối chuỗi rỗng, ký tự lạ, chữ số Unicode full-width hoặc quá `4096` bit với thông báo lỗi rõ ràng).
   - Bộ sinh chuỗi bit xác định và tái lập theo `seed` (`0 .. 2³² − 1`) với bộ sinh ngẫu nhiên cục bộ `np.random.default_rng`: `random`, `all_zeros`, `all_ones`, `alternating` (`0101...`), và `long_runs` (`L` bit `0` nối tiếp `L` bit `1`, cắt đúng độ dài yêu cầu).
2. **Bảy kỹ thuật mã hóa đường truyền số (`FR-03`..`FR-09`):**
   - **NRZ-L:** `0 → −A`, `1 → +A`.
   - **NRZ-I:** Trạng thái trước `t = 0` khởi tạo `−A`; đảo mức ở đầu chu kỳ bit khi gặp `1`, giữ nguyên mức khi gặp `0`.
   - **Manchester (quy ước phân cực IEEE 802.3):** `0 → (+A, −A)`, `1 → (−A, +A)` (luôn chuyển mức giữa mỗi chu kỳ bit, `samples_per_symbol = SPB / 2`).
   - **Differential Manchester:** Mức nửa sau trước `t = 0` khởi tạo `−A`; đảo mức ở đầu bit khi gặp `0`, giữ mức ở đầu bit khi gặp `1`, và luôn đảo mức ở giữa bit (`samples_per_symbol = SPB / 2`).
   - **2B1Q (mã Gray, MSB trước):** `00 → −3A`, `01 → −A`, `11 → +A`, `10 → +3A` (`samples_per_symbol = 2 × SPB`; tự động đệm `0` bên phải nếu lẻ bit).
   - **8B6T (100BASE-T4 — IEEE Std 802.3 Clause 23 / Annex 23A):** Ánh xạ mỗi octet 8 bit (MSB trước) sang 6 symbol tam phân (`−A, 0, +A`, `samples_per_symbol = 4 × SPB / 3`) dựa trên bảng mã chuẩn 256 mục đã kiểm chứng độc lập 3 nguồn (`src/linecoding/data/codebook_8b6t.csv`, *không đính kèm trên kho GitHub công khai — cần tự bổ sung cục bộ theo [src/linecoding/data/provenance.md](src/linecoding/data/provenance.md)*) cùng thuật toán cân bằng một chiều running disparity `D ∈ {0, 1}` khởi tạo `D = 0` (tự động đệm `0` bên phải tới bội số của 8 bit).
   - **MLT-3:** Chu trình trạng thái `[0, +A, 0, −A]` bắt đầu ở chỉ số `0` (`0 V`); tiến 1 bước (modulo 4) khi gặp `1`, giữ nguyên mức khi gặp `0`.
3. **Miền thời gian & miền tần số (`FR-10`..`FR-13`):**
   - Dạng sóng bậc thang chính xác theo tốc độ bit `Rb` (`10 .. 100000 bit/s`), biên độ danh định `A` (`0.1 .. 5.0 V`), số mẫu trên mỗi bit `SPB ∈ {24, 60, 120}` (`Fs = Rb × SPB`, giới hạn an toàn `600000` mẫu kiểm tra trước khi cấp phát bộ nhớ); chọn đơn vị `ms`/`s`, ranh giới bit `Tb`, ranh giới symbol/chip `Ts` và đánh dấu vùng bit đệm `0` bằng gạch chéo (`hatch`).
   - **Phổ biên độ một phía (One-sided FFT Amplitude Spectrum, đơn vị `V`):** Không nhân cửa sổ, không chèn `0` ngầm, chia đúng hệ số một phía (`c[0] = 1`, `c[-1] = 1` khi `N` chẵn, `c[k] = 2` cho các tần số dương ghép cặp).
   - **Mật độ phổ công suất (One-sided Periodogram PSD, đơn vị `V²/Hz`):** Hỗ trợ cửa sổ chữ nhật (`boxcar`) và `hann`, **không** tự động khử trung bình để bảo toàn công suất DC, thỏa mãn định lý Parseval rời rạc `∑ PSD[k] · Δf = P_windowed`.
   - **Phát hiện thành phần một chiều (`dc_metrics`):** Điện áp trung bình có dấu (`V`), công suất DC (`V²`), tổng công suất trung bình (`V²`), tỷ phần DC và cờ phát hiện so sánh chặt `dc_fraction > threshold`.
4. **Mô phỏng suy giảm kênh truyền (`FR-14`, `FR-15`):**
   - **Trôi đường nền (Baseline Wandering):** Bộ lọc thông cao ghép xoay chiều RC rời rạc bậc nhất nhân quả `b[n] = α·b[n−1] + β·x[n]`, `y[n] = x[n] − b[n]` (`b[−1] = 0 V`, `α = exp(−1/(Fs·τ))`, `τ = (τ/Tb)·Tb`).
   - **Lệch xung nhịp thu vòng hở (Open-loop Clock De-sync):** Lấy mẫu tại `t_j = (j + 0.5)·Tr + φ·Ts` với `Tr = Ts / (1 + ppm·10⁻⁶)` trên tín hiệu lý tưởng hoặc tín hiệu sau ghép RC; đánh dấu mẫu ngoài miền `[0, N/Fs)` không cắt ép, lượng tử hóa về mức hợp lệ gần nhất (hòa điểm chọn mức điện áp thấp hơn), thống kê số lần trượt ô thời gian (`temporal slips`) và tỷ lệ sai khác mức quyết định (`mismatch rate`).
5. **Giao diện tương tác Streamlit, so sánh đa mã & xuất dữ liệu (`FR-16`..`FR-18`):**
   - Biểu mẫu `Áp dụng / Mô phỏng` tường minh; khi tham số không hợp lệ, ứng dụng xóa ngay kết quả cũ và báo lỗi tiếng Việt rõ ràng để không bao giờ hiển thị nhầm kết quả cũ.
   - So sánh công bằng nhiều mã trên cùng chuỗi đệm chung tới bội số của 8 bit, cùng `Rb`, `A`, `Fs` và thời lượng quan sát; xuất tệp mẫu **CSV** kèm siêu dữ liệu/đơn vị và ảnh đồ thị **PNG** trực tiếp từ bộ nhớ (`BytesIO`).

## Yêu cầu hệ thống & Cài đặt

- **Phiên bản phát hành:** `v1.0.0` ([CHANGELOG.md](CHANGELOG.md), [RELEASE_NOTES.md](RELEASE_NOTES.md)).
- **Python:** Yêu cầu **Python `3.12`** (đã kiểm chứng trên `Python 3.12.10`).
- **Mạng & Antigravity:** **Không cần Antigravity** để chạy ứng dụng. Lần cài đặt phụ thuộc đầu tiên có thể cần Internet để tải gói từ PyPI; sau khi cài đặt hoàn tất, ứng dụng chạy cục bộ hoàn toàn không cần Internet.

### Cách 1 (Khuyến nghị trên Windows) — Dùng bộ kịch bản `.bat`

Mở thư mục gốc dự án (hoặc chạy từ bất kỳ thư mục làm việc nào bằng đường dẫn đầy đủ; hỗ trợ đường dẫn có khoảng trắng và ký tự tiếng Việt):

```cmd
:: 1. Cài đặt môi trường ảo cục bộ .venv, gói khóa từ requirements-lock.txt và kiểm chứng import + bảng mã 8B6T
setup.bat

:: 2. Khởi chạy bảng điều khiển Streamlit cục bộ tại http://127.0.0.1:8501
run.bat

:: 3. Chạy toàn bộ cổng kiểm thử chất lượng (pytest, ruff check, ruff format --check, pip check)
test.bat
```

### Cách 2 — Cài đặt & khởi chạy thủ công (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

### Cách 3 — Linux / macOS (POSIX)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install --no-deps -e .
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

> Danh sách 50 phiên bản phụ thuộc đã khóa và kiểm chứng thực tế được lưu tại [requirements-lock.txt](requirements-lock.txt).

## Kiểm thử chất lượng & Tái lập thực nghiệm

Từ thư mục gốc dự án (Windows dùng `test.bat` hoặc chạy từng lệnh):

```powershell
# Chạy toàn bộ bộ kiểm thử khoa học và giao diện (207 ca pytest + AppTest)
.\.venv\Scripts\python.exe -m pytest -q

# Kiểm tra chất lượng mã nguồn, định dạng và phụ thuộc
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pip check

# Tái lập toàn bộ 9 bộ dữ liệu CSV và 12 đồ thị PNG thực nghiệm (EXP-01..EXP-09)
.\.venv\Scripts\python.exe scripts/generate_experiments.py
```

## Tài liệu học thuật & Hướng dẫn

- [Báo cáo khoa học đầy đủ (6 chương)](docs/ACADEMIC_REPORT.md)
- [Cơ sở lý thuyết chi tiết](docs/THEORY.md)
- [Phân tích & Thiết kế hệ thống (7 sơ đồ Mermaid)](docs/SYSTEM_DESIGN.md)
- [Chi tiết triển khai mã nguồn](docs/IMPLEMENTATION.md)
- [Báo cáo 10 thực nghiệm tái lập (`EXP-01`..`EXP-10`)](docs/EXPERIMENTS.md)
- [Hướng dẫn sử dụng chi tiết](docs/USER_GUIDE.md)
- [Kịch bản trình diễn 10–15 phút](docs/DEMO_SCRIPT.md)
- [Bộ 38 câu hỏi & trả lời bảo vệ đồ án](docs/DEFENSE_QA.md)
- [Ma trận truy vết `FR-01`..`FR-18`](docs/TRACEABILITY.md) | [Hồ sơ khắc phục kiểm toán P8.1](docs/AUDIT_REMEDIATION.md) | [Danh sách kiểm tra phát hành `v1.0.0`](docs/RELEASE_CHECKLIST.md)

## Khắc phục sự cố nhanh

- **Không tìm thấy Python 3.12 khi chạy `setup.bat`:** Cài đặt Python 3.12 từ python.org (bật tùy chọn *Python Launcher `py`* hoặc *Add to PATH*) rồi chạy lại `setup.bat`.
- **Cổng `8501` đang bị tiến trình khác chiếm:** `run.bat` không tự đóng tiến trình lạ; hãy dừng tiến trình đang dùng cổng `8501` hoặc chạy thủ công trên cổng khác (ví dụ `--server.port 8502`).
- **Môi trường `.venv` cũ bị hỏng:** `setup.bat` không tự ý xóa `.venv` cũ; hãy kiểm tra hoặc xóa thư mục `.venv` thủ công rồi chạy lại `setup.bat`. Xem bảng lỗi chi tiết hơn tại [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

## Kịch bản trình diễn chuẩn (Demonstration Procedure)

1. **Cấu hình mặc định & đệm nhóm (`FR-01..10`):**
   - Giữ chuỗi mặc định `10110010`, `Rb = 1000 bit/s`, `A = 1.0 V`, `SPB = 60` (`Fs = 60000 Hz`, `N = 480` mẫu, thời lượng `8 ms`). Lần lượt chuyển qua cả 7 mã để quan sát tốc độ symbol/chip (`1000 baud` cho NRZ-L/NRZ-I/MLT-3; `2000 baud` cho Manchester/Differential Manchester; `500 baud` cho 2B1Q; `750 baud` cho 8B6T).
   - Nhập chuỗi 9 bit `101100101`: quan sát hộp thông báo đệm bit và vùng gạch chéo đỏ (`+1 bit 0` cho `2B1Q` thành `10 ms`; `+7 bit 0` cho `8B6T` thành `16 ms`).
2. **Thành phần DC & trôi đường nền trên chuỗi toàn bit 1 (`FR-11..14`):**
   - Chọn `Sinh chuỗi bit tự động` → `All Ones`, độ dài `64` bit, `τ / Tb = 8.0`.
   - Với `NRZ-L`: trung bình DC `+1.0000 V`, tỷ phần DC **`100.00%`**, đường nền `b(t)` ở Tab 3 dâng lên sát `+1 V` (`> 0.99 V`) làm tín hiệu thu `y(t)` suy giảm mũ về `0 V` (hiện tượng droop).
   - Chuyển sang `Manchester`: trung bình DC **`0.0000 V`**, tỷ phần DC **`0.00%`**, không có vạch DC ở `f = 0`, đường nền cuối bản ghi dao động nhỏ quanh `0 V`.
3. **Mật độ chuyển mức & đặc tính MLT-3 (`FR-02`, `FR-09`):**
   - So sánh `All Zeros`, `Alternating` và `Long Runs`: với `All Zeros`, `MLT-3` giữ cố định ở trạng thái khởi tạo `0 V` (công suất `0 V²`, không báo DC); khi có chuỗi bit `1`, `MLT-3` tuần hoàn qua `0 → +A → 0 → −A`, giảm một nửa tần số cơ bản so với chuỗi đảo mức nhị phân.
4. **Trượt xung nhịp vòng hở vs sai khác mức điện áp (`FR-15`):**
   - Chọn `Generator` → `Alternating`, độ dài `128` bit, mã `NRZ-L`, nguồn xung nhịp `Tín hiệu phát lý tưởng x(t)`, pha `0.0`:
     - Tại `0 ppm`: `128 / 0` mẫu hợp lệ/ngoài miền, `0` mismatch (`0.00%`), `0` slips.
     - Tại `+30000 ppm` (xung nhịp thu nhanh hơn `+3%`): `128` mẫu hợp lệ, **`111` lần trượt ô thời gian (`slips`)** và **`69` điểm sai khác mức quyết định (`53.91%`)**.
     - Đổi sang `All Ones` (`128` bit) giữ nguyên `+30000 ppm`: vẫn xảy ra **`111` lần trượt ô thời gian (`slips`)** nhưng **`0` điểm sai khác mức điện áp (`0.00%`)**, minh họa trực quan vì sao mismatch mức quyết định không đồng nhất với trượt bit hay BER.
5. **Kiểm chứng cân bằng DC của 8B6T (`FR-08`):**
   - Chọn nhập thủ công byte trọng số `+1` lặp lại `01000000 01000000` (`0x40 0x40`): nhóm đầu phát `[+A, 0, +A, 0, 0, −A]` (`D: 0 → 1`), nhóm thứ hai tự động đảo cực thành `[−A, 0, −A, 0, 0, +A]` (`D: 1 → 0`), giữ tổng tích lũy cân bằng `0`. Xem chi tiết nguồn chuẩn tại [src/linecoding/data/provenance.md](src/linecoding/data/provenance.md).
6. **So sánh đa mã & Xuất CSV/PNG (`FR-17`, `FR-18`):**
   - Mở Tab `5. So sánh các mã & Xuất CSV/PNG`, bật hộp kiểm so sánh để xem bảng đối chiếu công suất thực đo (`2B1Q` có công suất cao hơn các mã `±A` ở cùng `A = 1 V`), tỷ phần DC, mật độ chuyển mức và đồ thị chồng phổ PSD; tải thử tệp CSV và ảnh PNG.

## Hiệu năng đo thực tế (Benchmark)

Môi trường đo: `Windows 11 (10.0.22000)`, `Python 3.12.10`, `NumPy 2.5.5`:
- Cấu hình mặc định (`8` bit, `SPB = 60`, `N = 480` mẫu — trọn chu trình mã hóa + FFT + PSD + DC + RC baseline + Clock de-sync): **`~6.6 ms / mã`** (`46.1 ms` cho cả 7 mã).
- Tải tối đa trên giao diện (`4096` bit, `SPB = 120`, `N = 491,520` mẫu, mã `8B6T`, trọn chu trình phân tích): **`~78.3 ms`** (đáp ứng tốt mục tiêu phản hồi `< 2 s`).

## Quy ước, Nguồn tham khảo & Giới hạn phạm vi

- **Quy ước kỹ thuật:** Các giáo trình khác nhau có thể đảo cực `NRZ-L`, `Manchester` (G.E. Thomas vs IEEE 802.3) hoặc chọn bảng mã `2B1Q` khác; dự án này tuân thủ nhất quán quy ước trong [docs/ALGORITHMS.md](docs/ALGORITHMS.md).
- **Nguồn dữ liệu chuẩn 8B6T:** Đối chiếu độc lập 100% (256/256 mục, 0 sai khác) giữa *IEEE Std 802.3-2012 Section Two Annex 23A (Tables 23A-1a/1b)*, *IEEE Std 802.3-2005 Section Two Clause 23.2.1.2.1 & Annex 23A*, và bảng tham chiếu giáo trình độc lập; biên bản kiểm chứng và mã băm SHA-256 lưu tại [src/linecoding/data/provenance.md](src/linecoding/data/provenance.md).
- **Giới hạn phân phối bảng mã 8B6T trên GitHub:** Do chưa có văn bản ủy quyền pháp lý chính thức từ IEEE để phân phối lại bảng tra cứu trích xuất từ tiêu chuẩn có bản quyền *IEEE Std 802.3*, tệp `src/linecoding/data/codebook_8b6t.csv` **được loại trừ khỏi kho GitHub** (nhưng vẫn được bảo toàn nguyên vẹn trên không gian làm việc cục bộ). Khi nhân bản (`git clone`) dự án từ GitHub, các kỹ thuật mã hóa khác (`NRZ-L`, `NRZ-I`, `Manchester`, `Differential Manchester`, `2B1Q`, `MLT-3`) hoạt động đầy đủ; riêng chức năng mã hóa `8B6T`, so sánh đa mã có gồm `8B6T`, và các kiểm thử phụ thuộc bảng mã `8B6T` yêu cầu người dùng tự bổ sung tệp `src/linecoding/data/codebook_8b6t.csv` đúng định dạng và khớp mã băm SHA-256 (`1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`) theo hướng dẫn nguồn gốc tại [src/linecoding/data/provenance.md](src/linecoding/data/provenance.md).
- **Ước lượng phổ hữu hạn:** FFT và Periodogram PSD tính trên bản ghi thời gian hữu hạn (bao gồm các bit đệm `0` nếu có), không phải mật độ phổ công suất kỳ vọng lý thuyết trên tập hợp ngẫu nhiên vô hạn (ensemble PSD).
- **Giới hạn mô phỏng tầng vật lý:**
  - Bộ mã hóa `8B6T` chỉ mô phỏng ánh xạ octet dữ liệu đơn luồng và biến running disparity `D`, **không** mô phỏng phân chia 3 đôi dây xoắn (`TX_D1`, `BI_D3`, `BI_D4`), từ mã đồng bộ khung `sosa`/`sosb`, `eop1..5` hay xung kiểm tra liên kết của một bộ thu phát Ethernet 100BASE-T4 PHY hoàn chỉnh.
  - Mô hình `Baseline Wandering` (ghép RC bậc nhất nhân quả) và `Clock De-sync` (lấy mẫu vòng hở số điểm cố định, không có PLL/CDR hay bộ cân bằng) là mô hình giáo dục tường minh; chỉ số sai khác mức quyết định symbol/chip **không phải** Bit Error Rate (BER) đầu-cuối.
- **Truy vết yêu cầu & Kiểm thử:** Xem ma trận ánh xạ đầy đủ `FR-01`..`FR-18` tại [docs/TRACEABILITY.md](docs/TRACEABILITY.md) và trạng thái cổng chất lượng tại [docs/STATUS.md](docs/STATUS.md).
