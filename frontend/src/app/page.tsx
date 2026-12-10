import Link from "next/link";
import { redirect } from "next/navigation";
import { Arrow, BrandMark } from "@/components/brand";
import { Reveal } from "@/components/reveal";
import { SavedDemo, type DemoCase } from "@/components/saved-demo";
import { VerificationFlow } from "@/components/verification-flow";
import snapshot from "./showcase/snapshot.json";
import { sectionLabel, sourceSlice } from "./showcase/investigation-data";
import type { Ratio, ShowcaseData } from "./showcase/types";

const archive = snapshot as unknown as ShowcaseData;
const demoIds = ["CV-01", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NEEDS_REVIEW"];
const demos: DemoCase[] = demoIds.flatMap(key => {
  const item = archive.cases.find(row => row.id === key || row.prediction === key);
  if (!item || !item.prediction) return [];
  const run = archive.runs[item.id];
  const evidence = run.atomic_results.flatMap(atom => atom.evidence).find(quote => quote.verified) ?? null;
  return [{
    id: item.id, verdict: item.prediction, claim: run.input_text, status: run.status,
    duration: run.duration_ms / 1000, evidence,
    source: evidence ? (archive.sources[evidence.canonical_section_id]?.text ?? null) : null,
    trace: run.trace.map(({ node, operation, status }) => ({ node, operation, status })),
    retrieved: archive.retrieval[item.id]?.[0]?.section_id ?? null,
  }];
});
const first = demos[0];
const quote = first.evidence;
const excerpt = quote && first.source ? sourceSlice(first.source, quote.quote, quote.start, quote.end) : null;
const stages = [
  ["Decompose the claim", "Split compound statements into atomic claims and preserve their place in the submitted text."],
  ["Retrieve candidate sections", "Combine PostgreSQL lexical search with semantic embeddings. Reciprocal Rank Fusion combines their rankings."],
  ["Follow audited references", "Breadth-first traversal checks a bounded set of audited links between provisions."],
  ["Verify quotations", "Resolve sections and offsets to original source slices, then verify edition and provenance."],
  ["Assess the evidence", "A structured model assessment considers support, contradiction, uncertainty and relevant context."],
  ["Route the verdict", "Apply deterministic verdict rules, allow one reformulation where configured and surface cases for human review."],
] as const;

function percentage(ratio: Ratio) {
  return ratio.percent === null ? "—" : ratio.percent.toFixed(1).replace(/\.0$/, "") + "%";
}

export default async function Home({ searchParams }: { searchParams: Promise<{ run?: string }> }) {
  const { run } = await searchParams;
  if (typeof run === "string" && /^[0-9a-f-]{36}$/i.test(run)) redirect("/workspace?run=" + encodeURIComponent(run));
  const s = archive.summary;
  const highlights = [["Verdict agreement", s.accuracy], ["Retrieval hit@5", s.retrieval_at_5], ["Exact quotations", s.quote_integrity]] as const;
  const metrics = [
    ["Tool execution", percentage(s.tool_success), `${s.tool_success.count}/${s.tool_success.total} recorded outcomes`],
    ["Micro recall@5", percentage(s.retrieval_recall_at_5.micro), `${s.retrieval_recall_at_5.micro.count}/${s.retrieval_recall_at_5.micro.total} required section IDs`],
    ["Insufficient-evidence recall", percentage(s.insufficient_recall), `${s.insufficient_recall.count}/${s.insufficient_recall.total} · below 80% target`],
    ["Strict multi-hop coverage", `${s.multi_hop_evidence_success.count}/${s.multi_hop_evidence_success.total}`, "Exact groups, relations and audited paths"],
    ["Median worker latency", s.latency.p50.toFixed(3) + " s", "Saved OpenAI cohort"],
    ["Provider requests", String(archive.cases.reduce((sum, item) => sum + item.requests, 0)), s.known_token_totals.total_tokens.toLocaleString("en-US") + " reported tokens"],
    ["Estimated model cost", "$" + s.estimated_cost_usd.toFixed(6), "Historical benchmark estimate"],
  ];
  return <main id="main-content" tabIndex={-1} className="landing">
    <Reveal />
    <section className="hero-band" aria-labelledby="hero-title">
      <div className="hero-art" aria-hidden="true"/>
      <div className="wrap hero-grid">
        <div className="hero-copy">
          <p className="eyebrow hero-kicker"><span /> Regulatory intelligence</p>
          <h1 id="hero-title"><span><b>Verify claims.</b></span><span><b>Read the</b></span><span><b>evidence.</b></span></h1>
          <p className="hero-description">Check a claim against the original EU AI Act. Read the cited passages and follow the recorded steps behind each verdict.</p>
          <div className="hero-buttons"><Link className="button button-white arrow-button" href="/workspace">Start an investigation <span><Arrow /></span></Link><Link className="button button-outline" href="#workflow">How it works</Link></div>
        </div>
        <VerificationFlow />
        <p className="hero-credit"><span /> Built on a frozen official EU AI Act corpus.</p>
      </div>
    </section>
    <section className="landing-section wrap" id="platform">
      <div className="editorial-heading" data-reveal><p className="eyebrow">Interactive demonstration</p><h2>From a claim to<br/>verifiable evidence.</h2><p>Follow the investigation from initial retrieval to authenticated quotations and a reviewable verdict.</p></div>
      <SavedDemo examples={demos} />
    </section>
    <section className="landing-section workflow-band" id="workflow">
      <div className="wrap workflow-layout">
        <div className="editorial-heading" data-reveal><p className="eyebrow">How it works</p><h2>The path to<br/>a verdict.</h2><p>This system diagram follows the bounded workflow. Open a recorded case to inspect the stages it actually ran.</p><Link className="text-link" href="/showcase#workflow">Explore recorded workflow <Arrow /></Link></div>
        <ol className="stage-list" data-reveal>{stages.map(([name, detail], idx) => (
          <li key={name}><span className="stage-number">{String(idx + 1).padStart(2, "0")}</span><details open={idx === 0 || undefined}><summary>{name}</summary><p>{detail}</p></details></li>
        ))}</ol>
      </div>
    </section>
    {quote && excerpt && <section className="landing-section wrap" id="evidence">
      <div className="editorial-heading" data-reveal><p className="eyebrow">Evidence integrity</p><h2>The model selects.<br/>The source speaks.</h2><p>The backend extracts the selected span from the pinned source, checks its metadata and returns the original text.</p></div>
      <div className="integrity-grid" data-reveal>
        <section><div className="evidence-heading"><h3>Original provision</h3><span className="mono">{sectionLabel(quote.canonical_section_id)}</span></div><div className="demo-source-text" tabIndex={0} aria-label="Original source with selected quotation">{excerpt.before}<mark>{excerpt.selected}</mark>{excerpt.after}</div></section>
        <section><div className="evidence-heading"><h3>Verified quotation</h3><span className="verified"><i/> Source verified</span></div>
          <blockquote>{quote.quote}</blockquote><p className="source-code">{quote.canonical_section_id}<br/>Offsets [{quote.start}, {quote.end}) · {quote.document_version}</p><a href={quote.source_url} className="text-link" target="_blank" rel="noreferrer">View Official Journal <Arrow /></a>
        </section>
      </div>
      <div className="integrity-note"><p>Exact quotation integrity does not establish correct legal interpretation.</p><Link className="text-link" href="/showcase#citations">Open the citation laboratory <Arrow /></Link></div>
    </section>}
    <section className="landing-section evaluation-band" id="evaluation">
      <div className="wrap">
        <div className="editorial-heading" data-reveal><p className="eyebrow">Admission-v3 benchmark</p><h2>Inspect the results.</h2><p>Twenty recorded OpenAI runs compared with frozen AI-annotated exploratory references. The references were not independently human-validated.</p></div>
        <div className="hero-metrics" data-reveal>{highlights.map(([label, ratio]) => <div key={label}><p>{label}</p><strong>{percentage(ratio)}</strong><span>{ratio.count}/{ratio.total} {label === "Verdict agreement" ? "matches" : label === "Retrieval hit@5" ? "eligible cases" : "returned spans"}</span></div>)}</div>
        <div className="measurement-grid">
          <div className="measurement-list">{metrics.map(([name, value, note]) => <div key={name}><span>{name}<small>{note}</small></span><strong>{value}</strong></div>)}</div>
          <div className="category-chart"><h3>Agreement by case category</h3>{Object.entries(s.per_category).map(([name, c]) => <div key={name} className="category-meter"><div><span>{name.replaceAll("_", " ")}</span><strong>{c.accuracy.count}/{c.cases}</strong></div><progress max={c.cases} value={c.accuracy.count} aria-label={name.replaceAll("_", " ") + " agreement"} /></div>)}<p>Some runs cited a broader article or annex where the benchmark required a specific provision and audited path.</p><Link className="text-link" href="/showcase#evaluation">Explore all 20 cases <Arrow /></Link></div>
        </div>
        <details className="case-disclosure"><summary>Expand case-level results</summary><ul>{archive.cases.map(item => <li key={item.id}><code>{item.id}</code><span>{item.claim}</span><span className={`badge ${item.prediction?.toLowerCase() ?? ""}`}>{item.prediction?.replaceAll("_", " ") ?? item.status}</span></li>)}</ul></details>
      </div>
    </section>
    <section className="landing-section wrap research-close" id="research">
      <div className="editorial-heading" data-reveal><p className="eyebrow">Research scope</p><h2>Know what the<br/>evidence covers.</h2></div>
      <div><p>ClaimVeritas checks a frozen English subset of the original EU AI Act. The project provides research decision support. It does not certify regulatory compliance or measure performance against independent legal judgments.</p><div className="hero-buttons"><Link className="button button-white arrow-button" href="/workspace">Open workspace <span><Arrow /></span></Link><Link className="button button-outline" href="/showcase#limitations">Research limitations</Link></div></div>
    </section>
    <footer className="site-footer wrap"><Link className="wordmark" href="/"><BrandMark />ClaimVeritas</Link><nav aria-label="Footer"><Link href="/showcase">Research showcase</Link><Link href="/presentation">Historical execution</Link><a href="https://github.com/Sabeeh138/ClaimVeritas">GitHub</a></nav></footer>
  </main>;
}
