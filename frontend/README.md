# RiskFlow Frontend

Interface React + Vite para a plataforma antifraude RiskFlow.

## Requisitos

- Node.js 16+
- npm ou yarn

## Setup

### 1. Instalar dependências

```bash
npm install
```

### 2. Configurar variáveis de ambiente (opcional)

O frontend por padrão conecta em `http://localhost:8000` para a API.

Para modificar, edite `src/api/apiClient.js`:

```javascript
const API_BASE = 'http://seu-backend:8000/api'
```

### 3. Iniciar servidor de desenvolvimento

```bash
npm run dev
```

O frontend estará disponível em `http://localhost:5173`

### 4. Build para produção

```bash
npm run build
```

Os arquivos compilados estarão em `dist/`

## Estrutura do Projeto

```
frontend/
├── src/
│   ├── api/
│   │   └── apiClient.js      # Integração com API
│   ├── components/
│   │   ├── Layout.jsx        # Header, Sidebar, ProtectedRoute
│   │   └── UI.jsx            # Componentes reutilizáveis
│   ├── context/
│   │   └── AuthContext.jsx   # Contexto de autenticação
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── Dashboard.jsx
│   │   ├── Events.jsx
│   │   ├── Cases.jsx
│   │   └── Rules.jsx
│   ├── styles/
│   │   ├── global.css        # Estilos globais
│   │   ├── layout.css        # Layout e sidebar
│   │   ├── auth.css          # Página de login
│   │   ├── dashboard.css     # Dashboard
│   │   └── components.css    # Componentes
│   ├── App.jsx               # Roteamento principal
│   └── main.jsx              # Entrada da aplicação
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## Páginas

### Login
- E-mail e senha
- Redirecionamento automático ao autenticar

### Dashboard
- Cards com estatísticas (total de eventos, alto risco, casos abertos, etc.)
- Visualização de gráficos (em desenvolvimento)

### Eventos
- Tabela de eventos com filtros
- Detalhe do evento ao clicar em uma linha
- Informações completas do evento e regras acionadas

### Casos
- Lista de casos com filtros por status
- Atribuição de caso ao analista
- Fechamento de caso com decisão
- Visualização de detalhes

### Regras
- CRUD de regras de risco
- Criar, editar, deletar regras
- Filtro por tipo de evento

## Componentes Reutilizáveis

- `Button` - Botões em diferentes variantes e tamanhos
- `Input` - Campo de entrada com label e validação
- `Select` - Dropdown com opções
- `Card` - Container com título
- `Badge` - Rótulo para status/risco
- `DataTable` - Tabela com dados
- `StatCard` - Card de estatística
- `Alert` - Mensagens de erro/sucesso
- `Spinner` - Indicador de carregamento

## Autenticação

O contexto `AuthContext` gerencia:
- Login/logout
- Token JWT
- Dados do usuário
- Estado de autenticação

Rotas protegidas automaticamente redirecionam para login se não autenticado.

## API Integration

Todas as chamadas à API passam por `apiClient.js`:

```javascript
const data = await eventsApi.list(skip, limit, token)
const response = await rulesApi.create(ruleData, token)
```

## Desenvolvimento

Para adicionar uma nova página:

1. Criar arquivo em `src/pages/NovaPagina.jsx`
2. Importar `Layout` e componentes necessários
3. Envolver com `ProtectedRoute` em `App.jsx`
4. Adicionar ao menu em `components/Layout.jsx`

Para adicionar novo componente UI:

1. Adicionar a `src/components/UI.jsx`
2. Importar quando necessário

## Build e Deploy

```bash
# Build
npm run build

# Servir localmente (produção)
npm run preview
```

Os arquivos em `dist/` podem ser servidos por qualquer servidor HTTP (nginx, Apache, etc.)

## Troubleshooting

### CORS errors
Verifique que a URL da API em `apiClient.js` está correta e que o backend permite CORS.

### 404 em rotas
Certifique-se de configurar o servidor web para servir `index.html` em rotas não encontradas (SPA routing).

## Autores

RiskFlow Team - 2026
