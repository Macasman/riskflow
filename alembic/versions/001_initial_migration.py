"""Initial migration

Revision ID: 001_initial
Revises: 
Create Date: 2026-05-01 10:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('full_name', sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.String(50), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index('ix_users_email', 'users', ['email'])
    
    # Create risk_rules table
    op.create_table(
        'risk_rules',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('condition_field', sa.String(255), nullable=True),
        sa.Column('operator', sa.String(50), nullable=True),
        sa.Column('condition_value', sa.String(500), nullable=True),
        sa.Column('risk_points', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_risk_rules_event_type', 'risk_rules', ['event_type'])
    
    # Create risk_events table
    op.create_table(
        'risk_events',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('account_id', sa.String(50), nullable=False),
        sa.Column('customer_document', sa.String(20), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('destination_document', sa.String(20), nullable=True),
        sa.Column('device_id', sa.String(255), nullable=True),
        sa.Column('ip_address', sa.String(50), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('metadata', mssql.JSON(), nullable=True),
        sa.Column('correlation_id', sa.String(36), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_risk_events_event_type', 'risk_events', ['event_type'])
    op.create_index('ix_risk_events_account_id', 'risk_events', ['account_id'])
    op.create_index('ix_risk_events_customer_document', 'risk_events', ['customer_document'])
    op.create_index('ix_risk_events_correlation_id', 'risk_events', ['correlation_id'])
    
    # Create risk_decisions table
    op.create_table(
        'risk_decisions',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('event_id', sa.String(36), nullable=False),
        sa.Column('risk_score', sa.Integer(), nullable=False),
        sa.Column('risk_level', sa.String(20), nullable=False),
        sa.Column('decision', sa.String(50), nullable=False),
        sa.Column('triggered_rules', mssql.JSON(), nullable=False),
        sa.Column('reasons', mssql.JSON(), nullable=True),
        sa.Column('correlation_id', sa.String(36), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_risk_decisions_event_id', 'risk_decisions', ['event_id'])
    op.create_index('ix_risk_decisions_correlation_id', 'risk_decisions', ['correlation_id'])
    
    # Create risk_cases table
    op.create_table(
        'risk_cases',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('event_id', sa.String(36), nullable=False),
        sa.Column('account_id', sa.String(50), nullable=False),
        sa.Column('customer_document', sa.String(20), nullable=False),
        sa.Column('risk_score', sa.Integer(), nullable=False),
        sa.Column('risk_level', sa.String(20), nullable=False),
        sa.Column('decision', sa.String(50), nullable=False),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('assigned_to', sa.String(36), nullable=True),
        sa.Column('analyst_decision', sa.String(50), nullable=True),
        sa.Column('analyst_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.Column('closed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_risk_cases_event_id', 'risk_cases', ['event_id'])
    op.create_index('ix_risk_cases_account_id', 'risk_cases', ['account_id'])
    op.create_index('ix_risk_cases_customer_document', 'risk_cases', ['customer_document'])
    op.create_index('ix_risk_cases_status', 'risk_cases', ['status'])
    
    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(50), nullable=False),
        sa.Column('entity_id', sa.String(36), nullable=False),
        sa.Column('old_value', mssql.JSON(), nullable=True),
        sa.Column('new_value', mssql.JSON(), nullable=True),
        sa.Column('correlation_id', sa.String(36), nullable=False),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('GETUTCDATE()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])
    op.create_index('ix_audit_logs_entity_type', 'audit_logs', ['entity_type'])
    op.create_index('ix_audit_logs_entity_id', 'audit_logs', ['entity_id'])
    op.create_index('ix_audit_logs_correlation_id', 'audit_logs', ['correlation_id'])


def downgrade() -> None:
    op.drop_index('ix_audit_logs_correlation_id', 'audit_logs')
    op.drop_index('ix_audit_logs_entity_id', 'audit_logs')
    op.drop_index('ix_audit_logs_entity_type', 'audit_logs')
    op.drop_index('ix_audit_logs_action', 'audit_logs')
    op.drop_table('audit_logs')
    
    op.drop_index('ix_risk_cases_status', 'risk_cases')
    op.drop_index('ix_risk_cases_customer_document', 'risk_cases')
    op.drop_index('ix_risk_cases_account_id', 'risk_cases')
    op.drop_index('ix_risk_cases_event_id', 'risk_cases')
    op.drop_table('risk_cases')
    
    op.drop_index('ix_risk_decisions_correlation_id', 'risk_decisions')
    op.drop_index('ix_risk_decisions_event_id', 'risk_decisions')
    op.drop_table('risk_decisions')
    
    op.drop_index('ix_risk_events_correlation_id', 'risk_events')
    op.drop_index('ix_risk_events_customer_document', 'risk_events')
    op.drop_index('ix_risk_events_account_id', 'risk_events')
    op.drop_index('ix_risk_events_event_type', 'risk_events')
    op.drop_table('risk_events')
    
    op.drop_index('ix_risk_rules_event_type', 'risk_rules')
    op.drop_table('risk_rules')
    
    op.drop_index('ix_users_email', 'users')
    op.drop_table('users')
