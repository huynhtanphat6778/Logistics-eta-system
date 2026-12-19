import { render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { beforeEach, describe, expect, it, vi } from "vitest";

import HomeDashboardPage from "../HomeDashboardPage";
import { listTrips } from "@/services/trackingApi";
import { getTrafficSummary } from "@/services/trafficApi";
import { getModelMetrics } from "@/services/modelApi";

vi.mock("@/services/trackingApi", () => ({ listTrips: vi.fn() }));
vi.mock("@/services/trafficApi", () => ({ getTrafficSummary: vi.fn() }));
vi.mock("@/services/modelApi", () => ({ getModelMetrics: vi.fn() }));
vi.mock("@/services/fleetApi", () => ({ getFleetMonitor: vi.fn().mockResolvedValue([]) }));
vi.mock("@/components/map/OpenGisMap", () => ({ default: () => null }));

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <HomeDashboardPage user={{ role: "customer" }} onNavigate={() => {}} onOpenTrip={() => {}} />
    </QueryClientProvider>,
  );
}

const row = (route_id, time_slot, avg_speed_kmh) => ({ route_id, time_slot, avg_speed_kmh, segment_id: "S" });

describe("HomeDashboardPage số liệu trung thực (AUD-029)", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    listTrips.mockResolvedValue([]);
    getModelMetrics.mockResolvedValue(null);
  });

  it("không còn bộ lọc Hôm nay/7 ngày/30 ngày", () => {
    getTrafficSummary.mockResolvedValue({ data: [] });
    renderPage();
    expect(screen.queryByText("7 ngày")).not.toBeInTheDocument();
    expect(screen.queryByText("30 ngày")).not.toBeInTheDocument();
  });

  it("API lỗi: hiện 'Chưa có dữ liệu', không có số dự phòng cứng", async () => {
    getTrafficSummary.mockRejectedValue(new Error("down"));
    renderPage();
    await waitFor(() => expect(getTrafficSummary).toHaveBeenCalled());
    expect(screen.getAllByText("Chưa có dữ liệu").length).toBeGreaterThanOrEqual(2);
    for (const fake of ["24.5", "21.2", "27.8", "24,5", "18 đoạn"]) {
      expect(screen.queryByText(new RegExp(fake))).not.toBeInTheDocument();
    }
  });

  it("listTrips lỗi: số chuyến/tỷ lệ hoàn thành hiện '—', không phải 0", async () => {
    listTrips.mockRejectedValue(new Error("down"));
    getTrafficSummary.mockResolvedValue({ data: [] });
    renderPage();
    await waitFor(() => expect(listTrips).toHaveBeenCalled());
    expect(screen.queryByText("0%")).not.toBeInTheDocument();
    expect(screen.queryByText(/0 đang chạy/)).not.toBeInTheDocument();
    expect(screen.getAllByText("—").length).toBeGreaterThanOrEqual(2);
  });

  it("thẻ MAE ghi chú đo độ khớp với ước tính bản đồ", () => {
    getTrafficSummary.mockResolvedValue({ data: [] });
    renderPage();
    expect(screen.getByText(/ước tính của nhà cung cấp bản đồ/)).toBeInTheDocument();
  });

  it("có dữ liệu: dùng đúng số API, không nhân hệ số, gắn nhãn mô phỏng", async () => {
    getTrafficSummary.mockResolvedValue({
      is_simulated: true,
      data: [row("R1", "trua", 20), row("R1", "toi", 30), row("R2", "trua", 10)],
    });
    renderPage();
    expect(await screen.findByText("20.0")).toBeInTheDocument(); // TB (20+30+10)/3
    expect(screen.getByText(/3 đoạn đường · dữ liệu mô phỏng/)).toBeInTheDocument();
    expect(screen.getByText("25 km/h →")).toBeInTheDocument(); // R1
    expect(screen.getByText("10 km/h →")).toBeInTheDocument(); // R2
    expect(screen.getByText(/Chưa có dữ liệu/)).toBeInTheDocument(); // R3 không có số
  });
});
