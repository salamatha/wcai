import { createContext, useContext, useState, useEffect } from 'react'
import { api } from '../utils/api'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [loading, setLoading] = useState(true)
  const [user, setUser] = useState(null)

  useEffect(() => {
    // Check if user is already logged in
    const token = localStorage.getItem('authToken')
    if (token) {
      setIsAuthenticated(true)
      // Try to get user info
      api.get('/auth/me')
        .then(response => {
          setUser(response.data)
        })
        .catch(() => {
          // Token invalid, clear it
          localStorage.removeItem('authToken')
          setIsAuthenticated(false)
        })
        .finally(() => {
          setLoading(false)
        })
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (email, password) => {
    try {
      console.log('Attempting login...')
      const response = await api.post('/auth/login', { email, password })
      console.log('Login response:', response)
      
      if (!response || !response.data) {
        throw new Error('Invalid response from server')
      }
      
      const { access_token, user } = response.data
      
      if (!access_token) {
        throw new Error('No access token received')
      }
      
      localStorage.setItem('authToken', access_token)
      setUser(user)
      setIsAuthenticated(true)
      console.log('Login successful')
      return { success: true }
    } catch (error) {
      console.error('Login error:', error)
      const errorMessage = error.response?.data?.detail || error.message || 'Login failed'
      return {
        success: false,
        error: errorMessage
      }
    }
  }

  const logout = () => {
    localStorage.removeItem('authToken')
    setIsAuthenticated(false)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, loading, user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}

