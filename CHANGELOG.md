# Changelog

Mọi thay đổi quan trọng của dự án **Digital Line Coding & Signal Visualizer** (`line-coding-visualizer`) được ghi nhận tại tệp này.

## [1.0.0] - 2026-12-10

Phiên bản phát hành chính thức đầu tiên phục vụ học tập, giảng dạy và nộp hồ sơ học thuật.

### Tính năng chính đã triển khai (`FR-01`..`FR-18`)
- **Nguồn dữ liệu nhị phân (`FR-01`, `FR-02`):** Trình phân tích chuỗi bit ASCII `0`/`1` chặt chẽ (tối đa `4096` bit, bỏ qua khoảng trắng ASCII, từ chối chuỗi rỗng/ký tự lạ/full-width) và bộ sinh chuỗi xác định cục bộ theo `seed` (`random`, `all_zeros`, `all_ones`, `alternating`, `long_runs`).
- **Bảy kỹ thuật mã hóa đường truyền số (`FR-03`..`FR-09`):** `NRZ-L`, `NRZ-I`, `Manchester` (quy ước IEEE 802.3), `Differential Manchester`, `2B1Q` (mã Gray MSB trước, đệm phải bội 2), `8B6T` (bảng mã chuẩn 256 mục IEEE Std 802.3 Clause 23 / Annex 23A kiểm chứng độc lập 3 nguồn kèm running disparity `D ∈ {0, 1}`, đệm phải bội 8), và `MLT-3`.
- **Dạng sóng miền thời gian & phân tích phổ (`FR-10`..`FR-13`):** Dạng sóng bậc thang với `Rb ∈ [10, 100000] bit/s`, `A ∈ [0.1, 5.0] V`, `SPB ∈ {24, 60, 120}`, giới hạn an toàn `600,000` mẫu; phổ biên độ FFT một phía (`V`); mật độ phổ công suất Periodogram PSD một phía bảo toàn DC (`V²/Hz`, cửa sổ `boxcar` và `hann` tuần hoàn, thỏa định lý Parseval rời rạc); bảng chỉ số DC có dấu và ngưỡng phát hiện chặt `dc_fraction > threshold`.
- **Mô phỏng suy giảm kênh truyền (`FR-14`, `FR-15`):**
  - Trôi đường nền (*Baseline Wandering*) qua bộ lọc thông cao RC bậc nhất nhân quả rời rạc (`τ/Tb ∈ [0.25, 128.0]`).
  - Lệch xung nhịp thu vòng hở (*Open-loop Clock Desynchronization*) theo `ppm ∈ [-50000, +50000]` và `phase ∈ [-0.49, +0.49] Ts` dùng số học hữu tỷ chính xác (`fractions.Fraction`), tách biệt số lần trượt ô thời gian (`slips`) và tỷ lệ sai khác mức quyết định (`mismatch_rate`, không phải BER).
- **Giao diện tương tác, so sánh đa mã & xuất dữ liệu (`FR-16`..`FR-18`):** Bảng điều khiển Streamlit tiếng Việt 5 tab với biểu mẫu `Áp dụng / Mô phỏng` tường minh, xóa sạch trạng thái cũ khi đầu vào lỗi; so sánh công bằng nhiều mã trên chuỗi đệm chung bội 8 bit; xuất CSV theo yêu cầu (*Lazy CSV Export*) và ảnh PNG `150 DPI` từ bộ nhớ (`BytesIO`).

### Kiểm toán độc lập & Khắc phục (Phase P8 & P8.1)
- Hoàn tất kiểm toán độc lập khoa học và phần mềm (`docs/FINAL_AUDIT.md`) và khắc phục triệt để `8/8` vấn đề (`AUD-01`..`AUD-08`, xem `docs/AUDIT_REMEDIATION.md`):
  - `AUD-01`: Triển khai Lazy CSV Export tránh tuần tự hóa `~32 MiB` CSV trên mọi rerun Streamlit.
  - `AUD-02`: Thay thế phép làm tròn dấu phẩy động bằng số học hữu tỷ chính xác `Fraction` trong `simulate_clock`.
  - `AUD-03`: Từ chối nghiêm ngặt mảng số phức trong `simulate_clock` và `periodogram`.
  - `AUD-04`..`AUD-08`: Sửa tràn `uint8` trên `alternating > 256` bit, bảo vệ `xlim` PSD 1 bin, xác thực `pad_to_bits` trước ngân sách mẫu, loại bỏ UTF-8 BOM khỏi `requirements-lock.txt`, và tối ưu bố cục giao diện 5 tab / Tab 3–4.

### Tài liệu học thuật & Thực nghiệm tái lập (Phase P10)
- Xây dựng tập lệnh tái lập `scripts/generate_experiments.py` và hoàn thiện 10 nhóm thực nghiệm (`EXP-01`..`EXP-10`), 12 hình PNG khoa học, 9 bảng tóm tắt CSV, 2 ảnh chụp màn hình dashboard thực tế và 8 tài liệu học thuật đầy đủ (`THEORY.md`, `SYSTEM_DESIGN.md` với 7 sơ đồ Mermaid, `IMPLEMENTATION.md`, `EXPERIMENTS.md`, `USER_GUIDE.md`, `DEMO_SCRIPT.md`, `DEFENSE_QA.md` gồm 38 câu hỏi bảo vệ, và `ACADEMIC_REPORT.md`).

### Đóng gói & Phát hành (Phase P11)
- Chuẩn hóa phiên bản `1.0.0` đồng nhất trên `pyproject.toml`, `linecoding.__version__` và tài liệu.
- Bổ sung bộ kịch bản khởi chạy Windows an toàn: `setup.bat`, `run.bat`, `test.bat`.
- Đóng gói bản phân phối mã nguồn di động `release/Digital-Line-Coding-v1.0.0.zip` kèm mã băm `release/SHA256SUMS.txt` và biên bản `docs/RELEASE_CHECKLIST.md`.

### Các giai đoạn được người dùng bỏ qua
- `P8.2`: **SKIPPED BY USER** (không thực hiện và không tuyên bố đạt).
- `P9`: **SKIPPED BY USER** (không thực hiện và không tuyên bố đạt).
