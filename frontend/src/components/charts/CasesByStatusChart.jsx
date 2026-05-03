import React from 'react'
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from 'recharts'

const COLORS = ['#38bdf8', '#f97316', '#10b981', '#ef4444', '#8b5cf6', '#facc15']

export const CasesByStatusChart = ({ data }) => {
  if (!data || data.length === 0) {
    return <div>Nenhum dado disponível para Casos por Status.</div>
  }

  return (
    <div className="chart-card">
      <h3>Casos por Status</h3>
      <ResponsiveContainer width="100%" height={320}>
        <PieChart>
          <Pie data={data} dataKey="total" nameKey="status" outerRadius={110} fill="#2563eb" label />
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
