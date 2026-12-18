"""Quy tắc dùng chung về "xe đã tới điểm giao" (12/2026).

Tách riêng để trip_state_service (đánh dấu đã giao) và realtime_eta_service (thời gian giao hàng còn
lại khi xe đang đứng ở điểm vừa tới) dùng CÙNG một bán kính, không lệch nhau. Module không có tác dụng
phụ khi import (khác trip_state_service, vốn mở cơ sở dữ liệu chuyến ngay khi được import).
"""

# Bán kính coi là xe đã tới điểm giao (giữ nguyên giá trị nhóm đã chọn).
STOP_ARRIVAL_RADIUS_M = 150.0
# Hai điểm giao cách nhau không quá mức này coi là cùng một chỗ (cùng toà nhà) -> được giao cùng lúc.
CO_LOCATED_STOPS_M = 30.0
