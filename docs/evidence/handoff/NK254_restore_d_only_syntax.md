# Bàn giao NK254

- **ID và thời gian** NK254 — 30/11/2026 11:49:05 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_114829_965765_nk254_restore_d_only_syntax`.
- **Patch** `docs/evidence/handoff/NK254_restore_d_only_syntax.patch`.
- **SHA-256 patch** `e487d1c78b4aaf5eb55e94505e28a50e1c72c2e5a72920ba0b47595573b3a49e`.

## Yêu cầu và thay đổi

Cú pháp D riêng đã có trong runner, nhưng bị lược khỏi phần chạy nhanh.
`README.md` dòng 81–87 thêm Cú pháp 3 `db mapc goald` cho `map2` và
`map3`, dùng Né 0 chung. `README_NHAT_KY_DU_AN.md` dòng 16–17 và mục
NK254 cập nhật thông tin bàn giao. Báo cáo tiến độ giữ nguyên.

## Kiểm tra

- `python3 scripts/create_backup.py --reason nk254_restore_d_only_syntax`
  và `--verify` exit 0, SHA-256 khớp 1198 tệp.
- Kiểm khối lệnh bằng `bash -n`, đối chiếu tham số với runner và mặc định
  Né 0. `git diff --check` và `python3 /tmp/nk254_patch.py` exit 0.
  Patch áp thử lên archive và đối chiếu khớp hai tệp.
- Chưa chạy build, pytest hoặc Gazebo.
