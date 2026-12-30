# Test report

## Load test (k6)
**Environment:** Windows laptop, Docker 29.10.2, Compose v5.8.1, local network. **Script:** `loadtest/k6.js`, 50 virtual users, one request each, sharing one test account. Jobs sleep 30-90 s with a 5% simulated failure rate.

| Measure | 2 workers | 10 workers |
|---|---|---|
| Jobs accepted | 50/50 | 50/50 |
| HTTP failures | 0% | 0% |
| Request rate (short burst) | 55/s | 46/s |
| p95 response | 870 ms | 1.01 s |
| Queue drain time | 25 min 50 s | 5 min 46 s |

**What broke first:** worker capacity; jobs waited in the queue. **Change:** 2 to 10 workers. API response time did not improve.

**Discarded run:** an earlier 10-worker run took about 95 minutes with 11 of 50 jobs failed. A host pause is the suspected cause, not proven. Failed jobs were not charged.

## Security tests (own local app only)
| Test | Result |
|---|---|
| Invalid token, 50 requests | 401 for all |
| User B reads user A's job | 404 (owner got 200) |
| 500 burst requests | 399 got 429 |
| Frontend pointed at localhost | `FrontendMisconfigured` fired |
| Dependency audit | 7 advisories before, CI passed after upgrade |

## Attack surface
| Item | Exposure | Protection |
|---|---|---|
| `/`, `config.js` | Public on localhost:8088 | Static files only, no secrets |
| `POST /api/generate`, `GET /api/jobs/{id}` | Through nginx | Bearer token, rate limit, owner filter |
| `/metrics` | Private network | Not proxied by nginx |
| Grafana :3000 | Host loopback | Password |
| Prometheus :9090 | Host loopback | None |
| Postgres, Redis | Private network | Database password; Redis none |

**Roles:** ordinary user and host operator; no admin API. **File storage and third-party integrations:** none at runtime.

## Not done
Cloudflare or other WAF, bot challenge, slow-scraping detection, TLS, Supabase/RLS, database least privilege, alert delivery.

*AI disclosure: drafted with Claude (Anthropic); I ran the tests on my machine.*
