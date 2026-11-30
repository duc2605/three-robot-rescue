# Bàn giao NK253

- **ID và thời gian** NK253 — 30/11/2026 11:38:48 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_113310_917618_nk253_remove_paper_sp_street`.
- **Patch** `docs/evidence/handoff/NK253_remove_paper_sp_street.patch`.
- **SHA-256 patch** `93bf6a6300d19f611a867e5d2a003a6e42840ecaf98c9d5b17b418c761cf4213`.

## Yêu cầu và nội dung

Gỡ tám Paper, SP, map ngã tư và backup cũ. Thêm Cú pháp 2 của Né với
đường cho trước. Runner nhận năm map còn lại, Né, D và tổ hợp Né–D.
Cú pháp 2 dùng `nea --fixed-route goald mapc` trên `map1`–`map4`.
Các bộ Né và D vẫn được đăng ký. ORCA chuyển sang module chung,
nội dung trùng SHA-256 với snapshot. Bản ghi cũ và minh chứng lịch sử
tiếp tục được lưu. Bản ghi ngã tư cũ thiếu snapshot map đánh giá sẽ
thiếu phép so đường chuẩn lấy từ asset đã gỡ.

## Tệp thay đổi

| Tệp | Phạm vi sửa |
|---|---|
| `README.md` | Đầu tệp, mục chạy nhanh, 1–3A, 4–7. Thêm Cú pháp 2 và gỡ hướng dẫn các backend/map đã bỏ. |
| `README_NHAT_KY_DU_AN.md` | 11–17, 11916 trở đi. Bàn giao hiện hành và nhật ký. |
| `README_BAO_CAO_TIEN_DO.md` | 8992 trở đi. Xác định phạm vi hiện hành sau khi gỡ backend. |
| `docs/DANH_MUC_THU_MUC_VA_FILE.md` | Các mục NK120–124. Đánh dấu các nội dung Paper trước đây là lịch sử. |
| `docs/FILE_CAN_DOC_VA_LENH_CHAY.md` | Bảng chọn nguồn và đoạn cuối. Gỡ đường dẫn chạy của backend và map cũ. |
| `docs/PHAT_LAI_MO_PHONG.md` | Các đoạn wrapper ghi bản chạy. Cập nhật cách gọi theo runner hiện hành. |
| `scripts/run_simulation.sh` | Nhánh chọn map/mode. Gỡ map6, Paper, SP, compare. |
| `scripts/run_dynamic.sh` | Chọn profile, scene metadata, chẩn đoán và khởi động launch. Gỡ kiểm checkpoint và cấu hình runtime Paper/SP; cập nhật hash ORCA. |
| `social_navigation_planner/setup.py` | Console entry points. Giữ bộ điều phối, MPC và hai tiện ích goal. |
| `social_navigation_planner/social_navigation_planner/dstar_mpc_controller.py` | Import `Agent` từ `orca.py`. |
| `social_navigation_planner/social_navigation_planner/escape_experiments.py` | Import ORCA từ module dùng chung. |
| `social_navigation_planner/social_navigation_planner/orca.py` | Chuyển nguyên nội dung từ `social_benchmark/orca.py`. |
| `social_navigation_planner/test/test_escape_experiments.py` | Sửa import ORCA của kiểm thử hiện có. |
| `social_navigation_sim/CMakeLists.txt` | Gỡ target `street_traffic` và hai dependency riêng. |
| `social_navigation_sim/package.xml` | Gỡ dependency Ignition transport và msgs của ngã tư. |
| `social_navigation_sim/launch/dstar_mpc.launch.py` | Chạy bộ điều phối và MPC thường; bỏ selector backend cũ. |
| `social_navigation_sim/launch/social_navigation.launch.py` | Gỡ tham số backend cũ. |
| `social_navigation_sim/launch/social_dynamic.launch.py` | Include launch xã hội theo map động. |
| `social_navigation_sim/launch/social_static.launch.py` | Include launch xã hội theo map tĩnh. |
| `social_navigation_sim/scripts/replay_sensor_recorder.py` | Gỡ subscriber `/street/rules_status` của lúc ghi. |
| `backups/README.md` | Ghi bốn snapshot đang giữ. Nằm ngoài patch theo quy tắc loại trừ backup. |

110 đường dẫn nguồn/tài liệu đã chuyển vào Thùng rác. ORCA là đường dẫn
di chuyển thứ 111 ở danh sách nguồn cũ. Hai map PGM của ngã tư được
bao gồm bằng git binary patch. Tệp bàn giao, LATEST và patch nằm ngoài
diff để tránh tự tham chiếu.

<details>
<summary>Danh sách đường dẫn nguồn đã gỡ hoặc chuyển</summary>

- `README_PAPER1_GWO_WOA.md`
- `README_PAPER2_APF_MPC.md`
- `README_PAPER3_PURE_PURSUIT_VO.md`
- `README_PAPER4_IMPEDANCE.md`
- `README_PAPER5_HO_MPC.md`
- `README_PAPER6_DIFFERENT_DRIVETRAINS.md`
- `README_PAPER7_ROBILE_FORMATION.md`
- `README_PAPER8_DEFORM.md`
- `docs/references/30_social_multi_robot_papers.md`
- `docs/references/ATTNGRAPH_LICENSE.txt`
- `docs/references/DSRNN_LICENSE.txt`
- `docs/references/HEIGHT_LICENSE.txt`
- `docs/references/RAISE_SARL_LICENSE.txt`
- `docs/references/RVO_RL_LICENSE.txt`
- `docs/references/SARL_LICENSE.txt`
- `docs/references/SOCIAL_PAPER_CATALOG.md`
- `scripts/analyze_social_recording.py`
- `scripts/prepare_ho_mpc.py`
- `scripts/run_comparison.sh`
- `scripts/run_street.sh`
- `scripts/tests/test_social_benchmark.py`
- `scripts/tests/test_social_paper_controllers.py`
- `scripts/tests/test_social_papers_batch3.py`
- `scripts/tests/test_social_papers_batch4.py`
- `scripts/tests/test_social_papers_followup.py`
- `social_navigation_planner/social_navigation_planner/comparison_controller.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/__init__.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/common.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_01_pure_pursuit_vo/__init__.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_01_pure_pursuit_vo/control.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_01_pure_pursuit_vo/formation.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_01_pure_pursuit_vo/pipeline.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_01_pure_pursuit_vo/trajectory.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_02_impedance/__init__.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_02_impedance/control.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_02_impedance/formation.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_02_impedance/pipeline.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_02_impedance/trajectory.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_05_deform/__init__.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_05_deform/control.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_05_deform/formation.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_05_deform/pipeline.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/method_05_deform/trajectory.py`
- `social_navigation_planner/social_navigation_planner/comparison_methods/registry.py`
- `social_navigation_planner/social_navigation_planner/paper1_gwo_woa_core.py`
- `social_navigation_planner/social_navigation_planner/paper1_gwo_woa_node.py`
- `social_navigation_planner/social_navigation_planner/paper2_apf_mpc_core.py`
- `social_navigation_planner/social_navigation_planner/paper2_apf_mpc_node.py`
- `social_navigation_planner/social_navigation_planner/paper_behavior.py`
- `social_navigation_planner/social_navigation_planner/paper_experiment_node.py`
- `social_navigation_planner/social_navigation_planner/paper_models/__init__.py`
- `social_navigation_planner/social_navigation_planner/paper_models/catalog.py`
- `social_navigation_planner/social_navigation_planner/paper_models/deform.py`
- `social_navigation_planner/social_navigation_planner/paper_models/drivetrains.py`
- `social_navigation_planner/social_navigation_planner/paper_models/environment.py`
- `social_navigation_planner/social_navigation_planner/paper_models/ho_mpc.py`
- `social_navigation_planner/social_navigation_planner/paper_models/kinematic.py`
- `social_navigation_planner/social_navigation_planner/paper_models/robile.py`
- `social_navigation_planner/social_navigation_planner/paper_models/upstream_sources.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/__init__.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/attngraph.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/checkpoints.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/controllers.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/coordination.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/crowd_value.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/dsrnn.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/height.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/metrics.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/orca.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/planning.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/rvo_rl.py`
- `social_navigation_planner/social_navigation_planner/social_benchmark/social_norms.py`
- `social_navigation_planner/social_navigation_planner/social_paper_node.py`
- `social_navigation_planner/test/test_comparison_adapter.py`
- `social_navigation_planner/test/test_comparison_methods.py`
- `social_navigation_planner/test/test_ho_mpc_optional.py`
- `social_navigation_planner/test/test_independent_papers.py`
- `social_navigation_planner/test/test_paper1_gwo_woa.py`
- `social_navigation_planner/test/test_paper2_apf_mpc.py`
- `social_navigation_planner/test/test_paper_behavior.py`
- `social_navigation_planner/test/test_paper_replacements.py`
- `social_navigation_sim/config/gz_bridge/street_intersection_bridge.yaml`
- `social_navigation_sim/config/street_intersection_scene.json`
- `social_navigation_sim/launch/_comparison_backend.py`
- `social_navigation_sim/launch/comparison.launch.py`
- `social_navigation_sim/launch/paper1_gwo_woa.launch.py`
- `social_navigation_sim/launch/paper2_apf_mpc.launch.py`
- `social_navigation_sim/launch/paper3_pure_pursuit_vo.launch.py`
- `social_navigation_sim/launch/paper4_impedance.launch.py`
- `social_navigation_sim/launch/paper5_ho_mpc.launch.py`
- `social_navigation_sim/launch/paper6_different_drivetrains.launch.py`
- `social_navigation_sim/launch/paper7_robile_formation.launch.py`
- `social_navigation_sim/launch/paper8_deform.launch.py`
- `social_navigation_sim/launch/social_paper.launch.py`
- `social_navigation_sim/launch/street_intersection.launch.py`
- `social_navigation_sim/map/street_intersection.pgm`
- `social_navigation_sim/map/street_intersection.yaml`
- `social_navigation_sim/map/street_pedestrian.pgm`
- `social_navigation_sim/map/street_pedestrian.yaml`
- `social_navigation_sim/rviz/street_intersection.rviz`
- `social_navigation_sim/scripts/generate_street_intersection.py`
- `social_navigation_sim/scripts/street_navigation_rules.py`
- `social_navigation_sim/scripts/street_rules.py`
- `social_navigation_sim/scripts/street_scene_markers.py`
- `social_navigation_sim/src/street_traffic.cpp`
- `social_navigation_sim/src/street_traffic_math.hh`
- `social_navigation_sim/test/street_traffic_math_test.cpp`
- `social_navigation_sim/test/test_street_intersection_assets.py`
- `social_navigation_sim/test/test_street_rules.py`
- `social_navigation_sim/worlds/street_intersection.sdf`

</details>

## Backup đã dọn

32 snapshot cũ được chuyển bằng `gio trash` (khoảng 4,88 GiB archive).
Giữ NK134 là mốc khôi phục phiên đã dùng, NK197 là mốc RRT*, NK210 là
mốc trước sửa vùng nói chuyện, và backup đầu lượt NK253. Bản chưa xóa
khỏi Thùng rác có thể khôi phục bằng trình quản lý tệp.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk253_remove_paper_sp_street`
  và `python3 scripts/create_backup.py --verify <snapshot>` exit 0,
  SHA-256 khớp 1306 tệp.
- `python3 /tmp/nk253_remove.py` và `python3 /tmp/nk253_prune_backups.py`
  exit 0. Kiểm đường dẫn đã chuyển và bốn snapshot còn lại.
- `python3 /tmp/nk253_check.py` exit 0. Đọc cấu trúc của 123 tệp Python,
  bốn đoạn Python trong runner, cú pháp Bash, package XML, module import,
  năm map còn lại, hash ORCA và hai lệnh tài liệu.
- `git diff --check` và `python3 /tmp/nk253_patch.py` exit 0. Tạo diff
  từ archive đã kiểm manifest, có binary patch, áp thử và đối chiếu 131
  đường dẫn trước/sau.
- Chưa build, chạy pytest hoặc Gazebo. Cần build lại workspace khi
  người dùng triển khai phiên mô phỏng kế tiếp.
