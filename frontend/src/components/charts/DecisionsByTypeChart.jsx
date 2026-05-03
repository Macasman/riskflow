import React from 'react'
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'

export const DecisionsByTypeChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <div>Nenhum dado disponível para Decisões Consultivas por Tipo.</div>
  }

  return (
    <div className="chart-card">
      <h3>Decisões Consultivas por Tipo</h3>
      <ResponsiveContainer width="100%" height={320}>
        <BarChart data={data} margin={{ top: 16, right: 24, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="decision" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="total" fill="#14b8a6" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
