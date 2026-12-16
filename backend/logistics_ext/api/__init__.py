"""Gộp các router. Tiền tố /ext/api."""

from fastapi import APIRouter

from . import auth, monitoring, orders, realtime, reopt, routes, vehicles

router = APIRouter(prefix="/ext/api", tags=["Mở rộng: quản lý giao hàng"])
for module in (auth, orders, routes, monitoring, realtime, reopt, vehicles):
    router.include_router(module.router)
