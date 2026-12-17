import { describe, expect, it, vi } from "vitest";
import { buildFleetRouteFeatures, syncFleetVehicleMarkers } from "../FleetVehicleMarkers";

// maplibre-gl cần WebGL thật, không chạy được trong jsdom — giả lập tối thiểu phần API dùng tới.
vi.mock("maplibre-gl", () => {
  class FakeMarker {
    constructor() {
      this._lngLat = null;
    }
    setLngLat(lngLat) {
      this._lngLat = lngLat;
      return this;
    }
    setPopup() {
      return this;
    }
    addTo() {
      return this;
    }
    remove() {}
  }
  class FakePopup {
    setHTML() {
      return this;
    }
  }
  return { Marker: FakeMarker, Popup: FakePopup };
});

const fakeMap = {}; // syncFleetVehicleMarkers chỉ cần truyền map cho Marker.addTo, không gọi gì khác

describe("syncFleetVehicleMarkers", () => {
  it("chỉ vẽ marker cho xe có vị trí GPS hợp lệ, bỏ qua xe chưa có GPS", () => {
    const registry = [];
    const routes = [
      {
        route_id: 1,
        vehicle_id: "TRUCK_01",
        status: "IN_PROGRESS",
        live: { last_location: { lat: 10.77, lng: 106.7 }, delay_risk: "on_time" },
      },
      { route_id: 2, vehicle_id: "TRUCK_02", status: "PLANNED", live: null },
    ];
    const result = syncFleetVehicleMarkers(fakeMap, registry, routes);
    expect(registry).toHaveLength(1);
    expect(result).toHaveLength(1);
    expect(result[0].route.vehicle_id).toBe("TRUCK_01");
  });

  it("xoá hết marker cũ trước khi vẽ lại (không rò rỉ marker qua các lần cập nhật)", () => {
    const removed = [];
    const registry = [{ remove: () => removed.push("old") }];
    syncFleetVehicleMarkers(fakeMap, registry, []);
    expect(removed).toEqual(["old"]);
    expect(registry).toHaveLength(0);
  });

  it("trả về mảng rỗng và không throw khi không có map", () => {
    expect(syncFleetVehicleMarkers(null, [], [{ route_id: 1 }])).toEqual([]);
  });
});

describe("buildFleetRouteFeatures", () => {
  it("vẽ đường phác thảo kho -> các điểm giao theo thứ tự khi có từ 2 điểm hợp lệ trở lên", () => {
    const routes = [
      {
        route_id: 1,
        status: "IN_PROGRESS",
        depot_lat: 10.77,
        depot_lng: 106.7,
        stops: [{ lat: 10.78, lng: 106.71 }],
        live: { delay_risk: "on_time" },
      },
    ];
    const features = buildFleetRouteFeatures(routes);
    const planned = features.find((f) => f.properties.route_id === "planned-1");
    expect(planned.geometry.coordinates).toEqual([
      [106.7, 10.77],
      [106.71, 10.78],
    ]);
  });

  it("vẽ quỹ đạo thực tế (trail) khi có từ 2 điểm GPS đã ghi nhận trở lên", () => {
    const routes = [
      {
        route_id: 2,
        status: "IN_PROGRESS",
        stops: [],
        live: {
          delay_risk: "on_time",
          trail: [
            { lat: 10.77, lng: 106.7 },
            { lat: 10.78, lng: 106.71 },
          ],
        },
      },
    ];
    const features = buildFleetRouteFeatures(routes);
    const trail = features.find((f) => f.properties.route_id === "trail-2");
    expect(trail.geometry.coordinates).toEqual([
      [106.7, 10.77],
      [106.71, 10.78],
    ]);
    expect(trail.properties.dashed).toBe(false);
  });

  it("không vẽ đường nào khi tuyến không đủ toạ độ hợp lệ", () => {
    const routes = [{ route_id: 3, status: "PLANNED", stops: [], live: {} }];
    expect(buildFleetRouteFeatures(routes)).toEqual([]);
  });
});
