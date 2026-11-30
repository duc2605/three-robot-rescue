# Bàn giao NK247

- **ID và thời gian** NK247 — 29/11/2026 19:51:10 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_194948_074216_nk247_readme_ne0_ne12_commands`.
- **Patch** `docs/evidence/handoff/NK247_readme_ne0_ne12_commands.patch`.
- **SHA-256 patch** `2babe32e66cf4121461840623a1154e9abb52965c5e26d478cd80c414119d074`.

## Yêu cầu và nội dung

Đưa hướng dẫn build, chạy Né 0 và đổi sang bộ né khác vào README tổng.
Trước đó mục 3A.4 liệt kê đầy đủ chế độ cho map hành lang, còn ví dụ
tuyến cố định map động chỉ có Né 0 và Né 1. Mục này giờ có khối
build và chạy ngay Né 0, cộng một dòng lệnh cho mỗi mã `ne0` đến
`ne12`. Các dòng dùng cùng `--fixed-route goal dynamic`. Người dùng
chọn một dòng sau khi lượt trước hoàn tất ghi dữ liệu.

## Tệp đã sửa

| Tệp | Dòng | Nội dung |
|---|---|---|
| `README.md` | 65, 74, 915–975, 1062–1075 | Thêm liên kết từ map động và mục lục. Viết khối build và chạy Né 0, 13 lệnh so trên cùng tuyến, hướng dẫn dừng và mở bản ghi. Đổi vị trí hướng dẫn map hành lang xuống dưới. |
| `README_NHAT_KY_DU_AN.md` | 11–23, 11812–11820 | Cập nhật bàn giao hiện hành và thêm nhật ký NK247. |

Các tệp `NK247_readme_ne0_ne12_commands.md`,
`NK247_readme_ne0_ne12_commands.patch` và `LATEST.md` được bàn giao
riêng. Báo cáo tiến độ giữ nguyên nội dung kỹ thuật.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk247_readme_ne0_ne12_commands`
  và `python3 scripts/create_backup.py --verify <snapshot>` exit 0.
  Xác minh manifest và SHA-256 của 1288 tệp.
- `python3 -` chạy kiểm tài liệu, exit 0. Kiểm liên kết đề mục, ba khối
  shell bằng `bash -n`, đủ 13 lệnh dùng cùng map/goal, và đối chiếu
  mã chế độ, tọa độ, mốc thời gian gửi goal với `escape_methods.py`.
  SHA-256 của báo cáo tiến độ khớp snapshot.
- `python3 /tmp/nk247_patch.py` exit 0. Đọc hai tệp gốc từ archive,
  xác minh hash theo manifest, chạy `git apply --check --whitespace=error`
  rồi áp patch và đối chiếu với hai tệp đã sửa.
- Chưa chạy build, pytest hoặc Gazebo trong lượt sửa tài liệu. Chưa tạo
  bản ghi mới.

## Việc còn mở

Để kiểm Né 0, chạy khối build ở mục 3A.4 rồi chọn từng dòng ở các lượt
sau. Kết quả mô phỏng và đánh giá hiệu quả đã nêu trong bàn giao NK246
vẫn chờ kiểm chứng.
