# ClaimVeritas

G1 source snapshot is available: see [coverage and source contract](docs/corpus.md)
and [G1 verification](docs/g1-verification.md). Build/check the versioned subset
offline with `backend/.venv/Scripts/python.exe scripts/ingest.py --check` (use
`backend/.venv/bin/python` on Linux/macOS). Source parsing adds no DB/model calls.

A university Agentic AI prototype for checking short claims against a pinned EU AI
Act subset and returning exact source-backed evidence with human review.

**Current stage: G8-A offline evaluation preparation; full G8 remains pending.**
See [G8-A verification](docs/g8-verification.md) and
[benchmark/annotation instructions](evaluation/README.md). Twenty candidate cases
await independent human labels; no real-model accuracy is claimed. Provider
protocol preparation remains disconnected and paid calls stay disabled.
See [G7 verification](docs/g7-verification.md) for the integrated API/UI, traces and checks.
See [G5 verification](docs/g5-verification.md), [G4 verification](docs/g4-verification.md), [G3 verification](docs/g3-verification.md) and [G2 verification](docs/g2-verification.md)
for acceptance evidence and limitations.
G0 Docker operations passed; provider-account checks remain open.
Liveness, API contracts, synthetic fixture rendering, offline operational guards
and versioned filesystem source parsing are implemented alongside PostgreSQL corpus
ingestion/indexing, read-only hybrid retrieval/reference traversal and source-span checks.
The UI now invokes the actual bounded LangGraph pipeline, hybrid retrieval,
audited reference traversal and quotation verifier. PostgreSQL persists its outputs
and append-only reviewer history. The hosted model is explicitly mocked.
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

Open http://localhost:3000 for the offline workspace, http://localhost:8000/docs for
the API contract, and http://localhost:8000/api/v1/health for liveness.
The workspace requires the migrated database, pinned source and existing CPU cache.
Enter a sentence or short paragraph, within 1,500 characters and five atomic claims.
Choose an offline example or enter text and select an explicit mock assessment scenario.
Submit, inspect the original evidence and record a reviewer note. Mock scenarios
control model judgments, while all retrieval and source verification use real tools.
The default scenario ends with insufficiency after the bounded retry.
The run ID is retained in the URL and reloaded on refresh. It can also be copied
into the Saved run ID field. A repeated request ID reuses its saved execution.
For host-only review writes set LOCAL_REVIEW_ENABLED=true in the backend environment.
Compose enables review writes for its loopback-bound local demo.

## Docker setup (verified on Windows Docker Desktop on 2026-11-16)

```powershell
docker compose config --quiet
docker compose up --build --wait
# On a new migrated database with the prepared local cache, import once (repeat is a no-op).
docker compose exec -T backend python scripts/corpus_db.py ingest
Invoke-RestMethod http://localhost:8000/api/v1/health
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
docker compose exec db psql -U claimveritas -d claimveritas -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
docker compose down
```

Compose binds ports to loopback, persists DB data, waits for DB health, applies
the Alembic migrations, then starts the API and frontend. Default DB
credentials are local-demo placeholders; change them only before first volume
initialization and keep `DATABASE_URL` consistent. URL-encode special characters
in a connection URL. `down` preserves data; do not remove volumes casually.
The health route checks process liveness only; use `/api/v1/ready` for workflow
readiness or `corpus_db.py check` for detailed corpus inventory.

Docker/Compose builds and startup, PostgreSQL 17.10, pgvector 0.8.2, actual Alembic
revision `0001_vector_extension`, HTTP/render smoke and database restart persistence
passed at the G0 checkpoint. G2 adds `0002_corpus_storage` and seven corpus tables.
G6 adds `0003_runs_reviews`; G7 adds `0004_workflow_runs`.
`scripts/docker_smoke.py` is read-only and accepts these known migration checkpoints;
from G2 onward it also checks the complete imported corpus. It does not start
services or migrate them.
See the [readiness report](docs/readiness-2026-11-16.md). Remaining provider-account
checks do not require or authorize a live model call during local DB preparation.

## G2 corpus import (local CPU only)

Use `127.0.0.1` in the host `.env` database URL to match Compose's IPv4 binding.
Initial model preparation downloads 67,411,943 bytes from the immutable public model
revision pinned in `data/embedding_model.json`. The cache is ignored by Git, excluded
from Docker images, and mounted read-only into the backend. No OpenAI key is needed.

```powershell
# Start/migrate the stack as above, then from the repository root:
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py prepare-model
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest  # verified no-op
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py check
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py inspect
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py diagnose
# Container uses the same frozen snapshot and host model cache:
docker compose exec backend python scripts/corpus_db.py check
# Optional: rebuild only the existing English GIN index, preserving all source rows:
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py reindex
# Opt-in checks; disposable DB schemas and existing local CPU cache:
Set-Location backend
.\.venv\Scripts\python.exe -m pytest tests/integration --run-db --run-model
```

`check` compares original source/provenance, reference classifications, chunk coverage,
model profile and 384-dimensional vectors. A rerun never updates immutable rows;
`ingest --recompute` regenerates vectors only to compare them. Missing/corrupt model
files fail with instructions to prepare the cache explicitly. See the
[schema, configuration and recovery notes](docs/g2-verification.md).
The two `diagnose` queries remain independent storage sanity probes. For G3 hybrid
retrieval and inspected-reference paths, use the commands below.

## G3 search and reference paths

```powershell
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'quality management system'
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'Article 6(2)' --mode lexical --no-follow
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'technical documentation prepared before placing a system on the market'
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'quality management system internal control conformity assessment' --seed ART_43_P2
# After rebuilding the backend image:
docker compose exec backend python scripts/retrieve.py 'technical documentation'
```

Search returns independent lexical/dense lists, at most 40 distinct candidates,
the top five RRF results, and up to ten linked sections within two reference hops.
Dense search ranks stored chunks and retains original section/chunk provenance.
Only the 12 audited occurrences are traversable. Containment steps into descendants
are explicitly distinguished from legal references. The default cosine floor 0.35
is a development heuristic. Raw scores/RRF are not probabilities or legal judgments.

Use `--mode semantic` for dense-only search, `--no-follow` to disable expansion, and
`--limit` (1–20) to adjust displayed search results. Lexical-only without expansion
needs no encoder. Full source text is returned for inspection; it is not a verified
quotation. G7 integrates these tools into the source-checked workflow API/UI. See
[algorithms, bounds, diagnostics and sample paths](docs/g3-verification.md).

## G4 quotation verification

With the imported G2 database running, supply the full section ID and either a phrase
or Python code-point offsets. Explicit offsets select a particular occurrence.

```powershell
$section = 'EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1'
.\backend\.venv\Scripts\python.exe scripts/verify_quote.py $section --start 30 --end 100
.\backend\.venv\Scripts\python.exe scripts/verify_quote.py $section --text 'The technical documentation of a high-risk AI system shall be drawn up'
```

Success prints the original slice, section and root offsets, edition, source link and
hashes. A rejected proposal exits with status 1 and a reason code. The CLI reads
the pinned snapshot and local PostgreSQL without loading an encoder or calling a model.
See the [G4 matching rules, retrieval adapter and serialization contract](docs/g4-verification.md).

## Contracts and checks

The G5 workflow can be inspected with explicit mock-response fixtures against
the existing local PostgreSQL corpus and cached CPU encoder.

```powershell
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-direct.json
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-retry.json
.\backend\.venv\Scripts\python.exe scripts/run_workflow.py scripts/fixtures/g5-review.json
docker compose up -d --build --wait backend
docker compose exec -T backend python scripts/run_workflow.py scripts/fixtures/g5-direct.json
```

Each scenario file supplies the input and every model response. The runner uses a
disposable process with a 90-second deadline, one retry per atomic claim and fresh
G4 citation checks before output. It returns structured tool events, original
source quotations and clearly labelled mock judgments. A completed run exits 0,
including completed review/insufficient outcomes. A failed run exits 1. This CLI
requires the G2 database and cache. The unit suite uses synthetic local tools.
See [workflow contracts, limits and actual results](docs/g5-verification.md).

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

| Route | G7 behavior |
|---|---|
| `GET /api/v1/health` | 200 liveness JSON |
| `POST /api/v1/verify` | Runs LangGraph with real source tools and an explicit mock assessment scenario |
| `GET /api/v1/runs/{run_id}` | Loads a saved run with freshly verified citations and review history |
| `GET /api/v1/runs/{run_id}/evidence` | Returns verified evidence |
| `POST /api/v1/results/{result_id}/reviews` | Appends a local review when explicitly enabled |
| `GET /api/v1/ready` | Validates database/migration, frozen corpus and pinned CPU cache |

Errors use a stable `error.code` / `error.message` envelope. G4 checks evidence on
graph output, persistence and saved-result reads. Running and failed runs are
explicit. After a timeout, load the saved ID before resubmitting.
Development probes with actual trace output are available through
`backend/.venv/Scripts/python.exe scripts/g7_smoke.py`. Use `--reload` to verify
the recorded results after a restart. See the G7 report for commands and limitations.

## Troubleshooting and limits

- Missing Docker: install/start Docker Desktop yourself, then reopen a terminal and
  check `docker version` / `docker compose version`. No system installation is performed by G0.
- Frozen dependency mismatch: regenerate the relevant lockfile deliberately, review
  changes, and rerun checks; do not bypass the lockfile in CI or Docker.
- Disabled reviewer writes return 403. Enable them only for the local single-reviewer demo.
- Missing model cache: no cache is needed for normal offline foundation/unit tests.
  Real inference requires explicit `prepare-model`; cached inference makes no downloads.
- Database corpus readiness is separate from process liveness.
  No final benchmark, legal accuracy or application quote-integrity performance
  claims can be made from source parsing checks.

Research and decision-support prototype; **not legal advice or compliance certification**.
Quote integrity and model interpretation are separate guarantees. See [budget](docs/budget.md)
for the $100 cap and actual costs. G8 requires separate approval.
