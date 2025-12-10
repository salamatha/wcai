// Simple fetch-based API client (no axios dependency)
const API_BASE = '/api'

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`
  const token = localStorage.getItem('authToken')
  
  const config = {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers,
    },
  }

  // Stringify body if it's an object
  if (config.body && typeof config.body === 'object') {
    config.body = JSON.stringify(config.body)
  }

  try {
    // Log the request (safely - options.body is the original, before stringification)
    if (options.body) {
      if (typeof options.body === 'object') {
        console.log(`API ${options.method || 'GET'} ${url}`, options.body)
      } else {
        try {
          console.log(`API ${options.method || 'GET'} ${url}`, JSON.parse(options.body))
        } catch {
          console.log(`API ${options.method || 'GET'} ${url}`, options.body)
        }
      }
    } else {
      console.log(`API ${options.method || 'GET'} ${url}`)
    }
    
    const response = await fetch(url, config)
    
    if (response.status === 401) {
      localStorage.removeItem('authToken')
      window.location.href = '/login'
      return Promise.reject(new Error('Unauthorized'))
    }

    let data
    try {
      const text = await response.text()
      data = text ? JSON.parse(text) : {}
    } catch (parseError) {
      console.error('Failed to parse response:', parseError)
      data = {}
    }
    
    if (!response.ok) {
      console.error(`API error ${response.status}:`, data)
      return Promise.reject({ response: { data, status: response.status } })
    }

    console.log('API success:', data)
    return { data }
  } catch (error) {
    console.error('API request failed:', error)
    return Promise.reject(error)
  }
}

const api = {
  get: (endpoint) => request(endpoint, { method: 'GET' }),
  post: (endpoint, body) => request(endpoint, { method: 'POST', body }),
  put: (endpoint, body) => request(endpoint, { method: 'PUT', body }),
  delete: (endpoint) => request(endpoint, { method: 'DELETE' }),
}

export { api }
