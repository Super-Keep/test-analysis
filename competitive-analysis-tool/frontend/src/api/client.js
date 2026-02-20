const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  searchCompetitor: (query) => request('/competitors/search', { method: 'POST', body: JSON.stringify({ query }) }),
  addCompetitor: (data) => request('/competitors', { method: 'POST', body: JSON.stringify(data) }),
  listCompetitors: () => request('/competitors'),
  getCompetitor: (id) => request(`/competitors/${id}`),
  deleteCompetitor: (id) => request(`/competitors/${id}`, { method: 'DELETE' }),
  collectData: (id) => request(`/competitors/${id}/collect`, { method: 'POST' }),
  getHistory: (id) => request(`/competitors/${id}/history`),
  compare: (competitor_ids, title) => request('/analysis/compare', { method: 'POST', body: JSON.stringify({ competitor_ids, title }) }),
  listReports: () => request('/reports'),
  getReport: (id) => request(`/reports/${id}`),
}
