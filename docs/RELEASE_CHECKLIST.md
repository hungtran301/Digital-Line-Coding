# Danh sách kiểm tra phát hành — Release Checklist (`v1.0.0`)

- **Dự án:** Digital Line Coding & Signal Visualizer (`line-coding-visualizer`)
- **Phiên bản phát hành:** `v1.0.0`
- **Ngày hoàn tất kiểm chứng:** `2026-12-10`
- **Giai đoạn:** Phase P11 — Final Release and Academic Submission Package

---

## 1. Bảng bằng chứng xác minh phát hành

| Hạng mục | Trạng thái | Bằng chứng thực tế đã xác minh |
|---|---|---|
| **1. Tính nhất quán phiên bản** | **PASS** | `1.0.0` đồng nhất tại `pyproject.toml`, `src/linecoding/__init__.py` (`__version__ = "1.0.0"`), `tests/test_models.py`, `README.md`, `docs/USER_GUIDE.md`, `CHANGELOG.md`, `RELEASE_NOTES.md`. |
| **2. Đóng băng lõi khoa học** | **PASS** | Không chỉnh sửa thuật toán mã hóa, FFT/PSD, DC, RC baseline, số học hữu tỷ xung nhịp, `ui.py`, `app.py`, bảng mã 8B6T hay các assertion hồi quy khoa học. |
| **3. Bộ kiểm thử hồi quy (Workspace)** | **PASS** | `test.bat` (chạy từ `$env:TEMP`): `207 passed in 68.24s` (`0 failed`, `0 xfailed`, `0 warnings`), `ruff check .` (`All checks passed!`), `ruff format --check .` (`48 files already formatted`), `pip check` (`No broken requirements found.`), exit `0`. |
| **4. Toàn vẹn bảng mã 8B6T** | **PASS** | `src/linecoding/data/codebook_8b6t.csv` SHA-256 nguyên vẹn: `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`, shape `(256, 6)`, xác minh cả trong workspace lẫn qua `importlib.resources` ở bản giải nén độc lập. |
| **5. Kịch bản Windows (`.bat`)** | **PASS** | `setup.bat`, `run.bat`, `test.bat` chuẩn CRLF UTF-8 không BOM, tự định vị từ `%~dp0`, hoạt động khi gọi từ thư mục làm việc khác (`$env:TEMP`), hỗ trợ đường dẫn có khoảng trắng và ký tự tiếng Việt, không dùng quyền admin, không tự xóa `.venv` cũ, không cài gói toàn cục. |
| **6. Cài đặt sạch từ tệp ZIP** | **PASS** | Giải nén sang `<TEMP>\Kiểm thử phát hành v1.0.0\Digital-Line-Coding-v1.0.0` (đường dẫn cục bộ có khoảng trắng & tiếng Việt), không dùng lại `.venv` gốc: `setup.bat` exit `0` (tạo `.venv` Python `3.12.10`, cài 50 gói từ `requirements-lock.txt`, cài gói cục bộ `--no-deps`, `pip check` OK, import `linecoding 1.0.0` & 8B6T `(256, 6)` OK); `test.bat` exit `0` (`207 passed in 79.29s`, `All checks passed!`, `44 files already formatted`, `No broken requirements found.`). |
| **7. Kiểm thử trình duyệt trên bản giải nén** | **PASS** | Khởi chạy bản giải nén bằng `run.bat` tại `http://127.0.0.1:8501` (xác thực qua `BROWSER_HOST_FACTS`, `blocked_origins: none`), đạt **10/10** kịch bản với `0` traceback/exception: (1) NRZ-L mặc định `10110010`; (2) Tab 2 FFT/PSD & bảng DC; (3) Tab 3 RC baseline; (4) Tab 4 Clock desync; (5) Manchester `0.00%` DC; (6) 8B6T 9 bit `101100101` đệm `+7 bit 0`; (7) Tab 5 so sánh đa mã; (8) Tab 5 chuẩn bị & tải `linecoding_8b6t_samples.csv` (`60,160 B`); (9) Tab 5 xuất PNG `150 DPI`; (10) nhập lỗi `10102A` báo lỗi rõ ràng và xóa sạch kết quả cũ. |
| **8. Đầy đủ & nhất quán tài liệu học thuật** | **PASS** | Rà soát nhất quán khoa học cho `ACADEMIC_REPORT.md` và `EXPERIMENTS.md` (làm rõ 8B6T *bounded running disparity* vs DC `0.00%` thực đo, công suất trọng số cửa sổ Hann Parseval, định nghĩa/điều kiện `BW90%`, giữ nguyên placeholder thông tin cá nhân). Đủ 8 tài liệu học thuật, 12 hình PNG, 9 bảng CSV, 2 ảnh chụp giao diện, 7 sơ đồ Mermaid, 38 câu hỏi bảo vệ, `0` liên kết tương đối gãy. |
| **9. Nội dung gói phát hành & loại trừ bí mật** | **PASS** | Đóng gói `release/Digital-Line-Coding-v1.0.0.zip` theo danh sách cho phép tường minh (*allowlist*) với thư mục gốc duy nhất `Digital-Line-Coding-v1.0.0/`; kiểm tra toàn vẹn `zipfile.testzip()` = `None`; loại trừ hoàn toàn `.venv/`, `.git/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/`, `build/`, `release/`, tệp tạm và mọi tệp bí mật/khóa (`.env`, `secrets.toml`, `*.pem`, `*.key`). |
| **10. Mã băm SHA-256 cuối cùng** | **PASS** | Tính toán trên tệp `release/Digital-Line-Coding-v1.0.0.zip` cuối cùng và lưu bên ngoài tệp nén tại `release/SHA256SUMS.txt` để tránh phụ thuộc mã băm vòng tròn. |
| **11. Giấy phép & phân phối lại** | **FLAGGED** | Chưa có tệp `LICENSE` do chủ sở hữu dự án chọn; không tự ý áp đặt giấy phép mới. Không đóng gói tài liệu PDF bản quyền. Phân biệt rõ: **kiểm chứng khoa học bảng mã 8B6T ≠ ủy quyền pháp lý phân phối công khai**. |
| **12. Các giai đoạn được người dùng bỏ qua** | **DISCLOSED** | `P8.2` và `P9` được đánh dấu rõ ràng là `SKIPPED BY USER` trong `STATUS.md`, `CHANGELOG.md`, `RELEASE_NOTES.md` và báo cáo cuối; không tuyên bố đạt. |

---

## 2. Kết luận sẵn sàng phát hành

- **Sẵn sàng kỹ thuật & nộp hồ sơ học thuật nội bộ (`v1.0.0`):** **PASS** (đáp ứng 100% cổng chất lượng, cài đặt sạch từ tệp ZIP trong đường dẫn tiếng Việt có khoảng trắng, kiểm thử trình duyệt thực tế 10/10 kịch bản và đầy đủ tài liệu/thực nghiệm tái lập).
- **Ủy quyền phân phối công khai rộng rãi:** **CẦN CHỦ SỞ HỮU XEM XÉT PHÁP LÝ** (chọn giấy phép mã nguồn `LICENSE` chính thức và tự đánh giá quyền phân phối lại bảng tra cứu 8B6T đối chiếu từ tiêu chuẩn IEEE 802.3 trước khi công bố công khai).
