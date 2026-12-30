# Async video-generation demo (all data fictional)
Stack: FastAPI, RQ + Redis, Postgres, nginx, Prometheus, Grafana, k6, GitHub Actions.

## Run
    cp .env.example .env    # change every value
    docker compose up -d --build
App :8088, Grafana :3000 (admin), Prometheus :9090/alerts.

## Load test
    k6 run -e BASE=http://localhost:8088 -e TOKEN=<TOKEN_A> loadtest/k6.js
Then compare `--scale worker=2` with `--scale worker=10`; record time until queue_length is 0.

## Incident drill
Set API_BASE to http://localhost:8000/api in web/config.js; FrontendMisconfigured should fire in about 1-2 min. Restore it.

## Credits
Reserve on create, deduct on success, release on final failure. Settlement happens once. The monitor releases abandoned jobs.

## Deploy and rollback
Deploy a git tag with `docker compose up -d --build`; roll back by checking out the previous tag and repeating.

## Known limitations
Static test tokens, no TLS or Cloudflare, no Supabase/RLS, no browser-based synthetic test, no credit ledger, the app uses the database superuser, Redis has no password, no API-down alert, alerts are not sent anywhere.
