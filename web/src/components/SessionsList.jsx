export default function SessionsList({ sessions }) {
  if (sessions.length === 0) return <p className="muted">Сесій поки немає.</p>
  return (
    <table>
      <thead>
        <tr>
          <th>Ідентифікатор</th>
          <th>Статус</th>
          <th>Діє до</th>
        </tr>
      </thead>
      <tbody>
        {sessions.map((session) => (
          <tr key={session.session_id}>
            <td className="mono">{session.session_id}</td>
            <td>
              <span className={`badge ${session.status}`}>{session.status}</span>
            </td>
            <td>{new Date(session.expired_at).toLocaleString('uk-UA')}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
