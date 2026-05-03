import { describe, it, expect, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { Dashboard } from '../pages/Dashboard'
import { AuthProvider } from '../context/AuthContext'

// Mock react-router-dom
vi.mock('react-router-dom', () => ({
  useNavigate: () => vi.fn(),
  Link: ({ children, ...props }) => <a {...props}>{children}</a>,
}))

// Mock the chart components
vi.mock('../components/charts/EventsByTypeChart', () => ({
  EventsByTypeChart: ({ data }) => <div data-testid="events-by-type-chart">EventsByTypeChart with {data.length} items</div>,
}))

vi.mock('../components/charts/CasesByStatusChart', () => ({
  CasesByStatusChart: ({ data }) => <div data-testid="cases-by-status-chart">CasesByStatusChart with {data.length} items</div>,
}))

vi.mock('../components/charts/RiskLevelChart', () => ({
  RiskLevelChart: ({ data }) => <div data-testid="risk-level-chart">RiskLevelChart with {data.length} items</div>,
}))

vi.mock('../components/charts/EventsByDayChart', () => ({
  EventsByDayChart: ({ data }) => <div data-testid="events-by-day-chart">EventsByDayChart with {data.length} items</div>,
}))

vi.mock('../components/charts/DecisionsByTypeChart', () => ({
  DecisionsByTypeChart: ({ data }) => <div data-testid="decisions-by-type-chart">DecisionsByTypeChart with {data.length} items</div>,
}))

describe('Dashboard', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.setItem('token', 'mock-token')

    global.fetch = vi.fn((url) => {
      const jsonResponse = (payload) => Promise.resolve({
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: () => Promise.resolve(payload),
      })

      if (typeof url === 'string' && url.includes('/api/auth/me')) {
        return jsonResponse({
          id: 'mock-user-id',
          email: 'admin@riskflow.com',
          full_name: 'Admin User',
          role: 'ADMIN',
          is_active: true,
        })
      }

      if (typeof url === 'string' && url.includes('/dashboard/summary')) {
        return jsonResponse({
          events_received: 150,
          consultive_decisions: 150,
          risk_cases: 40,
          critical_recommendations: 18,
          high_risk_events: 35,
          medium_risk_events: 50,
          low_risk_events: 65,
          open_cases: 12,
          fraud_confirmed: 8,
          false_positive: 6,
        })
      }

      if (typeof url === 'string' && url.includes('/dashboard/charts')) {
        return jsonResponse({
          events_by_type: [
            { type: 'PIX_OUT', total: 45 },
            { type: 'LOGIN_ATTEMPT', total: 35 },
          ],
          cases_by_status: [
            { status: 'OPEN', total: 12 },
            { status: 'IN_REVIEW', total: 8 },
          ],
          risk_level_distribution: [
            { level: 'LOW', total: 65 },
            { level: 'MEDIUM', total: 50 },
          ],
          events_by_day: [
            { date: '2026-05-01', total: 10 },
            { date: '2026-05-02', total: 12 },
          ],
          decisions_by_type: [
            { decision: 'APPROVE', total: 60 },
            { decision: 'MONITOR', total: 30 },
          ],
        })
      }

      return Promise.reject(new Error(`Unhandled fetch: ${url}`))
    })
  })

  it('renders dashboard with real charts when data is available', async () => {
    render(
      <AuthProvider>
        <Dashboard />
      </AuthProvider>
    )

    expect(await screen.findByTestId('events-by-type-chart')).toBeInTheDocument()

    // Check if charts are rendered
    expect(screen.getByTestId('events-by-type-chart')).toBeInTheDocument()
    expect(screen.getByTestId('cases-by-status-chart')).toBeInTheDocument()
    expect(screen.getByTestId('risk-level-chart')).toBeInTheDocument()
    expect(screen.getByTestId('events-by-day-chart')).toBeInTheDocument()
    expect(screen.getByTestId('decisions-by-type-chart')).toBeInTheDocument()

    // Check if stat cards are rendered
    expect(screen.getAllByText('Eventos Recebidos')).toHaveLength(2) // One in nav, one in stat card
    expect(screen.getAllByText('Casos de Risco')).toHaveLength(2) // One in nav, one in stat card
    expect(screen.getByText('Decisões Consultivas')).toBeInTheDocument()
    expect(screen.getByText('Recomendações Críticas')).toBeInTheDocument()
  })

  it('shows empty state when no data is available', async () => {
    global.fetch = vi.fn((url) => {
      const jsonResponse = (payload) => Promise.resolve({
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: () => Promise.resolve(payload),
      })

      if (typeof url === 'string' && url.includes('/api/auth/me')) {
        return jsonResponse({
          id: 'mock-user-id',
          email: 'admin@riskflow.com',
          full_name: 'Admin User',
          role: 'ADMIN',
          is_active: true,
        })
      }

      if (typeof url === 'string' && url.includes('/dashboard/summary')) {
        return jsonResponse({
          events_received: 0,
          consultive_decisions: 0,
          risk_cases: 0,
          critical_recommendations: 0,
          high_risk_events: 0,
          medium_risk_events: 0,
          low_risk_events: 0,
          open_cases: 0,
          fraud_confirmed: 0,
          false_positive: 0,
        })
      }

      if (typeof url === 'string' && url.includes('/dashboard/charts')) {
        return jsonResponse({
          events_by_type: [],
          cases_by_status: [],
          risk_level_distribution: [],
          events_by_day: [],
          decisions_by_type: [],
        })
      }

      return Promise.reject(new Error(`Unhandled fetch: ${url}`))
    })

    render(
      <AuthProvider>
        <Dashboard />
      </AuthProvider>
    )

    expect(await screen.findByText('Nenhum dado disponível.')).toBeInTheDocument()
    expect(screen.getByText('Gere dados demo para visualizar o dashboard com gráficos reais.')).toBeInTheDocument()
  })

  it('shows admin buttons for admin users', async () => {
    render(
      <AuthProvider>
        <Dashboard />
      </AuthProvider>
    )

    await waitFor(() => expect(screen.getByText('Gerar dados demo')).toBeInTheDocument())

    expect(screen.getByText('Gerar dados demo')).toBeInTheDocument()
    expect(screen.getByText('Limpar dados demo')).toBeInTheDocument()
  })
})
