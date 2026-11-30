# Bàn giao NK231

- **ID và thời gian** NK231 — 29/11/2026 11:53:32 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu tác vụ** `backups/20261129_114430_997278_nk231_social_paper_catalog_metrics`.
- **Patch riêng** `docs/evidence/handoff/NK231_social_paper_catalog_metrics.patch`.

## Yêu cầu và phạm vi

Người dùng yêu cầu bước 1 cho 30 nghiên cứu vùng xã hội và đa robot. Lượt này lưu danh sách, kiểm nguồn, cấp mã nghiên cứu, tạo bộ đo offline và lập kế hoạch cài đặt. Hệ thống hiện có chưa có bộ đo chuẩn hóa các lượt chạy theo vùng cá nhân, vùng trò chuyện và kết quả goal.

## File đã thêm và sửa

- **Sửa `README.md`** — Thêm hướng dẫn đọc bản ghi offline, chỉ số, ngưỡng và lệnh pytest tại mục 6. Hunk `@@ -1111,6 +1111,51 @@`.
- **Sửa `README_BAO_CAO_TIEN_DO.md`** — Bổ sung báo cáo kỹ thuật và giới hạn của bộ đo offline. Hunk `@@ -8751,3 +8751,19 @@`.
- **Sửa `README_NHAT_KY_DU_AN.md`** — Cập nhật bàn giao hiện hành và thêm lịch sử NK231. Hunk `@@ -7,6 +7,20 @@`, `@@ -11327,3 +11341,26 @@`.
- **Thêm `docs/references/30_social_multi_robot_papers.md`** — Danh sách 30 mục nguyên văn từ yêu cầu. Hunk `@@ -0,0 +1,40 @@`.
- **Thêm `docs/references/SOCIAL_PAPER_CATALOG.md`** — Bảng nguồn, trạng thái nghiên cứu và kế hoạch triển khai theo lô. Hunk `@@ -0,0 +1,51 @@`.
- **Thêm `scripts/analyze_social_recording.py`** — Đọc các luồng bản ghi và in báo cáo JSON schema_version=1. Nguồn vùng camera hoặc đặt sẵn. Hunk `@@ -0,0 +1,182 @@`.
- **Thêm `scripts/tests/test_social_benchmark.py`** — Sáu ca pytest số học, fixture bản ghi và biên catalog. Hunk `@@ -0,0 +1,100 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/__init__.py`** — Khai báo gói phân tích offline riêng. Hunk `@@ -0,0 +1 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py`** — Mã sp01–sp30, metadata nguồn, trạng thái checkpoint và chặn chọn runtime khi chưa có controller. Hunk `@@ -0,0 +1,478 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/metrics.py`** — Tính độ phủ, xâm phạm, khoảng cách, quỹ đạo, thời gian và goal theo mẫu. Hunk `@@ -0,0 +1,171 @@`.

- Tạo `docs/evidence/handoff/NK231_social_paper_catalog_metrics.md`, `docs/evidence/handoff/NK231_social_paper_catalog_metrics.patch` và cập nhật `docs/evidence/handoff/LATEST.md`. Ba file bàn giao nằm ngoài patch tự tham chiếu.

## Kiểm tra thực tế

| Lệnh hoặc kiểm tra | Kết quả |
|---|---|
| `python3 scripts/create_backup.py --reason nk231_social_paper_catalog_metrics` | Exit 0, tạo snapshot có manifest. |
| `python3 scripts/create_backup.py --verify backups/20261129_114430_997278_nk231_social_paper_catalog_metrics` | Exit 0, 1216 file đã verify. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests/test_social_benchmark.py` | Exit 0, 6 ca đạt. |
| So byte danh sách với nội dung người dùng gửi và so SHA-256 với manifest | Khớp cả danh sách và tất cả file có sẵn ngoài phạm vi. |
| `git apply --check` và `git apply` trên bản gốc lấy từ snapshot trong thư mục tạm | Cả hai exit 0, 10 file đầu ra khớp workspace theo byte. |
| `git diff --check -- README.md README_NHAT_KY_DU_AN.md README_BAO_CAO_TIEN_DO.md` | Exit 0. |

Các ca số học dùng fixture tổng hợp. Chưa có recording mới, build, Gazebo, chấm bản ghi thật, inference hoặc benchmark. Các trường JSON mới thuộc báo cáo offline. Mã chạy Paper1–8 nằm ngoài bộ file sửa.

## Hạn chế và bước tiếp theo

- `sp29` cần đúng nguồn của nghiên cứu robot mặt đất. `sp13` có nguồn xác nhận tên HAMRON, còn bài hội nghị và checkpoint cần kiểm tra tiếp.
- `sp04` dựa trên skew-normal theo nguồn tác giả. Cần dữ liệu hoặc tham số công bố khi port. Các checkpoint policy học hiện chưa được xác minh.
- Phần đo O-space dùng biên vùng trò chuyện trong bản ghi hoặc vùng tham chiếu đặt sẵn. Thời gian xâm phạm dựa trên mẫu. Tỷ lệ goal dùng lần vào dung sai của leader. Xem README mục 6 để tái lập ngưỡng.
- Lô đầu dự kiến bắt đầu với ORCA, tiếp đến hình học proxemics và SFM. Kế hoạch mã theo lô và điều kiện chấm ở `docs/references/SOCIAL_PAPER_CATALOG.md`.
