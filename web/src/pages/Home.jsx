import { getUserName, keycloak } from '../keycloak.js'

export default function Home({ onOpenApp }) {
  const appUrl = window.location.origin + '/app'

  return (
    <main className="page narrow">
      <h1>Захищений канал</h1>
      <p>Обмін зашифрованими повідомленнями з сервером. Для роботи потрібно увійти.</p>
      {keycloak.authenticated ? (
        <>
          <p>
            Ви увійшли як <strong>{getUserName()}</strong>.
          </p>
          <div className="actions">
            <button onClick={onOpenApp}>До застосунку</button>
            <button
              className="secondary"
              onClick={() => keycloak.logout({ redirectUri: window.location.origin + '/' })}
            >
              Вийти
            </button>
          </div>
        </>
      ) : (
        <div className="actions">
          <button className="secondary" onClick={() => keycloak.register({ redirectUri: appUrl })}>
            Зареєструватися
          </button>
          <button onClick={() => keycloak.login({ redirectUri: appUrl })}>Увійти</button>
        </div>
      )}
    </main>
  )
}
