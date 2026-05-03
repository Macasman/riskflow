from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging

from ..core.database import get_db
from ..core.security import get_current_user
from ..models.user import User
from ..schemas.dashboard import DashboardStats, DashboardSummary, DashboardCharts
from ..services.dashboard_service import DashboardService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard statistics"""
    stats = DashboardService.get_dashboard_stats(db)
    return stats

@router.get("/events-by-type")
async def get_events_by_type(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get events grouped by type"""
    data = DashboardService.get_events_by_type(db, days)
    return data

@router.get("/cases-by-status")
async def get_cases_by_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get cases grouped by status"""
    data = DashboardService.get_cases_by_status(db)
    return data

@router.get("/risk-by-period")
async def get_risk_by_period(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get risk distribution over time"""
    data = DashboardService.get_risk_by_period(db, days)
    return data

@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard summary values."""
    return DashboardService.get_dashboard_summary(db)

@router.get("/charts", response_model=DashboardCharts)
async def get_dashboard_charts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard chart data."""
    return DashboardService.get_dashboard_charts(db)
