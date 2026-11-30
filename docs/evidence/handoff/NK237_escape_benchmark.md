# Bàn giao NK237

- **ID và thời gian** NK237 — 29/11/2026 13:47:45 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_133158_949403_nk237_escape_benchmark`.
- **Patch của lượt** `docs/evidence/handoff/NK237_escape_benchmark.patch`.
  SHA-256 `66a3bbffbefcb106f7bed94dd2eb869e93dd8b776626fe66d2a6dacb041580d1`.

## Yêu cầu và phạm vi

Người dùng yêu cầu thêm mười bài né đã thảo luận, đặt A* hiện có là Né 1,
RRT* hiện có là Né 2, đánh số các phương pháp và cung cấp lệnh cùng goal
để tự chạy. Đối chứng Paper/SP trước đây có thể đổi cả đường, điều
khiển và đội hình. Runner mới đưa các phương pháp vào nhánh đề xuất
đường né của cùng bộ D* Lite và MPC. Né 3–12 là chuyển thể giới hạn theo
bảng nguồn ở README 3A.4. Hai chế độ cũ dùng hướng từ đường dẫn như trước.
Các chế độ mới đưa thời điểm từng điểm cho MPC để bám được cả đoạn chờ.

Chọn hành lang có người đi qua định kỳ, robot3 làm leader và seed 0.
Goal trong map là (3,50 m, 7,00 m), yaw 0 và tự gửi tại giây mô phỏng
20 khi ROS đã thấy subscriber. Nếu quá giây 20,5 mà chưa gửi, node báo
lỗi; timestamp thực của goal đến coordinator nằm trong `goals.jsonl`.
Khi có cả đường né và nhánh an toàn dự phòng, xem
`search.selected_source` trong `navigation.jsonl`; số lần dự phòng
phải được báo cùng tỷ lệ thành công của planner. Bản ghi giữ thông tin
mode, goal đã đặt lịch và hash nguồn trong metadata.

## File thay đổi

| File | Dòng hoặc hunk | Hành vi |
|---|---|---|
| `README.md` | 62, 913–986 | Thêm mục 3A.4, lệnh build, 12 lệnh chạy, goal, cách đọc dữ liệu và bảng nguồn. |
| `README_BAO_CAO_TIEN_DO.md` | 8850 trở đi | Nêu phạm vi đối chứng, kiểm tĩnh và bằng chứng còn thiếu. |
| `README_NHAT_KY_DU_AN.md` | 11, 11554 | Bàn giao đầu nhật ký và thêm NK237. |
| `scripts/recording_names.py` | hunk 70 | Tên bản ghi hoàn tất giữ hậu tố thuật toán Ne1–Ne12 theo `escape_mode`. |
| `scripts/run_dynamic.sh` | hunk 33, 158, 187, 250 | Chọn mode, launch hành lang với profile cố định và ghi thuật toán/goal/hash. |
| `scripts/run_simulation.sh` | hunk 2, 20 | Thêm các lệnh `ne1`–`ne12`. |
| `scripts/tests/test_recording_names.py` | hunk 40 | Test tên và khả năng mở lại bản ghi từ đường dẫn ban đầu. |
| `social_navigation_planner/package.xml` | hunk 14 | Thêm phụ thuộc runtime ROS `rosgraph_msgs` cho Clock. |
| `social_navigation_planner/setup.py` | hunk 24 | Cài entry point `escape_benchmark_goal`. |
| `social_navigation_planner/social_navigation_planner/dstar_mpc_controller.py` | hunk 43, 2100, 2735, 2840 | Chọn bộ né qua `escape_planner`; truyền track, dự báo đồng đội và tham chiếu đội hình cho adapter; dùng chung các lượt kiểm map và MPC. |
| `social_navigation_planner/social_navigation_planner/escape_benchmark_goal.py` | tệp mới | Nghe `/clock` và phát PoseStamped một lần lên `/goal_pose`. |
| `social_navigation_planner/social_navigation_planner/escape_experiments.py` | tệp mới | Mười adapter cục bộ. Ghi số cạnh đã kiểm tra, trạng thái tìm kiếm và thống kê thêm tùy mode. |
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | tệp mới | Registry số Né, tham số planner và goal chung. |
| `social_navigation_planner/social_navigation_planner/local_escape.py` | hunk 7, 22 | Nội suy đường né theo thời gian kể cả các đoạn đứng chờ. |
| `social_navigation_planner/test/test_escape_experiments.py` | tệp mới | Test ánh xạ, đầu ra timed của mười adapter, đoạn chờ, xung đột theo thời gian và kiểm cạnh SIPP. |
| `social_navigation_sim/launch/dstar_mpc.launch.py` | hunk 13, 187 | Launch nhận registry planner chung. |
| `social_navigation_sim/launch/social_navigation.launch.py` | hunk 10, 35 | Launch nhận registry và tham số `escape_benchmark_goal`. |

Patch gồm 17 file. Patch, báo cáo này và `LATEST.md` là ba tệp bàn giao
ngoài patch. Không đổi quyền, symlink, bản ghi hoặc dữ liệu nhị phân.

## Kiểm tra thực tế

| Lệnh | Exit | Kết quả |
|---|---:|---|
| `python3 scripts/create_backup.py --reason nk237_escape_benchmark` và `python3 scripts/create_backup.py --verify backups/20261129_133158_949403_nk237_escape_benchmark` | 0 | Backup và manifest xác minh 1258 file trước sửa. |
| `python3 /tmp/nk237/check_static.py` | 0 | AST 11 file Python và Python nhúng Bash, cú pháp hai runner và khối Bash README, package XML, khớp 12 mã và vùng 9×9 ô PGM quanh goal đều trống. |
| `git diff --check` | 0 | Kiểm tra whitespace. |
| `python3 /tmp/nk237/make_handoff.py` | 0 | Khớp SHA tệp gốc trong archive, `git apply --check`, áp patch với kiểm whitespace và so đúng từng byte 17/17 tệp đích. Log tạm `/tmp/nk237/patch_check.log`. |

Chưa chạy pytest, colcon, Gazebo hay benchmark. Chưa có bản ghi mới.
Không commit hoặc push.

## Hạn chế và bước tiếp theo

- Né 3 dùng lưới thời gian và các nguyên thủy dừng–chạy–dừng. Né 4 dùng
  hai cây và gốc đích theo mốc cố định. Né 5 phân lớp hướng vòng gần
  đúng. Né 7 kiểm một tập vận tốc được lấy mẫu.
- Né 8 gom nhóm từ cặp track cùng chuyển động. Né 9 dùng các kịch bản
  xác định, chưa ước lượng xác suất. Né 11 đổi lịch xe đang xét dựa
  trên dự báo đồng đội, và Né 12 xếp hạng điểm né theo đoạn nối tham
  chiếu. Các chuyển thể giới hạn phạm vi so sánh với thuật toán gốc.
- Benchmark cần xác nhận goal thực, tỷ lệ dùng guide, ngân sách tính và
  va chạm. So thời gian leader tới goal tách khỏi thời gian nhập đội,
  chạy lặp cùng tình huống và dùng trạng thái an toàn của cùng MPC.
