# Bàn giao NK238

- **ID và thời gian** NK238 — 29/11/2026 14:19:21 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_141442_062635_nk238_start_on_goal`.
- **Patch** `docs/evidence/handoff/NK238_start_on_goal.patch`.
- **SHA-256 patch** `68a74c3c9b1472509dbeba5d998336b9d7f6978cd539f702868a82a6dc713143`.

## Yêu cầu và hành vi

Người dùng muốn Gazebo và ba xe đợi đến lúc chọn goal. NK237 chạy world từ
lúc mở và đặt goal tự động ở giây 20. Né 1–12 nay mặc định mở world không
kèm cờ chạy ngay. RViz chuyển 2D Goal Pose tới `/simulation_start_goal`.
Node mới giữ goal trong lúc chờ cầu `/world/<world>/control` và đầu
nhận goal. Sau khi ControlWorld xác nhận, node chuyển goal qua
`/goal_pose`. Cầu dịch vụ được đưa lên sau khi quá trình spawn robot3
kết thúc thành công. RosTimer dùng /clock để đưa các spawner của
ros2_control lên sau khi thời gian mô phỏng bắt đầu tiến. Sau khi đã
bắt đầu, node chuyển tiếp goal mới tới điều hướng.

Lệnh `bash scripts/run_simulation.sh ne1` dùng chế độ chọn tay. Tùy
chọn `--auto-goal` giữ kịch bản cho goal (3,50 m, 7,00 m) ở giây 20.
Cấu hình `start_on_goal` mặc định false ở launch dùng chung. Các lượt
mô phỏng vẫn ghi tự động, gồm goal thực được bộ điều hướng nhận.

## File thay đổi

| File | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 913, 946 | Chọn 2D Goal Pose và tùy chọn `--auto-goal`. |
| `README_BAO_CAO_TIEN_DO.md` | 8868 | So sánh cách bắt đầu mô phỏng trước và sau. |
| `README_NHAT_KY_DU_AN.md` | 11, 11588 | Bàn giao hiện hành và nhật ký NK238. |
| `scripts/run_dynamic.sh` | 34, 49, 167, 198, 264 | Tham số runner và metadata chọn tay. |
| `scripts/run_simulation.sh` | hunk 7 | Chuyển đối số của Né vào runner hành lang. |
| `social_navigation_planner/package.xml` | hunk 15 | Phụ thuộc ControlWorld lúc chạy. |
| `social_navigation_planner/setup.py` | hunk 25 | Entry point `simulation_goal_start`. |
| `social_navigation_planner/social_navigation_planner/simulation_goal_start.py` | tệp mới | Kiểm tra goal, chờ cầu dịch vụ, tiếp tục Gazebo và chuyển tiếp goal. Timer dùng thời gian steady. |
| `social_navigation_sim/launch/dstar_mpc.launch.py` | 31, 43, 186, 275 | Truyền `start_on_goal` và remap công cụ goal của RViz khi dùng mô phỏng chờ chọn đích. |
| `social_navigation_sim/launch/social_navigation.launch.py` | 40, 46, 103 | Công bố và truyền cờ. Bộ gửi goal tự động chỉ chạy khi tắt cờ chờ. |
| `social_navigation_sim/launch/three_robot_sim.launch.py` | 104, 414, 467, 494, 551 | Khởi động paused, node goal, cầu ControlWorld sau spawn và chờ đồng hồ trước khi kích hoạt bánh xe. |

Patch, báo cáo và `LATEST.md` là ba tệp bàn giao ngoài patch. Tệp Python
mới có quyền 0644. Quyền các tệp cũ khớp snapshot.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk238_start_on_goal` và
  `python3 scripts/create_backup.py --verify backups/20261129_141442_062635_nk238_start_on_goal`
  exit 0. Đã kiểm 1264 file.
- `python3 /tmp/nk238/check_static.py` exit 0. Kiểm AST 5 tệp Python
  và heredoc, Bash qua `bash -n`, XML, đủ 12 mã, tên topic, dịch vụ và
  liên kết timer. `git diff --check` exit 0.
- Đã đối chiếu dịch vụ `ControlWorld` và các action `RosTimer`,
  `SetUseSimTime` với bản ROS Humble đã cài. Tài liệu xác nhận cờ
  `-r` chạy mô phỏng ngay và UserCommands hoạt động lúc paused.
  [Gazebo Fortress và ROS 2](https://gazebosim.org/docs/fortress/migrating_gazebo_classic_ros2_packages/),
  [Gazebo Server Configuration](https://gazebosim.org/api/sim/6/server_config.html),
  [ROS–Gazebo bridge Humble](https://raw.githubusercontent.com/gazebosim/ros_gz/humble/ros_gz_bridge/README.md).
- `python3 /tmp/nk238/make_patch.py` exit 0 sau khi chuẩn hóa quyền tệp
  mới. Đã đối chiếu manifest, chạy `git apply --check`, áp patch lên
  bản trích từ backup và so byte đúng 11 file. Log kiểm patch tại
  `/tmp/nk238/patch_check.log`.

## Phần cần xác minh trên Gazebo

Chưa chạy colcon, pytest hoặc Gazebo theo phạm vi yêu cầu. Chạy một chế
độ Né, để RViz và Gazebo chờ, xác nhận thời gian mô phỏng giữ nguyên.
Chọn goal rồi kiểm đồng hồ tiến, ba bộ điều khiển bánh xe kích hoạt,
goal xuất hiện trong bản ghi và goal mới vẫn điều hướng được.
