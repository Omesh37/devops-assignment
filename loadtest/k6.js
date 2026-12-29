import http from 'k6/http';
import { check } from 'k6';
export const options = { scenarios: { burst: { executor: 'per-vu-iterations', vus: 50, iterations: 1 } } };
export default function () {
  const r = http.post(`${__ENV.BASE}/api/generate`, null, { headers: {
    Authorization: `Bearer ${__ENV.TOKEN}`, 'Idempotency-Key': `${Date.now()}-${__VU}` } });
  check(r, { accepted: (x) => x.status === 202 });
}
