import httpx

from secure_channel_client import SecureChannelClient
from token_auth import create_token_provider

SERVER_URL = "http://127.0.0.1:8000"


def main() -> None:
    client = SecureChannelClient(SERVER_URL, create_token_provider())

    response = client._http.get("/api/sessions")
    print(f"GET /api/sessions with token: {response.status_code}")
    print(response.json())

    reply, session_id = client.send_message("Hello from the console client")
    print(f"Server reply: {reply}")
    print(f"Session: {session_id}")

    response = httpx.get(f"{SERVER_URL}/api/sessions")
    print(f"GET /api/sessions without token: {response.status_code}")


if __name__ == "__main__":
    main()
