import { useState, useEffect } from 'react'
import { api } from '../utils/api'

export default function Channels() {
  const [channels, setChannels] = useState([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [editingChannel, setEditingChannel] = useState(null)
  const [formData, setFormData] = useState({
    name: '',
    type: 'whatsapp',
    config: {
      verify_token: '',
      access_token: '',
      phone_number_id: '',
    },
    is_active: true,
  })

  useEffect(() => {
    loadChannels()
  }, [])

  const loadChannels = async () => {
    try {
      const response = await api.get('/channels')
      setChannels(response.data)
    } catch (error) {
      console.error('Error loading channels:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (editingChannel) {
        await api.put(`/channels/${editingChannel.id}`, formData)
      } else {
        await api.post('/channels', formData)
      }
      setShowModal(false)
      setEditingChannel(null)
      setFormData({
        name: '',
        type: 'whatsapp',
        config: {
          verify_token: '',
          access_token: '',
          phone_number_id: '',
        },
        is_active: true,
      })
      loadChannels()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error saving channel')
    }
  }

  const handleEdit = (channel) => {
    setEditingChannel(channel)
    setFormData({
      name: channel.name,
      type: channel.type,
      config: channel.config || {
        verify_token: '',
        access_token: '',
        phone_number_id: '',
      },
      is_active: channel.is_active,
    })
    setShowModal(true)
  }

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this channel?')) return
    try {
      await api.delete(`/channels/${id}`)
      loadChannels()
    } catch (error) {
      alert(error.response?.data?.detail || 'Error deleting channel')
    }
  }

  const openModal = () => {
    setEditingChannel(null)
    setFormData({
      name: '',
      type: 'whatsapp',
      config: {
        verify_token: '',
        access_token: '',
        phone_number_id: '',
      },
      is_active: true,
    })
    setShowModal(true)
  }

  if (loading) return <div>Loading...</div>

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>Channels</h2>
        <button className="btn btn-primary" onClick={openModal}>
          + Add Channel
        </button>
      </div>

      {channels.length === 0 ? (
        <div className="empty-state">
          No channels configured. Click "Add Channel" to create one.
        </div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Type</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {channels.map((channel) => (
              <tr key={channel.id}>
                <td>{channel.name}</td>
                <td>{channel.type}</td>
                <td>
                  <span className={`badge ${channel.is_active ? 'badge-active' : 'badge-inactive'}`}>
                    {channel.is_active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td>
                  <button className="btn btn-secondary" onClick={() => handleEdit(channel)} style={{ marginRight: '10px' }}>
                    Edit
                  </button>
                  <button className="btn btn-danger" onClick={() => handleDelete(channel.id)}>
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
              <h3>{editingChannel ? 'Edit Channel' : 'Add Channel'}</h3>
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
                <label>Type</label>
                <select
                  value={formData.type}
                  onChange={(e) => setFormData({ ...formData, type: e.target.value })}
                  required
                >
                  <option value="whatsapp">WhatsApp</option>
                </select>
              </div>
              {formData.type === 'whatsapp' && (
                <div className="nested-config">
                  <h4 style={{ marginBottom: '15px' }}>WhatsApp Configuration</h4>
                  <div className="form-group">
                    <label>Verify Token</label>
                    <input
                      type="text"
                      value={formData.config.verify_token}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          config: { ...formData.config, verify_token: e.target.value },
                        })
                      }
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>Access Token</label>
                    <input
                      type="text"
                      value={formData.config.access_token}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          config: { ...formData.config, access_token: e.target.value },
                        })
                      }
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label>Phone Number ID</label>
                    <input
                      type="text"
                      value={formData.config.phone_number_id}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          config: { ...formData.config, phone_number_id: e.target.value },
                        })
                      }
                      required
                    />
                  </div>
                </div>
              )}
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

