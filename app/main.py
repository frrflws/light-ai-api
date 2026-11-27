import base64
import hashlib
import hmac
import json
import os
import secrets
import time

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from llama_cpp import Llama
from pydantic import BaseModel

MODEL_PATH = os.environ.get("MODEL_PATH", "/app/model.gguf")
MASTER_KEY = os.environ["MASTER_KEY"]  # admin key that mints request tokens
API_TOKENS = {t.strip() for t in os.environ.get("API_TOKENS", "").split(",") if t.strip()}
N_CTX = int(os.environ.get("N_CTX", "4096"))
N_THREADS = int(os.environ.get("N_THREADS", "4"))
DEFAULT_MAX_TOKENS = int(os.environ.get("DEFAULT_MAX_TOKENS", "2048"))
MAX_TOKENS_CAP = int(os.environ.get("MAX_TOKENS_CAP", "8192"))

app = FastAPI(title="LIGHT AI API", version="1.0.0")

print("Loading model...", flush=True)
llm = Llama(model_path=MODEL_PATH, n_ctx=N_CTX, n_threads=N_THREADS, verbose=False)
print("Model loaded.", flush=True)

SYSTEM_PROMPT = os.environ.get(
    "SYSTEM_PROMPT",
    "You are LIGHT AI, built by LIGHT, a software and programs developer.",
)


class ChatRequest(BaseModel):
    message: str
    system: str | None = None
    max_tokens: int | None = None
    temperature: float | None = None


def _b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def mint_token(expires_days: int) -> str:
    payload = {"iat": int(time.time()), "exp": int(time.time()) + expires_days * 86400, "n": secrets.token_hex(8)}
    raw = _b64e(json.dumps(payload, separators=(",", ":")).encode())
    sig = hmac.new(MASTER_KEY.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return f"ltai_{raw}.{sig}"


def valid_token(token: str) -> bool:
    if token in API_TOKENS:
        return True
    if not token.startswith("ltai_") or "." not in token:
        return False
    raw, sig = token[5:].rsplit(".", 1)
    expected = hmac.new(MASTER_KEY.encode(), raw.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return False
    try:
        payload = json.loads(_b64d(raw))
    except Exception:
        return False
    return payload.get("exp", 0) >= time.time()


def check_auth(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail={"error": "missing Bearer token"})
    if not valid_token(authorization[7:].strip()):
        raise HTTPException(status_code=403, detail={"error": "invalid or expired token"})


@app.get("/health")
def health():
    return {"status": "ok", "model": "LIGHT-AI-3B"}


@app.post("/v1/chat")
def chat(req: ChatRequest, authorization: str | None = Header(default=None)):
    check_auth(authorization)
    max_tokens = min(req.max_tokens or DEFAULT_MAX_TOKENS, MAX_TOKENS_CAP)
    out = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": req.system or SYSTEM_PROMPT},
            {"role": "user", "content": req.message},
        ],
        max_tokens=max_tokens,
        temperature=req.temperature if req.temperature is not None else 0.7,
    )
    return JSONResponse({"reply": out["choices"][0]["message"]["content"]})


class MintRequest(BaseModel):
    count: int = 1
    expires_days: int = 30


@app.post("/admin/mint")
def admin_mint(req: MintRequest, x_admin_key: str | None = Header(default=None)):
    if not x_admin_key or not hmac.compare_digest(x_admin_key, MASTER_KEY):
        raise HTTPException(status_code=403, detail={"error": "bad admin key"})
    count = max(1, min(req.count, 50))
    return {"tokens": [mint_token(req.expires_days) for _ in range(count)]}
