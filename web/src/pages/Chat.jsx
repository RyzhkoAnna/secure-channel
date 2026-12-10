import { useState } from 'react'
import { getUserName, keycloak } from '../keycloak.js'
import { channel, loadSessions } from '../secureChannel.js'
import ExchangePanel from '../components/ExchangePanel.jsx'
import SessionsList from '../components/SessionsList.jsx'

export default function Chat() {
  const [text, setText] = useState('')
  const [reply, setReply] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [sessions, setSessions] = useState(null)

  async function handleSend(event) {
    event.preventDefault()
    if (!text.trim() || busy) return
    setBusy(true)
    setError('')
    try {
      setReply(await channel.sendMessage(text))
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleLoadSessions() {
    setError('')
    try {
      setSessions(await loadSessions())
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <main className="page">
      <header className="topbar">
        <h1>Захищений канал</h1>
        <div className="user">
          <span>{getUserName()}</span>
          <button
            className="secondary"
            onClick={() => keycloak.logout({ redirectUri: window.location.origin + '/' })}
          >
            Вийти
          </button>
        </div>
      </header>

      <div className="columns">
        <section className="card">
          <h2>Повідомлення</h2>
          <form onSubmit={handleSend}>
            <textarea
              rows={3}
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Введіть повідомлення"
            />
            <button type="submit" disabled={busy || !text.trim()}>
              {busy ? 'Надсилання…' : 'Надіслати'}
            </button>
          </form>
          {error && <p className="notice error">{error}</p>}
          {reply && (
            <div className="reply">
              <h3>Розшифрована відповідь сервера</h3>
              <p>{reply.reply}</p>
              <p className="muted">Сесія: {reply.sessionId}</p>
            </div>
          )}

          <h2>Криптографічні сесії</h2>
          <button className="secondary" onClick={handleLoadSessions}>
            Показати сесії
          </button>
          {sessions && <SessionsList sessions={sessions} />}
        </section>

        <ExchangePanel />
      </div>
    </main>
  )
}
