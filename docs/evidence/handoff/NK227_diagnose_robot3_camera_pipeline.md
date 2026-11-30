# Bàn giao riêng lượt sửa NK227 — Chẩn đoán camera robot3

- **ID & Thời gian:** NK227 — thực hiện ngày29/11/2026, Asia/Ho_Chi_Minh. Bản bàn giao hồi cứu xuất lúc 2026-11-29T11:38:46+07:00.
- **Backup đầu NK227:** `backups/20261129_111046_484722_diagnose_robot3_camera_pipeline`.
- **Patch riêng NK227:** `docs/evidence/handoff/NK227_diagnose_robot3_camera_pipeline.patch`.
- **Mốc cuối NK227:** `backups/20261129_113311_307473_nk228_persistent_handoff_rule` được tạo trước khi sửa NK228.

## Phạm vi và cách tách lượt

Đối chiếu archive và manifest đầu NK227 với snapshot trước NK228. Kiểm
SHA-256 archive và từng file xuất patch. Detector và báo cáo tiến độ hiện
tại khớp mốc cuối NK227. Riêng nhật ký hiện tại có phần NK228, đã đối chiếu
bằng cách đảo patch NK228 trên bản sao tạm để xác nhận trạng thái cuối
NK227. Patch này gồm đúng ba file dưới đây, chứa cả những chỉnh sửa chưa
commit trước NK227 trong bản gốc đối chiếu nên chỉ phát sinh hunk của NK227.
AGENTS.md, bàn giao NK228 và mục nhật ký xuất hồi cứu NK229 ở workspace
không tham gia patch NK227.

## Yêu cầu gốc & Nguyên nhân kỹ thuật đã quan sát

Người dùng thấy người rõ trên ảnh raw của robot3 nhưng pipeline báo chưa
phát hiện. Yêu cầu kiểm QoS, confidence/lớp person, ghép RGB-D, TF/depth,
backup trước sửa và một lượt build/chạy ngắn để kiểm tọa độmap.

Trong lượt thử, detector nhận3người2D ở các capture2,825/2,837/2,841giây
nhưng không có điểmmap. Exception ghi câyTF chưa nối, sau đó yêu cầu ảnh
sớm hơn dữ liệuTF đầu tiên2,925giây. Capture3,154giây có3người với tọa độ
map hữu hạn. Tổng18capture được lưu trong run.log,15capture có ít nhất
một người được chiếu. Đây là lỗi TF khởi động đã quan sát trong lượt thử.
Cần tái hiện riêng hiện tượng kéo dài của người dùng để xác định thêm.

Subscriber RGB/depth/camera_info dùng sensor_data QoS. Pipeline dùng bộ
đệm newest_pair riêng, tolerance0,06s. Confidence mặc định0,35 và bộ lọc
COCO person/TV đã nhận người trong lượt này. Depth_position lấy vùng thân,
lọc giá trị không hữu hạn và thống kê độ sâu. social_costmap nhận frame
map với tuổi dữ liệu từ−0,1 tới1giây. Các điều kiện này được đọc từ nguồn,
việc đo tương thích endpoint QoS trực tiếp chưa được lưu thành evidence.

## File đã thêm / sửa / xóa trong NK227

- **Sửa `README_BAO_CAO_TIEN_DO.md`**
  - Thêm phần báo cáo quan sát điểm loại RGB-D ngày29/11, kết quả TF khởi động, giới hạn và liên kết summary.
  - Khoảng dòng tại mốc cuối NK227: 8745–8753 (gốc 8745–8744).
- **Sửa `README_NHAT_KY_DU_AN.md`**
  - Thêm bàn giao hiện hành NK227 và mục lịch sử NK227, đường dẫn backup/evidence, build/chạy đã thực hiện và việc còn thiếu.
  - Khoảng dòng tại mốc cuối NK227: 10–12 (gốc 10–9), 11244–11258 (gốc 11241–11240).
- **Sửa `social_navigation_sim/scripts/leader_person_detector.py`**
  - Thêm log khi ghép RGB-D bị chặn, giữ chi tiết TransformException, thêm log từng capture gồm số người2D/map, thời gian inference và tọa độ optical/map.
  - Khoảng dòng tại mốc cuối NK227: 337–347 (gốc 337–337), 388–389 (gốc 378–379), 508–513 (gốc 498–497).

Chi tiết detector tại dòng337–347 bổ sung rgb_frame/depth_frame/info_frame,
rgb_size/depth_size, rgb_age, pair_delta, tolerance, depth_encoding vào
thông báo `RGB-D pairing blocked` trên kênh trạng thái hiện có. Dòng388–389
nêu đầy đủ exception TF trong lý do chiếu. Dòng508–513 ghi `Perception
capture` qua ROS logger, JSON gồm capture_ns, people_2d, people_map,
inference_ms, projection, rejected_boxes, optical_points, map_points.
Tọa độ được ghi trước bước có thể thay anchor bằng shoulder_midpoint.
Không có topic hoặc param mới. Không đổi QoS, confidence, tolerance hoặc
thuật toán điều khiển. Không có file nguồn bị xóa hoặc thêm trong NK227.

Minh chứng tự sinh được thêm trong NK227, được dẫn riêng theo quy tắc
loại dữ liệu chạy khỏi patch nguồn/tài liệu.

- `docs/evidence/2026-11-29/camera_pipeline_once/build.log` — log build.
- `docs/evidence/2026-11-29/camera_pipeline_once/run.log` — log quan sát lượt thử, bản sao lấy trước hoàn tất shutdown.
- `docs/evidence/2026-11-29/camera_pipeline_once/summary.json` — tổng hợp18capture và capture thành công đầu tiên.

## Lệnh đã chạy thực tế & Kết quả

Các lệnh NK227 được ghi nhận từ lượt làm việc trước, chỉ đọc lại kết quả
trong lần xuất bàn giao này.

```bash
python3 scripts/create_backup.py --reason diagnose_robot3_camera_pipeline
python3 scripts/create_backup.py --verify backups/20261129_111046_484722_diagnose_robot3_camera_pipeline
source /opt/ros/humble/setup.bash
colcon build --symlink-install --base-paths social_navigation_planner social_navigation_sim --packages-select social_navigation_planner social_navigation_sim --cmake-args -DBUILD_TESTING=OFF > /tmp/camera_diagnostic_build.log 2>&1
timeout --signal=INT --kill-after=20s 45s bash scripts/run_simulation.sh dynamic --diagnose-stop recordings/camera_diagnostic_20261129_once leader_camera:=true person_detection:=true > /tmp/camera_diagnostic_run.log 2>&1
```

- Backup/verify exit0,1206file. Build exit0, hai package hoàn tất trong21,5s theo build.log.
- Lệnh timeout exit124 theo giới hạn45giây thời gian thực. Có giai đoạn khởi động và tắt tiến trình. Đây là một lượt, không phải45giây thời gian mô phỏng.
- Bản ghi sau đổi tên là `recordings/Dynamic_Astar_29-11-2026_11h12m09s_7.95s`.
- Alias `recordings/.recording_aliases/camera_diagnostic_20261129_once.json` dẫn tới bản ghi đó.
- Đã chạy `git diff --check` và Python ast.parse cho detector, exit0 theo lịch sử lượt NK227.
- Kiểm pgrep sau dừng không còn tiến trình Gazebo/detector của lượt thử.
- Chưa chạy pytest hoặc benchmark lặp, chưa đo sai số định vị người với ground truth.

## Kiểm tra khi xuất bàn giao hồi cứu

Backup bảo vệ trước xuất tại
`backups/20261129_113642_262397_nk229_export_nk227_handoff`, tạo/verify
exit0,1212file. Kiểm hash hai archive dùng để đối chiếu và ba file bên
trong thành công. Đảo patchNK228 trong thư mục tạm khôi phục chính xác
nhật ký cuối NK227. `git apply --check` và `git apply` patchNK227 lên
ba file gốc trong thư mục tạm đều exit0, so byte khớp ba file cuối NK227.
Lượt xuất chỉ sửa tài liệu/artifact bàn giao. Chưa build hoặc chạy lại
Gazebo trong lượt xuất hồi cứu. Không commit/push.

## Lỗi/hạn chế còn mở & Bước tiếp theo

- NK227 bổ sung khả năng quan sát, chưa có sửa cơ chế chờ/khôi phục TF đầu phiên.
- Lý do chiếu chung có thể báo RGB-D+TF hợp lệ trong khi một box bị loại do depth. Chưa ghi chi tiết từng điều kiện depth thất bại.
- INFO theo mỗi capture có phát sinh chi phí log, chưa đo ảnh hưởng hiệu năng.
- Ba tọa độ map hữu hạn xác nhận đường chiếu đã hoạt động. Độ đúng so người thực trong Gazebo chưa được đo.
- Chưa có ground-truth association, đo phân vị độ trễ và chứng minh bộ điều khiển nhận tất cả các capture.
- Telemetry logger độc lập, fault_report.md và scripts/run_diagnostic_once.py theo yêu cầu trước còn thiếu.
- Bước tiếp theo là dùng log giai đoạn xảy ra lỗi thực của người dùng để đối chiếu timestamp RGB/depth/TF, tuổi perception và điểm loại từng box. Các phép chạy mới cần theo yêu cầu hiện tại tương ứng.

## Artifact bàn giao hồi cứu

`NK227_diagnose_robot3_camera_pipeline.md` và `LATEST.md` có cùng nội dung.
Bản ghi NK228 đã có vẫn giữ trong thư mục handoff. PatchNK227 loại artifact
bàn giao tự tham chiếu và dữ liệu chạy tự sinh, được giới hạn ba file ở trên.
