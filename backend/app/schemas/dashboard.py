from pydantic import BaseModel
from typing import Optional, List

class DashboardStats(BaseModel):
    total_events_today: int
    high_risk_events: int
    open_cases: int
    secure_transactions: int
    blocked_accounts: int
    false_positives: int

class DashboardSummary(BaseModel):
    events_received: int
    consultive_decisions: int
    risk_cases: int
    critical_recommendations: int
    high_risk_events: int
    medium_risk_events: int
    low_risk_events: int
    open_cases: int
    fraud_confirmed: int
    false_positive: int

class DashboardChartItem(BaseModel):
    total: int

class EventsByTypeItem(DashboardChartItem):
    type: str

class CasesByStatusItem(DashboardChartItem):
    status: str

class RiskLevelDistributionItem(DashboardChartItem):
    level: str

class EventsByDayItem(DashboardChartItem):
    date: str

class DecisionsByTypeItem(DashboardChartItem):
    decision: str

class DashboardCharts(BaseModel):
    events_by_type: List[EventsByTypeItem]
    cases_by_status: List[CasesByStatusItem]
    risk_level_distribution: List[RiskLevelDistributionItem]
    events_by_day: List[EventsByDayItem]
    decisions_by_type: List[DecisionsByTypeItem]
