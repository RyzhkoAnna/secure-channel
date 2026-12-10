import json
import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.auth import require_access_token
from app.key_store import KeyStore
from app.session_store import Session, SessionStore
from crypto_common.aes_service import AesService
from crypto_common.hash_service import HashService
from crypto_common.models import AesKey
from crypto_common.rsa_service import RsaService

INITIAL_KEY_PAIRS = 10
SESSION_LIFETIME_MINUTES = float(os.getenv("SESSION_LIFETIME_MINUTES", "1"))
CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")

app = FastAPI(
    title="Secure channel server",
    dependencies=[Depends(require_access_token)],
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[CORS_ORIGIN],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type", "x-session-id", "x-rsa-id", "x-hash"],
    expose_headers=["x-rsa-id"],
)
keys_router = APIRouter(prefix="/api/crypto-keys", tags=["crypto-keys"])
channel_router = APIRouter(prefix="/api/secure-channel", tags=["secure-channel"])
sessions_router = APIRouter(prefix="/api/sessions", tags=["sessions"])

rsa_service = RsaService()
aes_service = AesService()
hash_service = HashService()
key_store = KeyStore()
session_store = SessionStore(timedelta(minutes=SESSION_LIFETIME_MINUTES))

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


class SessionInfo(BaseModel):
    session_id: str
    status: str
    expired_at: datetime

def get_valid_session(x_session_id: Annotated[str, Header()]) -> Session:
    session = session_store.get(x_session_id)
    if session is None:
        raise HTTPException(
            status_code=404, detail=f"Session {x_session_id} not found"
        )
    if session.is_expired(datetime.now(timezone.utc)):
        session_store.invalidate(x_session_id)
    if not session.is_valid:
        raise HTTPException(status_code=440, detail="Session expired")
    return session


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


@channel_router.post(
    "/message",
    response_model=EncryptedData,
    responses={440: {"description": "Session expired"}},
)
def handle_message(
    body: EncryptedData,
    session: Annotated[Session, Depends(get_valid_session)],
    x_hash: Annotated[str, Header()],
):
    try:
        text = aes_service.decrypt(session.aes_key, body.data)
    except ValueError:
        raise HTTPException(status_code=400, detail="Failed to decrypt message")
    if not hash_service.verify(text, x_hash):
        raise HTTPException(status_code=400, detail="Data integrity check failed")
    received_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reply = f"{text}. Received: {received_at}"
    return EncryptedData(data=aes_service.encrypt(session.aes_key, reply))


@sessions_router.get("", response_model=list[SessionInfo])
def get_sessions():
    now = datetime.now(timezone.utc)
    return [
        SessionInfo(
            session_id=session.session_id,
            status="valid" if session.is_active(now) else "invalid",
            expired_at=session.expired_at,
        )
        for session in session_store.get_all()
    ]


app.include_router(keys_router)
app.include_router(channel_router)
app.include_router(sessions_router)
