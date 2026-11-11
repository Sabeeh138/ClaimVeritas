# G0 verification record

Date: **2026-11-08**, Asia/Karachi. Decision: **PARTIAL**, not DONE.

## Verified behavior

| Check / command | Observed result |
|---|---|
| Workspace, full `plan.md` and supplied proposal | Initially roadmap only; proposal subsequently supplied, fully read and reconciled |
| `git init -b goal/g0-foundation` | Local repository/branch created; existing roadmap preserved |
| `uv lock --project backend` / frozen sync with dev extra | 79-package cross-platform lock resolved; 76 packages installed on Python 3.11.9 |
| `uv sync --project backend --extra dev --frozen --offline` | Existing installation checked successfully from lock/cache; no model download |
| `npm ci --offline --no-fund --audit=false` in frontend | Clean lockfile install succeeded; 393 packages added on Node 24.22.0 |
| `backend/.venv/Scripts/python.exe scripts/verify.py` | Backend Ruff lint/format, **34 pytest tests**, OpenAPI drift, frontend ESLint/TypeScript all passed |
| FastEmbed `TextEmbedding.list_supported_models()` | Installed 0.9.1 confirms `BAAI/bge-small-en-v1.5`, 384 dimensions, published 0.067 GB, `model_optimized.onnx`; metadata only |
| `npm --prefix frontend run build` | Next.js 16.4.5 production build passed; static `/` generated |
| `backend/.venv/Scripts/python.exe scripts/smoke.py` | Real HTTP health and production HTML passed: four verdicts, exact synthetic quote, empty evidence, review flag/note; servers stopped |
| `python -m alembic upgrade head --sql` from backend | Offline SQL generated with version table and vector extension; **not executed on DB** |
| PyYAML static Compose checks | YAML parsed, expected services and loopback ports checked; **not Compose CLI validation** |
| Docker Hub public tag metadata | `pgvector/pgvector:0.8.2-pg17` exists for amd64/arm64; manifest digest pinned in Compose; **no image pulled or run** |
| Final npm install/audit | **0 reported vulnerabilities** after targeted dependency fix |

Tests check synthetic quotes against `contracts/fixtures/synthetic_source.json`.
This establishes fixture consistency only. G4 is not implemented and no real corpus
quote-integrity or verdict-performance metric has been measured.

Tests need no database/provider. Schema/budget tests prohibit sockets. ASGI tests
use in-memory HTTP and allow only asyncio's loopback pipe, with an explicit test
that external connections are blocked. The Windows sandbox hangs even that pipe;
the passing run used normal local permissions with test-side restrictions intact.

## Failures encountered and resolved

- Registries were unreachable inside the sandbox. Public package installation
  succeeded with approved network access; no paid API was used.
- Initial lint found import order, line-length and explicit `zip(strict=...)` issues.
  Later consolidated checks exposed a script import and inconsistent formatting.
  These were fixed; root `ruff.toml` shares the backend configuration.
- First pytest run: **4 failed, 28 passed**; socket blocking prevented Windows
  asyncio initialization. A retry hung at the sandbox's loopback `accept` and was
  interrupted. Final restrictions allow only loopback, and **34 tests passed**
  outside that OS restriction, including an external-network-blocking check.
  The final suite includes the offline mock model client's structured-output
  validation/rejection test. A trailing blank line in that addition failed the
  formatter once, was normalized, and the final check passed.
- First Next build failed to resolve the shared fixture outside frontend. Explicit
  repository roots fixed it; final production build and HTTP render passed.
- Initial npm audit: **10 moderate findings** from minimatch 10. Override only
  `minimatch@^10` to **11.0.1**, preserving older majors required elsewhere. ESLint
  **9.39.5** matches Next's plugins (10.x produced peer conflicts). npm reports
  ESLint 9 EOL: a development-tool limitation to revisit when the plugins support
  a maintained major. Final audit reports zero findings; lint/build pass.
- Offline uv inside the sandbox could not persist interpreter-cache metadata.
  The frozen offline check succeeded with ordinary cache access.

## Open gates and handoff

1. **Docker unavailable:** no `docker` on PATH or standard Docker installation.
   No system software installed. Run README Compose config/start/migration/health
   checks after Docker Desktop is available. Container builds, DB health and actual
   migration execution remain unverified. CI is configured, not remotely run.
2. **Provider account checks pending:** user selected OpenAI `gpt-6.1-sol`; official
   docs confirm model/structured outputs. Actual entitlement, billing, RPM/TPM and
   retention settings are unverified. Paid use remains unauthorized; durable
   project usage logging and a live transport remain future implementation work.
3. **Source pinning:** original English OJ edition approved. Exact bytes, SHA-256 and
   selected section coverage await G1; no ingestion started in this session.
4. **Team review:** schemas/fixtures ready for handoff. No remote repository/issues
   or independent teammate setup run exists. No Git author identity is configured;
   files remain uncommitted on `goal/g0-foundation` rather than inventing an identity.

Reviewed proposal SHA-256 (**not the corpus checksum**):
`b5ae790ac470df40a381101e58fcfe9c393fc8264c1ef118371870a75dbd67b0`.

Actual ClaimVeritas API/hosting spend: **$0.00**; model calls: **0**.
Version-control checkpoint, 2026-11-11: author configured locally as Sabeeh using
the user-supplied email. Reviewed all 57 candidate files (including proposal XML);
no real credential patterns or unwanted build/cache artifacts found. Documented
demo credentials and synthetic test strings are intentional. Lockfiles and generated
API contracts are required reproducibility artifacts. Consolidated checks rerun:
34 tests, lint/format, contract drift and frontend lint/typecheck passed. The initial
missing-identity note above is historical; it is resolved for the requested commit.
Stop for G0 review. G1 requires explicit approval and outstanding foundation
sign-off checks; G1–G9 are not marked started or done.
