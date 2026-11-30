# Bàn giao NK239

- **ID và thời gian** NK239 — 29/11/2026 14:26:36 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_142355_048566_nk239_auto_goal_10s`.
- **Patch** `docs/evidence/handoff/NK239_auto_goal_10s.patch`.
- **SHA-256** `21d1bfb0ca12f0ae228d02b4eaf136497e1fb530efdc6dfc0f7e61aa17ab0a70`.

## Yêu cầu và thay đổi kỹ thuật

Người dùng chọn giây mô phỏng 10 và đính chính đích là vùng phía trên trong
báo cáo Word so sánh A* và RRT* (NK221). Goal gốc của A* là
(-5,9865155 m, 2,9011545 m), của RRT* là (-6,0325661 m, 3,0853546 m).
Chọn tâm vùng chung theo bảng 1 (-6,010 m, 2,993 m), cũng là trung điểm
hai goal gốc làm tròn đến milimét, để tất cả phương pháp dùng cùng đích.
Cả hai lượt gốc chạy map động, nên nhánh `--auto-goal` chọn profile động
và bật node gửi goal theo /clock. Chế độ chọn tay tiếp tục dùng hành lang
tạm dừng. Bản ghi lấy đích dự kiến và thời điểm từ cùng hằng số, còn
`goals.jsonl` lưu đích và thời điểm bộ điều hướng thực sự nhận.

Nguồn đối chiếu là
`reports/So_sanh_Astar_RRT_goal/So_sanh_Astar_RRT_hai_khu_vuc_goal.docx`
và `goals.jsonl` của hai lượt 17h54m13s, 18h17m51s ngày 16/11/2026.

## File thay đổi

| File | Hunk | Nội dung |
|---|---|---|
| `README.md` | 947 | Hướng dẫn chạy map động, tọa độ, giây và tên bản ghi. |
| `README_NHAT_KY_DU_AN.md` | 8, 11611 | Bàn giao hiện hành và nhật ký NK239. |
| `README_BAO_CAO_TIEN_DO.md` | 8878 | So sánh mốc, map và đích giữa hai cấu hình. |
| `scripts/run_dynamic.sh` | 50, 302 | Nhánh số Né với `--auto-goal` chọn map động và tên bản ghi đúng map. Dùng camera mặc định của launch động để tránh ghi trùng đối số khi Né bật camera. |
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | 15 | Tọa độ tâm phía trên và thời điểm gửi 10 s. |
| `social_navigation_sim/launch/social_dynamic.launch.py` | 9 | Công bố và truyền cờ `escape_benchmark_goal`. |

Ba tệp bàn giao nằm ngoài patch. Không thay đổi quyền tệp, symlink hoặc
bản ghi nguồn.

## Kiểm tra và việc còn mở

- Backup và verify bằng `scripts/create_backup.py` exit 0, 1267 tệp.
- Kiểm tĩnh Python bằng AST, tính trung điểm từ hai tệp goal, xác nhận
  cùng tọa độ trong báo cáo và 9×9 ô PGM quanh goal đều trống. Đối chiếu
  runner, launch, node và metadata. `bash -n scripts/run_dynamic.sh`
  và `git diff --check` exit 0.
- `python3 /tmp/nk239_make_patch.py` exit 0. Đối chiếu manifest,
  `git apply --check`, áp patch vào bản trích backup và so byte đúng
  6 tệp.
- Chưa build, chạy pytest hoặc Gazebo. Cần đối chiếu stamp nhận goal
  trong lần chạy thật. Chạy riêng từng thuật toán bằng
  `bash scripts/run_simulation.sh ne1 --auto-goal` hoặc `ne2 --auto-goal`.
