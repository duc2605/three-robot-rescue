# Bàn giao NK252

- **ID và thời gian** NK252 — 30/11/2026 11:31:07 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_112945_127704_nk252_goal0_and_single_run_syntax`.
- **Patch** `docs/evidence/handoff/NK252_goal0_and_single_run_syntax.patch`.
- **SHA-256 patch** `8e513c71101e7ec1594046351e59bc5847f0a1c2cba203acb564d4005deda372`.

## Yêu cầu và thay đổi

Ghi một dòng cú pháp `bash scripts/run_simulation.sh nea-db-mapc-goald`
và bảng chú thích các số. Đổi tên đích mặc định trong CLI thành
`goal0`. Runner quy đổi `goal0` về ID nội bộ `goal` để tái sử dụng
đúng tọa độ, tuyến và metadata cũ. Hai mã `goal1`, `goal2` giữ giá trị
tương ứng. Lệnh với tên kỹ thuật `goal` vẫn được chấp nhận.

| Tệp | Dòng | Nội dung |
|---|---|---|
| `README.md` | 83–102, 876–877 | Một mẫu lệnh, bảng tham số, cột `goal0`, lược ví dụ lặp lại. |
| `scripts/run_simulation.sh` | 18–75 | Nhận và chuẩn hóa `goal0` trong tổ hợp, Né riêng và D riêng. |
| `README_NHAT_KY_DU_AN.md` | 24–25, 11898–11906 | Cập nhật bàn giao và nhật ký NK252. |

Báo cáo tiến độ giữ nguyên vì thay đổi chỉ thuộc cú pháp chạy. LATEST,
báo cáo này và patch được lưu ngoài diff.

## Kiểm tra thực tế

- Script backup và `--verify` exit 0, SHA-256 khớp 1304 tệp.
- `bash -n scripts/run_simulation.sh` và kiểm cú pháp hai khối README
  exit 0. Kiểm biểu thức lệnh với mọi mã hỗ trợ trên bốn map,
  `goal0`–`goal2` và ID cũ, loại `goal3` và `goal10`.
- `git diff --check` và `python3 /tmp/nk252_patch.py` exit 0.
  Patch áp được lên archive và khớp byte cả ba tệp.
- Chưa chạy build, pytest hoặc Gazebo.
