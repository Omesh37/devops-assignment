Architecture and security diagrams

Solid lines are built. Dashed lines and dashed boxes are planned, not built.

1. System architecture
flowchart LR
  U["User browser"] -.-> CF["Cloudflare WAF and bot challenge - planned"]
  CF -.-> N
  U -->|"HTTP localhost:8088"| N["nginx: static files, rate limit"]
  N -->|"/api"| A["FastAPI: auth, job status"]
  A -->|"reserve credit, create job"| DB[("Postgres")]
  A -->|"enqueue"| R[("Redis queue")]
  R --> W["RQ workers x10"]
  W -->|"settle credit"| DB
  M["Monitor: reconciler and probes"] --> DB
  M --> R
  M -->|"check config.js"| N
  P["Prometheus: metrics and alert rules"] -->|"scrape"| A
  P -->|"scrape"| M
  G["Grafana"] --> P
  classDef planned stroke-dasharray: 5 5
  class CF planned

  Logs are structured JSON from the API, workers and monitor, read with docker compose logs.

  2. Trust boundaries
  flowchart TB
  subgraph Z0["Untrusted: browser, bots, AI agents"]
    C["Client"]
  end
  subgraph Z1["Edge: published on host loopback"]
    N["nginx"]
  end
  subgraph Z2["Private Docker network"]
    A["API"]
    W["Workers and monitor"]
    R[("Redis - no password")]
    DB[("Postgres - app uses superuser")]
    P["Prometheus"]
    G["Grafana"]
  end
  O["Operator on host machine"]
  C -->|"B1: rate limit, then token check in API"| N
  N -->|"B2: only /api is proxied"| A
  A --> DB
  A --> R
  R --> W
  W --> DB
  P --> A
  G --> P
  O -->|"B3: Grafana login"| G
  O -->|"B3: Prometheus has no login"| P

  Known weak points inside the private network: any compromised container can reach Redis without a password, and the application's database account has full rights.

  3. Security assessment: asset, threat, control, evidence
  flowchart LR
  A1["Job records"] --> T1["Another user reads them"] --> C1["Query filtered by user ID"] --> E1["User B got 404, owner got 200"]
  A2["API"] --> T2["Unauthorised use"] --> C2["Bearer token, 401"] --> E2["50 of 50 bad-token requests rejected"]
  A3["Server config"] --> T3["Public download of nginx.conf"] --> C3["Moved out of web root"] --> E3["Before 200, after 404"]
  A4["Dependencies"] --> T4["7 Starlette advisories"] --> C4["Upgrade and CI audit"] --> E4["CI run 3 passed"]
  A5["Credits"] --> T5["Charge for failed job or double charge"] --> C5["Reserve, settle once"] --> E5["Failed jobs not charged"]
  A6["API and content"] --> T6["Scraping and bulk requests"] --> C6["nginx rate limit, traffic alert"] --> E6["399 of 500 burst requests got 429"]
  A7["Database"] --> T7["Full access if API is compromised"] --> C7["Least-privilege role - planned"] --> E7["OPEN"]
  classDef open stroke-dasharray: 5 5
  class C7,E7 open
