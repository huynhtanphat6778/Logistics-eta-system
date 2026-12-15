import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  ChartColumn,
  Clock,
  Gauge,
  MapPinned,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Route,
  Sun,
  Truck,
  Waypoints,
} from "lucide-react";

import RouteComparePage from "./pages/RouteComparePage";
import TrafficDashboard from "./pages/TrafficDashboard";
import MultiStopPage from "./pages/MultiStopPage";
import LiveTrackingPage from "./pages/LiveTrackingPage";
import ModelEvaluationPage from "./pages/ModelEvaluationPage";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import "./index.css";

const PAGES = [
  {
    id: "routes",
    label: "So sánh tuyến",
    subtitle: "Dự báo ETA & đề xuất",
    icon: Route,
    Component: RouteComparePage,
  },
  {
    id: "traffic",
    label: "Giao thông",
    subtitle: "Tốc độ & mật độ tuyến",
    icon: Gauge,
    Component: TrafficDashboard,
  },
  {
    id: "multistop",
    label: "Giao nhiều điểm",
    subtitle: "Tối ưu thứ tự VRP",
    icon: Waypoints,
    Component: MultiStopPage,
  },
  {
    id: "tracking",
    label: "Theo dõi chuyến",
    subtitle: "GPS realtime & cảnh báo",
    icon: Truck,
    Component: LiveTrackingPage,
  },
  {
    id: "evaluation",
    label: "Đánh giá mô hình",
    subtitle: "MAE & Benchmark ML",
    icon: ChartColumn,
    Component: ModelEvaluationPage,
  },
];

function useHcmcClock() {
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 30000);
    return () => clearInterval(id);
  }, []);
  return now.toLocaleTimeString("vi-VN", {
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Asia/Ho_Chi_Minh",
  });
}

function App() {
  const [page, setPage] = useState("routes");
  const [collapsed, setCollapsed] = useState(false);
  const [dark, setDark] = useState(() => {
    if (typeof window === "undefined") return false;
    return localStorage.getItem("logistics-theme") === "dark";
  });
  // Chuyến vừa tạo ở "Giao nhiều điểm" -> mở ngay ở "Theo dõi chuyến"
  const [openTripId, setOpenTripId] = useState(null);
  const hcmcTime = useHcmcClock();

  useEffect(() => {
    const root = document.documentElement;
    root.classList.toggle("dark", dark);
    localStorage.setItem("logistics-theme", dark ? "dark" : "light");
  }, [dark]);

  const openTrip = (tripId) => {
    setOpenTripId(tripId);
    setPage("tracking");
  };

  const activePage = PAGES.find((p) => p.id === page) || PAGES[0];
  const ActiveComponent = activePage.Component;

  return (
    <div className="bg-background text-foreground flex min-h-screen">
      {/* Desktop Control Tower Sidebar */}
      <aside
        className={cn(
          "bg-card sticky top-0 hidden h-screen shrink-0 flex-col border-r transition-all duration-200 lg:flex",
          collapsed ? "w-[74px]" : "w-[264px]"
        )}
      >
        {/* Brand */}
        <div className="flex h-16 items-center justify-between border-b px-4">
          <div className={cn("flex items-center gap-3 overflow-hidden", collapsed && "justify-center")}>
            <div className="bg-primary text-primary-foreground flex size-9 shrink-0 items-center justify-center rounded-xl shadow-xs">
              <MapPinned className="size-5" />
            </div>
            {!collapsed && (
              <div className="min-w-0 leading-tight">
                <p className="truncate text-sm font-bold tracking-tight">Logistics ETA</p>
                <p className="text-muted-foreground truncate font-mono text-[11px]">CONTROL TOWER · HCMC</p>
              </div>
            )}
          </div>
          {!collapsed && (
            <Button
              variant="ghost"
              size="icon-sm"
              onClick={() => setCollapsed(true)}
              aria-label="Thu gọn thanh bên"
              className="text-muted-foreground shrink-0"
            >
              <PanelLeftClose className="size-4" />
            </Button>
          )}
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1.5 overflow-y-auto p-3" aria-label="Điều hướng chức năng">
          {collapsed && (
            <Button
              variant="ghost"
              size="icon-sm"
              onClick={() => setCollapsed(false)}
              aria-label="Mở rộng thanh bên"
              className="text-muted-foreground mb-2 w-full"
            >
              <PanelLeftOpen className="size-4" />
            </Button>
          )}
          {!collapsed && (
            <p className="text-muted-foreground px-2.5 pb-1 font-mono text-[10px] font-semibold tracking-wider uppercase">
              Điều phối & Giám sát
            </p>
          )}
          {PAGES.map(({ id, label, subtitle, icon: Icon }) => {
            const active = page === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setPage(id)}
                title={collapsed ? label : undefined}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "group relative flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-all",
                  active
                    ? "bg-primary/10 text-primary font-semibold"
                    : "text-muted-foreground hover:bg-muted/70 hover:text-foreground",
                  collapsed && "justify-center px-0"
                )}
              >
                {active && (
                  <span
                    aria-hidden
                    className="bg-primary absolute top-2 bottom-2 left-0 w-1 rounded-r-full"
                  />
                )}
                <Icon className={cn("size-[18px] shrink-0", active ? "text-primary" : "text-muted-foreground group-hover:text-foreground")} />
                {!collapsed && (
                  <div className="min-w-0 flex-1 leading-tight">
                    <p className="truncate text-sm">{label}</p>
                    <p className={cn("truncate text-[11px]", active ? "text-primary/80" : "text-muted-foreground")}>
                      {subtitle}
                    </p>
                  </div>
                )}
              </button>
            );
          })}
        </nav>

        {/* Sidebar Footer: Telemetry status + Clock + Theme */}
        <div className="space-y-2 border-t p-3">
          {!collapsed && (
            <div className="bg-muted/60 flex items-center justify-between rounded-lg px-3 py-2 text-xs">
              <span className="flex items-center gap-2 font-medium">
                <span className="relative flex size-2">
                  <span className="bg-success absolute inline-flex size-full animate-ping rounded-full opacity-75" />
                  <span className="bg-success relative inline-flex size-2 rounded-full" />
                </span>
                TP.HCM
              </span>
              <span className="text-muted-foreground flex items-center gap-1 font-mono tabular-nums">
                <Clock className="size-3" />
                {hcmcTime}
              </span>
            </div>
          )}
          <Button
            variant="outline"
            size={collapsed ? "icon" : "sm"}
            className={cn("w-full", !collapsed && "justify-start gap-2")}
            onClick={() => setDark((d) => !d)}
            aria-label={dark ? "Chuyển sang giao diện sáng" : "Chuyển sang giao diện tối"}
          >
            {dark ? <Sun className="size-4" /> : <Moon className="size-4" />}
            {!collapsed && <span>{dark ? "Giao diện sáng" : "Giao diện tối"}</span>}
          </Button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Mobile/Tablet & Utility Header */}
        <header className="bg-card/85 sticky top-0 z-30 border-b backdrop-blur-md">
          <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-3 sm:px-6 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-2.5 lg:hidden">
                <div className="bg-primary text-primary-foreground flex size-8 items-center justify-center rounded-lg">
                  <MapPinned className="size-4" />
                </div>
                <div className="leading-tight">
                  <p className="text-sm font-bold tracking-tight">Logistics ETA</p>
                  <p className="text-muted-foreground font-mono text-[10px]">CONTROL TOWER · TP.HCM</p>
                </div>
              </div>

              {/* Desktop active breadcrumb */}
              <div className="hidden items-center gap-2 text-sm lg:flex">
                <span className="text-muted-foreground">Trung tâm điều phối</span>
                <span className="text-muted-foreground/50">/</span>
                <span className="font-semibold">{activePage.label}</span>
              </div>

              <div className="flex items-center gap-2 lg:hidden">
                <span className="text-muted-foreground flex items-center gap-1 font-mono text-xs">
                  <Clock className="size-3.5" />
                  {hcmcTime}
                </span>
                <Button
                  variant="outline"
                  size="icon-sm"
                  onClick={() => setDark((d) => !d)}
                  aria-label="Đổi giao diện sáng/tối"
                >
                  {dark ? <Sun className="size-4" /> : <Moon className="size-4" />}
                </Button>
              </div>
            </div>

            {/* Mobile/Tablet horizontal navigation */}
            <nav className="flex gap-1.5 overflow-x-auto pb-0.5 lg:hidden" aria-label="Điều hướng nhanh">
              {PAGES.map(({ id, label, icon: Icon }) => {
                const active = page === id;
                return (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setPage(id)}
                    className={cn(
                      "flex shrink-0 items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors",
                      active
                        ? "border-primary bg-primary text-primary-foreground"
                        : "bg-background text-muted-foreground hover:text-foreground"
                    )}
                  >
                    <Icon className="size-3.5" />
                    {label}
                  </button>
                );
              })}
            </nav>

            {/* Desktop right utility */}
            <div className="hidden items-center gap-2 lg:flex">
              <span className="bg-muted text-muted-foreground inline-flex items-center gap-1.5 rounded-full px-3 py-1 font-mono text-[11px]">
                <span className="bg-success size-1.5 rounded-full" />
                OSRM + Random Forest ETA
              </span>
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:py-8">
          <ActiveComponent onOpenTrip={openTrip} openTripId={openTripId} />
        </main>
      </div>
    </div>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
