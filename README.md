# ClaimVeritas

An Agentic AI research MVP for checking short regulatory claims against a frozen
English EU AI Act subset. It returns per-claim verdicts, original source quotations,
retrieval paths and append-only human review. **Not legal advice or compliance certification.**

The working local demo is preserved. The original saved OpenAI milestone remains
available. A new normal-web hosted smoke also completed all three actual OpenAI
stages, G4 and PostgreSQL read-back (3,931 tokens, $0.012006 standard estimate);
its session is closed and new submissions default to mocks again.
[Actual web validation](docs/live-web-smoke-2026-12-03.md) is an engineering milestone,
not benchmark accuracy. Exploratory AI-only references are frozen. A real benchmark attempt stopped
safely after one completion and one decomposition failure; eighteen cases were not run. See [definition-of-done audit](docs/final-requirements-audit.md) and
[final integration verification](docs/final-mvp-verification.md).

## Modes and architecture

- **Default offline/mock:** actual G3 retrieval, audited references, G4 exact quotes,
  LangGraph and PostgreSQL; visibly scripted assessments, no API credits.
- **Bounded local OpenAI:** the same normal web/API pipeline, 1–5 atoms, one optional
  evidence-driven reformulation per atom. Disabled until fresh owner authorization,
  ignored local configuration and durable session spending controls are in place.
- **Authentic saved result:** [localhost presentation viewer](http://127.0.0.1:3000/presentation),
  a read-only original OpenAI execution; no inference on refresh.

Next.js/React/TypeScript → FastAPI/Pydantic → bounded LangGraph → PostgreSQL FTS +
local CPU FastEmbed/pgvector + RRF → twelve audited references (≤2 hops) → deterministic
G4 quotation verification → structured assessment → deterministic verdict → persistence/review.
No hosted embeddings, public paid endpoint, automatic provider fallback or HTTP retries.

## Prerequisites

Python 3.11; uv 0.13.7; Node.js 24/npm; Git; Docker Desktop with Linux containers/WSL 2.
Dependencies are pinned in `backend/uv.lock` and `frontend/package-lock.json`.
First setup requires dependency/container access and the public pinned embedding cache.
Subsequent offline runs need the existing cache, not a new download.

## Reproducible setup — PowerShell, repository root

```powershell
# Copy only if .env does not already exist; never overwrite an existing key/configuration.
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
uv sync --project backend --frozen --extra dev
npm --prefix frontend ci
# Inspect/edit .env locally. Keep LIVE_LLM_ENABLED=false and APP_INFERENCE_MODE=mock.
docker desktop start
docker compose config --quiet
docker compose up -d --build
```

On a **new empty database**, after restoring the pinned `.cache/fastembed` files,
import the frozen corpus once. Ingestion is idempotent and refuses divergent source
or existing data. Do not use a seed/reset command to repair historical data.

```powershell
# First-machine model setup only: downloads public pinned CPU model files, not an API call.
# Skip this when the verified cache already exists.
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py prepare-model
.\backend\.venv\Scripts\python.exe scripts/ingest.py --check
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py ingest
.\backend\.venv\Scripts\python.exe scripts/corpus_db.py check
.\backend\.venv\Scripts\python.exe scripts/docker_smoke.py
```

Open [the workspace](http://127.0.0.1:3000), [API documentation](http://127.0.0.1:8000/docs),
[health](http://127.0.0.1:8000/api/v1/health) and
[readiness](http://127.0.0.1:8000/api/v1/ready). Ports bind only to loopback.
A new ingestion does **not** recreate historical hosted runs; use a genuine private
backup or the explicitly labelled saved assets when that result is unavailable.
Never run `docker compose down -v` or prune persistent volumes.

Host development alternative (database still in Docker):

```powershell
# Terminal 1, from backend/:
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
# Terminal 2, from repository root:
npm --prefix frontend run dev
```

On Linux/macOS replace Windows Python executable paths with `backend/.venv/bin/python`.
No API key is needed for mock mode. Review writes are local-only: Compose enables
`LOCAL_REVIEW_ENABLED`; host development may opt in explicitly.

## Source, retrieval and quotation integrity

Original English Official Journal Regulation (EU) 2024/1689, 12 July 2024.
347 sections in fifteen articles and five annexes; stable original text/IDs;
347 section vectors / 375 chunks, BAAI/bge-small-en-v1.5, 384 dimensions on CPU.
Only twelve exact audited reference occurrences traverse; 112 unreviewed and
57 diagnostics cannot become trusted edges. FTS uses PostgreSQL ranking, not BM25;
RRF ranks are not probabilities. [Corpus/provenance](docs/corpus.md).

G4 returns original text with Python code-point [start,end) offsets and rechecks
quotes on persistence/read. A verified quotation proves source integrity, not
legal entailment. Narratives and source quotations remain visually distinct.

```powershell
.\backend\.venv\Scripts\python.exe scripts/retrieve.py 'technical documentation' --mode hybrid
.\backend\.venv\Scripts\python.exe scripts/verify_quote.py --help
```

## Hosted operation and evaluation

[Hosted mode and safeguards](docs/hosted-application.md) documents explicit session
preparation, fresh owner account proof, digest-bound approval and optional Docker
override. An API key or `LIVE_LLM_ENABLED=true` alone cannot authorize requests.
Do not enable hosted mode or run paid commands before separate owner approval.

Hosted POST returns HTTP 202 and a run UUID; the frontend polls saved state instead
of holding a multi-minute proxy request. GET polling never dispatches. A browser
failure means **load the saved UUID**, not create a replacement paid run.

The owner selected [source-grounded dual-model AI-annotated exploratory references](evaluation/exploratory-v1/README.md).
All forty original judgments and batch lineage are retained; AI source adjudication
resolved structure and froze twenty references before evaluation. These are **not
independent human gold or human-validated labels**. Older human protocols are
preserved and their unmet requirements disclosed.

[Actual partial benchmark](docs/g8-real-benchmark-partial.md): CV-01 completed
SUPPORTED with G4/persistence/read-back; CV-07 failed decomposition input-span/
coverage validation. Four HTTP-200 calls used 2,281 tokens ($0.007986 standard
estimate). All three approved scopes closed, no retries/replacements, mock restored.
Eighteen cases remain NOT_EXECUTED, so this is **not a completed benchmark**.

[Actual status tables and clearly marked graphs](evaluation/results/exploratory-v1-partial/README.md)
retain every failure and missing case. Frozen references/production code are unchanged;
no annotation or prompt was tuned after seeing results. The next decision is an
offline generic offset/coverage investigation, then any newly authorized versioned
execution. Stopped manifests must never be reset or silently reused.

## Verification

```powershell
.\backend\.venv\Scripts\python.exe scripts/verify.py
# Comprehensive local DB + already-cached-model opt-ins, from backend/:
.venv\Scripts\python.exe -m pytest --run-db --run-model -ra
# Frontend/presentation contract render checks, from repository root:
node scripts/test-workspace.mjs
node scripts/test-presentation.mjs
```

Default pytest skips explicit DB/model opt-ins. Do not describe a default-only run
as comprehensive. Tests block external provider sockets and use fake HTTPS for
hosted behavior. [Database/API contracts](docs/database-api.md),
[architecture/workflow](docs/architecture.md), [provider history](docs/providers.md).

## Demonstration, backup and troubleshooting

[Demo runbook](docs/presentation-demo-runbook.md), [actual evidence/assets](docs/presentation-evidence.md),
[technical Q&A](docs/presentation-technical-qa.md), [backup/restore](docs/backup-restore.md),
[final report draft](docs/final-report-draft.md).

- DB unavailable: start Docker; inspect `docker compose ps`; apply ordinary migrations.
- Missing cache/source: restore pinned files; run the snapshot/storage checks; do not replace editions.
- Hosted admission blocked: retain flags disabled; inspect the prepared session, owner proof,
  caps and model configuration. Never reset historical request journals.
- Running/failed result: load the saved UUID; failed/interrupted execution is nonresumable.
- Missing historical viewer data: use labelled actual assets/private backup; do not fabricate a new run.
- Provider failure, unknown usage or budget stop: no HTTP retry/fallback; preserve audit and seek owner review.

The final MVP remains a local single-owner research prototype. Corpus coverage,
legal interpretation, limited evidence windows, sample size, uncalibrated qualitative
confidence, AI-reference bias and pending measured evaluation limit its conclusions. Team members remain
responsible for validation and academic disclosure of AI-assisted engineering.
