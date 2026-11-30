# Bàn giao NK245

- **ID và thời gian** NK245 — 29/11/2026 19:24:03 +0700, Asia/Ho_Chi_Minh.
- **Backup** `backups/20261129_191931_611862_nk245_bed_and_lying_protection`.
- **Patch** `docs/evidence/handoff/NK245_bed_and_lying_protection.patch`.
- **SHA-256 patch** `91be744f1294aed8f2ae87e174bd2fff4dc5ffec829b298f843899911891b443`.

## Yêu cầu và nguyên nhân

Chỉnh phần giường trước, tạo vùng bảo vệ theo kích thước và cách hình
thành phù hợp với cảnh. Chú giải `sleeping` 2,40 × 1,30 m được đưa vào
tuyến chuẩn như vùng cấm. Đây là biên rộng hơn khung giường 2,15 × 0,95 m.
Ở x = −3,20 m, biên theo chú giải tạo khe 0,35 m so với 0,525 m theo
khung giường. Khoảng hở yêu cầu là 0,18 m mỗi bên. Node camera trước đây
dùng cùng đệm 0,55 m cho mọi tư thế nằm và có thể chồng thêm vùng người
chung từ cùng một đối tượng.

Phân biệt footprint đồ vật, bảo vệ cơ thể và vùng tương tác. Đệm 0,10 m
là dự phòng kỹ thuật cho sai số điểm khớp trong phép thử. Ngưỡng cao
0,35 m và kiểm tra chiếu cổ–hông trên ô vật cản cung cấp bằng chứng mặt
đỡ theo hình học. Đây là suy luận từ camera và map 2D. Các ngưỡng còn
cần hiệu chỉnh theo cảm biến. Nghiên cứu về F-formation lấy sự hội tụ
hướng tương tác giữa những người tham gia làm cơ sở cho O-space. Khoảng
cách thoải mái khi robot đi qua thay đổi theo người và bối cảnh.
[Setti và cộng sự](https://doi.org/10.1371/journal.pone.0123783) ·
[Neggers và cộng sự](https://doi.org/10.1007/s12369-021-00805-6).

## Tệp thay đổi

| Tệp | Dòng hoặc hunk | Nội dung |
|---|---|---|
| `social_navigation_sim/worlds/social_dynamic.sdf` | 988 | Tâm collision thân nằm ở z=0,725 m, đáy z=0,50 m khớp mặt nệm. Chiếu thân 1,85 × 0,65 m nằm trong footprint khung. |
| `social_navigation_sim/scripts/generate_social_dynamic_world.py` | 39, 125–132 | Sinh lại đúng collision và bỏ hình chữ nhật chú giải `sleeping`. |
| `social_navigation_sim/config/social_dynamic_scene.json` | hunk 567 | Bỏ vùng `sleeping` trong cấu hình map động, vẫn có actor nằm và hình học giường. |
| `social_navigation_sim/scripts/human_posture.py` | 7–59, 69–102 | Lưu đoạn cổ–hông và bao lồi điểm khớp. Kiểm đoạn thân cao phủ lên các ô vật cản. Chọn biên 0,10 m khi đủ bằng chứng, 0,55 m trong trường hợp còn lại. Liên kết quan sát RGB-D trùng hình học/thời gian. |
| `social_navigation_sim/scripts/social_costmap.py` | 29, 460–462, 587–596 | Lấy ô vật cản từ map gốc. Với thân nằm trên mặt đỡ, chỉ gộp vùng người chung khi đúng một track khớp; vẫn bảo vệ toàn bộ hình chiếu cơ thể và phần nhô ra. |
| `social_navigation_planner/social_navigation_planner/escape_reference_routes.py` | hunk 3–22 | Sinh lại tuyến `dynamic/goal` 11,850 m. |
| `social_navigation_sim/test/test_dynamic_social.py` | 17, 77–89, 129–150 | Ca hồi quy hình học mặt nệm, mặt đỡ RGB-D, phần nhô và ghép trùng cơ thể. |
| `README.md` | 1007–1024 | Tuyến mới, cách lập vùng người nằm và nguồn nghiên cứu. |
| `README_NHAT_KY_DU_AN.md` | 11–30, 11763–11777 | Bàn giao hiện hành và mục NK245. |
| `README_BAO_CAO_TIEN_DO.md` | 8928–8942 | Nguyên nhân, thay đổi và mức kiểm chứng. |

Ba tệp bàn giao nằm ngoài diff. Dữ liệu đo và snapshot của các bản ghi
cũ có thể vẫn chứa chuẩn lịch sử 15,22 m.

## Kiểm tra và việc còn mở

- `python3 scripts/create_backup.py --reason nk245_bed_and_lying_protection`
  và `--verify` exit 0, 1284 tệp.
- `PYTHONDONTWRITEBYTECODE=1 python3 scripts/generate_escape_reference_routes.py`
  exit 0. Tuyến tới đích phía trên map động từ 15,219 m còn 11,850 m.
- `PYTHONDONTWRITEBYTECODE=1 python3 /tmp/nk245_bed/check_static.py` exit 0.
  Kiểm 12 tuyến và tám đoạn nhập tuyến. Hình học tĩnh SDF/JSON xác nhận
  mặt nệm z=0,500 m, qua khe tại (-3,200; 0,525) m có khoảng hở 0,225 m
  tới ô cấm gần nhất. `git diff --check` exit 0.
- `python3 /tmp/nk245_bed/make_patch.py` exit 0. So với SHA-256 trong
  manifest, kiểm áp patch và đối chiếu byte của 10 tệp.
- Chưa build, chạy test hoặc Gazebo. Cần xác nhận camera tạo được đủ
  điểm khớp tại giường và đo khoảng hở thực khi robot đi qua. Ngưỡng
  mặt đỡ và biên sai số cần kiểm trên dữ liệu cảm biến thực tế.
