// Các khối giao diện dùng chung cho mọi trang, dựng từ component shadcn/ui.
import React from "react";
import { AlertCircle, CheckCircle2 } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

// Tiêu đề trang: nhãn tuần, tên trang, mô tả và nút hành động bên phải
export function PageHeader({ eyebrow, title, description, actions }) {
  return (
    <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div className="space-y-1.5">
        {/* Nhãn "Tuần n" là ghi chú nội bộ của nhóm nên không hiển thị cho người dùng */}
        <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">{title}</h1>
        {description && <p className="text-muted-foreground text-sm sm:text-base">{description}</p>}
      </div>
      {actions && <div className="flex shrink-0 gap-2">{actions}</div>}
    </div>
  );
}

// Ô số liệu (KPI)
export function StatCard({ label, value, hint, icon: Icon, valueClassName, className }) {
  return (
    <Card className={cn("gap-2 py-5", className)}>
      <CardHeader className="px-5">
        <CardDescription className="flex items-center justify-between gap-2">
          {label}
          {Icon && <Icon className="text-muted-foreground size-4" />}
        </CardDescription>
        <CardTitle className={cn("text-2xl font-semibold tabular-nums", valueClassName)}>{value}</CardTitle>
      </CardHeader>
      {hint && <CardContent className="text-muted-foreground px-5 text-xs">{hint}</CardContent>}
    </Card>
  );
}

// Ô nhập có nhãn
export function Field({ id, label, hint, className, ...inputProps }) {
  return (
    <div className={cn("grid gap-2", className)}>
      <Label htmlFor={id}>{label}</Label>
      <Input id={id} {...inputProps} />
      {hint && <p className="text-muted-foreground text-xs">{hint}</p>}
    </div>
  );
}

export function ErrorAlert({ title = "Có lỗi xảy ra", children }) {
  if (!children) return null;
  return (
    <Alert variant="destructive">
      <AlertCircle />
      <AlertTitle>{title}</AlertTitle>
      <AlertDescription>{children}</AlertDescription>
    </Alert>
  );
}

export function SuccessAlert({ children }) {
  if (!children) return null;
  return (
    <Alert variant="success">
      <CheckCircle2 />
      <AlertTitle>{children}</AlertTitle>
    </Alert>
  );
}

export function EmptyState({ icon: Icon, children }) {
  return (
    <div className="text-muted-foreground flex flex-col items-center justify-center gap-2 rounded-lg border border-dashed px-6 py-10 text-center text-sm">
      {Icon && <Icon className="size-6" />}
      {children}
    </div>
  );
}

// Khung chứa bản đồ Leaflet với chiều cao cố định
export function MapFrame({ className, children }) {
  return (
    <div className={cn("bg-muted relative h-[360px] overflow-hidden rounded-lg border", className)}>{children}</div>
  );
}

// Biểu đồ donut + lưới chỉ số màu, dùng cho các số liệu được chia theo nhóm (ví dụ: rủi ro, tốc độ)
export function DonutStat({ segments, centerValue, centerLabel }) {
  const total = segments.reduce((sum, s) => sum + (s.value || 0), 0);
  let acc = 0;
  const stops = total
    ? segments
        .map((s) => {
          const start = (acc / total) * 360;
          acc += s.value || 0;
          const end = (acc / total) * 360;
          return `${s.color} ${start}deg ${end}deg`;
        })
        .join(", ")
    : "var(--muted) 0deg 360deg";

  return (
    <div className="flex flex-col items-center gap-5 sm:flex-row">
      <div
        className="relative flex size-36 shrink-0 items-center justify-center rounded-full"
        style={{ background: `conic-gradient(${stops})` }}
      >
        <div className="bg-card absolute inset-3 flex flex-col items-center justify-center rounded-full text-center">
          <span className="text-2xl font-bold tabular-nums">{centerValue}</span>
          <span className="text-muted-foreground px-2 text-[11px] leading-tight">{centerLabel}</span>
        </div>
      </div>
      <div className="grid flex-1 grid-cols-2 gap-3">
        {segments.map((s) => (
          <div
            key={s.label}
            className="rounded-md border py-1.5 pr-2 pl-2.5"
            style={{ borderLeftWidth: 3, borderLeftColor: s.color }}
          >
            <p className="text-muted-foreground text-[11px]">{s.label}</p>
            <p className="text-sm font-semibold tabular-nums">{s.value}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

// Thanh thông tin nổi phía dưới bản đồ, gom các chỉ số quan trọng vào một dải
export function MapInfoBar({ items, className }) {
  return (
    <div
      className={cn(
        "bg-foreground/85 text-background pointer-events-none absolute inset-x-3 bottom-3 z-[400] flex flex-wrap gap-x-5 gap-y-2 rounded-lg px-4 py-2.5 shadow-lg backdrop-blur",
        className
      )}
    >
      {items.map((it) => (
        <div key={it.label} className="flex items-center gap-2">
          {it.icon && <it.icon className="size-4 opacity-75" />}
          <div className="leading-tight">
            <p className="text-[10px] opacity-70">{it.label}</p>
            <p className="text-sm font-semibold">{it.value}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
