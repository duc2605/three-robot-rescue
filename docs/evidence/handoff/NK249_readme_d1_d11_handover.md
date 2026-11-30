# Bàn giao NK249

- **ID và thời gian** NK249 — 30/11/2026 10:52:06 +0700, Asia/Ho_Chi_Minh.
- **Backup gốc của patch** `backups/20261130_104717_115798_nk249_readme_d1_d11_handover`.
- **Backup trước khi mở rộng runner** `backups/20261130_104936_035836_nk249_before_combined_run_selector`.
- **Patch** `docs/evidence/handoff/NK249_readme_d1_d11_handover.patch`.
- **SHA-256 patch** `89d3f6b0118874730f90fae5518f53982fc7006fb2dfd5409d787e471138d55d`.

## Yêu cầu và thay đổi

Tập trung hướng dẫn chạy Né, D, map, goal và xem bản ghi để người
nhận có thể thực hiện đối chứng. Sau khi chọn được một cặp tốt, người
dùng muốn chạy lại bằng mã duy nhất dạng `neN-dN-map-goal`.

Runner của các lượt D trước đây gán mặc định Né 0. Chế độ tổ hợp chuyển
mã Né độc lập cùng mã D, map và goal. Bốn map `dynamic`, `static`,
`walkers` và `conversations` dùng chung ba mã goal có sẵn. Bộ D được
dùng để lập tuyến trực tiếp trong lượt ghép. Runner truyền
`fixed_escape_route:=off` để giữ phép đo của bộ D. Biểu thức chọn lệnh
nhận Né 0–12 và D1–D11. D0 vẫn chờ kết quả đối chứng.

## Tệp thay đổi

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 58, 69–177, 1351–1361 | Thêm phần tra cứu từ đầu README, lệnh build/source, sáu map, điều kiện dùng Né/D, 12 tọa độ goal, cú pháp tổ hợp và viewer. Bổ sung thông tin bàn giao kết quả D1–D11. |
| `README_NHAT_KY_DU_AN.md` | 16–25, 11855–11868 | Hướng dẫn nhận bàn giao và mục lịch sử NK249. |
| `README_BAO_CAO_TIEN_DO.md` | 8986–8990 | Ghi khả năng đối chứng một cặp Né–D trong cùng lượt và trạng thái chưa chạy mô phỏng. |
| `scripts/run_simulation.sh` | 5, 9–24, 45 | Nhận `neN-dN-map-goal`. Phân tích bốn trường, kiểm map/goal và chặn D0 chưa triển khai. |
| `scripts/run_dynamic.sh` | 20, 37–80, 205–212, 273–275, 371–373 | Nhận mã Né tùy chọn trong nhánh `--global-route`. Dùng registry để lấy backend, chuyển mode, giữ launch động thích hợp, lưu `combined_route` trong `scene.json` và `diagnostics_config.json`. Lệnh D riêng mặc định Né 0. |
| `social_navigation_sim/launch/social_dynamic.launch.py` | 13 | Khai báo và truyền `global_route_mode` cho launch điều hướng dùng chung. |
| `scripts/recording_names.py` | 95–98 | Tên bản ghi tổ hợp có cả hai mã, ví dụ `Conversations_NE7-D3-ADStar_Goal2_...`. |
| `scripts/tests/test_recording_names.py` | 7, 63–74 | Thêm ca tên lượt D riêng và lượt tổ hợp. |

Các tệp báo cáo bàn giao, LATEST và patch được liệt kê riêng ngoài diff.
Patch chỉ lấy thay đổi từ backup đầu lượt. Tất cả 8 tệp là văn bản.

## Kiểm tra thực tế

- Hai lần `python3 scripts/create_backup.py --reason ...` và hai lần
  `python3 scripts/create_backup.py --verify <snapshot>` exit 0. Mỗi
  snapshot có manifest và SHA-256 khớp 1298 tệp.
- `python3 /tmp/nk249_check.py` exit 0. Kiểm Bash cho hai wrapper và sáu
  khối lệnh README, AST cho sáu đoạn Python trong runner và ba tệp Python
  đã sửa. Đối chiếu 12 tọa độ/tuyến cố định và 1716 tổ hợp hợp lệ của
  bộ phân tích lệnh với registry. Kiểm các ca map, goal, mã ngoài miền.
- `git diff --check` và `python3 /tmp/nk249_patch.py` exit 0. Lấy bản
  gốc từ archive, kiểm theo manifest, chạy
  `git apply --check --whitespace=error` rồi áp vào thư mục tạm.
  Kết quả khớp byte với cả 8 tệp hiện tại.
- Chưa build, chạy pytest hoặc mô phỏng. Chưa sinh bản ghi tổ hợp.

## Việc còn mở

Chạy các bộ riêng để chọn cặp theo tiêu chí đã thống nhất rồi dùng lệnh
tổ hợp, chẳng hạn `bash scripts/run_simulation.sh ne7-d3-conversations-goal2`.
Quyết định D0 chờ minh chứng từ map tĩnh và map nhóm nói chuyện.
