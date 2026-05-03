import React from 'react'
import '../styles/components.css'

export const StatCard = ({ label, value, bgColor = '#3498db' }) => (
  <div className="stat-card" style={{ borderLeftColor: bgColor }}>
    <div className="stat-label">{label}</div>
    <div className="stat-value">{value}</div>
  </div>
)

export const DataTable = ({ columns, data, onRowClick }) => (
  <div className="table-container">
    <table className="data-table">
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col.key}>{col.label}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data && data.length > 0 ? (
          data.map((row, idx) => (
            <tr
              key={idx}
              onClick={() => onRowClick?.(row)}
              style={{ cursor: onRowClick ? 'pointer' : 'default' }}
            >
              {columns.map((col) => (
                <td key={col.key}>{row[col.key]}</td>
              ))}
            </tr>
          ))
        ) : (
          <tr>
            <td colSpan={columns.length} style={{ textAlign: 'center' }}>
              Nenhum dado disponível
            </td>
          </tr>
        )}
      </tbody>
    </table>
  </div>
)

export const Button = ({ children, variant = 'primary', size = 'md', ...props }) => (
  <button className={`btn btn-${variant} btn-${size}`} {...props}>
    {children}
  </button>
)

export const Input = ({ label, error, ...props }) => (
  <div className="input-group">
    {label && <label>{label}</label>}
    <input className={error ? 'input error' : 'input'} {...props} />
    {error && <span className="error-message">{error}</span>}
  </div>
)

export const Select = ({ label, options, error, ...props }) => (
  <div className="input-group">
    {label && <label>{label}</label>}
    <select className={error ? 'input error' : 'input'} {...props}>
      <option value="">Selecione uma opção</option>
      {options.map((opt) => (
        <option key={opt.value} value={opt.value}>
          {opt.label}
        </option>
      ))}
    </select>
    {error && <span className="error-message">{error}</span>}
  </div>
)

export const Card = ({ title, children }) => (
  <div className="card">
    {title && <div className="card-title">{title}</div>}
    <div className="card-content">{children}</div>
  </div>
)

export const Badge = ({ children, variant = 'info' }) => (
  <span className={`badge badge-${variant}`}>{children}</span>
)

export const Spinner = () => (
  <div className="spinner">
    <div className="spinner-ring"></div>
  </div>
)

export const Alert = ({ type, message, onClose }) => (
  <div className={`alert alert-${type}`}>
    <div className="alert-message">{message}</div>
    {onClose && (
      <button className="alert-close" onClick={onClose}>
        ×
      </button>
    )}
  </div>
)
