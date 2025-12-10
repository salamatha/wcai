import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login, isAuthenticated, loading: authLoading } = useAuth()
  const navigate = useNavigate()

  // Redirect if already authenticated
  useEffect(() => {
    if (!authLoading && isAuthenticated) {
      navigate('/channels', { replace: true })
    }
  }, [isAuthenticated, authLoading, navigate])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      console.log('Submitting login form for:', email)
      const result = await login(email, password)
      console.log('Login result:', result)
      
      if (result && result.success) {
        console.log('Login successful, navigating to /channels')
        // Don't set loading to false here - let the redirect happen
        // The useEffect will handle navigation when isAuthenticated becomes true
        navigate('/channels', { replace: true })
      } else {
        const errorMsg = result?.error || 'Login failed. Please check your credentials.'
        console.error('Login failed:', errorMsg)
        setError(errorMsg)
        setLoading(false)
      }
    } catch (err) {
      console.error('Login form error:', err)
      setError(err.message || 'An unexpected error occurred. Please try again.')
      setLoading(false)
    }
  }

  // Show loading while checking auth
  if (authLoading) {
    return (
      <div className="login-container">
        <p>Loading...</p>
      </div>
    )
  }

  return (
    <div className="login-container">
      <h1>WhatsApp Gateway</h1>
      <p>Admin Login</p>
      {error && <div className="error">{error}</div>}
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            placeholder="admin@example.com"
          />
        </div>
        <div className="form-group">
          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            placeholder="Enter password"
          />
        </div>
        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Logging in...' : 'Login'}
          </button>
        </div>
      </form>
    </div>
  )
}

