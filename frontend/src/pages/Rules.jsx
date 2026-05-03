import React, { useState, useEffect } from 'react'
import { Layout } from '../components/Layout'
import { DataTable, Button, Input, Select, Spinner, Alert, Card } from '../components/UI'
import { rulesApi } from '../api/apiClient'
import { useAuth } from '../context/AuthContext'

export const Rules = () => {
  const { token } = useAuth()
  const [rules, setRules] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingRule, setEditingRule] = useState(null)
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    event_type: '',
    condition_field: '',
    operator: '',
    condition_value: '',
    risk_points: 0,
    action: '',
  })

  useEffect(() => {
    fetchRules()
  }, [token])

  const fetchRules = async () => {
    try {
      setLoading(true)
      const data = await rulesApi.list({}, token)
      setRules(data.rules || [])
    } catch (err) {
      setError('Falha ao carregar regras')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (editingRule) {
        await rulesApi.update(editingRule.id, formData, token)
      } else {
        await rulesApi.create(formData, token)
      }
      setShowForm(false)
      setEditingRule(null)
      setFormData({
        name: '',
        description: '',
        event_type: '',
        condition_field: '',
        operator: '',
        condition_value: '',
        risk_points: 0,
        action: '',
      })
      await fetchRules()
    } catch (err) {
      setError('Falha ao salvar regra')
    }
  }

  const handleDelete = async (ruleId) => {
    if (confirm('Tem certeza?')) {
      try {
        await rulesApi.delete(ruleId, token)
        await fetchRules()
      } catch (err) {
        setError('Falha ao deletar regra')
      }
    }
  }

  const columns = [
    { key: 'name', label: 'Nome' },
    { key: 'event_type', label: 'Tipo de Evento' },
    { key: 'risk_points', label: 'Pontos de Risco' },
    { key: 'action', label: 'Ação' },
    { key: 'is_active', label: 'Ativo' },
  ]

  if (loading) return <Spinner />

  return (
    <Layout activeRoute="/rules">
      <div className="page-container">
        <h1>Regras de Risco</h1>

        {error && <Alert type="error" message={error} onClose={() => setError('')} />}

        <Button onClick={() => setShowForm(!showForm)} variant="primary">
          {showForm ? 'Cancelar' : 'Nova Regra'}
        </Button>

        {showForm && (
          <Card title={editingRule ? 'Editar Regra' : 'Nova Regra'}>
            <form onSubmit={handleSubmit}>
              <Input
                label="Nome"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                required
              />
              <Input
                label="Descrição"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              />
              <Select
                label="Tipo de Evento"
                options={[
                  { value: 'PIX_OUT', label: 'PIX_OUT' },
                  { value: 'PIX_IN', label: 'PIX_IN' },
                  { value: 'TRANSFER', label: 'TRANSFER' },
                ]}
                value={formData.event_type}
                onChange={(e) => setFormData({ ...formData, event_type: e.target.value })}
                required
              />
              <Input
                label="Campo da Condição"
                value={formData.condition_field}
                onChange={(e) => setFormData({ ...formData, condition_field: e.target.value })}
              />
              <Select
                label="Operador"
                options={[
                  { value: 'EQUALS', label: 'Igual' },
                  { value: 'NOT_EQUALS', label: 'Diferente' },
                  { value: 'GREATER_THAN', label: 'Maior que' },
                  { value: 'LESS_THAN', label: 'Menor que' },
                  { value: 'CONTAINS', label: 'Contém' },
                ]}
                value={formData.operator}
                onChange={(e) => setFormData({ ...formData, operator: e.target.value })}
              />
              <Input
                label="Valor da Condição"
                value={formData.condition_value}
                onChange={(e) => setFormData({ ...formData, condition_value: e.target.value })}
              />
              <Input
                label="Pontos de Risco"
                type="number"
                value={formData.risk_points}
                onChange={(e) => setFormData({ ...formData, risk_points: parseInt(e.target.value) })}
                required
              />
              <Select
                label="Ação"
                options={[
                  { value: 'APPROVE', label: 'Aprovar' },
                  { value: 'MONITOR', label: 'Monitorar' },
                  { value: 'STEP_UP', label: 'Escalar (recomendado)' },
                  { value: 'HOLD_TRANSACTION', label: 'Reter Transação (recomendado)' },
                  { value: 'BLOCK_ACCOUNT', label: 'Bloquear Conta (recomendado)' },
                  { value: 'MANUAL_REVIEW', label: 'Análise Manual' },
                  { value: 'DENY', label: 'Negar (recomendado)' },
                ]}
                value={formData.action}
                onChange={(e) => setFormData({ ...formData, action: e.target.value })}
                required
              />
              <Button type="submit">
                {editingRule ? 'Atualizar' : 'Criar'} Regra
              </Button>
            </form>
          </Card>
        )}

        <DataTable columns={columns} data={rules} />
      </div>
    </Layout>
  )
}
