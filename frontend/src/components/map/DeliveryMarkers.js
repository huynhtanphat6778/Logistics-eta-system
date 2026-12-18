import * as maplibregl from "maplibre-gl";
import { DELIVERY_STATUS_COLORS, isValidLatLng } from "@/config/mapConfig";
import { buildDeliveryPopupHtml, escapeHtml, resolveStopVisualStatus } from "./DeliveryPopup";

function pinElement() {
  const el = document.createElement("div");
  Object.assign(el.style, {
    borderRadius: "9999px",
    border: "2.5px solid #ffffff",
    boxShadow: "0 2px 6px rgba(15, 23, 42, 0.35)",
    color: "#ffffff",
    fontSize: "11px",
    fontWeight: "700",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    cursor: "pointer",
  });
  return el;
}

/**
 * Marker kho / điểm đầu-cuối / các điểm giao. registry: Map key -> {marker, popup, html, lngLat, isStop}.
 * Cập nhật tại chỗ theo key (vị trí, màu, số, nội dung popup) thay vì xoá hết rồi vẽ lại — mỗi lần GPS
 * hoặc ETA đổi chỉ chạm DOM của marker thật sự đổi, popup đang mở không bị đóng. Trả về danh sách marker
 * điểm giao (cho gom cụm, xem markerClustering.js).
 */
export function syncDeliveryMarkers(
  map,
  registry,
  stops = [],
  { depot = null, origin = null, destination = null, nextStopId = null, delayRisk = null } = {},
) {
  if (!map) return [];
  const seen = new Set();
  const stopEntries = [];

  const upsert = (key, lngLat, color, label, html, size, isStop) => {
    seen.add(key);
    let entry = registry.get(key);
    if (!entry) {
      const popup = new maplibregl.Popup({ offset: 14, maxWidth: "280px" }).setHTML(html);
      const el = pinElement();
      const marker = new maplibregl.Marker({ element: el, anchor: "center" })
        .setLngLat(lngLat)
        .setPopup(popup)
        .addTo(map);
      entry = { marker, popup, html, el };
      registry.set(key, entry);
    } else {
      entry.marker.setLngLat(lngLat);
      if (entry.html !== html) {
        entry.popup.setHTML(html);
        entry.html = html;
      }
    }
    Object.assign(entry.el.style, { width: `${size}px`, height: `${size}px`, backgroundColor: color });
    entry.el.textContent = label;
    entry.lngLat = lngLat;
    if (isStop) stopEntries.push(entry);
  };

  const fixed = [
    [depot, "depot", "#0f172a", "K", "Kho xuất phát", 26],
    [origin, "origin", "#1d4ed8", "A", "Điểm xuất phát", 24],
    [destination, "destination", "#15803d", "B", "Điểm đến", 24],
  ];
  fixed.forEach(([p, key, color, label, title, size]) => {
    if (!p || !isValidLatLng(Number(p.lat), Number(p.lng))) return;
    const lat = Number(p.lat);
    const lng = Number(p.lng);
    const detail = key === "depot" ? `${lat.toFixed(5)}, ${lng.toFixed(5)}` : escapeHtml(p.name || "");
    upsert(
      key,
      [lng, lat],
      color,
      label,
      `<div style="font-size:12px;"><b>${title}</b><br/>${detail}</div>`,
      size,
      false,
    );
  });

  stops.forEach((stop, idx) => {
    const lat = Number(stop.lat);
    const lng = Number(stop.lng);
    if (!isValidLatLng(lat, lng)) return;
    const visualStatus = resolveStopVisualStatus(stop, { nextStopId, delayRisk });
    const color = (DELIVERY_STATUS_COLORS[visualStatus] || DELIVERY_STATUS_COLORS.PENDING).color;
    const seq = stop.sequence ?? idx + 1;
    const isNext = nextStopId && stop.order_id === nextStopId;
    const key = `stop:${stop.key ?? `${stop.order_id}:${idx}`}`;
    upsert(
      key,
      [lng, lat],
      color,
      String(seq),
      buildDeliveryPopupHtml(stop, idx, visualStatus),
      isNext ? 30 : 25,
      true,
    );
  });

  for (const [key, entry] of registry) {
    if (!seen.has(key)) {
      entry.marker.remove();
      registry.delete(key);
    }
  }
  return stopEntries;
}
