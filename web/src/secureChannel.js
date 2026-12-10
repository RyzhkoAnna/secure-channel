import { apiRequest } from './api.js'
import { aesDecrypt, aesEncrypt, generateAesKey, rsaEncrypt, sha256Hex } from './crypto.js'
import { updateEntry } from './exchangeLog.js'

const SESSION_EXPIRED_STATUS = 440

function describe(data) {
  if (data && typeof data === 'object' && 'detail' in data) return String(data.detail)
  return typeof data === 'string' ? data : JSON.stringify(data)
}

function ensureOk(result, action) {
  if (result.status < 200 || result.status >= 300) {
    throw new Error(`${action}: ${result.status} ${describe(result.data)}`)
  }
}

export class SecureChannel {
  constructor() {
    this.session = null
  }

  async sendMessage(text) {
    if (!this.session) this.session = await this.openSession()
    let result = await this.sendEncrypted(this.session, text, 'Надсилання повідомлення')
    if (result.status === SESSION_EXPIRED_STATUS) {
      this.session = await this.openSession()
      result = await this.sendEncrypted(this.session, text, 'Повторне надсилання після 440')
    }
    ensureOk(result, 'Надсилання повідомлення')
    return { reply: result.reply, sessionId: this.session.sessionId }
  }

  async openSession() {
    const keyResult = await apiRequest({
      label: 'Отримання публічного ключа сервера',
      method: 'GET',
      path: '/api/secure-channel/public-key',
    })
    ensureOk(keyResult, 'Отримання публічного ключа')
    const rsaId = keyResult.headers.get('x-rsa-id')
    const publicKey = keyResult.data.public_key

    const aesKey = await generateAesKey()
    const sessionId = crypto.randomUUID()
    const payload = JSON.stringify({ session_id: sessionId, key: aesKey.key, iv: aesKey.iv })
    const encrypted = await rsaEncrypt(publicKey, payload)

    const sessionResult = await apiRequest({
      label: 'Створення криптографічної сесії',
      method: 'POST',
      path: '/api/secure-channel/session',
      headers: { 'x-rsa-id': rsaId },
      body: { data: encrypted },
    })
    ensureOk(sessionResult, 'Створення сесії')
    return { sessionId, aesKey }
  }

  async sendEncrypted(session, text, label) {
    const encrypted = await aesEncrypt(session.aesKey, text)
    const hash = await sha256Hex(text)
    const result = await apiRequest({
      label,
      method: 'POST',
      path: '/api/secure-channel/message',
      headers: { 'x-session-id': session.sessionId, 'x-hash': hash },
      body: { data: encrypted },
      message: { plain: text, encrypted, decrypted: null },
    })
    if (result.status !== 200) return { status: result.status, data: result.data }
    const reply = await aesDecrypt(session.aesKey, result.data.data)
    updateEntry(result.entryId, { message: { plain: text, encrypted, decrypted: reply } })
    return { status: 200, reply }
  }
}

export const channel = new SecureChannel()

export async function loadSessions() {
  const result = await apiRequest({
    label: 'Перегляд списку сесій',
    method: 'GET',
    path: '/api/sessions',
  })
  ensureOk(result, 'Перегляд сесій')
  return result.data
}
