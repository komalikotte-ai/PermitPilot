const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001';

async function req(path, options = {}) {
  const r = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });

  if (!r.ok) {
    let message = `HTTP ${r.status}`;
    try {
      const data = await r.json();
      message = data.detail || message;
    } catch {}
    throw new Error(message);
  }

  return r.headers.get('content-type')?.includes('text/csv')
    ? r.blob()
    : r.json();
}

export const api = {
  health: () => req('/api/health'),
  dashboard: () => req('/api/dashboard'),
  records: p => req('/api/records?' + new URLSearchParams(p || {})),
  getRecord: id => req(`/api/records/${id}`),
  create: data => req('/api/records', {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  update: (id, data) => req(`/api/records/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data)
  }),
  transition: (id, data) => req(`/api/records/${id}/transition`, {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  archive: id => req(`/api/records/${id}/archive`, { method: 'POST' }),
  comments: id => req(`/api/records/${id}/comments`),
  addComment: (id, data) => req(`/api/records/${id}/comments`, {
    method: 'POST',
    body: JSON.stringify(data)
  }),
  timeline: id => req(`/api/records/${id}/timeline`),
  activity: () => req('/api/activity'),
  export: () => req('/api/reports/export.csv')
};
