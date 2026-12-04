# LaDe AI Engine — Spatio-Temporal Logistics & Trajectory Analysis

Dự án phân tích nhật ký sự kiện (Event Logs), khôi phục cấu trúc không gian ẩn và khám phá quy luật vận hành chặng cuối trên bộ dữ liệu thực tế **LaDe (Last-mile Delivery)** của Cainiao AI, trọng tâm phân tích đặc thù địa hình phức tạp tại **Trùng Khánh (Chongqing)**.

---

## 1. Bản thể học Thực thể & Nguyên tắc Tiếp cận (Entity Ontology)

Dữ liệu gốc là tập nhật ký sự kiện rời rạc kết hợp chuỗi tọa độ GPS, không chứa danh mục người nhận, yêu cầu giao tận cửa hay bảng tọa độ bưu cục tĩnh. Quá trình EDA tuân thủ nguyên tắc **không áp đặt bài toán trước khi nhìn thấy phân phối thực nghiệm** và mô hình hóa thuần túy các thực thể quan sát được:

1. **Shipper (`courier_id` / `postman_id`) — Đại diện Thực thi:**
   - Vận hành bị động theo luồng điều phối của quy trình logistics (tiếp nhận lệnh từ trạm, di chuyển trên mạng lưới đường và xác nhận hoàn tất tại điểm mục tiêu).
   - Là thực thể duy nhất sở hữu chuỗi trạng thái GPS liên tục (`traj_20s`).

2. **Gói hàng (`order_id`) — Thực thể Mục tiêu Thụ động:**
   - Không gắn thiết bị định vị riêng; toàn bộ tọa độ chuyển trạng thái (`accept_gps`, `delivery_gps`, `pickup_gps`) và quỹ đạo di chuyển đều được kế thừa từ thiết bị của shipper đang phụ trách gói hàng đó.
   - Chỉ cung cấp tọa độ đích tĩnh (`lat`, `lng`, `aoi_id`) và ràng buộc thời gian.

3. **Cấu trúc Không gian Ẩn (`Latent Hubs` & `roads.csv`):**
   - Vị trí và số lượng điểm tập kết/bưu cục không có trong dữ liệu gốc mà được khôi phục từ phân bố đám mây ping đầu ngày và cụm tọa độ nhận đơn bằng gom cụm mật độ phi tham số (không giả định trước số cụm \(K\)).

---

## 2. Kiến trúc Dữ liệu: Bảng được Nạp vs. Bảng Loại bỏ

Từ 17 file vật lý ban đầu trên Hugging Face (~2.88 GB), pipeline chỉ nạp và hợp nhất **6 bảng cốt lõi** vào bộ nhớ để phục vụ phân tích toàn diện, đồng thời loại bỏ hoàn toàn các file trích mẫu dư thừa.

### A. 6 Bảng Dữ liệu Chính thức (Được nạp & sử dụng)

| Tên bảng trong `dfs` | Nguồn dữ liệu gốc | Quy mô | Số cột | Vai trò & Ngữ cảnh sử dụng |
|:---|:---|---:|:---:|:---|
| **`delivery_all`** | Gộp 5 file `delivery/{cq,hz,sh,yt,jl}.csv` | **4,514,661** | 17 | **Tầng Vĩ mô (Giao hàng):** Toàn bộ nhật ký giao hàng của 5 thành phố, gộp chung với biến định tính `city` để đối chiếu liên vùng. |
| **`pickup_all`** | Gộp 5 file `pickup/{cq,hz,sh,yt,jl}.csv` | **6,136,147** | 19 | **Tầng Vĩ mô (Lấy hàng):** Toàn bộ nhật ký lấy hàng của 5 thành phố (bổ sung khung giờ hẹn `time_window_start/end`). |
| **`delivery_traj_pkl`** | `data_with_trajectory_20s/delivery_five_cities.pkl.xz` | **934,299** | 15 | **Bảng Cầu nối Giao hàng:** Chứa khóa băm MD5 `delivery_user_id` và `from_city_name` để nối đơn giao vào quỹ đạo 20s. |
| **`pickup_traj_pkl`** | `data_with_trajectory_20s/pickup_five_cities.pkl.xz` | **1,123,309** | 19 | **Bảng Cầu nối Lấy hàng:** Chứa khóa băm MD5 `delivery_user_id` và `from_city_name` để nối đơn lấy vào quỹ đạo 20s. |
| **`traj_20s`** | `data_with_trajectory_20s/courier_detailed_trajectory_20s.pkl.xz` | **51,122,257** | 5 | **Tầng Vi mô (Quỹ đạo GPS):** Dòng chảy vị trí liên tục chu kỳ ~20s của shipper (`ds`, `postman_id`, `gps_time`, `lat`, `lng`). |
| **`roads`** | `road-network/roads.csv` | **531,280** | 12 | **Hạ tầng Không gian:** Đồ thị đường bộ OSM (`fclass`, `maxspeed`, `bridge`, `tunnel`, `geometry`) theo từng thành phố. |

### B. 3 File Trích mẫu Dư thừa (Không nạp / Loại bỏ)

Các file đặt tại thư mục gốc của repo Hugging Face thực chất chỉ là **tập con trích mẫu (preview subset)** được cắt ra từ bộ `data_with_trajectory_20s/`, có cấu trúc cột giống hệt 100% nhưng thiếu dữ liệu nên bị loại bỏ để tránh trùng lặp:

- ❌ **`delivery_five_cities.csv`** *(472,419 dòng, 15 cột)* → Tập con (~50.5%) của `delivery_traj_pkl` (934,299 dòng).
- ❌ **`pickup_five_cities.csv`** *(531,115 dòng, 19 cột)* → Tập con (~47.3%) của `pickup_traj_pkl` (1,123,309 dòng).
- ❌ **`courier_detailed_trajectory.zip`** *(8,888,199 dòng, 5 cột)* → Tập con (~17.4%) của `traj_20s` (51,122,257 dòng).

---

## 3. Kế hoạch Thực nghiệm EDA 4 Giai đoạn

- [x] **Giai đoạn 1: Giải phẫu Event Log & Kiểm toán Toàn vẹn Dữ liệu**
  - Hợp nhất 10 bảng sự kiện lẻ thành `delivery_all` và `pickup_all`, khóa quy tắc nối 2 tầng dữ liệu (`courier_id` số nguyên vs. `postman_id` MD5).
  - Kiểm toán tính nhân quả thời gian (`accept_time <= delivery_time / pickup_time`), lọc nhiễu định vị `(0, 0)` và đo độ trễ đồng bộ thiết bị (`gps_lag`).

- [ ] **Giai đoạn 2: Khôi phục Cấu trúc Không gian Ẩn (Latent Hub & AOI Discovery)**
  - Gom cụm theo mật độ (DBSCAN / HDBSCAN) trên đám mây ping đầu ngày (`first ping of day`) và cụm tọa độ nhận đơn (`accept_gps`) để xác định vị trí bưu cục/điểm tập kết mà không giả định trước số cụm.
  - Tính bán kính sai lệch tiếp cận (`R_prior`) theo từng `aoi_id` và đối chứng giữa Trùng Khánh với 4 thành phố còn lại.

- [ ] **Giai đoạn 3: Phân tích Hành vi Vận hành của Shipper & Gói hàng**
  - Thống kê tần suất đơn đổ về theo khung giờ, hiện tượng gom đơn (batching) và sản lượng đơn/ngày của từng shipper.
  - Phân tích nhịp lấy mẫu (\(\Delta t \approx 20\text{s}\)), phổ bước dịch chuyển vector Euclid (\(\Delta d\) mét) và phân phối thời lượng dừng liên tục (\(\le 10\text{ m}\)) để tách ngưỡng dừng ngắn (20–40s) với dừng phức tạp (1–5+ phút).

- [ ] **Giai đoạn 4: Tái tạo Chuỗi Phục vụ & Đánh giá Khả thi Mô hình**
  - Chiếu các mốc sự kiện đơn hàng lên chuỗi dừng quỹ đạo để khôi phục thứ tự ghé điểm thực tế (Actual Visit Sequence) và đối chiếu với `roads`.
  - Đánh giá tính khả thi của các bài toán dự đoán (Next-Stop Sequence, Travel/Dwell Time ETA) dựa trên chất lượng nhãn thực nghiệm.

---

## 4. Quy tắc Tiền xử lý Bắt buộc (Data Engineering Caveats)

1. **Hai hệ định danh Shipper:** `courier_id` (số nguyên ở `delivery_all` / `pickup_all`) và `postman_id` / `delivery_user_id` (chuỗi MD5 32 ký tự ở nhóm quỹ đạo) không join trực tiếp. Phải lọc `delivery_user_id` theo `from_city_name` trong `*_traj_pkl` trước khi truy vấn `postman_id` trong `traj_20s`.

2. **Hệ tọa độ mét phẳng trong `traj_20s`:** Cột `lat` (`[0, 4.31e6]`) và `lng` (`[0, 4.06e6]`) là tọa độ chiếu phẳng đơn vị mét. Cần lọc bỏ nhiễu `(0, 0)` (`lat > 1000 & lng > 1000`) và dùng khoảng cách Euclid (`np.hypot(dx, dy)`).

3. **Khuyết năm trong chuỗi thời gian (`MM-DD HH:MM:SS`):** Cần ghép tiền tố năm giả định (ví dụ `"2022-"`) trước khi parse `pd.to_datetime`.

4. **Cột WKT không bọc ngoặc kép trong `roads.csv`:** Cột `geometry` (`LINESTRING(...)`) chứa dấu phẩy bên trong nên phải tách tối đa `11` dấu phẩy đầu tiên trên mỗi dòng (`line.split(sep, 11)`).

5. **Ánh xạ tên cột giữa 2 tầng bảng:**
   - `(lat, lng)` ↔ `(poi_lat, poi_lng)`.
   - `accept_time` ↔ `receipt_time`.
   - `delivery_time` ↔ `sign_time`.
   - `pickup_time` ↔ `got_time`.

---

## 5. Kết quả Kiểm toán Bước đầu — Trùng Khánh (`city == 'Chongqing'`)

### 5.1. Quy mô thực thể chiều Giao

| Chỉ số | Kết quả |
|---|---:|
| Số gói hàng | **931,351** |
| Số shipper | **1,494** |
| Số cụm khu vực (`aoi_id`) | **17,451** |

### 5.2. Sai lệch tiếp cận mục tiêu (Gate/Post Offset)

**11.77% (~109,620 đơn hàng)** có tọa độ hoàn thành thực tế (`delivery_gps`) lệch khỏi ngưỡng bán kính chuẩn `R_prior` của chính `aoi_id` đó.

Ở các cụm địa hình dốc điển hình, trung vị khoảng cách lệch lên tới **815 m – 1,011 m**. Hiện tượng này có thể liên quan đến việc shipper hoàn tất tác nghiệp tại các điểm tập kết dưới chân dốc thay vì tiếp cận trực tiếp tọa độ mục tiêu.

---
