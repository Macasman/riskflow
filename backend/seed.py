"""Seed initial data"""
import sys
import os
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import Base
from app.models.user import User, UserRole
from app.models.risk_rule import RiskRule, RuleAction, RuleOperator
from app.services.auth_service import AuthService
from app.core.config import settings, DATABASE_URL

def seed_database():
    """Seed initial data"""
    
    # Create engine and session
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        # Check if data already exists
        if session.query(User).count() > 0:
            print("Database already seeded")
            return
        
        # Create admin user
        print("Creating admin user...")
        admin = AuthService.create_user(
            session,
            email="admin@riskflow.com",
            password="AdminPass123!",
            full_name="Administrator",
            role=UserRole.ADMIN,
        )
        print(f"Admin user created: {admin.email}")
        
        # Create seed rules
        print("Creating seed rules...")
        
        rules_data = [
            {
                "name": "Conta nova com Pix alto",
                "description": "Detecta transações PIX de alto valor em contas recém criadas",
                "event_type": "PIX_OUT",
                "condition_field": "amount",
                "operator": RuleOperator.GREATER_THAN,
                "condition_value": "3000",
                "risk_points": 300,
                "action": RuleAction.HOLD_TRANSACTION,
            },
            {
                "name": "Dispositivo novo",
                "description": "Detecta transações de dispositivo novo ou desconhecido",
                "event_type": "PIX_OUT",
                "condition_field": "new_device",
                "operator": RuleOperator.EQUALS,
                "condition_value": "true",
                "risk_points": 200,
                "action": RuleAction.STEP_UP,
            },
            {
                "name": "Primeiro envio para beneficiário",
                "description": "Detecta primeiro envio de recursos para novo beneficiário",
                "event_type": "PIX_OUT",
                "condition_field": "first_transaction_to_recipient",
                "operator": RuleOperator.EQUALS,
                "condition_value": "true",
                "risk_points": 150,
                "action": RuleAction.MONITOR,
            },
            {
                "name": "Conta muito nova",
                "description": "Detecta transações em contas com menos de 7 dias",
                "event_type": "PIX_OUT",
                "condition_field": "account_age_days",
                "operator": RuleOperator.LESS_THAN,
                "condition_value": "7",
                "risk_points": 250,
                "action": RuleAction.MANUAL_REVIEW,
            },
            {
                "name": "Valor crítico",
                "description": "Detecta transações com valor muito alto",
                "event_type": "PIX_OUT",
                "condition_field": "amount",
                "operator": RuleOperator.GREATER_THAN,
                "condition_value": "10000",
                "risk_points": 500,
                "action": RuleAction.BLOCK_ACCOUNT,
            },
        ]
        
        now = datetime.utcnow()
        for rule_data in rules_data:
            rule = RiskRule(
                id=str(uuid.uuid4()),
                name=rule_data["name"],
                description=rule_data["description"],
                event_type=rule_data["event_type"],
                condition_field=rule_data["condition_field"],
                operator=rule_data["operator"],
                condition_value=rule_data["condition_value"],
                risk_points=rule_data["risk_points"],
                action=rule_data["action"],
                is_active=True,
                created_at=now,
                updated_at=now,
            )
            session.add(rule)
            print(f"Rule created: {rule.name}")
        
        session.commit()
        print("Database seeded successfully!")
        
    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {str(e)}")
        raise
    
    finally:
        session.close()

if __name__ == "__main__":
    seed_database()
