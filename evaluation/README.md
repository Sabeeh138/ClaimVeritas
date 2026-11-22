# Benchmark preparation

`candidates.json` contains twenty **machine-proposed, unverified** cases in the
proposal's 6 supported / 4 contradicted / 5 multi-hop / 5 insufficient buckets.
Proposed verdicts are suggestions, not human gold. Every positive/negative candidate
has original-text source slices. Absence of an answer needs independent inspection
of the entire subset. Multi-hop is a selection flag, not a verdict. Some targets
can also be retrieved directly: annotators must decide whether following the named
dependency is necessary for interpreting the claim. Do not claim five proven
reasoning-dependent cases before that review.

Suggested process (no member has completed it): Abbas and Sabeeh independently
complete `annotator-a.json` and `annotator-b.json`; Zaid adjudicates using
`adjudicator.json`. Agree these roles with the team. Forms deliberately omit
proposed labels/evidence to reduce anchoring. Inspect original stored text and the
official source. Supply name/date, verdict, exact section IDs, source rationale,
cross-reference flag and audited occurrence objects if applicable for every case.
Use the full audited objects in `data/parsed/references.json`, with a maximum of
two reference hops and downward containment between successive occurrences.
The adjudicator records why each disagreement was resolved; both original forms
are retained in the frozen artifact. Names are declarations, not authenticated identities.

The candidate author had access to G7 development probes. Several legal topics
overlap those probes. These are draft candidates, not an independently held-out
benchmark. Human reviewers should replace/revise unsuitable cases before freezing.
All prompts and model behavior remain unchanged during these offline runs.
Use `scripts/fixtures/` and the G7 smoke script for development; do not tune using
the benchmark. Record every later prompt change and exploratory rerun.

From the repository root in PowerShell:

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py validate
# After all three actual human forms are complete; creates a new file exclusively:
.\backend\.venv\Scripts\python.exe scripts/evaluate.py freeze --annotations evaluation/annotator-a.json evaluation/annotator-b.json evaluation/adjudicator.json --output evaluation/frozen.json
# Actual cached CPU corpus tools + fixed insufficient mock; unique output directory:
.\backend\.venv\Scripts\python.exe scripts/evaluate.py offline --output artifacts/my-offline-run
```

Freeze preserves annotations and adds a canonical SHA-256. It does not certify the
labels' legal correctness. No frozen final dataset is claimed in G8-A. The offline
runner exports per-case JSON, CSV and Markdown/JSON summaries, including every
failure. Draft runs suppress accuracy, confusion matrix, retrieval@5 and recall.
With an adjudicated frozen input those calculations are available, but remain
**mock-derived** when using the offline command. There is no live command.

Accuracy uses all twenty cases; failed/missing predictions occupy a FAILED column.
Retrieval@5 uses exact canonical IDs in the first initial search, separately from
traversal/retry and model decisions; no automatic ancestor/descendant substitution.
Its denominator is cases with gold evidence, including failed retrievals as misses.
Insufficient recall includes every gold insufficient case. Quote integrity is exact
original slice equality divided by all emitted evidence quotes; no quotes is N/A.
Tool success counts each started source-tool invocation once, treating rejection,
error and unfinished calls as unsuccessful. Review rate uses all cases, with status
counts alongside it. Latency uses wall time including failures; p50/p95 use nearest
rank and report measured/missing counts. Cost stays unknown without complete actual
provider usage and explicit prices. The cost calculator assumes uncached standard
text input/output; it is an estimate, not a provider invoice or spend guard.
