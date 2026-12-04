# ClaimVeritas — final project report draft

**Draft updated 4 December 2026. Final benchmark results, owner validation, team review and recording
remain pending. This document does not declare the project finished.**

## Objective and scope

ClaimVeritas is a local research MVP for checking short regulatory claims against
one fixed original English EU AI Act subset. It decomposes up to five atoms,
retrieves relevant provisions, follows audited explicit references, verifies source
quotations deterministically, assesses evidence and records an inspectable result
and human review. It provides decision support, not legal advice or certification.

The implementation follows the original FAST-NUCES proposal and `plan.md`; scope
excludes arbitrary uploads, live web retrieval, public multi-user SaaS and extra
corpora. See `final-requirements-audit.md` for every original acceptance item.

## Methodology and architecture

The frozen source is original English OJ Regulation (EU) 2024/1689, 12 July 2024,
raw SHA `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
It contains fifteen selected articles/five annexes, 347 section IDs and original
text/root offsets. Local BAAI/bge-small-en-v1.5 produces 384-dimensional vectors;
347 section means and 375 lossless chunks remain unchanged.

PostgreSQL lexical ranking and pgvector chunk cosine rankings are fused using RRF
k=60. Only twelve exactly audited reference occurrences may be traversed, at most
two legal-reference hops and ten added sections; 112 unreviewed/57 unresolved or
external diagnostics cannot become trusted edges. Downward containment preserves
hierarchy without inventing legal references. Retrieval scores are not probabilities.

The bounded G5 LangGraph runs decomposition, retrieval, traversal, span selection,
G4, assessment, deterministic routing and at most one evidence-driven reformulation
per atom. OpenAI Responses strict schemas and Pydantic protect structure; G4 proves
exact original quotations/source offsets independently. Quotations are rechecked
on save/read. Legal entailment remains a model judgment. Four verdicts and a
separate review flag prevent forced confident answers when evidence conflicts.

The Next.js/FastAPI normal application supports default mocks and a separately
authorized local OpenAI mode using the same workflow. Hosted execution is
asynchronous saved-run polling, bounded by shared per-run/session request/token/
financial accounting. The general benchmark runner calls this API, not a second
model pipeline. PostgreSQL reviews append decisions without changing machine verdicts.

## Observed engineering results

The first normal-web hosted validation subsequently succeeded on 3 December:
`844229a8-a284-49f2-a5c0-1eff9e1ff0f8`, using the same development Article 11 input
but a genuinely new execution through the ordinary frontend/API/graph. All three
OpenAI requests returned HTTP 200 with strict-schema/Pydantic acceptance; G4
verified one complete Article 11(1) quotation, SUPPORTED persisted, and independent
DB/API/browser reload verified the saved result after returning to mock mode.
Actual usage: 3,413 input + 518 output = 3,931 tokens, including 339 reasoning
tokens. Standard estimate $0.012006; conservative settlement $0.022245; duration
27.477 seconds. No retries or reformulations. Its session is closed and cannot
authorize a benchmark. Full evidence: `live-web-smoke-2026-12-03.md`.

One separately authorized real OpenAI Article 11 execution completed all three
stages, returned SUPPORTED and verified both source quotations through G4 and
independent PostgreSQL read-back. Provider usage: 3,569 input + 596 output = 4,165
tokens; 333 reasoning tokens were included in output. Historical standard estimate
$0.013098; conservative usage accounting $0.023805. API latency total 24.578 seconds;
167.211-second workflow included deliberate ≥65-second pacing. No retries occurred.
This is one engineering observation and cannot establish verdict accuracy.

The actual result remains visible read-only at `/presentation`, with original
identity/usage/quotes and no new inference. Earlier failures remain preserved,
including the failed compound-claim experiment; its exact original rejection stage
remains unknown. Offline tests show that a valid multi-claim output would violate
that trial's one-claim profile, without establishing the historical cause. New
diagnostic categories distinguish schema/offset/model errors from experiment-profile
restrictions.

Offline final integration tests exercise normal hosted-mode contracts with fake
HTTPS, actual cached G3/G4, multi-claim/reformulation paths, budgets, errors and
persistence. The clean all-opt-in regression passed **786 tests, zero skips** (2,262.53 s),
including fresh isolated migration/CPU ingestion and fake-provider integration.
Detailed operational evidence is in
`final-mvp-verification.md`; default 619 passed/139 opt-in skipped was the **earlier
presentation checkpoint**, not a comprehensive all-opt-in run.

## Evaluation protocol and pending results

Twenty candidates retain six supported/four contradicted/five multi-hop/five
insufficient selection buckets. The original two-human-plus-adjudicator
protocol is preserved but unavailable. On 4 December the owner approved an explicit
alternative: two blind AI candidate reviewers (prefer different families), then
actual owner inspection/adjudication of every case. Final references will be
**AI-assisted and human-validated, not independently human-generated gold**.
Both actual AI review pairs have now been consolidated against proposed-v3:
34 historical judgments on seventeen unchanged cases and six fresh judgments on
CV-03/14/16. Original identities/context/timestamps and source/claim lineage remain
embedded. All twenty verdicts agree: eleven supported (including five multi-hop),
four contradicted and five insufficient. Eight full structured judgments agree;
eleven source-span differences and CV-10's logical-form difference remain visible.
Both AI reviewers qualify all five multi-hop cases and audited mechanical checks
pass; actual owner qualification/approval is still pending, particularly CV-12's
necessary versus contextual group and CV-14's same-paragraph audited occurrence.
No human source inspection, candidate adoption, final reference freeze or benchmark
result is fabricated. See `g8-v3-consolidation.md` and the consolidated owner sheet.
Final references must be frozen before paid execution and excluded from prompts.

Deterministic scoring reports all-case accuracy, confusion matrix, original-input
case hit@5 separately from conventional evidence recall@5, insufficient recall,
quote integrity, tool success, per-category/multi-hop evidence coverage,
review/abstention, failures, actual usage-derived cost estimates and latency.
Failures stay in denominators; zero quotations is N/A. Targets are ≥70% accuracy,
≥75% case hit@5, ≥80% insufficient recall, 100% quote integrity and ≥90% tool success.
**Actual twenty-case metric results: not yet available.** Small-sample uncertainty
and legal judgment limitations must accompany final scores.

| Final measured result | Value / source to insert after actual execution |
|---|---|
| Frozen reference checksum/provenance | PENDING actual owner decisions/adoption/freeze |
| Evaluated code/model/prompt/retrieval policy hashes | PENDING final authorized benchmark manifests |
| Cases completed/failed/incomplete | PENDING saved twenty-case index; retain every case |
| Accuracy / confusion matrix | PENDING deterministic scorer; target accuracy ≥70% |
| Original-input hit@5 / macro and micro recall@5 | PENDING scorer; target case hit@5 ≥75% |
| Insufficient-evidence recall | PENDING scorer; target ≥80% |
| Quotation integrity / tool success | PENDING scorer; targets 100% / ≥90% |
| Per-category / multi-hop necessary-group coverage | PENDING scorer and error analysis |
| Review, abstention, provider and budget failures | PENDING actual traces, not excluded cases |
| Input/output/reasoning tokens / unknown usage | PENDING provider receipts and measurement coverage |
| Estimated standard/conservative expenditure | PENDING known usage plus outstanding reservations |
| Latency p50/p95 / confidence limits | PENDING observed timings and twenty-case uncertainty |

These placeholders are deliberately not zeros or engineering-test scores. Report
AI-assisted, actually human-validated provenance if that method is completed.
A purely AI-annotated exploratory alternative would require separate owner method
approval and would not meet either independent-human-gold or actual human-validation
criteria; do not silently switch to it.

## Safety, budget and ethics

Model output cannot generate SQL/code or bypass G4. Reference/citation provenance,
immutable corpus, strict contracts and content-free errors protect the trust
boundary. API keys stay in ignored local configuration; no frontend secret or
raw rejected output/hidden reasoning is stored. Live mode is off by default and
requires a fresh digest-bound owner grant. Zero HTTP retries/fallback, concurrency
one, financial/rate/request/token limits, isolated deadlines and nonresumable
interruption handling stop uncontrolled expenditure.

The original $100 proposal cap is not an authorization to spend; present OpenAI
balance must be confirmed afresh. Historical estimated usage is recorded in
`budget.md`, not treated as a provider invoice. The earlier $0.20 web-smoke
authorization is consumed and closed. Proposed evaluation is at most $3.00 total,
starting with a separately approved batch capped at $1.00; no fresh available
balance is assumed. No paid request, hosting purchase, recharge, CI change or push
is performed by this offline consolidation phase.

Only public regulation and team-selected nonconfidential claims are intended for
evaluation. Local runs/reviews and private backups may still contain user text;
retain them locally and avoid uploading confidential claims to any hosted provider.
AI tools assisted engineering/documentation; actual team members remain responsible
for the implementation, human judgments, validation and academic-integrity disclosure.

## Limitations and final completion tasks

Coverage is a selected original edition, not current consolidated law or universal
compliance coverage. Bounded windows/rate/money/time/output limits may require
review without completing an answer. A model can interpret an authentic quote
incorrectly. Qualitative confidence is uncalibrated. Multi-hop path reachability
is not reasoning success. Offline fixtures do not measure real-model accuracy.

Before final submission: complete actual owner source inspection/approval of all
twenty consolidated judgments, settle remaining group/logical-form issues and
approve the exact candidate version;
freeze AI-assisted human-validated references; authorize staged real
benchmark; report measured failures/metrics; independently reproduce setup on a
teammate laptop; finalize this report/slides, actual 3–5-minute recording and team
rehearsal; only then freeze/tag the final release. The existing demonstrable
checkpoint remains available throughout.
