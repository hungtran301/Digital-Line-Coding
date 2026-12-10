# Digital Line Coding & Signal Visualizer — AI Agent Kit

Bộ đặc tả triển khai (chưa phải mã nguồn ứng dụng). Ngôn ngữ giao diện mặc định: tiếng Việt, giữ thuật ngữ kỹ thuật tiếng Anh; mã nguồn, định danh và docstring: tiếng Anh. Stack: Python 3.12, NumPy, Matplotlib, Streamlit, Pandas (CSV/bảng), pytest, Ruff. Không thêm SciPy vào runtime chỉ để tính FFT/PSD.

## Sử dụng
1. Giải nén vào thư mục dự án mới hoặc sao chép các file vào repo hiện hữu (không ghi đè file đang có nếu chưa kiểm tra).
2. Mở thư mục đó bằng Antigravity, Codex, Claude Code hoặc agent có quyền đọc/sửa file và chạy terminal.
3. Dán toàn bộ `prompts/MASTER_PROMPT.md` vào agent. Nếu công cụ không tự nạp `AGENTS.md`, prompt đã yêu cầu đọc rõ ràng.
4. Dùng từng prompt P0–P7 trong `prompts/PHASE_PROMPTS.md`. Mặc định chạy từng phase, kiểm tra báo cáo, rồi chuyển phase. Nếu muốn tự chạy, dùng prompt AUTOPILOT trong cùng file.
5. Khi đổi phiên chat/model, dùng prompt RESUME, chỉ đọc tài liệu liên quan và `docs/STATUS.md`.
6. Sau khi P7 PASS, chạy lệnh trong README do agent tạo để trình diễn. Không coi tài liệu kế hoạch này là chứng nhận đã triển khai.

## File và vai trò
| File | Vai trò |
|---|---|
| AGENTS.md | Quy tắc làm việc ngắn, áp dụng toàn repo |
| docs/SPEC.md | Phạm vi, FR và tiêu chí nghiệm thu |
| docs/ALGORITHMS.md | Quy ước toán học, API dữ liệu, công thức |
| docs/ARCHITECTURE.md | Cấu trúc, UI, giới hạn, quy trình build |
| docs/TEST_PLAN.md | Test vectors, kiểm thử khoa học và UI |
| docs/ROADMAP.md | Thứ tự phase và cổng chất lượng |
| docs/STATUS.md | Bộ nhớ tiến độ nhỏ gọn qua các phiên |
| docs/REFERENCES.md | Nguồn kỹ thuật và cổng kiểm tra 8B6T |
| prompts/MASTER_PROMPT.md | Prompt chính để khởi động |
| prompts/PHASE_PROMPTS.md | Prompt từng phase, tự chạy, tiếp tục và review |

Quyết định thiết kế được đề xuất, không phải yêu cầu nguyên văn: Streamlit, Python 3.12, UI tiếng Việt, convention mã hóa, giới hạn tài nguyên, cách mô phỏng RC và clock open-loop, CSV/PNG và so sánh (ưu tiên sau MVP). Đề bài không chỉ định chuẩn 8B6T cụ thể; chọn 100BASE-T4 data codebook, không mô phỏng toàn bộ Ethernet PHY. Không cung cấp bảng 256 dòng đã xác minh trong kit; P2 phải lấy nguồn và kiểm tra trước khi nghiệm thu. Nếu giảng viên yêu cầu quy ước khác, cập nhật SPEC/ALGORITHMS và test đồng thời.
