import { useEffect, useState } from 'react'
import { initKeycloak, keycloak } from './keycloak.js'
import Home from './pages/Home.jsx'
import Chat from './pages/Chat.jsx'

const APP_PATH = '/app'

export default function App() {
  const [ready, setReady] = useState(false)
  const [error, setError] = useState('')
  const [path, setPath] = useState(window.location.pathname)

  useEffect(() => {
    initKeycloak()
      .then(() => setReady(true))
      .catch(() => setError('Не вдалося підключитися до Keycloak. Перевірте, що контейнер запущено.'))
    const onPopState = () => setPath(window.location.pathname)
    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  // Гість, який відкрив сторінку для користувача напряму, потрапляє на вхід
  useEffect(() => {
    if (ready && path === APP_PATH && !keycloak.authenticated) {
      keycloak.login({ redirectUri: window.location.origin + APP_PATH })
    }
  }, [ready, path])

  function navigate(to) {
    window.history.pushState({}, '', to)
    setPath(to)
  }

  if (error) return <p className="notice error">{error}</p>
  if (!ready) return <p className="notice">Завантаження…</p>
  if (path === APP_PATH) {
    return keycloak.authenticated ? (
      <Chat />
    ) : (
      <p className="notice">Перехід до входу…</p>
    )
  }
  return <Home onOpenApp={() => navigate(APP_PATH)} />
}
