# Findings register and incident runbook

## 1. Findings register
Tested only against my own local demo with test data. Owner for all items: repository author.

| ID | Severity | Asset | Finding and evidence | Business impact | Fix | Retest |
|---|---|---|---|---|---|---|
| F1 | Low | Web server | `nginx.conf` was downloadable from the web root | Reveals internal routing and limits | Moved out of web root | Returns 404 |
| F2 | High (provisional) | API | `pip-audit`: 7 advisories in `starlette 0.41.3` | Known framework flaws; exploitability not assessed | FastAPI 0.140.0, Starlette 1.3.1 | CI run 3 passed |
| F3 | High | Database | App connects as the Postgres superuser (code review) | A compromised API gets full database control | Separate least-privilege role | Open |
| F4 | Medium | Queue | Redis has no password (configuration review) | A compromised container can alter jobs | Require authentication | Open |
| F5 | Medium | Monitoring | Prometheus has no login; bound to loopback only | Exposes metrics if the port is published | Keep private or add an authenticating proxy | Open |
| F6 | Medium | Availability | No alert is designed to detect a stopped API (rule review) | An outage could go unnoticed | Add an `up == 0` alert | Open |
| F7 | Medium | Transport | No TLS or edge WAF | Tokens would travel unencrypted if hosted | TLS and Cloudflare before any hosting | Open |

**Controls tested:** 50 of 50 invalid-token requests returned 401. In a 500-request burst, 399 received 429. User B got 404 for user A's job (owner got 200).

**Not yet tested:** detection of slow scraping.

**Limits:** rate limiting is per IP address, so slow or distributed scraping can pass. There is no bot challenge.

## 2. Incident response runbook
Alerts are visible at `http://localhost:9090/alerts`; they are not sent to anyone yet.

1. **Triage.** Note the time, alert and affected users. Check `docker compose ps` and `docker compose logs --since 30m`. SEV-1: credits or data at risk, or generation unavailable.
2. **Contain.** For abuse, stop public access with `docker compose stop web`. For a bad release, check out the previous tag and run `docker compose up -d --build`. For a leaked token, delete or replace its hash in the `users` table; editing `.env` alone only adds a new user.
3. **Preserve evidence.** Before restarting, save `docker compose logs --no-color > incident-logs.txt` and export the `jobs` and `users` tables. Keep these out of Git.
4. **Remediate.** Fix the cause, rotate affected secrets, and add a test or alert.
5. **Recover.** Restore service, submit one test job, and confirm it succeeds and `reserved` returns to its earlier level.
6. **Communicate.** Tell the team at once, then affected users: what happened, what it affected, what was refunded and when the next update comes.

*AI disclosure: drafted with Claude (Anthropic); I ran the tests and verified: (fill in).*
