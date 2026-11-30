# Bàn giao NK248

- **ID và thời gian** NK248 — 30/11/2026 10:43:59 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_103225_185107_nk248_global_planner_benchmark`.
- **Patch** `docs/evidence/handoff/NK248_global_planner_benchmark.patch`.
- **SHA-256 patch** `82d846a67cf821b3c6c0d07e6a5a475f3c5359665e70ec1ceaeb747f57a26efa`.

## Yêu cầu và cơ sở kỹ thuật

Đưa mười bộ tìm đường vào phép thử trên hai map tĩnh. D1 là D* Lite,
D2–D11 đi theo thứ tự danh sách đã trao đổi. Hai map được chọn là
`static` và `conversations`. D0 chờ số liệu từ hai map. Trước lượt
này, runner Né 0–12 đổi bộ tránh cục bộ và giữ D* Lite toàn cục.

Tham số `global_route_mode` chỉ chọn tuyến toàn cục chính của leader.
Điểm đầu, đích, map đầu vào, kiểm khoảng hở, bộ điều phối, MPC và Né 0
được chia sẻ giữa các mã. Lượt chuẩn đặt goal ở giây mô phỏng 1.
Ngân sách tìm được đặt ở 750 ms và được kiểm trong vòng lặp; phần kiểm
đường cuối và ghi số liệu có chi phí riêng. D1 benchmark gom cập nhật
lưới vào lần tìm để phép đo tính cả chi phí cập nhật. Các đường nối và
khôi phục đội hình dùng logic chung. Source nghiên cứu và phạm vi từng
bản chuyển thể có trong README mục 3A.5.

## Tệp thay đổi

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `social_navigation_planner/social_navigation_planner/global_route_methods.py` | 1–18, thêm | Đăng ký D1–D11, phạm vi triển khai và ngân sách/seed. |
| `social_navigation_planner/social_navigation_planner/global_route_grid.py` | 1–278, thêm | Hình học lưới và quét đoạn, Basic Theta*, JPS cấm cắt góc, MHA* dùng heuristic neo, SIPP với khoảng an toàn mặc định. |
| `social_navigation_planner/social_navigation_planner/global_route_incremental.py` | 1–250, thêm | AD* với OPEN/CLOSED/INCONS, biến thể theo Phi* sửa cây góc tự do, và đồ thị mẫu giữ lại theo ý tưởng RRTˣ. |
| `social_navigation_planner/social_navigation_planner/global_route_geometry.py` | 1–199, thêm | Biến thể theo Anya với khoảng hàng và ứng viên góc, trường nội suy theo Field D*, hành lang lồi theo GCS với tối ưu điểm qua biên. |
| `social_navigation_planner/social_navigation_planner/global_routes.py` | 1–61, thêm | Đăng ký D2–D11, giữ trạng thái per-goal, chuẩn hóa timeout/kết quả và kiểm đoạn lưới. |
| `social_navigation_planner/social_navigation_planner/dstar_mpc_controller.py` | 224–257, 306–310, 431, 683, 1341–1347, 1381–1387, 1512–1587, 1947 | Chọn mode, reset theo hình học map, giới hạn thời gian D1 benchmark, kiểm route chung và publish báo cáo tìm đường cho tuyến chính/detour. |
| `social_navigation_sim/launch/dstar_mpc.launch.py` | 15, 112, 195 | Khai báo mode và truyền cho coordinator. |
| `social_navigation_sim/launch/social_navigation.launch.py` | 14, 40, 114 | Truyền mode từ launch xã hội vào launch điều khiển. |
| `scripts/run_simulation.sh` | 5–30 | Nhận `d1..d11 [static\|conversations] [goal\|goal1\|goal2]`. Báo D0 chờ đối chứng. |
| `scripts/run_dynamic.sh` | 35–56, 210–220, 273–275, 342–343 | Cấu hình chung, kiểm SciPy cho D10/D11, tạo bản ghi, lưu mã mode/phạm vi/budget/seed và hash nguồn vào thông tin chẩn đoán. |
| `scripts/recording_names.py` | 6, 85–97 | Tên bản ghi có mã và thuật toán, ví dụ `Static_D1-DStarLite_Goal_...`. |
| `social_navigation_sim/scripts/replay_sensor_recorder.py` | 102, 255–268 | Ghi `/global_route/plan_report` vào `navigation.jsonl` dạng `kind=global_plan`. |
| `scripts/replay_viewer.html` | 56, 378–388 | Hiện mode, trạng thái, thời gian và chiều dài tuyến ở lần tìm gần nhất. |
| `social_navigation_planner/test/test_global_routes.py` | 1–46, thêm | Ca vượt khe, các bước đổi khe đóng/mở và kiểm đoạn chéo/điểm biên lẻ. |
| `README.md` | 66, 1128–1238 | Đủ 22 lệnh, build độc lập cho hai map, nguồn gốc từng bộ và cách đọc bản ghi. |
| `README_NHAT_KY_DU_AN.md` | 3, 11–20, 11833–11849 | Bàn giao hiện hành và lịch sử NK248. |
| `README_BAO_CAO_TIEN_DO.md` | 8965–8984 | Mục tiêu đối chứng, thay đổi và giới hạn kiểm chứng. |

Payload `plan` có `mode`, `status`, `scope`, `expanded`,
`first_solution_ms`, `search_ms`, `total_ms`, `raw_length_m`,
`verified_length_m`, `planning_clearance_m`, `start` và `target`.
Đây là kết quả lần tìm trước các quyết định đội hình. `kind=route` có
tuyến được xuất sau điều phối. Khoảng hở là khoảng từ tâm xe tới ô cấm
của planning map, giới hạn giá trị ghi ở 0,60 m.

Báo cáo này, `LATEST.md` và patch nằm riêng ngoài diff để tránh tự
tham chiếu. Diff chứa 17 tệp văn bản; tệp thêm là mã Python thường.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk248_global_planner_benchmark`
  và `python3 scripts/create_backup.py --verify <snapshot>` đều exit 0,
  hash và manifest khớp 1290 tệp trước chỉnh sửa.
- `python3 /tmp/nk248_check.py` exit 0. Đọc cú pháp 11 tệp Python,
  hai shell wrapper, năm khối Python trong shell và 22 lệnh README.
  Kiểm cấu trúc đăng ký mode, launch và topic lưu bản ghi.
- Kiểm cú pháp JavaScript bằng `new vm.Script(...)` qua Node REPL,
  kết quả `JavaScript syntax OK`.
- `git diff --check` theo các tệp đang được theo dõi exit 0.
  `python3 /tmp/nk248_patch.py` exit 0, xác minh hash của bản gốc theo
  manifest, áp diff thử vào bản trích từ archive bằng
  `git apply --check --whitespace=error`, rồi đối chiếu byte cả 17 tệp.
- Chưa chạy build, pytest hoặc Gazebo; chưa có bản ghi đối chứng.

## Việc còn mở

D4, D5, D6, D10 và D11 là các biến thể phù hợp lưới 2D và giao diện bộ
bám của dự án. D9 dùng khoảng an toàn từ snapshot tĩnh ở hai map, chưa
gửi lịch chờ động sang MPC. D10 có thể thiếu kết nối trong khe do số
mẫu hữu hạn. D11 thử tối đa bốn hành lang. Kiểm lần lượt D1–D11 tại
cùng goal trong mỗi map rồi đối chiếu tỷ lệ tới goal và tiếp xúc trước
khi xếp hạng chiều dài, khoảng hở và độ trễ. Chọn hướng tổng hợp D0 sau
khi có kết quả hai map.
