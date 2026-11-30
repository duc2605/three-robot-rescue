# Bàn giao NK250

- **ID và thời gian** NK250 — 30/11/2026 11:16:50 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261130_111445_194984_nk250_map_cli_aliases`.
- **Patch** `docs/evidence/handoff/NK250_map_cli_aliases.patch`.
- **SHA-256 patch** `c0a23da4b8bbc21b7a4283782e9163814c27217afdb6b65c352464b6b2fb31f4`.

## Yêu cầu và nội dung

Dùng mã map ngắn để gõ lệnh mở map, chạy riêng từng bộ và thử một tổ
hợp Né–D. Sáu mã lần lượt là `map1=dynamic`, `map2=static`,
`map3=conversations`, `map4=walkers`, `map5=corridor`, `map6=street`.

Runner chuẩn hóa mã về tên map kỹ thuật trước khi gọi runner nội bộ.
Cú pháp cũ bằng tên kỹ thuật vẫn dùng được. Lệnh D riêng nhận
`map2`–`map3`. Né có goal tự động và lệnh tổ hợp nhận
`map1`–`map4`. Mã chỉ có `neN` tiếp tục mở hành lang và chờ chọn
goal trong RViz. Metadata bản ghi tiếp tục lưu tên world kỹ thuật.

## Tệp đã sửa

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `scripts/run_simulation.sh` | 6–29, 32, 40–50, 63 | Một bảng quy đổi mã map. Áp dụng cho mã độc lập, tham số Né/D và trường map của cú pháp tổ hợp. |
| `README.md` | 89–159; các khối map và đối chứng đến 1313 | Bảng sáu mã, tọa độ goal theo mã, mẫu lệnh hiện hành và các lệnh build/chạy của từng map. |
| `README_NHAT_KY_DU_AN.md` | 19–21, 11871–11882 | Cập nhật ví dụ bàn giao và ghi nhật ký NK250. |

Báo cáo tiến độ giữ nguyên vì đây là thay đổi cú pháp chạy. Báo cáo này,
LATEST và patch được lưu riêng ngoài diff.

## Kiểm tra thực tế

- `python3 scripts/create_backup.py --reason nk250_map_cli_aliases`
  và `python3 scripts/create_backup.py --verify <snapshot>` exit 0.
  Manifest và SHA-256 khớp 1300 tệp.
- `python3 /tmp/nk250_check.py` exit 0. Kiểm Bash bằng `bash -n` cho
  runner và các khối README có mã map, kiểm sáu ánh xạ và cú pháp tổ hợp
  cho tất cả mã Né, D, map và goal hợp lệ, gồm tên ngắn và tên kỹ thuật.
  Hash báo cáo tiến độ khớp snapshot.
- `git diff --check` theo ba tệp và `python3 /tmp/nk250_patch.py`
  exit 0. Xác minh hash gốc từ archive, áp patch thử và so byte cả ba tệp.
- Chưa chạy build, pytest hoặc Gazebo. Chưa tạo bản ghi bằng mã map ngắn.

## Việc còn mở

Khi người dùng chạy phép thử, dùng mã ngắn trong các lệnh README.
Ví dụ `bash scripts/run_simulation.sh ne7-d3-map3-goal2`.
