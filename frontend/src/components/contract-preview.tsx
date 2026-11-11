import type { components } from "@/lib/api.generated";

type Run = components["schemas"]["RunResponse"];

export function ContractPreview({ run }: { run: Run }) {
  return <section aria-label="Synthetic API response">
    {run.atomic_results.map((result) => <article key={result.result_id}>
      <span className="badge">{result.machine_verdict}</span>
      <h2>{result.atomic_claim}</h2>
      <p>{result.reasoning}</p>
      {result.evidence.length === 0 && <p className="metadata">No evidence in this fixture.</p>}
      {result.evidence.filter((span) => span.verified).map((span, index) => <div key={`${span.canonical_section_id}-${index}`}>
        <p className="metadata">Synthetic quote integrity checked against fixture text; this is not a legal verdict check.</p>
        <blockquote>{span.quote}</blockquote>
        <p className="metadata">{span.canonical_section_id} · {span.document_version} · code-point offsets {span.start}–{span.end}</p>
      </div>)}
      {result.needs_review && <p className="metadata">Human review requested.</p>}
      {result.review_decision && <p className="metadata">Synthetic review: {result.review_decision.final_verdict} — {result.review_decision.note}</p>}
    </article>)}
  </section>;
}
