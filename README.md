# LaDe AI Engine — Spatio-Temporal Logistics & Trajectory Modeling

Hệ thống phân tích, chuẩn hóa dữ liệu và mô hình hóa dự đoán lộ trình / thời gian giao nhận (Route Prediction & ETA) trên bộ dữ liệu thực tế **LaDe (Last-mile Delivery)** của Cainiao AI, tập trung chuyên sâu vào đặc thù địa hình phức tạp tại **Trùng Khánh (Chongqing)**.

---

## 1. Cấu trúc thư mục dữ liệu gốc (`Cainiao-AI/LaDe`)

Toàn bộ dữ liệu thô (~2.88 GB trên Hugging Face) được tổ chức thành 4 nhóm chính:

```text
LaDe/
├── courier_detailed_trajectory.zip
├── delivery_five_cities.csv
├── pickup_five_cities.csv
├── data_with_trajectory_20s/
│   ├── courier_detailed_trajectory_20s.pkl.xz
│   ├── delivery_five_cities.pkl.xz
│   └── pickup_five_cities.pkl.xz
├── delivery/
│   ├── delivery_cq.csv
│   ├── delivery_hz.csv
│   ├── delivery_sh.csv
│   ├── delivery_yt.csv
│   └── delivery_jl.csv
├── pickup/
│   ├── pickup_cq.csv
│   ├── pickup_hz.csv
│   ├── pickup_sh.csv
│   ├── pickup_yt.csv
│   └── pickup_jl.csv
└── road-network/
    └── roads.csv
```

### Chi tiết dung lượng dữ liệu

| Tệp dữ liệu | Dung lượng | Mô tả |
|---|---:|---|
| `courier_detailed_trajectory.zip` | 152.6 MB | Bản rút gọn quỹ đạo GPS, 8.88M pings |
| `delivery_five_cities.csv` | 129.3 MB | Tập mẫu giao hàng gộp 5 thành phố, 472k đơn |
| `pickup_five_cities.csv` | 146.9 MB | Tập mẫu lấy hàng gộp 5 thành phố, 531k đơn |
| `courier_detailed_trajectory_20s.pkl.xz` | 418.3 MB | Quỹ đạo GPS chu kỳ ~20 giây, 51.12M pings |
| `delivery_five_cities.pkl.xz` | 32.5 MB | Bảng đơn giao hàng có khóa nối với quỹ đạo 20s |
| `pickup_five_cities.pkl.xz` | 39.4 MB | Bảng đơn lấy hàng có khóa nối với quỹ đạo 20s |
| `roads.csv` | 221.0 MB | Đồ thị mạng lưới đường bộ OSM, 531,280 đoạn đường |

### Dữ liệu giao hàng đầy đủ (LaDe-D)

| Thành phố | Tệp dữ liệu | Số đơn | Dung lượng |
|---|---|---:|---:|
| Trùng Khánh (Chongqing) | `delivery_cq.csv` | 931,351 | 138.3 MB |
| Hàng Châu (Hangzhou) | `delivery_hz.csv` | 1,861,600 | 273.6 MB |
| Thượng Hải (Shanghai) | `delivery_sh.csv` | 1,483,864 | 217.5 MB |
| Yên Đài (Yantai) | `delivery_yt.csv` | 206,431 | 30.1 MB |
| Cát Lâm (Jilin) | `delivery_jl.csv` | 31,415 | 4.5 MB |

### Dữ liệu lấy hàng đầy đủ (LaDe-P)

| Thành phố | Tệp dữ liệu | Số đơn | Dung lượng |
|---|---|---:|---:|
| Trùng Khánh (Chongqing) | `pickup_cq.csv` | 1,172,703 | 181.7 MB |
| Hàng Châu (Hangzhou) | `pickup_hz.csv` | 2,130,456 | 320.3 MB |
| Thượng Hải (Shanghai) | `pickup_sh.csv` | 1,424,406 | 217.8 MB |
| Yên Đài (Yantai) | `pickup_yt.csv` | 1,146,781 | 181.4 MB |
| Cát Lâm (Jilin) | `pickup_jl.csv` | 261,801 | 41.8 MB |

---

## 2. Thống kê quy mô và Schema chi tiết (17 bảng dữ liệu)

### A. Nhóm dữ liệu đơn hàng tách theo thành phố

Các bảng `delivery/*.csv` và `pickup/*.csv` sử dụng định danh shipper dạng số nguyên (`courier_id`) và tọa độ địa lý chuẩn WGS84 (`lat`, `lng` tính bằng độ).

#### Delivery

| Bảng dữ liệu | Số dòng | Số cột | RAM (Pandas) | Schema |
|---|---:|---:|---:|---|
| `delivery_cq` | 931,351 | 17 | 120.8 MB | order_id, region_id, city, courier_id, lng, lat, aoi_id, aoi_type, accept_time, accept_gps_time, accept_gps_lng, accept_gps_lat, delivery_time, delivery_gps_time, delivery_gps_lng, delivery_gps_lat, ds |
| `delivery_hz` | 1,861,600 | 17 | 241.4 MB | Cùng schema với delivery_cq |
| `delivery_sh` | 1,483,864 | 17 | 192.5 MB | Cùng schema với delivery_cq |
| `delivery_yt` | 206,431 | 17 | 26.8 MB | Cùng schema với delivery_cq |
| `delivery_jl` | 31,415 | 17 | 4.1 MB | Cùng schema với delivery_cq |

#### Pickup

| Bảng dữ liệu | Số dòng | Số cột | RAM (Pandas) | Schema |
|---|---:|---:|---:|---|
| `pickup_cq` | 1,172,703 | 19 | 170.0 MB | order_id, region_id, city, courier_id, accept_time, time_window_start, time_window_end, lng, lat, aoi_id, aoi_type, pickup_time, pickup_gps_time, pickup_gps_lng, pickup_gps_lat, accept_gps_time, accept_gps_lng, accept_gps_lat, ds |
| `pickup_hz` | 2,130,456 | 19 | 308.8 MB | Cùng schema với pickup_cq |
| `pickup_sh` | 1,424,406 | 19 | 206.5 MB | Cùng schema với pickup_cq |
| `pickup_yt` | 1,146,781 | 19 | 166.2 MB | Cùng schema với pickup_cq |
| `pickup_jl` | 261,801 | 19 | 38.0 MB | Cùng schema với pickup_cq |

### B. Nhóm dữ liệu gộp 5 thành phố và cầu nối quỹ đạo

Nhóm dữ liệu này sử dụng định danh shipper đã băm MD5 (`delivery_user_id` / `postman_id`) và thuật ngữ nghiệp vụ gốc của Cainiao (`receipt_*`, `sign_*`, `got_*`, `poi_*`).

| Bảng dữ liệu | Số dòng | Số cột | RAM (Pandas) | Schema |
|---|---:|---:|---:|---|
| `delivery_five_cities` | 472,419 | 15 | 54.1 MB | order_id, from_dipan_id, from_city_name, delivery_user_id, poi_lng, poi_lat, aoi_id, typecode, receipt_time, receipt_lng, receipt_lat, sign_time, sign_lng, sign_lat, ds |
| `pickup_five_cities` | 531,115 | 19 | 77.0 MB | order_id, from_dipan_id, from_city_name, delivery_user_id, accept_time, book_start_time, expect_got_time, poi_lng, poi_lat, aoi_id, typecode, got_time, got_gps_time, got_gps_lng, got_gps_lat, accept_gps_time, accept_gps_lng, accept_gps_lat, ds |
| `delivery_traj_pkl` | 934,299 | 15 | 106.9 MB | Cùng schema với delivery_five_cities, dùng để map delivery_user_id sang thành phố |
| `pickup_traj_pkl` | 1,123,309 | 19 | 162.8 MB | Cùng schema với pickup_five_cities, dùng để map delivery_user_id sang thành phố |
| `traj_20s` | 51,122,257 | 5 | 1,950.2 MB | ds, postman_id, gps_time, lat, lng |
| `zip_courier_detailed_trajectory` | 8,888,199 | 5 | 339.1 MB | ds, postman_id, gps_time, lat, lng |

### C. Mạng lưới đường bộ

Nguồn: `road-network/roads.csv`

| Bảng dữ liệu | Số dòng | Số cột | RAM (Pandas) | Schema |
|---|---:|---:|---:|---|
| `roads` | 531,280 | 12 | 48.6 MB | osm_id, code, fclass, name, ref, oneway, maxspeed, layer, bridge, tunnel, city, geometry |

---

## 3. Lưu ý kỹ thuật quan trọng khi tiền xử lý (Data Engineering Pitfalls)

### 3.1. Hai hệ mã hóa định danh Shipper không khớp trực tiếp

Hai nhóm dữ liệu sử dụng hai hệ định danh khác nhau:

- Các file tách thành phố (`delivery_cq.csv`, `pickup_cq.csv`) dùng `courier_id` dạng số nguyên, ví dụ: `73`, `3605`.
- Các file quỹ đạo (`traj_20s`) và bảng 5 thành phố (`*_traj_pkl`) dùng `postman_id` / `delivery_user_id` dạng chuỗi băm MD5 32 ký tự, ví dụ: `106f5ac22cfd1574b196d16fed62f90d`.

**Cách lọc quỹ đạo theo thành phố:**

Lọc `delivery_user_id` theo `from_city_name` trong `delivery_traj_pkl` và `pickup_traj_pkl`, sau đó sử dụng tập ID này để lọc `postman_id` trong `traj_20s`.

### 3.2. Hệ tọa độ trong `traj_20s` là mét phẳng, không phải độ vĩ/kinh

Trong `traj_20s`:

- Cột `lat` nằm trong khoảng `[0.00, 4,311,667.74]`.
- Cột `lng` nằm trong khoảng `[0.00, 4,066,300.87]`.

Đây là tọa độ chiếu phẳng tính bằng mét nhằm ẩn danh vị trí tuyệt đối.

**Các lưu ý xử lý:**

- Các điểm `(0.00, 0.00)` là nhiễu mất tín hiệu GPS (null fix), cần lọc bỏ bằng điều kiện `lat > 1000` và `lng > 1000`.
- Khoảng cách bước dịch chuyển giữa hai ping liên tiếp được tính trực tiếp bằng khoảng cách Euclid:

```python
distance = np.hypot(dx, dy)
```

Kết quả có đơn vị mét. Không sử dụng Haversine vì dữ liệu không ở hệ tọa độ kinh độ/vĩ độ WGS84.

### 3.3. Chuỗi thời gian thiếu năm (`MM-DD HH:MM:SS`)

Toàn bộ các cột thời gian (`gps_time`, `accept_time`, `delivery_time`, `sign_time`,...) đều không chứa thông tin năm.

Cần ghép thêm năm giả định, ví dụ `2022-`, trước khi chuyển đổi bằng Pandas:

```python
pd.to_datetime(
    "2022-" + time_string,
    format="%Y-%m-%d %H:%M:%S"
)
```

Việc chuẩn hóa định dạng giúp tránh lỗi chuyển đổi thời gian và bảo đảm các phép tính khoảng thời gian được thực hiện nhất quán.

### 3.4. Định dạng WKT không bọc ngoặc kép trong `roads.csv`

Cột `geometry` cuối cùng chứa chuỗi:

```text
LINESTRING(x1 y1, x2 y2, x3 y3, ...)
```

Chuỗi WKT có nhiều dấu phẩy bên trong nhưng không được bọc trong dấu ngoặc kép. Điều này khiến `pd.read_csv()` mặc định có thể báo lỗi `ParserError` do nhận diện sai số lượng cột.

**Hướng xử lý:**

Đọc từng dòng và giới hạn số lần tách bằng `len(cols) - 1`, ví dụ:

```python
line.split(sep, 11)
```

Cách này giữ nguyên toàn bộ phần geometry ở cột cuối cùng.

### 3.5. Ánh xạ tên cột nghiệp vụ giữa hai nhóm bảng

| Ý nghĩa nghiệp vụ | Bảng dữ liệu theo thành phố | Bảng dữ liệu 5 thành phố |
|---|---|---|
| Điểm giao/lấy mục tiêu (địa chỉ khách) | `(lat, lng)` | `(poi_lat, poi_lng)` |
| Thời điểm nhận đơn | `accept_time` | `receipt_time` |
| Tọa độ nhận đơn | `accept_gps_lng`, `accept_gps_lat` | `receipt_lng`, `receipt_lat` |
| Thời điểm hoàn thành giao | `delivery_time` | `sign_time` |
| Tọa độ hoàn thành giao | `delivery_gps_lng`, `delivery_gps_lat` | `sign_lng`, `sign_lat` |
| Thời điểm hoàn thành lấy | `pickup_time` | `got_time` |
| Tọa độ hoàn thành lấy | `pickup_gps_lng`, `pickup_gps_lat` | `got_gps_lng`, `got_gps_lat` |

---

## 4. Kết quả kiểm toán EDA bước đầu — Trùng Khánh (`delivery_cq`)

Phạm vi kiểm toán ban đầu tập trung vào dữ liệu giao hàng tại Trùng Khánh (`delivery_cq`).

| Chỉ số | Kết quả |
|---|---:|
| Tổng số đơn hàng | 931,351 |
| Số shipper | 1,494 |
| Số cụm khu vực (`aoi_id`) | 17,451 |
| Tỷ lệ đơn lệch ngoài ngưỡng bán kính đặc trưng khu vực (`R_prior`) | 11.77% |
| Số đơn hàng lệch ngưỡng ước tính | ~109,620 |

**Nhận định ban đầu:**

Khoảng 11.77% đơn hàng có tọa độ GPS bấm hoàn thành giao lệch xa khỏi bán kính đặc trưng của AOI (`R_prior`).

Đây là một đặc điểm đáng chú ý khi nghiên cứu dữ liệu giao nhận tại Trùng Khánh, nơi địa hình phức tạp, chênh lệch độ cao và cấu trúc đô thị nhiều tầng có thể khiến khoảng cách tọa độ phẳng không phản ánh đầy đủ khoảng cách di chuyển thực tế.

Ngoài ra, các điểm tập kết Cainiao Post cũng có thể tạo ra sự khác biệt giữa vị trí địa chỉ khách hàng và vị trí GPS ghi nhận khi hoàn thành giao hàng.

Kết quả này là cơ sở để tiếp tục nghiên cứu cơ chế sai lệch tọa độ, đặc trưng AOI và mối quan hệ giữa vị trí địa lý với hành vi giao nhận thực tế.

---