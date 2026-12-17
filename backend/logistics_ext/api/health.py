"""Health check cho tầng mở rộng /ext — công khai (không cần đăng nhập), đúng quy ước health check
thông thường (để script/orchestrator khác gọi kiểm tra trước khi coi là hệ thống đã sẵn sàng)."""

from fastapi import APIRouter, Depends, Response

from ..core.db import ExtDB
from ..services.shared import health as health_service
from .deps import db_dep

router = APIRouter()


@router.get("/health", summary="Kiểm tra tình trạng hệ thống (DB, hàng đợi thông báo, model rủi ro trễ)")
def health(response: Response, db: ExtDB = Depends(db_dep)):
    result = health_service.check(db)
    if result["status"] != "ok":
        response.status_code = 503
    return result
