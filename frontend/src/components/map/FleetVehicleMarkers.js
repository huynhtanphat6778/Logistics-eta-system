import * as maplibregl from "maplibre-gl";
import { VEHICLE_STATUS_COLORS, isValidLatLng, resolveVehicleStatus } from "@/config/mapConfig";
import { RISK_LABELS, etaLine, formatArrival, missingEtaText } from "./fleetView";

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

const ETA_SOURCE_LABELS = {
  ML_ROUTE_ETA: "OSRM + mô hình kẹt xe",
  OSRM_NO_ML: "OSRM (chưa có mô hình)",
  FALLBACK_HAVERSINE: "Ước lượng đường chim bay (OSRM lỗi)",
};

function buildVehiclePopupHtml(route, statusInfo) {
  const live = route.live || {};
  const stops = route.stops || [];
  const done = stops.filter((s) => s.status !== "PENDING").length;
  const nextStop = stops.find((s) => s.status === "PENDING");
  const risk = RISK_LABELS[String(live.delay_risk || "").toLowerCase()];
  const updated = formatArrival(live.last_timestamp, 0);
  const row = (label, value) => `<div><b>${label}:</b> ${escapeHtml(value)}</div>`;
  return `
    <div style="min-width:230px;font-family:Inter,system-ui,sans-serif;font-size:12px;line-height:1.45;color:#0f172a;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;">
        <strong style="font-size:13px;">${escapeHtml(route.vehicle_id || `Tuyến #${route.route_id}`)}</strong>
        <span style="padding:2px 6px;border-radius:9999px;font-size:11px;font-weight:600;color:#fff;background:${statusInfo.color};">
          ${escapeHtml(statusInfo.label)}
        </span>
      </div>
      ${route.shipper_name ? row("Shipper", route.shipper_name) : ""}
      ${row("Tiến độ", `${done}/${stops.length} điểm đã xử lý`)}
      ${nextStop ? row("Điểm tiếp theo", `#${nextStop.seq} · ${nextStop.order_code}`) : ""}
      ${
        live.eta_stale
          ? row("ETA", missingEtaText(live))
          : `
      ${row("ETA điểm tiếp theo", etaLine(live.last_timestamp, live.current_eta_min))}
      ${live.remaining_distance_km != null ? row("Còn tới điểm tiếp theo", `${live.remaining_distance_km} km`) : ""}
      ${live.eta_to_last_stop_min != null ? row("ETA điểm cuối", etaLine(live.last_timestamp, live.eta_to_last_stop_min)) : ""}
      ${live.remaining_total_distance_km != null ? row("Tổng quãng đường còn lại", `${live.remaining_total_distance_km} km`) : ""}
      ${risk ? row("Rủi ro trễ (điểm tiếp theo)", risk) : ""}`
      }
      ${live.eta_source ? row("Nguồn ETA", ETA_SOURCE_LABELS[live.eta_source] || live.eta_source) : ""}
      ${updated ? `<div style="color:#64748b;margin-top:4px;">GPS cập nhật lúc ${escapeHtml(updated)}</div>` : ""}
    </div>
  `;
}

function vehicleElement() {
  const el = document.createElement("div");
  Object.assign(el.style, {
    width: "26px",
    height: "26px",
    borderRadius: "9999px",
    border: "2.5px solid #ffffff",
    boxShadow: "0 2px 6px rgba(15, 23, 42, 0.4)",
    color: "#ffffff",
    fontSize: "10px",
    fontWeight: "700",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    cursor: "pointer",
  });
  el.textContent = "XE";
  return el;
}

/**
 * Marker NHIỀU xe trên bản đồ tổng quan đội xe. registry: Map route_id -> {marker, popup, html}.
 * Mỗi lần poll chỉ dời vị trí / đổi màu / đổi nội dung popup của marker đã có (popup đang mở vẫn
 * mở, không tạo lại DOM); thêm marker cho xe mới, gỡ marker của tuyến đã kết thúc.
 */
export function syncFleetVehicleMarkers(map, registry, routes = []) {
  if (!map) return [];
  const vehiclesWithLocation = [];
  const seen = new Set();

  routes.forEach((route) => {
    // Chuyến chưa nhận GPS nào: last_location chỉ là toạ độ kho do hệ thống đặt sẵn, không phải vị trí xe
    const loc = route?.live?.last_timestamp ? route.live.last_location : null;
    if (!loc) return;
    const lat = Number(loc.lat);
    const lng = Number(loc.lng);
    if (!isValidLatLng(lat, lng)) return;

    const status = resolveVehicleStatus(route);
    const statusInfo = VEHICLE_STATUS_COLORS[status] || VEHICLE_STATUS_COLORS.IDLE;
    const html = buildVehiclePopupHtml(route, statusInfo);
    vehiclesWithLocation.push({ route, lat, lng, status });
    seen.add(route.route_id);

    let entry = registry.get(route.route_id);
    if (!entry) {
      const popup = new maplibregl.Popup({ offset: 14, maxWidth: "280px" }).setHTML(html);
      const marker = new maplibregl.Marker({ element: vehicleElement(), anchor: "center" })
        .setLngLat([lng, lat])
        .setPopup(popup)
        .addTo(map);
      entry = { marker, popup, html };
      registry.set(route.route_id, entry);
    } else {
      entry.marker.setLngLat([lng, lat]);
      if (entry.html !== html) {
        entry.popup.setHTML(html);
        entry.html = html;
      }
    }
    const el = entry.marker.getElement?.();
    if (el) el.style.backgroundColor = statusInfo.color;
  });

  for (const [id, entry] of registry) {
    if (!seen.has(id)) {
      entry.marker.remove();
      registry.delete(id);
    }
  }
  return vehiclesWithLocation;
}

/** Douglas–Peucker: bỏ đỉnh thừa của đường OSRM (overview=full có thể vài nghìn điểm/tuyến) trước khi
 * vẽ. tolerance tính bằng độ (~1.1e5 m/độ ở TP.HCM): 2e-5 ≈ 2 m, không thấy khác biệt khi nhìn. */
export function simplifyLine(coords, tolerance = 2e-5) {
  if (coords.length <= 2) return coords;
  const keep = new Uint8Array(coords.length);
  keep[0] = keep[coords.length - 1] = 1;
  const stack = [[0, coords.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    const [ax, ay] = coords[a];
    const [bx, by] = coords[b];
    const dx = bx - ax;
    const dy = by - ay;
    const len2 = dx * dx + dy * dy;
    let maxD = -1;
    let idx = -1;
    for (let i = a + 1; i < b; i++) {
      const [px, py] = coords[i];
      const t = len2 ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2)) : 0;
      const d = Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
      if (d > maxD) {
        maxD = d;
        idx = i;
      }
    }
    if (maxD > tolerance) {
      keep[idx] = 1;
      stack.push([a, idx], [idx, b]);
    }
  }
  return coords.filter((_, i) => keep[i]);
}

function validCoords(list) {
  return list.map((p) => [Number(p[0]), Number(p[1])]).filter(([lng, lat]) => isValidLatLng(lat, lng));
}

/** Đường cho bản đồ tổng quan: đường CÒN LẠI theo đường bộ (OSRM, do hệ thống ETA tính sẵn) nếu có,
 * nếu không thì đường phác thảo nét đứt kho -> các điểm; cộng quỹ đạo GPS thực tế đã đi. */
export function buildFleetRouteFeatures(routes = []) {
  const features = [];
  routes.forEach((route) => {
    const status = resolveVehicleStatus(route);
    const statusInfo = VEHICLE_STATUS_COLORS[status] || VEHICLE_STATUS_COLORS.IDLE;
    const line = (id, coordinates, width, opacity, dashed) =>
      features.push({
        type: "Feature",
        properties: { route_id: `${id}-${route.route_id}`, color: statusInfo.color, width, opacity, dashed },
        geometry: { type: "LineString", coordinates },
      });

    const geom = route.live?.remaining_geometry;
    const remaining =
      geom?.type === "LineString" && Array.isArray(geom.coordinates) ? validCoords(geom.coordinates) : [];
    if (remaining.length > 1) {
      line("remaining", simplifyLine(remaining), 4, 0.7, false);
    } else {
      const planned = [];
      if (isValidLatLng(Number(route.depot_lat), Number(route.depot_lng))) {
        planned.push([Number(route.depot_lng), Number(route.depot_lat)]);
      }
      (route.stops || []).forEach((s) => {
        if (isValidLatLng(Number(s.lat), Number(s.lng))) planned.push([Number(s.lng), Number(s.lat)]);
      });
      if (planned.length > 1) line("planned", planned, 3, 0.55, true);
    }

    const trail = validCoords((route.live?.trail || []).map((p) => [p.lng, p.lat]));
    if (trail.length > 1) line("trail", trail, 4, 0.9, false);
  });
  return features;
}
