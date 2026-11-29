# ClaimVeritas architecture

G8's host-local trial CLI reuses G5/G3/G4 and `WorkflowService` storage through
mode-specific identity/audit/response hooks. Pacing occurs before HTTP timing and
waits 65 seconds after a response completes; independent 15-second HTTP and
240-second worker boundaries remain in force. Hosted identities exist only in
the scoped CLI; normal API contracts remain mock-only and reject hosted rows.
Fresh owner quota proof plus a separately bound one-shot approval is required;
the current live gate remains blocked. See [scoped CLI report](g8-scoped-cli-trial.md).

G8's scoped offline optimization profile adds lossless containment-based source
window packing and a pinned local GPT-OSS token estimator. A separate version-2
three-request journal enforces per-stage/total estimates and quota windows; it
does not reinterpret old byte-bound plans or enable hosted inference. Internal
`Limits.max_reformulations` defaults to one; this diagnostic sets zero and abstains
on insufficient evidence. Original G3/G4, model output schemas, persisted source
provenance and API/frontend contracts are unchanged. See
[optimization verification and limitations](g8-groq-optimization.md).

G8-B3 adds an injected offline Groq workflow profile (120B/low) that exercises
production HTTPS bytes with in-memory replies. G3/G4, graph routes and public API
contracts stay unchanged. Safe provider audit metadata is validated at graph,
storage and read boundaries. Complete source windows/citations go to the model;
duplicated search-path/ranking metadata stays in graph/API state. Normal app
selection still uses the offline model; there is no new live endpoint. See
[G8-B3 verification](g8-b3-verification.md) and the
[separate live-admission/usage-journal requirements](g8-b3-live-trial-plan.md).

Status: G0–G7 integrated offline application.
The authoritative contract is [plan.md](../plan.md);
[G7 verification](g7-verification.md) records the current acceptance checks.

```mermaid
flowchart TD
  UI[Next.js / React / TypeScript / Tailwind] --> API[FastAPI / Pydantic v2]
  API --> GRAPH[LangGraph finite state machine]
  GRAPH --> RET[Lexical + CPU semantic search / RRF]
  RET --> DB[(PostgreSQL 17 + pgvector)]
  GRAPH --> QUOTE[Deterministic source-span verifier]
  QUOTE --> DB
  GRAPH --> LLM[GroqCloud gpt-oss-120b preferred - hosted calls disabled]
  API --> REVIEW[Append-only local review service]
  REVIEW --> DB
```

The diagram describes the target workflow. Implemented components are the health endpoint,
typed contracts, synthetic preview, offline budget guard, frozen source parser and G2
PostgreSQL/CPU embedding ingestion, hybrid search, audited reference traversal and quotation
verification. LangGraph connects these tools with scripted mock assessments.
Persisted API/UI runs now invoke LangGraph and the real source tools. Hosted-provider
transport remains disabled and the hosted model is explicitly mocked.

The critical path is G0 → G1 corpus → G2 persistence/indexing → G3 retrieval/traversal
→ G4 quote integrity → G5 orchestration → G7 integration → G8 evaluation → G9 submission.
G6 frontend/API work can start after G0 contract approval, independently of G1–G5.
G7 stops for approval before G8.

The future workflow decomposes at most five claims, retrieves ranked candidates,
follows checked references at most two hops (ten extra sections per claim), selects
and verifies original spans, then assesses evidence. Weak retrieval permits one
reformulation per claim. Failure, conflict or ambiguity produces review/abstention.
G5 enforces per-claim retries, graph steps, call allocations and an isolated-process deadline.

Quote integrity proves only that a substring exists in the pinned source. It does
not prove entailment, legal accuracy, applicability dates or completeness. Store and
render these judgments separately. Offsets use Python Unicode code points with an
exclusive end; frontend displays the returned quote rather than slicing UTF-16 text.

G2 owns tables/migrations for documents, sections and checked edges. Later revisions
add runs, atomic results, spans and append-only reviews. Reviews never mutate the
original machine verdict. No live search, second corpus, external vector DB, accounts,
streaming or autonomous agent swarm is part of the MVP.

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
preview checks its own synthetic source before rendering a quote block. Later
run persistence and API integration must call the backend serializer on read.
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
mock scenarios. Future HTTP integration must retain the process/deadline boundary
and source revalidation. The [G5 report](g5-verification.md) records state fields,
node contracts, the transition diagram, failure behavior and measured checks.

## G6 application boundary

Next.js uses a same-origin server proxy to call the FastAPI fixture adapter.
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
