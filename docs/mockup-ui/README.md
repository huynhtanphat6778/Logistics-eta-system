# UI Mockup — Hệ thống Logistics ETA

Thư mục này chứa bộ mockup giao diện 13 màn hình (Nhân viên / Shipper / Khách hàng) được thiết kế bằng công cụ Design Canvas của Claude, dùng làm tài liệu tham khảo cho thiết kế UI/UX của đồ án.

**Lưu ý quan trọng:**
- Đây là **mockup tham khảo**, không phải code frontend chạy thật. Các file `.dc.html` dùng cú pháp template (`{{primary}}`, `{{accent}}`, `data-props`) và script `./support.js` riêng của trình soạn thảo Design Canvas trên claude.ai — **sẽ không chạy đúng nếu mở trực tiếp trong trình duyệt hoặc đưa vào `frontend/`**.
- Để xem có tương tác đầy đủ (điều hướng giữa các màn hình, đăng nhập demo), mở bản gốc tại: https://claude.ai/artifact/CzbknUvspo49KFYR5BSc9F
- Không thay thế và không ảnh hưởng gì đến code/dữ liệu gốc của hệ thống (`app/`, `src/`, `eta_model/`, `data/`, `frontend/`).

## Danh sách màn hình
| File | Mô tả |
|---|---|
| `Main.dc.html` | Đăng nhập (dùng chung 3 vai trò) |
| `NhanVien-Dashboard.dc.html` | Tổng quan — Nhân viên (biểu đồ + bảng số liệu) |
| `NhanVien-DonHang.dc.html` | Danh sách đơn hàng |
| `NhanVien-TuyenShipper.dc.html` | Quản lý tuyến & shipper |
| `NhanVien-ThongBao.dc.html` | Thông báo |
| `TheoDoi-ChuyenTrucTiep.dc.html` | Theo dõi trực tiếp một chuyến (Cảnh báo) |
| `AI-DieuPhoi-HomNay.dc.html` | AI điều phối hôm nay |
| `Shipper-TuyenCuaToi.dc.html` | Tuyến của tôi — Shipper (mobile) |
| `Shipper-LichSu.dc.html` | Lịch sử chuyến — Shipper |
| `KhachHang-DatDon.dc.html` | Đặt đơn & theo dõi đơn — Khách hàng |
| `KhachHang-DangKy.dc.html` | Đăng ký tài khoản khách hàng |
| `KhachHang-ChiTietDon.dc.html` | Chi tiết đơn + đánh giá |
| `QuenMatKhau.dc.html` | Quên mật khẩu (dùng chung) |
| `canvas.json` | Sơ đồ bố trí các màn hình trên canvas |

## Tài khoản demo (trên màn hình Đăng nhập)
| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Nhân viên | `staff` | `12345` |
| Shipper | `shipper` | `12345` |
| Khách hàng | `customer` | `12345` |
