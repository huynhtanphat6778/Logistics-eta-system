"""Gộp các router. Tiền tố /ext/api."""

from fastapi import APIRouter

from . import auth, monitoring, orders, realtime, routes

router = APIRouter(prefix="/ext/api", tags=["Mở rộng: quản lý giao hàng"])
for module in (auth, orders, routes, monitoring, realtime):
    router.include_router(module.router)
