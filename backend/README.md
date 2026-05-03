# RiskFlow Backend

Plataforma antifraude event-driven construída com FastAPI, SQLAlchemy e SQL Server.
O workflow atual é consultivo: eventos são avaliados e uma recomendação de decisão é retornada, mas o SaaS permanece responsável pelo fluxo transacional.

## Requisitos

- Python 3.10+
- SQL Server 2019+
- pip ou poetry

## Setup

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais de banco de dados:

```
DATABASE_URL=mssql+pyodbc://sa:YourPassword@localhost,1433/RiskFlow?driver=ODBC+Driver+17+for+SQL+Server
SECRET_KEY=your-secret-key-change-in-production
DEBUG=False
```

### 3. Executar migrations

```bash
# Criar todas as tabelas
python -m alembic upgrade head

# Ou seed os dados iniciais
python seed.py
```

### 4. Executar a aplicação

```bash
python -m uvicorn app.main:app --reload --port 8000
```

A API estará disponível em `http://localhost:8000`

Documentação interativa: `http://localhost:8000/docs`

## API Endpoints

### Autenticação

- `POST /api/auth/login` - Login
- `POST /api/auth/register` - Registrar usuário admin (apenas primeira vez)
- `GET /api/auth/me` - Informações do usuário atual

### Eventos

- `POST /api/events/ingest` - Ingerir novo evento
- `GET /api/events/list` - Listar eventos
- `GET /api/events/{event_id}` - Detalhe do evento

### Regras

- `POST /api/rules/` - Criar regra
- `GET /api/rules/` - Listar regras
- `GET /api/rules/{rule_id}` - Detalhe da regra
- `PUT /api/rules/{rule_id}` - Atualizar regra
- `DELETE /api/rules/{rule_id}` - Deletar regra

### Casos

- `GET /api/cases/` - Listar casos
- `GET /api/cases/{case_id}` - Detalhe do caso
- `PUT /api/cases/{case_id}` - Atualizar caso
- `POST /api/cases/{case_id}/assign` - Atribuir caso a analista
- `POST /api/cases/{case_id}/close` - Fechar caso

### Dashboard

- `GET /api/dashboard/stats` - Estatísticas gerais
- `GET /api/dashboard/events-by-type` - Eventos por tipo
- `GET /api/dashboard/cases-by-status` - Casos por status
- `GET /api/dashboard/risk-by-period` - Risco por período

### Health Check

- `GET /health` - Status da aplicação

## Testes

```bash
pytest app/tests/ -v
```

## Estrutura do Projeto

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py         # Configurações
│   │   ├── database.py       # Conexão com BD
│   │   ├── logging.py        # Logging estruturado
│   │   └── security.py       # JWT e autenticação
│   ├── models/
│   │   ├── user.py
│   │   ├── risk_rule.py
│   │   ├── risk_event.py
│   │   ├── risk_decision.py
│   │   ├── risk_case.py
│   │   └── audit_log.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── risk_rule.py
│   │   ├── risk_event.py
│   │   ├── risk_case.py
│   │   └── dashboard.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── event_ingestion_service.py
│   │   ├── rule_engine_service.py
│   │   ├── decision_engine_service.py
│   │   ├── case_service.py
│   │   ├── audit_service.py
│   │   └── dashboard_service.py
│   ├── api/
│   │   ├── auth_routes.py
│   │   ├── event_routes.py
│   │   ├── rule_routes.py
│   │   ├── case_routes.py
│   │   └── dashboard_routes.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_event_ingestion.py
│   │   ├── test_rule_engine.py
│   │   ├── test_decision_engine.py
│   │   └── test_case_management.py
│   └── main.py               # Aplicação principal
├── alembic/
│   ├── versions/
│   │   └── 001_initial_migration.py
│   ├── env.py
│   ├── script.py.mako
│   └── alembic.ini
├── requirements.txt
├── .env.example
└── seed.py                   # Script de seeding
```

## Exemplo de Uso

### 1. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@riskflow.com",
    "password": "AdminPass123!"
  }'
```

Resposta:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "admin@riskflow.com",
    "full_name": "Administrator",
    "role": "ADMIN"
  }
}
```

### 2. Ingerir Evento

```bash
curl -X POST "http://localhost:8000/api/events/ingest" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "PIX_OUT",
    "account_id": "12345",
    "customer_document": "00000000000",
    "amount": 4500.00,
    "destination_document": "11111111111",
    "device_id": "device-abc",
    "ip_address": "189.10.10.10",
    "user_agent": "Mozilla/5.0",
    "metadata": {
      "account_age_days": 3,
      "new_device": true,
      "first_transaction_to_recipient": true
    }
  }'
```

Resposta:
```json
{
  "event_id": "uuid",
  "status": "RECEIVED",
  "risk_score": 900,
  "risk_level": "CRITICAL",
  "decision": "MANUAL_REVIEW",
  "case_created": true,
  "triggered_rules": [...],
  "correlation_id": "uuid"
}
```

## Autores

RiskFlow Team - 2026
