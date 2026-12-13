from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Header, Query, Response, status

from ..core.db import Db, get_db
from ..schemas import DelayReportCreate, DelayReportOut
from ..services import access, extraction, reports as reports_service

router = APIRouter(tags=["Điều phối: Báo cáo trễ"])


def _db() -> Db:
    return get_db()


@router.post("/delay-reports", response_model=DelayReportOut, status_code=status.HTTP_201_CREATED,
             summary="Shipper báo lý do trễ bằng tin nhắn tự do; hệ thống tự trích xuất lý do + số phút")
def create_delay_report(payload: DelayReportCreate, db: Db = Depends(_db)):
    extracted = extraction.extract_delay_info(payload.message)
    return reports_service.create_report(
        db,
        trip_id=payload.trip_id,
        stop_order_id=payload.stop_order_id,
        vehicle_id=payload.vehicle_id,
        raw_message=payload.message,
        reason=extracted["reason"],
        extra_minutes=extracted["extra_minutes"],
        source=extracted["source"],
    )


@router.get("/delay-reports", response_model=List[DelayReportOut], summary="Danh sách báo cáo trễ")
def list_delay_reports(
    trip_id: Optional[str] = Query(default=None),
    x_role: Optional[str] = Header(default=None, alias="X-Role"),
    x_vehicle_id: Optional[str] = Header(default=None, alias="X-Vehicle-Id"),
    db: Db = Depends(_db),
):
    role = access.resolve_role(x_role, x_vehicle_id)
    rows = reports_service.list_reports(db, trip_id=trip_id)
    return access.filter_reports_for_role(rows, role, x_vehicle_id)


@router.delete("/delay-reports/{report_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Xoá mềm báo cáo trễ (chuyển vào thùng rác)")
def delete_delay_report(report_id: int, db: Db = Depends(_db)):
    reports_service.soft_delete_report(db, report_id)


@router.get("/trash", summary="Danh sách báo cáo trễ đã xoá (thùng rác)")
def get_trash(db: Db = Depends(_db)):
    return reports_service.list_trash(db)


@router.post("/trash/{trash_id}/restore", response_model=DelayReportOut, summary="Khôi phục từ thùng rác")
def restore_trash(trash_id: int, db: Db = Depends(_db)):
    return reports_service.restore_from_trash(db, trash_id)


@router.get("/delay-reports/export", summary="Xuất Excel (hoặc CSV nếu thiếu openpyxl) toàn bộ báo cáo trễ")
def export_reports(db: Db = Depends(_db)):
    content = reports_service.export_reports_xlsx_bytes(db)
    is_xlsx = content[:2] == b"PK"
    media_type = (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" if is_xlsx else "text/csv"
    )
    filename = "bao-cao-tre.xlsx" if is_xlsx else "bao-cao-tre.csv"
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
