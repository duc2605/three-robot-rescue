# Bàn giao NK246

- **ID và thời gian** NK246 — 29/11/2026 19:35:15 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_192744_183287_nk246_ne0_acceleration_robust_rejoin`.
- **Patch** `docs/evidence/handoff/NK246_ne0_acceleration_robust_rejoin.patch`.
- **SHA-256 patch** `df684a12417d3ef61b5272b7c1e08f0919c4471c203fef78b8820f46dd5fa804`.

## Yêu cầu và cơ sở kỹ thuật

Tạo chế độ Né 0 từ điểm mạnh của các bộ né hiện có. Né 7 lấy mẫu vận tốc
có giới hạn gia tốc, Né 9 xét năm biến thể chuyển động và Né 12 đánh giá
khả năng nhập lại tuyến. Ở lúc phải né, `/formation/reference` có thể
chứa các pose giữ dừng. Điểm né dưới chế độ mới vì vậy được so với một
đoạn cắt từ `/robotN/desired_path` theo vị trí đo được của từng xe.

Né 0 lấy tối đa sáu ứng viên theo ba hướng của nhánh né hiện tại, ở hai
mức vận tốc. Mỗi ứng viên tăng tốc, phanh và chờ 0,6 s. Bán kính tìm kiếm
là 0,8 m, chân trời của ứng viên là 3 s và ngân sách lập đường chung là
15 ms. Kiểm khoảng cách quét trong pha né và pha chờ, với năm kịch bản
chuyển động cho tối đa hai track được ưu tiên theo thời gian tới va chạm.
Với các ứng viên khả thi, điểm xếp hạng là
`T_né + d(q, Γ)/v_max + 0,1·P_hướng`. Đoạn `Γ` dài tối đa 1,2 m, cắt
về phía trước từ hình chiếu vị trí xe lên tuyến. Khi thiếu tuyến gần,
xếp hạng theo hai hạng tử còn lại. Khoảng hở thấp nhất dùng để phân hạng
khi điểm bằng nhau. MPC kiểm lại các kịch bản trên ứng viên do Né 0 dẫn
hướng và xử lý các nhánh dự phòng theo luật an toàn chung.

## Tệp đã sửa

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | 16–19 | Đăng ký `ne0` → `acceleration_robust_rejoin`. Hai launch lấy danh sách tham số `escape_planner` từ catalog chung. |
| `social_navigation_planner/social_navigation_planner/escape_experiments.py` | 25–55, 101–113, 451–454, 551–668 | Dùng chung góc/tốc độ dự báo của Né 9. Cắt tuyến nhập lại. Sinh ứng viên có phanh, kiểm khoảng hở theo thời gian và xếp hạng. Ghi `scenario_tracks`, `motion_scenarios`, `scenario_rejections`, `reference_available`, `robust_margin_m`, `rejoin_distance_m`, `rejoin_lower_bound_s` trong từng lượt thử map. |
| `social_navigation_planner/social_navigation_planner/dstar_mpc_controller.py` | 47–52, 2179–2184, 2432–2436, 2730, 2795–2849, 2979–2985, 3232 | Đăng ký `/robotN/desired_path` khi chạy Né 0. Chụp đoạn tuyến đầu lần né, xóa khi hết né, tuyến rỗng hoặc đồng hồ reset. Sắp track theo TTC, kiểm lần nữa trên quỹ đạo MPC do Né 0 dẫn hướng, ghi `ne0.rollout_scenarios` nếu loại. |
| `scripts/run_simulation.sh` | 5–19 | Thêm `ne0` vào lệnh mô phỏng. |
| `scripts/run_dynamic.sh` | 39, 53 | Cập nhật hướng dẫn và lỗi mode dùng registry chung. Các tùy chọn `--fixed-route`, `--auto-goal` và goal vẫn cùng cú pháp. |
| `scripts/recording_names.py` | 9–22 | Tên hoàn tất dùng `Accel-Robust-Rejoin`. |
| `scripts/replay_viewer.html` | 428–439 | Hiện nhãn Né 0, nguồn lệnh MPC, khoảng hở dự báo và khoảng cách điểm né đến tuyến từ `search.attempts`. |
| `scripts/tests/test_recording_names.py` | 43–57 | Thêm ca đặt tên bản ghi Né 0 có goal. |
| `social_navigation_planner/test/test_escape_experiments.py` | 8–12, 65–96 | Thêm kiểm tra ưu tiên nhập tuyến ở hai hướng, loại dự báo rẽ khi chờ và giảm tốc ở cuối đường né. Ca chung kiểm giới hạn vận tốc và thứ tự mốc thời gian. |
| `README.md` | 65, 913–940, 1023–1081 | Lệnh cho 13 chế độ, đối chứng cùng tuyến, thông số và cách đọc bản ghi Né 0. |
| `README_BAO_CAO_TIEN_DO.md` | 8944–8963 | Cơ sở toán học, mục tiêu cải tiến và mức kiểm chứng. |
| `README_NHAT_KY_DU_AN.md` | 11–30, 11790–11807 | Bàn giao hiện hành và mục lịch sử NK246. |

Các tệp `NK246_ne0_acceleration_robust_rejoin.md`,
`NK246_ne0_acceleration_robust_rejoin.patch` và `LATEST.md` nằm ngoài
diff để tránh tự tham chiếu. Patch có 12 tệp văn bản. Quyền truy cập
theo mode của từng tệp được đối chiếu với archive.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk246_ne0_acceleration_robust_rejoin`
  và `python3 scripts/create_backup.py --verify <snapshot>` exit 0.
  Manifest và SHA-256 khớp 1286 tệp.
- `bash -n scripts/run_simulation.sh` và `bash -n scripts/run_dynamic.sh`
  exit 0. `python3 /tmp/nk246_static.py` exit 0, đọc cú pháp 6 tệp
  Python, 5 khối Python trong runner và 2 launch. Xác nhận 13 mã Né và
  nhãn bản ghi.
- Kiểm JavaScript qua `node --check` ban đầu không mở được vì PATH
  thiếu `node` (exit 1 ở trình kiểm gọi Node). Dùng Node REPL với
  `new vm.Script(...)` đọc toàn bộ đoạn JS của viewer và nhận
  `JavaScript syntax OK`.
- `python3 /tmp/nk246_patch.py` exit 0. Kiểm hash gốc từng tệp từ
  `manifest.json`, chạy `git apply --check --whitespace=error`, áp vào
  bản trích từ archive và so khớp byte của cả 12 tệp. SHA-256 ở đầu báo cáo.
- Chưa chạy `colcon build`, pytest, Gazebo hoặc benchmark. Chưa sinh
  bản ghi thử Né 0.

## Việc còn mở

So Né 0 với Né 1, 7, 9 và 12 trên cùng tuyến bằng
`bash scripts/run_simulation.sh ne0 --fixed-route goal dynamic` sau khi
build và source theo README 3A.4. Đo contact, thời điểm xuất hiện đường
né, khoảng lệch khỏi tuyến, thời gian nhập lại và tỷ lệ MPC chọn
`planner`. Các kịch bản đã chọn là mẫu dự báo rời rạc; thời gian nhập
lại ước lượng chưa tính chờ người qua, vật cản hoặc bám đội hình.
