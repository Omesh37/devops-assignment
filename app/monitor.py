import time, urllib.request
from prometheus_client import Gauge, start_http_server
from rq import Worker
from core import db, log, redis, queue, finish
Q, W = Gauge("queue_length", "waiting"), Gauge("workers_alive", "workers")
F = Gauge("job_failure_ratio", "failed/settled, 5m")
FE = Gauge("frontend_config_ok", "1 if served config is correct")
start_http_server(9000)
while True:
    try:
        try: FE.set('API_BASE="/api"' in urllib.request.urlopen("http://web/config.js", timeout=5).read().decode())
        except OSError: FE.set(0)
        Q.set(len(queue)); W.set(len(Worker.all(connection=redis)))
        with db() as c:
            stale = c.execute("select id from jobs where (status='running' and updated_at<now()-interval '10 min') or (status='queued' and created_at<now()-interval '1 hour')").fetchall()
            F.set(c.execute("select coalesce(avg((status='failed')::int),0) from jobs where status in ('failed','succeeded') and updated_at>now()-interval '5 min'").fetchone()[0])
        for (job_id,) in stale: finish(str(job_id), False)
    except Exception as e: log("monitor_error", error=str(e))
    time.sleep(15)
