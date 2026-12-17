"use strict";
// ---------- Dùng chung cho mọi trang (login.js, staff.js, shipper.js, customer.js) ----------
// audit 12/2026: tách giao diện /ext từ 1 trang dùng chung (app.js cũ, tự đổi nội dung theo
// role) thành 4 trang HTML riêng theo vai trò (index.html đăng nhập, staff.html, shipper.html,
// customer.html) — mỗi vai trò vào đúng trang của mình, không còn chung 1 chỗ. Phiên đăng nhập
// (token + thông tin người dùng) lưu ở sessionStorage (riêng theo từng tab trình duyệt, mất khi
// đóng tab) để giữ được qua lượt chuyển trang — trước đây chỉ là biến JavaScript trong bộ nhớ nên
// mất ngay khi chuyển trang.
const API = "/ext/api";
const TZ = "Asia/Ho_Chi_Minh";
const LABEL = { NEW:"Mới tạo", CONFIRMED:"Đã xác nhận", ASSIGNED:"Đã phân công", IN_DELIVERY:"Đang giao", DELIVERED:"Giao thành công", FAILED:"Giao thất bại", CANCELLED:"Đã hủy",
  PLANNED:"Chờ bắt đầu", IN_PROGRESS:"Đang chạy", COMPLETED:"Hoàn thành", PENDING:"Chờ giao", on_time:"Đúng hạn", at_risk:"Có nguy cơ trễ", late:"Đã trễ" };
const TONE = { NEW:"neutral", CONFIRMED:"info", ASSIGNED:"info", IN_DELIVERY:"warn", DELIVERED:"ok", FAILED:"bad", CANCELLED:"neutral",
  PLANNED:"neutral", IN_PROGRESS:"warn", COMPLETED:"ok", PENDING:"info", on_time:"ok", at_risk:"warn", late:"bad" };
const FLOW = ["NEW", "CONFIRMED", "ASSIGNED", "IN_DELIVERY", "DELIVERED"];
const ROLE = { admin: "Quản trị", staff: "Nhân viên", manager: "Quản lý", shipper: "Shipper", customer: "Khách hàng" };
// Sau khi đăng nhập ở index.html, mỗi role vào đúng trang riêng của mình.
const ROUTE_FOR_ROLE = { customer: "customer.html", staff: "staff.html", admin: "staff.html", manager: "staff.html", shipper: "shipper.html" };
let token = null, me = null, simTimer = null, pollTimer = null;

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
const badge = (v) => `<span class="badge b-${TONE[v] || "neutral"}">${esc(LABEL[v] || v)}</span>`;
const fmtTime = (iso) => { if (!iso) return "–"; const d = new Date(iso); return isNaN(d) ? esc(iso) : d.toLocaleString("vi-VN", { timeZone: TZ, hour12: false, day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }); };

function toast(text) { const m = $("msg"); if (!m) return; m.textContent = text; m.style.display = "block"; clearTimeout(toast.t); toast.t = setTimeout(() => (m.style.display = "none"), 4500); }
async function api(path, opts = {}) {
  const res = await fetch(API + path, { ...opts, headers: { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}) }, body: opts.body ? JSON.stringify(opts.body) : undefined });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && token) { logout(); throw new Error("Phiên đăng nhập đã hết hạn, hãy đăng nhập lại"); }
  if (!res.ok) { const d = data && data.detail; throw new Error(typeof d === "string" ? d : Array.isArray(d) ? d.map((e) => e.msg).join("; ") : "Lỗi " + res.status); }
  return data;
}
const run = (fn) => async (...a) => { try { await fn(...a); } catch (e) { toast(e.message); } };

// ---------- hộp thoại nhập lý do (thay cho prompt) ----------
function ask(title, label) {
  return new Promise((resolve) => {
    const dlg = $("dlg"); $("dlg-title").textContent = title; $("dlg-label").textContent = label; $("dlg-input").value = "";
    dlg.onclose = () => resolve(dlg.returnValue === "ok" ? $("dlg-input").value.trim() || null : null);
    dlg.showModal(); $("dlg-input").focus();
  });
}

// ---------- phiên đăng nhập (dùng ở đầu mỗi trang staff.html/shipper.html/customer.html) ----------
// allowedRoles: vai trò được phép xem trang này — vào nhầm trang (vd. customer mở staff.html)
// hoặc chưa đăng nhập đều bị đưa về index.html, không hiện gì của trang đó ra ngoài.
function requireSession(allowedRoles) {
  token = sessionStorage.getItem("ext_token");
  const meRaw = sessionStorage.getItem("ext_me");
  if (!token || !meRaw) { location.replace("index.html"); return null; }
  try { me = JSON.parse(meRaw); } catch { location.replace("index.html"); return null; }
  if (!allowedRoles.includes(me.role)) { location.replace(ROUTE_FOR_ROLE[me.role] || "index.html"); return null; }
  $("who").textContent = me.full_name; $("who-role").textContent = ROLE[me.role];
  $("avatar-initial").textContent = (me.full_name || "?").trim().charAt(0).toUpperCase();
  $("b-logout").onclick = logout;
  $("b-bell").onclick = () => { const box = $("notif-box"); box.classList.toggle("hidden"); $("b-bell").setAttribute("aria-expanded", String(!box.classList.contains("hidden"))); };
  $("b-readall").onclick = run(async () => { await api("/notifications/read-all", { method: "POST" }); await loadNotifs(); });
  clearInterval(pollTimer); pollTimer = setInterval(() => run(loadNotifs)(), 15000);
  return me;
}
function logout() {
  sessionStorage.removeItem("ext_token"); sessionStorage.removeItem("ext_me");
  clearInterval(simTimer); clearInterval(pollTimer);
  location.replace("index.html");
}

// ---------- thông báo (chuông) ----------
async function loadNotifs() {
  const list = await api("/notifications"); const unread = list.filter((n) => !n.is_read).length;
  const c = $("bell-count"); c.textContent = unread > 99 ? "99+" : unread; c.classList.toggle("hidden", unread === 0);
  $("notifs").innerHTML = list.length ? list.slice(0, 20).map((n) => `<div class="item"><div class="top"><b>${esc(n.title)}</b><span class="muted">${fmtTime(n.created_at)}</span></div>${esc(n.message)} ${n.is_read ? "" : '<span class="badge b-bad">mới</span>'}</div>`).join("") : '<div class="empty">Chưa có thông báo.</div>';
}
// Tự dựng menu sidebar từ tiêu đề (h2) của các panel vừa render, cuộn mượt tới panel khi bấm.
function buildSidebarNav() {
  const nav = $("sidebar-nav"); if (!nav) return;
  const panels = [...document.querySelectorAll("#panels > .panel")];
  nav.innerHTML = panels.map((p, i) => {
    const title = p.querySelector("h2")?.textContent || `Mục ${i + 1}`;
    if (!p.id) p.id = "panel-" + i;
    return `<a href="#${p.id}" class="${i === 0 ? "active" : ""}"><span class="dot"></span>${esc(title)}</a>`;
  }).join("");
  nav.querySelectorAll("a").forEach((a) => (a.onclick = (e) => {
    e.preventDefault();
    document.getElementById(a.getAttribute("href").slice(1))?.scrollIntoView({ behavior: "smooth", block: "start" });
    nav.querySelectorAll("a").forEach((x) => x.classList.remove("active")); a.classList.add("active");
  }));
}

// ---------- thành phần dùng chung giữa các trang (đơn hàng, tuyến) ----------
function stepper(status) {
  if (["FAILED", "CANCELLED"].includes(status)) return `<div class="steps">${badge(status)}</div>`;
  const i = FLOW.indexOf(status);
  return `<div class="steps" aria-label="Tiến trình đơn">${FLOW.map((s, k) => `<span class="s ${k === i ? "cur" : ""}">${k < i ? "✓ " : ""}${esc(LABEL[s])}</span>`).join("→")}</div>`;
}
function orderCard(o, extra = "") {
  const canCancel = me.role !== "shipper" && (me.role === "customer" ? ["NEW", "CONFIRMED"] : ["NEW", "CONFIRMED", "ASSIGNED"]).includes(o.status);
  return `<div class="item"><div class="top"><b>${esc(o.order_code)}</b>${badge(o.status)}</div>
    <div class="muted">${esc(o.delivery_address)} · ${o.items.map((i) => esc(i.item_name) + " ×" + i.quantity).join(", ")}${o.deadline ? " · hạn " + fmtTime(o.deadline) : ""}</div>
    ${stepper(o.status)}
    <div class="actions">${canCancel ? `<button class="danger small" data-cancel="${o.order_id}">Hủy đơn</button>` : ""}${extra}</div></div>`;
}
// Sơ đồ tuyến (SVG): không cần nền bản đồ, nên không phụ thuộc dịch vụ bên ngoài.
function routeDiagram(r) {
  const pts = [{ lat: r.depot_lat, lng: r.depot_lng, kind: "depot", label: "Kho" }, ...r.stops.map((s) => ({ lat: s.lat, lng: s.lng, kind: s.status, label: String(s.seq), title: `${s.order_code} · ${LABEL[s.status]}` }))];
  const veh = r.live && r.live.last_location ? { lat: r.live.last_location.lat, lng: r.live.last_location.lng } : null;
  const all = veh ? [...pts, veh] : pts, W = 600, H = 240, pad = 30;
  const lats = all.map((p) => p.lat), lngs = all.map((p) => p.lng), k = Math.cos((lats.reduce((a, b) => a + b, 0) / lats.length) * Math.PI / 180);
  const minLat = Math.min(...lats), maxLat = Math.max(...lats), minLng = Math.min(...lngs), maxLng = Math.max(...lngs);
  const spanX = Math.max((maxLng - minLng) * k, 1e-5), spanY = Math.max(maxLat - minLat, 1e-5), sc = Math.min((W - 2 * pad) / spanX, (H - 2 * pad) / spanY);
  const ox = (W - spanX * sc) / 2, oy = (H - spanY * sc) / 2;
  const X = (lng) => ox + (lng - minLng) * k * sc, Y = (lat) => H - oy - (lat - minLat) * sc;
  const col = { depot: "var(--ink)", COMPLETED: "var(--ok)", FAILED: "var(--bad)", CANCELLED: "var(--muted)", PENDING: "var(--info)" };
  const line = pts.filter((p) => p.kind !== "CANCELLED").map((p) => `${X(p.lng).toFixed(1)},${Y(p.lat).toFixed(1)}`).join(" ");
  return `<svg class="diagram" viewBox="0 0 ${W} ${H}" role="img" aria-label="Sơ đồ tuyến: kho và ${r.stops.length} điểm giao">
    <polyline points="${line}" fill="none" stroke="var(--muted)" stroke-width="2" stroke-dasharray="6 4"/>
    ${pts.map((p) => `<g><title>${esc(p.title || "Kho xuất phát")}</title><circle cx="${X(p.lng).toFixed(1)}" cy="${Y(p.lat).toFixed(1)}" r="${p.kind === "depot" ? 9 : 11}" fill="${col[p.kind]}"/><text x="${X(p.lng).toFixed(1)}" y="${(Y(p.lat) + 4).toFixed(1)}" text-anchor="middle" style="fill:#fff;font-weight:700">${p.kind === "depot" ? "K" : esc(p.label)}</text></g>`).join("")}
    ${veh ? `<g><title>Vị trí xe</title><path d="M${X(veh.lng)} ${Y(veh.lat) - 11} l8 16 h-16 z" fill="var(--warn)" stroke="var(--ink)" stroke-width="1"/></g>` : ""}</svg>
    <div class="muted">Sơ đồ tuyến (không phải bản đồ nền): K = kho, số = thứ tự giao${veh ? ", ▲ = vị trí xe" : ""}. Xanh lá: đã giao · xanh dương: chờ · đỏ: thất bại.</div>`;
}
function routeCard(r) {
  const l = r.live, alerts = r.open_alerts || [];
  const metrics = l ? `<div class="metrics"><div class="metric"><span class="muted">ETA điểm kế</span><b>${l.current_eta_min ?? "–"} phút</b></div>
      <div class="metric"><span class="muted">ETA điểm cuối</span><b>${l.eta_to_last_stop_min ?? "–"} phút</b></div>
      <div class="metric"><span class="muted">Còn lại</span><b>${l.remaining_distance_km ?? "–"} km</b></div>
      <div class="metric"><span class="muted">Rủi ro trễ</span><b>${badge(l.delay_risk || "on_time")}</b></div></div>` : "";
  return `<div class="item"><div class="top"><b>Tuyến #${r.route_id} · ${esc(r.shipper_name)} (${esc(r.vehicle_id)})</b>${badge(r.status)}</div>
    <div class="muted">${r.stops.map((s) => `${s.seq}. ${esc(s.order_code)} ${badge(s.status)}`).join(" &nbsp; ")}${r.optimized ? " · đã tối ưu thứ tự" : ""}</div>
    ${alerts.map((a) => `<div class="item alert ${a.level}" role="alert"><b>${a.level === "late" ? "Đã trễ hạn" : "Nguy cơ trễ hạn"}</b> · ETA ${a.eta_min} phút${a.slack_min != null ? ` · dư địa ${a.slack_min} phút` : ""}</div>`).join("")}
    ${metrics}${routeDiagram(r)}</div>`;
}
const wireCancel = () => document.querySelectorAll("[data-cancel]").forEach((b) => (b.onclick = run(async () => {
  const reason = me.role === "customer" ? "Khách hàng hủy" : await ask("Hủy đơn hàng", "Lý do hủy"); if (reason === null) return;
  await api(`/orders/${b.dataset.cancel}/cancel`, { method: "POST", body: { reason } }); location.reload();
})));
