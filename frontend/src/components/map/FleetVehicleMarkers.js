import * as maplibregl from "maplibre-gl";
import { VEHICLE_STATUS_COLORS, isValidLatLng, resolveVehicleStatus } from "@/config/mapConfig";

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function buildVehiclePopupHtml(route, statusInfo) {
  const live = route.live || {};
  const etaText = live.current_eta_min != null ? `${live.current_eta_min} phút` : "Chưa có";
  const distText = live.remaining_distance_km != null ? `${live.remaining_distance_km} km` : "Chưa có";
  return `
    <div style="min-width:200px;font-family:Inter,system-ui,sans-serif;font-size:12px;line-height:1.45;color:#0f172a;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;">
        <strong style="font-size:13px;">${escapeHtml(route.vehicle_id || `Tuyến #${route.route_id}`)}</strong>
        <span style="padding:2px 6px;border-radius:9999px;font-size:11px;font-weight:600;color:#fff;background:${statusInfo.color};">
          ${escapeHtml(statusInfo.label)}
        </span>
      </div>
      ${route.shipper_name ? `<div><b>Shipper:</b> ${escapeHtml(route.shipper_name)}</div>` : ""}
      <div><b>ETA điểm tiếp theo:</b> ${escapeHtml(etaText)}</div>
      <div><b>Quãng đường còn lại:</b> ${escapeHtml(distText)}</div>
      <div><b>Số điểm giao:</b> ${escapeHtml(route.stops?.length ?? 0)}</div>
    </div>
  `;
}

/**
 * Vẽ marker cho NHIỀU xe cùng lúc trên bản đồ tổng quan đội xe. Khác với syncDriverMarker (1 xe,
 * di chuyển mượt bằng animation), ở đây danh sách xe thay đổi theo mỗi lần poll /monitor (tuyến
 * có thể bắt đầu/kết thúc giữa các lần gọi) nên đơn giản là xoá hết rồi vẽ lại — tần suất cập
 * nhật bản đồ tổng quan thấp (10-15s) nên không cần animation như marker tài xế đơn lẻ.
 */
export function syncFleetVehicleMarkers(map, markerRegistry, routes = []) {
  if (!map) return [];

  markerRegistry.forEach((m) => m.remove());
  markerRegistry.length = 0;

  const vehiclesWithLocation = [];

  routes.forEach((route) => {
    const loc = route?.live?.last_location;
    if (!loc) return;
    const lat = Number(loc.lat);
    const lng = Number(loc.lng);
    if (!isValidLatLng(lat, lng)) return;

    const status = resolveVehicleStatus(route);
    const statusInfo = VEHICLE_STATUS_COLORS[status] || VEHICLE_STATUS_COLORS.IDLE;
    vehiclesWithLocation.push({ route, lat, lng, status });

    const el = document.createElement("div");
    el.style.width = "26px";
    el.style.height = "26px";
    el.style.borderRadius = "9999px";
    el.style.backgroundColor = statusInfo.color;
    el.style.border = "2.5px solid #ffffff";
    el.style.boxShadow = "0 2px 6px rgba(15, 23, 42, 0.4)";
    el.style.color = "#ffffff";
    el.style.fontSize = "10px";
    el.style.fontWeight = "700";
    el.style.display = "flex";
    el.style.alignItems = "center";
    el.style.justifyContent = "center";
    el.style.cursor = "pointer";
    el.textContent = "XE";

    const popup = new maplibregl.Popup({ offset: 14, maxWidth: "260px" }).setHTML(
      buildVehiclePopupHtml(route, statusInfo),
    );
    const marker = new maplibregl.Marker({ element: el, anchor: "center" })
      .setLngLat([lng, lat])
      .setPopup(popup)
      .addTo(map);
    markerRegistry.push(marker);
  });

  return vehiclesWithLocation;
}

/** Đường tuyến "phác thảo" (nối thẳng kho -> các điểm giao theo thứ tự) + quỹ đạo GPS thực tế đã
 * đi, dùng cho bản đồ tổng quan nhiều xe (không gọi lại OSRM cho từng tuyến ở mức tổng quan). */
export function buildFleetRouteFeatures(routes = []) {
  const features = [];
  routes.forEach((route) => {
    const status = resolveVehicleStatus(route);
    const statusInfo = VEHICLE_STATUS_COLORS[status] || VEHICLE_STATUS_COLORS.IDLE;

    const plannedCoords = [];
    if (isValidLatLng(Number(route.depot_lat), Number(route.depot_lng))) {
      plannedCoords.push([Number(route.depot_lng), Number(route.depot_lat)]);
    }
    (route.stops || []).forEach((s) => {
      if (isValidLatLng(Number(s.lat), Number(s.lng))) {
        plannedCoords.push([Number(s.lng), Number(s.lat)]);
      }
    });
    if (plannedCoords.length > 1) {
      features.push({
        type: "Feature",
        properties: {
          route_id: `planned-${route.route_id}`,
          color: statusInfo.color,
          width: 3,
          opacity: 0.55,
          dashed: true,
        },
        geometry: { type: "LineString", coordinates: plannedCoords },
      });
    }

    const trail = (route.live?.trail || [])
      .map((p) => [Number(p.lng), Number(p.lat)])
      .filter(([lng, lat]) => isValidLatLng(lat, lng));
    if (trail.length > 1) {
      features.push({
        type: "Feature",
        properties: {
          route_id: `trail-${route.route_id}`,
          color: statusInfo.color,
          width: 4,
          opacity: 0.9,
          dashed: false,
        },
        geometry: { type: "LineString", coordinates: trail },
      });
    }
  });
  return features;
}
