# Bàn giao NK236

- **ID và thời gian** NK236 — 29/11/2026 13:06:55 +0700, Asia/Ho_Chi_Minh.
- **Backup đầu lượt** `backups/20261129_125729_975734_nk236_lot5_resolve_pending`.
- **Patch** `docs/evidence/handoff/NK236_lot5_resolve_pending.patch`.

## Yêu cầu và kết quả kỹ thuật

Lô 5 rà soát lại nguồn/cấp phép cho các mục đang chờ. Người dùng yêu cầu
bỏ qua tích hợp khi thiếu điều kiện, ghi trạng thái theo mã, chạy bốn
file pytest chỉ định và đưa lệnh để họ tự chạy từng bài có sẵn.
Tám mã RL dưới đây có `implementation_status=permanently_blocked`
và `runtime_enabled=False` theo lần xác minh ngày 29/11/2026.
Điều kiện chặn nằm trong `notes` và thông báo runner.

| Mã | Nguồn đã xác nhận và lý do bỏ qua tích hợp |
|---|---|
| `sp06` | IEEE RA-L 9(1), 143–150, 2024, DOI đăng ký năm 2023. Đã rà bài tác giả, trang phát hành và tìm GitHub theo tên SRL-ORCA. Chưa xác minh được checkpoint đúng bài/giấy phép. [DOI IEEE](https://doi.org/10.1109/LRA.2023.3331621), [bản tác giả](https://arxiv.org/abs/2306.10477) |
| `sp11` | ICRA 2024. Trang Purdue có bài và demo. Kho NaviSTAR cùng nhóm dẫn SAMARL như công trình liên quan và công bố trọng số riêng của NaviSTAR. Chưa xác minh checkpoint SAMARL MAPPO và giấy phép. [DOI IEEE](https://doi.org/10.1109/ICRA57147.2024.10611322), [SAMARL](https://sites.google.com/view/samarl), [kho NaviSTAR](https://github.com/SMARTlab-Purdue/SAN-NaviSTAR) |
| `sp12` | ICRA 2025, DOI `10.1109/ICRA55743.2025.11128092` khớp title Hyper-SAMARL qua Crossref và IEEE. Trang tác giả có mô tả/thí nghiệm, chưa có checkpoint cấp phép qua các nguồn đã kiểm. [DOI IEEE](https://doi.org/10.1109/ICRA55743.2025.11128092), [Hyper-SAMARL](https://sites.google.com/view/hyper-samarl) |
| `sp13` | Poster NAVER xác nhận tên và tác giả. Báo cáo Inria ghi nộp main-track đang xét và danh mục tác giả xác nhận bài liên quan tại workshop LoWi 2026. Chưa xác minh chấp nhận main-track hay mã/model/giấy phép đúng bài. [Inria](https://prod-rex-app.inria.fr/report/2025/chroma/index.html), [poster](https://europe.naverlabs.com/updates/ai4roboticsworkshop/), [ấn phẩm tác giả](https://takieddinesoualhi.github.io/publications/) |
| `sp20` | Fan, Long, Liu và Pan, IJRR 39(7), 856–892, 2020. DOI `10.1177/0278364920916531`. Kho Acmece ở `c7cb9337` có file stage nhưng README dẫn công trình khác của Long et al. và kho thiếu giấy phép. Chưa xác minh bộ trọng số tương ứng bản IJRR. [Bài IJRR](https://doi.org/10.1177/0278364920916531), [Hybrid-MRCA](https://sites.google.com/view/hybridmrca), [kho Acmece](https://github.com/Acmece/rl-collision-avoidance) |
| `sp22` | Nhánh public duy nhất `main` vẫn ở `b9f2a5ddbe89bb6d206ebcf136bf96820de59751`. Ba actor vẫn là tệp đã ghim. API License trả 404. Cây nguồn/README không có điều khoản sử dụng. Danh sách release, issue và bình luận commit rỗng. [Kho CEMRRL](https://github.com/czxhunzi/CEMRRL) |
| `sp24` | MRRD được xác nhận IROS 2026 qua Crossref. Mã MMD được dẫn trong mục V, MRRD mô tả huấn luyện diffusion riêng trên ETH. Tra theo tiêu đề và tên tác giả chưa xác minh repo/checkpoint công khai có giấy phép. [DOI IEEE](https://doi.org/10.1109/IROS61738.2026.11776311), [bản tác giả](https://arxiv.org/html/2607.09911v1) |
| `sp27` | RA-L 2025. Nhánh public duy nhất `master` vẫn ở `29ae506bf11363f595d2bb1fb9b79aec8d55787d`. API License trả 404, cây nguồn, README, release và issue đã kiểm không có model hoặc quyền sử dụng được công bố. [DOI IEEE](https://doi.org/10.1109/LRA.2025.3546106), [kho DR-MPC](https://github.com/James-R-Han/DR-MPC) |
| `sp29` | Tra tiêu đề nguyên văn và biến thể cho robot mặt đất qua Crossref, arXiv và tìm kiếm nhà xuất bản. Nguồn gần nhất nói về UAV. Giữ `blocked_exact_source_not_found` và trường tác giả/DOI của mục này để trống. Không tạo controller hay công thức từ nghiên cứu UAV. [Nguồn UAV liên quan](https://arxiv.org/abs/2409.01768) |

Các truy vấn GitHub API search cho một số tên trả 403 giới hạn tần suất.
Đã rà bổ sung bằng tìm kiếm GitHub qua chỉ mục web, bài xuất bản và các
trang chính thức của nhóm tác giả. Kết quả ở đây giới hạn theo các nguồn
đã kiểm. Namespace hiện có **27 mục, 13 mã runtime**. Các dòng chạy đủ
13 mã ở README mục 3C.3.

## File thay đổi

| File | Dòng sau sửa hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 60–66, 1228–1300 | Thêm mục 3C.3 với khối build/source/tải model, rồi 13 lệnh chạy độc lập cùng map động. |
| `README_BAO_CAO_TIEN_DO.md` | 8833–8847 | Ghi bằng chứng kiểm suy luận offline Lô 4 với checkpoint thật và phạm vi. |
| `README_NHAT_KY_DU_AN.md` | 8–26, 11514–11539 | Bàn giao đầu nhật ký và mục NK236. |
| `docs/references/SOCIAL_PAPER_CATALOG.md` | 11–40, 45–51 | Cập nhật nguồn, DOI, venue đã xác nhận và lý do bỏ qua. |
| `scripts/tests/test_social_benchmark.py` | 98–115 | Kiểm 8 mã `permanently_blocked` có ngày/lý do và sp29 chặn riêng, không gán DOI UAV. |
| `social_navigation_planner/social_navigation_planner/social_benchmark/catalog.py` | Hunk 89, 148, 356, 412, 433, 458, 494, 527 | Ghi kết quả tìm nguồn cho chín mã, DOI, tác giả và trạng thái. Không đổi controller, topic hay tham số ROS. |

Ba file bàn giao nằm ngoài patch. Không có đổi quyền, symlink, checkpoint
hoặc bản ghi trong diff. Các file Paper1–8 ngoài phạm vi patch.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --verify backups/20261129_125729_975734_nk236_lot5_resolve_pending`
  exit 0, verify **1256 file** trong archive và manifest.
- Lệnh từ người dùng được tách dòng sau `source` để đặt đúng env cho tiến
  trình pytest. Chạy hai lần với cùng bốn file.

| Lượt | Pass | Fail | Skip | Exit code | Bằng chứng |
|---|---:|---:|---:|---:|---|
| Đúng env yêu cầu, workspace trên `PYTHONPATH` | 29 | 0 | 3 | 0 | `29 passed, 3 skipped in 0.18s`. Môi trường này không import được torch, bỏ qua ca dùng model. Log tạm `/tmp/nk236/pytest_requested.log`. |
| Cùng danh sách, thêm PyTorch CPU và checkpoint đã xác minh cho `sp17`, `sp19`, `sp21` | 32 | 0 | 0 | 0 | `32 passed in 1.15s`. Có đủ ca inference. Log tạm `/tmp/nk236/pytest_checkpoint.log`. |

```bash
source /opt/ros/humble/setup.bash
PYTHONPATH="$PWD/social_navigation_planner:${PYTHONPATH:-}" \
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider \
  scripts/tests/test_social_papers_batch4.py \
  scripts/tests/test_social_papers_followup.py \
  scripts/tests/test_social_paper_controllers.py \
  scripts/tests/test_social_benchmark.py
```

Lượt có model dùng cùng lệnh với PyTorch 2.8.0+cpu từ
`/tmp/nk233_torch_cpu` trên `PYTHONPATH` và ba biến:

- `SOCIAL_SP17_CHECKPOINT=/tmp/nk233_dsrnn_model`
- `SOCIAL_SP19_CHECKPOINT=/tmp/nk235/height_237800.pt`
- `SOCIAL_SP21_CHECKPOINT=/tmp/nk235/sp21/pre_train_check_point_1000.pt`

Lệnh chính thức để lại cho người dùng tải và dùng model ở README mục 3C.3.
AST parse Python, khớp 13 ID runtime với README, `bash -n` hai khối Bash
và `git diff --check` exit 0. Phục dựng file từ `source.tar.gz`, xác
minh theo manifest, `git apply --check`, áp patch rồi so byte đúng 6/6 file.

## Phần còn lại

Chưa chạy colcon, Gazebo hoặc benchmark. Có thể dùng README mục 3C.3
để chạy 13 mã rồi dùng bộ đo #30 trên bản ghi. Giữ các mã bị chặn làm
tham chiếu và chỉ xét tích hợp lại nếu có nguồn hoặc quyền sử dụng mới.
