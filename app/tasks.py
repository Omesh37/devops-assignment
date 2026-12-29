import os, random, time
from rq import get_current_job
from core import db, log, finish
def generate(job_id):
    with db() as c:
        row = c.execute("update jobs set status='running', updated_at=now() where id=%s and status in ('queued','running') returning id", (job_id,)).fetchone()
    if not row: return
    try:
        log("job_started", job_id=job_id)
        time.sleep(random.randint(30, 90))
        if random.random() < float(os.getenv("FAIL_RATE", "0.05")):
            raise RuntimeError("simulated provider error")
        finish(job_id, True)
    except Exception as e:
        log("job_error", job_id=job_id, error=str(e))
        if not get_current_job().retries_left: finish(job_id, False)
        raise
