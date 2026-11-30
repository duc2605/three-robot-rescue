# Bàn giao NK242

- **ID và thời gian** NK242 — 29/11/2026 15:39:10 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_153716_643651_nk242_rename_previous_escape_recordings`.
- **Patch** `docs/evidence/handoff/NK242_rename_previous_escape_recordings.patch`.
- **SHA-256** `9b3373f85e94ab14a4af0ba1b58e8b010510785425f99fe24bf815705601c6be`.

## Yêu cầu và nguyên nhân

Áp dụng quy ước NK241 cho các lượt Né đã ghi xong. Sáu thư mục vẫn
mang tên `Dynamic_NeN`. Tất cả có đích tự động cũ (-6,010 m, 2,993 m)
trong `scene.json` và `goals.jsonl`. Năm bản có tọa độ nhưng thiếu tên
preset, nên nhãn `Goal` được suy từ tọa độ đích tự động đã lưu.

## File và thư mục thay đổi

| Tệp hoặc thư mục | Dòng hoặc trường | Thay đổi |
|---|---|---|
| `README_NHAT_KY_DU_AN.md` | 11–24, 11686–11697 | Bàn giao hiện hành và nhật ký NK242. |
| `recordings/` | Sáu thư mục | Đổi tên sang Astar, RRTstar, SIPP-IP, ST-RRT-Bidir hoặc T-MPC-Guidance, kèm Goal. Giữ hậu tố ngày, giờ, thời lượng. |
| Sáu tệp `scene.json` tương ứng | `recording_final_name` | Ghi tên thư mục mới. Giữ nội dung các trường khác. |
| `recordings/.recording_aliases/` | 12 tệp JSON, trường `name` | Cập nhật sáu alias tên tạm và thêm sáu alias tên cũ. |

Danh sách từng tên cũ và mới ở `recording_name_changes/rename_manifest.json`
bên trong backup. Thư mục đó giữ bản gốc của sáu scene và sáu alias trước
khi đổi. Dữ liệu bản ghi và metadata khôi phục nằm ngoài patch. Ba tệp
bàn giao được tạo riêng. Đây là thay đổi vận hành nên báo cáo tiến độ
kỹ thuật giữ nguyên. Mã nguồn và cấu hình chạy giữ nguyên.

## Kiểm tra và phần còn mở

- `python3 scripts/create_backup.py --reason nk242_rename_previous_escape_recordings`
  và `--verify` trên snapshot exit 0, 1273 tệp.
- `python3 /tmp/nk242/migrate_recordings.py` exit 0. Kiểm sáu lần đổi tên,
  inode của sáu `world_frames.jsonl` và phân giải thành công cả 12 alias
  theo hàm dùng bởi viewer.
- `python3 /tmp/nk242/make_patch.py` exit 0. Kiểm SHA-256 theo manifest,
  `git apply --check --whitespace=error`, áp patch trên bản tạm và so byte.
- Lượt Né 6 đang ghi khi thực hiện, vẫn do trình ghi hoàn tất. Bản ghi
  thời trước khi có mã Né giữ tên lịch sử. Chưa chạy pytest, build hoặc
  Gazebo.
