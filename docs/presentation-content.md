# ClaimVeritas — presentation outline and speaker notes

No date-based scheduling applies. Suggested 8-minute talk plus a
2–3-minute demonstration/Q&A. These are content/notes, **not a completed slide deck**.
Assign speakers with the team; no individual assignment is invented here.

## 1. Problem (40 seconds)

**On slide:** Regulatory claims are difficult to check across long provisions,
exceptions and cross-references. Fluent AI answers can lack traceable evidence.

**Say:** “We focus on making an answer inspectable: which official words, in which
edition and section, support or contradict a particular assertion? The system is
research decision support, not legal advice or compliance certification.”

## 2. Scope and solution (40 seconds)

**On slide:** One frozen original English EU AI Act subset; claim decomposition;
hybrid retrieval; checked reference paths; exact quotations; verdict and review.

**Say:** “We index 15 articles and five annexes as 347 hierarchical sections.
The archive contains the full publication, but the indexed subset is partial.
We do not claim to answer every question about the Act or current consolidated law.”

## 3. Architecture (60 seconds)

Use this actual Mermaid source, or the fuller diagram in `architecture.md`:

```mermaid
flowchart LR
  UI[Next.js workspace] --> API[FastAPI]
  API --> G[Bounded LangGraph workflow]
  G --> R[G3 lexical + semantic retrieval / RRF]
  R --> DB[(PostgreSQL / pgvector)]
  G --> T[Audited references: at most 2 hops]
  T --> DB
  G --> Q[G4 exact quotation verification]
  Q --> DB
  G --> M[Structured model adapter]
  M --> OFF[Default UI: offline scripted model]
  M -. Owner-authorized bounded normal workflow .-> OA[OpenAI gpt-6.1-sol / low]
  G --> SAVE[Validated verdict + persistence]
  SAVE --> DB
  DB --> H[Read-only historical API + Next.js view]
  UI --> REV[Append-only local review]
  REV --> DB
```

**Say:** “FastEmbed runs locally on CPU, producing 384-dimensional vectors. OpenAI
is used for structured language-model operations, not embeddings. Fresh hosted
execution is implemented in the normal UI but requires a separately authorized
bounded session. Default UI submissions remain explicitly mocked.”

## 4. What is agentic? (60 seconds)

**On slide:** Decompose → retrieve → follow audited links → select spans → verify
→ assess → decide; conditionally reformulate once or route to review; terminate.

**Say:** “One explicit LangGraph state machine coordinates model outputs and
deterministic tools. The model selects spans and can reformulate queries; Python
enforces allowed transitions, references, budgets and final verdict rules. This is
bounded orchestration, not an autonomous multi-agent swarm. Tool calling is controlled
by the graph rather than unrestricted model-generated code.”

Distinguish **one optional query reformulation per atom** from **zero automatic
HTTP retries**. The accepted live diagnostic disabled reformulation to stay within
its three-call authorization. That does not establish live retry-path performance.

## 5. Trust boundary (60 seconds)

**On slide:** Exact source quotation integrity **is different from** legal entailment.

**Say:** “G4 checks the specified stored section, maps harmless normalization back
to original characters, returns exact offsets and rereads provenance before saving
or showing a citation. Fabricated or misattributed text is rejected. This does not
prove that the quotation supports the legal conclusion. Interpretation can still
be wrong, so uncertainty/conflict and reviewer decisions stay visible.”

## 6. Recorded real OpenAI engineering result (70 seconds)

**Exact user input (an assertion, not the displayed official quotation):**

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

**On slide:** SUPPORTED; one unambiguous atom; 3 HTTP 200 calls; two G4-checked
Article 11 paragraphs; PostgreSQL save and independent read-back.

| Recorded measure | Actual result |
|---|---:|
| Input / output tokens | 3,569 / 596 |
| Total tokens | 4,165 |
| Reasoning, already included in output | 333 |
| Estimated standard cost | $0.013098 |
| API latencies D / S / A | 8.203 / 9.922 / 6.453 s |
| End-to-end, including deliberate 65-second gaps | 167.211 s |

**Say:** “This is one authenticated engineering milestone, not benchmark accuracy.
We display its actual immutable saved result today, with no new model call.”
Show the full original paragraphs in `/presentation`, not a model paraphrase:
Article 11 `[146:1330]` supports, `[1352:1748]` is context. The user input omits
wording present in the source, including the update obligation; do not conflate them.
Exact text files are in `presentation-assets/verified-quote-1.txt` and `-2.txt`.

## 7. Live local demonstration, offline models (60 seconds)

Switch to the main workspace and explicitly announce the mock mode. Show input,
loading, real source evidence, saved URL and a review on a **new rehearsal record**.
Explain that reviewer overrides append history and preserve the machine suggestion.
Return to the authentic historical page; it has no reviewer editing controls.
Use the tested runbook, not an unapproved fresh provider call.

## 8. Exploratory evaluation: references versus measured results (60 seconds)

**On slide:** frozen twenty-case source-grounded dual-model AI-annotated references;
6 supported / 4 contradicted / 5 multi-hop / 5 insufficient selection categories.
Forty original AI judgments and source lineage preserved. **No independent human
gold and no human source validation.** Reviewer agreement was 20/20; this is not
ClaimVeritas performance.

**Say:** “Two reported source-only AI tracks supplied labels and exact passages.
The coding assistant adjudicated structure against original source, with all old
disagreements preserved. We froze references before evaluating the unchanged
production workflow, which receives claim text only. We measure agreement with
these AI references, not independent legal accuracy.”

**Actual execution, 5 December: PARTIAL SAFETY STOP.** CV-01 completed as
SUPPORTED; CV-07 failed deterministic decomposition span/coverage validation after
HTTP 200/schema/Pydantic acceptance. All execution stopped; eighteen cases were
not run. All three scopes are closed, mock mode restored, no retry or replacement.

| Measure | Actual diagnostic outcome |
|---|---|
| Coverage | 2 attempted / 1 valid completion / 1 failed / 18 NOT_EXECUTED |
| AI-reference agreement | Raw fixed denominator 1/20 (5%); not a completed benchmark estimate |
| Initial retrieval hit@5 | 2/15 (13.33%); both attempted original-input probes hit |
| Micro / macro recall@5 | 2/22 (9.09%) / 13.33%; missing cases retained |
| Insufficient / multi-hop | Neither category executed; targets unmeasured |
| Quotation / tool checks | 1/1 and 4/4 pass; tiny samples only |
| Actual tokens | 1,853 input + 428 output = 2,281; 239 reasoning included |
| Estimated cost | $0.007986 standard / $0.013545 conservative, no unknown reserve |

**Say:** “HTTP 200 is not sufficient for a valid application result. Our deterministic
span/coverage guard rejected the second case and stopped further spending. We show
that failure rather than retrying or replacing it. These charts are prominently
partial: unexecuted cases are not observed wrong answers, and the complete twenty-case
performance targets have not been established.”

Use actual marked outputs in `evaluation/results/exploratory-v1-partial/`: metrics,
confusion matrix, per-category chart and all twenty status rows. Raw scorer values
and all actual receipts are preserved; no synthetic result is substituted.

## 9. Limitations and next steps (40 seconds)

Partial original edition; twelve audited references; model-dependent legal
interpretation; shared model-family/training-data bias, correlated reviewer errors,
dataset development exposure, artificial negatives/overlap and twenty-case sample.
Original independent-human and later owner-validation requirements remain unmet.
A valid audited path is not sufficient proof of multi-hop reasoning; each case
requires distinct source premises.

The actual normal hosted web workflow already succeeded on 3 December (3,931
tokens, $0.012006 standard estimate); its grant is closed. The authentic saved
normal-web result and older `/presentation` result remain demonstrable without
new paid calls. Default new submissions are explicitly offline mocks.

Next: review the generic decomposition span/coverage failure offline with synthetic
cases, then decide on any new versioned evaluation. The stopped allocations cannot
be resumed. Final twenty-case evaluation, recording/report/submission remain
incomplete; no additional annotation cycle is needed for the frozen references.

## Closing sentence

“ClaimVeritas makes the evidence and execution reviewable. It checks quotation
integrity deterministically while keeping interpretation, uncertainty and human
judgment explicit.”
