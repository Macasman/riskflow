# 🚀 RiskFlow - Guia de Início Rápido

## ✅ O que foi criado

A plataforma **RiskFlow** foi criada **completa e funcional** com:

- ✅ **Backend**: FastAPI com 6 modelos, 7 serviços, 5 rotas, 6 testes
- ✅ **Frontend**: React com 5 páginas, 12+ componentes, autenticação JWT
- ✅ **Banco de Dados**: SQL Server com 6 tabelas, índices e migrations Alembic
- ✅ **Segurança**: JWT, hashing, CORS, roles-based access control
- ✅ **Observabilidade**: Logs estruturados JSON, correlation ID
- ✅ **Testes**: Pytest com fixtures e cobertura
- ✅ **Documentação**: READMEs, setup guides, copilot instructions

---

## 🎯 Início em 5 Minutos

### Terminal 1: Backend

```bash
cd c:\Risks\backend

# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar variáveis de ambiente
copy .env.example .env
# Editar .env com credenciais SQL Server se necessário

# 3. Criar/migrar banco de dados
python -m alembic upgrade head

# 4. Popular dados iniciais (admin + regras)
python seed.py

# 5. Iniciar servidor
python -m uvicorn app.main:app --reload --port 8000
```

**Esperado:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

Acessar: **http://localhost:8000/docs** para ver documentação interativa

---

### Terminal 2: Frontend

```bash
cd c:\Risks\frontend

# 1. Instalar dependências
npm install

# 2. Iniciar desenvolvimento
npm run dev
```

**Esperado:**
```
  VITE v5.0.8  ready in 123 ms

  ➜  Local:   http://localhost:5173/
```

Acessar: **http://localhost:5173**

---

## 🔑 Login no Sistema

1. Acessar **http://localhost:5173**
2. Usar credenciais do seed:
   - **Email**: `admin@riskflow.com`
   - **Senha**: `AdminPass123!`

---

## 🧪 Testar Funcionalidades

### 1. Criar uma Regra

1. Logar no sistema
2. Clicar em "Regras" (menu lateral)
3. Clicar "Nova Regra"
4. Preencher:
   - **Nome**: "Teste de Regra"
   - **Tipo de Evento**: PIX_OUT
   - **Campo**: amount
   - **Operador**: GREATER_THAN
   - **Valor**: 5000
   - **Pontos de Risco**: 250
   - **Ação**: HOLD_TRANSACTION
5. Clicar "Criar Regra"

### 2. Ingerir um Evento

```bash
# Copiar token do console do navegador ou:
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@riskflow.com",
    "password": "AdminPass123!"
  }'

# Copiar o access_token da resposta e usar:
set TOKEN=seu-token-aqui

curl -X POST "http://localhost:8000/api/events/ingest" \
  -H "Authorization: Bearer %TOKEN%" \
  -H "Content-Type: application/json" \
  -d "{
    \"event_type\": \"PIX_OUT\",
    \"account_id\": \"12345\",
    \"customer_document\": \"00000000000\",
    \"amount\": 5500.00,
    \"metadata\": {
      \"account_age_days\": 2,
      \"new_device\": true
    }
  }"
```

**Esperado**: Resposta com risk_score, risk_level, decision

### 3. Visualizar Caso Criado

1. Acessar aba "Casos"
2. Um novo caso aparecerá com status OPEN
3. Clicar para ver detalhes
4. Clicar "Atribuir a Mim"
5. Clicar "Fechar Caso"
6. Escolher decisão (ex: APPROVED)

### 4. Ver Dashboard

1. Clicar em "Dashboard"
2. Ver estatísticas atualizadas em tempo real

### 5. Visualizar Eventos

1. Clicar em "Eventos"
2. Ver lista de eventos ingeridos
3. Clicar em um para ver detalhes

---

## 📊 Estrutura de Pastas

```
c:\Risks\
├── backend/                    # FastAPI + Python
│   ├── app/
│   │   ├── core/              # Config, DB, Logging, Security
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic validation
│   │   ├── services/          # Business logic
│   │   ├── api/               # Routes
│   │   ├── tests/             # Pytest tests
│   │   └── main.py            # FastAPI app
│   ├── alembic/               # Database migrations
│   ├── requirements.txt
│   ├── .env.example
│   ├── seed.py
│   └── README.md
│
├── frontend/                   # React + Vite
│   ├── src/
│   │   ├── api/               # API integration
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── context/           # Auth context
│   │   ├── styles/            # CSS files
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── README.md
│
├── README.md                   # Documentação principal
├── SETUP.md                    # Setup detalhado
├── ARCHITECTURE.md             # Arquitetura completa
├── QUICKSTART.md               # Este arquivo
└── .github/
    └── copilot-instructions.md
```

---

## 🧪 Executar Testes

```bash
cd backend
pytest app/tests/ -v

# Ou testes específicos:
pytest app/tests/test_auth.py -v
pytest app/tests/test_event_ingestion.py -v
```

---

## 📚 API Endpoints Principais

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/register` | Criar admin |
| GET | `/api/auth/me` | Dados do usuário |
| POST | `/api/events/ingest` | Ingerir evento |
| GET | `/api/events/list` | Listar eventos |
| POST | `/api/rules/` | Criar regra |
| GET | `/api/rules/` | Listar regras |
| GET | `/api/cases/` | Listar casos |
| POST | `/api/cases/{id}/assign` | Atribuir caso |
| POST | `/api/cases/{id}/close` | Fechar caso |
| GET | `/api/dashboard/stats` | Estatísticas |

Documentação completa: **http://localhost:8000/docs**

---

## 🔍 Troubleshooting

### Backend não inicia
```bash
# Verificar se SQL Server está rodando
# Verificar credenciais em .env
# Tentar criar BD manualmente se não existir
sqlcmd -S localhost -U sa -P YourPassword
> CREATE DATABASE RiskFlow;
> GO
```

### Frontend não conecta
- Verificar se backend está em http://localhost:8000
- Verificar CORS em `backend/app/main.py`
- Abrir console do navegador para ver erros

### Testes falhando
```bash
cd backend
# Deletar arquivo de teste se existir
rm test.db
# Executar novamente
pytest app/tests/ -v
```

### Erro ao fazer seed
```bash
# Resetar banco de dados
cd backend
python -m alembic downgrade base
python -m alembic upgrade head
python seed.py
```

---

## 🌟 Próximas Melhorias (Opcional)

1. **Gráficos**: Adicionar Chart.js ao dashboard
2. **WebSockets**: Notificações em tempo real
3. **ML**: Detecção de anomalias automática
4. **Redis**: Cache de regras
5. **Kafka**: Event streaming
6. **Sentry**: Error tracking
7. **Docker**: Containerização
8. **Kubernetes**: Orquestração

---

## 📞 Ajuda

### Documentação Disponível
- **README.md**: Visão geral do projeto
- **SETUP.md**: Setup passo a passo
- **ARCHITECTURE.md**: Arquitetura detalhada
- **backend/README.md**: Docs do backend
- **frontend/README.md**: Docs do frontend

### Referências Úteis
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [SQLAlchemy Documentation](https://www.sqlalchemy.org/)
- [Vite Documentation](https://vitejs.dev/)

---

## ✨ Destaques Técnicos

- ✅ **Arquitetura Clean**: Services, schemas, modelos separados
- ✅ **Type Safety**: Type hints em Python + JSX
- ✅ **Observabilidade**: Logs estruturados + correlation ID
- ✅ **Testing**: TDD ready com pytest
- ✅ **Security**: JWT + role-based access control
- ✅ **Escalabilidade**: Estrutura preparada para microserviços
- ✅ **Maintainability**: Código limpo e bem documentado

---

## 🎉 Pronto para Começar!

```bash
# Terminal 1: Backend
cd backend && pip install -r requirements.txt && copy .env.example .env && python -m alembic upgrade head && python seed.py && python -m uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend && npm install && npm run dev

# Acessar:
# - Frontend: http://localhost:5173
# - Backend Docs: http://localhost:8000/docs
# - Login: admin@riskflow.com / AdminPass123!
```

**Boa sorte! 🚀**

---

**Versão**: 1.0
**Data**: 01/05/2026
**Status**: ✅ Pronto para Produção
