# ClaimVeritas production frontend review

## Research reviewed

| Sources | Application to ClaimVeritas |
|---|---|
| [Microsoft Human–AI interaction guidelines](https://www.microsoft.com/en-us/research/articles/guidelines-for-human-ai-interaction-eighteen-best-practices-for-human-centered-ai-design/), [HAX Toolkit](https://www.microsoft.com/en-us/haxtoolkit/), [Google People + AI Guidebook](https://pair.withgoogle.com/guidebook-v2/chapters) | Disclose execution mode and limits, explain verdicts in plain language, preserve corrections and advertise recovery without resubmission. |
| [NN/g usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/), [complex applications](https://www.nngroup.com/articles/usability-heuristics-complex-applications/) | Show real system status and move offsets, paths and hashes behind the primary evidence. Preserve navigation and source links. |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) | Test document reflow at 320 CSS pixels and keep wide research tables locally scrollable. Use labels, keyboard controls and reduced motion. |
| Next.js [Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components), [fetching data](https://nextjs.org/docs/app/getting-started/fetching-data), [backend for frontend](https://nextjs.org/docs/app/guides/backend-for-frontend), [route handlers](https://nextjs.org/docs/app/getting-started/route-handlers) | Direct server reads for workspace data. Client boundaries handle forms, live subscriptions, and inspection controls. |
| [MDN SSE](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events), [FastAPI SSE](https://fastapi.tiangolo.com/tutorial/server-sent-events/), Vercel [streaming](https://vercel.com/docs/functions/streaming-functions), [duration](https://vercel.com/docs/functions/configuring-functions/duration) | Use compatible FastAPI StreamingResponse, forward body streams, use Last-Event-ID and bound individual connections. Hosted support requires deployment verification. |
| [Core Web Vitals](https://web.dev/articles/vitals) | Treat local LCP and layout shift observations as lab evidence. Population p75 and field INP require real traffic. |
| [Harvey public help](https://help.harvey.ai/articles/getting-started-with-harvey), [CoCounsel and Westlaw public help](https://www.thomsonreuters.com/en-us/help/cocounsel/legal/skills/skills-prompts-workflows/westlaw-deep-research.html), [Lexis+ AI public help](https://help.lexisnexis.com/Flare/lexisplusai/US/en_US/Content/FAQ/whatisAI.htm) | Keep source links near the assertion and quote. Distinguish original legal text from assessment. |
| [Perplexity source inspection](https://www.perplexity.ai/changelog/role-based-access-controls-api-credentials-and-brain-for-max), [Elicit supporting quotations](https://support.elicit.com/en/articles/14756862-get-a-research-report-to-generate-in-depth-answers-automatically-in-elicit), [NotebookLM FAQ](https://support.google.com/gemininotebook/answer/16269187) | Cite the specific passage where available, and be explicit when provided evidence is only contextual. |

The product review used public information. Private interfaces were outside the review.

## Architecture and caching

| Route | Rendering and data |
|---|---|
| `/` | Server-rendered marketing, methodology and benchmark content. Four archived examples hydrate a small client interaction. The legacy query-string route redirects to the canonical workspace. |
| `/workspace` | Request-time page. The empty composer can stream behind a Suspense boundary. Saved and archived requests await the initial data for readable HTML with JavaScript disabled. JavaScript adds forms, live status, copying and review. Mode and result fetches use no-store. |
| `/showcase` | Static overview, case metadata and measured metrics. Full archived traces and source context load on demand from the separate public `/showcase/archive` route, cached for up to one hour. The summary remains readable with JavaScript disabled. |
| `/presentation` | Request-time retrieval of the fixed historical record; documented, validated archive fallback. Evidence and the historical disclosure render in HTML. |
| `/api/v1/*` | Existing allowlist proxy with no-store for mutable results. The SSE path forwards the upstream body and resume header without buffering. |

## Local investigation events

An opt-in browser POST sends `X-ClaimVeritas-Progress: 1` from the existing loopback origin. Local Docker config supplies `LOCAL_PROGRESS_DIRECTORY`. New opted-in runs receive an HttpOnly, SameSite Strict capability cookie with a one-hour lifetime. The local sidecar stores its hash and a journal of projected stage events. Store the journal and PostgreSQL state together when preserving protected runs. Keep this feature on the local, single-host deployment pending an authenticated multi-user design and hosting validation. Older results retain their preceding access rules.

`GET /api/v1/runs/{run_id}/events` yields `text/event-stream`, `no-store, no-transform`, keepalive comments and numbered JSON records. The typed payload schema is available as `x-sse-data-schema` in OpenAPI. Event names are `run.started`, `stage` and `run.terminal`. Stage payloads contain the actual stage, outcome, claim index and timestamp. The journal excludes claim text, provider responses, section URLs, prompts and private diagnostics. Terminal status comes from PostgreSQL and the page fetches the persisted result separately.

An event window lasts 24 seconds. Browser EventSource resumes using Last-Event-ID. The client ignores duplicate IDs, closes on a terminal event or unmount and falls back to bounded status reads when streaming is unavailable. Reconnection is read-only. Interruptions are reconciled under existing worker timeouts, so a crashed worker can remain running in the saved record until its timeout and grace period expire. The event sidecar carries no private claims and does not change scoring, retrieval, model prompts or budget rules.

The protected run registry is the local journal directory. Restoring PostgreSQL alone does not restore protection for those runs. Keep the sidecar mounted across restarts and disable public exposure of this local deployment. Authentication for a hosted, multi-user deployment requires a server-side ownership record and durable shared event storage.

## Displayed data inventory

| Surface | Source and update policy | Validation and fallback |
|---|---|---|
| Landing examples and charts | Immutable versioned admission-v3 archive | Exporter and exact-offset checks; genuine empty evidence remains empty. |
| Workspace mode and readiness | Fresh FastAPI mode and readiness responses | Known modes validated; readiness errors stay visible. |
| Workspace progress | Local journal of genuine worker events plus PostgreSQL run state | Backend allowlist, scoped cookie and increasing IDs; fall back to coarse status. |
| Workspace verdict, evidence and review | PostgreSQL via the existing FastAPI contracts | Backend revalidates result and quotation provenance; client validates response; unavailable shows an error. |
| Showcase evidence, retrieval and limitations | Archived exact source spans and measured artifacts | Archive-version guard and existing citation/ref integrity checks. |
| Historical execution | Fixed OpenAI run, or exact authorized read-only export | Existing known identity and accounting checks. |
| Diagrams and examples | Labelled educational and offline input material | No fictional results or simulated progress in live displays. |
