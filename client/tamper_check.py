import httpx

from secure_channel_client import SecureChannelClient
from token_auth import create_token_provider

SERVER_URL = "http://127.0.0.1:8000"


def main() -> None:
    client = SecureChannelClient(SERVER_URL, create_token_provider())
    client._hash_service.compute_hash = lambda text: "0" * 64
    try:
        client.send_message("Hello")
    except httpx.HTTPStatusError as error:
        print(error.response.status_code, error.response.json())


if __name__ == "__main__":
    main()
