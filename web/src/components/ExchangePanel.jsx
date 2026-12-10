import { useSyncExternalStore } from 'react'
import { clearEntries, getEntries, subscribe } from '../exchangeLog.js'

function Json({ value }) {
  if (value === null || value === undefined) return <span className="muted">—</span>
  return <pre>{typeof value === 'string' ? value : JSON.stringify(value, null, 2)}</pre>
}

function statusClass(entry) {
  if (!entry.response) return 'error'
  const { status } = entry.response
  if (status >= 200 && status < 300) return 'ok'
  return 'error'
}

function Entry({ entry, index }) {
  const { request, response, message } = entry
  return (
    <details className="entry">
      <summary>
        <span className="num">#{index + 1}</span>
        <span className="mono">{request.method}</span>
        <span className="label">{entry.label}</span>
        <span className={`badge ${statusClass(entry)}`}>
          {response ? response.status : 'помилка'}
        </span>
        {response && <span className="muted">{response.durationMs} мс</span>}
      </summary>

      <h4>Запит</h4>
      <p className="mono">
        {request.method} {request.url}
      </p>
      <Json value={request.headers} />
      <Json value={request.body} />

      <h4>Відповідь</h4>
      {entry.error && <p className="notice error">{entry.error}</p>}
      {response && (
        <>
          <p className="mono">
            {response.status}, {response.durationMs} мс
          </p>
          <Json value={response.headers} />
          <Json value={response.body} />
        </>
      )}

      {message && (
        <>
          <h4>Повідомлення</h4>
          <p className="muted">Початковий текст</p>
          <Json value={message.plain} />
          <p className="muted">Зашифровані дані</p>
          <Json value={message.encrypted} />
          <p className="muted">Розшифрована відповідь сервера</p>
          <Json value={message.decrypted} />
        </>
      )}
    </details>
  )
}

export default function ExchangePanel() {
  const entries = useSyncExternalStore(subscribe, getEntries)
  return (
    <section className="card">
      <div className="panel-head">
        <h2>HTTP-обмін із сервером</h2>
        <button className="secondary" onClick={clearEntries} disabled={entries.length === 0}>
          Очистити
        </button>
      </div>
      {entries.length === 0 && <p className="muted">Запитів поки немає.</p>}
      {entries.map((entry, index) => (
        <Entry key={entry.id} entry={entry} index={index} />
      ))}
    </section>
  )
}
