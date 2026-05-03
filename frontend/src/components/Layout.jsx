import React from 'react'
import { useNavigate, Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import '../styles/layout.css'

export const Header = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <header className="header">
      <div className="header-content">
        <div className="header-title">
          <h1>RiskFlow</h1>
        </div>
        <div className="header-user">
          <span>{user?.full_name}</span>
          <button onClick={handleLogout} className="btn btn-secondary btn-sm">
            Logout
          </button>
        </div>
      </div>
    </header>
  )
}

export const Sidebar = ({ activeRoute }) => {
  const navigate = useNavigate()
  const { user } = useAuth()

  const canManageRules = ['ADMIN', 'RISK_MANAGER'].includes(user?.role)

  const menuItems = [
    { label: 'Alertas Operacionais', route: '/', icon: '📊' },
    { label: 'Eventos Recebidos', route: '/events', icon: '📋' },
    { label: 'Casos de Risco', route: '/cases', icon: '🔍' },
    ...(canManageRules ? [{ label: 'Regras de Risco', route: '/rules', icon: '⚙️' }] : []),
  ]

  return (
    <aside className="sidebar">
      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <button
            key={item.route}
            className={`nav-item ${activeRoute === item.route ? 'active' : ''}`}
            onClick={() => navigate(item.route)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </button>
        ))}
      </nav>
    </aside>
  )
}

export const Layout = ({ children, activeRoute = '/' }) => {
  const { loading } = useAuth()

  if (loading) {
    return <div className="loading-screen">Carregando...</div>
  }

  return (
    <div className="layout">
      <Header />
      <div className="layout-main">
        <Sidebar activeRoute={activeRoute} />
        <main className="layout-content">{children}</main>
      </div>
    </div>
  )
}

export const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth()

  if (loading) {
    return <div className="loading-screen">Carregando...</div>
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return children
}
