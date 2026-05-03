import React from 'react'
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from 'recharts'

const COLORS = ['#22c55e', '#f59e0b', '#ef4444', '#7c3aed']

export const RiskLevelChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <div>Nenhum dado disponível para Distribuição por Nível de Risco.</div>
  }

  return (
    <div className="chart-card">
      <h3>Distribuição por Nível de Risco</h3>
      <ResponsiveContainer width="100%" height={320}>
        <PieChart>
          <Pie data={data} dataKey="total" nameKey="level" outerRadius={110} fill="#2563eb" label />
          <Tooltip />
          <Legend />
          {data.map((_, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}
