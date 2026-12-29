import time, uuid
from fastapi import FastAPI, Header, HTTPException, Request
from prometheus_client import Counter, Histogram, make_asgi_app
from core import db, log, h, enqueue, finish, init
app = FastAPI(docs_url=None, openapi_url=None)
app.mount("/metrics", make_asgi_app())
REQ = Counter("http_requests_total", "requests", ["path", "status"])
LAT = Histogram("http_request_seconds", "latency", ["path"])
init()
@app.middleware("http")
async def observe(request: Request, call_next):
    rid, start = str(uuid.uuid4()), time.time()
    response = await call_next(request)
    route = request.scope.get("route")
    path = route.path if route else "other"
    REQ.labels(path, response.status_code).inc()
    LAT.labels(path).observe(time.time() - start)
    response.headers["X-Request-ID"] = rid
    log("request", request_id=rid, path=path, status=response.status_code, job_id=getattr(request.state, "job_id", None))
    return response
def user(c, auth):
    row = c.execute("select id from users where token_hash=%s", (h(auth.removeprefix("Bearer ")),)).fetchone()
    if not row: raise HTTPException(401, "unauthorized")
    return row[0]
@app.post("/api/generate", status_code=202)
def create(request: Request, authorization: str = Header(""), idempotency_key: str = Header(..., max_length=100)):
    with db() as c:
        uid = user(c, authorization)
        c.execute("select id from users where id=%s for update", (uid,))
        old = c.execute("select id from jobs where user_id=%s and idem_key=%s", (uid, idempotency_key)).fetchone()
        if old: return {"job_id": str(old[0])}
        if not c.execute("update users set reserved=reserved+1 where id=%s and balance-reserved>0 returning id", (uid,)).fetchone():
            raise HTTPException(402, "insufficient credits")
        job_id = str(c.execute("insert into jobs(user_id,idem_key) values(%s,%s) returning id", (uid, idempotency_key)).fetchone()[0])
    request.state.job_id = job_id
    try: enqueue(job_id)
    except Exception:
        finish(job_id, False)
        raise HTTPException(503, "queue unavailable")
    return {"job_id": job_id}
@app.get("/api/jobs/{job_id}")
def status(job_id: uuid.UUID, authorization: str = Header("")):
    with db() as c:
        uid = user(c, authorization)
        row = c.execute("select status from jobs where id=%s and user_id=%s", (job_id, uid)).fetchone()
    if not row: raise HTTPException(404, "not found")
    return {"job_id": str(job_id), "status": row[0]}
