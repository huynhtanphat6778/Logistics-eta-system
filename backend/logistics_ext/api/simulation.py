"""What-if simulation: xem trước tác động của một kịch bản lên tuyến mà không đổi gì (xem
services/simulation.py). Shipper mô phỏng trên tuyến của mình; nhân viên/quản trị mô phỏng bất
kỳ tuyến nào."""

from fastapi import APIRouter, Depends

from ..core.db import ExtDB
from ..schemas.simulation import SimulateIn
from ..services import simulation as simulation_service
from .deps import STAFF, db_dep, guard, require

router = APIRouter()


@router.post("/routes/{route_id}/simulate", summary="Mô phỏng what-if cho một tuyến (không ghi gì vào dữ liệu thật)")
def simulate(route_id: int, body: SimulateIn, user=Depends(require(*STAFF, "shipper")), db: ExtDB = Depends(db_dep)):
    return guard(simulation_service.simulate, db, user, route_id, scenario=body.scenario,
                vehicle_delay_min=body.vehicle_delay_min, remove_order_id=body.remove_order_id,
                add_order=body.add_order.model_dump() if body.add_order else None)
