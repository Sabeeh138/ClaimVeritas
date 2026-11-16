# ClaimVeritas architecture

Status: G0/G1 foundation plus G2 corpus storage. The authoritative delivery contract is
[plan.md](../plan.md); [G2 verification](g2-verification.md) records actual checks.

```mermaid
flowchart TD
  UI[Next.js / React / TypeScript / Tailwind] --> API[FastAPI / Pydantic v2]
  API --> GRAPH[LangGraph finite state machine]
  GRAPH --> RET[Lexical + CPU semantic search / RRF]
  RET --> DB[(PostgreSQL 17 + pgvector)]
  GRAPH --> QUOTE[Deterministic source-span verifier]
  QUOTE --> DB
  GRAPH --> LLM[OpenAI gpt-6.1-sol - calls disabled]
  API --> REVIEW[Append-only local review service]
  REVIEW --> DB
```

The diagram describes the target workflow. Implemented components are the health endpoint,
typed contracts, synthetic preview, offline budget guard, frozen source parser and G2
PostgreSQL/CPU embedding ingestion. Retrieval, graph execution and assessment remain future work.

The critical path is G0 → G1 corpus → G2 persistence/indexing → G3 retrieval/traversal
→ G4 quote integrity → G5 orchestration → G7 integration → G8 evaluation → G9 submission.
G6 frontend/API work can start after G0 contract approval, independently of G1–G5.
G2 stops for approval before G3.

The future workflow decomposes at most five claims, retrieves ranked candidates,
follows checked references at most two hops (ten extra sections per claim), selects
and verifies original spans, then assesses evidence. Weak retrieval permits one
reformulation per claim. Failure, conflict or ambiguity produces review/abstention.
Graph step and wall-time bounds must be implemented and tested in G5.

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
candidates never enter that view. No graph adjacency or traversal code exists yet.
One source section remains one stable row, including long roots and their children.
Separate chunk vectors preserve all input text; normalized token-weighted means
provide a 384-dimensional vector per section. There is an English GIN index and
exact cosine SQL for storage sanity probes; no approximate index or hybrid service.
