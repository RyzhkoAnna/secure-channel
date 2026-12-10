const encoder = new TextEncoder()
const decoder = new TextDecoder()

export function bytesToBase64(bytes) {
  let binary = ''
  for (const byte of bytes) binary += String.fromCharCode(byte)
  return btoa(binary)
}

export function base64ToBytes(text) {
  const binary = atob(text)
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i)
  return bytes
}

// Відкритий ключ сервера: SubjectPublicKeyInfo (DER) у base64.
// Сервер розшифровує RSA-OAEP з SHA-256 (і для MGF1, і для хешу).
export async function rsaEncrypt(publicKeyBase64, text) {
  const key = await crypto.subtle.importKey(
    'spki',
    base64ToBytes(publicKeyBase64),
    { name: 'RSA-OAEP', hash: 'SHA-256' },
    false,
    ['encrypt'],
  )
  const cipher = await crypto.subtle.encrypt({ name: 'RSA-OAEP' }, key, encoder.encode(text))
  return bytesToBase64(new Uint8Array(cipher))
}

// AES-256-CBC: ключ 32 байти, вектор ініціалізації 16 байтів, доповнення PKCS7
export async function generateAesKey() {
  const keyBytes = crypto.getRandomValues(new Uint8Array(32))
  const iv = crypto.getRandomValues(new Uint8Array(16))
  const cryptoKey = await crypto.subtle.importKey('raw', keyBytes, { name: 'AES-CBC' }, false, [
    'encrypt',
    'decrypt',
  ])
  return { key: bytesToBase64(keyBytes), iv: bytesToBase64(iv), ivBytes: iv, cryptoKey }
}

export async function aesEncrypt(aesKey, text) {
  const cipher = await crypto.subtle.encrypt(
    { name: 'AES-CBC', iv: aesKey.ivBytes },
    aesKey.cryptoKey,
    encoder.encode(text),
  )
  return bytesToBase64(new Uint8Array(cipher))
}

export async function aesDecrypt(aesKey, cipherText) {
  const plain = await crypto.subtle.decrypt(
    { name: 'AES-CBC', iv: aesKey.ivBytes },
    aesKey.cryptoKey,
    base64ToBytes(cipherText),
  )
  return decoder.decode(plain)
}

export async function sha256Hex(text) {
  const digest = await crypto.subtle.digest('SHA-256', encoder.encode(text))
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, '0')).join('')
}
