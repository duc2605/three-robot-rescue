# Bàn giao NK233

- **ID và thời gian** NK233 — 29/11/2026 12:20:56 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_120618_726881_nk233_social_papers_followup`.
- **Patch** `docs/evidence/handoff/NK233_social_papers_followup.patch`.

## Yêu cầu và thay đổi kỹ thuật

Tiếp tục triển khai các bài nghiên cứu xã hội trên ba robot omni, tái sử
dụng cùng map, perception, lớp kiểm tra vận tốc và bộ ghi. NK232 có năm
mã runtime, NK233 bổ sung bốn mã bằng ba bản chuyển thể và một adapter
dùng trọng số gốc. Runner Paper1–8 giữ các nhánh trước đó.

- **sp09** dùng lực xã hội và ORCA cho bài toán đồng hành. Leader lấy
  chuyển động người từ các lần định vị liên tiếp, ưu tiên hướng tới goal
  và dùng điểm bên cạnh người khi đoạn tới đó hợp lệ. [Ferrer et al.](https://doi.org/10.1109/IROS.2013.6696576)
- **sp23** tạo thiên lệch sang phải nếu các đường dự đoán giao nhau,
  chọn đồng thời các vận tốc theo lớp kiểm tra vùng xã hội và điều kiện
  rào cản rời rạc. Triển khai biến thể Right-Hand. [Social Mini-Games](https://arxiv.org/html/2508.13459v3)
- **sp25** duy trì điểm ý kiến cho thứ tự qua lối và cấp quyền ưu tiên
  để chọn lệnh khả thi. Phương trình tanh, mục tiêu từ A* và tập lệnh rời
  là cách chuyển thể ở dự án. [NOD, phương trình 8–10](https://arxiv.org/html/2504.20947v1)
- **sp17** tải checkpoint holonomic `27776.pt` qua `SOCIAL_SP17_CHECKPOINT`,
  xác minh SHA-256 và đọc tensor bằng `torch.load(weights_only=True)`. Mỗi
  robot có trạng thái hồi tiếp riêng, đích cục bộ A* và tối đa năm vị trí
  người từ camera. Tính trung bình action của tác giả rồi giới hạn tốc độ
  và kiểm tra lệnh ở adapter. [DS-RNN và checkpoint của tác giả](https://github.com/Shuijing725/CrowdNav_DSRNN/tree/91fb53c0f81964bbce8dd47960419fa8ab2fa810)

## File thay đổi

| File | Dòng sau sửa hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 60, 970–1047 | Mục 3C, block build/source/run, checkpoint CPU và pytest. |
| `README_BAO_CAO_TIEN_DO.md` | 8784–8805 | Mô tả bốn phương pháp bổ sung, kết quả đối chiếu và giới hạn. |
| `README_NHAT_KY_DU_AN.md` | 8–41, 11408–11434 | Bàn giao hiện hành, ghi backup, thay đổi, kiểm thử và điều còn thiếu. |
| `docs/references/DSRNN_LICENSE.txt` | 1–21 | Thêm giấy phép MIT của repo DS-RNN. |
| `docs/references/SOCIAL_PAPER_CATALOG.md` | 14–54 | Nguồn và trạng thái các mã có adapter, các mã cần trọng số/adapter, poster và nguồn chưa phân giải. |
| `scripts/run_dynamic.sh` | 26–32, 76–88, 158–166, 182–190 | Chuyển mã sp qua tham số `social_paper`, kiểm checkpoint trước khi tạo bản ghi. Ghi nguồn policy, revision và SHA vào `diagnostics_config.json`, entry vào `scene.json`. |
| `scripts/run_simulation.sh` | 2–19 | Chuyển mã `spNN` vào wrapper để validate qua catalog. |
| `scripts/tests/test_social_benchmark.py` | 96–102 | Kiểm namespace có chín mã runtime và survey tiếp tục dành cho tham khảo/metrics. |
| `scripts/tests/test_social_papers_followup.py` | 1–147 | Thêm 9 ca cho đồng hành, keepout, rào cản phải, thứ tự qua lối, slot người, checkpoint và suy luận. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py` | 134–148, 225–296, 350–392, 431–454 | Bật bốn mã, ghi nguồn và trạng thái các bài đang xét. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/controllers.py` | 24–31 | Thêm đích cục bộ và yaw tùy chọn vào đầu vào policy. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/coordination.py` | 1–178 | Thêm Companion, Right-Hand và CorridorOpinions. Chọn trên tập lệnh đã kiểm khoảng hở. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/dsrnn.py` | 1–165 | Thêm bộ nạp checkpoint, GRU/attention/actor và ánh xạ trạng thái ROS2 sang đầu vào DS-RNN. |
| `social_navigation_planner/social_navigation_planner/social_paper_node.py` | 14–20, 39–55, 162–168, 197–204 | Tạo policy theo id. Reset trạng thái khi đổi goal/quay lại đồng hồ. Giữ luồng `/leader/people/poses`, `/social_navigation/map` và `/robotN/cmd_vel`. |

Handoff `NK233_social_papers_followup.md`, patch tương ứng và `LATEST.md`
được tạo riêng ngoài diff. Lượt này thêm bốn file vào patch, sửa mười
file. Không có file nhị phân, đổi quyền hoặc symlink trong patch.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk233_social_papers_followup` và
  `python3 scripts/create_backup.py --verify backups/20261129_120618_726881_nk233_social_papers_followup`
  đều exit 0. Xác minh 1233 file, manifest và SHA-256.
- Tải checkpoint DS-RNN đã ghim về `/tmp/nk233_dsrnn_model`. Lệnh
  `sha256sum /tmp/nk233_dsrnn_model` exit 0, SHA-256
  `09eb9965e60159a0f1ab00ecfd420b31fa512fa12953678b796e5448b6bb3499`.
  PyTorch 2.8.0+cpu và phụ thuộc cài riêng ở `/tmp/nk233_torch_cpu`.
- Lệnh pytest nhóm xã hội dưới đây exit 0, 30 ca đạt. Lần đầu có hai ca
  lỗi. Ca đồng hành dẫn đến việc bổ sung kiểm tra đoạn đi qua vùng cá nhân.
  Ca DS-RNN được chỉnh fixture đặt người theo hướng lệnh để kiểm chủ
  động chặn tiến gần.
- Chạy thêm các file hồi quy Paper1–8, exit 0. Lần đầu chưa source ROS nên
  93 đạt, 2 nhóm file skip do `rclpy`. Sau `source /opt/ros/humble/setup.bash`,
  cùng tập file đạt 99 ca, có hai cảnh báo SciPy điều chỉnh biến vào biên
  từ các test Paper2.
- `SOCIAL_SP17_CHECKPOINT=/tmp/nk233_dsrnn_model PYTHONPATH="$PWD/social_navigation_planner:/tmp/nk233_torch_cpu" PYTHONDONTWRITEBYTECODE=1 python3 /tmp/nk233_dsrnn_parity.py`
  exit 0. Script tạm nạp lớp SRNN và cấu hình của tác giả ở revision
  đã ghim, lấy action mean từ cùng trọng số. Với seed 233, so ba đầu vào
  qua ba bước recurrent, sai số tuyệt đối lớn nhất là `5.66e-07`.
- `bash -n scripts/run_simulation.sh`, `bash -n scripts/run_dynamic.sh`,
  `git diff --check`, Python AST parse và `git apply --check` trên thư mục
  phục dựng từ backup đều exit 0. Áp patch vào backup và so byte, khớp
  14/14 file. Phạm vi diff lấy từ manifest và `source.tar.gz` của NK233.

```bash
source /opt/ros/humble/setup.bash
SOCIAL_SP17_CHECKPOINT=/tmp/nk233_dsrnn_model \
PYTHONPATH="/tmp/nk233_torch_cpu:$PWD/social_navigation_planner:${PYTHONPATH:-}" \
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider \
  scripts/tests/test_social_papers_followup.py \
  scripts/tests/test_social_paper_controllers.py \
  scripts/tests/test_social_benchmark.py \
  social_navigation_planner/test/test_paper1_gwo_woa.py \
  social_navigation_planner/test/test_paper2_apf_mpc.py \
  social_navigation_planner/test/test_paper_behavior.py \
  social_navigation_planner/test/test_comparison_methods.py \
  social_navigation_planner/test/test_paper_replacements.py \
  social_navigation_planner/test/test_comparison_adapter.py \
  social_navigation_planner/test/test_independent_papers.py
```

Chưa chạy colcon build, launch Gazebo hay benchmark trên bản ghi mới.
Lượt này chưa tạo replay.

## Hạn chế và phần còn lại

- Tổng cộng 9/26 ứng viên controller đã có mã runtime. Các mã còn thiếu
  adapter/policy kiểm chứng là `sp06`, `sp11`–`sp16`, `sp18`–`sp22`,
  `sp24`, `sp26`–`sp29`. `sp03`, `sp05`, `sp10` và `sp30` là tài liệu
  tổng quan hoặc đánh giá. Bộ đo offline #30 tiếp tục đọc cùng replay.
- `sp15` đã xác định checkpoint MIT dạng pickle cũ. `sp18` cần cặp policy và
  predictor GST tương ứng. `sp19` cần kiểm tra các archive của tác giả.
  `sp28` có poster thiếu đặc tả chạy. `sp29` cần nguồn đúng cho robot mặt đất.
- Thực tế có thể dừng do quét thiếu người, vùng keepout kín hoặc tập vận
  tốc rời rạc hết phương án. Hiệu năng RTF, mức an toàn và ưu thế so với
  baseline còn cần so nhiều lượt cùng map, điều kiện ban đầu, seed và goal.
  Dùng lệnh mục 3C của README và bộ đo #30 sau khi có replay.
