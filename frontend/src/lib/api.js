const API_BASE = import.meta.env.VITE_API_URL || 'https://nexora-phase2.onrender.com';
async function request(path, options = {}) {
  const token = sessionStorage.getItem('nexora_token')

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  })

  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = await response.json()
      message = body.detail || message
    } catch {}
    throw new Error(message)
  }

  if (response.status === 204) return null
  return response.json()
}

export async function getHealth() {
  try {
    return await request('/api/health')
  } catch {
    return { status: 'offline', service: 'NEXORA API' }
  }
}

export function registerUser(payload) {
  return request('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
export function verifyEmail(payload) {
  return request('/api/auth/verify-email', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
export function loginUser(payload) {
  return request('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getCurrentUser() {
  return request('/api/auth/me')
}

export function logoutUser() {
  return request('/api/auth/logout', { method: 'POST' })
}

export function getAgents() {
  return request('/api/agents')
}

export function createAgent(payload) {
  return request('/api/agents', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateAgentStatus(id, status) {
  return request(`/api/agents/${id}/status`, {
    method: 'PATCH',
    body: JSON.stringify({ status }),
  })
}

export function deleteAgent(id) {
  return request(`/api/agents/${id}`, { method: 'DELETE' })
}

export function sendChatMessage(message, agent = 'auto') {
  return request('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message, agent }),
  })
}

export function getEmployees() {
  return request('/api/auth/admin/employees')
}

export function createEmployee(payload) {
  return request('/api/auth/admin/employees', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
