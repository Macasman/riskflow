from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any, Dict, List

class RiskEventCreate(BaseModel):
    event_type: str
    account_id: str
    customer_document: str
    amount: float
    destination_document: Optional[str] = None
    device_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class RiskEventResponse(BaseModel):
    id: str
    event_type: str
    account_id: str
    customer_document: str
    amount: float
    destination_document: Optional[str]
    device_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    metadata: Optional[Dict[str, Any]]
    correlation_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class RiskEventIngestResponse(BaseModel):
    event_id: str
    status: str
    risk_score: int
    risk_level: str
    decision: str
    case_created: bool
    triggered_rules: Optional[List[Dict[str, Any]]] = None
    correlation_id: str

    class Config:
        from_attributes = True
