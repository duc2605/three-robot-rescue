# Bàn giao NK241

- **ID và thời gian** NK241 — 29/11/2026 15:34:48 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_153205_941403_nk241_algorithm_recording_names`.
- **Patch** `docs/evidence/handoff/NK241_algorithm_recording_names.patch`.
- **SHA-256** `96b4d57fc2bb9387243b20d0d5a73ed1ffc0adec680324920cf531a919c60789`.

## Yêu cầu và nguyên nhân

Đặt tên thư mục bản ghi sau khi lượt Né kết thúc theo thuật toán và
đích đã chọn. Hàm hoàn tất tên trước đây lấy nhãn từ mã
`scene.json.escape_mode` và chỉ gắn nhãn cho hai preset mới. Mã Né vẫn
được lưu trong metadata. Dùng `Astar` và `RRTstar` để thao tác với thư
mục trong shell mà tên không chứa dấu `*`.

## File đã sửa

| File | Dòng sau sửa | Thay đổi |
|---|---|---|
| `scripts/recording_names.py` | 9–22, 82–96 | Ánh xạ `ne1`–`ne12` sang tên thuật toán. Đọc `benchmark_goal.preset` để thêm `Goal`, `Goal1` hoặc `Goal2`. Giữ ngày, giờ bắt đầu thật và thời lượng mô phỏng. |
| `scripts/tests/test_recording_names.py` | 43–56 | Hồi quy cho cả ba đích, chọn tay, alias của viewer và metadata. |
| `README.md` | 970–976 | Cú pháp tên thư mục và ví dụ Né 1, Né 2. |
| `README_NHAT_KY_DU_AN.md` | 11–19, 11664–11676 | Cập nhật bàn giao hiện hành và nhật ký NK241. |

Ba tệp bàn giao gồm báo cáo này, `LATEST.md` và patch được tạo riêng.
Báo cáo tiến độ kỹ thuật giữ nguyên vì đây là đổi quy ước tên.
Không thay topic, tham số ROS, tọa độ goal, thuật toán hay định dạng
`scene.json`. Quyền của bốn tệp khớp snapshot.

## Kiểm tra và phần còn mở

- `python3 scripts/create_backup.py --reason nk241_algorithm_recording_names`
  đã tạo snapshot. `python3 scripts/create_backup.py --verify backups/20261129_153205_941403_nk241_algorithm_recording_names`
  exit 0, xác minh 1271 tệp.
- `python3 -` kiểm AST của hai tệp Python vừa sửa và đối chiếu 12 mã Né,
  tên hợp lệ, cùng ba preset trong `escape_methods.py`, exit 0.
- `python3 /tmp/nk241/make_patch.py` exit 0. Kiểm SHA-256 nguồn từ manifest,
  `git apply --check --whitespace=error` và áp patch trong thư mục tạm.
  Kết quả khớp byte của cả bốn tệp với workspace.
- Chưa chạy pytest, colcon hay Gazebo. Chưa có bản ghi thực nghiệm mới.
  Lượt sau có thể kiểm tên Terminal in ra khi hoàn tất
  `bash scripts/run_simulation.sh ne2 --auto-goal goal2`.
