# ClaimVeritas architecture — presentation checkpoint, 2 December 2026

The implemented system has two clearly separated demonstration modes:

- **Current workspace:** Next.js → FastAPI → bounded G5 LangGraph with explicit
  scripted mock assessments, actual G3 retrieval/audited traversal/G4 quotations
  and PostgreSQL persistence. The normal API refuses global live inference.
- **Historical real-provider view:** Next.js `/presentation` → GET
  `/api/v1/presentation/art11` → read-only PostgreSQL reader for the original
  accepted OpenAI UUID. It reuses the hosted audit schema, common G4 read/serializer
  and audited-path checks, but never invokes a worker, model or authorization grant.

OpenAI `gpt-6.1-sol` / low is the preferred hosted adapter; Groq and all historical
experiments remain preserved. One separately authorized scoped CLI run completed
three real model stages, SUPPORTED routing and exact save/read-back. It used 45 s
per-request / 360 s worker bounds and at least 65 s between responses. Historical
Groq profiles used different bounds; they are not current defaults. The successful
run's single-use allocation is consumed/nonresumable. Main Compose stays offline.

```mermaid
flowchart TD
  UI[Next.js current offline workspace] --> API[FastAPI / Pydantic]
  API --> GRAPH[Bounded LangGraph state machine]
  GRAPH --> RET[PostgreSQL FTS + CPU FastEmbed / RRF]
  RET --> DB[(PostgreSQL 17 / pgvector)]
  GRAPH --> REF[12 audited occurrences / at most 2 hops]
  REF --> DB
  GRAPH --> QUOTE[G4 deterministic source-span verification]
  QUOTE --> DB
  GRAPH --> MOCK[Structured offline model adapter]
  CLI[Separately authorized scoped CLI] --> GRAPH
  GRAPH -. Scoped hosted execution only .-> LLM[OpenAI gpt-6.1-sol / low]
  GRAPH --> SAVE[Validated verdict / append-only persistence]
  SAVE --> DB
  UI --> REVIEW[Local append-only reviewer decision]
  REVIEW --> DB
  HIST[Next.js historical presentation view] --> READ[Fixed-run GET / read-only DB]
  READ --> DB
  READ --> QUOTE
```

The graph processes at most five atomic claims in order. It retrieves, follows
only checked explicit references, selects original-text spans, invokes G4,
assesses verified evidence and deterministically routes the verdict. Weak evidence
can permit one query reformulation per atom under normal G5 limits. Conflict,
uncertainty and invalid processing route to review. An isolated process and budgets
bound execution; there is no autonomous swarm or unrestricted model-generated tool code.
The successful three-request diagnostic explicitly disabled reformulation.

Strict schemas cover decomposition, span selection, assessment and reformulation.
Hosted HTTP retries/fallback are disabled in the controlled experiments. Embeddings
remain local CPU FastEmbed `BAAI/bge-small-en-v1.5` / 384 dimensions, with pinned
cache and lossless chunk provenance. No external vector DB or additional corpus
is introduced.

G4 proves exact quotation/source/offset integrity, **not legal entailment**. Offsets
are Python Unicode code points, end-exclusive. The frontend renders the returned
original string instead of reslicing UTF-16 text. The historical view reuses the
same result cards with reviewer controls disabled and a prominent recorded-live
notice; normal mock-only API/parser behavior remains isolated.

Review writes require the existing explicit local setting and approved loopback
browser origins; they append an override/note and preserve the original suggestion.
This is a local student MVP, not production authentication or multi-user hosting.
The historical milestone is not modified during presentation rehearsal.

G0–G7 engineering, G8 provider safeguards and one real-provider success are preserved.
G8 final human gold and twenty-case evaluation remain incomplete. A general live
benchmark runner and unrestricted hosted UI are not implemented. Owner-authorized
December 2–6 presentation preparation does not mark those criteria complete.
See [demo runbook](presentation-demo-runbook.md), [evidence ledger](presentation-evidence.md)
and [remaining checklist](presentation-checklist.md). The detailed G2–G7 boundaries
below describe the existing modules and remain relevant.

## G2 storage boundary

`app.ingestion.snapshot` validates all frozen G1 bytes before persistence.
`app.ingestion.embeddings` validates the pinned model cache, partitions long sections
into lossless token-bounded spans, and runs FastEmbed on CPU. `app.ingestion.storage`
maps provenance, imports atomically, and compares every immutable row on reuse.
`scripts/corpus_db.py` supplies explicit preparation/import/check/diagnostic commands.

Alembic `0002_corpus_storage` owns seven tables and the filtered
`verified_section_references` view. Diagnostics have no target FK; unreviewed
candidates never enter that view. G3 reads this view against the frozen audit allowlist.
One source section remains one stable row, including long roots and their children.
Separate chunk vectors preserve all input text; normalized token-weighted means
provide a 384-dimensional vector per section. There is an English GIN index and
exact cosine SQL for storage sanity probes; no approximate index is needed.

## G3 retrieval boundary

`app.retrieval.repository` validates the G2 snapshot and runs parameterized lexical
and chunk-cosine SQL. `ranking` recognizes explicit identifiers and performs RRF
(k=60). `service` exposes independent rankings, a <=40 candidate pool, default top
five and separately ranked reference additions. `traversal` follows the 12 frozen
inspected occurrences only, <=2 legal hops and <=10 additional sections, with
explicit downward containment steps and visited sets. `scripts/retrieve.py` runs
these interfaces in a read-only repeatable-read transaction with bounded SQL time.

No stored rows or embeddings change. No quotation/verdict is asserted by retrieval.
Full contracts, ranking choices,
sample paths and known recall limitations are in [G3 verification](g3-verification.md).

## G4 quotation boundary

`app.verification.quotes` maps normalized matches to half-open Unicode code-point
offsets. `QuoteVerifier` binds an explicit section ID or G3 hit to a PostgreSQL
row and checks it against the pinned snapshot. Its `serialize` method rereads
the row, rebuilds the citation and rejects discrepancies before returning evidence.
The read-only CLI uses this path for regulatory text. The standalone fixture
preview checks its own synthetic source before rendering a quote block. Current
run persistence, saved API reads and the historical view call the backend serializer.
See the [G4 rules and verification evidence](g4-verification.md).

## G5 workflow boundary

`app.workflow.schemas` defines validated graph state and model outputs.
`nodes` implements decomposition, retrieval, traversal, source-span selection,
assessment, routing, reformulation, review and final source revalidation.
`graph` compiles the explicit LangGraph edges. `tools` adapts G3/G4 without
changing their storage or trust policies. `offline` opens read-only database
dependencies with the cached encoder and G0 mock model. `runner` contains
synchronous execution in a spawned process with a parent-enforced wall deadline.

The graph handles each atomic claim in input order. Only insufficient evidence
can lead to one alternative query. Conflict, uncertainty and invalid model/tool
output route to review. Final evidence passes G4 serialization again.
The returned internal report includes attempt rankings, original citations and
observable trace events. `scripts/run_workflow.py` exercises that path with JSON
mock scenarios. Current G7 HTTP integration retains the process/deadline boundary
and source revalidation. The [G5 report](g5-verification.md) records state fields,
node contracts, the transition diagram, failure behavior and measured checks.

## G6 application boundary

The historical G6 implementation uses a same-origin server proxy to the FastAPI
fixture adapter; current G7 submissions use the workflow service described below.
PostgreSQL stores runs, ordered atomic results, complete G4 evidence proofs and
append-only reviewer decisions. The API revalidates quotations against the pinned
source on writes and reads. The responsive client renders individual outcomes,
original quotations, direct official links and review history. Local reviewer
writes require an explicit setting and approved loopback browser origin.
The historical G6 adapter remains for regression compatibility.

## G7 integrated execution boundary

The production API constructs `WorkflowService`, which reserves a running UUID,
uses the G5 isolated worker with shared real corpus dependencies, and finalizes
source-validated results in one transaction. Original text, retries, attempts,
rankings, full reference/containment paths, trace and usage survive persistence.
G4 proofs and audited path occurrences are rechecked on every saved result read.
Run transitions are guarded by migration `0004_workflow_runs`.

The explicit offline model scenario controls mock judgment behavior. It selects
offsets solely from actual retrieved windows. The default insufficiency route
performs at most one retry. The UI retains run IDs in the URL, restores saved
results on refresh and displays runtime and call counts. Interrupted reservations
expire on read. Per-process admission and request IDs bound concurrent/duplicate
work. Full contracts, trace examples, failure handling and test evidence are in
[G7 verification](g7-verification.md).
