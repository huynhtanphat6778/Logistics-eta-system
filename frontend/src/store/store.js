// Global State Store (Redux Toolkit) — xem sơ đồ kiến trúc state:
//   Local State    -> useState trong từng component (form input, popover mở/đóng...)
//   Global State   -> store này (đăng nhập, điều hướng, thông báo — dùng chung nhiều nơi)
//   Server Cache   -> React Query (xem src/lib/queryClient.js) — dữ liệu từ API, có cache
import { configureStore } from "@reduxjs/toolkit";
import authReducer from "./authSlice";
import uiReducer from "./uiSlice";
import notificationsReducer from "./notificationsSlice";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    ui: uiReducer,
    notifications: notificationsReducer,
  },
});
