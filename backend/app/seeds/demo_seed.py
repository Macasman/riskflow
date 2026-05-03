import random
import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from typing import List

from ..models.user import User, UserRole
from ..models.risk_rule import RiskRule, RuleAction
from ..models.risk_event import RiskEvent
from ..models.risk_decision import RiskDecision
from ..models.risk_case import RiskCase, CaseStatus
from ..models.audit_log import AuditLog
from ..services.auth_service import AuthService
from ..services.rule_engine_service import RuleEngineService
from ..services.decision_engine_service import DecisionEngineService
from ..services.case_service import CaseService
from ..services.audit_service import AuditService
from ..core.logging import set_correlation_id, reset_correlation_id

DEMO_USER_DEFINITIONS = [
    {"email": "admin@riskflow.com", "full_name": "Demo Admin", "role": UserRole.ADMIN},
    {"email": "manager.risk@riskflow.com", "full_name": "Demo Risk Manager", "role": UserRole.RISK_MANAGER},
    {"email": "analyst1@riskflow.com", "full_name": "Demo Analyst 1", "role": UserRole.RISK_ANALYST},
    {"email": "analyst2@riskflow.com", "full_name": "Demo Analyst 2", "role": UserRole.RISK_ANALYST},
    {"email": "viewer@riskflow.com", "full_name": "Demo Viewer", "role": UserRole.VIEWER},
]

DEMO_RULE_DEFINITIONS = [
    {
        "name": "DEMO - Conta nova com Pix alto",
        "description": "Conta nova enviando um PIX de alto valor",
        "event_type": "PIX_OUT",
        "condition_field": "amount",
        "operator": "GREATER_THAN",
        "condition_value": "3000",
        "risk_points": 300,
        "action": "HOLD_TRANSACTION",
        "is_active": True,
    },
    {
        "name": "DEMO - Valor crítico",
        "description": "Transação PIX acima de 10.000",
        "event_type": "PIX_OUT",
        "condition_field": "amount",
        "operator": "GREATER_THAN",
        "condition_value": "10000",
        "risk_points": 500,
        "action": "BLOCK_ACCOUNT",
        "is_active": True,
    },
    {
        "name": "DEMO - Device novo",
        "description": "PIX enviado de device novo",
        "event_type": "PIX_OUT",
        "condition_field": "event_metadata.new_device",
        "operator": "EQUALS",
        "condition_value": "true",
        "risk_points": 200,
        "action": "STEP_UP",
        "is_active": True,
    },
    {
        "name": "DEMO - Conta muito nova",
        "description": "Conta com menos de 7 dias",
        "event_type": "PIX_OUT",
        "condition_field": "event_metadata.account_age_days",
        "operator": "LESS_THAN",
        "condition_value": "7",
        "risk_points": 250,
        "action": "MANUAL_REVIEW",
        "is_active": True,
    },
    {
        "name": "DEMO - Primeiro envio para beneficiário",
        "description": "Primeiro PIX para este beneficiário",
        "event_type": "PIX_OUT",
        "condition_field": "event_metadata.first_transaction_to_recipient",
        "operator": "EQUALS",
        "condition_value": "true",
        "risk_points": 150,
        "action": "MONITOR",
        "is_active": True,
    },
    {
        "name": "DEMO - Muitas tentativas de login",
        "description": "Tentativas de login excessivas em 24h",
        "event_type": "LOGIN_ATTEMPT",
        "condition_field": "event_metadata.failed_attempts_24h",
        "operator": "GREATER_THAN",
        "condition_value": "5",
        "risk_points": 300,
        "action": "STEP_UP",
        "is_active": True,
    },
    {
        "name": "DEMO - Login de país incomum",
        "description": "Login de país incomum detectado",
        "event_type": "LOGIN_ATTEMPT",
        "condition_field": "event_metadata.unusual_country",
        "operator": "EQUALS",
        "condition_value": "true",
        "risk_points": 250,
        "action": "MANUAL_REVIEW",
        "is_active": True,
    },
    {
        "name": "DEMO - Alteração de e-mail em device novo",
        "description": "Perfil alterado a partir de device novo",
        "event_type": "PROFILE_CHANGE",
        "condition_field": "event_metadata.new_device",
        "operator": "EQUALS",
        "condition_value": "true",
        "risk_points": 250,
        "action": "MANUAL_REVIEW",
        "is_active": True,
    },
    {
        "name": "DEMO - Criação de usuário admin",
        "description": "Criação de conta admin detectada",
        "event_type": "ADMIN_USER_CREATED",
        "condition_field": "event_metadata.created_role",
        "operator": "EQUALS",
        "condition_value": "ADMIN",
        "risk_points": 400,
        "action": "MANUAL_REVIEW",
        "is_active": True,
    },
    {
        "name": "DEMO - Uso anormal de API",
        "description": "Volume elevado de requisições API em 5 minutos",
        "event_type": "API_USAGE",
        "condition_field": "event_metadata.requests_5min",
        "operator": "GREATER_THAN",
        "condition_value": "500",
        "risk_points": 350,
        "action": "MONITOR",
        "is_active": True,
    },
]

EVENT_TYPES = [
    "PIX_OUT",
    "LOGIN_ATTEMPT",
    "PROFILE_CHANGE",
    "ADMIN_USER_CREATED",
    "API_USAGE",
    "PASSWORD_RESET",
    "PLAN_CHANGE",
    "WITHDRAW_REQUEST",
]

EVENT_WEIGHTS = [45, 35, 20, 10, 15, 10, 8, 7]

EVENT_DESCRIPTIONS = [
    "Cliente apresentou comportamento transacional fora do padrão.",
    "Evento gerado por acesso em novo dispositivo.",
    "Recomendado acompanhamento por 24h.",
    "Falso positivo identificado após validação manual.",
    "Fraude confirmada por reincidência de device compartilhado.",
]

DEMO_ADMIN_EMAILS = {user["email"] for user in DEMO_USER_DEFINITIONS}


def clear_demo_data(db: Session) -> dict:
    """Remove only demo-generated entities."""
    deleted = {"users": 0, "rules": 0, "events": 0, "decisions": 0, "cases": 0, "audit_logs": 0}

    demo_rule_query = db.query(RiskRule).filter(RiskRule.name.like("DEMO - %"))
    deleted["rules"] = demo_rule_query.delete(synchronize_session=False)

    demo_user_query = db.query(User).filter(User.email.in_(list(DEMO_ADMIN_EMAILS)))
    deleted["users"] = demo_user_query.delete(synchronize_session=False)

    demo_event_ids = [row[0] for row in db.query(RiskEvent.id).filter(RiskEvent.correlation_id.like("DEMO-%")).all()]

    if demo_event_ids:
        deleted["decisions"] = db.query(RiskDecision).filter(RiskDecision.event_id.in_(demo_event_ids)).delete(synchronize_session=False)
        deleted["cases"] = db.query(RiskCase).filter(RiskCase.event_id.in_(demo_event_ids)).delete(synchronize_session=False)
        deleted["events"] = db.query(RiskEvent).filter(RiskEvent.id.in_(demo_event_ids)).delete(synchronize_session=False)

    deleted["audit_logs"] = db.query(AuditLog).filter(
        (AuditLog.correlation_id.like("DEMO-%")) | (AuditLog.action.like("DEMO_%"))
    ).delete(synchronize_session=False)

    db.commit()
    return deleted


def create_demo_users(db: Session) -> List[str]:
    created_ids = []
    for user_data in DEMO_USER_DEFINITIONS:
        existing = AuthService.get_user_by_email(db, user_data["email"])
        if existing:
            created_ids.append(existing.id)
            continue

        user = AuthService.create_user(
            db,
            email=user_data["email"],
            password="AdminPass123!",
            full_name=user_data["full_name"],
            role=user_data["role"],
        )
        created_ids.append(user.id)
    return created_ids


def create_demo_rules(db: Session) -> List[str]:
    created_ids = []
    for rule_data in DEMO_RULE_DEFINITIONS:
        existing = db.query(RiskRule).filter(RiskRule.name == rule_data["name"]).first()
        if existing:
            created_ids.append(existing.id)
            continue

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
            is_active=rule_data["is_active"],
        )
        db.add(rule)
        db.commit()
        db.refresh(rule)
        created_ids.append(rule.id)

        set_correlation_id(f"DEMO-{str(uuid.uuid4())}")
        AuditService.log_action(
            db,
            action="DEMO_RULE_CREATED",
            entity_type="RULE",
            entity_id=rule.id,
            user_id=None,
            new_value={"name": rule.name, "event_type": rule.event_type},
        )
        reset_correlation_id()

    return created_ids


def build_event_payload(index: int) -> dict:
    timestamp = datetime.utcnow() - timedelta(days=random.randint(0, 29), hours=random.randint(0, 23))
    event_type = random.choices(EVENT_TYPES, weights=EVENT_WEIGHTS, k=1)[0]
    account_id = f"ACC{1000 + random.randint(1, 40)}"
    customer_document = f"{random.randint(10000000000, 99999999999)}"
    device_id = f"device-{random.randint(1, 60)}"
    ip_address = f"192.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    user_agent = random.choice([
        "Mozilla/5.0",
        "Chrome/117.0",
        "Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    ])

    metadata = {}
    amount = round(random.uniform(20, 12000), 2)

    if event_type == "PIX_OUT":
        metadata["new_device"] = random.choice([True, False, False])
        metadata["account_age_days"] = random.randint(1, 90)
        metadata["first_transaction_to_recipient"] = random.choice([True, False, False, False])
        destination_document = f"{random.randint(10000000000, 99999999999)}"
        if random.random() < 0.2:
            amount = round(random.uniform(10000, 25000), 2)
        elif random.random() < 0.35:
            amount = round(random.uniform(3000, 8000), 2)
    elif event_type == "LOGIN_ATTEMPT":
        metadata["failed_attempts_24h"] = random.randint(0, 12)
        metadata["unusual_country"] = random.choice([True, False, False])
        amount = 0.0
        destination_document = None
    elif event_type == "PROFILE_CHANGE":
        metadata["new_device"] = random.choice([True, False])
        amount = 0.0
        destination_document = None
    elif event_type == "ADMIN_USER_CREATED":
        metadata["created_role"] = random.choice(["ADMIN", "VIEWER", "RISK_ANALYST"])
        metadata["new_device"] = random.choice([True, False])
        amount = 0.0
        destination_document = None
    elif event_type == "API_USAGE":
        metadata["requests_5min"] = random.randint(10, 1200)
        amount = 0.0
        destination_document = None
    elif event_type == "PASSWORD_RESET":
        metadata["reset_channel"] = random.choice(["email", "sms", "app"])
        amount = 0.0
        destination_document = None
    elif event_type == "PLAN_CHANGE":
        metadata["previous_plan"] = random.choice(["standard", "premium", "business"])
        metadata["new_plan"] = random.choice(["standard", "premium", "business"])
        amount = 0.0
        destination_document = None
    elif event_type == "WITHDRAW_REQUEST":
        metadata["withdraw_amount"] = round(random.uniform(100, 15000), 2)
        metadata["device_new"] = random.choice([True, False])
        amount = metadata["withdraw_amount"]
        destination_document = None
    else:
        destination_document = None

    return {
        "event_type": event_type,
        "account_id": account_id,
        "customer_document": customer_document,
        "amount": amount,
        "destination_document": destination_document,
        "device_id": device_id,
        "ip_address": ip_address,
        "user_agent": user_agent,
        "metadata": metadata,
        "created_at": timestamp,
    }


def seed_demo_data(db: Session) -> dict:
    """Seed demo data for dashboard presentation."""
    clear_demo_data(db)
    user_ids = create_demo_users(db)
    rule_ids = create_demo_rules(db)
    event_count = 0
    case_count = 0
    audit_count = 0
    demo_event_ids = []

    for _ in range(150):
        payload = build_event_payload(_)
        correlation_id = f"DEMO-{str(uuid.uuid4())}"
        set_correlation_id(correlation_id)

        demo_event = RiskEvent(
            id=str(uuid.uuid4()),
            event_type=payload["event_type"],
            account_id=payload["account_id"],
            customer_document=payload["customer_document"],
            amount=payload["amount"],
            destination_document=payload["destination_document"],
            device_id=payload["device_id"],
            ip_address=payload["ip_address"],
            user_agent=payload["user_agent"],
            event_metadata=payload["metadata"],
            correlation_id=correlation_id,
            created_at=payload["created_at"],
        )
        db.add(demo_event)
        db.commit()
        db.refresh(demo_event)
        event_count += 1
        demo_event_ids.append(demo_event.id)

        AuditService.log_action(
            db,
            action="DEMO_EVENT_INGESTED",
            entity_type="EVENT",
            entity_id=demo_event.id,
            user_id=None,
            new_value={"event_type": demo_event.event_type, "account_id": demo_event.account_id},
        )
        audit_count += 1

        triggered_rules, risk_score = RuleEngineService.evaluate_rules(db, demo_event)
        decision = DecisionEngineService.create_decision(db, demo_event.id, risk_score, triggered_rules)
        audit_count += 1
        AuditService.log_action(
            db,
            action="DEMO_DECISION_CREATED",
            entity_type="DECISION",
            entity_id=decision.id,
            user_id=None,
            new_value={"risk_score": decision.risk_score, "decision": decision.decision.value},
        )
        audit_count += 1

        case = CaseService.create_case_for_decision(db, demo_event, decision)
        if case:
            case_count += 1
            AuditService.log_action(
                db,
                action="DEMO_CASE_CREATED",
                entity_type="CASE",
                entity_id=case.id,
                user_id=None,
                new_value={"risk_score": case.risk_score, "status": case.status.value},
            )
            audit_count += 1

        reset_correlation_id()

    demo_cases = db.query(RiskCase).filter(RiskCase.event_id.in_(demo_event_ids)).all()
    while len(demo_cases) < 40:
        payload = build_event_payload(len(demo_event_ids))
        payload["event_type"] = "PIX_OUT"
        payload["amount"] = round(random.uniform(10000, 22000), 2)
        payload["metadata"]["new_device"] = True
        payload["metadata"]["account_age_days"] = random.randint(1, 5)
        payload["metadata"]["first_transaction_to_recipient"] = True
        payload["created_at"] = datetime.utcnow() - timedelta(days=random.randint(0, 29), hours=random.randint(0, 23))

        correlation_id = f"DEMO-{str(uuid.uuid4())}"
        set_correlation_id(correlation_id)

        demo_event = RiskEvent(
            id=str(uuid.uuid4()),
            event_type=payload["event_type"],
            account_id=payload["account_id"],
            customer_document=payload["customer_document"],
            amount=payload["amount"],
            destination_document=payload["destination_document"],
            device_id=payload["device_id"],
            ip_address=payload["ip_address"],
            user_agent=payload["user_agent"],
            event_metadata=payload["metadata"],
            correlation_id=correlation_id,
            created_at=payload["created_at"],
        )
        db.add(demo_event)
        db.commit()
        db.refresh(demo_event)
        event_count += 1
        demo_event_ids.append(demo_event.id)

        AuditService.log_action(
            db,
            action="DEMO_EVENT_INGESTED",
            entity_type="EVENT",
            entity_id=demo_event.id,
            user_id=None,
            new_value={"event_type": demo_event.event_type, "account_id": demo_event.account_id},
        )
        audit_count += 1

        triggered_rules, risk_score = RuleEngineService.evaluate_rules(db, demo_event)
        decision = DecisionEngineService.create_decision(db, demo_event.id, risk_score, triggered_rules)
        audit_count += 1
        AuditService.log_action(
            db,
            action="DEMO_DECISION_CREATED",
            entity_type="DECISION",
            entity_id=decision.id,
            user_id=None,
            new_value={"risk_score": decision.risk_score, "decision": decision.decision.value},
        )
        audit_count += 1

        case = CaseService.create_case_for_decision(db, demo_event, decision)
        if case:
            case_count += 1
            AuditService.log_action(
                db,
                action="DEMO_CASE_CREATED",
                entity_type="CASE",
                entity_id=case.id,
                user_id=None,
                new_value={"risk_score": case.risk_score, "status": case.status.value},
            )
            audit_count += 1
            demo_cases.append(case)

        reset_correlation_id()
    analyst_ids = []
    for user_id in user_ids:
        user = AuthService.get_user(db, user_id)
        if user and user.role == UserRole.RISK_ANALYST:
            analyst_ids.append(user.id)
    if not analyst_ids:
        analysts = db.query(User).filter(User.role == UserRole.RISK_ANALYST).all()
        analyst_ids = [user.id for user in analysts] or user_ids[2:4]

    statuses = [
        CaseStatus.OPEN,
        CaseStatus.IN_REVIEW,
        CaseStatus.APPROVED,
        CaseStatus.BLOCKED,
        CaseStatus.FALSE_POSITIVE,
        CaseStatus.FRAUD_CONFIRMED,
        CaseStatus.CLOSED,
    ]

    for idx, case in enumerate(demo_cases):
        target_status = statuses[idx % len(statuses)]
        assigned_to = analyst_ids[idx % len(analyst_ids)]
        analyst_notes = random.choice(EVENT_DESCRIPTIONS)
        CaseService.update_case(
            db,
            case.id,
            status=target_status,
            assigned_to=assigned_to,
            analyst_decision=case.decision,
            analyst_notes=analyst_notes,
        )
        audit_count += 1
        AuditService.log_action(
            db,
            action="DEMO_CASE_ASSIGNED",
            entity_type="CASE",
            entity_id=case.id,
            user_id=assigned_to,
            new_value={"status": target_status.value, "assigned_to": assigned_to},
        )
        audit_count += 1
        if target_status in [CaseStatus.APPROVED, CaseStatus.BLOCKED, CaseStatus.FALSE_POSITIVE, CaseStatus.FRAUD_CONFIRMED, CaseStatus.CLOSED]:
            AuditService.log_action(
                db,
                action="DEMO_CASE_CLOSED",
                entity_type="CASE",
                entity_id=case.id,
                user_id=assigned_to,
                new_value={"status": target_status.value},
            )
            audit_count += 1

    return {
        "users": len(user_ids),
        "rules": len(rule_ids),
        "events": event_count,
        "cases": case_count,
        "audit_logs": audit_count,
    }


if __name__ == "__main__":
    from ..core.database import SessionLocal

    db = SessionLocal()
    try:
        summary = seed_demo_data(db)
        print("Demo seed completed:", summary)
    finally:
        db.close()
