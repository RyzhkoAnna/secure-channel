import Keycloak from 'keycloak-js'
import { KEYCLOAK_CLIENT_ID, KEYCLOAK_REALM, KEYCLOAK_URL } from './config.js'

export const keycloak = new Keycloak({
  url: KEYCLOAK_URL,
  realm: KEYCLOAK_REALM,
  clientId: KEYCLOAK_CLIENT_ID,
})

// StrictMode викликає ефекти двічі, а init() можна виконати лише один раз
let initPromise = null

export function initKeycloak() {
  if (!initPromise) {
    initPromise = keycloak.init({ pkceMethod: 'S256', checkLoginIframe: false })
  }
  return initPromise
}

export function getUserName() {
  const claims = keycloak.idTokenParsed
  return claims?.name || claims?.preferred_username || ''
}
