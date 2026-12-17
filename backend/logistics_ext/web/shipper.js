"use strict";
if (requireSession(["shipper"])) { render(); }

async function render() {
  await loadNotifs();
  await renderShipper();
  buildSidebarNav();
}

async function renderShipper() {
  const routes = await api("/routes");
  $("panels").innerHTML = `<div class="panel"><h2>Tuyến được phân công</h2>${routes.map((r) => {
    let act = "";
    if (r.status === "PLANNED") act = `<button data-start="${r.route_id}">Bắt đầu giao</button>`;
    if (r.status === "IN_PROGRESS") act = `<button data-sim="${r.route_id}" data-trip="${esc(r.trip_id)}">Mô phỏng chạy theo đường dự kiến</button>
      <input id="g-${r.route_id}" placeholder="vĩ độ, kinh độ" aria-label="Vị trí GPS" style="max-width:200px"><button class="ghost" data-gps="${r.route_id}">Gửi vị trí</button>` +
      r.stops.filter((s) => s.status === "PENDING").map((s) => `<button class="danger small" data-fail="${r.route_id}:${s.order_id}">Giao thất bại ${esc(s.order_code)}</button>`).join("");
    return routeCard(r).replace(/<\/div>$/, `<div class="actions">${act}</div></div>`);
  }).join("") || '<div class="empty">Chưa có tuyến được phân công.</div>'}</div>`;
  document.querySelectorAll("[data-start]").forEach((b) => (b.onclick = run(async () => { await api(`/routes/${b.dataset.start}/start`, { method: "POST" }); render(); })));
  document.querySelectorAll("[data-gps]").forEach((b) => (b.onclick = run(async () => {
    const [lat, lng] = $("g-" + b.dataset.gps).value.split(",").map((x) => parseFloat(x));
    const r = await api(`/routes/${b.dataset.gps}/gps`, { method: "POST", body: { lat, lng, speed_kmh: 30 } }); toast(r.message || "Đã gửi vị trí"); render();
  })));
  document.querySelectorAll("[data-fail]").forEach((b) => (b.onclick = run(async () => {
    const [rid, oid] = b.dataset.fail.split(":"); const reason = await ask("Báo giao thất bại", "Lý do giao thất bại"); if (!reason) return;
    await api(`/routes/${rid}/orders/${oid}/fail`, { method: "POST", body: { reason } }); render();
  })));
  document.querySelectorAll("[data-sim]").forEach((b) => (b.onclick = run(() => simulate(b.dataset.sim, b.dataset.trip))));
}
// Phát lại các điểm GPS mô phỏng của hệ thống ETA (GET /api/v1/trips/{id}/replay) qua API của shipper.
async function simulate(routeId, tripId) {
  const rep = await (await fetch(`/api/v1/trips/${encodeURIComponent(tripId)}/replay?step_m=150`)).json();
  const pts = rep.points || []; if (!pts.length) throw new Error("Không có điểm mô phỏng");
  const start = Date.now() - (pts.length + 5) * 1000; let i = 0; toast(`Bắt đầu mô phỏng ${pts.length} điểm GPS`); clearInterval(simTimer);
  simTimer = setInterval(async () => {
    if (i >= pts.length) { clearInterval(simTimer); toast("Mô phỏng xong"); render(); return; }
    const p = pts[i]; const ts = new Date(start + i * 1000).toISOString(); i++;
    try {
      const r = await api(`/routes/${routeId}/gps`, { method: "POST", body: { lat: p.lat, lng: p.lng, speed_kmh: 30, timestamp: ts } });
      if (r.completed_stops?.length) render();
      if (r.route?.status === "COMPLETED") { clearInterval(simTimer); toast("Tuyến hoàn thành"); render(); }
    } catch (e) { clearInterval(simTimer); toast(e.message); }
  }, 350);
}
