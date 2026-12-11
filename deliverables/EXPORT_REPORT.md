# BÁO CÁO XUẤT TÀI LIỆU HỌC THUẬT (`EXPORT_REPORT.md`)

Tài liệu này ghi nhận đầy đủ nguồn dữ liệu, công cụ, kết quả sinh tệp, kiểm chứng cấu trúc OOXML, kiểm tra trực quan và hướng dẫn sử dụng/tái lập cho bộ sản phẩm bàn giao Word (`.docx`) và PowerPoint (`.pptx`) của đồ án **Digital Line Coding & Signal Visualizer (`v1.0.0`)**.

---

## 1. Tài liệu và dữ liệu nguồn đã sử dụng

Toàn bộ nội dung, công thức toán học, số liệu định lượng và hình ảnh đều được trích xuất và tổng hợp trực tiếp từ các tệp nguồn đã xác minh trong kho dự án (không sửa đổi mã nguồn sản phẩm, thuật toán khoa học, bộ kiểm thử hay `requirements-lock.txt`):

- **Tài liệu kỹ thuật & học thuật:** `docs/ACADEMIC_REPORT.md` (cấu trúc báo cáo chính), `docs/THEORY.md`, `docs/SYSTEM_DESIGN.md`, `docs/IMPLEMENTATION.md`, `docs/EXPERIMENTS.md`, `docs/USER_GUIDE.md`, `docs/DEMO_SCRIPT.md`, `docs/DEFENSE_QA.md`, `docs/REFERENCES.md`, `docs/SPEC.md`, `docs/FINAL_AUDIT.md`, `docs/AUDIT_REMEDIATION.md`, `docs/TRACEABILITY.md`, `docs/STATUS.md`.
- **Dữ liệu số liệu thực nghiệm (9 bảng CSV + 1 JSON):** `docs/assets/experiments/exp01_waveforms_summary.csv` đến `exp09_performance.csv` và `exp09_environment.json`.
- **Đồ thị khoa học (12 tệp PNG) & ảnh chụp thực tế (2 tệp PNG):**
  - `docs/assets/waveforms/exp01_waveforms_16bit.png`
  - `docs/assets/spectra/exp02_fft_16bit.png`, `exp03_psd_random_4096_boxcar.png`, `exp03_psd_hann_vs_boxcar.png`
  - `docs/assets/experiments/exp04_dc_analysis.png`, `exp05_transitions.png`, `exp06_baseline_tau_sweep.png`, `exp06_baseline_scheme_comparison.png`, `exp07_clock_desync_waveforms.png`, `exp07_clock_ppm_sweep.png`, `exp08_8b6t_disparity.png`, `exp09_performance.png`
  - `docs/assets/screenshots/dashboard_tab1_waveform.png`, `dashboard_tab2_spectrum.png`
- **Tài liệu Markdown tổng hợp trung gian đã lưu:**
  - `deliverables/source/REPORT_FINAL.md`
  - `deliverables/source/PRESENTATION.md`

---

## 2. Công cụ và phiên bản sử dụng (Môi trường cô lập `.venv-docs`)

| Công cụ / Thư viện | Phiên bản thực tế | Vai trò |
|---|---|---|
| Python (`.venv-docs`) | `3.12.10` | Chạy tập lệnh xuất tài liệu cô lập khỏi `.venv` ứng dụng |
| Pandoc | `3.14` | Chuyển đổi Markdown + LaTeX sang Word DOCX với phương trình OMML |
| `python-docx` | `1.2.0` | Tạo `reference.docx`, trang bìa, trường Mục lục/Danh mục, định dạng bảng & ảnh |
| `python-pptx` | `1.0.2` | Sinh bài thuyết trình PowerPoint 16:9 chỉnh sửa được + biểu đồ + ghi chú |
| `Pillow` | `13.0.0` | Xác thực kích thước ảnh và bảo toàn tỷ lệ khung hình khi chèn ảnh |
| Node.js / `@mermaid-js/mermaid-cli` | `v22.18.0` / `12.2.0` | Kết xuất cục bộ 7 sơ đồ Mermaid từ `SYSTEM_DESIGN.md` sang PNG/SVG |
| Microsoft Office (Word & PowerPoint COM) | `16.0` | Mở kiểm chứng, cập nhật trường TOC/LOF/LOT, đo số trang & xuất PDF kiểm tra slide |
| `PyMuPDF` (`pymupdf`) | `2.2` | Kết xuất trang PDF sang PNG để kiểm tra trực quan toàn bộ 23 slide |

---

## 3. Danh sách tệp bàn giao và thông số đo thực tế

| Tệp bàn giao | Dung lượng | Số trang / Số slide | Số bảng | Số ảnh nhúng | Phương trình OMML | Rò rỉ LaTeX / Mermaid |
|---|---:|---:|---:|---:|---:|---:|
| `deliverables/BAO_CAO_DO_AN.docx` | `4,225.8 KB` | **54 trang** *(đã xác minh qua Word 16.0)* | `14` *(1 khung bìa + 13 bảng nội dung)* | `21` *(7 Mermaid + 2 dashboard + 12 đồ thị)* | `337` | `0 / 0` |
| `deliverables/THUYET_TRINH_DO_AN.pptx` | `2,813.1 KB` | **23 slide** *(18 chính + 5 backup, 16:9)* | `4` *(chỉnh sửa được)* | `13` *(+ 1 biểu đồ thanh PowerPoint gốc)* | — | `0 / 0` |
| `deliverables/CAU_HOI_PHAN_BIEN.docx` | `36.3 KB` | **9 trang** *(đã xác minh qua Word 16.0)* | `0` | `0` | `91` | `0 / 0` |
| `deliverables/KICH_BAN_THUYET_TRINH.docx` | `33.7 KB` | **10 trang** *(đã xác minh qua Word 16.0)* | `1` *(bảng phân bổ thời gian)* | `0` | `0` | `0 / 0` |

Tập lệnh tái lập: `scripts/export_deliverables.py`.  
Mẫu định dạng & cấu hình: `deliverables/templates/reference.docx`, `reference_support.docx`, `reference_script.docx`, `mermaid-config.json`.

---

## 4. Kết quả chuyển đổi phương trình, sơ đồ Mermaid và ghi chú thuyết trình

- **Phương trình toán học (OMML):** Toàn bộ công thức nội tuyến và công thức hiển thị trong `BAO_CAO_DO_AN.docx` (`337` nút `<m:oMath>`) và `CAU_HOI_PHAN_BIEN.docx` (`91` nút `<m:oMath>`) đã được Pandoc 3.14 chuyển sang định dạng phương trình Word gốc (OMML) có thể chỉnh sửa trực tiếp. Kiểm tra tự động xác nhận `0` chuỗi LaTeX thô (`$$`, `\frac{`, `\sum_`, `\begin{cases}`) bị lọt ra văn bản.
- **Kết xuất 7 sơ đồ Mermaid (`deliverables/assets/diagrams/`):** Cả 7 sơ đồ trong `docs/SYSTEM_DESIGN.md` đã được kết xuất cục bộ bằng `@mermaid-js/mermaid-cli 12.2.0` (tỷ lệ `-s 3`, nền trắng, hỗ trợ đầy đủ dấu tiếng Việt) sang cả định dạng `.png` độ phân giải cao và `.svg`:
  - `diag01_architecture.png` (`2352×1647`), `diag02_main_workflow.png` (`2352×417`), `diag03_line_coding_flow.png` (`2304×3405`), `diag04_fft_psd_flow.png` (`2352×864`), `diag05_baseline_flow.png` (`2352×513`), `diag06_clock_flow.png` (`1185×3354`), `diag07_lazy_csv_lifecycle.png` (`1968×1185`).
- **Ghi chú thuyết trình (Speaker Notes):** Toàn bộ `23/23` slide trong `THUYET_TRINH_DO_AN.pptx` đều có ghi chú tiếng Việt. `18/18` slide chính có lời thuyết minh, tham số demo, câu chuyển tiếp và thời lượng từng slide đồng bộ 1-1 với `KICH_BAN_THUYET_TRINH.docx` và `docs/DEMO_SCRIPT.md`, tổng thời lượng dự kiến **`14.0 phút`** (trong khung `13–15 phút`).

---

## 5. Phân biệt kiểm chứng cấu trúc và kiểm tra trực quan

### 5.1. Kiểm chứng cấu trúc OOXML (Áp dụng cho cả 4 tệp)
- Toàn vẹn gói ZIP (`zipfile.testzip() == None`): **PASS** cho cả 4 tệp `.docx`/`.pptx`.
- Đầy đủ 6 chương chính + Tóm tắt/Abstract/Từ khóa/Mục lục/Danh mục hình ảnh/Danh mục bảng biểu/Chữ viết tắt/Tài liệu tham khảo/Phụ lục A–C trong `BAO_CAO_DO_AN.docx`: **PASS**.
- Đầy đủ `38/38` câu hỏi phản biện phân nhóm theo 7 chủ đề trong `CAU_HOI_PHAN_BIEN.docx`: **PASS**.
- Kích thước khung hình `13.333 × 7.5 in` (16:9), `18` slide chính + `5` backup, `23/23` speaker notes trong `THUYET_TRINH_DO_AN.pptx`: **PASS**.
- Mở tệp, phân trang lại (`Repaginate`) và đọc thống kê thực tế qua Microsoft Word 16.0 COM (`54`, `9`, `10` trang, `3` trường TOC/LOF/LOT trong báo cáo chính): **PASS**.

### 5.2. Kiểm tra trực quan (Visual Verification)
- **PowerPoint (`THUYET_TRINH_DO_AN.pptx`) — ĐÃ KIỂM TRA TRỰC QUAN 23/23 SLIDE:**
  - Xuất toàn bộ 23 slide qua Microsoft PowerPoint 16.0 COM sang PDF, kết xuất thành ảnh PNG bằng PyMuPDF (`1600×900 px/slide`) và kiểm tra mắt từng slide.
  - **5 lỗi hiển thị phát hiện và đã khắc phục triệt để:**
    1. *Slide 03:* Tiêu đề thẻ KPI `"7 Mã đường truyền"` xuống 2 dòng đè lên mô tả → rút gọn thành `"7 Mã hóa"`.
    2. *Slide 04:* Công thức trên thanh ngang navy bị ngắt xuống dòng 2 → giảm cỡ chữ từ `19 pt` xuống `16.5 pt` nằm trọn 1 dòng.
    3. *Slide 11:* Tiêu đề dài ngắt `"05)"` xuống dòng 2 đè phụ đề → rút gọn tiêu đề và tự động co cỡ chữ tiêu đề cho dòng dài.
    4. *Slide 19 (Backup 1):* Ảnh nhỏ ở đáy quá hẹp khó đọc → thay bằng hộp ghi chú chuẩn hóa Parseval Hann vs Boxcar (2B1Q) rõ ràng.
    5. *Slide 21 (Backup 3) & Slide 23 (Backup 5):* Tiêu đề dài ngắt 1 từ xuống dòng 2 → rút gọn tiêu đề và bật co chữ tự động (`23.5 pt`).
  - Đã xuất lại PDF và kiểm tra trực quan lần 2 xác nhận cả 6 slide chỉnh sửa đều sạch lỗi tràn chữ, chồng lấn hay cắt xén.
- **Word (`.docx`) — GIỚI HẠN KIỂM TRA TRỰC QUAN TỰ ĐỘNG:**
  - Microsoft Word 16.0 COM mở thành công, cập nhật trường TOC/LOF/LOT và xác minh chính xác số trang (`54`, `9`, `10` trang), nhưng thao tác xuất PDF chạy nền (`ExportAsFixedFormat` / `SaveAs2` định dạng PDF) bị treo trên máy chủ hiện tại và máy không cài LibreOffice. Do đó, **không tuyên bố đã kiểm tra trực quan từng trang Word bằng ảnh chụp PDF**; khuyến nghị mở trực tiếp `BAO_CAO_DO_AN.docx` trong Microsoft Word để rà soát nhanh trang bìa, ngắt trang bảng và cập nhật lại trường trước khi in/nộp.

---

## 6. Hướng dẫn hoàn thiện trước khi nộp

### 6.1. Điền thông tin cá nhân / đơn vị (Placeholders)
Mở `deliverables/BAO_CAO_DO_AN.docx` (Trang bìa) và `deliverables/THUYET_TRINH_DO_AN.pptx` (Slide 01) rồi thay thế trực tiếp các trường giữ chỗ có sẵn:
- `[TÊN TRƯỜNG ĐẠI HỌC]`
- `[TÊN KHOA / BỘ MÔN]`
- `[HỌ VÀ TÊN SINH VIÊN]`
- `[MÃ SỐ SINH VIÊN]`
- `[LỚP]`
- `[HỌ VÀ TÊN GIẢNG VIÊN HƯỚNG DẪN]`
- `[ĐỊA ĐIỂM — NĂM HỌC / THÁNG NĂM NỘP]` / `[NĂM HỌC / NGÀY BẢO VỆ]`

### 6.2. Cập nhật trường tự động trong Microsoft Word
Các trường `MỤC LỤC`, `DANH MỤC HÌNH ẢNH`, `DANH MỤC BẢNG BIỂU` và số trang `PAGE / NUMPAGES` đều là trường Word động. Sau khi điền trang bìa hoặc chỉnh sửa nội dung:
1. Nhấn `Ctrl + A` để chọn toàn bộ tài liệu.
2. Nhấn phím **`F9`** (hoặc nhấp chuột phải vào từng mục lục → **Update Field** → **Update entire table**).
3. Lưu tệp (`Ctrl + S`) hoặc xuất sang PDF từ giao diện Microsoft Word (*File → Save As → PDF*).

### 6.3. Tái lập bộ tài liệu bàn giao
Chạy từ thư mục gốc dự án bằng môi trường cô lập `.venv-docs` (không cần chạy Streamlit):

```powershell
# Kiểm tra và chỉ sinh các tệp chưa tồn tại (bảo vệ tệp đã chỉnh tay)
.\.venv-docs\Scripts\python.exe scripts/export_deliverables.py

# Ghi đè và tái sinh toàn bộ 4 tệp DOCX/PPTX từ nguồn Markdown
.\.venv-docs\Scripts\python.exe scripts/export_deliverables.py --force

# Tái kết xuất cả 7 sơ đồ Mermaid và toàn bộ tài liệu
.\.venv-docs\Scripts\python.exe scripts/export_deliverables.py --force --render-diagrams
```
