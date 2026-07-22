const API = '/api'

async function req(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || res.statusText)
  }
  return res.json()
}

export const api = {
  health: () => req('/health'),
  metrics: () => req('/metrics'),
  story: () => req('/story'),
  packages: () => req('/packages'),
  pipeline: () => req('/pipeline'),
  events: () => req('/events'),
  repos: () => req('/artifactory/repos'),
  artifacts: () => req('/artifactory/artifacts?golden_only=true'),
  subscriptions: () => req('/subscriptions'),
  scan: () => req('/pipeline/scan', { method: 'POST' }),
  promote: (package_id, target_version) =>
    req('/pipeline/promote', {
      method: 'POST',
      body: JSON.stringify({ package_id, target_version: target_version || null }),
    }),
  injectCve: (package_id) => req(`/pipeline/inject-cve/${package_id}`, { method: 'POST' }),
  syncAll: () => req('/subscriptions/sync-all', { method: 'POST' }),
  syncOne: (id) => req(`/subscriptions/${id}/sync`, { method: 'POST' }),
  lockfile: (app) => req(`/apps/${app}/lockfile`),
}
