import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function Layout() {
  const { user, logout } = useAuth()
  const location = useLocation()

  const isActive = (path) => location.pathname === path

  return (
    <div>
      <div className="header">
        <h1>WhatsApp Gateway Admin</h1>
        <div className="header-actions">
          <span>{user?.email}</span>
          <button className="btn btn-secondary" onClick={logout}>
            Logout
          </button>
        </div>
      </div>
      <nav style={{ background: 'white', padding: '10px 20px', borderBottom: '1px solid #ddd' }}>
        <Link
          to="/channels"
          style={{
            marginRight: '20px',
            textDecoration: 'none',
            color: isActive('/channels') ? '#667eea' : '#333',
            fontWeight: isActive('/channels') ? '600' : 'normal',
          }}
        >
          Channels
        </Link>
        <Link
          to="/flows"
          style={{
            marginRight: '20px',
            textDecoration: 'none',
            color: isActive('/flows') ? '#667eea' : '#333',
            fontWeight: isActive('/flows') ? '600' : 'normal',
          }}
        >
          Flows
        </Link>
        <Link
          to="/mappings"
          style={{
            textDecoration: 'none',
            color: isActive('/mappings') ? '#667eea' : '#333',
            fontWeight: isActive('/mappings') ? '600' : 'normal',
          }}
        >
          Mappings
        </Link>
      </nav>
      <div className="container">
        <Outlet />
      </div>
    </div>
  )
}

