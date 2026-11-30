# Bàn giao lượt sửa NK228

- **ID & Thời gian:** NK228 — 2026-11-29T11:34:50+07:00, Asia/Ho_Chi_Minh.
- **Đường dẫn backup đầu tác vụ:** `backups/20261129_113311_307473_nk228_persistent_handoff_rule`.
- **Đường dẫn patch riêng lượt này:** `docs/evidence/handoff/NK228_persistent_handoff.patch`.

## Yêu cầu gốc & Nguyên nhân kỹ thuật

Người dùng yêu cầu tự áp dụng prompt bàn giao mỗi lần sửa. Cần lưu thành
quy tắc trong repository để AI tiếp nhận đọc được, cùng mốc snapshot đầu
lượt để tách các thay đổi chưa commit đã có trước đó. Đây là sửa quy trình.

## File đã thêm / sửa / xóa trong lượt này

Hai file sửa trong patch được đối chiếu trực tiếp với source.tar.gz của
backup trên. Các file đã sửa từ lượt NK227 hoặc trước đó có SHA khớp
snapshot và không tham gia patch lượt này.

- **Sửa `AGENTS.md`** — dòng mới 118–154, dòng cũ 118–117. Bổ sung quy tắc bàn giao mặc định, so với backup, nội dung báo cáo, xử lý artifact tự tham chiếu và đường dẫn cuối câu trả lời.
- **Sửa `README_NHAT_KY_DU_AN.md`** — dòng mới 3–3, dòng cũ 3–3, dòng mới 10–20, dòng cũ 10–9, dòng mới 11270–11286, dòng cũ 11259–11258. Cập nhật ngày, bàn giao hiện hành và thêm lịch sử NK228, backup, phạm vi cùng trạng thái kiểm tra.

- **Thêm `docs/evidence/handoff/NK228_persistent_handoff.patch`** — unified diff hai file trên.
- **Thêm `docs/evidence/handoff/NK228_persistent_handoff.md`** — báo cáo lượt này.
- **Thêm `docs/evidence/handoff/LATEST.md`** — cùng nội dung báo cáo mới nhất.
- Không có file bị xóa. Topic, param và định dạng dữ liệu runtime không đổi.

Ba artifact bàn giao được liệt kê riêng, nằm ngoài patch để tránh tự tham
chiếu. Các hunk của patch chỉ gồm thay đổi phát sinh từ sau snapshot.

## Kiểm tra đã chạy thực tế vs chưa chạy

| Lệnh / kiểm tra | Kết quả |
|---|---|
| `python3 scripts/create_backup.py --reason nk228_persistent_handoff_rule` | Exit 0, tạo snapshot có manifest |
| `python3 scripts/create_backup.py --verify backups/20261129_113311_307473_nk228_persistent_handoff_rule` | Exit 0, verified1209file, archive SHA-256 và manifest khớp |
| Python đọc manifest, SHA-256 từng file hiện tại và difflib với archive | Exit 0, chỉ AGENTS.md và README_NHAT_KY_DU_AN.md thay đổi trước khi sinh artifact |
| `git apply --check <patch>` trong thư mục tạm chứa hai file gốc từ archive | Exit 0 |
| `git apply <patch>` trong cùng thư mục tạm, sau đó so byte hai file với workspace | Exit 0, khớp cả hai file |
| `git diff --check -- AGENTS.md README_NHAT_KY_DU_AN.md` | Exit 0 |

Các kết quả trên là kiểm tra tài liệu và tính đúng của patch. Lượt này
chưa chạy build, pytest hoặc Gazebo. Không có recording mới. Nội dung kỹ
thuật README_BAO_CAO_TIEN_DO.md tiếp tục các kết quả hiện có vì lượt này
chỉ cập nhật quy trình. Không commit/push trong lượt này.

## Lỗi/hạn chế còn mở & Bước tiếp theo cần làm

Quy tắc áp dụng cho tác vụ sửa trong repository khi AI đọc AGENTS.md.
Báo cáo và patch phải được tạo lại theo snapshot riêng của từng tác vụ.
Các artifact bàn giao hiện tại cần được giữ cùng dự án để AI sau đọc.
Telemetry độc lập, run_diagnostic_once.py và các giới hạn chẩn đoán RGB-D
NK227 tiếp tục là việc còn mở. Tác vụ này chỉ lưu yêu cầu bàn giao.
