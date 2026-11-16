# ClaimVeritas

G1 source snapshot is available: see [coverage and source contract](docs/corpus.md)
and [G1 verification](docs/g1-verification.md). Build/check the versioned subset
offline with `backend/.venv/Scripts/python.exe scripts/ingest.py --check` (use
`backend/.venv/bin/python` on Linux/macOS). Source parsing adds no DB/model calls.

A university Agentic AI prototype for checking short claims against a pinned EU AI
Act subset and returning exact source-backed evidence with human review.

**Current stage: G1 reviewed; G0 Docker operational checks passed on 2026-11-16.**
Provider-account checks remain open; G2 has not started.
Liveness, API contracts, synthetic fixture rendering, offline operational guards
and versioned filesystem source parsing are implemented. DB ingestion/indexing,
retrieval, LangGraph assessment and persistent review remain future goals.
The application does not yet produce legal verdicts or model judgments.
See [plan.md](plan.md), [decisions](docs/decisions.md),
[architecture](docs/architecture.md) and [G0 verification](docs/g0-verification.md).

The selected edition is the original English Official Journal text of Regulation
(EU) 2024/1689. Hosted model: OpenAI `gpt-6.1-sol`; all paid calls are disabled.
FastEmbed: `BAAI/bge-small-en-v1.5`, CPU, 384 dimensions. No weights are needed for G0.

## Prerequisites

- Python 3.11, Node.js 24 with npm, Git; uv **0.13.7**.
- Docker Desktop with Compose v2 and Linux containers for the full stack.
- Internet for initial dependency/container downloads. Tests use no hosted APIs.

## Local setup (PowerShell)

From the repository root:

```powershell
Copy-Item .env.example .env  # first setup only; do not overwrite an existing .env
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install uv==0.13.7
.\.venv\Scripts\uv.exe sync --project backend --extra dev --frozen
npm --prefix frontend ci
.\backend\.venv\Scripts\python.exe scripts/verify.py
```

Use Python from `backend/.venv` for backend commands. The root `.venv` holds the
pinned uv bootstrap only. On Linux/macOS the equivalents are `.venv/bin/uv` and
`backend/.venv/bin/python`; use the same frozen sync and npm commands.
Lockfiles include transitive versions; do not replace frozen install with upgrades.

Start the backend in one terminal:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In another terminal at repository root:

```powershell
npm --prefix frontend run dev
```

Open http://localhost:3000 for the synthetic preview, http://localhost:8000/docs for
the initial contract, and http://localhost:8000/api/v1/health for liveness.
The preview reads a versioned JSON fixture; no DB, key or model download is needed.

## Docker setup (verified on Windows Docker Desktop on 2026-11-16)

```powershell
docker compose config --quiet
docker compose up --build --wait
Invoke-RestMethod http://localhost:8000/api/v1/health
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
docker compose exec db psql -U claimveritas -d claimveritas -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
docker compose down
```

Compose binds ports to loopback, persists DB data, waits for DB health, applies
the Alembic extension migration, then starts the API and frontend. Default DB
credentials are local-demo placeholders; change them only before first volume
initialization and keep `DATABASE_URL` consistent. URL-encode special characters
in a connection URL. `down` preserves data; do not remove volumes casually.
The health route checks process liveness only; DB/corpus readiness comes later.

Docker/Compose builds and startup, PostgreSQL 17.10, pgvector 0.8.2, actual Alembic
revision `0001_vector_extension`, HTTP/render smoke and database restart persistence
have passed on this machine. `scripts/docker_smoke.py` is read-only and expects the
G0-only schema (just `alembic_version`). It does not start services or migrate them.
See the [readiness report](docs/readiness-2026-11-16.md). Remaining provider-account
checks do not require or authorize a live model call during local DB preparation.

## Contracts and checks

```powershell
.\backend\.venv\Scripts\python.exe scripts/export_contract.py
npm --prefix frontend run types:generate
.\backend\.venv\Scripts\python.exe scripts/verify.py
npm --prefix frontend run build
.\backend\.venv\Scripts\python.exe scripts/smoke.py
# With the frontend running:
npm --prefix frontend run smoke
# Offline SQL generation, not an executed migration:
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head --sql
```

Commit OpenAPI and generated TypeScript together. CI checks contract drift, lint,
types, tests and a production-render smoke. Backend unit tests block sockets;
ASGI tests permit only the loopback needed by Windows asyncio, with external
connections explicitly tested as blocked. No external service is needed after install.

Input limit: 1,500 Unicode code points, five atomic claims. Quotes use Python
code-point offsets, not JavaScript UTF-16 indices. Review notes allow 1,000 characters.
Future live tests must be explicitly enabled and separately reported. No provider
transport exists yet; selecting a model or setting an environment key does not
authorize or trigger paid usage. Keep keys out of chat, source and logs.

## Current API behavior

| Route | G0 behavior |
|---|---|
| `GET /api/v1/health` | 200 liveness JSON |
| `POST /api/v1/verify` | Validates request; 501 `NOT_IMPLEMENTED` for valid input |
| `GET /api/v1/runs/{run_id}` | Validates UUID; 501 until persistence exists |
| `POST /api/v1/results/{result_id}/reviews` | Validates request; 501 until review service exists |

Errors use a stable `error.code` / `error.message` envelope. The fixture covers all
four verdicts, exact synthetic text and a synthetic review; it is not an evaluation
result. Real quotations will be source-checked in G4 and on every serialization/read.

## Troubleshooting and limits

- Missing Docker: install/start Docker Desktop yourself, then reopen a terminal and
  check `docker version` / `docker compose version`. No system installation is performed by G0.
- Frozen dependency mismatch: regenerate the relevant lockfile deliberately, review
  changes, and rerun checks; do not bypass the lockfile in CI or Docker.
- `501`: expected for future-goal endpoints; the G0 preview does not submit claims.
- Missing model cache: no cache is needed for foundation tests. G2 will document
  explicit initial preparation and offline-cache validation.
- The source subset is parsed on disk but has not been loaded into a database.
  No final benchmark, legal accuracy or application quote-integrity performance
  claims can be made from source parsing checks.

Research and decision-support prototype; **not legal advice or compliance certification**.
Quote integrity and model interpretation are separate guarantees. See [budget](docs/budget.md)
for the $100 cap and actual costs. G1 stops for user approval before G2.
