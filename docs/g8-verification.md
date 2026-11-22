# G8-A offline evaluation and reliability verification

Date: 22 November 2026. Scope is offline G8-A, not completed G8 or G9.
Clean G7 checkpoint `99b0c104c21a45cfa46cd9aeef20087bbcfd20ba` was verified
with parent `9069f0cce72ef235d0a3c9f55f3ff66a0e0a943d`.
G7 was pushed normally with owner-approved temporary Foundation checks disable;
its previous active state was restored and the remote SHA matched.
Work is on `goal/g8-offline-evaluation`; no G8 push is authorized by this report.

## Dataset and annotation readiness

See [evaluation methodology](../evaluation/README.md). Twenty unique candidate
claims follow the proposal buckets. Proposed labels are machine-generated and
every `gold_verdict` remains null. Two blind annotation forms plus an adjudication
form have no names, dates or labels filled in. No human review has been fabricated.
Candidate source slices and directed audited occurrences come from the original
English Official Journal snapshot. Source SHA-256 remains
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
Final freezing and all target comparisons await actual human annotation.

Several topics overlap known development examples. Five proposed multi-hop cases
exercise legal dependencies, but semantic search may also find their targets
directly. Human annotation must resolve those limitations before a final benchmark
is frozen. No G5/G7 prompts or retrieval settings were tuned using these candidates.

## Evaluation implementation

`app.evaluation` implements denominators, FAILED confusion-matrix outcomes,
initial exact-ID retrieval@5, insufficient recall, original-slice integrity,
tool success, review rate, nearest-rank latency and optional usage-based estimated
cost. Zero evidence produces N/A quote integrity. Missing usage produces unknown
cost. `scripts/evaluate.py` validates candidates, freezes completed forms or runs
all twenty using the actual isolated LangGraph/source tools with a fixed
insufficient mock. It has no live-provider command. Per-case failures remain in
JSON/CSV, and aggregate summaries identify mock mode and missing human gold.
Recorded metadata includes dataset/source/prompt hash, Git checkpoint, model,
configuration and per-case execution counters. Run outputs are ignored local
artifacts. Frozen output uses exclusive creation to prevent accidental overwrite.

## Provider preparation and approval boundary

Official documentation checked on 22 November lists the selected model,
Responses API support, structured outputs and high reasoning.
[Model documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol).
The protocol uses `text.format` with a strict JSON Schema, `store=false`, no
provider tools, bounded output and independent local Pydantic validation.
[Structured output documentation](https://developers.openai.com/api/docs/guides/structured-outputs).

`PreparedOpenAIClient` is a disconnected protocol adapter with an injected fake
transport in tests. No HTTP sender is provided, and neither the API nor graph
constructs it. Setting LIVE_LLM_ENABLED cannot enable it in the app. It reserves
per-process call/token budgets before attempts, rejects concurrency, requests a
30-second transport timeout with zero retries, validates completed text-only
responses and records actual usage when supplied. Refusals/incomplete/malformed
responses fail closed. Failed attempts retain reservations. UTF-8 envelope bytes
plus output cap are a conservative allocation heuristic, not measured token usage.

This is **protocol readiness**, not verified account or inference compatibility.
Before live work: owner approves spend and exact trial, checks API project/model
access and billing/rate limits, privately supplies a project key, and approves a
durable shared reservation/usage ledger plus an isolated non-mock workflow output
contract. Current G7 persistence/output remains intentionally mock-only. Do not
attach this client to that path or relabel real results as mock. A transport must
honor its timeout/retry contract and remain inside the workflow hard deadline.
The current process-local guard is insufficient for shared production spend.

Recommended first approved trial: one synthetic structured decomposition request,
one process, one attempt, 1,024 maximum output tokens including reasoning,
at most 2,000 input tokens, high reasoning, no tools, no benchmark or private data.
Stop on refusal, incomplete JSON or missing usage; record usage/cost before any
second call. The checked standard text rates are $2/M input and $10/M output:
2,000 input plus 1,024 output projects **$0.01424** before taxes/other modifiers.
Request an explicit $0.05 trial allocation; this is not an enforceable provider
hard cap. Recheck rates and project limits before approval/execution. No such
request was executed. Subscription access does not establish API entitlement.

## Reliability scope and observed corrections

Existing regression tests cover contradictory/mixed/no evidence, duplicate spans,
wrong source/offsets, fabricated citations, bounded traversal and excluded edges,
malformed structured responses, retrieval failures, API errors/deadlines, one retry,
multiple claims, interrupted reservations and persistent original/review verdicts.
New cases cover candidate source binding, pending annotation, freeze refusal,
metric denominators, missing/failed cases, no-data N/A, explicit pricing, strict
provider schemas, disabled/concurrent/oversized requests, zero retries, refusals,
incomplete responses, usage failures and instruction-like extra output fields.
This proves deterministic boundaries; it does not measure a real model's semantic
resistance to prompt injection or its legal accuracy. No generated instruction is
executed and quote authority remains with G4.

The first candidate validation used the wrong snapshot key (`document` rather
than `manifest`); it was corrected. The first new test run found one UTF-8 loader
failure and 13 passes; the Windows test reader was corrected explicitly. Initial
database/full-run attempts failed because Docker was stopped and were interrupted.
The first assumed system-wide Docker executable was absent; the verified per-user
installation was started. Later complete runs are reported separately; partial
setup attempts are retained under ignored artifacts rather than counted as passes.

## Remaining gates

Human independent labels/adjudication, a frozen final dataset, actual model access,
approved provider accounting and real accuracy/target comparisons remain pending.
No final benchmark performance is claimed. No live OpenAI API calls, model weight
downloads, paid hosting or G9 work were performed. G8 remains PARTIAL after G8-A.

## Offline engineering results

Final twenty-case output is recorded locally in
`artifacts/g8-offline-final-2026-11-22/` (per-case graph JSON, cases JSON/CSV and
summary JSON/Markdown). Its aggregate is committed as
`evaluation/offline-engineering-summary.json`. The candidate SHA-256 is
`60541a51bc04a5f85de98e457db36e2ea1ca5e63559edddfbe4d2ec202530309`.
It is a draft content hash, not an adjudicated benchmark freeze.

| Observation | Actual final offline run |
|---|---|
| Completed cases | 20/20 |
| Original-slice quotation checks | 40/40 |
| Validated tool attempts | 200/200 |
| Review flags | 0/20 in the fixed insufficient mock scenario |
| Wall time, nearest-rank p50 / p95 | 3.832 / 7.161 seconds |
| Accuracy / confusion matrix / retrieval@5 / insufficient recall | Not scored: human gold pending |
| Provider token usage / estimated invoice | Unknown: no provider request executed |

Every case used actual G3 cached CPU retrieval, audited traversal and G4 checks;
all assessments used the preselected insufficient mock. These figures measure
engineering execution, not model performance. Timings include worker setup and
concurrent regression load. The scenario deterministically causes one retry and
abstention and therefore cannot validate real insufficient-evidence recall.
No target-threshold comparison is justified from these observations.

Focused new framework/protocol tests passed **17 cases**. Final full regression
passed **263 tests in 210.72 seconds**, including all database and CPU model opt-ins.
An earlier full regression passed 262 tests before the last tool-outcome case was
added. Final offline
verification passed **207 tests / 56 explicit opt-in skips in 28.83 seconds**,
Ruff lint/format (79 Python files), OpenAPI/snapshot validation, ESLint, TypeScript
and both React render checks. Production Docker builds/startup and DB/API/frontend
smoke passed with PostgreSQL 17.10, pgvector 0.8.2 and migration head
`0004_workflow_runs`. All seven frozen table fingerprints matched G7, retaining
347 sections / 347 section vectors / 375 chunks / 12 audited references /
112 unreviewed candidates / 57 diagnostics. No frozen-data, G3/G4/G5/G7 workflow,
API-contract or frontend implementation diff exists from G7.
All eight G7 persisted results and their reviews reloaded exactly after Docker
was restored. Final post-regression fingerprint comparison also matched G7.
Final review found no credential-signature matches across 151 repository files;
local secrets, weights and run artifacts remain ignored. The final exporter
wording additionally distinguishes pending from adjudicated gold metadata when a
future frozen dataset is supplied; this does not change the recorded draft run.
