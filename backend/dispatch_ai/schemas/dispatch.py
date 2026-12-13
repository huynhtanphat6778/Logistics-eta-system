from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TodayStopRow(BaseModel):
    order_id: str
    lat: float
    lng: float
    status: str
    deadline: Optional[str] = None
    minutes_to_deadline: Optional[float] = None


class TodayTripRow(BaseModel):
    trip_id: str
    vehicle_id: Optional[str] = None
    status: Optional[str] = None
    delay_risk: Optional[str] = None
    overdue_stops: List[Dict[str, Any]] = Field(default_factory=list)
    due_soon_stops: List[Dict[str, Any]] = Field(default_factory=list)
    silent_minutes: Optional[float] = None


class TodaySummaryResponse(BaseModel):
    generated_at: str
    total_trips: int
    trips_overdue: int
    trips_due_soon: int
    trips_silent: int
    rows: List[TodayTripRow]


class DelayReportCreate(BaseModel):
    trip_id: str = Field(min_length=1, max_length=64)
    stop_order_id: Optional[str] = Field(default=None, max_length=64)
    vehicle_id: Optional[str] = Field(default=None, max_length=64)
    message: str = Field(min_length=1, max_length=2000)


class DelayReportOut(BaseModel):
    report_id: int
    trip_id: str
    stop_order_id: Optional[str] = None
    vehicle_id: Optional[str] = None
    raw_message: str
    reason: str
    extra_minutes: Optional[float] = None
    source: str
    created_at: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class ProposalOut(BaseModel):
    proposal_id: int
    question: str
    proposal_type: str
    answer: str
    payload_json: Optional[str] = None
    status: str
    created_at: str
    resolved_at: Optional[str] = None
