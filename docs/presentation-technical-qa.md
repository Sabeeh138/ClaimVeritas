# Technical Q&A — answers grounded in the current implementation

**Why LangGraph?** It makes the allowed states, conditional retry/review routes and
termination explicit. Pydantic validates intermediate state; limits bound steps,
tools, model calls and wall time. A graph is not itself evidence of better accuracy.

**Why lexical and semantic retrieval?** PostgreSQL full-text search and legal-ID
recognition help exact terminology/identifiers. CPU embeddings help alternate wording.
Neither guarantees relevance. G3 keeps separate rankings and combines them deterministically.

**What is Reciprocal Rank Fusion?** For a section, add `1/(60 + rank)` for each
ranking in which it appears, then sort by score with stable-ID tie breaking.
Duplicates get one vote per method. These scores are ranks, not probabilities or confidence.

**Why PostgreSQL/pgvector?** One local database stores source provenance, vectors,
references, runs, evidence and append-only review history. The small 347-section /
375-chunk corpus does not require a separate vector DB or approximate index.
Semantic search uses cosine distance over stored chunks and returns original sections.

**Which embeddings?** FastEmbed `BAAI/bge-small-en-v1.5`, pinned ONNX/cache, CPU,
384 dimensions. Local embeddings remain unchanged when hosted providers change.
Long sections have traceable chunks; quotations come from complete stored source text.

**How are references traversed?** Only twelve explicitly audited occurrence IDs,
with direction and provenance, at most two reference hops and ten additional sections
per claim. Downward containment connects roots/children; it is not a new legal edge.
Cycles/duplicate paths are bounded. 112 unreviewed candidates and 57 diagnostics
cannot silently become trusted edges.

**Does reaching Article 9 prove multi-hop reasoning?** No. The accepted run reached
it through Annex IV, but its final citations were direct Article 11 evidence.
Genuine multi-hop evaluation needs independently qualified, jointly necessary premises,
correct assessment and verified final evidence—not merely a traversed path.

**How are hallucinated quotations prevented?** G4 checks an explicitly identified
stored section, preserves character mappings for narrowly defined whitespace/quote-mark
normalization and returns the original slice. It rejects fuzzy/semantic matches,
wrong sources, ambiguous occurrences and bad offsets. Serialization and read-back
recheck source/provenance. Frontend renders returned strings rather than UTF-16 slicing.

**Can G4 prove the legal conclusion?** No. It proves that particular words occur
at particular offsets in the pinned source. Entailment, applicability, exceptions
and completeness require separate assessment and human scrutiny. It is not certification.

**What are the verdicts and confidence?** SUPPORTED, CONTRADICTED,
INSUFFICIENT_EVIDENCE and NEEDS_REVIEW. Assessment confidence is qualitative
`adequate` or `uncertain`, not a calibrated probability. Conflict/uncertainty and
invalid processing route to review rather than a confident answer.

**What happens with insufficient evidence?** Normal G5 can reformulate once per
atomic claim and retrieve again; it then terminates with insufficiency/review as
appropriate. Missing evidence is not contradiction. The accepted live trial used
zero reformulations under its distinct three-request authorization.

**What makes this agentic rather than ordinary RAG?** Decomposition, explicit
multi-stage tool orchestration, audited traversal, model span selection, deterministic
verification, conditional reformulation and review routing. Python controls the
graph; there is no autonomous swarm or arbitrary model-executed SQL/code.

**Why OpenAI instead of Groq?** Both adapters and historical experiments remain.
The owner obtained OpenAI credits and selected `gpt-6.1-sol`; its strict Responses
workflow completed one authorized end-to-end run. Groq low-reasoning decomposition
also succeeded historically. We have no comparative provider accuracy benchmark
and do not claim one is universally better. There is no automatic provider fallback.

**What does today's frontend really execute?** New submissions use explicitly
scripted mock assessments with actual G3/G4 and persistence. `/presentation` reads
the original hosted OpenAI result with fresh source/path validation and no inference.
The hosted pipeline was executed through a separately authorized scoped CLI, not
an unrestricted public live-model endpoint. These modes are labelled separately.

**How do you measure accuracy?** Against frozen, independently annotated/adjudicated
human references. The 20-case scorer includes failures in denominators, reports
retrieval hit/recall@5, insufficient recall, quote/tool integrity, review/failure
rates, usage/cost/latency and descriptive intervals. Human labels are incomplete;
we do not have a final accuracy percentage. One supported case is not 100% accuracy.

**How are cost and failures controlled?** Hosted experiments require separate
digest-bound single-use grants and durable per-request reservations. No HTTP retries
or fallback; concurrency one. Provider/schema/usage/budget/deadline failures stop
safely and remain recorded. Timeouts do not authorize re-dispatch of consumed grants.
Main Compose blocks hosted calls; current credit/headroom must be freshly checked
before any separately approved new experiment. Dashboard budget warnings are not hard caps.

**Can the user change the machine verdict?** A local reviewer appends an override
and note; the original machine verdict remains. This local/student workflow has
no production authentication or multi-user access controls. We demonstrate reviews
on a new mock rehearsal run, not on the protected real-provider milestone.

**Why 167 seconds for one simple claim?** The three model requests totalled
24.578 seconds, with deliberate ≥65-second response-end spacing between calls
under the experiment's approved safeguards. It is not an unpaced latency benchmark.
Loading the saved result today does not repeat those model requests.

**What if the API/network fails during presentation?** Read the cached historical
JSON and actual screenshots, explicitly labelled as snapshots. Current local mock
mode needs no internet after images/model cache are prepared. Do not improvise a
paid request, fake a response or delete the database volume.

**Main limitations?** A partial original edition, limited audited edge set,
model-dependent legal interpretation, small non-held-out/unadjudicated benchmark,
only one complete real-provider success, and a local MVP rather than production SaaS.
Remaining general hosted UI/benchmark execution and independent-machine rehearsal
must not be described as already completed.
