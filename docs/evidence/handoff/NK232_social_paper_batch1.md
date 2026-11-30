# Bàn giao NK232

- **ID và thời gian** NK232 — 29/11/2026 12:03:46 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_115422_952072_nk232_social_paper_batch1`.
- **Patch** `docs/evidence/handoff/NK232_social_paper_batch1.patch`.

## Yêu cầu và thay đổi chính

Hoàn thành mã, runner, test số học và tài liệu lô 1 gồm sp01, sp02, sp04, sp07
và sp08 cho ba robot omni. Catalog 30 mục và bộ đo #30 đã có từ NK231. Bước
này thêm chế độ runtime riêng, tái sử dụng cảm biến, map và ghi replay.
Nguồn EPFL xác minh sp02 là luận án năm 2018. Bản chuyển thể dùng tối ưu
ba lệnh trên tập vận tốc rời rạc. sp04 dùng kernel chọn tại dự án và
công bố rõ khác biệt với mô hình đã fit của bài gốc.

## File thêm và sửa

- **Sửa `README.md`** — Lệnh build, source, năm chế độ và cách chấm bản ghi bằng #30. Mô tả giả thiết chuyển thể. Hunk `@@ -58,6 +58,7 @@`, `@@ -905,6 +906,69 @@`.
- **Sửa `README_BAO_CAO_TIEN_DO.md`** — Kết quả kỹ thuật và giới hạn kiểm thử lô 1. Hunk `@@ -8767,3 +8767,20 @@`.
- **Sửa `README_NHAT_KY_DU_AN.md`** — Bàn giao đầu nhật ký và mục NK232. Hunk `@@ -7,6 +7,16 @@`, `@@ -11364,3 +11374,26 @@`.
- **Sửa `docs/references/SOCIAL_PAPER_CATALOG.md`** — Trạng thái năm mã đã cài và nguồn DOI. Giữ danh sách gốc 30 mục ở file riêng. Hunk `@@ -6,14 +6,14 @@`, `@@ -43,7 +43,7 @@`.
- **Sửa `scripts/recording_names.py`** — Tên bản ghi kết thúc mang mã SP như Corridor_SP07. Hunk `@@ -68,6 +68,8 @@`.
- **Sửa `scripts/run_dynamic.sh`** — Kiểm catalog, chuyển tham số social_paper, lưu mã và metadata vào scene.json cùng diagnostics_config.json. Hunk `@@ -16,6 +16,7 @@`, `@@ -25,7 +26,10 @@`, `@@ -60,6 +64,20 @@`, `@@ -90,6 +108,10 @@`, `@@ -127,6 +149,10 @@`, `@@ -145,6 +171,9 @@`, `@@ -176,6 +205,10 @@`.
- **Sửa `scripts/run_simulation.sh`** — Cho phép chọn sp01, sp02, sp04, sp07, sp08. Hunk `@@ -2,11 +2,11 @@`, `@@ -14,5 +14,5 @@`.
- **Sửa `scripts/tests/test_social_benchmark.py`** — Cập nhật kiểm cờ runtime. Các ca số học #30 tiếp tục chạy. Hunk `@@ -95,6 +95,8 @@`.
- **Thêm `scripts/tests/test_social_paper_controllers.py`** — Ca cá nhân, O-space, ORCA đối đầu, hợp tác, chi phí có hướng, SFM và đặt tên bản ghi. Hunk `@@ -0,0 +1,160 @@`.
- **Sửa `social_navigation_planner/setup.py`** — Đăng ký executable social_paper_experiment. Hunk `@@ -25,6 +25,7 @@`.
- **Sửa `social_navigation_planner/social_navigation_planner/paper_experiment_node.py`** — Thêm điểm mở rộng chọn policy, tên node và metadata cho adapter mới. Hành vi mặc định giữ đường cũ. Hunk `@@ -32,14 +32,12 @@`, `@@ -70,7 +68,18 @@`, `@@ -180,7 +189,7 @@`.
- **Sửa `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py`** — Bật đúng năm mục lô 1, ghi DOI và trạng thái bản chuyển thể. Hunk `@@ -17,25 +17,26 @@`, `@@ -60,10 +61,10 @@`, `@@ -105,13 +106,13 @@`, `@@ -120,13 +121,13 @@`, `@@ -475,4 +476,6 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/controllers.py`** — Năm policy riêng, dùng lớp lọc chung cho đầu vào và giới hạn liên quan. Hunk `@@ -0,0 +1,201 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/orca.py`** — Nửa mặt phẳng vận tốc, giao nhiều ràng buộc với đĩa tốc độ và nghiệm gần vận tốc mong muốn. Hunk `@@ -0,0 +1,84 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_benchmark/planning.py`** — A* hữu hạn, kernel đối xứng/bất đối xứng và kiểm quét vùng cá nhân. Hunk `@@ -0,0 +1,138 @@`.
- **Thêm `social_navigation_planner/social_navigation_planner/social_paper_node.py`** — Adapter ba robot với /leader/people/poses, lớp /social_navigation/map, goal, theo dõi route và phát /robotN/cmd_vel. Hunk `@@ -0,0 +1,222 @@`.
- **Sửa `social_navigation_sim/launch/_comparison_backend.py`** — Chọn executable và tham số cho namespace sp, tiếp tục cung cấp launch cũ. Hunk `@@ -9,11 +9,22 @@`, `@@ -22,11 +33,11 @@`, `@@ -34,11 +45,16 @@`.
- **Thêm `social_navigation_sim/launch/social_paper.launch.py`** — Entrypoint ROS launch cho chế độ sp với thế giới xã hội và perception. Hunk `@@ -0,0 +1,9 @@`.

- Tạo `docs/evidence/handoff/NK232_social_paper_batch1.md` và `NK232_social_paper_batch1.patch`, sau đó cập nhật `LATEST.md`. Ba file bàn giao không nằm trong diff mà chúng mô tả.

## Kiểm tra thực tế

| Kiểm tra | Kết quả |
|---|---|
| `python3 scripts/create_backup.py --reason nk232_social_paper_batch1` | Exit 0, tạo snapshot. |
| `python3 scripts/create_backup.py --verify backups/20261129_115422_952072_nk232_social_paper_batch1` | Exit 0, 1225 file đã verify. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests/test_social_paper_controllers.py scripts/tests/test_social_benchmark.py` | Exit 0, 21 ca đạt. Lần đầu có hai ca lỗi gồm khoảng cách fixture sai và SFM đứng trên tuyến người. Đã chỉnh fixture và thêm chọn vận tốc thay thế cho SFM. |
| `bash -n` với hai runner, AST parser cho 12 file Python và 4 đoạn Python trong runner, `git diff --check` | Exit 0. |
| SHA-256 theo manifest và `git apply --check` rồi `git apply` trên bản sao tạm lấy từ snapshot | Exit 0. Patch chỉ chứa 18 file trên và cho kết quả khớp byte. |

Chưa chạy build, ROS 2/Gazebo, chấm bản ghi thật hoặc benchmark. Chưa có
recording mới của lô 1. Không có số liệu tăng hiệu quả từ mô phỏng.

## Hạn chế còn mở

Biên O-space do perception cung cấp, phép tính dự báo dùng chân trời hữu
hạn và vận tốc hiện tại. Bộ lọc có thể giữ xe khi thiếu nghiệm. Cần kiểm
thời gian tính trên các map và độ nhất quán camera trong các bản ghi. Các
policy học, sp09 và các lô sau chưa được cài trong lượt này.
