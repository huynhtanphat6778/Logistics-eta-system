from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Header

from ..core.errors import DispatchError
from ..schemas import TodaySummaryResponse
from ..services import access, today as today_service

router = APIRouter(tags=["Điều phối: Hôm nay"])


@router.get("/today", response_model=TodaySummaryResponse, summary="Chuyến quá hạn / sắp đến hạn / im lặng")
def get_today(
    x_role: Optional[str] = Header(default=None, alias="X-Role"),
    x_vehicle_id: Optional[str] = Header(default=None, alias="X-Vehicle-Id"),
):
    role = access.resolve_role(x_role, x_vehicle_id)
    summary = today_service.build_today_summary()
    rows = access.filter_trips_for_role(summary["rows"], role, x_vehicle_id)
    summary["rows"] = rows
    summary["trips_overdue"] = sum(1 for r in rows if r["overdue_stops"])
    summary["trips_due_soon"] = sum(1 for r in rows if r["due_soon_stops"])
    summary["trips_silent"] = sum(1 for r in rows if r["silent_minutes"] is not None)
    return summary
