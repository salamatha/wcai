const API_BASE = '/api';
let authToken = localStorage.getItem('authToken');
let channels = [];
let flows = [];
let mappings = [];

// Check authentication
if (!authToken) {
    window.location.href = '/static/index.html';
}

// Set user info
const user = JSON.parse(localStorage.getItem('user') || '{}');
document.getElementById('userInfo').textContent = user.email || 'User';

// API helper
async function apiCall(endpoint, options = {}) {
    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`,
            ...options.headers
        }
    });
    
    if (response.status === 401) {
        logout();
        return null;
    }
    
    return response;
}

// Tab switching
function showTab(tabName) {
    document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    event.target.classList.add('active');
    document.getElementById(tabName).classList.add('active');
    
    if (tabName === 'channels') loadChannels();
    else if (tabName === 'flows') loadFlows();
    else if (tabName === 'mappings') loadMappings();
}

// Load data
async function loadChannels() {
    const response = await apiCall('/channels');
    if (!response) return;
    
    channels = await response.json();
    renderChannels();
}

async function loadFlows() {
    const response = await apiCall('/flows');
    if (!response) return;
    
    flows = await response.json();
    renderFlows();
}

async function loadMappings() {
    const response = await apiCall('/channel-mappings');
    if (!response) return;
    
    mappings = await response.json();
    renderMappings();
}

// Render functions
function renderChannels() {
    const container = document.getElementById('channelsList');
    
    if (channels.length === 0) {
        container.innerHTML = '<div class="empty-state">No channels configured. Click "Add Channel" to create one.</div>';
        return;
    }
    
    container.innerHTML = `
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
                ${channels.map(ch => `
                    <tr>
                        <td>${ch.name}</td>
                        <td>${ch.type}</td>
                        <td><span class="badge ${ch.is_active ? 'badge-active' : 'badge-inactive'}">${ch.is_active ? 'Active' : 'Inactive'}</span></td>
                        <td>
                            <button onclick="editChannel(${ch.id})">Edit</button>
                            <button onclick="deleteChannel(${ch.id})">Delete</button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function renderFlows() {
    const container = document.getElementById('flowsList');
    
    if (flows.length === 0) {
        container.innerHTML = '<div class="empty-state">No flows configured. Click "Add Flow" to create one.</div>';
        return;
    }
    
    container.innerHTML = `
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
                ${flows.map(f => `
                    <tr>
                        <td>${f.name}</td>
                        <td><code>${f.langflow_flow_id}</code></td>
                        <td><code>${f.langflow_base_url}</code></td>
                        <td><span class="badge ${f.is_active ? 'badge-active' : 'badge-inactive'}">${f.is_active ? 'Active' : 'Inactive'}</span></td>
                        <td>
                            <button onclick="editFlow(${f.id})">Edit</button>
                            <button onclick="deleteFlow(${f.id})">Delete</button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function renderMappings() {
    const container = document.getElementById('mappingsList');
    
    if (mappings.length === 0) {
        container.innerHTML = '<div class="empty-state">No mappings configured. Click "Add Mapping" to create one.</div>';
        return;
    }
    
    container.innerHTML = `
        <table>
            <thead>
                <tr>
                    <th>Channel</th>
                    <th>Flow</th>
                    <th>Trigger</th>
                    <th>Priority</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                ${mappings.map(m => `
                    <tr>
                        <td>${m.channel ? m.channel.name : 'N/A'}</td>
                        <td>${m.flow ? m.flow.name : 'N/A'}</td>
                        <td>${m.trigger_type}${m.trigger_value ? `: ${m.trigger_value}` : ''}</td>
                        <td>${m.priority}</td>
                        <td><span class="badge ${m.is_active ? 'badge-active' : 'badge-inactive'}">${m.is_active ? 'Active' : 'Inactive'}</span></td>
                        <td>
                            <button onclick="editMapping(${m.id})">Edit</button>
                            <button onclick="deleteMapping(${m.id})">Delete</button>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

// Channel modals
function openChannelModal(channelId = null) {
    const modal = document.getElementById('channelModal');
    const form = document.getElementById('channelForm');
    const title = document.getElementById('channelModalTitle');
    
    if (channelId) {
        const channel = channels.find(c => c.id === channelId);
        title.textContent = 'Edit Channel';
        document.getElementById('channelId').value = channel.id;
        document.getElementById('channelName').value = channel.name;
        document.getElementById('channelType').value = channel.type;
        document.getElementById('channelConfig').value = JSON.stringify(channel.config, null, 2);
        document.getElementById('channelActive').checked = channel.is_active;
    } else {
        title.textContent = 'Add Channel';
        form.reset();
        document.getElementById('channelId').value = '';
    }
    
    modal.classList.add('show');
}

function closeChannelModal() {
    document.getElementById('channelModal').classList.remove('show');
}

document.getElementById('channelForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const id = document.getElementById('channelId').value;
    const data = {
        name: document.getElementById('channelName').value,
        type: document.getElementById('channelType').value,
        config: JSON.parse(document.getElementById('channelConfig').value),
        is_active: document.getElementById('channelActive').checked
    };
    
    const response = await apiCall(
        id ? `/channels/${id}` : '/channels',
        {
            method: id ? 'PUT' : 'POST',
            body: JSON.stringify(data)
        }
    );
    
    if (response && response.ok) {
        closeChannelModal();
        loadChannels();
    } else {
        alert('Error saving channel');
    }
});

async function editChannel(id) {
    await loadChannels();
    openChannelModal(id);
}

async function deleteChannel(id) {
    if (!confirm('Are you sure you want to delete this channel?')) return;
    
    const response = await apiCall(`/channels/${id}`, { method: 'DELETE' });
    if (response && response.ok) {
        loadChannels();
    }
}

// Flow modals
function openFlowModal(flowId = null) {
    const modal = document.getElementById('flowModal');
    const form = document.getElementById('flowForm');
    const title = document.getElementById('flowModalTitle');
    
    if (flowId) {
        const flow = flows.find(f => f.id === flowId);
        title.textContent = 'Edit Flow';
        document.getElementById('flowId').value = flow.id;
        document.getElementById('flowName').value = flow.name;
        document.getElementById('flowLangflowId').value = flow.langflow_flow_id;
        document.getElementById('flowBaseUrl').value = flow.langflow_base_url;
        document.getElementById('flowDescription').value = flow.description || '';
        document.getElementById('flowActive').checked = flow.is_active;
    } else {
        title.textContent = 'Add Flow';
        form.reset();
        document.getElementById('flowId').value = '';
        document.getElementById('flowBaseUrl').value = 'http://localhost:7860';
    }
    
    modal.classList.add('show');
}

function closeFlowModal() {
    document.getElementById('flowModal').classList.remove('show');
}

document.getElementById('flowForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const id = document.getElementById('flowId').value;
    const data = {
        name: document.getElementById('flowName').value,
        langflow_flow_id: document.getElementById('flowLangflowId').value,
        langflow_base_url: document.getElementById('flowBaseUrl').value,
        description: document.getElementById('flowDescription').value,
        is_active: document.getElementById('flowActive').checked
    };
    
    const response = await apiCall(
        id ? `/flows/${id}` : '/flows',
        {
            method: id ? 'PUT' : 'POST',
            body: JSON.stringify(data)
        }
    );
    
    if (response && response.ok) {
        closeFlowModal();
        loadFlows();
    } else {
        alert('Error saving flow');
    }
});

async function editFlow(id) {
    await loadFlows();
    openFlowModal(id);
}

async function deleteFlow(id) {
    if (!confirm('Are you sure you want to delete this flow?')) return;
    
    const response = await apiCall(`/flows/${id}`, { method: 'DELETE' });
    if (response && response.ok) {
        loadFlows();
    }
}

// Mapping modals
async function openMappingModal(mappingId = null) {
    await loadChannels();
    await loadFlows();
    
    const channelSelect = document.getElementById('mappingChannelId');
    const flowSelect = document.getElementById('mappingFlowId');
    
    channelSelect.innerHTML = channels.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
    flowSelect.innerHTML = flows.map(f => `<option value="${f.id}">${f.name}</option>`).join('');
    
    const modal = document.getElementById('mappingModal');
    const title = document.getElementById('mappingModalTitle');
    
    if (mappingId) {
        const mapping = mappings.find(m => m.id === mappingId);
        title.textContent = 'Edit Mapping';
        document.getElementById('mappingId').value = mapping.id;
        document.getElementById('mappingChannelId').value = mapping.channel_id;
        document.getElementById('mappingFlowId').value = mapping.flow_id;
        document.getElementById('mappingTriggerType').value = mapping.trigger_type;
        document.getElementById('mappingTriggerValue').value = mapping.trigger_value || '';
        document.getElementById('mappingPriority').value = mapping.priority;
        document.getElementById('mappingActive').checked = mapping.is_active;
    } else {
        title.textContent = 'Add Mapping';
        document.getElementById('mappingForm').reset();
        document.getElementById('mappingId').value = '';
        document.getElementById('mappingPriority').value = '0';
    }
    
    modal.classList.add('show');
}

function closeMappingModal() {
    document.getElementById('mappingModal').classList.remove('show');
}

document.getElementById('mappingForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const id = document.getElementById('mappingId').value;
    const data = {
        channel_id: parseInt(document.getElementById('mappingChannelId').value),
        flow_id: parseInt(document.getElementById('mappingFlowId').value),
        trigger_type: document.getElementById('mappingTriggerType').value,
        trigger_value: document.getElementById('mappingTriggerValue').value || null,
        priority: parseInt(document.getElementById('mappingPriority').value),
        is_active: document.getElementById('mappingActive').checked
    };
    
    const response = await apiCall(
        id ? `/channel-mappings/${id}` : '/channel-mappings',
        {
            method: id ? 'PUT' : 'POST',
            body: JSON.stringify(data)
        }
    );
    
    if (response && response.ok) {
        closeMappingModal();
        loadMappings();
    } else {
        alert('Error saving mapping');
    }
});

async function editMapping(id) {
    await loadMappings();
    openMappingModal(id);
}

async function deleteMapping(id) {
    if (!confirm('Are you sure you want to delete this mapping?')) return;
    
    const response = await apiCall(`/channel-mappings/${id}`, { method: 'DELETE' });
    if (response && response.ok) {
        loadMappings();
    }
}

// Logout
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    window.location.href = '/static/index.html';
}

// Load initial data
loadChannels();

