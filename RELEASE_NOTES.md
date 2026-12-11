# Release Notes — Digital Line Coding & Signal Visualizer v1.0.0

- **Tên gói:** `line-coding-visualizer`
- **Phiên bản phát hành:** `v1.0.0`
- **Ngày phát hành:** `2026-12-10`
- **Hình thức phân phối:** Bản phân phối mã nguồn di động (*portable source distribution*), **không** phải tệp thực thi độc lập (`.exe`).
- **Yêu cầu môi trường:** Python `3.12` (đã kiểm chứng trên `Python 3.12.10`), Windows 10/11 (có sẵn `setup.bat`, `run.bat`, `test.bat`) hoặc Linux/macOS. **Không cần Antigravity** để cài đặt hay chạy ứng dụng.

---

## 1. Tóm tắt phạm vi phát hành `v1.0.0`

1. **Bảy kỹ thuật mã hóa đường truyền số (`FR-03`..`FR-09`):**
   - `NRZ-L`, `NRZ-I`, `Manchester` (quy ước IEEE 802.3), `Differential Manchester`, `2B1Q` (mã Gray MSB trước), `8B6T` (bảng mã 256 mục đối chiếu độc lập 3 nguồn từ IEEE Std 802.3 Clause 23 / Annex 23A với biến *running disparity* `D ∈ {0, 1}`), và `MLT-3`.
   - Mã băm SHA-256 của bảng mã đóng gói `src/linecoding/data/codebook_8b6t.csv`:
     `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`.
2. **Phân tích miền thời gian, FFT, PSD và thành phần DC (`FR-10`..`FR-13`):**
   - Dạng sóng bậc thang chính xác theo `Rb`, `A`, `SPB ∈ {24, 60, 120}` với giới hạn an toàn `600,000` mẫu.
   - Phổ biên độ FFT một phía (`V`, không cửa sổ) và Periodogram PSD một phía bảo toàn DC (`V²/Hz`, cửa sổ `boxcar`/`hann` tuần hoàn) thỏa định lý Parseval rời rạc có trọng số cửa sổ.
   - Phát hiện thành phần DC với điện áp trung bình có dấu, công suất DC, tổng công suất, tỷ phần DC và ngưỡng so sánh chặt.
3. **Mô phỏng suy giảm kênh truyền (`FR-14`, `FR-15`):**
   - Trôi đường nền (*Baseline Wandering*) qua bộ lọc thông cao RC bậc nhất nhân quả rời rạc.
   - Lệch xung nhịp thu vòng hở (*Open-loop Clock Desynchronization*) sử dụng số học hữu tỷ chính xác (`fractions.Fraction`), đánh dấu mẫu ngoài miền không cắt ép, phân biệt rõ số lần trượt ô thời gian (`slips`) với tỷ lệ sai khác mức quyết định (`mismatch_rate`).
4. **Bảng điều khiển tương tác, so sánh đa mã và xuất dữ liệu (`FR-16`..`FR-18`):**
   - Giao diện tiếng Việt Streamlit 5 tab, biểu mẫu `Áp dụng / Mô phỏng` tường minh, xóa sạch kết quả cũ khi nhập lỗi.
   - So sánh công bằng nhiều mã trên chuỗi đệm chung bội 8 bit; xuất CSV theo yêu cầu (*Lazy CSV Export*) và ảnh PNG `150 DPI` từ bộ nhớ (`BytesIO`).
5. **Kiểm thử khoa học, kiểm toán & tài liệu học thuật:**
   - Bộ kiểm thử tự động gồm `207` ca kiểm thử (`pytest`, bao gồm đối chiếu `scipy.signal.periodogram`, số học hữu tỷ `Fraction`, bảng mã 8B6T và `12` ca `Streamlit AppTest`), kèm `ruff check`, `ruff format --check` và `pip check`.
   - Khắc phục hoàn toàn `8/8` phát hiện kiểm toán độc lập (`AUD-01`..`AUD-08`, xem `docs/AUDIT_REMEDIATION.md`).
   - Bộ 8 tài liệu học thuật và hướng dẫn hoàn chỉnh (`docs/ACADEMIC_REPORT.md`, `docs/THEORY.md`, `docs/SYSTEM_DESIGN.md`, `docs/IMPLEMENTATION.md`, `docs/EXPERIMENTS.md`, `docs/USER_GUIDE.md`, `docs/DEMO_SCRIPT.md`, `docs/DEFENSE_QA.md`) cùng 10 nhóm thực nghiệm tái lập (`EXP-01`..`EXP-10`), 12 hình PNG khoa học, 9 bảng CSV và 2 ảnh chụp giao diện thực tế.
6. **Kịch bản Windows cho người dùng cuối:**
   - `setup.bat`: tự động tìm Python 3.12, khởi tạo/kiểm tra `.venv` cục bộ, cài phụ thuộc từ `requirements-lock.txt`, cài gói cục bộ không làm lệch phiên bản khóa, chạy `pip check`, kiểm tra import và truy cập bảng mã 8B6T đóng gói.
   - `run.bat`: khởi chạy ứng dụng tại `http://127.0.0.1:8501` (chỉ lắng nghe cục bộ).
   - `test.bat`: chạy đủ `pytest -q`, `ruff check .`, `ruff format --check .`, và `pip check`.

---

## 2. Các giai đoạn được người dùng bỏ qua

Theo quyết định của chủ sở hữu dự án trong quá trình triển khai:
- **Phase P8.2:** `SKIPPED BY USER` (không thực hiện; không tuyên bố đã hoàn thành hoặc đạt).
- **Phase P9:** `SKIPPED BY USER` (không thực hiện; không tuyên bố đã hoàn thành hoặc đạt).

---

## 3. Giới hạn khoa học và phạm vi đã công bố

- **Ước lượng phổ hữu hạn:** FFT và Periodogram PSD được tính trên một bản ghi thời gian hữu hạn (bao gồm cả bit đệm `0` nếu có), **không** đồng nhất với mật độ phổ công suất kỳ vọng lý thuyết (*ensemble PSD*) trên quá trình ngẫu nhiên vô hạn.
- **8B6T running disparity:** Thuật toán chặn *running disparity* tại biên khối trong $D \in \{0, 1\}$, không đảm bảo DC bằng `0.00%` tuyệt đối trên mọi chuỗi hữu hạn kết thúc ở $D = 1$. Ngoài ra, hệ thống chỉ mô phỏng ánh xạ octet dữ liệu 8B6T đơn luồng, không mô phỏng phân kênh 3 đôi dây xoắn (`TX_D1`, `BI_D3`, `BI_D4`) hay từ mã điều khiển khung (`sosa`/`sosb`, `eop1..5`) của chuẩn 100BASE-T4 PHY đầy đủ.
- **Mô hình trôi đường nền & lệch xung nhịp:** Ghép RC bậc nhất nhân quả là mô hình giáo dục lý tưởng; lệch xung nhịp là phép thử lấy mẫu vòng hở không có vòng khóa pha (PLL/CDR) hay bộ cân bằng kênh, nên `mismatch_rate` **không phải** Bit Error Rate (BER) đầu-cuối.
- **Kết nối mạng khi cài đặt:** Lần cài đặt phụ thuộc đầu tiên bằng `setup.bat` có thể cần Internet để tải các gói Python từ PyPI (trừ khi dùng bộ nhớ đệm wheel nội bộ). Sau khi cài đặt xong, ứng dụng vận hành hoàn toàn ngoại tuyến (*offline*).

---

## 4. Giấy phép phần mềm và lưu ý pháp lý về phân phối lại

- **Giấy phép mã nguồn:** Kho lưu trữ hiện **chưa có tệp `LICENSE`** được chủ sở hữu dự án phê duyệt. Bản phát hành `v1.0.0` giữ nguyên trạng thái này và không tự ý áp đặt giấy phép mã nguồn mới.
- **Nguồn gốc bảng mã 8B6T và phân phối công khai:**
  - Tệp `src/linecoding/data/codebook_8b6t.csv` chỉ lưu bảng tra cứu số thực nghiệm 256 mục (`00`..`FF`) đã được kiểm chứng khoa học độc lập qua 3 nguồn (xem `src/linecoding/data/provenance.md`), và **không** đóng gói bất kỳ trang PDF bản quyền nào của tiêu chuẩn IEEE hay giáo trình.
  - **Phân biệt quan trọng:** Kiểm chứng độ chính xác khoa học của bảng mã 8B6T và tính sẵn sàng kỹ thuật của bản phát hành **không đồng nghĩa** với việc đã có ủy quyền pháp lý để phát hành công khai rộng rãi ra bên ngoài. Nếu chủ sở hữu có kế hoạch công bố mã nguồn công khai (ví dụ trên GitHub công cộng), cần tự chọn giấy phép phần mềm phù hợp và tự rà soát quyền phân phối lại bảng mã tra cứu đối chiếu từ tiêu chuẩn IEEE 802.3 theo quy định hiện hành.
- **Hồ sơ học thuật:** Các trường thông tin cá nhân/đơn vị đào tạo trong `docs/ACADEMIC_REPORT.md` vẫn giữ nguyên các vị trí điền tay tường minh (`[TÊN TRƯỜNG ĐẠI HỌC / KHOA]`, `[HỌ VÀ TÊN SINH VIÊN]`, `[MÃ SỐ SINH VIÊN]`, `[HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]`) để sinh viên tự điền trước khi nộp.
