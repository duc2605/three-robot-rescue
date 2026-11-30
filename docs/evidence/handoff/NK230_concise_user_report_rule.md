# Bàn giao lượt sửa NK230

- **ID & Thời gian:** NK230 — 2026-11-29T11:40:30+07:00, Asia/Ho_Chi_Minh.
- **Đường dẫn backup đầu tác vụ:** `backups/20261129_113900_220190_nk229_concise_user_report_rule`.
- **Đường dẫn patch riêng lượt này:** `docs/evidence/handoff/NK230_concise_user_report_rule.patch`.

## Yêu cầu gốc & Nguyên nhân kỹ thuật

Người dùng yêu cầu Codex khi làm xong phải báo cáo ngắn gọn cho người dùng
hiểu đã làm gì và chưa làm gì. Quy tắc `AGENTS.md` trước đó (`NK228`) mới
quy định nội dung bàn giao `LATEST.md` và `.patch` cho AI tiếp nhận cùng
khối đường dẫn cuối câu trả lời, chưa bắt buộc câu trả lời trực tiếp cho
người dùng phải có mục tóm tắt ngắn gọn **Đã làm gì** và **Chưa làm gì**
bằng ngôn ngữ dễ hiểu. Đây là cập nhật quy trình.

## File đã thêm / sửa / xóa trong lượt này

Hai file sửa trong patch được đối chiếu trực tiếp với `source.tar.gz` và
`manifest.json` của backup đầu tác vụ trên. Các file đã sửa từ `NK229`
hoặc trước đó khớp SHA-256 snapshot nên không tham gia patch lượt này.

- **Sửa `AGENTS.md`** — hunk `@@ -146,7 +146,12 @@` (dòng mới 149–154). Thay thế mục 5 cũ thành mục 5 mới bắt buộc mở đầu hoặc chốt câu trả lời trực tiếp cho người dùng bằng hai mục ngắn gọn, dễ hiểu **Đã làm gì** và **Chưa làm gì**, và đẩy khối đường dẫn `LATEST.md` + `.patch` thành mục 6.
- **Sửa `README_NHAT_KY_DU_AN.md`** — hunk `@@ -7,6 +7,14 @@` (dòng mới 10–17) và `@@ -11302,3 +11310,20 @@` (dòng mới 11313–11329). Cập nhật phần `0. Bàn giao hiện hành` và thêm mục `NK230`.

Artifact bàn giao riêng của lượt này (liệt kê tách riêng, không đưa vào patch để tránh tự tham chiếu):
- **Thêm `docs/evidence/handoff/NK230_concise_user_report_rule.patch`** — unified diff 2 file trên (`3468` bytes).
- **Thêm `docs/evidence/handoff/NK230_concise_user_report_rule.md`** — báo cáo lượt này.
- **Cập nhật `docs/evidence/handoff/LATEST.md`** — ghi đè cùng nội dung báo cáo mới nhất (`NK230`).
- Không có file bị xóa; không đổi code nguồn, topic, param hay định dạng dữ liệu runtime. Các bản bàn giao cũ (`NK227`, `NK228`) được giữ nguyên.

## Kiểm tra đã chạy thực tế vs chưa chạy

| Lệnh / kiểm tra | Kết quả |
|---|---|
| `python3 scripts/create_backup.py --reason nk229_concise_user_report_rule` | Exit 0, tạo snapshot có `manifest.json` |
| `python3 scripts/create_backup.py --verify backups/20261129_113900_220190_nk229_concise_user_report_rule` | Exit 0, `Verified 1214 files` |
| Python đối chiếu SHA-256 với `manifest.json` và xuất unified diff từ `source.tar.gz` | Exit 0, chỉ `AGENTS.md` và `README_NHAT_KY_DU_AN.md` đổi (`3468` bytes patch) |
| `git apply --check` và `git apply` trong thư mục tạm chứa bản gốc từ `source.tar.gz`, rồi so byte với workspace | Exit 0, khớp byte cả 2 file |
| `git diff --check -- AGENTS.md README_NHAT_KY_DU_AN.md` | Exit 0 |

Chưa chạy build, `pytest`, hay Gazebo vì lượt này chỉ cập nhật quy trình/tài liệu. Không có recording mới. `README_BAO_CAO_TIEN_DO.md` giữ nguyên nội dung kỹ thuật. Không commit/push lên GitHub.

## Lỗi/hạn chế còn mở & Bước tiếp theo cần làm

- Quy tắc mới trong `AGENTS.md` áp dụng cho các phiên làm việc mới đọc `AGENTS.md`; nếu bạn đang nhắn tiếp trong một phiên Codex cũ đã mở sẵn, có thể nhắc ngắn một câu hoặc dán quy tắc nếu muốn phiên đó áp dụng ngay.
- Các việc kỹ thuật còn mở của `NK227` (telemetry logger độc lập, `run_diagnostic_once.py`, đo sai số ground truth) và phạm vi `30 bài báo` (chờ danh sách 30 bài + lựa chọn hướng A/B/C từ người dùng) vẫn giữ nguyên.
