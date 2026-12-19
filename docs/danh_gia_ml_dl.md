# Rà soát thuật toán: chỗ nào nên dùng học máy / học sâu

Tất cả số liệu dưới đây do chạy thật trên dữ liệu của nhóm (script trong `scripts/`). Mục 1–4: không sửa mô hình, dữ liệu hay mã gốc. Mục 5 (12/2026): có sửa mã gốc theo yêu cầu của nhóm, với nguyên tắc **chỉ giữ thay đổi đo được là tốt hơn** hệ thống hiện tại.

## 1. Kết luận ngắn
| Thành phần | Hiện tại | Dùng ML/DL được không | Đã làm |
|---|---|---|---|
| Hệ số kẹt xe (ETA = OSRM × hệ số) | Random Forest, 6 đặc trưng | **Đổi thuật toán không có lợi.** Học sâu (MLP) kém hơn. Nút thắt là dữ liệu: 3 tuyến, nhãn phần lớn là ước tính của bản đồ | Đo và ghi lại (mục 2) |
| Cảnh báo trễ | Ngưỡng cố định: `at_risk` khi dư địa < 5 phút | **Có: hồi quy phân vị** cho ETA ở mức tin cậy cao | Cài đặt, tắt mặc định (mục 3) |
| Cộng 4 phút khi xe chậm (<10 km/h) | Hằng số viết tay | Có, nhưng cần dữ liệu GPS đo thật có nhãn kẹt xe | Chưa làm, cần dữ liệu |
| ETA dự phòng khi OSRM lỗi (25 km/h × 1.3) | Hằng số | Có thể học, nhưng chỉ có GPS mô phỏng: học trên đó là học lại chính bộ mô phỏng | Chưa làm |
| Bộ tối ưu thứ tự giao (≤ 5 điểm) | Vét cạn trên ma trận thời gian OSRM tĩnh | Không cần ML để tìm thứ tự (vét cạn đã tối ưu). Có thể dùng model hệ số kẹt xe để nhân ma trận theo giờ xuất phát | Đề xuất, chưa làm vì phải sửa mã gốc |
| Chọn tuyến (route_selector) | Luật so sánh ETA | Không cần | – |

## 2. So sánh thuật toán cho hệ số kẹt xe
`python scripts/compare_eta_models.py` (cùng dữ liệu, cùng cách chia thời gian và cách tính MAE như `train_route_eta_model.py`; tái hiện đúng MAE 1.14 phút của nhóm).

| Thuật toán | MAE chia theo thời gian (phút) | MAE tuyến chưa thấy R1 / R2 / R3 |
|---|---|---|
| Random Forest (hiện tại) | **1.14** | 7.97 / 3.29 / 6.60 |
| Extra Trees | 1.18 | 8.97 / 3.93 / 7.33 |
| Gradient Boosting (HistGB) | 1.17 | 8.59 / 3.06 / 6.68 |
| Gradient Boosting (sklearn) | 1.28 | 8.73 / 3.12 / 7.39 |
| Mạng nơ-ron 2×32 (MLP) | 1.97 | 8.83 / 5.77 / 4.06 |
| Hồi quy tuyến tính (Ridge) | 3.34 | 2.98 / 24.2 / 5.79 |
| Hằng số (hệ số trung vị) | 6.38 | 2.74 / 8.69 / 6.94 |

Điều rút ra:
- Random Forest đã là lựa chọn tốt. Mạng nơ-ron không thắng: 3 642 dòng và 6 đặc trưng quá ít cho học sâu.
- **Điểm yếu thật nằm ở tuyến chưa thấy.** Khi bỏ hẳn tuyến R1, mọi mô hình (kể cả RF) sai 8–9 phút, trong khi hằng số chỉ sai 2.74 phút. Chỉ có 3 tuyến nên mô hình không học được quy luật chung. Cách cải thiện là **thêm tuyến và dữ liệu đo thật**, không phải đổi thuật toán.
- Nhãn `map_estimate`/`map_api_forecast` là ước tính của bản đồ; MAE 1.14 phút là sai số so với ước tính đó, chưa phải so với thực tế.

## 3. Cải tiến đã cài: cảnh báo trễ có xét độ bất định
Quy tắc cũ coi ETA 40 phút và ETA 5 phút như nhau (đều chỉ so với 5 phút dư địa). Mô hình mới (`logistics_ext/ml/risk_model/`) dùng hồi quy phân vị (HistGradientBoosting, loss=quantile, q=0.85) từ ETA, quãng còn lại, tốc độ, giờ, số điểm còn lại và cờ xe chậm. Cảnh báo `at_risk` khi giờ đến ở phân vị 0.85 vượt deadline; mức `late` giữ nguyên.

Đánh giá (`python scripts/eval_risk_model.py --offline`, 2 390 lần nhận GPS, 30 chuyến, đánh giá chéo): hạn thay đổi = giờ tới thật + k phút.

| | Quy tắc cũ | Hồi quy phân vị |
|---|---|---|
| MAE ETA điểm (phút) | 3.46 | 2.06 |
| Phát hiện trễ (k < 0), gộp | 0.896 | **0.933** |
| Báo nhầm (k ≥ 0), gộp | 0.293 | **0.200** |
| Cùng mức báo nhầm 0.195: recall | 0.853 (phải đặt ngưỡng 3.5 phút) | **0.933** |

Kết quả giữ nguyên khi tách tập theo kịch bản (bỏ hẳn kịch bản khi kiểm tra): recall 0.927, báo nhầm 0.200.

Giới hạn cần biết trước khi tin con số:
1. Dữ liệu là GPS **mô phỏng**, và trong môi trường đo OSRM tắt nên ETA là đường dự phòng thô. Phần giảm MAE 3.46 → 2.06 có thể một phần do model học sửa độ lệch của ETA dự phòng. Trên ETA của model ML thật, mức cải thiện có thể nhỏ hơn.
2. Phân vị 0.85 thực tế phủ 0.81 (mục tiêu 0.85): hơi lạc quan.
3. Thử khoảng tin cậy conformal cho ETA của model hệ số kẹt xe: phủ thực tế chỉ 0.65–0.81 khi mục tiêu 0.8–0.9, vì sai số lúc huấn luyện (0.6 phút) nhỏ hơn sai số tập kiểm tra theo thời gian (1.3 phút). Không nên công bố "khoảng tin cậy 90%" từ dữ liệu hiện có; cần sai số trên dữ liệu đo thật.

Cách dùng: `python scripts/train_risk_model.py --offline` rồi chạy server với `EXT_RISK_MODEL=1`. Thiếu file model hoặc model lỗi thì tự quay về quy tắc cũ. Mặc định tắt.

## 4. Việc nên làm tiếp (theo thứ tự lợi ích)
1. Thu **dữ liệu đo thật** (GPS thật, giờ tới thật) ở ít nhất 10–20 tuyến, rồi huấn luyện lại cả hai mô hình. Đây là cách duy nhất cải thiện tuyến chưa thấy và kiểm chứng cảnh báo trễ.
2. Chạy lại `eval_risk_model.py` không dùng `--offline` trên máy có OSRM để đo đúng đường ETA của model ML.
3. Nhân ma trận thời gian của bộ tối ưu với hệ số kẹt xe theo giờ xuất phát (cần sửa `plan_multistop_route`, nên làm trong một Pull Request riêng).
4. Chỉ cân nhắc học sâu (LSTM/Transformer cho chuỗi GPS) khi có hàng chục nghìn chuyến đo thật; với dữ liệu hiện tại không có cơ sở.

## 5. Nâng cấp dựa trên bản đồ OpenGIS Việt Nam (12/2026): kết quả đo

Nguyên tắc: mỗi thay đổi được đo trên cùng dữ liệu, cùng cách đo với hệ thống hiện tại; **chỉ merge khi
tốt hơn**, phần không đạt hoặc không đo được thì ghi lại ở đây và không merge. Bản đồ: file
`vietnam.mbtiles` của OpenGIS Việt Nam (OSM + địa giới hành chính 2025), trích bằng
`scripts/extract_map_layers.py` (máy làm việc không truy cập được maps.opengis.vn).

### 5.1. Tổng hợp

| Hướng | Thay đổi | Kết quả đo | Quyết định |
|---|---|---|---|
| ETA/tuyến | Lọc GPS bất thường + phân định điểm giao gần nhau (`app/services/trip_state_service.py`) | Giao sớm giả 9 → 4 / 116 điểm; MAE ETA 19.44 → 3.63 phút (kịch bản GPS lỗi: 150.4 → 2.6) | **Merge** |
| ETA/tuyến | Khớp GPS vào mạng đường thật | Không kiểm chứng được: vị trí thật của dữ liệu mô phỏng cách đường thật trung vị 23 m (p90 87 m), lớn hơn nhiễu GPS (~5 m) | Không làm |
| ETA/tuyến | Nhân ma trận thời gian của bộ tối ưu với hệ số kẹt xe theo giờ | Không đo được offline: cần thời gian OSRM thật và giờ tới thật cho mọi cặp điểm | Không làm |
| Cảnh báo trễ | Đặc trưng lịch sử GPS (đứng yên, tốc độ 5 phút, lệch tuyến) | MAE 2.06 → 1.92 phút (có ý nghĩa thống kê, tách theo chuyến); recall giữ 0.933; báo nhầm 0.200 → 0.194 | **Merge** |
| Cảnh báo trễ | Đặc trưng loại đường từ bản đồ | Không cải thiện (2.06 → 2.07) | Không merge |
| Dữ liệu đầu vào | Kiểm tra toạ độ điểm giao bằng bản đồ (`logistics_ext/services/shared/geo_quality.py`) | Phát hiện lỗi nhập liệu 0% → 100% (đa số loại); báo nhầm 0 / 2 700 công trình thật | **Merge** |
| Dữ liệu đầu vào | Vẽ vùng cấm theo ranh giới phường/xã | Là tính năng mới, không phải cải thiện độ chính xác đo được | Không làm (chỉ thêm giới hạn khu vực phục vụ theo tỉnh, tuỳ chọn) |

### 5.2. Lọc GPS bất thường và phân định điểm giao

`python scripts/eval_gps_filter.py`: phát lại 6 kịch bản GPS mô phỏng (30 chuyến, 116 điểm giao, 30 529
dòng GPS) qua đúng các hàm mà `POST /api/v1/gps/ingest` gọi. Dữ liệu có đáp án: toạ độ thật, nhãn từng
điểm GPS lỗi, giờ xe thật sự tới từng điểm.

Phát hiện trước khi sửa: luồng nhận GPS **không lọc** điểm nhảy vị trí và toạ độ (0,0) (các script đánh
giá cũ tự lọc trước nên lỗi này chưa từng lộ ra trong số đo). Hệ quả: một điểm (0,0) tạo đoạn thẳng từ
TP.HCM tới vịnh Guinea "quét" qua 2 điểm giao → bị đánh dấu ĐÃ GIAO sớm 10–16 phút. Trong
`logistics_ext`, việc này đổi đơn sang DELIVERED và **báo khách "Giao hàng thành công" khi xe chưa tới**.
Nguyên nhân thứ hai: hai điểm giao cách nhau < 150 m thì lúc xe đang giao điểm trước, điểm sau cũng bị
đánh dấu đã giao (sớm 6.6 phút).

| Chế độ | Giao sớm giả (> 60 s) | Bỏ sót | MAE ETA (phút) | MAE ETA, kịch bản GPS lỗi | Điểm nhảy + (0,0) lọt vào | Điểm tốt bị loại |
|---|---|---|---|---|---|---|
| Hiện tại | 9 / 116 | 0 | 19.44 | 150.35 | 59 / 59 | 0 |
| + lọc GPS | 8 / 116 | 0 | 3.63 | 2.55 | 0 / 59 | 3 / 30 035 |
| + lọc GPS + phân định | **4 / 116** | **0** | **3.63** | 2.57 | **0 / 59** | 3 / 30 035 |

- Lọc GPS: bỏ qua (0,0) và điểm có tốc độ ngụ ý > 130 km/h sau khi trừ 50 m sai số; 3 điểm liên tiếp
  nhất quán với nhau thì tin vị trí mới (tránh "khoá chết" chuyến nếu vị trí cũ là điểm sai). Thiết bị
  nhận `200` kèm `ignored=true` và lý do, trạng thái chuyến không đổi. Tắt bằng `GPS_OUTLIER_FILTER=0`.
- 3 "điểm tốt bị loại" là lỗi của chính bộ mô phỏng: ở kịch bản lệch tuyến, toạ độ **thật** nhảy 565 m
  trong 5 giây (≈ 407 km/h) khi kéo xe về tuyến; bộ lọc tự neo lại sau 2 lần GPS (10 giây).
- Phân định: không đánh dấu đã giao một điểm khi xe còn gần điểm vừa giao (hoặc kho) hơn; điểm cùng chỗ
  (≤ 30 m, cùng toà nhà) vẫn giao cùng lúc. Bán kính 150 m giữ nguyên. Tắt bằng `STOP_ARRIVAL_DISAMBIGUATION=0`.
- Còn lại 4 ca: 3 ca sớm ~65 giây (bản chất của bán kính 150 m) và 1 ca xe chạy ngang cách điểm 144 m
  rồi 6.4 phút sau mới quay lại. Sửa dứt điểm cần nhận biết "xe dừng lại để giao", nhưng điều đó phụ
  thuộc tần suất gửi GPS ngoài đời (ứng dụng có gửi khi đứng yên không) — không đo được trên dữ liệu
  mô phỏng nên chưa làm.

### 5.3. Đặc trưng lịch sử GPS cho mô hình cảnh báo trễ

`python scripts/eval_risk_features.py --offline [--roads roads_hcmc_z13.json.gz]`: cùng 2 390 mẫu, cùng
cách chia và siêu tham số như mục 3; bộ đặc trưng định trước, không chọn sau khi xem kết quả. Đặc trưng
tính bằng **cùng một hàm** lúc huấn luyện và lúc chạy (`logistics_ext/ml/risk_model/preprocessing.py`).

| Bộ đặc trưng | Tách theo chuyến: MAE / phủ q0.85 / recall / báo nhầm | Tách theo kịch bản: MAE / phủ / recall / báo nhầm |
|---|---|---|
| Hiện tại (6) | 2.06 / 0.811 / 0.933 / 0.200 | 2.11 / 0.809 / 0.927 / 0.200 |
| + lịch sử GPS (B1) | **1.92** / 0.809 / 0.933 / **0.194** | 2.10 / 0.805 / 0.926 / **0.192** |
| + loại đường (B2) | 2.07 / 0.810 / 0.932 / 0.196 | 2.10 / 0.802 / 0.927 / 0.199 |

Bootstrap 2 000 lần theo chuyến (`--bootstrap 2000`; chênh lệch B1 − hiện tại, KTC 95%): tách theo chuyến
MAE −0.13 [−0.23, −0.05] (có ý nghĩa), recall ±0.00 [−0.01, +0.01], báo nhầm −0.006 [−0.015, +0.002];
tách theo kịch bản MAE −0.01 [−0.05, +0.04], recall −0.001 [−0.005, +0.004], báo nhầm −0.008 [−0.016, −0.000].

Đọc kết quả: B1 tốt hơn có ý nghĩa khi loại tình huống (dừng lâu, kẹt xe...) đã có trong dữ liệu huấn
luyện, và không kém đi ở đâu; với loại tình huống chưa từng gặp thì lợi ích gần như biến mất. B2 không
giúp vì đường đi mô phỏng không nằm trên đường thật (mục 5.1). Model cũ (6 đặc trưng) người dùng đã
huấn luyện vẫn chạy được; huấn luyện lại: `python scripts/train_risk_model.py --offline`.

### 5.4. Kiểm tra toạ độ điểm giao bằng bản đồ

`python scripts/eval_geo_check.py --mbtiles vietnam.mbtiles`. Hiện tại hệ thống chỉ kiểm tra lat ∈ [−90, 90],
lng ∈ [−180, 180]. Tập sạch: tâm **công trình thật** từ lớp `building` của bản đồ (lớp khác với lớp mặt
nước/ranh giới mà bộ kiểm tra dùng). Tập lỗi: tiêm lỗi nhập liệu điển hình vào 1 000 công trình ở TP.HCM.

| Báo nhầm trên toạ độ thật | n | Hiện tại | Kiểm tra bản đồ (KTC 95%) |
|---|---|---|---|
| Công trình nội thành TP.HCM | 1 500 | 0 | 0.000 [0.000, 0.003] |
| Công trình Hà Nội / Đà Nẵng / Nha Trang / Hạ Long | 300 mỗi nơi | 0 | 0.000 [0.000, 0.013] mỗi nơi |

| Phát hiện lỗi | Hiện tại | Kiểm tra bản đồ | + giới hạn khu vực TP.HCM |
|---|---|---|---|
| (0, 0) | 0.00 | **1.00** | 1.00 |
| Nhầm dấu vĩ độ | 0.00 | **1.00** | 1.00 |
| Sai dấu thập phân (vĩ độ hoặc kinh độ ÷ 10) | 0.00 | **1.00** | 1.00 |
| Đảo vĩ độ/kinh độ | 1.00 | 1.00 | 1.00 |
| Dán nhầm toạ độ Hà Nội | 0.00 | 0.00 | **1.00** |
| Bấm nhầm lên sông (đường tâm sông) | 0.00 | **0.49** | 0.55 |
| Lệch 1–3 km, vẫn trên đất liền | 0.00 | 0.05 | 0.05 |

- Chỉ coi là "trên mặt nước" khi cách bờ ≥ 20 m (tránh chặn nhà ven sông); sông hẹp vì thế không bắt
  được — đó là lý do chỉ đạt 0.49. Lệch vài km vẫn trên đất liền thì không bản đồ nào bắt được.
- Giới hạn khu vực phục vụ là tuỳ chọn (`EXT_SERVICE_PROVINCES`), mặc định cho phép toàn Việt Nam.
- **Lỗi dữ liệu tìm thấy nhờ kiểm tra này**: 5/80 điểm giao mô phỏng (`gps_data/processed/delivery_orders.csv`:
  ORD017, ORD053, ORD058, ORD065, ORD076) nằm **giữa sông Sài Gòn**, cách bờ 29–101 m — bộ sinh dữ liệu
  rải điểm ngẫu nhiên trong các phường ven sông (Thảo Điền, Thủ Thiêm, Quận 1). Kho của chuyến mẫu
  `TRIP_101` (10.7691, 106.7064) cũng nằm trên sông 34 m. Dữ liệu gốc không bị sửa; kiểm tra chỉ áp dụng
  cho đơn hàng mới trong `logistics_ext`.

### 5.5. Giới hạn chung

Mọi con số ở mục 5 vẫn đo trên GPS **mô phỏng** và ETA ở chế độ dự phòng (OSRM tắt), giống mục 3. Chúng
cho thấy thay đổi tốt hơn hệ thống cũ **trên cùng dữ liệu**, nhưng mức cải thiện thật ngoài đường phố cần
được đo lại khi có GPS thật và giờ tới thật (mục 4.1 vẫn là việc có lợi nhất).

## 6. Đợt nâng cấp thứ hai (12/2026): ETA có tính thời gian giao hàng tại điểm

Nhóm cho phép sửa code chính; nguyên tắc vẫn là chỉ giữ thay đổi đo được tốt hơn. Dữ liệu (`data/`, `gps_data/`)
không bị sửa.

### 6.1. Vấn đề

ETA thời gian thực (`app/services/realtime_eta_service.py`) chỉ tính thời gian **chạy xe**, bỏ qua thời gian
**dừng giao hàng** tại mỗi điểm — dù đơn hàng trong `logistics_ext` đã có `service_s` và bộ tối ưu tuyến có dùng.
Hệ quả: ETA tới điểm cuối luôn sớm hơn thực tế (thiếu thời gian giao ở các điểm giữa); xe vừa tới một điểm và
đang giao thì ETA tới điểm kế tiếp vẫn tính như thể xe chạy đi ngay.

### 6.2. Thay đổi

- Điểm dừng của chuyến nhận thêm `service_s` (giây, tuỳ chọn); `logistics_ext` truyền `service_s` của đơn khi tạo
  tuyến và khi thêm đơn vào tuyến đang chạy.
- `trip_state_service` ghi `completed_at` (giờ GPS) khi đánh dấu đã giao; hàm `last_completed_stop()` lấy điểm vừa giao.
- ETA điểm cuối cộng thời gian giao của các điểm còn lại phía trước nó; xe còn trong bán kính 150 m của điểm vừa
  giao thì cộng phần thời gian giao còn lại vào cả hai ETA. Bán kính dùng chung một hằng số với bước đánh dấu đã giao
  (`app/services/stop_rules.py`). Tắt bằng `ETA_SERVICE_TIME=0`. Điểm không có `service_s` → như cũ.

### 6.3. Kết quả đo

`python scripts/eval_service_time.py --bootstrap 2000`: phát lại 6 kịch bản qua đúng luồng `POST /api/v1/gps/ingest`
(đã bật lọc GPS và phân định điểm giao); thời gian giao lấy theo kế hoạch (`service_time_s`), không dùng thời gian
dừng thật.

| | Hiện tại | Có thời gian giao | Chênh lệch MAE (KTC 95%, bootstrap theo chuyến) |
|---|---|---|---|
| MAE ETA điểm tiếp theo (sai lệch TB) | 3.63 (−3.14) | **3.27** (−2.57) | −0.35 [−0.44, −0.27] |
| MAE ETA điểm cuối (sai lệch TB) | 19.63 (−19.54) | **11.12** (−10.97) | −8.51 [−9.59, −7.42] |
| Mức rủi ro trễ đúng (điểm tiếp theo) | 0.909 | **0.933** | |
| Bắt được trễ thật | 0.738 | **0.856** | |
| Báo "late" nhầm | 3 / 336 | 3 / 389 | |

Cải thiện ở cả 6 kịch bản (MAE điểm cuối: bình thường 15.35 → 5.97, dừng lâu 31.21 → 23.76, kẹt xe 17.40 → 8.85,
mất GPS 19.87 → 9.26, lệch tuyến 14.51 → 6.63, GPS lỗi 11.98 → 5.00). Sai lệch còn lại (vẫn dự báo sớm ~2.6 / ~11
phút) đến từ tốc độ dự phòng 25 km/h khi OSRM tắt — không chỉnh hằng số này vì học từ GPS mô phỏng là học lại chính
bộ mô phỏng (mục 1).

**Mô hình cảnh báo trễ** (`logistics_ext`) dùng ETA làm đặc trưng, nên dữ liệu huấn luyện giờ dựng giống lúc chạy
(`scripts/eval_risk_features.py`, mặc định có thời gian giao; `--no-service-time` tái hiện đúng số ở mục 5.3):

| Tách theo chuyến: MAE / phủ q0.85 / recall / báo nhầm | Tách theo kịch bản |
|---|---|
| Ban đầu (ETA cũ, 6 đặc trưng): 2.06 / 0.811 / 0.933 / 0.200 | 2.11 / 0.809 / 0.927 / 0.200 |
| ETA mới, 6 đặc trưng: 1.89 / 0.812 / 0.933 / 0.170 | 1.94 / 0.810 / 0.930 / 0.172 |
| **ETA mới + lịch sử GPS**: **1.78** / 0.819 / **0.941** / **0.169** | 1.95 / 0.810 / 0.929 / **0.156** |

Với ETA mới, lịch sử GPS vẫn có ích (bootstrap `--bootstrap 2000`): tách theo chuyến MAE −0.100 [−0.215, −0.010];
tách theo kịch bản báo nhầm −0.016 [−0.027, −0.006], MAE +0.010 [−0.011, +0.031] (không kém đi có ý nghĩa). Mô hình người dùng đã huấn luyện trước đó nên huấn luyện lại: `python scripts/train_risk_model.py --offline`.

### 6.4. Đã thử, không giữ / không làm

- **Bỏ "cộng 4 phút khi xe chậm" lúc xe đang đứng giao** (lo cộng trùng với thời gian giao): kém hơn (MAE điểm tiếp
  theo 3.64, điểm cuối 11.76) → không giữ.
- **Bỏ hẳn hằng số "cộng 4 phút khi xe chậm"**: MAE điểm tiếp theo 3.63 → 4.54 → hằng số này được dữ liệu ủng hộ, giữ.
- **Cảnh báo trễ cho các điểm phía sau** (hiện ETA cũ chỉ xét hạn của điểm kế tiếp; 700/2 373 lần lấy mẫu có điểm
  kế tiếp kịp nhưng điểm sau trễ): **không thêm vào ETA cũ** vì `logistics_ext/services/route_optimization/reopt_service.py`
  đã dựng lại ETA cho mọi điểm còn lại và đánh giá rủi ro từng đơn mỗi lần nhận GPS (khi có OSRM) — thêm một cơ chế
  nữa sẽ trùng lặp (xem docs/extension.md, "Ba cơ chế rủi ro trễ").

### 6.5. Sửa dữ liệu mẫu trong code

Kho của chuyến mẫu `TRIP_101` và kho mặc định trên trang "Tối ưu nhiều điểm" (10.7691, 106.7064) nằm trên sông Sài
Gòn ~34 m theo bản đồ → dời lên bờ (10.7698, 106.7061), cạnh đường Tôn Đức Thắng, Phường Sài Gòn. Các test vẫn dùng
toạ độ cũ làm dữ liệu cố định (không ảnh hưởng kết quả). Năm điểm giao mô phỏng nằm trên sông (mục 5.4) **chưa sửa**
vì nằm trong `gps_data/` (dữ liệu) — sửa cần sinh lại toàn bộ dữ liệu mô phỏng, làm đổi mọi con số đã công bố.

## 7. ETA dự phòng theo nhịp chạy của chính chuyến (12/2026)

### 7.1. Vấn đề và chẩn đoán

Sau mục 6, ETA tới điểm cuối khi phát lại GPS mô phỏng vẫn **sớm hơn thực tế ~11 phút**, ở nhánh dự phòng (OSRM
không phản hồi: đường chim bay × 1.3 ở 25 km/h). Trước khi sửa, đo hằng số này trên **nhãn của nhà cung cấp bản đồ** chứ không
phải bộ mô phỏng (`data/trips_history.csv`, 3642 chuyến TomTom/Google Maps trên 3 tuyến R1–R3; thời gian là của
nhà cung cấp bản đồ, **không phải GPS xe thật**):

| Cách tính (đánh giá bỏ-một-tuyến: hiệu chỉnh trên 2 tuyến, đo trên tuyến còn lại) | MAE (phút) | Sai lệch TB |
|---|---|---|
| Hiện tại 25 km/h × 1.3 (= 3.12 phút/km chim bay) | 3.36 | −2.84 |
| Hiệu chỉnh 1 hằng số chung | 3.33 | −1.83 |
| Hiệu chỉnh theo cao điểm / thấp điểm | 3.49 | −1.30 |
| Hiệu chỉnh theo từng giờ | 3.76 | −0.77 |

→ Trên nhãn của nhà cung cấp bản đồ (không phải thời gian đo thật), hằng số hiện tại **ngang bằng** hằng số hiệu chỉnh tốt nhất (chênh 0.03 phút), còn hiệu chỉnh
theo giờ/cao điểm **kém hơn**: khác biệt giữa các tuyến (R1 2.98 / R2 4.50 / R3 3.44 phút/km) lớn hơn khác biệt
theo giờ. **Không đổi hằng số.** Bộ mô phỏng thì chạy chậm hơn nhãn bản đồ: tốc độ chạy trung vị 18.9 km/h,
3.92 phút/km chim bay (nhãn bản đồ: 3.42) — phần lớn độ lệch 11 phút đến từ đó. Khớp hằng số vào 3.92 chỉ là khớp bộ mô
phỏng và sẽ làm ETA so với ước tính bản đồ chậm hơn ~15%.

### 7.2. Thay đổi

Thay vì một hằng số đúng cho mọi đội xe, nhánh dự phòng **học nhịp chạy của chính chuyến đang chạy**
(`observed_fallback_speed_kmh`, `app/services/realtime_eta_service.py`): sau khi giao xong ít nhất 1 điểm, lấy số
phút xe thực sự đã chạy từ lúc rời kho (trừ thời gian giao dự kiến ở các điểm trước) chia cho quãng đường chim bay,
trộn với tiên nghiệm 25 km/h có trọng lượng như 2 km đã chạy (`PACE_PRIOR_KM`, **chọn trước, không dò theo dữ liệu
mô phỏng**), chặn trong 5–60 km/h. Giờ rời kho = lần đầu GPS ra khỏi bán kính 150 m quanh kho (`departed_at` trong
`trip_state_service.py`), không phải ping đầu tiên — xe có thể bật GPS lúc còn xếp hàng. Chưa giao điểm nào → vẫn
25 km/h như cũ. Khi có OSRM thì không đổi gì (vẫn OSRM × hệ số kẹt xe ML).

### 7.3. Kết quả đo (phát lại 6 kịch bản mô phỏng, `scripts/eval_service_time.py --bootstrap 2000`)

| Chế độ | ETA điểm tiếp theo: MAE (sai lệch) | ETA điểm cuối: MAE (sai lệch) | Mức rủi ro đúng | Bắt được trễ thật | Báo "late" nhầm |
|---|---|---|---|---|---|
| phuc_vu (trước) | 3.27 (−2.57) | 11.12 (−10.97) | 0.933 | 0.856 | 3/389 |
| phuc_vu+nhip (sau) | **2.60** (−0.70) | **7.73** (−6.70) | **0.971** | **0.976** | 16/456 |

Bootstrap theo chuyến (sau − trước): MAE điểm tiếp theo −0.66 [−1.10, −0.28], điểm cuối −3.39 [−5.15, −2.17].
Kiểm tra độ nhạy (không dùng để chọn): `PACE_PRIOR_KM` = 1 / 4 km cho 2.62 / 2.59 (tiếp theo) và 7.54 / 8.18 (cuối)
— kết luận không phụ thuộc giá trị đã chọn. Đánh đổi: báo "late" nhầm tăng 3 → 16 (độ chính xác của cảnh báo
"late" 99.2% → 96.5%) đổi lấy bắt được trễ thật 85.6% → 97.6%.

Mô hình cảnh báo trễ huấn luyện lại với ETA mới (`eval_risk_features.py --offline`, tách theo chuyến): base 1.87 /
0.824 / 0.937 / 0.177, base+B1 1.77 / 0.826 / 0.943 / 0.173 (MAE / phủ / recall / báo nhầm) — gần như không đổi so
với mục 6.3; B1 vẫn tốt hơn base (MAE −0.094 [−0.207, −0.010]). `train_risk_model.py` dùng cùng cách tính ETA nên
lúc huấn luyện và lúc chạy khớp nhau.

### 7.4. Giới hạn

- Kiểm chứng duy nhất của cơ chế là bộ mô phỏng (đội xe chạy chậm hơn tiên nghiệm). Không có cách tham số nào
  được dò theo mô phỏng, nhưng **muốn biết số thật vẫn cần GPS xe thật**.
- Còn sai lệch −6.7 phút ở điểm cuối: trước khi giao xong điểm đầu tiên chưa có gì để học; dừng lâu ngoài kế hoạch
  (S02) bị tính là chạy chậm.
