// API-клиент: вся бизнес-логика и права проверяются на сервере (DRF)
export async function api(path, { method = 'GET', body, token } = {}) {
  const res = await fetch(`/api${path}`, {
    method,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Token ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined,
  })
  const data = res.status === 204 ? null : await res.json().catch(() => null)
  if (!res.ok) throw new Error(formatError(data) || `Ошибка ${res.status}`)
  return data
}

function formatError(d) {
  if (!d) return ''
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.join('; ')
  return Object.entries(d).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`).join('\n')
}
