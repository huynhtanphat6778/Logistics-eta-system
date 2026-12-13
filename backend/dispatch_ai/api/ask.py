from __future__ import annotations

from fastapi import APIRouter, Depends

from ..core.db import Db, get_db
from ..schemas import AskRequest, ProposalOut
from ..services import assistant

router = APIRouter(tags=["Điều phối: Hỏi hệ thống"])


def _db() -> Db:
    return get_db()


@router.post("/ask", response_model=ProposalOut, summary="Hỏi hệ thống bằng ngôn ngữ tự nhiên")
def ask_system(payload: AskRequest, db: Db = Depends(_db)):
    return assistant.ask(db, payload.question)


@router.post("/ask/{proposal_id}/confirm", response_model=ProposalOut,
             summary="Xác nhận đề xuất (vd. gửi tin nháp cho khách) — không tự động xảy ra nếu chưa gọi API này")
def confirm_ask_proposal(proposal_id: int, db: Db = Depends(_db)):
    return assistant.confirm_proposal(db, proposal_id)


@router.post("/ask/{proposal_id}/reject", response_model=ProposalOut, summary="Từ chối đề xuất")
def reject_ask_proposal(proposal_id: int, db: Db = Depends(_db)):
    return assistant.reject_proposal(db, proposal_id)
