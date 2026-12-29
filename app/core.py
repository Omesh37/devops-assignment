import os, json, logging, hashlib, psycopg
from redis import Redis
from rq import Queue, Retry
redis = Redis.from_url(os.environ["REDIS_URL"])
queue = Queue("video", connection=redis)
def db(): return psycopg.connect(os.environ["DATABASE_URL"])
def log(event, **kw):
    print(json.dumps({"event": event, **kw}), flush=True)
def h(token): return hashlib.sha256(token.encode()).hexdigest()
def enqueue(job_id):
    queue.enqueue("tasks.generate", job_id, job_timeout=150, retry=Retry(max=3, interval=[10, 30, 60]))
def init():
    with db() as c:
        c.execute("select pg_advisory_xact_lock(1)")
        c.execute("""create table if not exists users(id serial primary key, token_hash text unique,
          balance int not null check(balance>=0), reserved int not null default 0 check(reserved>=0))""")
        c.execute("""create table if not exists jobs(id uuid primary key default gen_random_uuid(),
          user_id int references users, idem_key text, status text not null default 'queued',
          created_at timestamptz default now(), updated_at timestamptz default now(), unique(user_id, idem_key))""")
        for name in ("TOKEN_A", "TOKEN_B"):
            c.execute("insert into users(token_hash,balance) values(%s,1000) on conflict do nothing", (h(os.environ[name]),))
def finish(job_id, ok):
    """Settle credits exactly once: the status guard makes repeats a no-op."""
    with db() as c:
        row = c.execute("update jobs set status=%s, updated_at=now() where id=%s and status in ('queued','running') returning user_id",
                        ("succeeded" if ok else "failed", job_id)).fetchone()
        if row:
            c.execute("update users set reserved=reserved-1, balance=balance-%s where id=%s", (int(ok), row[0]))
            log("job_settled", job_id=job_id, ok=ok)
