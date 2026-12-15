// Global State: danh sách thông báo hiển thị ở header, dùng chung toàn app.
import { createSlice } from "@reduxjs/toolkit";

const INITIAL_NOTIFICATIONS = [
  {
    id: 1,
    title: "Mô hình RF mới sẵn sàng",
    desc: "Hệ số kẹt xe × OSRM đang hoạt động",
    time: "Vừa xong",
    targetPage: "evaluation",
    unread: true,
  },
  {
    id: 2,
    title: "Cảnh báo cao điểm chiều",
    desc: "Xem mật độ tuyến R2 tại Bình Thạnh",
    time: "15 phút trước",
    targetPage: "traffic",
    targetFilter: { route: "R2", slot: "cao_diem_chieu" },
    unread: true,
  },
];

const notificationsSlice = createSlice({
  name: "notifications",
  initialState: {
    items: INITIAL_NOTIFICATIONS,
  },
  reducers: {
    markRead(state, action) {
      const n = state.items.find((item) => item.id === action.payload);
      if (n) n.unread = false;
    },
    markAllRead(state) {
      state.items.forEach((n) => {
        n.unread = false;
      });
    },
  },
});

export const { markRead, markAllRead } = notificationsSlice.actions;
export default notificationsSlice.reducer;
