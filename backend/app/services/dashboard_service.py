import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from ..models.risk_event import RiskEvent
from ..models.risk_case import RiskCase, CaseStatus
from ..models.risk_decision import RiskDecision, RiskLevel

logger = logging.getLogger(__name__)

class DashboardService:
    @staticmethod
    def get_dashboard_summary(db: Session) -> dict:
        """Get high-level dashboard values for the demo dashboard."""
        events_received = db.query(func.count(RiskEvent.id)).scalar() or 0
        consultive_decisions = db.query(func.count(RiskDecision.id)).scalar() or 0
        risk_cases = db.query(func.count(RiskCase.id)).scalar() or 0
        critical_recommendations = db.query(func.count(RiskDecision.id)).filter(
            RiskDecision.decision.in_(["BLOCK_ACCOUNT", "HOLD_TRANSACTION", "DENY"])
        ).scalar() or 0
        high_risk_events = db.query(func.count(RiskDecision.id)).filter(
            RiskDecision.risk_level == RiskLevel.HIGH
        ).scalar() or 0
        medium_risk_events = db.query(func.count(RiskDecision.id)).filter(
            RiskDecision.risk_level == RiskLevel.MEDIUM
        ).scalar() or 0
        low_risk_events = db.query(func.count(RiskDecision.id)).filter(
            RiskDecision.risk_level == RiskLevel.LOW
        ).scalar() or 0
        open_cases = db.query(func.count(RiskCase.id)).filter(
            RiskCase.status == CaseStatus.OPEN
        ).scalar() or 0
        fraud_confirmed = db.query(func.count(RiskCase.id)).filter(
            CaseStatus.FRAUD_CONFIRMED == RiskCase.status
        ).scalar() or 0
        false_positive = db.query(func.count(RiskCase.id)).filter(
            CaseStatus.FALSE_POSITIVE == RiskCase.status
        ).scalar() or 0

        return {
            "events_received": events_received,
            "consultive_decisions": consultive_decisions,
            "risk_cases": risk_cases,
            "critical_recommendations": critical_recommendations,
            "high_risk_events": high_risk_events,
            "medium_risk_events": medium_risk_events,
            "low_risk_events": low_risk_events,
            "open_cases": open_cases,
            "fraud_confirmed": fraud_confirmed,
            "false_positive": false_positive,
        }

    @staticmethod
    def get_dashboard_stats(db: Session) -> dict:
        """Get dashboard statistics"""
        today = datetime.utcnow().date()
        start_of_day = datetime.combine(today, datetime.min.time())
        end_of_day = datetime.combine(today, datetime.max.time())
        
        # Total events today
        total_events_today = db.query(func.count(RiskEvent.id)).filter(
            and_(
                RiskEvent.created_at >= start_of_day,
                RiskEvent.created_at <= end_of_day
            )
        ).scalar() or 0
        
        # High risk events (HIGH or CRITICAL)
        high_risk_events = db.query(func.count(RiskDecision.id)).filter(
            and_(
                RiskDecision.created_at >= start_of_day,
                RiskDecision.created_at <= end_of_day,
                RiskDecision.risk_level.in_([RiskLevel.HIGH, RiskLevel.CRITICAL])
            )
        ).scalar() or 0
        
        # Open cases
        open_cases = db.query(func.count(RiskCase.id)).filter(
            RiskCase.status == CaseStatus.OPEN
        ).scalar() or 0
        
        # Secure transactions (APPROVE decisions)
        secure_transactions = db.query(func.count(RiskDecision.id)).filter(
            and_(
                RiskDecision.created_at >= start_of_day,
                RiskDecision.created_at <= end_of_day,
                RiskDecision.risk_level == RiskLevel.LOW
            )
        ).scalar() or 0
        
        # Blocked accounts (BLOCK_ACCOUNT decisions)
        blocked_accounts = db.query(func.count(RiskDecision.id)).filter(
            and_(
                RiskDecision.created_at >= start_of_day,
                RiskDecision.created_at <= end_of_day,
                RiskDecision.decision == "BLOCK_ACCOUNT"
            )
        ).scalar() or 0
        
        # False positives (closed as FALSE_POSITIVE)
        false_positives = db.query(func.count(RiskCase.id)).filter(
            and_(
                RiskCase.status == CaseStatus.FALSE_POSITIVE,
                RiskCase.created_at >= start_of_day
            )
        ).scalar() or 0
        
        return {
            "total_events_today": total_events_today,
            "high_risk_events": high_risk_events,
            "open_cases": open_cases,
            "secure_transactions": secure_transactions,
            "blocked_accounts": blocked_accounts,
            "false_positives": false_positives,
        }
    
    @staticmethod
    def get_events_by_type(db: Session, days: int = 7) -> dict:
        """Get event count by type for last N days"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        results = db.query(
            RiskEvent.event_type,
            func.count(RiskEvent.id).label("count")
        ).filter(
            RiskEvent.created_at >= start_date
        ).group_by(RiskEvent.event_type).all()
        
        return {event_type: count for event_type, count in results}
    
    @staticmethod
    def get_cases_by_status(db: Session) -> dict:
        """Get case count by status"""
        results = db.query(
            RiskCase.status,
            func.count(RiskCase.id).label("count")
        ).group_by(RiskCase.status).all()
        
        return {str(status): count for status, count in results}
    
    @staticmethod
    def get_risk_by_period(db: Session, days: int = 7) -> list:
        """Get risk distribution over last N days"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        results = db.query(
            func.date(RiskDecision.created_at).label("date"),
            RiskDecision.risk_level,
            func.count(RiskDecision.id).label("count")
        ).filter(
            RiskDecision.created_at >= start_date
        ).group_by(
            func.date(RiskDecision.created_at),
            RiskDecision.risk_level
        ).order_by(func.date(RiskDecision.created_at)).all()
        
        return [
            {
                "date": str(date),
                "risk_level": str(risk_level),
                "count": count
            }
            for date, risk_level, count in results
        ]

    @staticmethod
    def get_dashboard_charts(db: Session) -> dict:
        """Get chart-ready dashboard data."""
        events_by_type = [
            {"type": event_type, "total": total}
            for event_type, total in db.query(
                RiskEvent.event_type,
                func.count(RiskEvent.id).label("total")
            ).group_by(RiskEvent.event_type).all()
        ]

        cases_by_status = [
            {"status": status.value if hasattr(status, 'value') else str(status), "total": total}
            for status, total in db.query(
                RiskCase.status,
                func.count(RiskCase.id).label("total")
            ).group_by(RiskCase.status).all()
        ]

        risk_level_distribution = [
            {"level": risk_level.value if hasattr(risk_level, 'value') else str(risk_level), "total": total}
            for risk_level, total in db.query(
                RiskDecision.risk_level,
                func.count(RiskDecision.id).label("total")
            ).group_by(RiskDecision.risk_level).all()
        ]

        events_by_day = [
            {"date": str(date), "total": total}
            for date, total in db.query(
                func.date(RiskEvent.created_at).label("date"),
                func.count(RiskEvent.id).label("total")
            ).group_by(func.date(RiskEvent.created_at)).order_by(func.date(RiskEvent.created_at)).all()
        ]

        decisions_by_type = [
            {"decision": decision.value if hasattr(decision, 'value') else str(decision), "total": total}
            for decision, total in db.query(
                RiskDecision.decision,
                func.count(RiskDecision.id).label("total")
            ).group_by(RiskDecision.decision).all()
        ]

        return {
            "events_by_type": events_by_type,
            "cases_by_status": cases_by_status,
            "risk_level_distribution": risk_level_distribution,
            "events_by_day": events_by_day,
            "decisions_by_type": decisions_by_type,
        }
