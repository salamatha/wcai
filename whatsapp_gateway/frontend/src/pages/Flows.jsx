import { useState, useEffect } from 'react'
import { api } from '../utils/api'

export default function Flows() {
  const [flows, setFlows] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [editingFlow, setEditingFlow] = useState(null)
  const [formData, setFormData] = useState({
    name: '',
    langflow_base_url: 'http://localhost:7860',
    langflow_flow_id: '',
    description: '',
    is_active: true,
  })

  useEffect(() => {
    loadFlows()
  }, [])

  const loadFlows = async () => {
    try {
      const response = await api.get('/flows')
      setFlows(response.data)
    } catch (error) {
      console.error('Error loading flows:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (editingFlow) {
        await api.put(`/flows/${editingFlow.id}`, formData)
      } else {
        await api.post('/flows', formData)
      }
      setShowModal(false)
      setEditingFlow(null)
      setFormData({
        name: '',
        langflow_base_url: 'http://localhost:7860',
        langflow_flow_id: '',
        description: '',
        is_active: true,
      })
      loadFlows()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error saving flow')
    }
  }

  const handleEdit = (flow) => {
    setEditingFlow(flow)
    setFormData({
      name: flow.name,
      langflow_base_url: flow.langflow_base_url,
      langflow_flow_id: flow.langflow_flow_id,
      description: flow.description || '',
      is_active: flow.is_active,
    })
    setShowModal(true)
  }

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this flow?')) return
    try {
      await api.delete(`/flows/${id}`)
      loadFlows()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error deleting flow')
    }
  }

  const openModal = () => {
    setEditingFlow(null)
    setFormData({
      name: '',
      langflow_base_url: 'http://localhost:7860',
      langflow_flow_id: '',
      description: '',
      is_active: true,
    })
    setShowModal(true)
  }

  if (loading) return <div>Loading...</div>

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>Flows</h2>
        <button className="btn btn-primary" onClick={openModal}>
          + Add Flow
        </button>
      </div>

      {flows.length === 0 ? (
        <div className="empty-state">
          No flows configured. Click "Add Flow" to create one.
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Langflow Flow ID</th>
              <th>Base URL</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {flows.map((flow) => (
              <tr key={flow.id}>
                <td>{flow.name}</td>
                <td><code>{flow.langflow_flow_id}</code></td>
                <td><code>{flow.langflow_base_url}</code></td>
                <td>
                  <span className={`badge ${flow.is_active ? 'badge-active' : 'badge-inactive'}`}>
                    {flow.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td>
                  <button className="btn btn-secondary" onClick={() => handleEdit(flow)} style={{ marginRight: '10px' }}>
                    Edit
                  </button>
                  <button className="btn btn-danger" onClick={() => handleDelete(flow.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {showModal && (
        <div className="modal">
          <div className="modal-content">
            <div className="modal-header">
              <h3>{editingFlow ? 'Edit Flow' : 'Add Flow'}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>
                ×
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Name</label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Langflow Flow ID</label>
                <input
                  type="text"
                  value={formData.langflow_flow_id}
                  onChange={(e) => setFormData({ ...formData, langflow_flow_id: e.target.value })}
                  required
                  placeholder="e.g., a59431ef-abda-4869-b4be-a5bac294fee9"
                />
              </div>
              <div className="form-group">
                <label>Langflow Base URL</label>
                <input
                  type="text"
                  value={formData.langflow_base_url}
                  onChange={(e) => setFormData({ ...formData, langflow_base_url: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Description</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>
                  <input
                    type="checkbox"
                    checked={formData.is_active}
                    onChange={(e) => setFormData({ ...formData, is_active: e.target.checked })}
                  />
                  {' '}Active
                </label>
              </div>
              <div className="form-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Save
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

