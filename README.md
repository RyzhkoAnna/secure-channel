# Захищений канал: інтеграція OpenID Connect (лабораторна робота №8)

Система з лабораторних робіт №6–7 (шифрування RSA/AES, перевірка цілісності, сесії зі строком дії) розширена:

- `web/` — браузерний клієнт на React (Vite) з входом через Keycloak (Authorization Code Flow із PKCE S256, бібліотека `keycloak-js`) і панеллю «HTTP-обмін із сервером»;
- `server/` — Web API на FastAPI; усі маршрути вимагають access token (Bearer), підпис перевіряється за ключами realm;
- `client/` — консольний клієнт; отримує токен через OAuth 2.0 Client Credentials;
- `compose.yaml` — Keycloak для локальної розробки.

## Вимоги

Docker, Python 3.13, Node.js 20.19+ або 22.12+.

## 1. Keycloak

```bash
cp .env.example .env        # у файлі .env задайте KEYCLOAK_ADMIN_PASSWORD
docker compose up -d
```

Консоль адміністратора: http://localhost:8080 (користувач `admin`, пароль із `.env`).

### Налаштування realm

1. Створити realm `oidc-lab`. У **Realm settings → Login** увімкнути **User registration**.
2. Створити клієнт `lab-spa` (OpenID Connect):

   | Параметр | Значення |
   |---|---|
   | Client authentication | Off |
   | Standard flow | On |
   | Implicit flow, Direct access grants | Off |
   | Require PKCE / PKCE Method | On / S256 |
   | Valid redirect URIs | `http://localhost:5173/*` |
   | Valid post logout redirect URIs | `http://localhost:5173/*` |
   | Web origins | `http://localhost:5173` |

3. У **Clients → lab-spa → Client scopes → lab-spa-dedicated** додати mapper типу **Audience**: Included Custom Audience `lab-api`, Add to access token — On.
4. Створити клієнт `lab-console` (OpenID Connect): Client authentication On, Service accounts roles On, Standard flow і Direct access grants Off, Client Authenticator — Client Id and Secret. У **lab-console-dedicated** додати такий самий mapper Audience (`lab-api`). Секрет — на вкладці **Credentials**.

## 2. Web API

```bash
python -m venv .venv
source .venv/Scripts/activate     # у Git Bash на Windows
pip install -e ./common -r server/requirements.txt -r client/requirements.txt pytest
cd server
uvicorn app.main:app
```

Параметри (змінні середовища, у дужках значення за замовчуванням):
`OIDC_ISSUER` (`http://localhost:8080/realms/oidc-lab`), `OIDC_AUDIENCE` (`lab-api`),
`CORS_ORIGIN` (`http://localhost:5173`), `SESSION_LIFETIME_MINUTES` (`1`).

## 3. Браузерний клієнт

```bash
cd web
npm install
npm run dev
```

Застосунок: http://localhost:5173. Кнопки «Зареєструватися» й «Увійти» відкривають форми Keycloak; після входу доступна сторінка `/app`.

## 4. Консольний клієнт

Секрет клієнта передається через змінну середовища і не зберігається в репозиторії:

```bash
cd client
export LAB_CONSOLE_CLIENT_SECRET='<client secret із Keycloak>'
python protected_check.py      # GET /api/sessions, зашифроване повідомлення, запит без токена (401)
python main.py                 # інтерактивний режим
```

## Перевірка без токена

```bash
curl -i http://127.0.0.1:8000/api/sessions     # 401 Unauthorized
```

Тести криптографічних сервісів: `pytest common/tests`.
