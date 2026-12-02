import httpx

from secure_channel_client import SecureChannelClient

SERVER_URL = "http://127.0.0.1:8000"


def main() -> None:
    client = SecureChannelClient(SERVER_URL)
    print("Enter a message (empty line to exit).")
    while True:
        try:
            text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            break
        try:
            reply, session_id = client.send_message(text)
        except httpx.HTTPError as error:
            print(f"Request failed: {error}")
            continue
        print(f"Server reply: {reply}")
        print(f"Session: {session_id}")


if __name__ == "__main__":
    main()