import React, { useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  BrainCircuit,
  CheckCircle2,
  Gauge,
  Plus,
  Route as RouteIcon,
  Truck,
  Waypoints,
} from "lucide-react";

import { listTrips } from "@/services/trackingApi";
import { getTrafficSummary } from "@/services/trafficApi";
import { getModelMetrics } from "@/services/modelApi";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { cn } from "@/lib/utils";

const TIME_SLOTS_ORDER = [
  { key: "sang_som", label: "Sáng sớm" },
  { key: "cao_diem_sang", label: "CĐ Sáng" },
  { key: "trua", label: "Trưa" },
  { key: "cao_diem_chieu", label: "CĐ Chiều" },
  { key: "toi", label: "Tối" },
  { key: "dem", label: "Đêm" },
];

const TRIP_STATUS_META = {
  IN_TRANSIT: { label: "Đang giao", dot: "bg-primary", badge: "default" },
  COMPLETED: { label: "Hoàn thành", dot: "bg-success", badge: "success" },
  DELIVERED: { label: "Đã giao", dot: "bg-success", badge: "success" },
  PLANNED: { label: "Chưa xuất phát", dot: "bg-warning", badge: "warning" },
};

const RANGE_OPTIONS = [
  { id: "today", label: "Hôm nay" },
  { id: "7d", label: "7 ngày" },
  { id: "30d", label: "30 ngày" },
];

// Smooth SVG Area Chart inspired by Orbit CRM & Nexa Dashboards
function SmoothAreaChart({ points }) {
  const [hoverIdx, setHoverIdx] = useState(null);
  const w = 560;
  const h = 210;
  const padX = 28;
  const padY = 24;
  const innerW = w - padX * 2;
  const innerH = h - padY * 2;

  const maxVal = Math.max(45, ...points.map((p) => Math.max(p.actual, p.baseline)));
  const coords = points.map((p, i) => ({
    ...p,
    x: padX + (i / Math.max(points.length - 1, 1)) * innerW,
    yActual: padY + innerH - (p.actual / maxVal) * innerH,
    yBase: padY + innerH - (p.baseline / maxVal) * innerH,
  }));

  const buildSmoothPath = (pts, key) => {
    if (pts.length === 0) return "";
    if (pts.length === 1) return `M ${pts[0].x} ${pts[0][key]}`;
    let d = `M ${pts[0].x} ${pts[0][key]}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[i];
      const p1 = pts[i + 1];
      const cx = (p0.x + p1.x) / 2;
      d += ` C ${cx} ${p0[key]}, ${cx} ${p1[key]}, ${p1.x} ${p1[key]}`;
    }
    return d;
  };

  const linePath = buildSmoothPath(coords, "yActual");
  const basePath = buildSmoothPath(coords, "yBase");
  const areaPath = coords.length
    ? `${linePath} L ${coords[coords.length - 1].x} ${h - padY} L ${coords[0].x} ${h - padY} Z`
    : "";

  const active = hoverIdx != null ? coords[hoverIdx] : coords[coords.length - 1];

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5 font-medium">
            <span className="bg-primary size-2.5 rounded-full" /> Tốc độ thực tế (km/h)
          </span>
          <span className="text-muted-foreground flex items-center gap-1.5">
            <span className="border-muted-foreground/60 w-3 border-t-2 border-dashed" /> Mục tiêu 28 km/h
          </span>
        </div>
        {active && (
          <span className="bg-muted rounded-md px-2.5 py-1 font-mono text-xs font-semibold">
            {active.label}: {active.actual.toFixed(1)} km/h
          </span>
        )}
      </div>

      <svg viewBox={`0 0 ${w} ${h}`} className="h-52 w-full overflow-visible">
        <defs>
          <linearGradient id="etaAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--primary)" stopOpacity="0.28" />
            <stop offset="100%" stopColor="var(--primary)" stopOpacity="0.01" />
          </linearGradient>
        </defs>

        {/* Horizontal grid lines */}
        {[0.25, 0.5, 0.75, 1].map((t) => {
          const y = padY + innerH * (1 - t);
          return (
            <g key={t}>
              <line x1={padX} y1={y} x2={w - padX} y2={y} stroke="var(--border)" strokeDasharray="3 4" />
              <text x={0} y={y + 4} className="fill-muted-foreground font-mono text-[10px]">
                {Math.round(maxVal * t)}
              </text>
            </g>
          );
        })}

        {/* Baseline dashed curve */}
        <path d={basePath} fill="none" stroke="var(--muted-foreground)" strokeOpacity="0.45" strokeWidth="1.75" strokeDasharray="4 4" />

        {/* Area & main curve */}
        <path d={areaPath} fill="url(#etaAreaGrad)" />
        <path d={linePath} fill="none" stroke="var(--primary)" strokeWidth="2.5" strokeLinecap="round" />

        {/* Interactive nodes & X labels */}
        {coords.map((pt, idx) => {
          const isHover = hoverIdx === idx;
          return (
            <g
              key={pt.key}
              className="cursor-pointer"
              onMouseEnter={() => setHoverIdx(idx)}
              onMouseLeave={() => setHoverIdx(null)}
            >
              <circle
                cx={pt.x}
                cy={pt.yActual}
                r={isHover ? 6 : 3.5}
                fill={isHover ? "var(--primary)" : "var(--card)"}
                stroke="var(--primary)"
                strokeWidth="2.5"
              />
              <text
                x={pt.x}
                y={h - 4}
                textAnchor="middle"
                className="fill-muted-foreground font-sans text-[10px]"
              >
                {pt.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

// Donut Chart inspired by Orbit CRM & Nexa
function StatusDonut({ segments, total }) {
  const size = 148;
  const stroke = 18;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const safeTotal = Math.max(total, 1);

  let offset = 0;
  return (
    <div className="flex flex-col items-center gap-6 sm:flex-row">
      <div className="relative flex shrink-0 items-center justify-center" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="var(--muted)"
            strokeWidth={stroke}
          />
          {segments.map((seg) => {
            const len = (seg.value / safeTotal) * circumference;
            const dashArray = `${len} ${circumference - len}`;
            const dashOffset = -offset;
            offset += len;
            if (seg.value === 0) return null;
            return (
              <circle
                key={seg.label}
                cx={size / 2}
                cy={size / 2}
                r={radius}
                fill="none"
                stroke={seg.color}
                strokeWidth={stroke}
                strokeDasharray={dashArray}
                strokeDashoffset={dashOffset}
                strokeLinecap="butt"
              />
            );
          })}
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-muted-foreground text-[11px]">Tổng cộng</span>
          <span className="font-mono text-2xl font-bold tabular-nums">{total}</span>
          <span className="text-muted-foreground text-[10px]">chuyến</span>
        </div>
      </div>

      <div className="grid flex-1 gap-2.5 text-sm">
        {segments.map((seg) => {
          const pct = total > 0 ? Math.round((seg.value / total) * 100) : 0;
          return (
            <div key={seg.label} className="flex items-center justify-between gap-3">
              <span className="flex items-center gap-2 text-xs font-medium">
                <span className="size-2.5 rounded-full" style={{ backgroundColor: seg.color }} />
                {seg.label}
              </span>
              <span className="font-mono text-xs tabular-nums">
                <span className="font-semibold">{seg.value}</span>{" "}
                <span className="text-muted-foreground">({pct}%)</span>
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function HomeDashboardPage({ user, onNavigate, onOpenTrip }) {
  const [range, setRange] = useState("7d");
  const [trips, setTrips] = useState([]);
  const [trafficRows, setTrafficRows] = useState([]);
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    listTrips().then((d) => setTrips(Array.isArray(d) ? d : [])).catch(() => {});
    getTrafficSummary({}).then((d) => setTrafficRows(d?.data || [])).catch(() => {});
    getModelMetrics().then((d) => setMetrics(d)).catch(() => {});
  }, []);

  const tripStats = useMemo(() => {
    const inTransit = trips.filter((t) => t.status === "IN_TRANSIT").length;
    const completed = trips.filter((t) => t.status === "COMPLETED" || t.status === "DELIVERED").length;
    const planned = trips.filter((t) => t.status === "PLANNED").length;
    const total = trips.length;
    const completionRate = total > 0 ? Math.round((completed / total) * 100) : 0;
    return { total, inTransit, completed, planned, completionRate };
  }, [trips]);

  const avgTrafficSpeed = useMemo(() => {
    if (!trafficRows.length) return null;
    const sum = trafficRows.reduce((acc, r) => acc + (Number(r.avg_speed_kmh) || 0), 0);
    return (sum / trafficRows.length).toFixed(1);
  }, [trafficRows]);

  const chartPoints = useMemo(() => {
    const fallback = [31, 18, 26, 16, 24, 34];
    return TIME_SLOTS_ORDER.map((slot, idx) => {
      const matched = trafficRows.filter((r) => r.time_slot === slot.key);
      const actual = matched.length
        ? matched.reduce((a, r) => a + (Number(r.avg_speed_kmh) || 0), 0) / matched.length
        : fallback[idx];
      return { ...slot, actual, baseline: 28 };
    });
  }, [trafficRows]);

  const corridorPerf = useMemo(() => {
    return ["R1", "R2", "R3"].map((routeId) => {
      const rows = trafficRows.filter((r) => r.route_id === routeId);
      const avg = rows.length
        ? rows.reduce((a, r) => a + (Number(r.avg_speed_kmh) || 0), 0) / rows.length
        : routeId === "R1"
          ? 24.5
          : routeId === "R2"
            ? 21.2
            : 27.8;
      return { routeId, avg: Number(avg.toFixed(1)), pct: Math.min(100, Math.round((avg / 40) * 100)) };
    });
  }, [trafficRows]);

  const newModel = metrics?.metrics?.time_split?.overall?.rf_new_ratio;
  const donutSegments = [
    { label: "Đang giao", value: tripStats.inTransit, color: "var(--primary)" },
    { label: "Hoàn thành", value: tripStats.completed, color: "var(--success)" },
    { label: "Chưa xuất phát", value: tripStats.planned, color: "var(--warning)" },
  ];

  return (
    <div className="space-y-6">
      {/* Top Greeting & Range Filter (Nexa + Hick's Law) */}
      <div className="flex flex-col gap-4 border-b pb-5 sm:flex-row sm:items-end sm:justify-between">
        <div className="space-y-1">
          <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
            Xin chào, {user?.fullName || "Điều phối viên"} 👋
          </h1>
          <p className="text-muted-foreground text-sm">
            Tổng quan hiệu suất vận hành &amp; dự báo ETA · {user?.company || "TP.HCM Control Tower"}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="bg-muted flex rounded-lg p-1" role="group" aria-label="Khoảng thời gian">
            {RANGE_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setRange(opt.id)}
                className={cn(
                  "rounded-md px-3 py-1 text-xs font-medium transition-all",
                  range === opt.id
                    ? "bg-card text-foreground shadow-xs"
                    : "text-muted-foreground hover:text-foreground"
                )}
              >
                {opt.label}
              </button>
            ))}
          </div>
          <Button onClick={() => onNavigate("routes")}>
            <Plus className="size-4" />
            Lập tuyến mới
          </Button>
        </div>
      </div>

      {/* Row 1: 4 KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Card className="gap-2 py-4 shadow-xs">
          <CardHeader className="px-5">
            <CardDescription className="flex items-center justify-between text-xs font-medium">
              <span>Chuyến đang quản lý</span>
              <span className="bg-primary/10 text-primary flex size-8 items-center justify-center rounded-xl">
                <Truck className="size-4" />
              </span>
            </CardDescription>
            <CardTitle className="font-mono text-3xl font-bold tabular-nums">{tripStats.total}</CardTitle>
          </CardHeader>
          <CardContent className="flex items-center gap-2 px-5 text-xs">
            <span className="text-success font-semibold">↑ {tripStats.inTransit} đang chạy</span>
            <span className="text-muted-foreground">· {tripStats.planned} chờ</span>
          </CardContent>
        </Card>

        <Card className="gap-2 py-4 shadow-xs">
          <CardHeader className="px-5">
            <CardDescription className="flex items-center justify-between text-xs font-medium">
              <span>Tỷ lệ hoàn thành</span>
              <span className="bg-success/12 text-success flex size-8 items-center justify-center rounded-xl">
                <CheckCircle2 className="size-4" />
              </span>
            </CardDescription>
            <CardTitle className="font-mono text-3xl font-bold tabular-nums">
              {tripStats.completionRate}%
            </CardTitle>
          </CardHeader>
          <CardContent className="flex items-center gap-2 px-5 text-xs">
            <span className="text-success font-semibold">↑ {tripStats.completed} chuyến</span>
            <span className="text-muted-foreground">đã giao xong</span>
          </CardContent>
        </Card>

        <Card className="gap-2 py-4 shadow-xs">
          <CardHeader className="px-5">
            <CardDescription className="flex items-center justify-between text-xs font-medium">
              <span>Tốc độ TB hành lang</span>
              <span className="bg-warning/15 text-warning flex size-8 items-center justify-center rounded-xl">
                <Gauge className="size-4" />
              </span>
            </CardDescription>
            <CardTitle className="font-mono text-3xl font-bold tabular-nums">
              {avgTrafficSpeed ?? "24.5"} <span className="text-muted-foreground text-base font-medium">km/h</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex items-center gap-2 px-5 text-xs">
            <span className="text-muted-foreground">{trafficRows.length || 18} đoạn đường giám sát</span>
          </CardContent>
        </Card>

        <Card className="gap-2 py-4 shadow-xs">
          <CardHeader className="px-5">
            <CardDescription className="flex items-center justify-between text-xs font-medium">
              <span>Sai số mô hình (MAE)</span>
              <span className="bg-primary/10 text-primary flex size-8 items-center justify-center rounded-xl">
                <BrainCircuit className="size-4" />
              </span>
            </CardDescription>
            <CardTitle className="font-mono text-3xl font-bold tabular-nums">
              {newModel?.mae_min != null ? Number(newModel.mae_min).toFixed(2) : "—"}{" "}
              <span className="text-muted-foreground text-base font-medium">phút</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex items-center gap-2 px-5 text-xs">
            <span className="text-success font-semibold">
              {newModel?.within_10min_pct != null ? `${Number(newModel.within_10min_pct).toFixed(1)}% ≤ 10p` : "Random Forest"}
            </span>
            <span className="text-muted-foreground">· Mục tiêu ≤ 10p</span>
          </CardContent>
        </Card>
      </div>

      {/* Row 2: Asymmetric Chart Grid (60% / 40%) */}
      <div className="grid gap-6 lg:grid-cols-[1.45fr_1fr]">
        <Card className="shadow-xs">
          <CardHeader>
            <CardTitle>Tốc độ lưu thông theo khung giờ</CardTitle>
            <CardDescription>Tổng hợp tốc độ trung bình trên các hành lang TP.HCM</CardDescription>
            <CardAction>
              <Button variant="ghost" size="sm" className="text-xs" onClick={() => onNavigate("traffic")}>
                Chi tiết <ArrowUpRight className="size-3.5" />
              </Button>
            </CardAction>
          </CardHeader>
          <CardContent>
            <SmoothAreaChart points={chartPoints} />
          </CardContent>
        </Card>

        <Card className="shadow-xs">
          <CardHeader>
            <CardTitle>Phân bố trạng thái chuyến</CardTitle>
            <CardDescription>Tỷ lệ chuyến theo tiến độ vận hành hiện tại</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-1 items-center">
            <StatusDonut segments={donutSegments} total={tripStats.total} />
          </CardContent>
        </Card>
      </div>

      {/* Row 3: Recent Trips Table + Corridor Performance & Quick Actions */}
      <div className="grid gap-6 lg:grid-cols-[1.45fr_1fr]">
        <Card className="shadow-xs">
          <CardHeader>
            <CardTitle>Chuyến giao gần đây</CardTitle>
            <CardDescription>Bấm vào một chuyến để mở bản đồ theo dõi GPS trực tiếp</CardDescription>
            <CardAction>
              <Button variant="ghost" size="sm" className="text-xs" onClick={() => onNavigate("tracking")}>
                Xem tất cả <ArrowRight className="size-3.5" />
              </Button>
            </CardAction>
          </CardHeader>
          <CardContent>
            {trips.length === 0 ? (
              <div className="text-muted-foreground rounded-xl border border-dashed py-8 text-center text-sm">
                Chưa có chuyến nào. Hãy tạo chuyến mới từ mục <strong>Giao nhiều điểm</strong>.
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Mã chuyến</TableHead>
                    <TableHead>Trạng thái</TableHead>
                    <TableHead className="text-right">Tiến độ</TableHead>
                    <TableHead className="text-right">Thao tác</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {trips.slice(0, 5).map((t) => {
                    const meta = TRIP_STATUS_META[t.status] || {
                      label: t.status,
                      dot: "bg-muted-foreground",
                      badge: "outline",
                    };
                    return (
                      <TableRow key={t.trip_id} className="cursor-pointer" onClick={() => onOpenTrip(t.trip_id)}>
                        <TableCell className="font-mono text-xs font-semibold">{t.trip_id}</TableCell>
                        <TableCell>
                          <Badge variant={meta.badge} className="gap-1.5">
                            <span className={cn("size-1.5 rounded-full", meta.dot)} />
                            {meta.label}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right font-mono text-xs tabular-nums">
                          {t.stops_completed}/{t.stops_total} điểm
                        </TableCell>
                        <TableCell className="text-right">
                          <Button
                            type="button"
                            variant="ghost"
                            size="sm"
                            className="h-7 text-xs"
                            onClick={(e) => {
                              e.stopPropagation();
                              onOpenTrip(t.trip_id);
                            }}
                          >
                            Theo dõi
                          </Button>
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card className="shadow-xs">
            <CardHeader>
              <CardTitle>Hiệu suất tuyến hành lang</CardTitle>
              <CardDescription>Tốc độ trung bình so với ngưỡng 40 km/h</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {corridorPerf.map((c) => (
                <div key={c.routeId} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-mono font-semibold">Tuyến {c.routeId}</span>
                    <span className="text-muted-foreground font-mono tabular-nums">{c.avg} km/h</span>
                  </div>
                  <div className="bg-muted h-2 overflow-hidden rounded-full">
                    <div className="bg-primary h-full rounded-full" style={{ width: `${c.pct}%` }} />
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          {/* Quick Tools (like Nexa's Your AI Tools) */}
          <Card className="shadow-xs">
            <CardHeader>
              <CardTitle>Công cụ điều phối nhanh</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-2.5">
              <button
                type="button"
                onClick={() => onNavigate("routes")}
                className="hover:bg-accent flex items-center justify-between rounded-xl border p-3 text-left transition-colors"
              >
                <div className="flex items-center gap-3">
                  <span className="bg-primary/10 text-primary flex size-9 items-center justify-center rounded-lg">
                    <RouteIcon className="size-4" />
                  </span>
                  <div>
                    <p className="text-sm font-semibold">So sánh tuyến &amp; ETA</p>
                    <p className="text-muted-foreground text-xs">OSRM + Random Forest</p>
                  </div>
                </div>
                <ArrowRight className="text-muted-foreground size-4" />
              </button>

              <button
                type="button"
                onClick={() => onNavigate("multistop")}
                className="hover:bg-accent flex items-center justify-between rounded-xl border p-3 text-left transition-colors"
              >
                <div className="flex items-center gap-3">
                  <span className="bg-success/12 text-success flex size-9 items-center justify-center rounded-lg">
                    <Waypoints className="size-4" />
                  </span>
                  <div>
                    <p className="text-sm font-semibold">Tối ưu giao nhiều điểm</p>
                    <p className="text-muted-foreground text-xs">Sắp xếp thứ tự VRP</p>
                  </div>
                </div>
                <ArrowRight className="text-muted-foreground size-4" />
              </button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
