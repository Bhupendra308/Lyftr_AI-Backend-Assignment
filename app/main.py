import hmac, hashlib, re, time, uuid
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field, validator

from app.config import DATABASE_URL, WEBHOOK_SECRET, LOG_LEVEL
from app.models import init_db
from app.storage import get_conn, insert_message, list_messages
from app.logging_utils import setup_logging, log_json
from app.metrics import inc_http, inc_webhook, render_metrics

# Setup
setup_logging(LOG_LEVEL)
DB_PATH = DATABASE_URL.replace("sqlite:///", "")
conn = get_conn(DB_PATH)
init_db(DB_PATH)
app = FastAPI()

E164 = re.compile(r"^\+\d+$")
ISO_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

class WebhookMessage(BaseModel):
    message_id: str = Field(min_length=1)
    from_: str = Field(alias="from")
    to: str
    ts: str
    text: str | None = Field(default=None, max_length=4096)

    @validator("from_", "to")
    def e164(cls, v):
        if not E164.match(v):
            raise ValueError()
        return v

    @validator("ts")
    def utc_ts(cls, v):
        if not ISO_UTC.match(v):
            raise ValueError()
        return v

@app.middleware("http")
async def middleware(request: Request, call_next):
    rid = str(uuid.uuid4())
    start = time.time()
    response = await call_next(request)
    inc_http(request.url.path, response.status_code)
    log_json(
        level="INFO",
        request_id=rid,
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        latency_ms=int((time.time() - start) * 1000)
    )
    return response

@app.post("/webhook")
async def webhook(request: Request, x_signature: str = Header(None)):
    raw = await request.body()

    if not WEBHOOK_SECRET or not x_signature:
        inc_webhook("invalid_signature")
        raise HTTPException(401, detail="invalid signature")

    sig = hmac.new(
        WEBHOOK_SECRET.encode(),
        raw,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(sig, x_signature):
        inc_webhook("invalid_signature")
        raise HTTPException(401, detail="invalid signature")

    try:
        payload = WebhookMessage.parse_raw(raw)
    except Exception:
        inc_webhook("validation_error")
        raise HTTPException(422)

    result, dup = insert_message(conn, payload.dict(by_alias=True))
    inc_webhook(result)

    log_json(
        level="INFO",
        message_id=payload.message_id,
        dup=dup,
        result=result
    )

    return {"status": "ok"}

@app.get("/messages")
def messages(limit: int = 50, offset: int = 0, from_: str = None, since: str = None, q: str = None):
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    data, total = list_messages(conn, {"from": from_, "since": since, "q": q}, limit, offset)
    return {"data": data, "total": total, "limit": limit, "offset": offset}

@app.get("/stats")
def stats():
    cur = conn.cursor()
    total = cur.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    senders = cur.execute("SELECT COUNT(DISTINCT from_msisdn) FROM messages").fetchone()[0]
    rows = cur.execute("""
        SELECT from_msisdn, COUNT(*) FROM messages
        GROUP BY from_msisdn ORDER BY COUNT(*) DESC LIMIT 10
    """).fetchall()
    first = cur.execute("SELECT MIN(ts) FROM messages").fetchone()[0]
    last = cur.execute("SELECT MAX(ts) FROM messages").fetchone()[0]

    return {
        "total_messages": total,
        "senders_count": senders,
        "messages_per_sender": [{"from": r[0], "count": r[1]} for r in rows],
        "first_message_ts": first,
        "last_message_ts": last
    }

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    try:
        if not WEBHOOK_SECRET:
            raise Exception()
        conn.execute("SELECT 1")
    except Exception:
        raise HTTPException(503)
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(render_metrics(), media_type="text/plain")
