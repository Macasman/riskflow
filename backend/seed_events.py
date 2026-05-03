"""Seed sample events into the RiskFlow database."""
import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, base_dir)

from app.core.config import DATABASE_URL
from app.services.event_ingestion_service import EventIngestionService
from app.schemas.risk_event import RiskEventCreate

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

SAMPLE_EVENTS = [
    {
        "event_type": "PIX_OUT",
        "account_id": "ACC123456",
        "customer_document": "12345678901",
        "amount": 12500.00,
        "destination_document": "98765432100",
        "device_id": "DEVICE-01",
        "ip_address": "200.200.200.10",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "metadata": {
            "account_age_days": 2,
            "new_device": "true",
            "first_transaction_to_recipient": "true"
        }
    },
    {
        "event_type": "PIX_OUT",
        "account_id": "ACC998877",
        "customer_document": "23456789012",
        "amount": 3600.00,
        "destination_document": "00112233445",
        "device_id": "DEVICE-NEW-42",
        "ip_address": "192.168.1.50",
        "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        "metadata": {
            "new_device": "true",
            "account_age_days": 30,
            "first_transaction_to_recipient": "false"
        }
    },
    {
        "event_type": "PIX_OUT",
        "account_id": "ACC555666",
        "customer_document": "34567890123",
        "amount": 4200.00,
        "destination_document": "55566677788",
        "device_id": "DEVICE-23",
        "ip_address": "172.16.0.12",
        "user_agent": "Mozilla/5.0 (Linux; Android 12)",
        "metadata": {
            "first_transaction_to_recipient": "true",
            "account_age_days": 60
        }
    },
    {
        "event_type": "PIX_OUT",
        "account_id": "ACC432100",
        "customer_document": "45678901234",
        "amount": 950.00,
        "destination_document": "11122233344",
        "device_id": "DEVICE-77",
        "ip_address": "10.0.0.99",
        "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)",
        "metadata": {
            "account_age_days": 3,
            "new_device": "false"
        }
    },
    {
        "event_type": "PIX_OUT",
        "account_id": "ACC777888",
        "customer_document": "56789012345",
        "amount": 250.00,
        "destination_document": "99988877766",
        "device_id": "DEVICE-55",
        "ip_address": "203.0.113.25",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "metadata": {
            "account_age_days": 120,
            "new_device": "false",
            "first_transaction_to_recipient": "false"
        }
    }
]


def seed_sample_events():
    session = Session()
    try:
        inserted = 0
        for event_payload in SAMPLE_EVENTS:
            event_data = RiskEventCreate(**event_payload)
            event = EventIngestionService.ingest_event(session, event_data)
            print(f"Inserted event: {event.id} account={event.account_id} amount={event.amount}")
            inserted += 1

        print(f"Successfully inserted {inserted} sample event(s).")
    except Exception as exc:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_sample_events()
