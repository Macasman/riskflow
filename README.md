# RiskFlow - Plataforma Antifraude/Event-Driven

Plataforma completa para monitoramento de eventos de contas, transações e comportamento de clientes, com inteligência de risco consultiva e monitoramento assíncrono.

## 🎯 Visão Geral

RiskFlow é uma plataforma antifraude enterprise construída com:

- **Backend**: FastAPI + Python + SQL Server
- **Frontend**: React + Vite
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Autenticação**: JWT
- **Observabilidade**: Logs estruturados + Correlation ID
- **Testes**: Pytest

## 📁 Estrutura do Projeto

```
RiskFlow/
├── backend/              # API FastAPI
│   ├── app/
│   │   ├── core/        # Config, DB, Logging, Security
│   │   ├── models/      # SQLAlchemy Models
│   │   ├── schemas/     # Pydantic Schemas
│   │   ├── services/    # Business Logic
│   │   ├── api/         # API Routes
│   │   ├── tests/       # Tests
│   │   └── main.py      # App Entry Point
│   ├── alembic/         # Database Migrations
│   ├── requirements.txt
│   ├── .env.example
│   ├── seed.py          # Initial Data
│   └── README.md
│
├── frontend/            # React + Vite
│   ├── src/
│   │   ├── api/         # API Integration
│   │   ├── components/  # React Components
│   │   ├── pages/       # Pages
│   │   ├── context/     # Auth Context
│   │   ├── styles/      # CSS
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
│
└── README.md            # Este arquivo
```

## 🚀 Quick Start

### Backend

```bash
# 1. Entrar no diretório
cd backend

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com credenciais do SQL Server

# 4. Executar migrations
python -m alembic upgrade head

# 5. Seed dados iniciais (opcional)
python seed.py

# 6. Iniciar servidor
python -m uvicorn app.main:app --reload --port 8000
```

Backend disponível em: `http://localhost:8000`

Docs: `http://localhost:8000/docs`

### Frontend

```bash
# 1. Entrar no diretório
cd frontend

# 2. Instalar dependências
npm install

# 3. Iniciar desenvolvimento
npm run dev
```

Frontend disponível em: `http://localhost:5173`

## 🔐 Autenticação

### Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@riskflow.com",
    "password": "AdminPass123!"
  }'
```

### Criar Admin (primeira vez)

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@riskflow.com",
    "password": "AdminPass123!",
    "full_name": "Administrator"
  }'
```

### Perfis de Acesso

- **Admin**: Acesso total (criar/editar usuários e regras)
- **RiskManager**: Gerenciar regras e casos
- **RiskAnalyst**: Análise e decisão de casos
- **Viewer**: Apenas visualização

## 📊 Módulos Principais

### 1. Autenticação (JWT)
- Login/Register
- Proteção de rotas
- Controle de permissões por perfil

### 2. Cadastro de Regras
- CRUD de regras antifraude
- Operadores: EQUALS, GREATER_THAN, CONTAINS, etc.
- Ações: APPROVE, MONITOR, HOLD_TRANSACTION, BLOCK_ACCOUNT, etc.

### 3. Motor de Eventos
- Ingestão de eventos via API
- Avaliação de regras de forma consultiva
- Cálculo de score de risco
- Retorno de decisão consultiva e recomendações ao cliente

### 4. Decision Engine
- Cálculo de risk_level (LOW, MEDIUM, HIGH, CRITICAL)
- Determinação de decision baseada em regras
- Histórico completo de decisões

### 5. Case Management
- Criação automática de casos (HIGH/CRITICAL)
- Atribuição de casos a analistas
- Workflow de análise e fechamento
- Status: OPEN, IN_REVIEW, APPROVED, BLOCKED, FALSE_POSITIVE, etc.

### 6. Dashboard
- Estatísticas em tempo real
- Gráficos de eventos por tipo
- Distribuição de risco por período
- Cards de KPIs

### 7. Auditoria
- Log de todas as ações críticas
- Rastreamento de mudanças (old_value/new_value)
- Correlation ID para rastreamento de requests

## 📡 API Endpoints

### Autenticação
```
POST   /api/auth/login          # Login
POST   /api/auth/register       # Criar admin
GET    /api/auth/me             # Dados do usuário
```

### Eventos
```
POST   /api/events/ingest       # Ingerir evento e receber decisão consultiva
GET    /api/events/list         # Listar eventos
GET    /api/events/{event_id}   # Detalhe do evento
```

### Regras
```
POST   /api/rules/              # Criar regra
GET    /api/rules/              # Listar regras
GET    /api/rules/{rule_id}     # Detalhe da regra
PUT    /api/rules/{rule_id}     # Atualizar regra
DELETE /api/rules/{rule_id}     # Deletar regra
```

### Casos
```
GET    /api/cases/              # Listar casos
GET    /api/cases/{case_id}     # Detalhe do caso
PUT    /api/cases/{case_id}     # Atualizar caso
POST   /api/cases/{case_id}/assign   # Atribuir caso
POST   /api/cases/{case_id}/close    # Fechar caso
```

### Dashboard
```
GET    /api/dashboard/stats              # Estatísticas
GET    /api/dashboard/events-by-type     # Eventos por tipo
GET    /api/dashboard/cases-by-status    # Casos por status
GET    /api/dashboard/risk-by-period     # Risco por período
```

## 🧪 Testes

### Backend
```bash
cd backend
pytest app/tests/ -v
pytest app/tests/test_auth.py -v
pytest app/tests/test_event_ingestion.py -v
```

### Frontend
```bash
cd frontend
npm test
```

## 📋 Exemplo de Uso

### 1. Logar

Acessar `http://localhost:5173/login` com:
- Email: `admin@riskflow.com`
- Senha: `AdminPass123!`

### 2. Criar Regra

Na aba "Regras", criar regra:
- Nome: "Conta nova com Pix alto"
- Tipo de Evento: PIX_OUT
- Campo: amount
- Operador: GREATER_THAN
- Valor: 3000
- Pontos de Risco: 300
- Ação: HOLD_TRANSACTION

### 3. Ingerir Evento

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
  "risk_score": 900,
  "risk_level": "CRITICAL",
  "decision": "MANUAL_REVIEW",
  "triggered_rules": [...],
  "case_id": "uuid"
}
```

### 4. Visualizar Caso no Dashboard

O caso aparecerá automaticamente na aba "Casos" com status OPEN.

## 🔧 Configuração

### Backend (.env)

```
DATABASE_URL=mssql+pyodbc://sa:Password@localhost,1433/RiskFlow?driver=ODBC+Driver+17+for+SQL+Server
SECRET_KEY=sua-chave-secreta-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
LOG_LEVEL=INFO
```

### Frontend (apiClient.js)

```javascript
const API_BASE = 'http://localhost:8000/api'
```

## 🌱 Dados Iniciais

O script `seed.py` cria:
- Admin user (`admin@riskflow.com` / `AdminPass123!`)
- 5 regras de exemplo:
  1. Conta nova com Pix alto
  2. Dispositivo novo
  3. Primeiro envio para beneficiário
  4. Conta muito nova
  5. Valor crítico

## � Dados Demo

Para testar o sistema com dados realistas, use o endpoint de seed demo:

```bash
# Gerar dados demo (apenas ADMIN)
curl -X POST "http://localhost:8000/api/admin/demo/seed" \
  -H "Authorization: Bearer <admin_token>"

# Limpar dados demo
curl -X DELETE "http://localhost:8000/api/admin/demo/clear" \
  -H "Authorization: Bearer <admin_token>"
```

O seed cria:
- 5 usuários demo (admin, manager, analyst1, analyst2, viewer)
- 10 regras antifraude ativas
- 150 eventos distribuídos nos últimos 30 dias
- Pelo menos 40 casos de risco
- Logs de auditoria completos

### Usuários de Teste
- admin@riskflow.com / AdminPass123! / ADMIN
- manager.risk@riskflow.com / AdminPass123! / RISK_MANAGER
- analyst1@riskflow.com / AdminPass123! / RISK_ANALYST
- analyst2@riskflow.com / AdminPass123! / RISK_ANALYST
- viewer@riskflow.com / AdminPass123! / VIEWER

## ⚠️ Modo Consultivo

**Importante:** O RiskFlow opera em modo consultivo. As decisões retornadas são recomendações para o cliente SaaS, não bloqueios efetivos. Por exemplo:

- "BLOCK_ACCOUNT" significa "Recomendação: Bloquear conta"
- "HOLD_TRANSACTION" significa "Recomendação: Reter transação"
- "DENY" significa "Recomendação: Negar operação"

O sistema não executa ações de bloqueio automaticamente. O cliente SaaS é responsável pelo fluxo transacional.

## �📈 Próximos Passos

- [ ] Machine Learning para detecção de anomalias
- [ ] Graph Risk Engine para análise de redes
- [ ] Redis Feature Store
- [ ] Kafka/RabbitMQ para event streaming
- [ ] Sentry para error tracking
- [ ] Prometheus/Grafana para métricas
- [ ] Kubernetes deployment
- [ ] Rate limiting e throttling
- [ ] Notificações em tempo real
- [ ] Integração com serviços externos

## 🤝 Contribuindo

1. Criar branch: `git checkout -b feature/minha-feature`
2. Commit: `git commit -am 'Add feature'`
3. Push: `git push origin feature/minha-feature`
4. Pull Request

## 📝 Licença

MIT License - 2026

## 👥 Autores

RiskFlow Team

## 📞 Suporte

Para dúvidas ou issues, abrir uma issue no repositório.
