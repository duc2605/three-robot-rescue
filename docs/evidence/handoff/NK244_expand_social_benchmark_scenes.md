# Bàn giao NK244

- **ID và thời gian** NK244 — 29/11/2026 18:56:01 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_185054_912584_nk244_expand_social_benchmark_scenes`.
- **Patch** `docs/evidence/handoff/NK244_expand_social_benchmark_scenes.patch`.
- **SHA-256 patch** `f11606534f41874abd7fcb32843d185ba8f265249f692375d86bb16a031cdb7d`.

## Yêu cầu và bằng chứng

Thêm nhóm nói chuyện, người đi bộ và hai goal cho mỗi cảnh tương ứng.
Đối chiếu đường xe từng vẽ tới goal phía trên của map động. Trong
`recordings/Dynamic_Formation-Merge_Goal_29-11-2026_17h04m27s_108.55s`,
đường `/dstar_lite/path` đầu tiên ở 3,440 s dài 10,842 m và đi qua các
hình chữ nhật `talk_group` và `tv_group` trên lớp vùng đặt sẵn.
`perception.jsonl` quanh mốc đó báo 0 vùng xác nhận, 0 vùng TV. Tuyến
chuẩn 15,219 m dùng các vùng đặt sẵn làm biên cấm. Ảnh chồng hai
đường để người dùng kiểm tra. Giữ tuyến chuẩn của map động.

## Tệp thay đổi

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `social_navigation_sim/scripts/generate_isolated_social_worlds.py` | 48–101 | Thêm bốn quỹ đạo vòng bán kính khác nhau, lệch pha, tốc độ 0,45–0,72 m/s. Thêm các nhóm west_trio, upper_pair và east_trio cùng proxy contact. Đánh dấu vùng hội thoại để phân tích offline. |
| `social_navigation_sim/config/social_conversations_scene.json` | hunk 94–318 | Metadata 6 nhóm, 15 người và goal gợi ý (-4,0; 7,5). |
| `social_navigation_sim/config/social_walkers_scene.json` | hunk 54–4265 | Metadata tám người và tám chuyển động tuần hoàn, giữ thông số của bốn người cũ. |
| `social_navigation_sim/worlds/social_conversations.sdf` | hunk 324–641 | Thêm tám actor nói chuyện và tám proxy contact. |
| `social_navigation_sim/worlds/social_walkers.sdf` | hunk 147–2489 | Thêm bốn mô hình người và bốn mục chuyển động. |
| `social_navigation_sim/test/test_isolated_social_worlds.py` | 42 | Điều chỉnh số người kỳ vọng thành 8 và 15. |
| `social_navigation_planner/social_navigation_planner/escape_methods.py` | 29–30 | `goal1` / `goal2` cho conversations (-6,8; -6,8) / (5,8; 7,2) và walkers (-6,8; -6,8) / (-6,5; 6,6). Giữ goal cũ, cùng mốc 1 s. |
| `social_navigation_planner/social_navigation_planner/escape_reference_routes.py` | hunk 131–198 | Tính bốn tuyến mới trên lưới hiện có. |
| `scripts/run_dynamic.sh` | 49 | Cập nhật thông báo preset hợp lệ. |
| `README.md` | 801–1029 | Quy mô hai cảnh, các lệnh goal, ảnh chồng tuyến và nguyên nhân đường khác nhau. |
| `README_BAO_CAO_TIEN_DO.md` | 8912–8926 | Phạm vi phép thử và kết quả kiểm hình học. |
| `README_NHAT_KY_DU_AN.md` | 11–28, 11738–11751 | Bàn giao hiện hành và mục NK244. |
| `docs/evidence/2026-11-29/benchmark_maps_nk244.png` | PNG | Ảnh bốn map cập nhật và đường D* Lite đã ghi. |

Ảnh PNG cung cấp riêng ngoài patch text. SHA-256
`b8c06c10d4ac97da4265ce6d0eb57fab58b3f59078279974c853f41f53d3588f`.
Ba tệp bàn giao nằm ngoài patch. Các PGM, YAML và bridge của hai cảnh
khớp hash với snapshot đầu lượt.

## Đối chiếu 12 bản ghi map động

Chọn lượt đã hoàn tất mới nhất cho mỗi `escape_mode` với đúng đích
(-6,010; 2,993), một lần giao goal trong [0,999; 1,5) s, chạy D* Lite
như trước NK243. Giờ bắt đầu theo thứ tự Né 1–12 là 14:38:33, 14:48:35,
14:59:49, 15:14:45, 15:25:19, 15:34:41, 15:50:13, 15:58:49, 16:08:51,
16:17:29, 16:52:17, 17:04:27 ngày 29/11/2026.

Từ `goals.jsonl` và `world_frames.jsonl`, đo thời gian mô phỏng từ lúc
giao goal đến mẫu đầu tiên robot3 cách đích không quá 20 cm và cộng
quãng đường pose Gazebo tới mẫu đó. Sai số cuối lấy ở mẫu cuối. Khoảng cách
gần nhất tới người lấy tâm–tâm của cả ba xe trong toàn lượt sau khi giao
goal. Các mẫu tiếp xúc vật lý cùng cặp được gộp nếu cách nhau tối đa
0,1 s. Né 11 có một đợt robot2 chạm `tv_viewer_a_walking`, bắt đầu
32,673 s. `navigation.jsonl` cho biết độ dài đường đầu và số lần MPC
dùng đề xuất. Đếm mỗi dấu thời gian tìm kiếm một lần trên mỗi xe và epoch.
Đây là số lần có dữ liệu được ghi, không phải toàn bộ lần gọi thuật toán.
Bảng trả trong chat theo yêu cầu, không tạo workbook.

## Kiểm tra thực hiện và còn mở

- `python3 scripts/create_backup.py --reason nk244_expand_social_benchmark_scenes`
  và `--verify` exit 0, 1281 tệp.
- Chạy `generate(..., mode)` với walkers và conversations, exit 0. Chạy
  `PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate_escape_reference_routes.py`
  exit 0. Bốn đích mới lần lượt dài 12,199 / 10,340 / 11,281 / 13,321 m.
- `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/nk244/check_static.py`, kiểm bổ
  sung XML/JSON/tốc độ/khép vòng/pose spawn, `bash -n scripts/run_dynamic.sh`
  và `git diff --check` đều exit 0.
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts:social_navigation_planner python3 /tmp/nk244/compare_dynamic.py`
  và đọc nhóm sự kiện search từ navigation exit 0, 12 bản ghi đủ điều
  kiện, không có khoảng mất mẫu pose trên 1 s trong phần cộng quãng đường.
- `python3 /tmp/nk244/plot_four_routes.py` exit 0. Đã mở và xem ảnh.
- `python3 /tmp/nk244/make_patch.py` exit 0 sau khi xử lý cú pháp patch
  cho các SDF không có newline cuối tệp. Áp patch thử trên bản nguồn của
  snapshot và đối chiếu byte đúng 12 tệp.
- Chưa build, pytest hoặc chạy Gazebo với hai cảnh mở rộng. Mỗi mã Né mới
  có một lượt quan sát trong bảng, cần lặp lại để so hiệu quả thuật toán.
