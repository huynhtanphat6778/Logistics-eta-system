from fastapi import APIRouter

from . import ask, mcp, reports, today

router = APIRouter(prefix="/dispatch/api")
router.include_router(today.router)
router.include_router(reports.router)
router.include_router(ask.router)
router.include_router(mcp.router)
