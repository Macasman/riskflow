const API_BASE = 'http://localhost:8000/api'

export const getHeaders = (token) => ({
  'Content-Type': 'application/json',
  Authorization: token ? `Bearer ${token}` : '',
})

const handleResponse = async (response) => {
  const contentType = response.headers.get('content-type') || ''
  const data = contentType.includes('application/json') ? await response.json() : null
  if (!response.ok) {
    const errorMessage = data?.detail || data?.message || response.statusText
    throw new Error(errorMessage || `HTTP ${response.status}`)
  }
  return data
}

export const eventsApi = {
  ingest: (eventData, token) =>
    fetch(`${API_BASE}/events/ingest`, {
      method: 'POST',
      headers: getHeaders(token),
      body: JSON.stringify(eventData),
    }).then((r) => r.json()),

  list: (skip = 0, limit = 100, token) =>
    fetch(`${API_BASE}/events/list?skip=${skip}&limit=${limit}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  getDetail: (eventId, token) =>
    fetch(`${API_BASE}/events/${eventId}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),
}

export const rulesApi = {
  create: (ruleData, token) =>
    fetch(`${API_BASE}/rules/`, {
      method: 'POST',
      headers: getHeaders(token),
      body: JSON.stringify(ruleData),
    }).then((r) => r.json()),

  list: (filters = {}, token) => {
    const params = new URLSearchParams(filters)
    return fetch(`${API_BASE}/rules/?${params}`, {
      headers: getHeaders(token),
    }).then((r) => r.json())
  },

  getDetail: (ruleId, token) =>
    fetch(`${API_BASE}/rules/${ruleId}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  update: (ruleId, ruleData, token) =>
    fetch(`${API_BASE}/rules/${ruleId}`, {
      method: 'PUT',
      headers: getHeaders(token),
      body: JSON.stringify(ruleData),
    }).then((r) => r.json()),

  delete: (ruleId, token) =>
    fetch(`${API_BASE}/rules/${ruleId}`, {
      method: 'DELETE',
      headers: getHeaders(token),
    }).then((r) => r.json()),
}

export const casesApi = {
  list: (filters = {}, token) => {
    const params = new URLSearchParams(filters)
    return fetch(`${API_BASE}/cases/?${params}`, {
      headers: getHeaders(token),
    }).then((r) => r.json())
  },

  getDetail: (caseId, token) =>
    fetch(`${API_BASE}/cases/${caseId}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  update: (caseId, caseData, token) =>
    fetch(`${API_BASE}/cases/${caseId}`, {
      method: 'PUT',
      headers: getHeaders(token),
      body: JSON.stringify(caseData),
    }).then((r) => r.json()),

  assign: (caseId, token) =>
    fetch(`${API_BASE}/cases/${caseId}/assign`, {
      method: 'POST',
      headers: getHeaders(token),
    }).then((r) => r.json()),

  close: (caseId, analystDecision, analystNotes, token) =>
    fetch(
      `${API_BASE}/cases/${caseId}/close?analyst_decision=${analystDecision}&analyst_notes=${analystNotes}`,
      {
        method: 'POST',
        headers: getHeaders(token),
      }
    ).then((r) => r.json()),
}

export const dashboardApi = {
  getStats: (token) =>
    fetch(`${API_BASE}/dashboard/stats`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  getSummary: (token) =>
    fetch(`${API_BASE}/dashboard/summary`, {
      headers: getHeaders(token),
    }).then(handleResponse),

  getCharts: (token) =>
    fetch(`${API_BASE}/dashboard/charts`, {
      headers: getHeaders(token),
    }).then(handleResponse),

  getEventsByType: (days = 7, token) =>
    fetch(`${API_BASE}/dashboard/events-by-type?days=${days}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  getCasesByStatus: (token) =>
    fetch(`${API_BASE}/dashboard/cases-by-status`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),

  getRiskByPeriod: (days = 7, token) =>
    fetch(`${API_BASE}/dashboard/risk-by-period?days=${days}`, {
      headers: getHeaders(token),
    }).then((r) => r.json()),
}

export const demoAdminApi = {
  seed: (token) =>
    fetch(`${API_BASE}/admin/demo/seed`, {
      method: 'POST',
      headers: getHeaders(token),
    }).then(handleResponse),

  clear: (token) =>
    fetch(`${API_BASE}/admin/demo/clear`, {
      method: 'DELETE',
      headers: getHeaders(token),
    }).then(handleResponse),
}
