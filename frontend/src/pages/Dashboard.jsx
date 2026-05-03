import React, { useState, useEffect } from 'react'
import { Layout } from '../components/Layout'
import { StatCard, Spinner, Alert, Button } from '../components/UI'
import { dashboardApi, demoAdminApi } from '../api/apiClient'
import { useAuth } from '../context/AuthContext'
import { EventsByTypeChart } from '../components/charts/EventsByTypeChart'
import { CasesByStatusChart } from '../components/charts/CasesByStatusChart'
import { RiskLevelChart } from '../components/charts/RiskLevelChart'
import { EventsByDayChart } from '../components/charts/EventsByDayChart'
import { DecisionsByTypeChart } from '../components/charts/DecisionsByTypeChart'
import '../styles/dashboard.css'

export const Dashboard = () => {
  const { token, user, loading: authLoading } = useAuth()
  const [summary, setSummary] = useState(null)
  const [charts, setCharts] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [seeding, setSeeding] = useState(false)

  useEffect(() => {
    if (token && user) {
      fetchDashboardData()
    }
  }, [token, user])

  const fetchDashboardData = async () => {
    if (!token || !user) {
      return
    }

    try {
      setLoading(true)
      setError('')
      const [summaryData, chartData] = await Promise.all([
        dashboardApi.getSummary(token),
        dashboardApi.getCharts(token),
      ])
      setSummary(summaryData)
      setCharts(chartData)
    } catch (err) {
      setError(err?.message || 'Falha ao carregar dashboard')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSeedDemo = async () => {
    if (!token) {
      setError('Usuário não autenticado')
      return
    }

    try {
      setSeeding(true)
      setError('')
      const result = await demoAdminApi.seed(token)
      if (result.status === 'success') {
        setMessage(result.message)
        fetchDashboardData()
      } else {
        setError('Falha ao gerar dados demo')
      }
    } catch (err) {
      setError(err?.message || 'Falha ao gerar dados demo')
      console.error(err)
    } finally {
      setSeeding(false)
    }
  }

  const handleClearDemo = async () => {
    if (!token) {
      setError('Usuário não autenticado')
      return
    }

    try {
      setSeeding(true)
      setError('')
      const result = await demoAdminApi.clear(token)
      if (result.status === 'success') {
        setMessage(result.message)
        fetchDashboardData()
      } else {
        setError('Falha ao limpar dados demo')
      }
    } catch (err) {
      setError(err?.message || 'Falha ao limpar dados demo')
      console.error(err)
    } finally {
      setSeeding(false)
    }
  }

  if (authLoading) {
    return (
      <Layout activeRoute="/">
        <div className="dashboard-loading">
          <Spinner />
        </div>
      </Layout>
    )
  }

  if (!token || !user) {
    return (
      <Layout activeRoute="/">
        <div className="dashboard-empty">
          <Alert type="warning">
            Faça login para acessar o dashboard e os dados demo.
          </Alert>
        </div>
      </Layout>
    )
  }

  if (loading) return <Spinner />

  const isEmptyData = !summary || !charts || Object.values(summary).every((value) => value === 0)

  return (
    <Layout activeRoute="/">
      <div className="dashboard">
        <div className="dashboard-header">
          <div>
            <h1>Alertas Operacionais</h1>
            <p>Modo consultivo: recomendações exibidas como sugestões, não bloqueios efetivos.</p>
          </div>
          {user?.role === 'ADMIN' && (
            <div className="dashboard-actions">
              <Button onClick={handleSeedDemo} disabled={seeding} variant="primary">
                {seeding ? 'Gerando dados demo...' : 'Gerar dados demo'}
              </Button>
              <Button onClick={handleClearDemo} disabled={seeding} variant="secondary">
                Limpar dados demo
              </Button>
            </div>
          )}
        </div>

        {error && <Alert type="error" message={error} onClose={() => setError('')} />}
        {message && <Alert type="success" message={message} onClose={() => setMessage('')} />}

        {isEmptyData ? (
          <div className="dashboard-empty">
            <h2>Nenhum dado disponível.</h2>
            <p>Gere dados demo para visualizar o dashboard com gráficos reais.</p>
          </div>
        ) : (
          <>
            <div className="stats-grid">
              <StatCard label="Eventos Recebidos" value={summary?.events_received || 0} bgColor="#3498db" />
              <StatCard label="Decisões Consultivas" value={summary?.consultive_decisions || 0} bgColor="#e74c3c" />
              <StatCard label="Casos de Risco" value={summary?.risk_cases || 0} bgColor="#f39c12" />
              <StatCard label="Recomendações Críticas" value={summary?.critical_recommendations || 0} bgColor="#8e44ad" />
            </div>

            <div className="charts-section">
              <EventsByTypeChart data={charts?.events_by_type || []} />
              <CasesByStatusChart data={charts?.cases_by_status || []} />
              <RiskLevelChart data={charts?.risk_level_distribution || []} />
              <EventsByDayChart data={charts?.events_by_day || []} />
              <DecisionsByTypeChart data={charts?.decisions_by_type || []} />
            </div>
          </>
        )}
      </div>
    </Layout>
  )
}
