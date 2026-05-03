from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any, List

class RiskCaseUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    analyst_decision: Optional[str] = None
    analyst_notes: Optional[str] = None

class RiskCaseResponse(BaseModel):
    id: str
    event_id: str
    account_id: str
    customer_document: str
    risk_score: int
    risk_level: str
    decision: str
    status: str
    assigned_to: Optional[str]
    analyst_decision: Optional[str]
    analyst_notes: Optional[str]
    created_at: datetime
    updated_at: datetime
    closed_at: Optional[datetime]

    class Config:
        from_attributes = True

class RiskCaseDetailResponse(RiskCaseResponse):
    event: Optional[Any] = None
    triggered_rules: Optional[List[Any]] = None
