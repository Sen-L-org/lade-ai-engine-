# LaDe AI Engine — Spatio-Temporal Logistics & Trajectory Modeling

Hệ thống phân tích nhật ký sự kiện (Event Logs), khôi phục cấu trúc không gian ẩn và mô hình hóa dự đoán lộ trình / thời gian hoàn thành (Next-Stop Route Prediction & ETA) trên bộ dữ liệu **LaDe (Last-mile Delivery)** của Cainiao AI, trọng tâm giải quyết đặc thù địa hình phức tạp tại **Trùng Khánh (Chongqing)**.

---

## 1. Bản thể học Thực thể & Phạm vi Bài toán (Entity Ontology)

Dữ liệu gốc là tập nhật ký sự kiện rời rạc kết hợp chuỗi tọa độ GPS, không chứa danh mục khách hàng, sở thích giao nhận hay bảng tọa độ bưu cục tĩnh. Do đó, toàn bộ hệ thống được mô hình hóa thuần túy từ các thực thể quan sát được trong dữ liệu:

1. **Đơn hàng (`order_id`) — Ràng buộc Mục tiêu (Spatial-Temporal Target):**
   - *Bản chất:* Thực thể bị động đóng vai trò là **đích đến không gian** (`lat`, `lng`, `aoi_id`) kèm **ràng buộc thời gian** (`accept_time` ở chiều giao; `time_window_start / end` ở chiều lấy).
   - *Phạm vi trách nhiệm:* Bài toán không mô hình hóa hành vi người nhận mà tập trung vào việc **tiếp cận đúng vùng tọa độ mục tiêu** của đơn hàng và hoàn tất chuyển trạng thái.

2. **Shipper (`courier_id` / `postman_id`) — Tác nhân Thực thi (Reactive-then-Active Executor):**
   - *Bản chất:* Vận hành theo cơ chế **bị động trong thế chủ động**. Ở pha đầu, shipper bị động tiếp nhận luồng mục tiêu phát sinh; sau khi nắm giữ tập đơn, shipper chủ động tối ưu thứ tự di chuyển (`traj_20s`) và tác động ngược lại lên từng đơn hàng để kết thúc vòng đời (`delivery_time` / `pickup_time`).
   - *Dấu vết dữ liệu:* Thực thể duy nhất sở hữu chuỗi trạng thái liên tục theo thời gian và lịch sử tác nghiệp.

3. **Cấu trúc Không gian Ẩn & Hạ tầng (Latent Spatial Infrastructure):**
   - **Điểm xuất phát ẩn (Latent Hubs / Depots):** Dữ liệu không cung cấp tọa độ bưu cục (`region_id` / `from_dipan_id` chỉ là mã vùng). Vị trí và số lượng điểm tập kết thực tế được khôi phục từ phân bố đám mây ping đầu ngày và cụm `accept_gps` mật độ cao bằng thuật toán gom cụm phi tham số (không giả định trước số cụm \(K\)).
   - **Môi trường mạng lưới (`roads.csv` & `aoi_id`):** Ràng buộc tốc độ di chuyển thực tế và bán kính sai lệch giữa tọa độ mục tiêu với tọa độ hoàn thành thực tế.

---

## 2. Kế hoạch Thực nghiệm EDA 4 Giai đoạn (Data-First Roadmap)

Toàn bộ quá trình thăm dò dữ liệu tuân thủ nguyên tắc **thống kê phân phối thực nghiệm trên Event Log & Vector Trajectory trước khi áp đặt tri thức miền hoặc bản đồ**:

- [x] **Giai đoạn 1: Giải phẫu Event Log & Kiểm toán Toàn vẹn Dữ liệu**
  - Thống kê quy mô, tỷ lệ khuyết thiếu và khóa quy tắc ánh xạ giữa nhánh bảng thành phố (`courier_id`, WGS84 độ) với nhánh bảng quỹ đạo (`postman_id` MD5, tọa độ mét phẳng).
  - Kiểm toán tính nhân quả thời gian (`accept_time <= delivery_time / pickup_time`), lọc nhiễu định vị `(0, 0)` và đo độ trễ đồng bộ thiết bị (`gps_lag = *_gps_time - *_time`).

- [ ] **Giai đoạn 2: Khôi phục Cấu trúc Không gian Ẩn (Latent Hub & AOI Discovery)**
  - Gom cụm theo mật độ (DBSCAN / HDBSCAN) trên tập điểm xuất phát đầu ngày (`first ping of day`) và tọa độ nhận đơn (`accept_gps`) để xác định phân bố các điểm tập kết/bưu cục mà không cần biết trước số lượng trạm.
  - Tính bán kính sai lệch đặc trưng (`R_prior`) theo từng `aoi_id` và đối chứng giữa Trùng Khánh với 4 thành phố đồng bằng (Hàng Châu, Thượng Hải, Yên Đài, Cát Lâm).

- [ ] **Giai đoạn 3: Thống kê Động học Bị động → Chủ động của Shipper**
  - *Pha bị động:* Đo tần suất đơn đổ về theo khung giờ, kích thước lô đơn gom cùng lúc (batch size) và tải trọng đơn/ngày của từng shipper.
  - *Pha chủ động:* Phân tích nhịp lấy mẫu (\(\Delta t \approx 20\text{s}\) vs. rớt ping), phổ bước dịch chuyển vector Euclid (\(\Delta d\) tính bằng mét) và phân phối thời lượng các chuỗi đứng yên liên tục (\(\le 10\text{ m}\)) để tìm ngưỡng tách tự nhiên giữa *dừng tác nghiệp ngắn (20–40s)* và *dừng giao/nhận phức tạp (1–5+ phút)*.

- [ ] **Giai đoạn 4: Tái tạo Chuỗi Phục vụ & Chốt Kiến trúc Mô hình**
  - Chiếu mốc `delivery_time` / `pickup_time` lên chuỗi dừng của shipper để tái tạo **thứ tự ghé điểm thực tế (Actual Visit Sequence)**, đối chiếu với mạng lưới đường bộ `roads.csv`.
  - Chốt nhãn sạch (Clean Ground-Truth) và thiết kế pipeline cho 2 bài toán cốt lõi: **Next-Stop Prediction** và **ETA Prediction** (tách riêng *Travel Time* và *Service Dwell Time*).

---

## 3. Cấu trúc Thư mục & Danh mục 17 Bảng Dữ liệu (`Cainiao-AI/LaDe`)

Toàn bộ dữ liệu thô (~2.88 GB trên Hugging Face) gồm 17 bảng dữ liệu (~10.6 triệu đơn hàng và 51.12 triệu ping quỹ đạo):

```text
LaDe/
├── courier_detailed_trajectory.zip          # (152.6 MB) Bản rút gọn quỹ đạo GPS chi tiết (8.88M pings)
├── delivery_five_cities.csv                  # (129.3 MB) Tập mẫu giao hàng gộp 5 thành phố (472k đơn)
├── pickup_five_cities.csv                    # (146.9 MB) Tập mẫu lấy hàng gộp 5 thành phố (531k đơn)
├── data_with_trajectory_20s/
│   ├── courier_detailed_trajectory_20s.pkl.xz  # (418.3 MB) Toàn bộ quỹ đạo GPS chu kỳ ~20s (51.12M pings)
│   ├── delivery_five_cities.pkl.xz             # (32.5 MB) Bảng đơn giao hàng có khóa nối với quỹ đạo 20s
│   └── pickup_five_cities.pkl.xz               # (39.4 MB) Bảng đơn lấy hàng có khóa nối với quỹ đạo 20s
├── delivery/                                 # Dữ liệu giao hàng đầy đủ tách theo thành phố (LaDe-D)
│   ├── delivery_cq.csv                       # (138.3 MB) Trùng Khánh (Chongqing) — 931,351 đơn
│   ├── delivery_hz.csv                       # (273.6 MB) Hàng Châu (Hangzhou) — 1,861,600 đơn
│   ├── delivery_sh.csv                       # (217.5 MB) Thượng Hải (Shanghai) — 1,483,864 đơn
│   ├── delivery_yt.csv                       # (30.1 MB) Yên Đài (Yantai) — 206,431 đơn
│   └── delivery_jl.csv                       # (4.5 MB) Cát Lâm (Jilin) — 31,415 đơn
├── pickup/                                   # Dữ liệu lấy hàng đầy đủ tách theo thành phố (LaDe-P)
│   ├── pickup_cq.csv                         # (181.7 MB) Trùng Khánh (Chongqing) — 1,172,703 đơn
│   ├── pickup_hz.csv                         # (320.3 MB) Hàng Châu (Hangzhou) — 2,130,456 đơn
│   ├── pickup_sh.csv                         # (217.8 MB) Thượng Hải (Shanghai) — 1,424,406 đơn
│   ├── pickup_yt.csv                         # (181.4 MB) Yên Đài (Yantai) — 1,146,781 đơn
│   └── pickup_jl.csv                         # (41.8 MB) Cát Lâm (Jilin) — 261,801 đơn
└── road-network/
    └── roads.csv                             # (221.0 MB) Đồ thị mạng lưới đường bộ OSM (531,280 đoạn đường)
```

### Chi tiết Schema & Quy mô từng bảng

| Nhóm bảng | Tên bảng | Số dòng | Số cột | Danh sách cột chính |
|---|---|---:|---:|---|
| Giao hàng theo TP | `delivery_cq, hz, sh, yt, jl` | 4,514,661 (CQ: 931,351) | 17 | order_id, region_id, city, courier_id, lng, lat, aoi_id, aoi_type, accept_time, accept_gps_time, accept_gps_lng, accept_gps_lat, delivery_time, delivery_gps_time, delivery_gps_lng, delivery_gps_lat, ds |
| Lấy hàng theo TP | `pickup_cq, hz, sh, yt, jl` | 6,136,147 (CQ: 1,172,703) | 19 | order_id, region_id, city, courier_id, accept_time, time_window_start, time_window_end, lng, lat, aoi_id, aoi_type, pickup_time, pickup_gps_time, pickup_gps_lng, pickup_gps_lat, accept_gps_time, accept_gps_lng, accept_gps_lat, ds |
| Cầu nối Quỹ đạo | `delivery_traj_pkl / delivery_five_cities` | 934,299 / 472,419 | 15 | order_id, from_dipan_id, from_city_name, delivery_user_id, poi_lng, poi_lat, aoi_id, typecode, receipt_time, receipt_lng, receipt_lat, sign_time, sign_lng, sign_lat, ds |
| Cầu nối Quỹ đạo | `pickup_traj_pkl / pickup_five_cities` | 1,123,309 / 531,115 | 19 | order_id, from_dipan_id, from_city_name, delivery_user_id, accept_time, book_start_time, expect_got_time, poi_lng, poi_lat, aoi_id, typecode, got_time, got_gps_time, got_gps_lng, got_gps_lat, accept_gps_time, accept_gps_lng, accept_gps_lat, ds |
| Quỹ đạo GPS | `traj_20s / zip_courier_detailed_trajectory` | 51,122,257 / 8,888,199 | 5 | ds, postman_id, gps_time, lat, lng |
| Hạ tầng Đường | `roads` | 531,280 | 12 | osm_id, code, fclass, name, ref, oneway, maxspeed, layer, bridge, tunnel, city, geometry |

---

## 4. Quy tắc Tiền xử lý Bắt buộc (Data Engineering Caveats)

### 4.1. Ánh xạ 2 hệ định danh Shipper

`courier_id` (số nguyên ở các file thành phố) và `postman_id` / `delivery_user_id` (chuỗi băm MD5 32 ký tự ở nhóm quỹ đạo) không khớp trực tiếp.

Phải lọc `delivery_user_id` theo `from_city_name` trong `*_traj_pkl` trước khi truy vấn `postman_id` trong `traj_20s`.

### 4.2. Hệ tọa độ mét phẳng trong `traj_20s`

Cột `lat` (`[0, 4.31e6]`) và `lng` (`[0, 4.06e6]`) đã được chiếu sang hệ mét phẳng để ẩn danh tọa độ tuyệt đối.

Cần lọc bỏ nhiễu `(0, 0)` bằng điều kiện `lat > 1000` và `lng > 1000`, đồng thời tính bước dịch chuyển bằng khoảng cách Euclid:

```python
distance = np.hypot(dx, dy)
```

Không sử dụng Haversine.

### 4.3. Khuyết năm trong chuỗi thời gian (`MM-DD HH:MM:SS`)

Toàn bộ cột thời gian phải ghép tiền tố năm giả định (ví dụ `"2022-"`) trước khi gọi:

```python
pd.to_datetime(
    time_string,
    format="%Y-%m-%d %H:%M:%S"
)
```

### 4.4. Cột WKT không bọc ngoặc kép trong `roads.csv`

Cột `geometry` (`LINESTRING(...)`) chứa dấu phẩy ngăn cách tọa độ đỉnh nên phải đọc bằng cách tách tối đa 11 dấu phẩy đầu tiên trên mỗi dòng:

```python
line.split(sep, 11)
```

### 4.5. Từ điển ánh xạ cột nghiệp vụ

| Ý nghĩa nghiệp vụ | Bảng thành phố | Bảng 5 thành phố |
|---|---|---|
| Tọa độ mục tiêu | `(lat, lng)` | `(poi_lat, poi_lng)` |
| Nhận đơn | `accept_time` | `receipt_time` |
| Hoàn thành giao | `delivery_time` | `sign_time` |
| Hoàn thành lấy | `pickup_time` | `got_time` |

---

## 5. Kết quả Kiểm toán Bước đầu — Trùng Khánh (`delivery_cq`)

### 5.1. Quy mô thực thể

| Chỉ số | Kết quả |
|---|---:|
| Số mục tiêu đơn hàng | 931,351 |
| Số shipper tác nghiệp | 1,494 |
| Số cụm khu vực (`aoi_id`) | 17,451 |

### 5.2. Hiện tượng lệch điểm tiếp cận (Gate/Post Offset)

**11.77% (~109,620 đơn hàng)** có tọa độ hoàn thành thực tế (`delivery_gps`) văng khỏi ngưỡng bán kính chuẩn `R_prior` của chính `aoi_id` đó.

Ở các cụm địa hình dốc điển hình (`aoi_id` 55571, 19600), trung vị khoảng cách lệch lên tới **815 m – 1,011 m**, xác nhận việc shipper hoàn tất tác nghiệp tại các điểm tập kết dưới chân dốc thay vì tiếp cận trực tiếp tọa độ mục tiêu.

---
