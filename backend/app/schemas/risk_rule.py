from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class RiskRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    event_type: str
    condition_field: Optional[str] = None
    operator: Optional[str] = None
    condition_value: Optional[str] = None
    risk_points: int
    action: str

class RiskRuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[str] = None
    condition_field: Optional[str] = None
    operator: Optional[str] = None
    condition_value: Optional[str] = None
    risk_points: Optional[int] = None
    action: Optional[str] = None
    is_active: Optional[bool] = None

class RiskRuleResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    event_type: str
    condition_field: Optional[str]
    operator: Optional[str]
    condition_value: Optional[str]
    risk_points: int
    action: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
