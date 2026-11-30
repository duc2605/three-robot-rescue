# Three Robot Rescue — D* Lite + MPC và điều hướng xã hội

Bản ghi mới được đặt tên khi kết thúc theo **Tên + Ngày + Giờ bắt đầu thực tế + Thời lượng mô phỏng**.
Ví dụ `Dynamic_RRT_16-11-2026_15h32m38s_120s`,
`Dynamic_Astar_16-11-2026_15h32m38s_120s`,
`Static_D1-DStarLite_Goal_30-11-2026_15h32m38s_90s` hoặc
`Conversations_NE7-D3-ADStar_Goal2_30-11-2026_15h32m38s_180s`.
Ngày và giờ bắt đầu lấy theo múi giờ Việt Nam, gồm giờ, phút, giây thực tế.
Phần cuối là số giây mô phỏng đã ghi. Thời lượng lấy từ chênh lệch
đồng hồ trong các frame đã ghi, cộng các lượt reset, làm tròn tới 0,001s.
Tên trùng có hậu tố `_02`, `_03` để mỗi lượt có thư mục riêng.
Trong lúc ghi, thư mục dùng tên tạm từ lệnh chạy. Sau khi dừng và hoàn
tất video, bộ ghi đổi tên và in đường dẫn mới. Lệnh viewer với
`--session "$recording_dir"` bên dưới vẫn mở được nhờ ánh xạ tên tạm.
Chỉ mục `recordings/.recording_aliases/` lưu ánh xạ này và cần giữ cùng bản ghi.

> NK174 khôi phục baseline theo lượt `dynamic_20261104_111606_125384942`.
> Sáu SHA nguồn trong diagnostics_config.json khớp snapshot. LiDAR12m/5,5Hz theo NK177; camera chủ động xác nhận cụm gần đường trong3m.
> Lượt cũ có ghi nhận robot2 chưa nối lại đội hình. Chưa build/chạy lại bản khôi phục.

Mỗi phần dưới đây có bộ lệnh độc lập: **vào thư mục → build → source → chạy**.
Chỉ sao chép phần cần dùng. Máy cần ROS 2 Humble, Gazebo Fortress, colcon
và các phụ thuộc khai báo trong hai package; các lệnh giả định dự án ở
`~/three-robot-rescue`, thay đường dẫn nếu bạn clone ở nơi khác.

Các map gồm động, tĩnh, nhóm nói chuyện, người đi bộ và hành lang.

Chỉ mở một phiên mô phỏng mỗi lượt. Trong RViz chọn **2D Goal Pose** để
đặt đích; `Ctrl+C` ở terminal chạy để dừng trước khi chọn chế độ khác.
Các lệnh để người dùng tự chạy; AI chỉ thực thi khi được yêu cầu rõ.
Mỗi bộ lệnh mô phỏng bên dưới **đã bao gồm ghi bản chạy**. Tên thư mục
có chế độ và thời gian, không dùng lại bản cũ. Sau khi dừng bằng Ctrl+C,
chạy dòng viewer ngay trong cùng bộ lệnh để xem lại. Muốn xem trong lúc
đang chạy, sao chép lệnh viewer có đường dẫn đầy đủ mà terminal in ra sang
terminal thứ hai. Thư mục chỉ xuất hiện trên máy thực sự chạy mô phỏng.

Từ NK098, viewer có bố cục thu gọn, camera dạng video và hai ô Gazebo/RViz
bên dưới. Wrapper ghi hai cửa sổ X11 thực khi có `ffmpeg`/`xwininfo`;
**giữ cửa sổ không thu nhỏ/đổi kích thước khi ghi**. Camera MP4 được chuẩn
bị sau Ctrl+C; video cửa sổ đồng bộ gần đúng, không dùng để đo thời điểm
contact thay JSONL. Bản cũ không có video Gazebo/RViz sẽ hiện thông báo.
[Chi tiết video và giới hạn](docs/PHAT_LAI_MO_PHONG.md#video-và-bố-cục-thu-gọn--nk098).

Chọn map và bộ điều hướng.

- [Tra cứu lệnh Né, D, map và goal](#tra-cứu-lệnh-né-d-map-và-goal)
- [1. Map động](#1-map-động)
- [2. Map tĩnh](#2-map-tĩnh)
- [3A. Ba map bổ sung](#3a-ba-map-bổ-sung)
- [3A.4. Đối chứng Né 0–12](#3a4-đối-chứng-né-012)
- [3A.5. Đối chứng tìm đường toàn cục D1–D11](#3a5-đối-chứng-tìm-đường-toàn-cục-d1d11)

## Tra cứu lệnh Né, D, map và goal

### 1. Build một lần

```bash
cd ~/three-robot-rescue && \
source /opt/ros/humble/setup.bash && \
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF && \
source install/setup.bash
```

### 2. Chạy mô phỏng

**Cú pháp 1 — Ghép Né và D**

```bash
bash scripts/run_simulation.sh nea-db-mapc-goald
```

**Cú pháp 2 — Né trên đường cho trước**

```bash
bash scripts/run_simulation.sh nea --fixed-route goald mapc
```

**Cú pháp 3 — Chạy riêng bộ tìm đường D**

```bash
bash scripts/run_simulation.sh db mapc goald
```

Dùng `map2` hoặc `map3`. Cả hai dùng chung Né 0.

### 3. Cú pháp và bảng chú thích

Thay `a`, `b`, `c`, `d` bằng số trong bảng.

| Tham số | Chọn | Giá trị |
|---|---|---|
| `a` | Bộ né | 0–12 |
| `b` | Bộ tìm đường | 1–11 |
| `c` | Map | 1–4 |
| `d` | Đích | 0, 1, 2 |

| Mã map | Cảnh | `goal0` | `goal1` | `goal2` |
|---|---|---|---|---|
| `map1` | Động | `(-6.010, 2.993)` | `(-5.72, -2.99)` | `(0.09, 4.93)` |
| `map2` | Tĩnh | `(-6.010, 2.993)` | `(-5.72, -2.99)` | `(0.09, 4.93)` |
| `map3` | Nhóm nói chuyện | `(-4.0, 7.5)` | `(-6.8, -6.8)` | `(5.8, 7.2)` |
| `map4` | Người đi bộ | `(0.0, 7.5)` | `(-6.8, -6.8)` | `(-6.5, 6.6)` |
| `map5` | Hành lang | Chọn trong RViz | — | — |

| Mã Né | Bộ né cục bộ | Mã D | Bộ tìm đường toàn cục |
|---|---|---|---|
| `ne0` | Gia tốc, nhiều kịch bản, ưu tiên nối lại tuyến | `d0` | Chờ kết quả đối chứng |
| `ne1` | A* không gian–thời gian | `d1` | [D* Lite](https://idm-lab.org/bib/abstracts/papers/aaai02b.pdf) |
| `ne2` | RRT* không gian–thời gian | `d2` | [Theta*](https://arxiv.org/abs/1401.3843) |
| `ne3` | Khoảng thời gian an toàn theo [SIPP-IP](https://arxiv.org/abs/2302.00776) | `d3` | [AD*](https://www.annualmeeting.aaai.org/Papers/ICAPS/2005/ICAPS05-027.pdf) |
| `ne4` | Nối hai cây theo [ST-RRT*](https://doi.org/10.1109/ICRA46639.2022.9811814) | `d4` | Biến thể [Anya](https://pathfinding.ai/pdf/hgoa-oaapip-16.pdf) |
| `ne5` | Chọn đường vòng theo [T-MPC](https://arxiv.org/abs/2401.06021) | `d5` | Biến thể [Field D*](https://doi.org/10.1002/rob.20109) |
| `ne6` | Vận tốc theo [ORCA](https://gamma.cs.unc.edu/ORCA/publications/ORCA.pdf) | `d6` | Biến thể [Incremental Phi*](https://ijcai.org/proceedings/2009/303) |
| `ne7` | Giới hạn gia tốc theo [AVO](https://gamma-web.iacs.umd.edu/AVO/) | `d7` | [Jump Point Search](https://ojs.aaai.org/index.php/AAAI/article/download/7994/7853) |
| `ne8` | Dự báo nhóm theo [G-MPC](https://proceedings.mlr.press/v164/wang22e.html) | `d8` | [Multi-Heuristic A*](https://doi.org/10.1177/0278364915594029) |
| `ne9` | Kiểm tra nhiều dự báo theo [Safe Horizon MPC](https://journals.sagepub.com/doi/10.1177/02783649251315203) | `d9` | [SIPP](https://www.cs.cmu.edu/afs/cs/Web/People/maxim/files/sipp_icra11.pdf) trên snapshot tĩnh |
| `ne10` | Hàm rào cản [CBF](https://authors.library.caltech.edu/records/tshzw-g4v69) | `d10` | Biến thể [RRTˣ](https://doi.org/10.1177/0278364915594679) |
| `ne11` | Dịch thời gian né theo [CCBS](https://ijcai.org/proceedings/2019/6) | `d11` | Biến thể [GCS](https://doi.org/10.1126/scirobotics.adf7843) |
| `ne12` | [Tách và nhập lại đội hình](https://repository.tudelft.nl/file/File_03a1a6c2-e884-41d4-8161-f41b8f5cd162) | — | — |

## 1. Map động

Mỗi khối lệnh chạy độc lập trong một terminal và lưu một bản ghi mới.
Chọn goal bằng **2D Goal Pose** trong RViz. Sau Ctrl+C, lệnh viewer mở
đúng lượt vừa ghi.

### 1.0. Thuật toán của tôi — D* Lite + ba MPC

Lệnh [build và chạy Né 0–12 trên cùng tuyến map động](#build-và-chạy-trên-tuyến-cố-định-map-động) nằm ở mục 3A.4.

#### 1.0.1. Né bằng A* không gian–thời gian

Bộ lập đường né mặc định là `astar`. Mỗi xe dùng MPC để kiểm tra và thực
hiện lệnh sau khi có đường đề xuất.

```bash
cd ~/three-robot-rescue
sudo apt install -y python3-numpy python3-scipy ffmpeg x11-utils
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
recording_dir="recordings/dynamic_astar_$(date +%Y%m%d_%H%M%S_%N)"
bash scripts/run_simulation.sh map1 --diagnose-stop "$recording_dir" \
  escape_planner:=astar escape_random_seed:=0 \
  leader_camera:=true person_detection:=true head_pose_enabled:=true body_pose_enabled:=true social_avoidance:=true social_observation:=true social_auto_observe:=true
# Sau khi dừng mô phỏng bằng Ctrl+C, xem bản vừa ghi:
python3 scripts/view_replay.py --session "$recording_dir"
```

#### 1.0.2. Né bằng RRT* không gian–thời gian + MPC — thử nghiệm

Bản thử chọn `escape_planner:=space_time_rrt_star` cho cả ba xe. Cây tìm
kiếm có trạng thái `(x,y,t)`, chọn cha có chi phí thấp và nối lại cây
(rewiring). Đây là bản chuyển thể cục bộ do dự án triển khai theo ý tưởng
RRT* trong không gian–thời gian. Công trình ST-RRT* dùng tìm kiếm hai chiều;
bản thử hiện dùng cây tiến một chiều, giới hạn thời gian tính và số mẫu.
Nguồn tham khảo là [RRT*](https://arxiv.org/abs/1105.1186) và
[ST-RRT*](https://arxiv.org/abs/2203.02176).

Hai lựa chọn dùng chung D* Lite, MPC, cảm biến, vùng xã hội, đội hình và
kiểm tra va chạm. Cùng bán kính tìm 0,8m, horizon 3s, các đích né khoảng
0,56/0,72m làm tròn trên lưới 8cm. RRT* lấy mẫu vị trí và thời gian liên tục,
kiểm các đoạn tối đa 8cm/0,3s. Hàm chi phí cây là chiều dài đường cộng
0,15 lần thời gian tới điểm. Cả hai thử connector thẳng trước khi tìm kiếm.
Ngân sách tìm đường chung tối đa 15ms, gồm lượt planning map tối đa 8ms và
lượt physical map dùng phần còn lại; mỗi lượt tối đa 160 bước mở rộng/lấy mẫu.
Đây là giới hạn hợp tác tại các điểm kiểm thời gian, callback có thể vượt
mốc khi đang thực thi.

Đường né cung cấp hướng dẫn cho MPC, MPC kiểm lại quỹ đạo có giới hạn gia
tốc với vật động và đồng đội. Các nhánh lệnh né dự phòng vẫn tham gia lựa
chọn. Vì vậy, xem `selected_source` trong bản ghi để biết lệnh lấy từ đường
planner (`planner`), điểm trú đang giữ (`refuge`) hay các hướng dự phòng
(`sampled_rollout`). Thời gian tới điểm trong cây là dữ liệu chẩn đoán;
MPC tự mô phỏng thời gian của quỹ đạo lệnh thực.

```bash
cd ~/three-robot-rescue
sudo apt install -y python3-numpy python3-scipy ffmpeg x11-utils
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
recording_dir="recordings/dynamic_space_time_rrt_star_$(date +%Y%m%d_%H%M%S_%N)"
bash scripts/run_simulation.sh map1 --diagnose-stop "$recording_dir" \
  escape_planner:=space_time_rrt_star escape_random_seed:=0 \
  leader_camera:=true person_detection:=true head_pose_enabled:=true body_pose_enabled:=true social_avoidance:=true social_observation:=true social_auto_observe:=true
# Sau khi dừng mô phỏng bằng Ctrl+C, xem bản vừa ghi:
python3 scripts/view_replay.py --session "$recording_dir"
```

Để đối chiếu, chạy lần lượt mục 1.0.1 và 1.0.2 với cùng tọa độ goal và
thời điểm gửi goal theo đồng hồ mô phỏng. So contact vật lý, thời gian tới
goal, quãng đường, thời gian đứng chờ và thời gian tìm đường. Tên bộ né và
seed được ghi trong `scene.json`/`diagnostics_config.json`; thống kê tìm cây
và nguồn lệnh có trong `navigation.jsonl` và `stop_robot*.jsonl`.
Seed gốc được cộng chỉ số xe để tách chuỗi mẫu. Giới hạn thời gian tính và
lịch callback có thể làm hai lần cùng seed khác nhau. Cần nhiều lượt và
nhiều seed để kết luận hiệu quả. Bản thử mới kiểm tĩnh, chưa chạy test số
học hoặc Gazebo; các lỗi track LiDAR/đường nối đội hình còn cần kiểm chứng.

Kiểm thử số học riêng của bộ tìm đường, không mở mô phỏng.

```bash
cd ~/three-robot-rescue
PYTHONPATH="$PWD/social_navigation_planner:$PYTHONPATH" python3 -m pytest \
  social_navigation_planner/test/test_space_time_rrt_star.py -q -p no:cacheprovider
```

### 1.9. Chỉ thử né vật động bằng LiDAR

```bash
cd ~/three-robot-rescue
sudo apt install -y python3-numpy python3-scipy ffmpeg x11-utils
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
recording_dir="recordings/dynamic_$(date +%Y%m%d_%H%M%S_%N)"
bash scripts/run_simulation.sh map1 --diagnose-stop "$recording_dir"
# Sau khi dừng mô phỏng bằng Ctrl+C, xem bản vừa ghi:
python3 scripts/view_replay.py --session "$recording_dir"
```

## 2. Map tĩnh

Mỗi khối lệnh chạy độc lập trong một terminal và lưu một bản ghi mới.
Chọn goal bằng **2D Goal Pose** trong RViz. Sau Ctrl+C, lệnh viewer mở
đúng lượt vừa ghi.

### 2.0. Thuật toán của tôi — D* Lite + A* né + ba MPC

```bash
cd ~/three-robot-rescue
sudo apt install -y python3-numpy python3-scipy ffmpeg x11-utils
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
recording_dir="recordings/static_$(date +%Y%m%d_%H%M%S_%N)"
bash scripts/run_simulation.sh map2 --diagnose-stop "$recording_dir" \
  leader_camera:=true person_detection:=true head_pose_enabled:=true body_pose_enabled:=true social_avoidance:=true social_observation:=true social_auto_observe:=true
# Sau khi dừng mô phỏng bằng Ctrl+C, xem bản vừa ghi:
python3 scripts/view_replay.py --session "$recording_dir"
```

## 3A. Ba map bổ sung

Dùng khối build ở [phần đầu README](#tra-cứu-lệnh-né-d-map-và-goal).
[Bảng chú thích map, goal và thuật toán](#3-cú-pháp-và-bảng-chú-thích).

| Map | Chạy trong RViz |
|---|---|
| `map3` — nhóm nói chuyện | `bash scripts/run_simulation.sh map3` |
| `map4` — người đi bộ | `bash scripts/run_simulation.sh map4` |
| `map5` — hành lang | `bash scripts/run_simulation.sh map5` |

Chọn **2D Goal Pose** trong RViz.

### 3A.4. Đối chứng Né 0–12

#### Build và chạy trên tuyến cố định map động

[Lệnh build và chạy mẫu](#tra-cứu-lệnh-né-d-map-và-goal). Dùng Cú pháp 2
với cùng map và goal để so khả năng né. Với `map5`, chạy mã Né và chọn
goal trong RViz.

### 3A.5. Đối chứng tìm đường toàn cục D1–D11

Chạy từng mã D trên `map2` và `map3`, giữ cùng goal trong mỗi map.
D10 và D11 cần `python3-scipy`.

Đối chiếu an toàn, tỷ lệ tới goal, chiều dài tuyến, quãng đường xe đi và
thời gian lập lại đường. Xem `global_plan` và `route` trong
`navigation.jsonl`, pose và tiếp xúc trong `world_frames.jsonl`.
Dừng bằng `Ctrl+C` và dùng lệnh xem lại terminal in ra.

## 4. Test — không mở Gazebo

Kiểm tra nguồn ba map mới và lịch xuất hiện người trong hành lang bằng
lệnh độc lập sau.

```bash
cd ~/three-robot-rescue
python3 -m pytest -q social_navigation_sim/test/test_isolated_social_worlds.py
```

### 4.1. Test nhanh phần chọn điểm né và an toàn vật động

Chạy bộ test liên quan các sửa gần nhất. Máy cần pytest trong Python hệ thống
(`sudo apt install python3-pytest` nếu chưa có). Bộ lệnh đầy đủ:

```bash
cd ~/three-robot-rescue
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
PYTHONPATH="$PWD/social_navigation_planner:$PYTHONPATH" /usr/bin/python3 -m pytest \
  social_navigation_planner/test/test_rear_escape_preference.py \
  social_navigation_planner/test/test_independent_goal_progress.py \
  social_navigation_planner/test/test_social_escape_priority.py \
  social_navigation_planner/test/test_motion_uncertainty_corridor.py \
  social_navigation_planner/test/test_moving_obstacle_safety.py \
  -q -p no:cacheprovider
```

### 4.2. Test hồi quy Python rộng hơn

Gồm scripts, perception/xã hội và planner. Ba test ament lint được loại rõ
trong lệnh; đây không phải kiểm thử Gazebo hoặc benchmark né người.

```bash
cd ~/three-robot-rescue
source /opt/ros/humble/setup.bash
colcon build --symlink-install \
  --base-paths social_navigation_planner social_navigation_sim \
  --packages-select social_navigation_planner social_navigation_sim \
  --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
export ROS_DOMAIN_ID=31
PYTHONPATH="$PWD/social_navigation_planner:$PYTHONPATH" /usr/bin/python3 -m pytest \
  scripts/tests social_navigation_sim/test social_navigation_planner/test \
  --ignore=social_navigation_planner/test/test_copyright.py \
  --ignore=social_navigation_planner/test/test_flake8.py \
  --ignore=social_navigation_planner/test/test_pep257.py \
  -q -p no:cacheprovider
```

`BUILD_TESTING=OFF` trong các lệnh build chỉ bỏ tìm ament lint khi build;
pytest bên trên vẫn chạy riêng. Test qua không chứng minh hết va chạm.

### 4.4. Test vùng TV khi đổi người, xoay và đối xứng cảnh

Bộ test số học dùng các điểm RGB-D và hướng đã đo, đổi thứ tự hai người,
xoay 0/37/90/180/270 độ, phản chiếu và dịch chuyển toàn bộ cảnh. Có ca
người đứng sau màn hình, hướng đầu khác hướng thân, thiếu khớp, phân phối
lượt suy luận cho người nhỏ trong ảnh và camera nhìn lại người thiếu hướng.
Có thêm ca ưu tiên crop người đang xác minh, ghép bbox toàn thân với
bbox đầu và giữ nhiệm vụ khi mới có hai mẫu hướng hợp lệ.
Máy cần Python có numpy, OpenCV và pytest. Chạy trực tiếp nguồn bằng lệnh sau.

```bash
cd ~/three-robot-rescue
PYTHONPATH="$PWD/social_navigation_planner:$PYTHONPATH" /usr/bin/python3 -m pytest -q -p no:cacheprovider \
  social_navigation_sim/test/test_tv_geometry_invariance.py \
  social_navigation_sim/test/test_tv_scene_memory.py \
  social_navigation_sim/test/test_tv_attention.py::SeatedProfileTests \
  social_navigation_planner/test/test_camera_observation_timing.py
```

Các ca mới chưa thực thi trong tác vụ sửa này. Cần kiểm chứng ảnh camera
trên từng cảnh để đánh giá detector, che khuất và sai số depth/TF.

### 4.5. Kiểm tra giữ vùngTV và đồng bộ scan–pose

Các ca hồi quy dưới đây chạy trực tiếp nguồn Python, dùng ROS message
types trên máy và các publisher giả trong test. Máy cần numpy, OpenCV,
scipy và pytest. Bộ test này chưa thực thi trong tác vụ sửa mới.

```bash
cd ~/three-robot-rescue
source /opt/ros/humble/setup.bash
PYTHONPATH="$PWD/social_navigation_planner:$PWD/social_navigation_planner/test:$PYTHONPATH" \
/usr/bin/python3 -m pytest -q -p no:cacheprovider \
  social_navigation_sim/test/test_camera_viewer_departure.py \
  social_navigation_sim/test/test_tv_scene_memory.py \
  social_navigation_planner/test/test_scan_pose_history.py
```

Để dùng nguồn sửa trong mô phỏng, build và chạy trọn bộ lệnh ở mục1/2/3
cho map/backend cần dùng. Các khối lệnh đó đã có lưu lượt chạy mới.

### 4.6. Kiểm tra hình học nhóm và quy tắc người ở vùng TV

Các test dùng hình học và dữ liệu camera giả, cần numpy, OpenCV và pytest.
Các ca này chưa được thực thi trong tác vụ sửa nguồn.

```bash
cd ~/three-robot-rescue
python3 -m pytest -q -p no:cacheprovider \
  social_navigation_sim/test/test_conversation_regions.py \
  social_navigation_sim/test/test_shared_social_geometry.py
```

## 5. Trạng thái và tài liệu

### Cảm biến và hành vi dùng chung

Các phương pháp dùng cùng mô hình xe omni và LiDAR có tầm quét vật lý
12m, tần số 5,5Hz. Bộ xử lý vật cản cục bộ hiện dùng phạm vi 2m.
Track LiDAR được phân thành chuyển dịch có hướng, dao động tại chỗ và
chưa đủ bằng chứng. Phân loại này tác động tới dự báo và kiểm tra an toàn.

Lớp an toàn kiểm tra chuyển động qua map, vật cản và xe đồng đội.

Baseline cho leader tiếp tục tiến về goal khi
follower còn tìm đường nối lại vệt leader. Follower giữ vị trí khi chưa tìm
được đường nối hợp lệ. Bộ chọn thứ tự nối đội hình xét độ dài đường khả thi.

### Camera, vùng xã hội và quy tắc theo map

Ở map động và map tĩnh, các wrapper bật quan sát xã hội tự động theo cấu
hình trong từng khối lệnh chạy. Camera được yêu cầu xác nhận cụm gần tuyến
trong phạm vi 3m. Quan sát dùng ảnh mới và có giới hạn thời gian chờ.
Vùng xã hội nhận diện được tham gia lập đường và kiểm tra chuyển động.

### Đọc và so sánh bản ghi

Giao diện phát lại hiển thị quỹ đạo thực tế, đường kế hoạch, ảnh/video
camera, vùng xã hội, LiDAR và điểm né khi bản ghi có đủ dữ liệu.
Đường thực tế dùng nét liền đậm theo màu từng xe, kèm chiều dài tính từ
pose đã ghi. Bỏ chọn **Hiện hình xe** để nhìn rõ các đường chồng nhau.
Đường kế hoạch dùng nét đứt và có chiều dài theo mét.

Khi leader cách goal tối đa 12cm, giao diện tính đường chuẩn màu đen
bằng A* tám hướng trên map vật cản và vùng xã hội đặt sẵn. Với map động,
vùng TV dùng cho phép so sánh lấy từ cấu hình map tĩnh theo yêu cầu người
dùng. Giao diện cũng chọn đường kế hoạch ngắn nhất đã ghi có cùng điểm
đầu và goal để đối chiếu, hiển thị màu tím nét đứt. Kết quả phụ thuộc độ
phân giải map và dữ liệu đường đã xuất. Bản ghi thiếu Path sẽ báo thiếu dữ liệu.

### Trạng thái kiểm chứng và vấn đề còn mở

Các thay đổi về lớp an toàn và tuyến đối chứng đã được kiểm cú pháp theo từng tác vụ.
Cần kiểm thử thực nghiệm để đánh giá khả năng né, hồi đội hình và về goal
của từng phương pháp trong cùng điều kiện.

### Tài liệu để sử dụng và tiếp tục phát triển

- Nhật ký ghi yêu cầu, quyết định, thay đổi và bàn giao cho người hoặc AI tiếp nhận. [Nhật ký dự án](README_NHAT_KY_DU_AN.md).
- Báo cáo trình bày thay đổi kỹ thuật, bằng chứng và giới hạn kiểm chứng. [Báo cáo tiến độ](README_BAO_CAO_TIEN_DO.md).
- Hướng dẫn chọn nguồn cần đọc và lệnh theo loại tác vụ. [File cần đọc và lệnh chạy](docs/FILE_CAN_DOC_VA_LENH_CHAY.md).
- Hướng dẫn mở bản ghi và đọc các lớp hiển thị. [Phát lại mô phỏng](docs/PHAT_LAI_MO_PHONG.md).

## 6. Thuật toán thực sự có trong dự án và nguồn gốc

### 6.1. Phần nào tự viết, phần nào kế thừa hoặc lấy từ ngoài?

**Dự án là một hệ thống ghép nhiều phương pháp. Không có một thuật toán duy
nhất tên “thuật toán của file dstar_mpc”.** Cần tách bốn việc: ý tưởng toán
học của thuật toán, mã triển khai cụ thể, trọng số mạng học sẵn và phần
điều phối/điều kiện an toàn bổ sung để chạy trong mô phỏng này.

| Nhóm | Nguồn gốc có thể kiểm tra | AI/dự án đã làm gì? |
|---|---|---|
| Robot omni, package mô phỏng, URDF/mesh nền | Thành phần kế thừa; `social_navigation_sim/LICENSE` ghi tác giả Yohan Prakoso; xem [LICENSES.md](LICENSES.md) | Chỉnh world, cảm biến, launch, collision, motion và công cụ ghi; không tự sáng tạo hình học robot hoặc ROS/Gazebo |
| D* Lite và A* | Thuật toán tìm kiếm đã có trong nghiên cứu; mã Python nằm trong dự án | AI đã viết/chỉnh/tích hợp mã tìm kiếm, connector liên tục, map động và điểm né; không coi D* Lite/A* là phát minh của dự án |
| Điều khiển dự báo baseline | Cài đặt cục bộ: rollout, feedback bám tham chiếu và beam search có giới hạn | AI đã thay đổi cách lấy mẫu/tìm quỹ đạo, prediction, safety gate và recovery qua nhiều NK; không phải một bản Nav2 MPC hay solver NMPC bên ngoài được chép nguyên |
| Đội hình, ưu tiên né, vùng xã hội, chuyển trạng thái | Các luật hình học/heuristic triển khai trong dự án, dựa trên ý tưởng leader–follower, cấu trúc ảo, dự báo và proxemics | AI đã xây/chỉnh luật, ngưỡng và cách phối hợp theo yêu cầu; chưa có chứng minh đây là một thuật toán mới hoặc tối ưu hơn công trình khác |
| Nhận người/mặt/keypoint | Trọng số pretrained YOLOv4-tiny, YuNet, OpenPose MobileNet tải từ upstream | Dùng OpenCV để suy luận, ghép RGB-D, tracking và suy hình học; **không huấn luyện các mạng này trong dự án** |

Không có hồ sơ đủ để gán tác giả hoặc URL upstream cho **từng dòng** của
planner kế thừa. Không được suy rằng toàn bộ repository do AI viết từ đầu,
cũng không được gán mã cục bộ cho tác giả bài báo khi chưa có bằng chứng.
`LICENSES.md`, `models/*/sources.json` và lịch sử NK là
các căn cứ truy nguồn hiện có; tên maintainer không chứng minh tác giả thuật toán.

### 6.2. Baseline đang tính gì khi xe đi và né người?

| Phương pháp thực tế | Cách tính/đầu vào → đầu ra | Mã nằm ở đâu? | Phần bổ sung của dự án |
|---|---|---|---|
| **D* Lite trên lưới8láng giềng** | Goal + occupancy → tuyến toàn cục; cập nhật `g/rhs` và hàng đợi khi ô bị chặn thay đổi | `dstar_mpc_controller.py`: `DStarLiteGrid`, `ThreeRobotDStarMPC.plan` | Inflation, connector pose liên tục, mask peer, replan và endpoint tiếp cận; không phải A* làm tuyến chính |
| **Leader–follower và cấu trúc ảo thích nghi** | Tuyến leader + pose3xe → tham chiếu tam giác/hàng dọc; follower theo vệt/slot, giới hạn tiến triển theo đo | `moving_formation.py`, `adaptive_leader.py`, `leader_follower.py` | Chuyển đội hình, catch-up, phục hồi peer và nhường khi follower chắn leader |
| **Điều khiển dự báo theo chân trời trượt** | Tham chiếu + pose/vận tốc/map/vật động → dự báo nhiều bước và chọn lệnh thân `(vx,vy,w)` đầu tiên | `dstar_mpc_controller.py`: `DistributedRobotMPC`, `checked_tracking_rollout`, `bounded_tracking_beam` | Feedback trước, beam search khi cần, giới hạn gia tốc và thời gian tính; đây là bộ điều khiển dự báo xấp xỉ bằng tìm kiếm rời rạc, **không phải QP/NMPC solver chuẩn có chứng nhận tối ưu** |
| **Tracking vật động và Time to Collision (TTC)** | Cụm scan theo thời gian → ghép track, fit vận tốc, dự đoán khoảng cách/TTC | `moving_obstacles.py`, `scan_pose_history.py` | Chọn track local/peer, vận tốc hint đo được và dự trữ khi fit không chắc; không nhận diện danh tính người bằng LiDAR |
| **A* cục bộ trong không gian–thời gian** | Pose + các callback kiểm an toàn → đường/điểm né tạm sau/trái/phải | `local_escape.py`: `plan_escape` | Lưới8cm, bin thời gian0.3s, tối đa3s/0.8m; thử connector thẳng trước; giới hạn expansions/thời gian. A* chỉ đề xuất, chưa phát lệnh |
| **RRT* cục bộ trong không gian–thời gian, tùy chọn** | Pose + dự báo vật động → cây thời gian, chọn cha và rewiring, đường đề xuất cho MPC | `space_time_rrt_star.py`: `plan_escape_rrt_star` | Chuyển thể cây tiến một chiều, phạm vi 0,8m/3s; giới hạn mẫu/thời gian; tham khảo ST-RRT* hai chiều; chưa kiểm thử thực nghiệm |
| **Rollout né có kiểm tra** | Đề xuất A*/hướng lấy mẫu + dự báo vật động → lệnh né nếu từng đoạn hợp lệ | `dstar_mpc_controller.py`: `yield_to_moving_obstacles` | Ưu tiên ngoài vùng xã hội rồi phía sau, commitment/refuge; nhánh3s và fallback0.6s NK093. Kết quả có thể vẫn dừng khi mọi phương án bị loại |
| **Kiểm hình học liên tục và dự báo peer** | Footprint tròn + đoạn chuyển động → khoảng hở map/LiDAR/robot/vật động | `grid_clearance.py`, `peer_safety.py`, `adaptive_structure.py`, `robot_motion.py` | Swept separation, hộp ô lưới, dự báo trôi/phanh; là điều kiện chấp nhận quỹ đạo, không phải planner mới |
| **Phục hồi goal và máy trạng thái quan sát** | Sau né/map đổi → giữ goal gốc, replan; gần goal → chuỗi góc camera | `dstar_mpc_controller.py`, `social_observation.py` | Khôi phục endpoint tiếp cận/quét20cm của NK094; NK116 bổ sung coordinator cho leader tiến goal khi follower chưa tái lập đội hình |

MPC là tên nhóm phương pháp, không có nghĩa mọi triển khai dùng cùng hàm
mục tiêu/solver. DWA cũng lấy mẫu dự báo nhưng không vì thế đồng nhất với
MPC baseline. A* né cục bộ và D* Lite toàn cục có mục tiêu/phạm vi khác nhau.
Tài liệu gốc D* Lite: [Koenig–Likhachev, AAAI2002](https://idm-lab.org/bib/abstracts/papers/aaai02b.pdf).

```mermaid
flowchart TD
  G[Goal người dùng và map vật lý] --> D[D* Lite và điều phối đội hình]
  L[LiDAR từng xe và pose theo timestamp] --> M[Track vật động và TTC]
  C[Camera RGB-D leader] --> P[YOLO / YuNet / OpenPose và hình học]
  P --> S[Vùng xã hội và planning keepout]
  S --> D
  S --> Q
  D --> R[Tham chiếu3xe]
  R --> Q[Điều khiển dự báo từng xe]
  M --> A[A* điểm né và rollout khẩn cấp]
  A --> Q
  Q --> V[Kiểm map, LiDAR, peer, chuyển động và độ mới]
  V --> T[Lệnh Twist từng xe]
  T --> K[Động học bánh omni và Gazebo]
  W[Kịch bản người và ground truth] --> E[Replay / contact audit]
```

Kịch bản/pose ground truth giúp tái dựng sự kiện trong replay; nó không
được dùng làm kết quả nhận diện người/vùng TV. Vùng TV nhận diện cần bằng
chứng camera; việc robot tránh TV/giường có sẵn trên map không chứng minh perception.

### 6.3. Thuật toán nhận diện và suy vùng xã hội

| Thành phần | Phương pháp thật | Nguồn / điều chỉnh |
|---|---|---|
| Person/TV detector | YOLOv4-tiny pretrained, NMS và RGB-D localisation | [Darknet](https://github.com/AlexeyAB/darknet); URL/revision/SHA trọng số ở `models/person_detector/sources.json`; code tích hợp tại `leader_person_detector.py` |
| Landmark khuôn mặt | YuNet pretrained; hướng đầu gần đúng từ5landmark và hình học | [OpenCV Zoo](https://github.com/opencv/opencv_zoo); manifest `models/head_pose/sources.json`; chưa là mạng hồi quy yaw/pitch/roll được huấn luyện riêng |
| Khớp cơ thể | OpenPose MobileNet pretrained, khớp3D từ RGB-D, suy trục thân | [Nguồn graph đã dùng](https://github.com/quanhua92/human-pose-estimation-opencv); manifest `models/body_pose/sources.json`; không phải Part-HOE |
| Track camera | Ghép gần nhất có cổng hình học, lịch sử và fit vận tốc | `camera_people_tracking.py`; code cục bộ, không DeepSORT hay re-identification bằng appearance |
| Nhóm tương tác | Ước lượng tâm tương tác chung từ vị trí và hướng đo, bao lồi các thành viên và tâm đó | Chuyển thể hình học F-formation trong social_space_inference.py và color_attention.py |
| Hành lang xem TV | Ghép viewer–screen theo hướng nhìn, thời gian xác nhận, đoạn màn hình RGB-D và margin | `color_attention.py`; vùng hull giữa người và màn hình, nhớ theo timestamp/TTL; không phải chỉ vẽ vòng tròn quanh TV |
| Mục tiêu nhiều màu | Ngưỡng/phân nhóm màu và định vị depth; hướng chú ý tương tự | `colorful_targets.py`; heuristic tạo đề xuất, không chứng minh đó là TV |
| Người nằm / hoạt động | Hình học keypoint3D và lịch sử chuyển động khoảng10s | `human_posture.py`, `human_activity_analysis.py`; tư thế nằm không chứng minh ngủ, dừng cạnh nước không chứng minh uống |
| Bản đồ xã hội | Raster hóa hull + margin vào planning map, TTL và carve lối ra ảo | `social_costmap.py`; luật kỹ thuật của dự án, không phải một mạng deep learning mới |

Camera không trực tiếp quyết định `cmd_vel`. Nhánh tránh vật động hiện
ưu tiên LiDAR; camera tác động qua vùng xã hội/map và quan sát. Cấu hình
backend/profile có thể thay đổi việc dùng observations camera cho track.
Phải đọc `avoidance_use_camera` và launch thực tế, không suy từ camera đang hiển thị.


Vùng nói chuyện dùng hình học F-formation. Với vị trí pᵢ và hướng đơn vị dᵢ,
tâm tương tác được fit theo bình phương khoảng cách vuông góc tới các tia
hướng người. Vùng lõi bao các vị trí thành viên và tâm chung phía trước họ.
Các vòng0,15/0,30m dùng trước đây đã được bỏ, giới hạn đường kính nhóm2,5m
được thay bằng kiểm tâm chung. Cổng khoảng cách2,5m vẫn dùng để tìm cặp
ứng viên. Đây là chuyển thể hình học của khái niệm O-space/P-space, cần
kiểm chứng dữ liệu thực và hiệu chỉnh. [F-formation của Setti và cộng sự](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0123783).

Theo quy tắc mới, vùng TV kích hoạt ngay khi có người RGB-D hợp lệ phía
trước màn hình đã đo và khoảng cách người–TV trong0,4–4,5m. Hướng đầu
được dùng cho nhóm nói chuyện, còn vùng TV của cấu hình dự án dùng chiếm
chỗ. Đây là cách gán vùng hoạt động theo yêu cầu người dùng. Những người
cùng TV tạo một vùng bao chung, bộ nhớ từng người vẫn theo từng track.
Người đi ra ngoài khu phía trước được cập nhật theo vị trí mới. Màn hình
và pháp tuyến phải có bằng chứng camera. Nhánh chuyển động LiDAR vẫn xử
lý người đi tới xe.

Đệm ngoài mặc định ở launch là0,45m cho nhóm và0,40m cho TV, qua
social_group_margin/social_attention_margin. Đây là tham số kỹ thuật cần
hiệu chỉnh. Vùng lõi và đệm được áp dụng cùng hình học cho map và marker.
TV được phát sớm sau YOLO và RGB-D/TF trong lúc ước lượng đầu/thân tiếp tục.
Người vẫn cần kết quả định vị camera hợp lệ. Giới hạn góc nhìn, che khuất,
chiều sâu và thời gian suy luận tiếp tục tác động tới thời gian nhận vùng.

### 6.6. Lịch sử trước khôi phục NK116 — không phải trạng thái đang chạy

Nguồn hiện tại đã bỏ các bổ sung NK096–113 khỏi nhánh né và trở về mốc
NK094; chỉ giữ công cụ replay và thay đổi điều phối riêng ở NK116. Các
dòng lịch sử dưới đây không có nghĩa tính năng đó vẫn đang bật.

| Mốc | Thay đổi thực chất | Không được hiểu nhầm |
|---|---|---|
| NK060 | Tái dựng nguồn theo mốc NK034 từ tài liệu/nguồn còn giữ | Không phải checkout được đúng Git release NK034 đã xác minh |
| NK071–073 | Giới hạn LiDAR2m; sửa fit/fusion vận tốc và kiểm điểm né/quỹ đạo | Không thay LiDAR bằng ground truth người |
| NK076 | Sửa tìm kiếm tracking khi cần phục hồi sau né | Không chứng minh mọi trường hợp đã về goal |
| NK081 | Velocity hint đo, giả thuyết bất định, cắt luồng người và trôi/phanh | Đã bỏ prior tốc độ người tự đặt; không thêm tốc độ giả vào đo |
| NK082/084 | Chọn ngoài vùng xã hội trước, ưu tiên phía sau khi hợp lệ | Không có nghĩa luôn lùi dù phía sau bị chặn |
| NK091 | Giữ goal gốc, tìm endpoint tiếp cận nếu bị chặn; ràng buộc margin tối thiểu1cm ngoài bán kính xe | Mặc định3cm vẫn giữ; không có chế độ đưa mép xe chạm chân người |
| NK093 | Sửa pause/refuge, latch đo0.5s, fallback rollout0.6s; full scan ở20cm | Chưa sửa mất vùng TV; một lượt chưa contact không bảo đảm mọi lượt |
| NK095 / `c8af894` | Checkpoint nguồn và lượt130.801s chưa ghi contact ngoài nền | Đây là nguồn đã push; chưa hoàn tất goal/scan trong lượt đó |
| NK096, đã gỡ khỏi nguồn hiện hành | Tham chiếu leader hướng goal0.12m/s khi yield; thử quỹ đạo return3s trong budget6ms | NK101: một lượt tới XY goal, còn contact robot1/leader và cuối chưa trở lại; chưa push |

Báo cáo khoa học nên mô tả là **D* Lite + điều khiển dự báo rời rạc + đội
hình leader–follower + né A* không gian–thời gian và các luật an toàn/vùng
xã hội được điều chỉnh cho mô phỏng**. Chưa có căn cứ gọi toàn bộ là một
thuật toán mới, một bản MPC tối ưu toàn cục, hoặc một bản tái lập nguyên vẹn
công trình tham khảo. Phần đóng góp có thể báo cáo là thiết kế/tích hợp/chỉnh các luật
và kết quả đã đo, kèm baseline và giới hạn kiểm chứng.

## 7. Cây thư mục từ workspace tới từng file nguồn

Mỗi dòng `#` giải thích chức năng file/thư mục. Cây dưới liệt kê toàn bộ
file nguồn, cấu hình, test, tài liệu hướng dẫn và asset phân phối hiện có;
không mở rộng `.git`, credentials, build/cache và các lượt ghi sinh ra.
`docs/evidence/` chứa837file lịch sử nên có cây riêng tới từng file trong
[phụ lục danh mục](docs/DANH_MUC_THU_MUC_VA_FILE.md#2-cây-minh-chứng-lịch-sử).
Không dùng bản sao nguồn trong evidence thay mã runtime của hai package.

<details>
<summary>Mở cây đầy đủ file nguồn và tài nguyên</summary>

```text
three-robot-rescue/  # Workspace; hai ROS package và công cụ vận hành.
├── docs/  # Hướng dẫn theo chủ đề và minh chứng lịch sử.
│   ├── BACKUP_VA_KHOI_PHUC.md  # Tạo/kiểm backup và khôi phục nguồn.
│   ├── CHAN_DOAN_DUNG_XE.md  # Đọc lý do dừng từ diagnostics.
│   ├── CHAN_DOAN_PHIEN_CHAY.md  # Cách ghi và kiểm tra trạng thái một phiên.
│   ├── COLLISION_AUDIT.md  # Phân biệt chồng lấn ước tính và contact vật lý, cách kiểm tra.
│   ├── DANH_MUC_THU_MUC_VA_FILE.md  # Phụ lục đầy đủ file nguồn và file minh chứng, có chú giải theo vai trò.
│   ├── FILE_CAN_DOC_VA_LENH_CHAY.md  # Bảng chọn file tối thiểu theo loại lỗi và quy ước cung cấp lệnh.
│   ├── PHAT_LAI_MO_PHONG.md  # Chạy viewer và đọc lớp phủ replay.
│   ├── cleanup_2026-10-28.json  # Biên bản dọn/đổi tên lịch sử; không cấu hình thuật toán đang chạy.
│   ├── github_cleanup_2026-10-28.json  # Biên bản dọn/đổi tên lịch sử; không cấu hình thuật toán đang chạy.
│   └── rename_2026-10-28.json  # Biên bản dọn/đổi tên lịch sử; không cấu hình thuật toán đang chạy.
├── scripts/  # Công cụ vận hành/backup/replay bên ngoài ROS package.
│   ├── tests/  # Test công cụ replay/chẩn đoán.
│   │   ├── test_analyze_stop_diagnostics.py  # Kiểm thử tổng hợp chẩn đoán; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_replay_media.py  # Hợp đồng video: Range/seek, cách ly phiên, clock epoch, frame thưa và chọn cửa sổ; chưa chạy.
│   │   ├── test_replay_data.py  # Kiểm thử đọc pose/quỹ đạo/contact; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_replay_perception.py  # Kiểm thử ghi/đọc camera và vùng xã hội; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_replay_recording_picker.py  # Kiểm thử chọn bản ghi cũ; có file test chưa có nghĩa đã chạy/đã qua.
│   │   └── test_replay_sensors.py  # Kiểm thử lớp phủ LiDAR/điểm né; có file test chưa có nghĩa đã chạy/đã qua.
│   ├── analyze_stop_diagnostics.py  # Tổng hợp lý do dừng, cửa sổ cảm biến/điều khiển và dữ liệu chẩn đoán.
│   ├── create_backup.py  # Snapshot nguồn, kiểm archive/SHA-256/manifest trước sửa.
│   ├── import_perception_replay.py  # Nhập dữ liệu perception vào bản ghi phục vụ xem lại.
│   ├── prepare_github.py  # Kiểm/chuẩn bị đóng gói nguồn và loại dữ liệu cục bộ khi đưa GitHub.
│   ├── record_replay_media.py  # Giám sát launch, ghi cửa sổ Gazebo/RViz X11 và map đồng hồ wall–sim.
│   ├── replay_media.py  # Chuẩn bị camera MP4, manifest video, kiểm đường dẫn và HTTP byte range.
│   ├── replay_data.py  # Đọc/chuyển dữ liệu replay, scene, quỹ đạo và contact cho viewer.
│   ├── replay_viewer.html  # Giao diện bản ghi: thời gian, quỹ đạo, camera, LiDAR, vùng xã hội và goal.
│   ├── run_bedside_tv_demo.py  # Kịch bản vận hành demo cạnh giường/TV; không phải thuật toán nhận diện.
│   ├── run_dynamic.sh  # Source môi trường, chọn profile/launch, tạo recording và chẩn đoán mặc định.
│   ├── run_dynamic_with_logs.sh  # Wrapper tương thích để chạy động kèm log.
│   ├── run_simulation.sh  # Điểm chạy chung map1–map5, Né và D; gọi runner có ghi bản chạy.
│   └── view_replay.py  # HTTP server chọn bản ghi, export và mở trang replay.
├── social_navigation_planner/  # Package ROS2 Python: điều phối, điều khiển, né và backend đối chiếu.
│   ├── resource/  # Marker để ament tìm package.
│   │   └── social_navigation_planner  # Resource marker cho ament tìm package planner.
│   ├── social_navigation_planner/  # Mã Python importable; đây là nơi chứa phần lớn thuật toán điều hướng.
│   │   ├── __init__.py  # Đánh dấu Python package/export; không là thuật toán độc lập.
│   │   ├── adaptive_leader.py  # Hình học leader-first, chọn đội hình mở/hẹp, kiểm tra chuyển đội hình.
│   │   ├── adaptive_structure.py  # Cấu trúc ảo có tham số thời gian và swept separation; tiện ích nội suy dùng chung.
│   │   ├── dstar_mpc_controller.py  # Lõi baseline: DStarLiteGrid; ThreeRobotDStarMPC điều phối; DistributedRobotMPC điều khiển/né từng xe.
│   │   ├── formation_motion.py  # Kiểm chuyển động cả đội, cổng chờ pose đo và ghép follower vào đội hình.
│   │   ├── goal_history.py  # Ghi goal được người dùng chọn, sequence và epoch đồng hồ cho replay.
│   │   ├── grid_clearance.py  # Khoảng cách điểm/đoạn tới ô occupied; kiểm footprint tròn và biên map.
│   │   ├── independent_goal_progress.py  # NK116: leader tiến goal, follower nối vệt độc lập; không chờ ráp đội hình.
│   │   ├── leader_follower.py  # Polyline, bám vệt leader và phục hồi khoảng hở; tiến triển bị ràng buộc bởi pose đo.
│   │   ├── local_escape.py  # A* không gian–thời gian giới hạn để đề xuất điểm né sau/trái/phải; chưa trực tiếp phát cmd_vel.
│   │   ├── space_time_rrt_star.py  # RRT* không gian–thời gian cục bộ tùy chọn, chọn cha/rewiring và kiểm quỹ đạo cho MPC.
│   │   ├── moving_formation.py  # MovingAdaptiveFormation: tham chiếu đội hình di chuyển, follower catch-up và chuyển tam giác/hàng dọc.
│   │   ├── orca.py  # Kiểm vận tốc ORCA cho Né 6.
│   │   ├── moving_obstacles.py  # Gom cụm LiDAR, ghép track, ước lượng vận tốc, TTC, hợp nhất và giả thuyết vật động.
│   │   ├── peer_safety.py  # Khoảng cách robot–robot và điều kiện không làm xấu khoảng cách khi thoát vùng đệm.
│   │   ├── robot_motion.py  # Dự báo trôi/phanh từ vận tốc robot đo được; dự trữ kỹ thuật, chưa là bảo đảm cơ cấu.
│   │   ├── scan_pose_history.py  # Lưu pose theo timestamp để đưa scan về map đúng thời điểm đo.
│   │   ├── separation_recovery.py  # Tìm các bước tách robot theo thứ tự khi chúng quá gần nhau.
│   │   ├── social_observation.py  # ObservationSweep của NK094, quét nhiều góc có giới hạn; không tự nhận diện ảnh.
│   │   ├── stop_diagnostics.py  # Ghi cửa sổ trạng thái/lý do dừng; không là thuật toán né.
│   │   └── turnaround.py  # Phát hiện follower chắn tuyến; tìm thao tác nhường/quay/ghép đội có kiểm tra.
│   ├── test/  # Test của package; xem trạng thái đã chạy trong nhật ký.
│   │   ├── fixtures/  # Dữ liệu cố định dùng cho test, không phải map runtime.
│   │   │   ├── README.md  # Giải thích nguồn, cách dùng và giới hạn của thành phần/thử nghiệm trong thư mục này.
│   │   │   └── my_maze.pgm  # Ảnh occupancy fixture test; không phải vùng camera nhận diện.
│   │   ├── test_copyright.py  # Kiểm thử header giấy phép; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_escape_and_observation.py  # Kiểm thử điểm né và ngắt camera để ưu tiên tránh người; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_fast_formation_switch.py  # Kiểm thử chuyển tam giác/hàng dọc; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_flake8.py  # Kiểm thử quy tắc style Python; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_formation_recovery.py  # Kiểm thử phục hồi đội hình mắc kẹt; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_goal_approach_recovery.py  # Kiểm thử giữ goal gốc và điểm tiếp cận khi goal bị chặn; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_goal_history.py  # Kiểm thử ghi goal/sequence/clock cho replay; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_goal_scan_rotation.py  # Kiểm thử quay đủ vòng, camera8hướng và bù tốc độ quay tham chiếu; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_lidar_2m_avoidance.py  # Kiểm thử LiDAR2m, track và né với cảm biến; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_motion_consensus_and_braking.py  # Kiểm thử hợp nhất vận tốc đo và vận tốc trôi/phanh robot; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_motion_uncertainty_corridor.py  # Kiểm thử bất định vận tốc và tránh cắt trước luồng vật động; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_moving_obstacle_safety.py  # Kiểm thử vật động đi vào robot đang đứng; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_mpc_formation_motion.py  # Kiểm thử MPC/đội hình và NK107 phục hồi clearance khi thiếu reference; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_pep257.py  # Kiểm thử quy tắc docstring; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_rear_escape_preference.py  # Kiểm thử ưu tiên né phía sau và tiến triển thoát hành lang người; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_resume_tracking_after_escape.py  # Kiểm thử phục hồi tracking sau né; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_rolling_turn.py  # Kiểm thử thao tác quay/nhường để leader đi vào tuyến; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_scan_pose_history.py  # Kiểm thử pose tương ứng timestamp scan; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_social_escape_priority.py  # Kiểm thử ưu tiên né ngoài vùng xã hội; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_stop_diagnostics.py  # Kiểm thử ghi chẩn đoán dừng; có file test chưa có nghĩa đã chạy/đã qua.
│   │   └── test_independent_goal_progress.py  # NK116: không chờ follower ráp đội hình, giữ kiểm map/peer; chưa chạy.
│   ├── package.xml  # Tên package, dependency, build type và thông tin giấy phép.
│   ├── setup.cfg  # Cấu hình cài executable Python vào đường dẫn ament.
│   └── setup.py  # Đóng gói Python và khai báo ROS executable entry points.
├── social_navigation_sim/  # Package ROS2 C++/assets: Gazebo, robot, cảm biến, perception và vùng xã hội.
│   ├── config/  # Cấu hình scene, ROS bridge, DDS và controller.
│   │   ├── controller_configs/  # Tham số ros2_control của các bánh.
│   │   │   └── three_robot_controllers.yaml  # Cấu hình joint/wheel controller ros2_control của ba xe.
│   │   ├── gz_bridge/  # Topic bridge giữa Gazebo và ROS.
│   │   │   ├── leader_camera_bridge.yaml  # Ánh xạ RGB/depth/camera info của leader.
│   │   │   ├── social_dynamic_bridge.yaml  # Ánh xạ topic Gazebo↔ROS cho world động.
│   │   │   └── social_static_bridge.yaml  # Ánh xạ topic Gazebo↔ROS cho world tĩnh.
│   │   ├── fastdds_udp.xml  # Cấu hình giao tiếp DDS qua UDP, không điều khiển robot.
│   │   ├── social_dynamic_scene.json  # Thông tin bố trí/kịch bản động cho generator/marker/replay.
│   │   └── social_static_scene.json  # Thông tin bố trí cảnh tĩnh; ground truth đặt sẵn.
│   ├── launch/  # Chọn/nối node và tham số; không chứa bản thân thuật toán lõi.
│   │   ├── _graphics_backend.py  # Chọn thiết lập đồ họa phù hợp cho Gazebo/RViz.
│   │   ├── dstar_mpc.launch.py  # Khởi chạy coordinator và local controller theo backend chọn; nối map/TF/topic.
│   │   ├── social_dynamic.launch.py  # Profile môi trường động; không thay bằng một thuật toán khác.
│   │   ├── social_navigation.launch.py  # Ghép cảnh, perception, costmap và điều hướng; khai báo tham số xã hội.
│   │   ├── social_static.launch.py  # Profile môi trường tĩnh.
│   │   └── three_robot_sim.launch.py  # Khởi động Gazebo, robot_state_publisher, spawn3xe, bridge và controllers.
│   ├── map/  # Occupancy vật lý và metadata; không phải perception.
│   │   ├── social_dynamic.pgm  # Ảnh occupancy cảnh vật lý; không phải vùng camera nhận diện.
│   │   ├── social_dynamic.yaml  # Metadata bản đồ: ảnh occupancy, resolution, origin, threshold.
│   │   ├── social_static.pgm  # Ảnh occupancy cảnh vật lý; không phải vùng camera nhận diện.
│   │   ├── social_static.yaml  # Metadata bản đồ: ảnh occupancy, resolution, origin, threshold.
│   │   └── social_static_layout.svg  # Bản vẽ bố trí cảnh để kiểm tra hình học bản đồ.
│   ├── meshes/  # Mesh robot để hiển thị/hình học.
│   │   └── 3w_v2/  # Mesh các bộ phận robot omni3bánh.
│   │       ├── base_link.dae  # Mesh/hoạt ảnh base_link dùng hiển thị/hình học; không mã điều hướng.
│   │       ├── base_link.stl  # Mesh/hoạt ảnh base_link dùng hiển thị/hình học; không mã điều hướng.
│   │       ├── camera.stl  # Mesh/hoạt ảnh camera dùng hiển thị/hình học; không mã điều hướng.
│   │       ├── omni_frame.stl  # Mesh/hoạt ảnh omni_frame dùng hiển thị/hình học; không mã điều hướng.
│   │       └── roller.stl  # Mesh/hoạt ảnh roller dùng hiển thị/hình học; không mã điều hướng.
│   ├── models/  # Model3D/hoạt ảnh và trọng số pretrained; có nguồn/giấy phép riêng.
│   │   ├── body_pose/  # OpenPose MobileNet graph pretrained.
│   │   │   ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   │   │   ├── README.md  # Giải thích nguồn, cách dùng và giới hạn của thành phần/thử nghiệm trong thư mục này.
│   │   │   ├── graph_opt.pb  # Trọng số OpenPose MobileNet tải sẵn; không huấn luyện trong dự án.
│   │   │   └── sources.json  # URL nguồn, revision và SHA-256 của tài nguyên bên thứ ba.
│   │   ├── head_pose/  # YuNet pretrained từ OpenCV Zoo.
│   │   │   ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   │   │   ├── README.md  # Giải thích nguồn, cách dùng và giới hạn của thành phần/thử nghiệm trong thư mục này.
│   │   │   ├── face_detection_yunet_2022mar.onnx  # Trọng số YuNet tải sẵn; không huấn luyện trong dự án.
│   │   │   └── sources.json  # URL nguồn, revision và SHA-256 của tài nguyên bên thứ ba.
│   │   ├── person_detector/  # YOLOv4-tiny pretrained từ Darknet.
│   │   │   ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   │   │   ├── README.md  # Giải thích nguồn, cách dùng và giới hạn của thành phần/thử nghiệm trong thư mục này.
│   │   │   ├── sources.json  # URL nguồn, revision và SHA-256 của tài nguyên bên thứ ba.
│   │   │   ├── yolov4-tiny.cfg  # Kiến trúc/tham số mạng YOLOv4-tiny.
│   │   │   └── yolov4-tiny.weights  # Trọng số YOLOv4-tiny pretrained.
│   │   ├── person_standing/  # Model người đứng/ngồi và texture upstream.
│   │   │   ├── materials/  # Vật liệu model.
│   │   │   │   └── textures/  # Ảnh texture phủ bề mặt người.
│   │   │   │       ├── eyebrow001-unmodified.png  # Texture eyebrow001-unmodified của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── eyebrow001.png  # Texture eyebrow001 của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── green_eye.png  # Texture green_eye của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── jeans01_normals.png  # Texture jeans01_normals của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── jeans_basic_diffuse.png  # Texture jeans_basic_diffuse của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── male02_diffuse_black-unmodified.png  # Texture male02_diffuse_black-unmodified của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── male02_diffuse_black.png  # Texture male02_diffuse_black của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── teeth.png  # Texture teeth của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── tshirt02_normals.png  # Texture tshirt02_normals của model người; không phải ảnh input thuật toán.
│   │   │   │       ├── tshirt02_texture.png  # Texture tshirt02_texture của model người; không phải ảnh input thuật toán.
│   │   │   │       └── young_lightskinned_male_diffuse.png  # Texture young_lightskinned_male_diffuse của model người; không phải ảnh input thuật toán.
│   │   │   ├── meshes/  # Mesh robot để hiển thị/hình học.
│   │   │   │   ├── seated.dae  # Mesh/hoạt ảnh seated dùng hiển thị/hình học; không mã điều hướng.
│   │   │   │   └── standing.dae  # Mesh/hoạt ảnh standing dùng hiển thị/hình học; không mã điều hướng.
│   │   │   ├── ATTRIBUTION.md  # Ghi công và nguồn model người.
│   │   │   ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   │   │   ├── UPSTREAM_COMMIT  # Revision upstream cố định của model người.
│   │   │   ├── model.config  # Metadata nạp model Gazebo.
│   │   │   └── model.sdf  # Mô tả model và visual/collision.
│   │   └── person_talking/  # Hoạt ảnh trò chuyện upstream và bản xử lý tại chỗ.
│   │       ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   │       ├── README.md  # Giải thích nguồn, cách dùng và giới hạn của thành phần/thử nghiệm trong thư mục này.
│   │       ├── loops.json  # Thông số cắt/lặp hoạt ảnh trò chuyện.
│   │       ├── sources.json  # URL nguồn, revision và SHA-256 của tài nguyên bên thứ ba.
│   │       ├── talk_a.dae  # Mesh/hoạt ảnh talk_a dùng hiển thị/hình học; không mã điều hướng.
│   │       ├── talk_a_inplace.dae  # Mesh/hoạt ảnh talk_a_inplace dùng hiển thị/hình học; không mã điều hướng.
│   │       ├── talk_b.dae  # Mesh/hoạt ảnh talk_b dùng hiển thị/hình học; không mã điều hướng.
│   │       └── talk_b_inplace.dae  # Mesh/hoạt ảnh talk_b_inplace dùng hiển thị/hình học; không mã điều hướng.
│   ├── rviz/  # Bố cục hiển thị, không điều khiển.
│   │   ├── dstar_mpc.rviz  # Bố cục RViz tuyến/đội hình baseline; tên tương thích cho backend khác.
│   │   └── social_navigation.rviz  # Bố cục hiển thị xã hội, camera, goal và quỹ đạo.
│   ├── scripts/  # Node/thuật toán perception, vùng xã hội, sinh world và ghi replay.
│   │   ├── body_pose_estimation.py  # Suy luận keypoint OpenPose MobileNet, đưa sang 3D và ước lượng hướng thân.
│   │   ├── camera_people_tracking.py  # Track người vô danh theo hình học và dự báo vận tốc từ observations camera.
│   │   ├── color_attention.py  # Nhớ người/vật, ghép hướng nhìn, xác nhận viewer–screen theo thời gian và hết hạn vùng.
│   │   ├── colorful_targets.py  # Đề xuất vật nhiều màu và định vị đoạn màn hình TV bằng RGB-D.
│   │   ├── generate_seated_person.py  # Tạo tư thế mesh người ngồi từ tài nguyên model.
│   │   ├── generate_social_dynamic_world.py  # Sinh world/map/scene động và cấu hình chuyển động người.
│   │   ├── generate_social_static_world.py  # Sinh world/map/scene tĩnh từ bố trí đặt sẵn.
│   │   ├── generate_talking_people.py  # Xử lý hoạt ảnh trò chuyện/loop/root motion cho model.
│   │   ├── head_pose_estimation.py  # Ước lượng hướng đầu gần đúng từ landmark YuNet và hình học camera.
│   │   ├── human_activity_analysis.py  # Lịch sử RGB-D cơ thể khoảng10s để tạo giả thuyết hoạt động hình học; không nhận biết lời nói.
│   │   ├── human_posture.py  # Ứng viên tư thế nằm từ joint đo; không chứng minh người đang ngủ.
│   │   ├── leader_leg_candidates.py  # Cặp cụm LiDAR có thể là chân; không suy ra hướng đầu/thân.
│   │   ├── leader_obstacle_scan.py  # Chiếu LiDAR nhiều tầng, lọc độ cao thành LaserScan cho baseline.
│   │   ├── leader_person_detector.py  # YOLOv4-tiny/OpenCV DNN + RGB-D, TV/person, gọi ước lượng đầu/thân và phát observations.
│   │   ├── map_geometry.py  # Hình học tạo/đọc bản đồ của cảnh; không là perception.
│   │   ├── posture_proposals.py  # Đề xuất bề mặt thấp để kiểm tra; chưa gán nhãn người.
│   │   ├── replay_perception.py  # Ghi ảnh camera và vùng/trạng thái xã hội vào perception.jsonl.
│   │   ├── replay_plugin_config.py  # Cấu hình plugin replay cho world khi có yêu cầu ghi.
│   │   ├── replay_sensor_recorder.py  # Ghi scan, điểm né A* và quyết định điều hướng cho replay.
│   │   ├── rgbd_pairing.py  # Ghép RGB và depth theo timestamp; tránh dùng cặp ảnh lệch thời điểm.
│   │   ├── route_inspection.py  # Chọn hình học chưa phân loại gần tuyến để yêu cầu camera quan sát.
│   │   ├── scenario_motion.py  # Tạo/lấy mẫu tuyến và hướng người đặt sẵn; chỉ phía mô phỏng.
│   │   ├── scene_geometry.py  # Hàm dựng thành phần SDF (pose, visual, collision, material) cho generator.
│   │   ├── social_costmap.py  # Gộp vùng xã hội vào planning/keepout map, quản lý TTL, exit carving và marker.
│   │   ├── social_scene_markers.py  # Vẽ nhãn kịch bản đặt sẵn; tuyệt đối không coi là kết quả camera.
│   │   ├── social_search.py  # Máy trạng thái yêu cầu camera tìm người xem/màn hình; cooldown và giới hạn tìm kiếm.
│   │   ├── social_space_inference.py  # Hình học hướng chú ý, quan hệ cặp/nhóm, convex hull và hành lang người–màn hình.
│   │   └── vision_regions.py  # Hình học/tiện ích vùng ảnh phục vụ perception.
│   ├── src/  # Mã C++ động học/plugin Gazebo.
│   │   ├── omni_kinematics.cpp  # Động học ba bánh omni: Twist thân xe ↔ vận tốc bánh/odom; không là planner.
│   │   ├── replay_recorder.cpp  # Plugin ghi pose ground truth và contact vật lý cho replay; tách khỏi navigation.
│   │   └── social_scenario_motion.cpp  # Plugin Gazebo cập nhật chuyển động/pose người theo kịch bản.
│   ├── test/  # Test của package; xem trạng thái đã chạy trong nhật ký.
│   │   ├── test_dynamic_social.py  # Kiểm thử tính nhất quán world động và motion; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_leader_obstacle_scan.py  # Kiểm thử chiếu/lọc scan nhiều tầng; có file test chưa có nghĩa đã chạy/đã qua.
│   │   ├── test_perception_pipeline.py  # Kiểm thử chuỗi cảm biến/perception; có file test chưa có nghĩa đã chạy/đã qua.
│   │   └── test_tv_attention.py  # Kiểm thử hướng người–TV, memory và suy vùng; có file test chưa có nghĩa đã chạy/đã qua.
│   ├── urdf/  # Mô tả robot.
│   │   └── 3w_v2_multi/  # Xacro robot omni và cảm biến.
│   │       ├── base_link.urdf.xacro  # Thân robot, inertial, visual/collision và liên kết.
│   │       ├── camera.urdf.xacro  # Cấu hình/mesh camera trong robot.
│   │       ├── gazebo_plugins.urdf.xacro  # Plugin Gazebo của robot.
│   │       ├── imu.urdf.xacro  # Cảm biến IMU và frame.
│   │       ├── leader_camera.urdf.xacro  # Camera RGB-D của leader và optical frame.
│   │       ├── lidar.urdf.xacro  # Cảm biến LiDAR, giới hạn đo và cấu hình phát scan.
│   │       ├── main.urdf.xacro  # Robot gốc ghép thân, bánh, cảm biến và plugin.
│   │       ├── omni_wheel.urdf.xacro  # Macro bánh omni và liên kết động lực học bánh.
│   │       ├── roller.urdf.xacro  # Macro con lăn bánh omni và collision tiếp xúc.
│   │       └── ros2_control.urdf.xacro  # Giao diện ros2_control cho các joint bánh.
│   ├── worlds/  # Cảnh tĩnh/động có vật lý và kịch bản.
│   │   ├── social_dynamic.sdf  # Mô tả world/visual/collision/sensor/script Gazebo.
│   │   └── social_static.sdf  # Mô tả world/visual/collision/sensor/script Gazebo.
│   ├── CMakeLists.txt  # Build/cài plugin C++, kinematics, scripts và tài nguyên mô phỏng.
│   ├── LICENSE  # Giấy phép riêng thành phần; giữ attribution của tác giả upstream.
│   └── package.xml  # Tên package, dependency, build type và thông tin giấy phép.
├── .gitignore  # Loại build, log, bản ghi, backup và cấu hình riêng khỏi Git.
├── AGENTS.md  # Quy trình cho người/AI: backup, bàn giao, kiểm chứng và quyền push.
├── LICENSES.md  # Nguồn và giấy phép thành phần; planner chưa có giấy phép chung được xác định.
├── README.md  # Hướng dẫn chạy độc lập từng chế độ; kiến trúc, thuật toán và cây nguồn.
├── README_BAO_CAO_TIEN_DO.md  # So sánh kỹ thuật, kết quả kiểm chứng và giới hạn để báo cáo.
├── README_NHAT_KY_DU_AN.md  # Bàn giao hiện hành và lịch sử thay đổi NK; đọc đầu file khi đổi AI.
```

</details>

### 7.1. Thư mục sinh ra, bản ghi và cấu hình riêng trên máy

| Thư mục mẹ → thư mục/file con | Chức năng và cách dùng |
|---|---|
| `build/<package>/` → cache CMake/ament, object, test output | Sản phẩm compile; không chỉnh thuật toán ở đây |
| `install/<package>/` → `lib/`, `share/`, Python package; `install/setup.bash` | Nguồn được cài và executable ROS nạp; `--symlink-install` liên kết một phần tới nguồn; vẫn có thể cần build lại khi đổi entry point/asset/C++ |
| `log/` → `build_*`, log chạy và audit cục bộ | Nhật ký vận hành; lỗi cần đối chiếu phiên/thời gian, không phải nguồn chuẩn |
| `recordings/<profile_timestamp>/scene.json` | Scene tĩnh dùng vẽ nền; là thông tin mô phỏng đặt sẵn |
| `recordings/<...>/world_frames.jsonl` | Pose tất cả vật thể và contact vật lý từ plugin Gazebo; dùng kiểm chứng, không cấp cho perception |
| `recordings/<...>/navigation.jsonl` | Scan, đường/điểm A* và quyết định điều hướng theo timestamp |
| `recordings/<...>/perception.jsonl` | Camera, marker vùng xã hội và status thực sự đã phát; khác scene ground truth |
| `recordings/<...>/media/manifest.json` | Danh mục video và map thời gian wall–sim; không cấp cho controller |
| `recordings/<...>/media/gazebo.mp4`, `rviz.mp4` | Video hai cửa sổ X11 thực, chỉ có khi bộ ghi đủ phụ thuộc và tìm được cửa sổ |
| `recordings/<...>/media/camera_<source>_epoch<N>.mp4` | Camera dựng từ khung đã lưu theo timestamp sim, tách epoch; không tạo khung mới trong khoảng thiếu |
| `recordings/<...>/goals.jsonl` | Điểm goal đã chọn và thời điểm chọn |
| `recordings/<...>/diagnostics_config.json` | Profile/backend, nguồn và hash phiên để biết đang chạy mã nào |
| `recordings/<...>/stop_robot1.jsonl`, `stop_robot2.jsonl`, `stop_robot3.jsonl` | Pose/command, track, lý do dừng, kiểm tra bị loại của từng xe |
| `recordings/<...>/stop_coordinator.jsonl` | Trạng thái goal, reference, quan sát và điều phối |
| `recordings/<...>/navigation_status.json`, `perception_status.json` | Trạng thái bộ ghi; không là quyết định planner |
| `recordings/<...>/stop_analysis.json` nếu người dùng tạo | Kết quả phân tích offline, không tự có trong mọi bản ghi |
| `backups/<timestamp_reason>/source.tar.gz` | Snapshot nguồn trước sửa, không phải dữ liệu một lượt mô phỏng |
| `backups/<...>/manifest.json`, `git-status.txt` | Danh sách/hash nguồn, hash archive, revision và trạng thái Git khi backup |
| `backups/README.md`, `COLCON_IGNORE` | Hướng dẫn snapshot và ngăn colcon coi backup là package |
| `.git/` | Lịch sử commit/branch/index/remote; không sửa trực tiếp |
| `.agents/`, `.codex/` | Cấu hình riêng công cụ AI; không dùng làm thuật toán runtime, không đọc/đưa credentials lên GitHub |
| `.pytest_cache/`, `**/__pycache__/` | Cache test/Python; không nguồn, có thể được tạo lại |

Các lượt recording/build thay đổi theo mỗi lần chạy nên bảng mô tả schema
thay cho việc đưa mọi log/file nhị phân sinh ra vào README. Cây nguồn ở trên
là snapshot danh mục NK097; khi thêm/bớt file phải cập nhật chú giải cùng
nhóm thay đổi, không có dịch vụ nền tự duy trì cây này.

### 7.2. Muốn sửa một hành vi thì đọc ở đâu trước?

| Muốn kiểm tra/sửa | Vị trí đầu tiên |
|---|---|
| Đường toàn cục đi vòng vật cản | `DStarLiteGrid`, `ThreeRobotDStarMPC.plan` trong `dstar_mpc_controller.py` |
| Xe chọn bên né hoặc đứng khi người tới | `local_escape.py`, `yield_to_moving_obstacles`; đối chiếu `moving_obstacles.py` và rejected checks |
| Vận tốc người đo sai | `MotionTracks`, `select_lidar_tracks`, `scan_pose_history.py` |
| Điểm né xong nhưng chưa trở lại goal | `moving_safety_callback`, `publish_reference`, `yielding_return_rows`, `try_yielding_route_return` |
| Tam giác/hàng dọc, follower không bắt kịp | `moving_formation.py`, `adaptive_leader.py`, `leader_follower.py` |
| Leader quay quanh goal | `maybe_start_goal_scan`, `finish_observation` và `ObservationSweep` |
| Vùng TV/nhóm biến mất | `ColorAttention.observe_people`, `contradicted`, `prune`, `regions`; `social_costmap.tick`, `zone_memory` |
| Người đi sai hướng/hoạt ảnh | `social_scenario_motion.cpp`, generator world, model animation; không chỉnh detector để sửa kịch bản |
| Đổi thuật toán đối chiếu | `escape_methods.py` và `global_route_methods.py` |
| Chỉ đổi giao diện bản ghi | `scripts/replay_viewer.html`, `view_replay.py`, `replay_data.py` |

Danh mục chi tiết minh chứng: [DANH_MUC_THU_MUC_VA_FILE.md](docs/DANH_MUC_THU_MUC_VA_FILE.md).
Quy tắc chọn ít file đúng loại lỗi: [FILE_CAN_DOC_VA_LENH_CHAY.md](docs/FILE_CAN_DOC_VA_LENH_CHAY.md).

Thông số NK177: LiDAR vật lý cả3xe12m/5,5Hz, camera yêu cầu quan sát trong3m
qua `social_inspect_obstacles:=true` (mặc định). Cần bật `leader_camera`,
`person_detection`, `social_observation` và `social_auto_observe` để pipeline
quan sát hoạt động. Đây là thay đổi nguồn chưa kiểm thử Gazebo; tầm cảm biến
không đồng nghĩa mọi lớp điều hướng dùng toàn bộ12m.

Nhận diện TV hiện lưu màn hình qua các lần camera quay đi, đo phần nhìn
thấy khi cắt mép và xét nón hướng đầu/thân. Bản ghi có attention_debug
với lý do thiếu màn hình, thiếu hướng hoặc người phía sau. Nguồn mới đã
kiểm cú pháp, chưa kiểm chứng Gazebo. Phần tái thiết nhận diện còn tiếp tục.

Ước lượng người hiện ưu tiên hướng đầu đạt kiểm tra chất lượng. Khi thiếu
hướng đầu, cần cả trục vai và hông phù hợp mới dùng hướng thân. Khi chỉ
thấy một bên mặt, bộ ước lượng khớp mũi–mắt–tai RGB-D với mô hình mặt
3D gần đúng. Kết quả cần đủ hạng hình học, scale0,6–1,6, sai số RMS<=2,5cm
và trục đầu lệch phương đứng tối đa45độ. Khi đủ hai
vai RGB-D, vị trí người lấy trung điểm vai và ghi nguồn `shoulder_midpoint`.
Các ảnh thiếu vai dùng số đo bề mặt với nhãn `visible_surface`.
Ngân sách suy luận body được luân phiên qua các người trong ảnh để người
ngồi nhỏ phía xa có lượt xử lý. Việc chuyển nguồn đầu/thân bắt đầu lại
chuỗi ổn định của bộ theo dõi hướng.

Quan hệ người–TV dùng vị trí tương đối, mặt trước và đoạn màn hình đo
được, cùng hướng người trong hệ `map`. Tên người, thứ tự trái/phải và tọa
độ của map mẫu không tham gia quyết định. Ngưỡng hướng đầu/thân hiện là
12/20 độ, nhánh profile fit dùng20độ, chất lượng tối thiểu0,65.
Các giá trị này cần hiệu chỉnh bằng
kiểm thử ảnh. Người mới được đo ở phía trước TV trong tầm camera chủ động
3m mà thiếu hướng hoặc hướng thân lệch màn hình được yêu cầu nhìn lại.
Nhiệm vụ tìm màn hình chỉ kết thúc khi có bằng chứng xem màn hình.

Nhiệm vụ xác minh hướng người đang chạy được giữ đến khi hoàn tất hoặc
hết hạn. Camera giữ góc nhìn người tối thiểu1,8giây mô phỏng để tích lũy
nhiều capture. Watchdog ảnh dùng tuổi mô phỏng<1s khi bắt đầu, <2s khi
quan sát và cửa sổ wall-time thích nghi theo nhịp capture, tối đa15s.
Các ca kiểm watchdog và profile fit nằm trong bộ lệnh test mục4.4.

Khi xác minh người xem TV, yêu cầu có `require_evidence=true`. Camera giữ
góc nhìn tới khi nhận lệnh hoàn tất từ bằng chứng hoặc hết deadline8giây
mô phỏng. Detector dành một slot pose cho người được yêu cầu, ghép bằng
RGB-D/TF tới điểm mục tiêu trong0,75m và ưu tiên bbox toàn thân chứa bbox
đầu trùng. Các slot còn lại luân phiên qua người khác. Bản ghi body có
`pose_focus` và `body_priority` để tra crop đã được ưu tiên. Nguồn mới
chưa kiểm chứng Gazebo, chất lượng landmark vẫn cần đủ ba capture hợp lệ.

Tracker người giữ cả điểm RGB-D gốc và điểm tham chiếu chuyển động.
Khi độ cao điểm đo đổi hơn0,20m, hệ tạo hoặc dùng lại tham chiếu có offset
XY, giới hạn4tham chiếu mỗi track. Tham chiếu mới được hiệu chỉnh theo
vị trí/vận tốc trước đó rồi bắt đầu lại cửa sổ ước lượng vận tốc. Các
tham chiếu đã hiệu chỉnh dùng chung lịch khi ảnh đổi qua lại thân/đầu.
Vùng vật cản camera dùng điểm đo gốc. Bộ nhớ tương tác dùng điểm tham
chiếu đã chuẩn hóa để hạn chế nhảy vị trí khi crop đổi giữa thân và đầu.

Người xem đã xác nhận cần được theo dõi rời anchor ít nhất0,40m qua
3capture khác nhau, kéo dài tối thiểu0,60s trước khi retire do dịch chuyển.
Sau hiệu chỉnh tham chiếu mới,0,80s đầu giữ trạng thái chờ xác minh. Đây là ngưỡng
xác minh người rời chỗ, cần hiệu chỉnh bằng lượt chạy mới. Người đi ngang
được xử lý theo track riêng. Debug có motion/departure và viewer_departures
để tra vận tốc, điểm gốc/tham chiếu và lý do xóa theo capture.

Coordinator phát mảng pose khi có định vị mới, giới hạn25Hz theo nguồn.
Các pose được nội suy về cùng timestamp. MPC giữ hàng đợi pose10mẫu,
retry scan đã chờ khi pose đến và loại timestamp pose lặp/cũ. Điều kiện
scan/state được dùng cho lệnh MPC yêu cầu tuổi tối đa0,300001s. Nguồn
đã kiểm cú pháp, chưa build, chạy test hoặc kiểm chứng Gazebo sau sửa.

Bản ghi mới bổ sung `body_observations` và `screen_observations` trong
`perception.jsonl`, chứa pixel khớp, depth, độ phân tán depth, tọa độ 3D,
nguồn vị trí/hướng và intrinsics/TF tại capture. `attention_debug` phát thêm
khi tập vùng TV thay đổi để tra đúng lần xác nhận. Nguồn đã kiểm cú pháp,
chưa build hoặc chạy Gazebo cho thay đổi này. Đổi map vẫn cần camera RGB-D
và TF tại thời điểm chụp hợp lệ, ảnh đủ thấy mặt màn hình và người xem.

Vùng TV đã xác nhận được giữ khi mới gặp một mẫu hướng mâu thuẫn.
Cơ chế xác minh yêu cầu ít nhất 3 ảnh mới trong tối thiểu 0,6s trước khi
xóa vùng do hướng nhìn. Một mẫu phù hợp sẽ xóa bộ đếm. Khoảng trống giữa
hai mẫu lớn hơn 1,5s bắt đầu lại chuỗi, số đo cũ từ 2s không xác nhận xóa.
Bản ghi `attention_debug` có `verification_state`, `contradiction_hits`,
`contradiction_span_s`, `screen_front` và `screen_segment`.
Nguồn đã kiểm cú pháp, cần build và chạy phiên mới để kiểm chứng hành vi.

Khi hướng thân mâu thuẫn với vùng TV đã xác nhận, camera được yêu cầu
kiểm tra lại hướng đầu. Vùng được giữ khi số đo người mới dưới1s vẫn
nằm trong20cm quanh vị trí xác nhận. Việc xóa do hướng nhìn cần bằng
chứng đầu qua nhiều ảnh, người rời vị trí được xử lý theo track riêng.
Nguồn mới đã kiểm cú pháp, cần build và kiểm chứng trên lượt chạy mới.

Vùng nói chuyện dùng các cặp có ít nhất một hướng đo được hướng về
người kia trong45độ, hướng mới dưới5s, vị trí hai người mới dưới10s và
ít nhất3ảnh trong0,6s. Mất hướng tạm thời giữ vùng đến thời hạn bộ nhớ. Các tương tác đã xác nhận được gom thành nhóm có đường kính tối đa2,5m.
Vùng bao quanh các người và khoảng tương tác giữa nhóm, có viền đệm.
Các quan hệ nối dài qua người ở xa được xử lý thành nhóm riêng. Nguồn mới cần build và kiểm chứng.

Biên nhóm nói chuyện bao quanh các đĩa vị trí người bán kính0,15m và
khoảng tương tác trung tâm bán kính0,30m, sau đó cộng group_margin.
Đây là tham số kỹ thuật ban đầu cần kiểm chứng hình dạng trong mô phỏng.
