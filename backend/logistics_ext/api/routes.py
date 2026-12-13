"""Tuyến nhiều điểm, GPS và giao thất bại."""

from fastapi import APIRouter, Depends, HTTPException

from ..core.db import ExtDB
from ..schemas.routes import FailIn, GpsIn, RouteIn
from ..services import routes, tracking
from .deps import STAFF, db_dep, guard, require

router = APIRouter()


@router.post("/routes", status_code=201, summary="Nhân viên phân công shipper và tạo tuyến nhiều điểm")
def create_route(body: RouteIn, user=Depends(require(*STAFF)), db: ExtDB = Depends(db_dep)):
    return guard(routes.create_route, db, user["user_id"], shipper_id=body.shipper_id, order_ids=body.order_ids,
                  depot=body.depot.model_dump(), optimize=body.optimize)


@router.get("/routes", summary="Danh sách tuyến (shipper chỉ thấy tuyến của mình)")
def list_routes(user=Depends(require(*STAFF, "shipper")), db: ExtDB = Depends(db_dep)):
    return routes.list_routes(db, user)


@router.get("/routes/{route_id}", summary="Chi tiết tuyến kèm ETA hiện tại")
def get_route(route_id: int, user=Depends(require(*STAFF, "shipper")), db: ExtDB = Depends(db_dep)):
    route = guard(routes.get_route, db, route_id)
    if user["role"] == "shipper" and route["shipper_user_id"] != user["user_id"]:
        raise HTTPException(403, "Tuyến này không thuộc về bạn")
    return route


@router.post("/routes/{route_id}/start", summary="Shipper bắt đầu giao")
def start_route(route_id: int, user=Depends(require("shipper")), db: ExtDB = Depends(db_dep)):
    return guard(routes.start_route, db, user, route_id)


@router.post("/routes/{route_id}/gps", summary="Shipper gửi vị trí GPS: ghi nhận, tính lại ETA, cảnh báo trễ")
def post_gps(route_id: int, body: GpsIn, user=Depends(require("shipper")), db: ExtDB = Depends(db_dep)):
    return guard(tracking.record_gps, db, user, route_id, **body.model_dump())


@router.post("/routes/{route_id}/orders/{order_id}/fail", summary="Shipper báo giao thất bại")
def fail_order(route_id: int, order_id: int, body: FailIn, user=Depends(require("shipper")), db: ExtDB = Depends(db_dep)):
    return guard(routes.fail_stop, db, user, route_id, order_id, body.reason)
