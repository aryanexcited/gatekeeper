# Gatekeeper

A rate-limited API gateway built with FastAPI and PostgreSQL.
Every request passes through three checks before reaching a backend service:
authentication, rate limiting, and logging.

Built as a portfolio project to demonstrate API gateway design patterns.

---

## How it works
```
Client Request
     ↓
[Auth Check] — is the API key valid?
     ↓ yes
[Rate Limiter] — has this key exceeded its limit?
     ↓ no
[Logger] — log the request to PostgreSQL
     ↓
[Proxy] — forward to the correct backend service
         ↳ linkstat (https://linkstat-api.onrender.com) — URL shortener
         ↳ dummy service (localhost:8002) — echo/ping endpoints
     ↓
Backend Response → Client
```
Invalid or over-limit requests are rejected at the gateway and
never reach the backend. Every request — including rejections — 
is logged to the request_logs table.

---

## Tech stack

- **Gateway**: FastAPI + uvicorn
- **Database**: PostgreSQL (via psycopg 3)
- **Proxying**: httpx async client
- **Rate limiting**: Token bucket algorithm, in-memory Python dict

---

## Project structure
```
gatekeeper/
├── gateway/
│   ├── main.py          # FastAPI app, route definitions
│   ├── db.py            # DB connection, get_key_record(), insert_log(), get_stats()
│   ├── auth.py          # require_api_key() dependency
│   ├── rate_limiter.py  # token bucket algorithm
│   ├── logger.py        # request logging middleware
│   ├── proxy.py         # httpx proxy/forwarding handler
│   ├── admin.py         # /admin/stats endpoint
│   └── config.py        # backend URLs, env config
├── backend_services/
│   └── dummy_service/   # simple second backend for path-based routing demo
│                        # linkstat (URL shortener) deployed on Render at
│                        # https://linkstat-api.onrender.com
├── sql/
│   ├── 01_create_api_keys.sql
│   ├── 02_create_request_logs.sql
│   └── seed_data.sql
└── tests/
    ├── test_db.py
    └── test_rate_limiter.py
```
---

## Database schema

**api_keys**
| Column | Type | Notes |
|---|---|---|
| key | TEXT PK | the API key string |
| owner | TEXT | who the key belongs to |
| rate_limit | INT | max requests per window |
| window_seconds | INT | default 60 |
| is_active | BOOLEAN | default true |
| created_at | TIMESTAMPTZ | auto |

**request_logs**
| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | |
| api_key | TEXT | nullable (anonymous requests) |
| endpoint | TEXT | path hit |
| method | TEXT | GET/POST/etc |
| status_code | INT | response code |
| timestamp | TIMESTAMPTZ | auto |

---

## How to run locally

**1. Clone the repo**
```bash
git clone https://github.com/aryanexcited/gatekeeper
cd gatekeeper
```

**2. Install dependencies**
```bash
pip install -r gateway/requirements.txt
pip install -r backend_services/dummy_service/requirements.txt
```

**3. Set up environment variables**
```bash
cp .env.example .env
# fill in your DATABASE_URL in .env
```

**4. Create tables in PostgreSQL**

Run these in order via psql or pgAdmin:
sql/01_create_api_keys.sql

sql/02_create_request_logs.sql

sql/seed_data.sql
**5. Start the services**

Terminal 1 — gateway:
```bash
python -m uvicorn gateway.main:app --reload
```

Terminal 2 — dummy backend:
```bash
python -m uvicorn backend_services.dummy_service.main:app --port 8002 --reload
```

---

## Demo

**Health check:**
```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

**Valid request proxied to linkstat:**
```bash
curl -H "X-API-Key: test-key-high" http://localhost:8000/linkstat/health
# {"status":"ok","db":"connected"}
```

**Missing API key — rejected at gateway:**
```bash
curl http://localhost:8000/linkstat/health
# {"detail":"API key missing"}
```

**Rate limit exceeded:**
```bash
# hit /secure-ping 6 times with test-key-low (limit: 5/min)
# first 5 return 200, 6th returns:
# {"detail":"Rate limit exceeded"}
```

**Admin stats:**
```bash
curl http://localhost:8000/admin/stats
# per-key breakdown: total requests, successful, unauthorized, rate_limited, last_seen
```

---

## Known limitations

- **Rate limiter is in-memory** — state resets on server restart and doesn't
  work across multiple gateway instances. Redis would be the production-grade 
  fix (centralized, persistent, atomic operations).
- **New connection per request** — `db.py` opens a fresh psycopg connection 
  on every request. A connection pool (`psycopg_pool`) would be the correct 
  approach at higher traffic.
- **No key rotation or expiry** — API keys live forever until manually deleted.
- **Single-process only** — follows directly from the in-memory rate limiter limitation.

---

## Future improvements

- Redis for distributed rate limiting
- Connection pooling with `psycopg_pool`
- API key expiry and rotation
- Key creation endpoint (`POST /admin/keys`)
- Docker Compose setup for one-command local run
- Automated test suite

---

## Related projects

This gateway proxies to **[linkstat](https://github.com/aryanexcited/linkstat)** 
— a URL shortener with click analytics, built as a companion portfolio project.