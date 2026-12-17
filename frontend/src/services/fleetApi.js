// Bản đồ tổng quan đội xe (OpenGIS, nhiều xe cùng lúc) — chỉ nhân viên/quản trị (backend chặn
// 403 với vai trò khác, xem logistics_ext/api/monitoring.py).
import { extApiRequest } from "./api";

export function getFleetMonitor() {
  return extApiRequest("/monitor");
}
