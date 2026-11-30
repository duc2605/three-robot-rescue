# Bàn giao NK240

- **ID và thời gian** NK240 — 29/11/2026 15:20:30 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_151602_258119_nk240_auto_goal_presets`.
- **Patch** `docs/evidence/handoff/NK240_auto_goal_presets.patch`.
- **SHA-256** `08eeda8199f9efe40c9857540f1bd1d10e1214514e4d7a7fdb2eb55c2ba2b623`.

## Yêu cầu và quyết định

Thêm hai vị trí auto goal theo chấm đỏ RViz, ở giây mô phỏng 1, cùng
mốc đã có trong snapshot. Giữ lựa chọn cũ với tên `goal`. Khi chỉ ghi
`--auto-goal`, dùng `goal`; đối số `goal1` hoặc `goal2` chọn một trong
hai vị trí mới. Các lệnh dùng map động trên cả Né 1–12.

Tâm chấm đo được theo pixel là x≈248,48, y≈139,45 ở trên trái và
x≈541,44, y≈354,45 ở bên phải. Biên hiển thị x≈155,5–562,5,
y≈110,5–591,5. PGM 260×220, độ phân giải 0,05 m, origin (-6,5,-5,5).
Trục map x tăng xuống ảnh và trục map y tăng sang phải. Hai tọa độ
làm tròn đến 0,01 m là (-5,72,-2,99) và (0,09,4,93). Goal cũ giữ
(-6,010, 2,993).

## File thay đổi

| File | Hunk | Nội dung |
|---|---|---|
| `README.md` | 947 | Bảng ba vị trí, ba lệnh, mốc 1 s và quy ước tên bản ghi. |
| `README_BAO_CAO_TIEN_DO.md` | 8884 | Ghi bổ sung hai vị trí và phạm vi kiểm chứng. |
| `README_NHAT_KY_DU_AN.md` | 8, 11635 | Bàn giao hiện hành và mục NK240. |
| `scripts/run_dynamic.sh` | 34, 169, 180 | Đọc lựa chọn, truyền `auto_goal_preset`, ghi tên, tọa độ và thời điểm đã đặt vào metadata. |
| `scripts/recording_names.py` | 74 | Gắn hậu tố `_Goal1` và `_Goal2` vào tên bản ghi của lựa chọn mới. |
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | 15 | Chung danh sách vị trí và thời điểm 1 s. |
| `social_navigation_planner/social_navigation_planner/escape_benchmark_goal.py` | 1, 7, 35 | Đọc preset từ tham số ROS, gửi đúng một goal qua `/goal_pose`, log tên lựa chọn. |
| `social_navigation_sim/launch/social_dynamic.launch.py` | 10 | Công bố tham số preset và truyền tiếp qua launch con. |
| `social_navigation_sim/launch/social_navigation.launch.py` | 10, 39 | Kiểm tên hợp lệ và truyền cho node gửi auto goal. |

Ba tệp bàn giao nằm ngoài patch. Quyền và kiểu của các tệp thay đổi
khớp snapshot. Không sửa ảnh hoặc bản ghi cũ.

## Kiểm tra và phần còn mở

- `python3 scripts/create_backup.py --reason nk240_auto_goal_presets`
  và `--verify` trên snapshot exit 0, 1269 tệp.
- `python3 /tmp/nk240/check_static.py` và `git diff --check` exit 0.
  Kiểm AST năm tệp Python, heredoc, Bash, ba lựa chọn ở giây 1, chuỗi
  runner/launch/metadata và cửa sổ 9×9 ô trống quanh từng đích.
- `python3 /tmp/nk240/make_patch.py` exit 0, đối chiếu hash manifest,
  áp patch sau `git apply --check` và so byte đúng 9 tệp.
- Chưa build, chạy pytest hoặc Gazebo. Hai tọa độ mới là phép quy đổi
  từ ảnh. Kiểm `goals.jsonl` khi chạy để xác nhận tọa độ và timestamp
  bộ điều hướng thực sự nhận.
