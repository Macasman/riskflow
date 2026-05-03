import React, { useState, useEffect } from 'react'
import { Layout } from '../components/Layout'
import { DataTable, Button, Spinner, Alert, Card, Input, Select, Badge } from '../components/UI'
import { casesApi } from '../api/apiClient'
import { useAuth } from '../context/AuthContext'

export const Cases = () => {
  const { token } = useAuth()
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedCase, setSelectedCase] = useState(null)
  const [filters, setFilters] = useState({ status: '' })

  useEffect(() => {
    fetchCases()
  }, [token, filters])

  const fetchCases = async () => {
    try {
      setLoading(true)
      const filterParams = filters.status ? { status: filters.status } : {}
      const data = await casesApi.list(filterParams, token)
      setCases(data.cases || [])
    } catch (err) {
      setError('Falha ao carregar casos')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleAssignCase = async (caseId) => {
    try {
      await casesApi.assign(caseId, token)
      setError('')
      await fetchCases()
    } catch (err) {
      setError('Falha ao atribuir caso')
    }
  }

  const handleCloseCase = async (caseId) => {
    const decision = prompt('Decisão (APPROVED/BLOCKED/FALSE_POSITIVE/FRAUD_CONFIRMED):')
    if (!decision) return

    try {
      await casesApi.close(caseId, decision, '', token)
      setError('')
      await fetchCases()
    } catch (err) {
      setError('Falha ao fechar caso')
    }
  }

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'account_id', label: 'Conta' },
    { key: 'customer_document', label: 'Documento' },
    { key: 'risk_score', label: 'Score' },
    { key: 'risk_level', label: 'Risco' },
    { key: 'status', label: 'Status' },
  ]

  if (loading) return <Spinner />

  return (
    <Layout activeRoute="/cases">
      <div className="page-container">
        <h1>Casos de Risco</h1>

        {error && <Alert type="error" message={error} onClose={() => setError('')} />}

        <div className="filters">
          <Select
            label="Status"
            options={[
              { value: '', label: 'Todos' },
              { value: 'OPEN', label: 'Abertos' },
              { value: 'IN_REVIEW', label: 'Em Análise' },
              { value: 'CLOSED', label: 'Fechados' },
            ]}
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          />
        </div>

        {selectedCase && (
          <Card title="Detalhes do Caso de Risco">
            <div className="detail-view">
              <div className="detail-row">
                <strong>ID:</strong> {selectedCase.id}
              </div>
              <div className="detail-row">
                <strong>Conta:</strong> {selectedCase.account_id}
              </div>
              <div className="detail-row">
                <strong>Risco:</strong> <Badge variant={selectedCase.risk_level.toLowerCase()}>{selectedCase.risk_level}</Badge>
              </div>
              <div className="detail-row">
                <strong>Status:</strong> {selectedCase.status}
              </div>
              <div className="button-group">
                <Button onClick={() => handleAssignCase(selectedCase.id)} size="sm">
                  Atribuir a Mim
                </Button>
                <Button onClick={() => handleCloseCase(selectedCase.id)} size="sm" variant="success">
                  Fechar Caso
                </Button>
                <Button onClick={() => setSelectedCase(null)} size="sm" variant="secondary">
                  Fechar
                </Button>
              </div>
            </div>
          </Card>
        )}

        <DataTable
          columns={columns}
          data={cases}
          onRowClick={(caseItem) => setSelectedCase(caseItem)}
        />
      </div>
    </Layout>
  )
}
