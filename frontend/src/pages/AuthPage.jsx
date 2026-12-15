import { useState } from "react";
import {
  ArrowRight,
  BrainCircuit,
  Building2,
  CheckCircle2,
  Eye,
  EyeOff,
  Lock,
  Mail,
  MapPinned,
  Moon,
  Route,
  ShieldCheck,
  Sparkles,
  Sun,
  Truck,
  User,
} from "lucide-react";

import { loginDemo, loginUser, registerUser } from "@/services/authService";
import { ErrorAlert } from "@/components/common";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { cn } from "@/lib/utils";

const ROLE_OPTIONS = ["Điều phối viên", "Quản lý đội xe", "Phân tích vận hành"];

export default function AuthPage({ onAuthenticated, dark, onToggleDark }) {
  const [mode, setMode] = useState("login"); // "login" | "register"
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");

  // Login state
  const [loginEmail, setLoginEmail] = useState("dispatcher@logistics-eta.vn");
  const [loginPassword, setLoginPassword] = useState("123456");

  // Register state (grouped per Miller's Law)
  const [fullName, setFullName] = useState("");
  const [regEmail, setRegEmail] = useState("");
  const [company, setCompany] = useState("");
  const [role, setRole] = useState(ROLE_OPTIONS[0]);
  const [regPassword, setRegPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  function switchMode(next) {
    setMode(next);
    setError("");
  }

  function handleLoginSubmit(e) {
    e.preventDefault();
    setError("");
    try {
      const user = loginUser({ email: loginEmail, password: loginPassword });
      onAuthenticated(user);
    } catch (err) {
      setError(err.message);
    }
  }

  function handleRegisterSubmit(e) {
    e.preventDefault();
    setError("");
    if (regPassword !== confirmPassword) {
      setError("Mật khẩu xác nhận không khớp.");
      return;
    }
    try {
      const user = registerUser({
        fullName,
        email: regEmail,
        company,
        role,
        password: regPassword,
      });
      onAuthenticated(user);
    } catch (err) {
      setError(err.message);
    }
  }

  function handleDemoAccess() {
    const user = loginDemo();
    onAuthenticated(user);
  }

  return (
    <div className="bg-background text-foreground relative flex min-h-screen flex-col lg:grid lg:grid-cols-[1.05fr_1fr]">
      {/* Theme toggle floating top-right */}
      <div className="fixed top-4 right-4 z-40">
        <Button
          type="button"
          variant="outline"
          size="icon"
          onClick={onToggleDark}
          aria-label="Đổi giao diện sáng/tối"
          className="bg-card/90 shadow-sm backdrop-blur"
        >
          {dark ? <Sun className="size-4" /> : <Moon className="size-4" />}
        </Button>
      </div>

      {/* Left Brand & Control Tower Showcase */}
      <div className="bg-slate-950 text-slate-50 relative hidden flex-col justify-between overflow-hidden p-10 lg:flex xl:p-14">
        <div
          aria-hidden
          className="pointer-events-none absolute inset-0 opacity-30"
          style={{
            backgroundImage:
              "radial-gradient(circle at 20% 20%, rgba(59,130,246,0.35), transparent 45%), radial-gradient(circle at 80% 80%, rgba(16,185,129,0.22), transparent 45%)",
          }}
        />
        <div
          aria-hidden
          className="pointer-events-none absolute inset-0 opacity-20"
          style={{
            backgroundImage: "radial-gradient(rgba(148,163,184,0.35) 1px, transparent 1px)",
            backgroundSize: "24px 24px",
          }}
        />

        {/* Brand Header */}
        <div className="relative z-10 flex items-center gap-3">
          <div className="bg-primary text-primary-foreground flex size-10 items-center justify-center rounded-xl shadow-md">
            <MapPinned className="size-5" />
          </div>
          <div>
            <p className="text-base font-bold tracking-tight">Logistics ETA</p>
            <p className="font-mono text-[11px] tracking-wider text-slate-400 uppercase">Control Tower · TP.HCM</p>
          </div>
        </div>

        {/* Hero Copy & Mini Telemetry Preview */}
        <div className="relative z-10 my-auto space-y-8 py-8">
          <div className="space-y-4">
            <Badge className="border-primary/40 bg-primary/15 text-blue-300 font-mono text-[11px]">
              <Sparkles className="size-3" /> OSRM + RANDOM FOREST ETA
            </Badge>
            <h1 className="text-3xl leading-tight font-bold tracking-tight xl:text-4xl">
              Trung tâm điều phối &amp; dự báo thời gian giao hàng thông minh
            </h1>
            <p className="max-w-lg text-sm leading-relaxed text-slate-300">
              Tối ưu lựa chọn tuyến đường theo giờ khởi hành, điều phối giao hàng đa điểm và giám sát rủi ro trễ theo
              thời gian thực tại TP.HCM.
            </p>
          </div>

          {/* Mini Control Tower Preview Card */}
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5 backdrop-blur-md">
            <div className="mb-4 flex items-center justify-between text-xs text-slate-300">
              <span className="flex items-center gap-2 font-medium">
                <span className="relative flex size-2">
                  <span className="bg-emerald-400 absolute inline-flex size-full animate-ping rounded-full opacity-75" />
                  <span className="bg-emerald-400 relative inline-flex size-2 rounded-full" />
                </span>
                Hành lang giao thông TP.HCM
              </span>
              <span className="font-mono text-slate-400">LIVE TELEMETRY</span>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="rounded-xl border border-white/10 bg-slate-900/70 p-3">
                <p className="text-[11px] text-slate-400">Độ chính xác ML</p>
                <p className="mt-1 font-mono text-lg font-bold text-emerald-400">≤ 10 phút</p>
              </div>
              <div className="rounded-xl border border-white/10 bg-slate-900/70 p-3">
                <p className="text-[11px] text-slate-400">Tối ưu VRP</p>
                <p className="mt-1 font-mono text-lg font-bold text-blue-400">Đa điểm</p>
              </div>
              <div className="rounded-xl border border-white/10 bg-slate-900/70 p-3">
                <p className="text-[11px] text-slate-400">Cảnh báo trễ</p>
                <p className="mt-1 font-mono text-lg font-bold text-amber-400">Realtime</p>
              </div>
            </div>
          </div>

          {/* 3 Feature Highlights (Law of Proximity) */}
          <div className="grid gap-3 text-sm text-slate-300">
            <div className="flex items-center gap-3">
              <Route className="size-4 shrink-0 text-blue-400" />
              <span>So sánh đa tuyến ứng viên từ OSRM kèm dự báo ML theo khung giờ.</span>
            </div>
            <div className="flex items-center gap-3">
              <Truck className="size-4 shrink-0 text-emerald-400" />
              <span>Theo dõi GPS trực tiếp, tự động cập nhật ETA &amp; phát hiện nguy cơ trễ.</span>
            </div>
            <div className="flex items-center gap-3">
              <BrainCircuit className="size-4 shrink-0 text-purple-400" />
              <span>Đánh giá minh bạch MAE &amp; Benchmark API trên từng nguồn dữ liệu.</span>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="relative z-10 flex items-center justify-between border-t border-white/10 pt-5 text-xs text-slate-400">
          <span>© 2026 Logistics ETA System</span>
          <span className="font-mono">OpenGIS · OSRM · FastAPI</span>
        </div>
      </div>

      {/* Right Auth Form Panel */}
      <div className="flex flex-1 flex-col items-center justify-center px-4 py-10 sm:px-8">
        <div className="w-full max-w-[440px] space-y-6">
          {/* Mobile Brand Header */}
          <div className="flex items-center gap-3 lg:hidden">
            <div className="bg-primary text-primary-foreground flex size-9 items-center justify-center rounded-xl">
              <MapPinned className="size-5" />
            </div>
            <div>
              <p className="text-sm font-bold tracking-tight">Logistics ETA</p>
              <p className="text-muted-foreground font-mono text-[10px]">CONTROL TOWER · TP.HCM</p>
            </div>
          </div>

          {/* Hick's Law: Clean 2-tab switcher */}
          <div className="bg-muted grid grid-cols-2 rounded-xl p-1" role="tablist" aria-label="Chế độ xác thực">
            <button
              type="button"
              role="tab"
              aria-selected={mode === "login"}
              onClick={() => switchMode("login")}
              className={cn(
                "rounded-lg py-2.5 text-sm font-semibold transition-all",
                mode === "login" ? "bg-card text-foreground shadow-xs" : "text-muted-foreground hover:text-foreground",
              )}
            >
              Đăng nhập
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={mode === "register"}
              onClick={() => switchMode("register")}
              className={cn(
                "rounded-lg py-2.5 text-sm font-semibold transition-all",
                mode === "register"
                  ? "bg-card text-foreground shadow-xs"
                  : "text-muted-foreground hover:text-foreground",
              )}
            >
              Đăng ký
            </button>
          </div>

          <Card className="shadow-sm">
            <CardContent className="pt-6">
              {mode === "login" ? (
                <form onSubmit={handleLoginSubmit} className="space-y-5">
                  <div className="space-y-1">
                    <h2 className="text-xl font-bold tracking-tight">Chào mừng trở lại</h2>
                    <p className="text-muted-foreground text-sm">
                      Đăng nhập để truy cập bảng điều phối và theo dõi chuyến giao.
                    </p>
                  </div>

                  {/* Law of Proximity: Tightly grouped credentials */}
                  <div className="space-y-4">
                    <div className="grid gap-1.5">
                      <Label htmlFor="login-email" className="text-xs font-medium">
                        Email công việc
                      </Label>
                      <div className="relative">
                        <Mail className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2" />
                        <Input
                          id="login-email"
                          type="email"
                          className="h-10 pl-9"
                          placeholder="name@company.vn"
                          value={loginEmail}
                          onChange={(e) => setLoginEmail(e.target.value)}
                          required
                        />
                      </div>
                    </div>

                    <div className="grid gap-1.5">
                      <Label htmlFor="login-password" className="text-xs font-medium">
                        Mật khẩu
                      </Label>
                      <div className="relative">
                        <Lock className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2" />
                        <Input
                          id="login-password"
                          type={showPassword ? "text" : "password"}
                          className="h-10 pr-10 pl-9"
                          placeholder="••••••••"
                          value={loginPassword}
                          onChange={(e) => setLoginPassword(e.target.value)}
                          required
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword((s) => !s)}
                          className="text-muted-foreground hover:text-foreground absolute top-1/2 right-3 -translate-y-1/2"
                          aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                        >
                          {showPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                        </button>
                      </div>
                    </div>
                  </div>

                  <ErrorAlert title="Đăng nhập thất bại">{error}</ErrorAlert>

                  {/* Fitts's Law: Large, reachable bottom CTA */}
                  <div className="space-y-2.5 pt-1">
                    <Button type="submit" size="lg" className="h-11 w-full text-sm font-semibold">
                      Đăng nhập vào Control Tower
                      <ArrowRight className="size-4" />
                    </Button>
                    <Button
                      type="button"
                      variant="outline"
                      size="lg"
                      className="h-10 w-full text-xs font-medium"
                      onClick={handleDemoAccess}
                    >
                      <ShieldCheck className="text-primary size-4" />
                      Vào nhanh với tài khoản Demo (Điều phối viên)
                    </Button>
                  </div>
                </form>
              ) : (
                <form onSubmit={handleRegisterSubmit} className="space-y-5">
                  <div className="space-y-1">
                    <h2 className="text-xl font-bold tracking-tight">Tạo tài khoản điều phối</h2>
                    <p className="text-muted-foreground text-sm">
                      Thiết lập hồ sơ để quản lý tuyến giao hàng và theo dõi đội xe.
                    </p>
                  </div>

                  {/* Miller's Law: Group 1 - Thông tin cá nhân */}
                  <div className="space-y-3 rounded-xl border p-3.5">
                    <p className="text-muted-foreground font-mono text-[11px] font-semibold tracking-wider uppercase">
                      1. Thông tin cá nhân
                    </p>
                    <div className="grid gap-1.5">
                      <Label htmlFor="reg-name" className="text-xs font-medium">
                        Họ và tên
                      </Label>
                      <div className="relative">
                        <User className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2" />
                        <Input
                          id="reg-name"
                          className="h-10 pl-9"
                          placeholder="Nguyễn Văn A"
                          value={fullName}
                          onChange={(e) => setFullName(e.target.value)}
                          required
                        />
                      </div>
                    </div>
                    <div className="grid gap-1.5">
                      <Label htmlFor="reg-email" className="text-xs font-medium">
                        Email công việc
                      </Label>
                      <div className="relative">
                        <Mail className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2" />
                        <Input
                          id="reg-email"
                          type="email"
                          className="h-10 pl-9"
                          placeholder="name@company.vn"
                          value={regEmail}
                          onChange={(e) => setRegEmail(e.target.value)}
                          required
                        />
                      </div>
                    </div>
                  </div>

                  {/* Miller's Law: Group 2 - Đơn vị vận hành */}
                  <div className="space-y-3 rounded-xl border p-3.5">
                    <p className="text-muted-foreground font-mono text-[11px] font-semibold tracking-wider uppercase">
                      2. Đơn vị vận hành
                    </p>
                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="grid gap-1.5">
                        <Label htmlFor="reg-company" className="text-xs font-medium">
                          Công ty / Đội xe
                        </Label>
                        <div className="relative">
                          <Building2 className="text-muted-foreground pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2" />
                          <Input
                            id="reg-company"
                            className="h-10 pl-9"
                            placeholder="Saigon Express"
                            value={company}
                            onChange={(e) => setCompany(e.target.value)}
                          />
                        </div>
                      </div>
                      <div className="grid gap-1.5">
                        <Label className="text-xs font-medium">Vai trò</Label>
                        <Select value={role} onValueChange={setRole}>
                          <SelectTrigger className="h-10 w-full">
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {ROLE_OPTIONS.map((item) => (
                              <SelectItem key={item} value={item}>
                                {item}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                  </div>

                  {/* Miller's Law: Group 3 - Bảo mật */}
                  <div className="space-y-3 rounded-xl border p-3.5">
                    <p className="text-muted-foreground font-mono text-[11px] font-semibold tracking-wider uppercase">
                      3. Bảo mật tài khoản
                    </p>
                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="grid gap-1.5">
                        <Label htmlFor="reg-pass" className="text-xs font-medium">
                          Mật khẩu (≥ 6 ký tự)
                        </Label>
                        <Input
                          id="reg-pass"
                          type={showPassword ? "text" : "password"}
                          className="h-10"
                          placeholder="••••••••"
                          value={regPassword}
                          onChange={(e) => setRegPassword(e.target.value)}
                          required
                        />
                      </div>
                      <div className="grid gap-1.5">
                        <Label htmlFor="reg-confirm" className="text-xs font-medium">
                          Xác nhận mật khẩu
                        </Label>
                        <Input
                          id="reg-confirm"
                          type={showPassword ? "text" : "password"}
                          className="h-10"
                          placeholder="••••••••"
                          value={confirmPassword}
                          onChange={(e) => setConfirmPassword(e.target.value)}
                          required
                        />
                      </div>
                    </div>
                    {regPassword && confirmPassword && regPassword === confirmPassword && (
                      <p className="text-success flex items-center gap-1.5 text-xs">
                        <CheckCircle2 className="size-3.5" /> Mật khẩu khớp
                      </p>
                    )}
                  </div>

                  <ErrorAlert title="Không thể đăng ký">{error}</ErrorAlert>

                  {/* Fitts's Law: Large bottom submit button */}
                  <Button type="submit" size="lg" className="h-11 w-full text-sm font-semibold">
                    Tạo tài khoản &amp; Bắt đầu
                    <ArrowRight className="size-4" />
                  </Button>
                </form>
              )}
            </CardContent>
          </Card>

          <p className="text-muted-foreground text-center text-xs">
            {mode === "login" ? (
              <>
                Chưa có tài khoản?{" "}
                <button
                  type="button"
                  onClick={() => switchMode("register")}
                  className="text-primary font-semibold hover:underline"
                >
                  Đăng ký ngay
                </button>
              </>
            ) : (
              <>
                Đã có tài khoản?{" "}
                <button
                  type="button"
                  onClick={() => switchMode("login")}
                  className="text-primary font-semibold hover:underline"
                >
                  Đăng nhập
                </button>
              </>
            )}
          </p>
        </div>
      </div>
    </div>
  );
}
