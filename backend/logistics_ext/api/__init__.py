"""Gộp các router. Tiền tố /ext/api."""

from fastapi import APIRouter

from . import auth, exceptions, monitoring, orders, realtime, reopt, routes, vehicles, zones

router = APIRouter(prefix="/ext/api", tags=["Mở rộng: quản lý giao hàng"])
for module in (auth, orders, routes, monitoring, realtime, reopt, vehicles, zones, exceptions):
    router.include_router(module.router)
