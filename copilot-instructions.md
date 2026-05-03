# Copilot Instructions — RiskFlow

## Contexto do Projeto

RiskFlow é uma plataforma antifraude event-driven com decisão consultiva.

IMPORTANTE:
- O sistema atual é ASSÍNCRONO
- NÃO bloqueia transações reais
- Apenas gera recomendações de risco

## Arquitetura

Backend:
- Python + FastAPI
- SQL Server + SQLAlchemy
- Alembic para migrations
- JWT para autenticação

Frontend:
- React + Vite
- Context API para auth
- API via fetch/axios

## Conceito Principal

O sistema recebe eventos e gera:

- risk_score
- risk_level
- decision (CONSULTIVA)
- cases para análise humana

## Regras IMPORTANTES

- Nunca implementar bloqueio real de transações
- Sempre tratar decisões como "recomendação"
- Exemplo:
  - BLOCK_ACCOUNT = "Recomendação: Bloquear conta"
  - HOLD_TRANSACTION = "Recomendação: Reter transação"

## Padrão de Código Backend

- Routes → Services → Models
- Sempre usar Pydantic para validação
- Sempre registrar auditoria em ações críticas
- Usar correlation_id em logs

## Padrão de Código Frontend

- Páginas em src/pages
- Componentes reutilizáveis em src/components
- API centralizada em apiClient.js
- Sempre tratar loading, erro e vazio

## O que já existe

- Ingestão de eventos
- Rule Engine
- Decision Engine
- Case Management
- Dashboard (em evolução)
- Seed de dados
- Testes automatizados

## Próximos passos esperados

- Melhorar Dashboard (gráficos)
- Melhorar filtros
- Melhorar UX
- Evoluir para modo síncrono (futuro)

## Como pensar ao gerar código

Sempre considerar:

1. Isso é consultivo ou bloqueante?
2. Isso impacta o SaaS externo?
3. Isso precisa de auditoria?
4. Isso precisa aparecer no dashboard?
