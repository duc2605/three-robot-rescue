# Bàn giao NK235

- **ID và thời gian** NK235 — 29/11/2026 12:54:07 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_124351_113913_nk235_prune_and_extend_social_papers`.
- **Patch** `docs/evidence/handoff/NK235_prune_and_extend_social_papers.patch`.

## Yêu cầu và thay đổi kỹ thuật

Người dùng yêu cầu bỏ các mục xếp thấp và tiếp tục triển khai những mục
còn thiếu. Theo lần đánh giá trước, ba mục này là `sp09`, `sp26`, `sp28`.
Đã bỏ khỏi danh mục đang dùng. sp09 cũng được loại khỏi controller, runner
từ chối theo catalog, test và hướng dẫn chạy. Giữ mã gốc của các mục còn
lại và giữ danh sách gốc như tài liệu lịch sử để truy nguồn bản ghi.

- **sp19 HEIGHT**. Ghim mã MIT rev `65451bcdd1f3fbebaf6e96a0de73aaa56d74ca05`,
  nhận checkpoint random-env `237800.pt` ở kho model công khai của tác giả.
  Nhận `/robotN/scan` theo timestamp và TF đã được adapter chấp nhận, bin 180
  hướng trong base frame, ghép tối đa 11 người do camera định vị. Giữ GRU
  riêng của từng robot. Chín action gốc là các mức thay đổi vận tốc tịnh
  tiến và yaw, được áp vào vận tốc đo rồi chặn theo giới hạn xe omni.
  Dùng đích cục bộ của A* thay cho đích môi trường huấn luyện. Raw scan
  Gazebo có thể chứa phản xạ người. [Kho tác giả](https://github.com/Shuijing725/CrowdNav_HEIGHT)
- **sp21 RL-RVO**. Ghim mã MIT rev `8f3c34c943e3b9d55fae8955d62ee5497805742b`,
  tải state dict mà script test upstream dùng mặc định. Xây 6 đặc trưng xe
  và tới 5 hình nón 8 đặc trưng, tính RVO cho xe đồng đội di chuyển và VO
  cho người/cụm LiDAR. Actor biGRU chọn giá trị trung bình, áp giới hạn XY.
  Track LiDAR dạng cụm thay thế biểu diễn chướng ngại gốc. [Kho tác giả](https://github.com/hanruihua/rl_rvo_nav)
- **sp22 CEMRRL**. Ghim rev `b9f2a5ddbe89bb6d206ebcf136bf96820de59751`.
  Đã xác minh byte theo blob và tensor của cả ba actor. Cây nguồn không có
  giấy phép công bố rõ, nên giữ chế độ tắt. [Kho tác giả](https://github.com/czxhunzi/CEMRRL)
- **sp27 DR-MPC**. Ghim rev `29ae506bf11363f595d2bb1fb9b79aec8d55787d`.
  Đã tìm thấy triển khai từ tác giả. Cây nguồn đã kiểm thiếu trọng số huấn
  luyện và giấy phép rõ, nên giữ chế độ tắt. [Kho tác giả](https://github.com/James-R-Han/DR-MPC)

## File thay đổi

| File | Dòng sau sửa hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 59–65, 969–1001, 1039–1045, 1160–1234, 1435–1443 | Bỏ lệnh sp09, cập nhật danh mục và thêm hướng dẫn riêng sp19, sp21 và pytest. |
| `README_BAO_CAO_TIEN_DO.md` | 8820–8835 | So sánh đóng góp kỹ thuật của HEIGHT và RL-RVO, nêu giới hạn kiểm chứng. |
| `README_NHAT_KY_DU_AN.md` | 8–24, 11481–11504 | Bàn giao đầu file và nhật ký NK235. |
| `docs/references/30_social_multi_robot_papers.md` | 1–5 | Chỉ danh mục gốc dùng đối chiếu và trỏ sang danh mục hiện hành. |
| `docs/references/HEIGHT_LICENSE.txt`, `docs/references/RVO_RL_LICENSE.txt` | 1–21 mỗi file | Giấy phép MIT của hai nguồn triển khai. |
| `docs/references/SOCIAL_PAPER_CATALOG.md` | 1–6, 14–19, 23–36, 41–52 | Danh mục 27 mục và trạng thái từng mã sau khi xác minh. |
| `scripts/run_dynamic.sh` | 85–96, 172–190, 210–217 | Kiểm SHA và có thể nạp checkpoint trước khi chạy, ghi thông tin model vào diagnostics và scene. |
| `scripts/tests/test_social_benchmark.py` | 90–106 | Kiểm danh mục giữ ID gốc và từ chối ba mã bị loại. |
| `scripts/tests/test_social_papers_batch4.py` | 1–64 | Ca số học bin scan, khung người, VO và hai ca model thật. |
| `scripts/tests/test_social_papers_followup.py` | 1–20, hunk cũ 32–60 | Bỏ fixture và hai ca của Companion. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py` | 1–4, hunk 128, 315, 356, 379, 455, 465 | Loại ba mã, bật hai adapter, ghim SHA và trạng thái giấy phép của các nguồn mới. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/controllers.py` | 27–35 | Thêm dữ liệu ray LiDAR và tốc độ yaw tùy chọn vào `State`. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/coordination.py` | 1–12, hunk cũ 54–119 | Gỡ Companion và import chỉ dùng bởi Companion. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/height.py` | 1–134 | Tải checkpoint, chuẩn hóa đầu vào LiDAR/người, attention + CNN + GRU, đổi action sang lệnh vận tốc. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/rvo_rl.py` | 1–118 | Bộ đặc trưng VO/RVO, actor biGRU, chuyển về vận tốc omni đã giới hạn. |
| `social_navigation_planner/social_navigation_planner/paper_experiment_node.py` | 156–162 | Trả transform scan đã chấp nhận. Callback trước đây bỏ qua giá trị trả về. |
| `social_navigation_planner/social_navigation_planner/social_paper_node.py` | 9–23, 40–92, 191–198, 227–252 | Bỏ sp09, tạo sp19/sp21, gom ray scan của sp19, đưa yaw đo và giữ lệnh quay do sp19 chọn. Topic xuất vẫn là `/robotN/cmd_vel`. |

Model chỉ được đọc ngoài repo. Ba file bàn giao được liệt kê riêng và
được loại khỏi diff. Patch có 18 file. Không thay quyền hay symlink.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk235_prune_and_extend_social_papers`
  và `python3 scripts/create_backup.py --verify backups/20261129_124351_113913_nk235_prune_and_extend_social_papers`
  exit 0. Xác minh 1249 file.
- Tải public archive HEIGHT qua `curl --fail --location`, dùng `unzip -l`,
  `unzip -p` và `sha256sum`. SHA archive
  `61e6524a072c1a7e57903e7b01a49e25f6c6dbb6637bac7df3c0cd330cbb878e`.
  SHA của `237800.pt`
  `0687b60d8d4034274dc9810eeb80a311fbbd8b0ce5c3693b70dbea56adfdb473`.
- Đối chiếu blob GitHub cho checkpoint RL-RVO và ba actor CEMRRL. SHA
  RL-RVO `6cd4f586878a51218f1630def892357ad40126fd675b2b093dd03b830edd0268`.
  SHA ba actor có trong catalog. Đọc cấu trúc tensor bằng
  `torch.load(map_location='cpu', weights_only=True)` thành công cho cả
  năm model sử dụng/ghi nhận. Tệp pickle toàn mạng `pre_train.pt` của
  RL-RVO bị từ chối. Adapter dùng `pre_train_check_point_1000.pt`.
- `bash -n scripts/run_dynamic.sh`, `bash -n` cho ba khối lệnh mới,
  `git diff --check` và AST parse Python exit 0. Kiểm catalog tĩnh gồm
  27 mục, 13 backend và không còn ba ID đã loại. Phục dựng tập file từ
  archive, `git apply --check` rồi áp patch và so byte đúng 18/18 file.
- Chưa chạy pytest, suy luận đầu-cuối qua adapter, colcon hoặc Gazebo
  trong lượt này. Các ca model thật thuộc bộ pytest ở README 3C.2.

## Phần còn lại

- Các mã cần hoàn thiện tiếp gồm `sp06`, `sp11`–`sp14`, `sp20`,
  `sp22`, `sp24`, `sp27`, `sp29`. `sp14` có adapter offline.
  `sp22` có ba actor nhưng còn vướng quyền sử dụng. `sp20` cần phân biệt
  checkpoint của nghiên cứu liên quan với đúng phiên bản bài đã chọn.
  `sp29` cần xác định đúng nguồn cho robot mặt đất.
- Đầu tiên kiểm inference hai adapter mới bằng pytest với checkpoint đã
  ghim. Sau đó đo trên cùng map/goal với hệ chính, chú ý thời gian đứng
  chờ, khoảng cách người và follower về đội hình.
