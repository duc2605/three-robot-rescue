# Bàn giao NK251

- **ID và thời gian** NK251 — 30/11/2026 11:24:46 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_112130_572418_nk251_readme_quick_run_and_catalog`.
- **Patch** `docs/evidence/handoff/NK251_readme_quick_run_and_catalog.patch`.
- **SHA-256 patch** `47adffb8cbc02d0ff8991e6caa39e9b414e255fdddfdc89eb8723f1a9b7f6de1`.

## Yêu cầu

Rút gọn đầu README thành ba phần gồm một khối build, hai lệnh chạy,
và bảng chú thích cú pháp, map/goal và thuật toán. Dùng mã số trực tiếp
trong lệnh để dễ sao chép. Mục 3A giữ các lệnh và chỉ dẫn đối chứng ngắn.

## Tệp thay đổi

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `README.md` | 69–139, 865–897 | Ba phần chạy nhanh ở đầu. Hai ví dụ là chạy Né riêng trên `map1` và chạy tổ hợp Né–D trên `map3`. Bảng chú thích có lệnh D riêng trên `map2`, 6 map, 13 mã Né, 11 mã D, tọa độ goal và trạng thái D0. Mục 3A rút từ 452 xuống 32 dòng dưới tiêu đề. |
| `README_NHAT_KY_DU_AN.md` | 22–23, 11886–11894 | Cập nhật liên kết và ghi lịch sử NK251. |

Báo cáo tiến độ giữ nguyên vì đây là biên tập hướng dẫn. LATEST, báo cáo
lượt và patch nằm riêng ngoài diff để tránh tự tham chiếu.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk251_readme_quick_run_and_catalog`
  và `python3 scripts/create_backup.py --verify <snapshot>` exit 0,
  manifest và SHA-256 khớp 1302 tệp.
- `python3 /tmp/nk251_check.py` exit 0. Dùng `bash -n` cho ba khối lệnh,
  đối chiếu bảng với mã Né và D, kiểm sáu mã map, liên kết từ mục 3A,
  và hash của runner cùng báo cáo tiến độ theo snapshot.
- `git diff --check` và `python3 /tmp/nk251_patch.py` exit 0. Diff áp được
  bằng `git apply --check --whitespace=error` lên hai tệp trong archive
  và kết quả khớp byte với workspace.
- Chưa chạy build, pytest hoặc Gazebo.

## Việc còn mở

Kết quả mô phỏng và đối chứng đang chờ các lượt chạy của người dùng.
