import { useState, useEffect } from 'react'
import { api } from '../utils/api'

export default function Mappings() {
  const [mappings, setMappings] = useState([])
  const [channels, setChannels] = useState([])
  const [flows, setFlows] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [editingMapping, setEditingMapping] = useState(null)
  const [formData, setFormData] = useState({
    channel_id: '',
    flow_id: '',
    trigger_type: 'default',
    trigger_value: '',
    priority: 0,
    is_active: true,
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [mappingsRes, channelsRes, flowsRes] = await Promise.all([
        api.get('/channel-mappings'),
        api.get('/channels'),
        api.get('/flows'),
      ])
      setMappings(mappingsRes.data)
      setChannels(channelsRes.data)
      setFlows(flowsRes.data)
    } catch (error) {
      console.error('Error loading data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const payload = {
        ...formData,
        channel_id: parseInt(formData.channel_id),
        flow_id: parseInt(formData.flow_id),
        priority: parseInt(formData.priority),
        trigger_value: formData.trigger_value || null,
      }
      if (editingMapping) {
        await api.put(`/channel-mappings/${editingMapping.id}`, payload)
      } else {
        await api.post('/channel-mappings', payload)
      }
      setShowModal(false)
      setEditingMapping(null)
      setFormData({
        channel_id: '',
        flow_id: '',
        trigger_type: 'default',
        trigger_value: '',
        priority: 0,
        is_active: true,
      })
      loadData()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error saving mapping')
    }
  }

  const handleEdit = (mapping) => {
    setEditingMapping(mapping)
    setFormData({
      channel_id: mapping.channel_id.toString(),
      flow_id: mapping.flow_id.toString(),
      trigger_type: mapping.trigger_type,
      trigger_value: mapping.trigger_value || '',
      priority: mapping.priority,
      is_active: mapping.is_active,
    })
    setShowModal(true)
  }

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this mapping?')) return
    try {
      await api.delete(`/channel-mappings/${id}`)
      loadData()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error deleting mapping')
    }
  }

  const openModal = () => {
    setEditingMapping(null)
    setFormData({
      channel_id: '',
      flow_id: '',
      trigger_type: 'default',
      trigger_value: '',
      priority: 0,
      is_active: true,
    })
    setShowModal(true)
  }

  if (loading) return <div>Loading...</div>

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>Channel-Flow Mappings</h2>
        <button className="btn btn-primary" onClick={openModal}>
          + Add Mapping
        </button>
      </div>

      {mappings.length === 0 ? (
        <div className="empty-state">
          No mappings configured. Click "Add Mapping" to create one.
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Channel</th>
              <th>Flow</th>
              <th>Trigger Type</th>
              <th>Trigger Value</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {mappings.map((mapping) => (
              <tr key={mapping.id}>
                <td>{mapping.channel?.name || 'N/A'}</td>
                <td>{mapping.flow?.name || 'N/A'}</td>
                <td>{mapping.trigger_type}</td>
                <td>{mapping.trigger_value || '-'}</td>
                <td>{mapping.priority}</td>
                <td>
                  <span className={`badge ${mapping.is_active ? 'badge-active' : 'badge-inactive'}`}>
                    {mapping.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td>
                  <button className="btn btn-secondary" onClick={() => handleEdit(mapping)} style={{ marginRight: '10px' }}>
                    Edit
                  </button>
                  <button className="btn btn-danger" onClick={() => handleDelete(mapping.id)}>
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
              <h3>{editingMapping ? 'Edit Mapping' : 'Add Mapping'}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>
                ×
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Channel</label>
                <select
                  value={formData.channel_id}
                  onChange={(e) => setFormData({ ...formData, channel_id: e.target.value })}
                  required
                >
                  <option value="">Select a channel</option>
                  {channels.map((channel) => (
                    <option key={channel.id} value={channel.id}>
                      {channel.name} ({channel.type})
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Flow</label>
                <select
                  value={formData.flow_id}
                  onChange={(e) => setFormData({ ...formData, flow_id: e.target.value })}
                  required
                >
                  <option value="">Select a flow</option>
                  {flows.map((flow) => (
                    <option key={flow.id} value={flow.id}>
                      {flow.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Trigger Type</label>
                <select
                  value={formData.trigger_type}
                  onChange={(e) => setFormData({ ...formData, trigger_type: e.target.value })}
                  required
                >
                  <option value="default">Default</option>
                </select>
              </div>
              <div className="form-group">
                <label>Trigger Value (optional)</label>
                <input
                  type="text"
                  value={formData.trigger_value}
                  onChange={(e) => setFormData({ ...formData, trigger_value: e.target.value })}
                  placeholder="For keyword/template triggers"
                />
              </div>
              <div className="form-group">
                <label>Priority</label>
                <input
                  type="number"
                  value={formData.priority}
                  onChange={(e) => setFormData({ ...formData, priority: parseInt(e.target.value) || 0 })}
                  min="0"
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

