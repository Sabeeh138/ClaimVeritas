# ClaimVeritas — final project report draft

**5 December 2026. Recovery evaluation ended after nine predictions and one failed case. Ten cases were unexecuted. The complete twenty-case evaluation remains open.**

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

## Recovery benchmark measurements

10/20 saved, 9 valid completions, 1 failed and 10 unexecuted. This recovery cohort used the normal OpenAI workflow after a generic correction to derive claim offsets from unique exact passages. All twenty scheduled cases were bound to the same implementation, frozen references and scoring rules. Earlier partial-run predictions contributed zero observations.

| Measure | Observed | Proposal target | Comparison |
|---|---:|---:|---|
| Verdict agreement with AI references | 7/20 (35.0%) | ≥70% | Below target |
| Initial retrieval hit@5 | 8/15 (53.3%) | ≥75% | Below target |
| Insufficient-evidence recall | 0/5 (0.0%) | ≥80% | Below target |
| Quotation integrity | 17/17 (100.0%) | ≥100% | Met |
| Tool execution success | 54/54 (100.0%) | ≥90% | Met |

Micro retrieval recall@5 was 9/22 (40.9%), with macro recall 46.7%. Multi-hop necessary-evidence coverage was 0/5 (0.0%). The review rate was 2/20 (10.0%) and abstention was 1/20 (5.0%). Measured worker latency was 18.011 seconds at p50 and 29.049 seconds at p95.

28 requests used 24,126 known input and 3,660 known output tokens. Standard usage-derived expenditure was $0.084852. Conservative settlement was $0.157230, with 0 unknown requests and $0.000000 outstanding.

The frozen references were produced by two AI reviewer tracks and AI-assisted adjudication. They have no independent human validation. Shared model-family bias, development exposure and a sample of twenty limit generalization. [Case results, confusion matrix and figures](../evaluation/results/recovery-v2/README.md)

CV-17 completed decomposition, retrieved five sections and followed audited references to four more. The normal workflow then denied admission for evidence selection. Its only dispatched request returned HTTP 200. A read-only reconstruction using the saved attempt, frozen sections and production serializer produced 24,450 UTF-8 bytes. With the required 512-unit framing allowance, selection needed 24,962 units against its 24,064-unit ceiling. The same procedure reproduced the recorded 9,927-unit bound for CV-02. These are conservative allocation units. The rejected selection never reached the provider and has no actual token usage.

Seven of nine emitted verdicts agreed with the AI references (77.8%). The primary agreement measure includes all 20 scheduled cases (35%, Wilson 95% interval 18.1–56.7%). The confusion matrix’s FAILED column includes one attempted failure and ten unexecuted cases. The five insufficient-evidence references have no required retrieval identifier and are excluded from hit@5. Quotation and tool denominators include checks actually observed. One completed NEEDS_REVIEW and the failed run routed to review. Only the completed run contributes an abstaining prediction.

CV-07, which failed in the earlier pilot, completed and agreed with the contradicted reference in this cohort. CV-11 and CV-12 matched the multi-hop reference verdicts but fell short of the required evidence groups and audited paths. CV-14 returned NEEDS_REVIEW for a supported reference. CV-16 returned CONTRADICTED for an insufficient-evidence reference. The reference concerns evidence available in the frozen subset. A reference verdict match and complete multi-hop support are scored separately.

All three authorizations closed. The API returned mock mode. All ten saved results matched their execution exports after closure. The default backend returned HTTP 500 on the separate accounting route with the private session journals unmounted. Comparing each exported receipt with its durable host journal verified all ten ledgers without re-enabling hosted mode. The frozen source, seven corpus tables, historical rows and previous evaluation artifacts passed the checkpoint integrity check.

[Measured figures and case-level outcomes](../evaluation/results/recovery-v2/report.html) · [Printable local slides](../evaluation/results/recovery-v2/presentation.html)

## Evaluation protocol and historical pilot

Twenty cases retain six supported/four contradicted/five multi-hop/five
insufficient selection categories. The original independent-human protocol and
the later AI-assisted human-validation protocol remain archived. The owner
explicitly selected a separately versioned **source-grounded dual-model AI-annotated
exploratory** method because human reviewers/validation are unavailable.

The final reference set is frozen before evaluation: protocol
`dual-model-ai-exploratory-v1`, provenance
`ai_annotated_exploratory_not_human_validated`, checksum
`2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`.
It embeds 34 historical and six fresh judgments with original identities/context/
time/hash lineage. Both AI tracks agreed on all twenty verdicts; this is reviewer
agreement, **not system benchmark performance**. The coding assistant performed
source-grounded structural adjudication, not a third independent review. CV-10 is
a conjunction; CV-12 retains Article 11 as context and Annex IV/Article 9 as the
necessary groups. All five multi-provision cases use existing audited paths.

The references are **neither independently human generated nor human validated**.
Original human-reference criteria remain unmet; this is a transparent methodological
deviation, not proof that the original gold-standard requirement was satisfied.
Shared-model/training-data bias, correlated error, coding-assistant/development
exposure, artificial negatives, overlapping topics, reported but unauthenticated
review contexts/model identities and twenty-case uncertainty limit conclusions.
No reference answer is passed into the evaluated application. Model/prompts/G3/G4
and scoring equations are fixed before the three prepared batches. See
`evaluation/exploratory-v1/README.md` and `g8-exploratory-execution.md`.

Deterministic scoring reports all-case verdict agreement with AI references, confusion matrix, original-input
case hit@5 separately from conventional evidence recall@5, insufficient recall,
quote integrity, tool success, per-category/multi-hop evidence coverage,
review/abstention, failures, actual usage-derived cost estimates and latency.
Failures stay in denominators; zero quotations is N/A. Targets are ≥70% accuracy,
≥75% case hit@5, ≥80% insufficient recall, 100% quote integrity and ≥90% tool success.
**The earlier pilot stopped after two cases.** On 5 December the owner
authorized all three exact manifests and confirmed account readiness. CV-01
completed as SUPPORTED through all three OpenAI stages, G3/G4 and PostgreSQL
read-back. CV-07's HTTP-200 decomposition passed schema/Pydantic but failed exact
input text/offset validation (`decomposition_offsets_invalid`). All execution
stopped; eighteen cases were not run. No prompt/model/retrieval/reference change
or retry was made. All scopes are closed and mock mode restored.

| Observed or diagnostic result | Actual value / limitation |
|---|---|
| Coverage | 2 attempted, 1 valid completion, 1 failure, 18 NOT_EXECUTED |
| AI-reference agreement | Raw fixed denominator 1/20 = 5%; incomplete, not full-model accuracy |
| Initial retrieval hit@5 | 2/15 = 13.33%; both attempted probes hit |
| Micro / macro recall@5 | 2/22 = 9.09% / 13.33%; missing cases retained |
| Insufficient recall / multi-hop coverage | 0/5 each; neither category executed, so targets unmeasured |
| Quotation integrity | 1/1 = 100%, one observed quotation only |
| Tool success | 4/4 = 100%, CV-01 graph tools only |
| Safe review routing / valid completion abstention | 1 failure routed to review; no valid model abstention |
| Actual provider requests | 4, all HTTP 200; schema/Pydantic accepted; no retries/fallback |
| Input / output / total tokens | 1,853 / 428 / 2,281 |
| Reasoning tokens | 239, already included in output |
| Standard estimate / conservative settlement | $0.007986 / $0.013545; not a queried invoice |
| Unknown usage / outstanding reserve | 0 / 0 for all four actual calls |
| Case elapsed time | CV-01 37.048 s; CV-07 15.191 s |
| API latency total / driver wall time | 26.357 s / 108.798 s including enable/cleanup/client processing |

Raw confusion matrix has one SUPPORTED→SUPPORTED and nineteen FAILED outcomes;
eighteen are unexecuted, not observed wrong answers. Per-selection agreement is
1/6 supported, 0/4 contradicted, 0/5 multi-hop and 0/5 insufficient. Failed/missing
cases remain in original denominators. These incomplete diagnostics do not establish
the original ≥70% agreement/≥75% hit/≥80% insufficient targets. The observed tiny
quote/tool samples meet their numerical checks without proving twenty-case rates.

The scorer's missing usage coverage for eighteen unexecuted cases does not mean
actual provider accounting was lost. All four dispatched calls have known usage.
No actual balance or invoice was queried. No legal accuracy is established against
independent human gold. See `g8-real-benchmark-partial.md` and
`evaluation/results/exploratory-v1-partial/`: complete status CSV/JSON, unchanged
scorer output, actual receipts and explicitly PARTIAL HTML/SVG charts.

The failure establishes the offsets-stage rejection, not the exact failed bounds/text/order/coverage condition, since rejected raw
output was deliberately not persisted. It is not
an HTTP/authentication/schema failure or retired single-claim profile violation.
The generic offset correction followed this pilot and preceded the recovery cohort.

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
authorization is consumed and closed. All three recovery scopes are closed. The measured recovery cost is recorded above. Any new experiment requires separate authorization.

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

Record and play back the 3–5-minute demonstration, capture independent-machine startup evidence or disclose its absence, then complete team/supervisor review and final submission. Release tagging and publishing require the owner’s decision.
