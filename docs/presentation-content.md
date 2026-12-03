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

## 8. Evaluation: targets versus measurements (60 seconds)

**On slide:** 20 preserved candidate claims: 6 supported / 4 contradicted /
5 multi-hop / 5 insufficient; human gold incomplete; deterministic scorer ready.

| Proposal target | Status |
|---|---|
| Verdict agreement ≥70% | Not yet measured against adjudicated human gold |
| Initial retrieval hit@5 ≥75% | Not yet measured on a frozen final benchmark |
| Insufficient-evidence recall ≥80% | Not yet measured |
| Quotation integrity 100% | 2/2 for this live run; separate automated adversarial checks pass |
| Tool success ≥90% | 6/6 validated calls in this live run; no 20-case performance claim |

**Say:** “Two independent humans must annotate and a third adjudicate. All current
multi-hop candidates have single-provision-answer concerns; traversing a reference
is not proof of multi-hop reasoning. We retain the original cases and request
versioned revisions rather than force labels. Small-sample and prior-exposure
limitations will be reported. Mock scores are not real-model accuracy.”

## 9. Limitations and next steps (40 seconds)

Partial, frozen edition; twelve audited references; model-dependent interpretation;
one successful real workflow; unadjudicated small benchmark; local deployment;
default UI uses mocks; normal hosted mode and the general runner are verified
offline, with no newly authorized live web/benchmark execution.

Next: owner-approved case qualification, independent human annotations/adjudication,
separately authorized web smoke and small benchmark batches; then honest final
metrics. These do not block a transparent presentation of the verified engineering.

## Closing sentence

“ClaimVeritas makes the evidence and execution reviewable. It checks quotation
integrity deterministically while keeping interpretation, uncertainty and human
judgment explicit.”
