import json
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, FastAPI, Header, HTTPException, Response
from pydantic import BaseModel

from app.key_store import KeyStore
from app.session_store import SessionStore
from crypto_common.aes_service import AesService
from crypto_common.models import AesKey
from crypto_common.rsa_service import RsaService

INITIAL_KEY_PAIRS = 10

app = FastAPI(title="Secure channel server")
keys_router = APIRouter(prefix="/api/crypto-keys", tags=["crypto-keys"])
channel_router = APIRouter(prefix="/api/secure-channel", tags=["secure-channel"])

rsa_service = RsaService()
aes_service = AesService()
key_store = KeyStore()
session_store = SessionStore()

for _ in range(INITIAL_KEY_PAIRS):
    key_store.add(rsa_service.generate_crypto_keys())


class GenerateKeysResponse(BaseModel):
    id: int


class PublicKeyResponse(BaseModel):
    public_key: str


class EncryptedData(BaseModel):
    data: str


class StatusResponse(BaseModel):
    status: str


@keys_router.post("/generate/rsa-keys", response_model=GenerateKeysResponse)
def generate_rsa_keys():
    try:
        keys = rsa_service.generate_crypto_keys()
    except Exception as error:
        raise HTTPException(
            status_code=400, detail=f"Failed to generate RSA keys: {error}"
        )
    return GenerateKeysResponse(id=key_store.add(keys))


@keys_router.get("/rsa-public-key/{key_id}", response_model=PublicKeyResponse)
def get_rsa_public_key(key_id: int):
    keys = key_store.get(key_id)
    if keys is None:
        raise HTTPException(
            status_code=404, detail=f"RSA key pair with id {key_id} not found"
        )
    return PublicKeyResponse(public_key=keys.public_key)


@channel_router.get("/public-key", response_model=PublicKeyResponse)
def get_random_public_key(response: Response):
    key_id, keys = key_store.get_random()
    response.headers["x-rsa-id"] = str(key_id)
    return PublicKeyResponse(public_key=keys.public_key)


@channel_router.post("/session", response_model=StatusResponse)
def create_session(body: EncryptedData, x_rsa_id: Annotated[int, Header()]):
    keys = key_store.get(x_rsa_id)
    if keys is None:
        raise HTTPException(
            status_code=404, detail=f"RSA key pair with id {x_rsa_id} not found"
        )
    try:
        payload = json.loads(rsa_service.decrypt(keys.private_key, body.data))
        session_id = payload["session_id"]
        aes_key = AesKey(key=payload["key"], iv=payload["iv"])
    except (ValueError, KeyError, TypeError):
        raise HTTPException(status_code=400, detail="Failed to decrypt session data")
    session_store.save(session_id, aes_key)
    return StatusResponse(status="session stored")


@channel_router.post("/message", response_model=EncryptedData)
def handle_message(body: EncryptedData, x_session_id: Annotated[str, Header()]):
    aes_key = session_store.get(x_session_id)
    if aes_key is None:
        raise HTTPException(status_code=404, detail=f"Session {x_session_id} not found")
    try:
        text = aes_service.decrypt(aes_key, body.data)
    except ValueError:
        raise HTTPException(status_code=400, detail="Failed to decrypt message")
    received_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reply = f"{text}. Received: {received_at}"
    return EncryptedData(data=aes_service.encrypt(aes_key, reply))


app.include_router(keys_router)
app.include_router(channel_router)