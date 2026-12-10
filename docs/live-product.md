# ClaimVeritas local live product

## Run locally

Set `GROQ_API_KEY` and an independent random `LOCAL_OWNER_KEY` in the ignored root `.env`. Use at least 32 characters for the owner key. Set `GROQ_FREE_TIER_CONFIRMED=true` only after checking the organization is on the Free plan. Start the local stack with `docker compose -f compose.yaml -f compose.groq.yaml up -d --build --wait`. `scripts/prepare_groq_tokenizer.py` prepares the pinned vocabulary if it is absent. The verifier also requires the existing FastEmbed cache, database migrations and ingested corpus. Open `http://localhost:3000/workspace`. The owner key is independent of the provider credential.

The local Groq Compose profile unlocks the workspace automatically on `localhost:3000` and `127.0.0.1:3000`. Next.js signs a short-lived owner grant on the server and passes it to FastAPI for local investigation requests. Local writes require the matching browser origin. Set `LOCAL_AUTO_UNLOCK=false` in `.env` to use the manual owner prompt. Keep the auto-unlock profile bound to loopback.

Base Compose keeps the internal offline API available for regression tests. The Next.js workspace never submits to that API. Its live endpoint returns an explicit unavailable state when the Groq profile is disabled or its prerequisites are missing. No runtime probe sends an inference request.

## Retrieval and answer contract

The first model call classifies an input as a claim, regulatory question, situational question, compound input, ambiguous input or clearly outside the corpus. It supplies a bounded investigation target and retrieval query only for the first three. ClaimVeritas preserves the submitted wording in the existing original-span representation. The interpreted target is stored separately. Compound and ambiguous requests ask for clarification without executing another model stage. A situational answer explains applicable conditions without assuming legal classification.

The retrieval query runs through the unchanged LangGraph hybrid search, lexical and embedding rankings, reciprocal rank fusion, and audited reference traversal. Selection offers numbered candidate passages from retrieved windows. The backend resolves selected numbers, verifies exact source slices before assessment, and revalidates citations during persistence and read-back. The final model call combines structured evidence assessment with a concise answer and optional grounded conditions. The model receives the original input, interpreted target and verified text. It supplies local evidence IDs only. The backend checks those IDs and verdict relations; the UI links them to canonical sections, exact text and official source URLs. No optional web or code tools were added.

Schema and evidence checks establish valid structure and source traceability. The legal interpretation remains a model assessment. Compound investigations and cross-run conversational follow-ups are outside the current contract. Each new question retrieves its own evidence.

## Owner authorization and continuity

`POST /api/v1/owner/session` checks the independent secret and sets an HttpOnly SameSite Strict eight-hour owner session. `POST /api/v1/investigate` requires it and creates a signed, investigation-specific capability. The PostgreSQL run marker determines which records require the capability even if the progress directory is lost. Keep the owner key stable to restore protected access after restart. Secret rotation invalidates existing capabilities. Older records remain on their preceding access rules. Loopback Origin validation is an additional browser control. The key is backend-only. This deployment stays on loopback. An authenticated hosted product would require tenant identity and shared durable progress storage.

Progress events describe real worker stages. They exclude the claim text and response. Last-Event-ID resumption reads the journal and the existing PostgreSQL run state without invoking the model. Final claims, evidence and answers come from the persisted result. Failure stays distinct from an insufficient-evidence conclusion. A process interruption can remain pending until the configured execution timeout plus grace period expires.

## Groq plan and usage

Groq documents GPT-OSS 120B with strict structured output, supported low reasoning effort and a 131,072-token context window. The published Free-plan default for this model is 30 RPM, 1,000 RPD, 8,000 TPM and 200,000 TPD, with organization-specific limits. The application uses three requests or fewer, a 1,024-token output cap per request, 65 seconds between provider responses and the next dispatch, and one active worker.

Admission checks a rolling 24-hour token and request budget using the persisted PostgreSQL run and provider receipt. Each new investigation reserves 13,704 estimated tokens and up to three requests. Completed runs with consistent Groq usage receipts count their reported totals. Running, failed, interrupted and older runs without complete receipts retain the full reservation. The app reports a retry time when enough usage will expire. These figures describe this workspace. Groq may enforce different limits or throttle sooner because of activity elsewhere in the organization.

The unlocked workspace shows tokens counted, remaining tokens and remaining requests for each configured provider. It uses the same PostgreSQL accounting as admission and refreshes after a run or on demand. Reading usage makes no inference requests. The workflow can assemble up to 400,000 bytes per step and 1.2 million across a run before provider-specific formatting. The composer accepts one question or claim of up to 1,500 characters and each provider applies its own outbound request cap.

The existing transport validates all responses, consumes uncertain attempts and does not automatically retry. It inspects remaining quota response headers and handles a provider 429 as a usage limit, with an additional local one-hour admission pause. Other clients using the organization account can reduce remaining quota. The application does not choose a paid provider or alternate service tier. The owner confirmed the organization is on the Free plan and authorized one live investigation with a three-request maximum for this phase.

- [Groq supported models](https://console.groq.com/docs/models)
- [Groq structured outputs](https://console.groq.com/docs/structured-outputs)
- [Groq reasoning controls](https://console.groq.com/docs/reasoning)
- [Groq rate limits and response headers](https://console.groq.com/docs/rate-limits)
- [Groq API reference](https://console.groq.com/docs/api-reference)

## Research record

The frozen original English Official Journal subset and admission-v3 OpenAI evaluation remain separate. The corpus covers 15 articles, five annexes, 347 sections, 375 embedding chunks and 12 audited reference occurrences. Admission-v3 recorded 75% verdict agreement, 100% retrieval hit@5, 100% quotation integrity, 40% insufficient-evidence recall and 0/5 strict multi-hop coverage. Those results describe the historical implementation. This Groq smoke does not measure benchmark performance or establish regulatory compliance.

## Gemini fallback

Groq remains the first choice. A new investigation can use Gemini after Groq's daily budget blocks admission or a previous Groq rate limit puts it in cooldown. A run keeps its selected provider and saved identity even if a response fails or the browser reconnects. The fallback uses the same retrieval, citation verification and grounded answer rules.

Gemini waits 21 seconds between a response and the next dispatch, including between investigations. With one active worker, that caps ClaimVeritas at three Gemini requests in any rolling minute. A full three-request run spends 42 seconds on those waits plus inference and retrieval time. A Gemini rate-limit response pauses Gemini admissions for at least one hour.

Store `GEMINI_API_KEY` in the ignored root `.env`. Set `GEMINI_FREE_TIER_CONFIRMED=true` after confirming that the Google AI Studio project is on the Free tier with billing disabled. The local Gemini policy starts at 15 requests and 150,000 accounted tokens in 24 hours. These are application limits. Google's project limits and usage reporting still apply. Google's Free tier may use submitted content to improve its products. Use public or synthetic test questions. [Gemini pricing and data use](https://ai.google.dev/gemini-api/docs/pricing) · [Project rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) · [Model and capabilities](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite)

## OpenRouter fallback

The local order is Groq, Gemini, then OpenRouter. OpenRouter can accept a new investigation after Groq is blocked by its budget or provider rate limit and Gemini is unconfigured or blocked by its budget or provider rate limit. The application keeps each admitted run on the same provider through completion and saved-run lookup.

Set `OPENROUTER_API_KEY` in the ignored root `.env` to enable the last fallback. The backend sends only to NVIDIA's `nvidia/nemotron-3.5-super-vl:free` endpoint with a zero-price ceiling and required JSON Schema support. It reserves up to three requests per investigation, enforces 7 seconds between dispatches, and caps local use at 48 requests and 450,000 accounted tokens per rolling 24 hours. OpenRouter's shared account and upstream limits still apply. [Free model](https://openrouter.ai/nvidia/nemotron-3.5-super-vl:free/) · [OpenRouter limits](https://openrouter.ai/docs/api_reference/limits)
