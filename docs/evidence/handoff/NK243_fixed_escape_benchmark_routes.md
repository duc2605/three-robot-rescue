# Bàn giao NK243

- **ID và thời gian** NK243 — 29/11/2026 18:46:58 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_165520_741195_nk243_fixed_escape_benchmark_routes`.
- **Backup khi chốt phạm vi bốn map** `backups/20261129_170721_023444_nk243_before_switch_to_four_test_maps`.
- **Patch** `docs/evidence/handoff/NK243_fixed_escape_benchmark_routes.patch`.
- **SHA-256 patch** `2bfeab520fe8f8d833c01e1b4183d04fdca14a2f134ba57688048ca61304c3ba`.

## Yêu cầu và lý do

Cố định tuyến đến goal khi so các bộ né để sai khác của đường do D*
Lite lập qua từng lượt ít ảnh hưởng phép thử. Dùng tuyến ngắn nhất
qua map vật cản và vùng xã hội đặt sẵn làm mốc chung. Theo phạm vi
cuối, chạy tìm đường và bám đội hình trên map tĩnh và conversations,
chạy đối chứng né trên dynamic và walkers. Vị trí goal conversations
(-4,0; 7,5) làm tuyến vòng qua các nhóm. Goal walkers (0,0; 7,5) lấy
từ gợi ý README. Ba goal cũ trên dynamic/static giữ nguyên. Ảnh mẫu
trình bày bốn map cùng các đoạn nối của follower ở chế độ tuyến cố định.

## File thêm hoặc sửa

| File | Dòng sau sửa hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 947–1027 | Cách chạy hai phép thử, tọa độ mới và ảnh mẫu. |
| `README_NHAT_KY_DU_AN.md` | 11–29, 11710–11727 | Bàn giao hiện hành và lịch sử NK243. |
| `README_BAO_CAO_TIEN_DO.md` | 8894–8910 | Hạn chế bản cũ, đường chuẩn mới và giới hạn minh chứng. |
| `scripts/generate_escape_reference_routes.py` | 1–125 | Tính A* trên lưới 8 hướng từ snapshot map. Chặn vật cản và các vùng cố định, kiểm toàn cạnh với bán kính 0,18 m. Nối đầu và đích với tâm ô lân cận, bỏ điểm thẳng hàng. |
| `social_navigation_planner/social_navigation_planner/escape_reference_routes.py` | 1–137 | Lưu tám tuyến chuẩn trong hệ map để dùng chung cho ROS và replay. |
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | 2–3, 24–41 | Catalog đích theo map, pose xuất phát dùng chung và metadata tuyến chuẩn. |
| `social_navigation_planner/social_navigation_planner/escape_benchmark_goal.py` | 10–23 | Nhận `benchmark_world`, dùng đúng pose preset và tiếp tục gửi một goal trên `/goal_pose` từ giây mô phỏng 1. |
| `social_navigation_planner/social_navigation_planner/fixed_route_progress.py` | 1–72 | Tham chiếu hàng dọc từ tuyến cố định. Giới hạn follower theo tiến độ của xe ngay trước, kiểm từng đoạn và đồng đội. |
| `social_navigation_planner/social_navigation_planner/dstar_mpc_controller.py` | 39–48, 295, 335–339, 854–857, 1230–1265 | Nhánh `fixed_escape_route` tùy chọn bỏ bước tìm đường toàn cục. Kiểm tham số và goal, giữ tuyến qua các lần tránh. Cho phép bước hồi tuyến tăng khoảng hở từ bên trong vùng đệm khi còn ít nhất 1 cm ngoài bán kính xe. |
| `social_navigation_sim/launch/dstar_mpc.launch.py` | 16–17, 108–111, 194, 280–282 | Chuyển tham số tuyến và dùng cùng pose spawn ở Gazebo/coordinator. |
| `social_navigation_sim/launch/social_navigation.launch.py` | 43–55, 113 | Truyền map tới node gửi goal và preset tuyến tới coordinator. |
| `social_navigation_sim/launch/social_dynamic.launch.py` | 13 | Truyền tham số tuyến cố định qua launch con. |
| `scripts/run_dynamic.sh` | 37–78, 186–216, 237–243, 305–310 | Đọc `--auto-goal` hoặc `--fixed-route`, chọn map. Lưu `benchmark_reference_route` với điểm, chiều dài và nguồn. Ghi `fixed_escape_route` khi dùng trực tiếp, tắt quay camera tự động cho lượt đó. |
| `scripts/recording_names.py` | 95–98 | Thêm `_FixedRoute` sau nhãn đích khi hoàn tất tên. |
| `scripts/replay_viewer.html` | 220–283, 329–366 | Dùng tuyến đã chụp nếu đầu và goal khớp. Kiểm route đã xuất bằng khoảng hở tinh theo hộp ô cản của cùng snapshot. |
| `docs/evidence/2026-11-29/fixed_escape_routes_preview.png` | Ảnh mẫu | Bốn map, vùng xã hội đặt sẵn, đường ngắn nhất trên lưới và quỹ đạo kịch bản của người đi bộ. |

PNG được lưu riêng cạnh evidence, ngoài patch text. SHA-256 PNG
`7b6c639461989ea14108ed75d1acf6db916eaf7b08db5d15d18e455e098cdbc5`.
Ba tệp bàn giao cũng ở ngoài patch để tránh tự tham chiếu. Hai file
runner/launch đường phố được đối chiếu SHA-256 và khớp bản đầu lượt.

## Kiểm tra đã thực hiện

- Hai lần `python3 scripts/create_backup.py --reason ...` và `--verify`
  exit 0, lần lượt 1275 và 1279 tệp.
- `PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate_escape_reference_routes.py`
  exit 0. Kết quả dynamic 15,219 / 10,816 / 8,734 m, static
  11,850 / 10,816 / 8,734 m, conversations 13,673 m, walkers 10,312 m.
- `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/nk243/check_static.py` exit 0.
  Kiểm AST các file Python và Python trong runner, khớp tám cặp map–goal,
  tám đoạn nhập tuyến, kiểm khoảng hở liên tục của cả tám tuyến. Tuyến
  hẹp nhất có khoảng hở 0,190 m. `bash -n` trên runner và `git diff --check`
  exit 0.
- Node REPL nạp module kiểm cú pháp của trình xem và đối chiếu tám tuyến
  bằng hàm viewer. Kết quả hợp lệ, chiều dài khớp đến 0,001 m.
- `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/nk243/plot_four_routes.py`
  exit 0. Đã mở và kiểm bố cục ảnh PNG.
- `python3 /tmp/nk243/make_patch.py` exit 0. Kiểm theo SHA-256 của manifest,
  áp patch trong thư mục tạm với kiểm whitespace và so byte đúng 15 tệp.

## Còn mở

Chưa build, pytest hoặc chạy Gazebo. Cần dùng cùng map, goal và chế độ
tuyến khi so hai bộ né. Tuyến chuẩn là tối ưu trên lưới đã chọn, với
vùng xã hội đặt sẵn. Trong phiên, nếu vùng camera chặn tuyến, cơ chế
an toàn có thể giữ xe hoặc kích hoạt né cục bộ. Đánh giá riêng đường do
D* Lite lập, sai lệch bám của xe và kết quả tránh người. Chưa đo các
chỉ số đó trên mô phỏng trong lượt sửa này.
