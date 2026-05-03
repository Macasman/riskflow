# RiskFlow Workspace Setup

Este arquivo documenta o setup da plataforma RiskFlow.

## ✅ Estrutura Criada

### Backend (Python/FastAPI)
- [x] Configuração core (config, database, logging, security)
- [x] Modelos SQLAlchemy (User, Rule, Event, Decision, Case, AuditLog)
- [x] Schemas Pydantic (validação de inputs)
- [x] Serviços de negócio (Auth, Events, Rules, Decision, Cases, Audit, Dashboard)
- [x] Rotas FastAPI (auth, events, rules, cases, dashboard)
- [x] Testes automatizados (pytest)
- [x] Migrations Alembic
- [x] Seed de dados iniciais
- [x] Requirements.txt e .env.example

### Frontend (React/Vite)
- [x] Setup Vite + React
- [x] Context API para autenticação
- [x] Componentes reutilizáveis
- [x] Páginas (Login, Dashboard, Events, Cases, Rules)
- [x] API client
- [x] Estilos CSS
- [x] Package.json e vite.config.js

### Documentação
- [x] Backend README
- [x] Frontend README
- [x] Projeto README geral

## 🚀 Próximas Etapas

### 1. Instalar e Configurar Banco de Dados

```bash
# SQL Server (Windows)
# Usar SQL Server Management Studio ou:
sqlcmd -S localhost -U sa -P YourPassword
CREATE DATABASE RiskFlow;
```

### 2. Backend - Instalar Dependências

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Editar .env com credenciais
```

### 3. Backend - Migrations e Seed

```bash
cd backend
python -m alembic upgrade head
python seed.py
```

### 4. Backend - Executar

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Acessar: http://localhost:8000/docs

### 5. Frontend - Instalar e Executar

```bash
cd frontend
npm install
npm run dev
```

Acessar: http://localhost:5173

### 6. Fazer Login

Usar credenciais:
- Email: `admin@riskflow.com`
- Senha: `AdminPass123!`

### 7. Testar Criação de Regra

1. Acessar aba "Regras"
2. Clicar "Nova Regra"
3. Preencher formulário
4. Clicar "Criar Regra"

### 8. Testar Ingestão de Evento

```bash
TOKEN="seu-token-aqui"

curl -X POST "http://localhost:8000/api/events/ingest" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "PIX_OUT",
    "account_id": "12345",
    "customer_document": "00000000000",
    "amount": 4500.00,
    "metadata": {
      "account_age_days": 3,
      "new_device": true
    }
  }'
```

### 9. Visualizar Casos

Acessar aba "Casos" no frontend - caso será criado automaticamente se risco for HIGH/CRITICAL

### 10. Executar Testes

```bash
cd backend
pytest app/tests/ -v
```

## 📊 Recursos Implementados

✅ **Autenticação JWT**
- Login com e-mail/senha
- Registro inicial de admin
- Proteção de rotas por perfil

✅ **Engine de Regras**
- CRUD de regras
- Operadores: EQUALS, GREATER_THAN, LESS_THAN, CONTAINS, etc.
- Avaliação em tempo real

✅ **Motor de Decisão**
- Cálculo de risk_score
- Determinação de risk_level
- Decisão automática baseada em regras

✅ **Gerenciamento de Casos**
- Criação automática para HIGH/CRITICAL
- Atribuição a analistas
- Workflow de análise e fechamento

✅ **Dashboard**
- Estatísticas em tempo real
- Cards de KPIs
- Placeholders para gráficos

✅ **Auditoria**
- Log de todas as ações
- Rastreamento de mudanças
- Correlation ID por request

✅ **Logs Estruturados**
- JSON estruturado
- Correlation ID global
- Níveis de log configuráveis

✅ **Testes Automatizados**
- Testes de autenticação
- Testes de ingestão de eventos
- Testes de engine de regras
- Testes de decision engine
- Testes de case management

## 🎯 Funcionalidades em Desenvolvimento

- [ ] Gráficos interativos no dashboard
- [ ] Filtros avançados de eventos/casos
- [ ] Exportação de relatórios
- [ ] WebSockets para notificações em tempo real
- [ ] Machine Learning para anomalias
- [ ] Graph Risk Engine
- [ ] Redis para cache/feature store
- [ ] Kafka para event streaming
- [ ] Observabilidade avançada (Sentry, Prometheus)

## 📚 Documentação

Consulte README.md em cada diretório:
- [Backend](backend/README.md)
- [Frontend](frontend/README.md)

## 🐛 Troubleshooting

### Banco de dados não conecta
- Verificar credenciais em `.env`
- Confirmar SQL Server está rodando
- Verificar porta (padrão 1433)

### Frontend não conecta em backend
- Verificar se backend está rodando em http://localhost:8000
- Confirmar CORS configurado em `app/main.py`
- Verificar URL em `frontend/src/api/apiClient.js`

### Testes falhando
- Deletar `test.db` se existir
- Rodar `pytest` do diretório backend
- Verificar requisitos em `requirements.txt`

## 📞 Suporte

Para dúvidas ou problemas, consultar documentação dos componentes:
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- SQLAlchemy: https://www.sqlalchemy.org/
- Alembic: https://alembic.sqlalchemy.org/

---

**Status**: ✅ Setup Completo
**Data**: 01/05/2026
