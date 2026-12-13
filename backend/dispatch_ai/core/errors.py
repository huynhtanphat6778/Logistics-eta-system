"""Lỗi nghiệp vụ của dispatch_ai: mang mã HTTP và thông báo, api/ đổi thành phản hồi JSON."""


class DispatchError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail
