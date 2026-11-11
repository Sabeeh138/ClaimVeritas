# ClaimVeritas architecture

Status: G0 foundation only. The authoritative delivery contract is [plan.md](../plan.md).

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

Only the health endpoint, typed contracts, synthetic preview, extension migration and
offline budget guard exist in G0. The diagram describes the target, not implemented behavior.

The critical path is G0 → G1 corpus → G2 persistence/indexing → G3 retrieval/traversal
→ G4 quote integrity → G5 orchestration → G7 integration → G8 evaluation → G9 submission.
G6 frontend/API work can start after G0 contract approval, independently of G1–G5.
We stop after G0 for approval in this session.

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
