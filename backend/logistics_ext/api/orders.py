"""Đơn hàng."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..core.db import ExtDB
from ..schemas.orders import OrderIn, OrderUpdateIn, ReasonIn
from ..services import orders
from .deps import STAFF, current_user, db_dep, guard, require

router = APIRouter()


@router.post("/orders", status_code=201, summary="Khách hàng tạo đơn")
def create_order(body: OrderIn, user=Depends(require("customer")), db: ExtDB = Depends(db_dep)):
    data = body.model_dump()
    return guard(orders.create_order, db, user["user_id"], **data)


@router.get("/orders", summary="Danh sách đơn theo vai trò")
def list_orders(status: Optional[str] = Query(None, pattern="^(NEW|CONFIRMED|ASSIGNED|IN_DELIVERY|DELIVERED|FAILED|CANCELLED)$"),
                user=Depends(current_user), db: ExtDB = Depends(db_dep)):
    return orders.list_orders(db, user, status)


@router.get("/orders/{order_id}", summary="Chi tiết đơn và lịch sử trạng thái")
def get_order(order_id: int, user=Depends(current_user), db: ExtDB = Depends(db_dep)):
    order = guard(orders.get_order, db, order_id)
    if not orders.can_view_order(user, order, db):
        raise HTTPException(403, "Không có quyền xem đơn này")
    return order


@router.put("/orders/{order_id}", summary="Sửa đơn (khách: khi Mới tạo; nhân viên: trước khi phân công)")
def update_order(order_id: int, body: OrderUpdateIn, user=Depends(current_user), db: ExtDB = Depends(db_dep)):
    return guard(orders.update_order, db, user, order_id, **body.model_dump())


@router.post("/orders/{order_id}/confirm", summary="Nhân viên xác nhận đơn")
def confirm_order(order_id: int, user=Depends(require(*STAFF)), db: ExtDB = Depends(db_dep)):
    return guard(orders.confirm_order, db, user["user_id"], order_id)


@router.post("/orders/{order_id}/cancel", summary="Hủy đơn")
def cancel_order(order_id: int, body: ReasonIn = ReasonIn(), user=Depends(current_user), db: ExtDB = Depends(db_dep)):
    return guard(orders.cancel_order, db, user, order_id, body.reason)
