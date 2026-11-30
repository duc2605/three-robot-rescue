# Bàn giao NK234

- **ID và thời gian** NK234 — 29/11/2026 12:38:48 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_122531_731950_nk234_rl_adapters_batch3`.
- **Patch** `docs/evidence/handoff/NK234_rl_adapters_batch3.patch`.

## Yêu cầu và kết quả kỹ thuật

Lô 3 cần tích hợp CADRL, SA-CADRL, SARL và AttnGraph trên giao diện ba
robot sẵn có, xác minh trọng số và chạy hồi quy offline. Kết quả có thêm
ba mã chạy được qua runner theo cấu hình bên dưới, nâng tổng lên 12 mã
runtime. `sp14` có adapter offline và thông báo lý do khi chọn runner.

| Mã | Nguồn, bằng chứng và cách triển khai |
|---|---|
| `sp14` | ChanganVR/CADRL revision `930381a5c250b1972df6ed387f132a9368517920`. Không có checkpoint, tag/release hoặc giấy phép trong nguồn kiểm tra. Có đặc trưng sau hành động 15 chiều, lấy min giá trị qua từng láng giềng, chọn lệnh đã kiểm biên. Test dùng evaluator hình học, không có weights. `runtime_enabled=False`. `SOCIAL_SP14_CHECKPOINT` là tên dành cho tương lai. [Nguồn CADRL](https://github.com/ChanganVR/CADRL) |
| `sp15` | Revision MIT ACL `903564097509e3fbdbbb850a3a89729a28377b81`, giấy phép MIT. `4_agents_policy_iter_1300.p` khớp blob và SHA `caa701f104a302de55f56375d634a4d0d204f96e9e612ab2de8f14bda37cbb27`. `torch.load(weights_only=True)` exit lỗi `UnpicklingError`. Runtime dùng đi phải khi gặp đối đầu, vượt trái khi cùng chiều, nhường luồng cắt ngang. Không đọc `SOCIAL_SP15_CHECKPOINT` trong runtime. [Bài báo](https://arxiv.org/abs/1703.08862), [MIT ACL](https://github.com/mit-acl/gym-collision-avoidance/tree/903564097509e3fbdbbb850a3a89729a28377b81) |
| `sp16` | CrowdNav MIT revision `20d678085c06831e658a65b9e20c8bb6f6ecdc10` có mạng SARL 13 đặc trưng. Kho gốc và release công khai đã xem không có checkpoint. Checkpoint holonomic `rl_model.pth` là bản curriculum + diverse từ repo MIT RAISE-Lab revision `8491d9c02eb7c802d7d0c3db0c4e350434998299`, SHA `d1a3da16736809bf3e0f90a5743630972d9f4ac3fa2c7ef2f833244eff1ac4b8`, env `SOCIAL_SP16_CHECKPOINT`. Dùng chung tensor chỉ đọc, đánh giá và chọn lệnh riêng ở mỗi robot. [CrowdNav](https://github.com/vita-epfl/CrowdNav), [RAISE-Lab](https://github.com/RAISE-Lab/soc-nav-training) |
| `sp18` | MIT AttnGraph revision `390773137be04ed14e27620dc5fd7c5e1a5b1f62`. Cặp non-rand gồm policy `41200.pt`, SHA `b829fbf511efcc95ff745e9ff9daa6c0ad5aacdf45f599127aec9990e3c52236` và GST `epoch_100.pt`, SHA `177b45cf913b55f1f30f75d3eb743722fc3dc653337225191d4e567ab90b444a`. Các biến là `SOCIAL_SP18_CHECKPOINT`, `SOCIAL_SP18_GST_CHECKPOINT`, `SOCIAL_SP18_SOURCE`. GST lấy mẫu lịch sử ảnh ở 4 Hz, dự báo 5 bước và gửi tọa độ người tương đối vào actor. Suy luận dùng GRU độc lập cho mỗi xe. [Nguồn AttnGraph](https://github.com/Shuijing725/CrowdNav_Prediction_AttnGraph/tree/390773137be04ed14e27620dc5fd7c5e1a5b1f62) |

Actor và value dùng `weights_only=True`. GST cũng dùng cơ chế này với
allowlist cục bộ cho hàm dựng scalar NumPy và lớp dtype float32/float64,
vì checkpoint tác giả lưu kèm thống kê huấn luyện. Đọc phần tensor
`model_state_dict`, không nạp optimizer. Cấu hình GST được chép theo các
giá trị xác minh trong args của tác giả, tránh giải tuần tự args pickle trong
runtime. Mã GST import từ checkout đã kiểm SHA từng file.

## File thay đổi

| File | Dòng sau sửa hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 62, 1042–1166 | Mục 3C.1 có điều kiện nguồn, lệnh riêng sp14/sp15/sp16/sp18 và pytest Lô 1–3. |
| `README_BAO_CAO_TIEN_DO.md` | 8803–8822 | So sánh kỹ thuật Lô 2–3 và giới hạn bằng chứng. |
| `README_NHAT_KY_DU_AN.md` | 8–26, 11444–11473 | Bàn giao hiện hành, NK234, snapshot, kiểm chứng và việc còn mở. |
| `docs/references/ATTNGRAPH_LICENSE.txt` | 1–21 | Giấy phép MIT dự án AttnGraph. |
| `docs/references/RAISE_SARL_LICENSE.txt` | 1–21 | Giấy phép MIT repo cung cấp checkpoint SARL. |
| `docs/references/SARL_LICENSE.txt` | 1–21 | Giấy phép MIT kiến trúc CrowdNav. |
| `docs/references/SOCIAL_PAPER_CATALOG.md` | 19–29, 45–53 | Cập nhật trạng thái bốn mã, phân biệt model gốc, model huấn luyện lại và luật. |
| `scripts/run_dynamic.sh` | 77–91, 166–181, 200–210 | Nạp thử SARL/AttnGraph trước tạo bản ghi, ghi hash nguồn và `policy_status`, `policy_checkpoints` trong `diagnostics_config.json`. Metadata catalog sẵn có trong `scene.json`. |
| `scripts/tests/test_social_benchmark.py` | 96–102 | Điều chỉnh tập mã bật thành 12. |
| `scripts/tests/test_social_papers_batch3.py` | 1–150 | 9 ca về bốn adapter, lỗi SHA, chặn runtime CADRL, luật xã hội, lấy mẫu capture, model SARL và cặp AttnGraph/GST thật. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/attngraph.py` | 1–261 | Nạp GST ghim, predictor, actor, resample/mask, trạng thái GRU, giới hạn lệnh. Mode `sp18_gst`, `sp18_policy_observing` và `sp18_hold`. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py` | 205–326, 524–529 | Pin nguồn, giấy phép, SHA, checkpoint env cho bốn mã và lý do chặn sp14. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/checkpoints.py` | 1–37 | Kiểm SHA trên cùng buffer được giải tuần tự tensor, nạp CPU. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/controllers.py` | 26–32 | `State.people_capture` tùy chọn, gồm stamp, track chưa ngoại suy và tuổi mẫu. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/crowd_value.py` | 1–144 | Đặc trưng CADRL/SARL, lượng giá attention SARL và tìm lệnh trong tập omni. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/social_norms.py` | 1–54 | Nhánh đối chứng luật sp15, chọn lệnh phối hợp an toàn qua kiểm tra rollout. |
| `social_navigation_planner/social_navigation_planner/social_paper_node.py` | 45–63, 211–219 | Tạo backend mới, cache tensor, chuyển lịch sử capture từ `/leader/people/poses`. Lệnh vẫn ra `/robotN/cmd_vel` qua adapter hiện có. |

Patch có 17 file, gồm 8 file mới và 9 file sửa. Model chỉ tải vào thư mục
tạm ngoài workspace. Patch không chứa model, dữ liệu chạy, symlink hay thay
đổi quyền. `LATEST.md`, báo cáo và patch được tạo riêng ngoài diff.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk234_rl_adapters_batch3` và
  `python3 scripts/create_backup.py --verify backups/20261129_122531_731950_nk234_rl_adapters_batch3`
  exit 0. Đã verify 1239 file theo manifest.
- Kiểm GitHub API cho cây nguồn ghim và release. Tải các model lịch sử /
  RL và file cấu hình bằng HTTPS vào `/tmp/nk234_sources`. Đối chiếu SHA-1
  blob với API rồi dùng `sha256sum` tính SHA-256, exit 0. Các hash có trong
  bảng và catalog. Đã trực tiếp thử đọc SA-CADRL bằng `weights_only=True`
  và quan sát lỗi giải tuần tự. Lần test GST đầu phát hiện dtype float32
  trong thống kê huấn luyện, đã thêm đúng kiểu vào allowlist.
- Pytest Lô 3 riêng exit 0, **9 đạt**. Sau đó chạy lệnh bên dưới với biến
  model ở `/tmp/nk234_sources/env.sh`, bao gồm checkpoint `sp17` từ NK233,
  trên PyTorch 2.8.0+cpu. Exit 0, **113 đạt, 0 skip**. Có hai cảnh báo
  SciPy cắt biến về biên trong test Paper2.
- `python3 /tmp/nk234_sources/compare_reference.py` exit 0 trong cùng env
  model. Seed 234. Đối chiếu `ValueNetwork` CrowdNav trên 7 trạng thái × 5
  láng giềng, sai khác tuyệt đối tối đa `2.38e-07`. Đối chiếu
  `selfAttn_merge_SRNN` tác giả qua 3 robot × 3 bước, với 1/4/20 slot hợp
  lệ, sai khác action mean tối đa `1.43e-06`. Phép so này dùng dữ liệu
  đặc trưng trực tiếp để kiểm mạng, không đo chuyển động Gazebo.
- Trích và chạy riêng đoạn Python preflight từ `scripts/run_dynamic.sh`.
  `sp14` exit 1 với lỗi catalog dự kiến. `sp15`, `sp16`, `sp17`,
  `sp18` exit 0. Có đặt biến legacy sp15 vào đường dẫn không tồn tại để
  kiểm chế độ luật. Cả năm khối Bash mới trong README parse được.
- `bash -n scripts/run_dynamic.sh`, `git diff --check`, Python AST parse,
  `git apply --check` và áp patch trong cây dựng từ backup exit 0. So byte
  sau khi áp patch khớp 17/17 file. Lệnh này chỉ xuất diff NK234.

```bash
source /opt/ros/humble/setup.bash
source /tmp/nk234_sources/env.sh
python3 -m pytest -q -p no:cacheprovider \
  scripts/tests/test_social_paper_controllers.py scripts/tests/test_social_papers_followup.py \
  scripts/tests/test_social_papers_batch3.py scripts/tests/test_social_benchmark.py \
  scripts/tests/test_recording_names.py \
  social_navigation_planner/test/test_paper1_gwo_woa.py \
  social_navigation_planner/test/test_paper2_apf_mpc.py \
  social_navigation_planner/test/test_paper_behavior.py \
  social_navigation_planner/test/test_comparison_methods.py \
  social_navigation_planner/test/test_paper_replacements.py \
  social_navigation_planner/test/test_comparison_adapter.py \
  social_navigation_planner/test/test_independent_papers.py
```

Các biến env cho người dùng lấy bản ghim nằm ở README mục 3C và 3C.1.
Chưa chạy `colcon build`, Gazebo hoặc benchmark. Chưa có bản ghi mô phỏng
mới.

## Hạn chế và bước tiếp theo

- `sp14` cần checkpoint hợp lệ và quyền sử dụng trước khi bật. `sp15` là
  đối chứng quy tắc rời rạc. Dùng `policy_status` để đọc đúng nhãn trong
  replay và khi làm bảng benchmark.
- `sp16` dùng trọng số huấn luyện lại. `sp18` bỏ dự báo ở track thiếu cặp
  mẫu gần nhất. Bộ phát hiện tạm mất mẫu hoặc biến động tần số camera có
  thể làm thay đổi phần trăm thời gian GST thực sự được dùng.
- Dùng mục 3C.1 để thử cùng map và goal, rồi phân tích bản ghi bằng bộ đo
  #30 trước khi kết luận về hành vi, điều hướng hoặc độ trễ.
