const API = "/dispatch/api";

function headers() {
  const role = document.getElementById("role").value;
  const vehicleId = document.getElementById("vehicleId").value.trim();
  const h = { "Content-Type": "application/json", "X-Role": role };
  if (vehicleId) h["X-Vehicle-Id"] = vehicleId;
  return h;
}

async function loadToday() {
  const res = await fetch(`${API}/today`, { headers: headers() });
  const data = await res.json();
  if (!res.ok) {
    document.getElementById("today-stats").textContent = data.detail || "Lỗi tải dữ liệu";
    return;
  }
  document.getElementById("today-stats").innerHTML = `
    <span>Tổng chuyến: ${data.total_trips}</span>
    <span>Quá hạn: ${data.trips_overdue}</span>
    <span>Sắp đến hạn: ${data.trips_due_soon}</span>
    <span>Im lặng: ${data.trips_silent}</span>`;
  const tbody = document.querySelector("#today-table tbody");
  tbody.innerHTML = "";
  for (const row of data.rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${row.trip_id}</td><td>${row.vehicle_id ?? ""}</td><td>${row.status ?? ""}</td>
      <td>${row.overdue_stops.length}</td><td>${row.due_soon_stops.length}</td>
      <td>${row.silent_minutes ?? ""}</td>`;
    tbody.appendChild(tr);
  }
}

async function loadReports() {
  const res = await fetch(`${API}/delay-reports`, { headers: headers() });
  const rows = await res.json();
  const tbody = document.querySelector("#reports-table tbody");
  tbody.innerHTML = "";
  if (!Array.isArray(rows)) return;
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.report_id}</td><td>${r.trip_id}</td><td>${r.reason}</td>
      <td>${r.extra_minutes ?? ""}</td><td>${r.source}</td>
      <td><button data-id="${r.report_id}" class="del">Xoá</button></td>`;
    tbody.appendChild(tr);
  }
  tbody.querySelectorAll(".del").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await fetch(`${API}/delay-reports/${btn.dataset.id}`, { method: "DELETE" });
      loadReports();
    });
  });
}

document.getElementById("refresh").addEventListener("click", () => {
  loadToday();
  loadReports();
});

document.getElementById("report-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const payload = Object.fromEntries(fd.entries());
  if (!payload.vehicle_id) delete payload.vehicle_id;
  if (!payload.stop_order_id) delete payload.stop_order_id;
  const res = await fetch(`${API}/delay-reports`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  document.getElementById("report-result").textContent = res.ok
    ? `Đã ghi nhận: ${data.reason} (${data.extra_minutes ?? "?"} phút, nguồn: ${data.source})`
    : (data.detail || "Lỗi gửi báo cáo");
  if (res.ok) {
    e.target.reset();
    loadReports();
  }
});

document.getElementById("ask-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const res = await fetch(`${API}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: fd.get("question") }),
  });
  const data = await res.json();
  if (!res.ok) {
    document.getElementById("ask-result").textContent = data.detail || "Lỗi";
    return;
  }
  let text = data.answer;
  if (data.proposal_type !== "none") {
    text += `\n\n[Đề xuất #${data.proposal_id}, trạng thái: ${data.status}] `;
  }
  document.getElementById("ask-result").textContent = text;
});

loadToday();
loadReports();
