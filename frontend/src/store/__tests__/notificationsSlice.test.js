import { describe, expect, it } from "vitest";
import notificationsReducer, { markAllRead, markRead } from "../notificationsSlice";

describe("notificationsSlice", () => {
  it("initial state có sẵn danh sách thông báo mẫu, đều ở trạng thái chưa đọc", () => {
    const state = notificationsReducer(undefined, { type: "@@INIT" });
    expect(state.items.length).toBeGreaterThan(0);
    expect(state.items.every((n) => n.unread)).toBe(true);
  });

  it("markRead chỉ đánh dấu đã đọc đúng 1 thông báo theo id", () => {
    const initial = notificationsReducer(undefined, { type: "@@INIT" });
    const targetId = initial.items[0].id;
    const state = notificationsReducer(initial, markRead(targetId));
    const target = state.items.find((n) => n.id === targetId);
    expect(target.unread).toBe(false);
    // các thông báo khác không bị ảnh hưởng
    const others = state.items.filter((n) => n.id !== targetId);
    expect(others.some((n) => n.unread)).toBe(true);
  });

  it("markRead với id không tồn tại thì không làm gì (không throw)", () => {
    const initial = notificationsReducer(undefined, { type: "@@INIT" });
    expect(() => notificationsReducer(initial, markRead(999999))).not.toThrow();
  });

  it("markAllRead đánh dấu toàn bộ thông báo đã đọc", () => {
    const initial = notificationsReducer(undefined, { type: "@@INIT" });
    const state = notificationsReducer(initial, markAllRead());
    expect(state.items.every((n) => !n.unread)).toBe(true);
  });
});
