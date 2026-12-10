import { API_URL } from './config.js'
import { addEntry, updateEntry } from './exchangeLog.js'
import { keycloak } from './keycloak.js'

const HIDDEN = '[приховано]'
const SECRET_FIELDS = new Set([
  'key',
  'iv',
  'aes_key',
  'private_key',
  'secret',
  'access_token',
  'id_token',
  'refresh_token',
])

function maskHeaders(headers) {
  const result = { ...headers }
  for (const name of Object.keys(result)) {
    if (name.toLowerCase() === 'authorization') result[name] = `Bearer ${HIDDEN}`
  }
  return result
}

function maskBody(value) {
  if (Array.isArray(value)) return value.map(maskBody)
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.entries(value).map(([name, item]) => [
        name,
        SECRET_FIELDS.has(name) ? HIDDEN : maskBody(item),
      ]),
    )
  }
  return value
}

async function getAuthorization() {
  try {
    await keycloak.updateToken(30)
  } catch {
    keycloak.login()
    throw new Error('Сесія входу завершилась, виконується повторний вхід')
  }
  return `Bearer ${keycloak.token}`
}

// Єдина точка, через яку SPA викликає власний API:
// додає Bearer-токен і записує пару запит-відповідь у журнал
export async function apiRequest({ label, method, path, headers = {}, body, message = null }) {
  const url = API_URL + path
  const requestHeaders = { ...headers, Authorization: await getAuthorization() }
  if (body !== undefined) requestHeaders['Content-Type'] = 'application/json'

  const entryId = addEntry({
    label,
    request: { method, url, headers: maskHeaders(requestHeaders), body: maskBody(body) },
    response: null,
    error: null,
    message,
  })

  const started = performance.now()
  try {
    const response = await fetch(url, {
      method,
      headers: requestHeaders,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
    const text = await response.text()
    let data = null
    try {
      data = text ? JSON.parse(text) : null
    } catch {
      data = text
    }
    updateEntry(entryId, {
      response: {
        status: response.status,
        durationMs: Math.round(performance.now() - started),
        headers: Object.fromEntries(response.headers.entries()),
        body: maskBody(data),
      },
    })
    return { status: response.status, headers: response.headers, data, entryId }
  } catch (error) {
    updateEntry(entryId, { error: `${error.message} (${Math.round(performance.now() - started)} мс)` })
    throw error
  }
}
