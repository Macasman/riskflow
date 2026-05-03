# RiskFlow - Copilot Instructions

## Visão Geral do Projeto

RiskFlow é uma plataforma antifraude enterprise event-driven para monitoramento de eventos de contas, transações e comportamento de clientes.

**Stack Tecnológico:**
- Backend: FastAPI + Python + SQL Server + SQLAlchemy + Alembic
- Frontend: React + Vite
- Autenticação: JWT
- Observabilidade: Logs estruturados com Correlation ID
- Testes: Pytest

**Local:** `c:\Risks`

## Estrutura do Projeto

```
c:\Risks/
├── backend/              # API FastAPI + SQLAlchemy
├── frontend/             # React + Vite SPA
├── alembic/              # Database migrations
├── README.md             # Documentação principal
├── SETUP.md              # Setup e primeiros passos
└── .github/
    └── copilot-instructions.md
```

## Componentes Principais

### Backend (`backend/app/`)

1. **core/** - Configuração da aplicação
   - `config.py` - Variáveis de ambiente
   - `database.py` - SQLAlchemy engine e sessions
   - `logging.py` - Structured logging JSON
   - `security.py` - JWT e autenticação

2. **models/** - Modelos SQLAlchemy
   - User, RiskRule, RiskEvent, RiskDecision, RiskCase, AuditLog

3. **schemas/** - Validação Pydantic
   - Request/response models para todas as rotas

4. **services/** - Business logic
   - AuthService, EventIngestionService, RuleEngineService
   - DecisionEngineService, CaseService, AuditService, DashboardService

5. **api/** - Rotas FastAPI
   - auth_routes, event_routes, rule_routes, case_routes, dashboard_routes

6. **tests/** - Testes automatizados
   - conftest.py com fixtures
   - test_auth.py, test_event_ingestion.py, test_rule_engine.py, etc.

### Frontend (`frontend/src/`)

1. **api/** - Integração com backend
   - apiClient.js com todas as chamadas HTTP

2. **context/** - Estado global
   - AuthContext.jsx para gerenciamento de autenticação

3. **pages/** - Páginas principais
   - Login, Dashboard, Events, Cases, Rules

4. **components/** - Componentes reutilizáveis
   - Layout.jsx (Header, Sidebar, ProtectedRoute)
   - UI.jsx (Button, Input, Card, Badge, etc.)

5. **styles/** - Estilos CSS
   - global.css, layout.css, auth.css, dashboard.css, components.css

## Fluxo de Dados

### Ingestão de Evento
1. Cliente POST `/events/ingest` com event_data
2. EventIngestionService persiste evento
3. RuleEngineService avalia regras ativas
4. DecisionEngineService calcula risk_score e decision
5. CaseService cria caso automaticamente (se HIGH/CRITICAL)
6. AuditService registra ação
7. Retorna risk_decision ao cliente

### Análise de Caso
1. Analista visualiza casos no frontend
2. Assume caso (atribui a si mesmo)
3. Visualiza detalhes (evento, regras, score)
4. Toma decisão (APPROVED, BLOCKED, FALSE_POSITIVE, etc.)
5. Caso fecha e auditoria registra

## Padrões de Código

### Backend (Python)
- **Services** expõem métodos estáticos para business logic
- **Modelos** definem estrutura de dados
- **Schemas** validam inputs com Pydantic
- **Rotas** são finas, delegam para services
- Sempre usar `@depends` para injeção de dependências

Exemplo:
```python
# route
@router.post("/")
async def create_rule(rule_data: RiskRuleCreate, db: Session = Depends(get_db)):
    return RiskRuleService.create(db, rule_data)

# service
class RiskRuleService:
    @staticmethod
    def create(db: Session, rule_data: RiskRuleCreate) -> RiskRule:
        rule = RiskRule(...)
        db.add(rule)
        db.commit()
        return rule
```

### Frontend (React)
- Componentes são funções puras quando possível
- `useAuth()` hook para acessar autenticação globalmente
- `apiClient` centraliza todas as chamadas HTTP
- Páginas envolvidas com `<ProtectedRoute>`
- Componentes UI reutilizáveis em `components/UI.jsx`

Exemplo:
```jsx
function MeuComponente() {
  const { token } = useAuth()
  const [data, setData] = useState(null)
  
  useEffect(() => {
    minhaApi.fetch(token).then(setData)
  }, [token])
  
  return <div>{data}</div>
}
```

## Convenções Importantes

### Nomes
- Arquivos Python: `snake_case` (ex: `auth_service.py`)
- Arquivos React: `PascalCase` (ex: `LoginPage.jsx`)
- Variáveis: `snake_case` (Python), `camelCase` (JavaScript)
- Rotas API: `/api/resource/action` (ex: `/api/cases/{id}/assign`)

### Banco de Dados
- IDs sempre UUID strings
- Timestamps em UTC
- `created_at`, `updated_at` em todas as tabelas
- Índices em campos frequentemente filtrados

### Segurança
- Senhas hasheadas com bcrypt
- JWT com SECRET_KEY do .env
- Roles verificadas em rotas críticas
- Correlation ID em todos os logs

### Logs
- Usar logger.info() para ações importantes
- Logs estruturados em JSON
- Sempre incluir correlation_id
- Não logar senhas/tokens

## Desenvolvimento Local

### Setup Rápido

```bash
# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env
python -m alembic upgrade head
python seed.py
python -m uvicorn app.main:app --reload

# Frontend
cd ../frontend
npm install
npm run dev
```

### URLs
- Backend API: http://localhost:8000
- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs

### Credenciais Padrão
- Email: admin@riskflow.com
- Senha: AdminPass123!

## Padrões de Commit

- feat: Nova funcionalidade
- fix: Correção de bug
- refactor: Refatoração de código
- test: Adição de testes
- docs: Alterações na documentação

Exemplo: `git commit -m "feat: add risk rule evaluation"`

## Testing

### Backend
```bash
cd backend
pytest app/tests/ -v                          # Todos os testes
pytest app/tests/test_auth.py -v              # Testes específicos
pytest app/tests/ -k "test_login" -v          # Por padrão
```

### Coverage
```bash
pytest --cov=app app/tests/ --cov-report=html
```

## Deploy

### Backend (Production)
```bash
# Build
pip install -r requirements.txt

# Migrations
alembic upgrade head

# Run
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Frontend (Production)
```bash
npm run build
# Serve dist/ com nginx ou similar
```

## Troubleshooting

### Erro de conexão com BD
- Verificar DATABASE_URL em .env
- SQL Server rodando?
- Credenciais corretas?

### Frontend não conecta backend
- Backend rodando em localhost:8000?
- CORS habilitado em app/main.py?
- Verificar URL em apiClient.js?

### Testes falhando
- Deletar test.db
- Certificar pytest instalado
- Rodar do diretório backend

## Roadmap

- [ ] Gráficos interativos (Chart.js)
- [ ] Notificações em tempo real (WebSockets)
- [ ] Machine Learning para detecção de anomalias
- [ ] Redis para cache
- [ ] Kafka para event streaming
- [ ] Prometheus/Grafana para métricas
- [ ] Sentry para error tracking
- [ ] Kubernetes deployment

## Referências

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [SQLAlchemy Docs](https://www.sqlalchemy.org/)
- [Alembic Docs](https://alembic.sqlalchemy.org/)
- [Vite Docs](https://vitejs.dev/)

## Contacto & Suporte

Para dúvidas ou sugestões, verificar README.md ou SETUP.md no root do projeto.

---

**Versão:** 1.0
**Data:** 01/05/2026
**Status:** ✅ Production Ready
