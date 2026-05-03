import React, { useState, useEffect } from 'react'
import { Layout } from '../components/Layout'
import { DataTable, Button, Input, Select, Spinner, Alert, Card } from '../components/UI'
import { eventsApi } from '../api/apiClient'
import { useAuth } from '../context/AuthContext'

export const Events = () => {
  const { token } = useAuth()
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedEvent, setSelectedEvent] = useState(null)

  useEffect(() => {
    fetchEvents()
  }, [token])

  const fetchEvents = async () => {
    try {
      setLoading(true)
      const data = await eventsApi.list(0, 100, token)
      setEvents(data.events || [])
    } catch (err) {
      setError('Falha ao carregar eventos')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    { key: 'created_at', label: 'Data' },
    { key: 'event_type', label: 'Tipo' },
    { key: 'account_id', label: 'Conta' },
    { key: 'customer_document', label: 'Documento' },
    { key: 'amount', label: 'Valor' },
  ]

  if (loading) return <Spinner />
  if (error) return <Alert type="error" message={error} />

  return (
    <Layout activeRoute="/events">
      <div className="page-container">
        <h1>Eventos Recebidos</h1>

        {selectedEvent && (
          <Card title="Detalhes do Evento Recebido">
            <div className="detail-view">
              <div className="detail-row">
                <strong>ID:</strong> {selectedEvent.id}
              </div>
              <div className="detail-row">
                <strong>Tipo:</strong> {selectedEvent.event_type}
              </div>
              <div className="detail-row">
                <strong>Conta:</strong> {selectedEvent.account_id}
              </div>
              <div className="detail-row">
                <strong>Documento:</strong> {selectedEvent.customer_document}
              </div>
              <div className="detail-row">
                <strong>Valor:</strong> R$ {selectedEvent.amount?.toFixed(2)}
              </div>
              <Button onClick={() => setSelectedEvent(null)} size="sm">
                Fechar
              </Button>
            </div>
          </Card>
        )}

        <DataTable
          columns={columns}
          data={events}
          onRowClick={(event) => setSelectedEvent(event)}
        />
      </div>
    </Layout>
  )
}
