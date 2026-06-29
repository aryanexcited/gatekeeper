# Gatekeeper — Progress Tracker

A rate-limited API gateway built as a 2-person portfolio project.
Last updated: [update this each time you commit progress]

---

## Team

| Partner | Role | Owns |
|---|---|---|
| Partner A (you) | Gateway Core | DB layer, auth dependency, rate limiter |
| Partner B (friend) | Integration | Request logger, proxy layer, dummy backend |

---

## Locked-in decisions (don't relitigate these)

- **Database**: PostgreSQL — not MongoDB. Data is relational (`api_keys`, `request_logs`); we need joins for the stats endpoint. Considered Mongo for "scalability" and rejected it — scalability comes from indexing/caching/connection pooling design, not the DB engine choice.
- **Rate limiter storage**: in-memory Python dict, not Redis. Fine at demo scale, single-process only. Documented honestly as a known limitation in the README, not hidden.
- **Project name**: Gatekeeper (renamed from earlier "Cerberus Gatekeeper").
- **Scope**: one primary backend (URL Shortener, reused from Project 1) + one dummy second backend for path-based routing demo. No Redis, no Alembic migrations, no load-testing tooling — all explicitly cut for beginner/portfolio scope, noted in README as "future improvements" instead.

---

## Tech stack

- **Gateway**: FastAPI + `httpx` (for proxying) + `psycopg` (Postgres driver)
- **DB**: PostgreSQL
- **Rate limiting**: token bucket algorithm, in-memory dict, per-API-key
- **Backends proxied to**: URL Shortener (Project 1 reuse) + dummy service (stretch)

---

## File structure
gatekeeper/

├── gateway/

│   ├── main.py            FastAPI app entrypoint

│   ├── db.py               get_key_record(), insert_log()

│   ├── auth.py              require_api_key() dependency

│   ├── rate_limiter.py      token bucket logic

│   ├── logger.py            request logging middleware

│   ├── proxy.py             proxy/forwarding handler

│   ├── admin.py             /admin/stats endpoint (stretch)

│   ├── models.py            optional Pydantic models

│   ├── config.py            BACKEND_URLS, env config

│   └── requirements.txt

├── backend_services/

│   ├── url_shortener/       Project 1 reused

│   └── dummy_service/       simple second backend

├── sql/

│   ├── 01_create_api_keys.sql

│   ├── 02_create_request_logs.sql

│   └── seed_data.sql

├── tests/

│   ├── test_db.py

│   └── test_rate_limiter.py

├── .env / .env.example

├── .gitignore

├── README.md

└── PROGRESS.md             ← this file
---

## Database schema

**`api_keys`**
| Column | Type | Notes |
|---|---|---|
| key | TEXT, PK | the actual API key string |
| owner | TEXT | who the key belongs to |
| rate_limit | INT | max requests per window, CHECK > 0 |
| window_seconds | INT | default 60, CHECK > 0 |
| is_active | BOOLEAN | default true, for future key-revoke feature |
| created_at | TIMESTAMPTZ | default now() |

**`request_logs`**
| Column | Type | Notes |
|---|---|---|
| id | SERIAL, PK | |
| api_key | TEXT, nullable | nullable to capture anonymous/invalid-key requests |
| endpoint | TEXT | path hit |
| method | TEXT | GET/POST/etc |
| status_code | INT | |
| timestamp | TIMESTAMPTZ | default now() |

Indexes: `idx_request_logs_api_key`, `idx_request_logs_timestamp` (for the later stats endpoint).

Seed data: `test-key-low` (alice, limit 5/min), `test-key-high` (bob, limit 100/min).

---

## Step-by-step status

### ✅ Step 1 — Project scaffold + DB table
- [x] FastAPI app created, `/health` route returns `{"status": "ok"}`
- [x] `api_keys` table created in Postgres
- [x] Seed data inserted and verified via `SELECT * FROM api_keys;`
- **Tested**: curl `/health` ✓, table query ✓

### ✅ Schema hardening (ahead of Step 2)
- [x] Full schema with CHECK constraints, `is_active`, indexes on `request_logs`
- [x] Bad-row insert test confirmed CHECK constraints reject invalid data
- **Tested**: via pgAdmin, both `api_keys` and `request_logs` structure confirmed

### 🔄 Step 2 — DB lookup function + dummy backend (IN PROGRESS)
- [ ] **Partner A**: `get_key_record()` in `db.py` — standalone test via `python tests/test_db.py`
  - Expected: dict for `test-key-low`, `None` for `nonsense-key`
  - Status: _________ (confirm and update)
- [ ] **Partner B**: dummy backend service on port 8002 (`/dummy/ping`, `/dummy/echo/{text}`)
  - Expected: pong message, echo response
  - Status: _________ (confirm and update)

### ⏳ Step 3 — Auth dependency (NEXT)
- [ ] Wire `get_key_record()` into `require_api_key()` FastAPI dependency
- [ ] Test: no key → 401, bad key → 401, valid key → 200 with owner info

### ⏳ Step 4 — Rate limiter
- [ ] Standalone token bucket function + test script
- [ ] Wire into auth dependency, return 429 when exceeded
- [ ] Test: burst requests on low-limit key trigger 429s; high-limit key unaffected

### ⏳ Step 5 — Request logger
- [ ] `request_logs` insert function
- [ ] Middleware that logs every request (including 401s/429s)
- [ ] Test: fire requests with no key / bad key / valid key, confirm all three logged correctly

### ⏳ Step 6 — Proxy layer
- [ ] Proxy handler using `httpx`, forwards to URL Shortener
- [ ] Test: request through gateway reaches backend, response flows back
- [ ] Test: backend down → clean 502, not a hang
- [ ] Test: rejected requests (401/429) never reach the backend

### ⏳ Step 7 (stretch) — Second dummy backend wired into proxy
- [ ] Path-based routing to both URL Shortener and dummy service

### ⏳ Step 8 (stretch) — `/admin/stats` endpoint
- [ ] Per-key usage summary from `request_logs`

### ⏳ Step 9 — README + final polish
- [ ] Architecture diagram (text or image)
- [ ] Honest tradeoffs section (in-memory limiter, single backend by default, etc.)
- [ ] Run instructions
- [ ] Demo script / curl examples

---

## Known limitations (be upfront about these in the final README)

- Rate limiter state is in-memory — resets on restart, doesn't work across multiple gateway instances. Redis would be the production-grade fix.
- No API key rotation or expiry logic.
- No automated test suite (CI) — testing is manual via curl at each step.
- Single DB connection per request in `db.py` (no connection pooling) — fine at demo scale, would need `psycopg_pool` at higher traffic.

---

## How to pick this back up if you've been away

1. Check the last checked box above — that's your current step.
2. Re-run that step's test before writing new code, to confirm nothing broke.
3. Don't start the next unchecked step until the current one is fully green.