"use strict";
if (requireSession(["customer"])) { render(); }

async function render() {
  await loadNotifs();
  await renderCustomer();
  buildSidebarNav();
}

async function renderCustomer() {
  const orders = await api("/orders");
  $("panels").innerHTML = `<div class="panel"><h2>Tạo đơn hàng</h2><div class="grid">
      <div class="field"><label for="o-item">Tên hàng</label><input id="o-item" value="Hàng hóa"></div>
      <div class="field"><label for="o-qty">Số lượng</label><input id="o-qty" type="number" min="1" value="1"></div>
      <div class="field"><label for="o-addr">Địa chỉ giao</label><input id="o-addr" value="${esc(me.customer?.address || "")}"></div>
      <div class="field"><label for="o-lat">Vĩ độ</label><input id="o-lat" value="${me.customer?.lat ?? ""}" inputmode="decimal"></div>
      <div class="field"><label for="o-lng">Kinh độ</label><input id="o-lng" value="${me.customer?.lng ?? ""}" inputmode="decimal"></div>
      <div class="field"><label for="o-dl">Hạn giao (tùy chọn, giờ Việt Nam)</label><input id="o-dl" type="datetime-local"></div></div>
      <div class="actions"><button id="b-find" class="ghost">Tìm tọa độ theo địa chỉ</button><button id="b-order">Gửi đơn</button></div></div>
    <div class="panel"><h2>Đơn của tôi</h2>${orders.map((o) => orderCard(o)).join("") || '<div class="empty">Chưa có đơn nào.</div>'}</div>`;
  $("b-find").onclick = run(async () => {
    const r = await fetch(`/api/v1/geocode/search?q=${encodeURIComponent($("o-addr").value)}`); const d = await r.json();
    const first = (Array.isArray(d) ? d : d.results || [])[0]; if (!first) throw new Error("Không tìm thấy địa điểm (hoặc không có mạng)");
    $("o-lat").value = first.lat; $("o-lng").value = first.lng ?? first.lon; toast("Đã điền tọa độ");
  });
  $("b-order").onclick = run(async () => {
    const dl = $("o-dl").value ? new Date($("o-dl").value).toISOString() : null;
    await api("/orders", { method: "POST", body: { items: [{ item_name: $("o-item").value, quantity: +$("o-qty").value || 1 }], delivery_address: $("o-addr").value, lat: $("o-lat").value === "" ? null : +$("o-lat").value, lng: $("o-lng").value === "" ? null : +$("o-lng").value, deadline: dl } });
    toast("Đã tạo đơn"); render();
  });
  wireCancel();
}
