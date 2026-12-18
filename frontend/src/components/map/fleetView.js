// Phần thuần dữ liệu của bản đồ đội xe (không import maplibre-gl) — để trang chủ dựng danh sách điểm giao
// mà không kéo theo ~1 MB maplibre trước khi bản đồ (tải lười) thật sự cần.

export const RISK_LABELS = { on_time: "Đúng hạn", at_risk: "Có nguy cơ trễ", late: "Dự báo trễ" };
/** Giờ tới dự kiến = thời điểm GPS dùng để tính ETA + số phút ETA. ETA tính tại last_timestamp,
 * không phải "bây giờ" — nên neo theo mốc đó, không theo đồng hồ máy người xem. */
export function formatArrival(lastTimestamp, etaMin) {
  const t = Date.parse(lastTimestamp);
  if (etaMin == null || Number.isNaN(t)) return null;
  return new Date(t + Number(etaMin) * 60000).toLocaleTimeString("vi-VN", {
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Asia/Ho_Chi_Minh",
  });
}

export function etaLine(lastTimestamp, etaMin) {
  if (etaMin == null) return "Chưa có (chưa nhận GPS)";
  const at = formatArrival(lastTimestamp, etaMin);
  return `${etaMin} phút${at ? ` · dự kiến tới ${at}` : ""}`;
}

/** Điểm giao của mọi tuyến cho lớp marker điểm giao: số thứ tự THẬT trong tuyến (seq), trạng thái,
 * và ETA/quãng đường/rủi ro trễ riêng của từng điểm do backend tính (live.stop_etas). Điểm chưa có
 * ETA (tuyến chưa nhận GPS) hiển thị "chưa có" — không tự suy ra số. */
const DONE_TEXT = { COMPLETED: "Đã giao", FAILED: "Giao thất bại", CANCELLED: "Đã hủy" };

/** Lý do một điểm chưa có ETA — mỗi trường hợp một câu, không gộp chung. */
export function missingEtaText(live) {
  if (!live?.last_timestamp) return "Chưa có (tuyến chưa nhận GPS)";
  if (live.eta_stale) return "Đang tính lại (kế hoạch vừa đổi, chờ GPS kế tiếp)";
  return "Chưa có ETA cho điểm này";
}

export function buildFleetStops(routes = []) {
  return routes.flatMap((route) => {
    const live = route.live || {};
    // eta_stale: kế hoạch vừa đổi, ETA cũ không còn đúng -> không dùng (backend cũng đã bỏ stop_etas)
    const etaByCode = new Map((live.eta_stale ? [] : live.stop_etas || []).map((e) => [e.order_id, e]));
    const vehicle = route.vehicle_id || `Tuyến #${route.route_id}`;
    return (route.stops || []).map((s) => {
      const eta = s.status === "PENDING" ? etaByCode.get(s.order_code) : null;
      return {
        key: `${route.route_id}:${s.order_id}`,
        order_id: s.order_code,
        sequence: s.seq,
        lat: s.lat,
        lng: s.lng,
        status: s.status,
        address: s.delivery_address,
        deadline: s.deadline,
        vehicle,
        delay_risk: eta?.delay_risk ?? null,
        etaText:
          s.status !== "PENDING"
            ? DONE_TEXT[s.status] || s.status
            : eta
              ? etaLine(live.last_timestamp, eta.eta_min)
              : missingEtaText(live),
        distanceText: eta ? `${eta.distance_km} km` : null,
      };
    });
  });
}
