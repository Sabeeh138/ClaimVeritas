# MVP backlog and ownership

Local issue IDs mirror stable plan goals. No remote issue tracker/remote repository
is configured; these are actionable local issues, not claims that GitHub issues exist.
Working branch: `goal/g0-foundation`. Future branch names: `goal/g1-corpus`,
`goal/g2-indexing`, etc.; review each completed goal before starting its successor.

| Issue | Deliverable / dependency | Accountable owner | State |
|---|---|---|---|
| G0 | Decisions, locks, contracts, offline preview, Compose gate | Abbas + all | Partial; see verification log |
| G1 | Approved official edition, raw snapshot, parser and checked links; after G0 approval | Zaid | Not started |
| G2 | Corpus migrations/import, FastEmbed, lexical/vector index; after G1 | Zaid | Not started |
| G3 | Deterministic RRF, bounded checked traversal; after G2 | Zaid + Abbas | Not started |
| G4 | Source-bound quote validation and adversarial tests; after G3 | Abbas | Not started |
| G5 | Finite LangGraph assessment and one retry; after G4 | Abbas | Not started |
| G6 | Typed input/evidence/review UI + real routes; after approved G0 contract | Sabeeh (UI), Abbas (API) | Not started |
| G7 | Five real UI→DB→review scenarios; after G5 + G6 | All | Not started |
| G8 | Frozen 20-case evaluation, measured metrics, hardening; after G7 | Zaid leads + all | Not started |
| G9 | Reproduction, real demo/video/report; after G8 | All, Abbas coordinates | Not started |

G0 open issues: verify the selected provider's account entitlement/limits/retention
and durable usage accounting; install/start Docker Desktop and execute the full
Compose gate; review the schema handoff and independently reproduce setup on a
teammate laptop. Original proposal review and edition/provider selection are done.
G1 will pin source bytes/hash and exact coverage after explicit user approval.
No corpus ingestion, graph, live client or evaluation implementation is authorized
in this session beyond the G0 contract and foundation setup.
