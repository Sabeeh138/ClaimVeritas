"use client";

import Link from "next/link";
import { useState } from "react";
import { sectionLabel, sourceSlice, type Evidence } from "@/app/showcase/investigation-data";
import { Arrow, BrandMark } from "./brand";

export type DemoCase = {
  id: string;
  claim: string;
  verdict: string;
  status: string;
  duration: number;
  evidence: Evidence | null;
  source: string | null;
  trace: { node: string; operation: string; status: string }[];
  retrieved: string | null;
};

export function SavedDemo({ examples }: { examples: DemoCase[] }) {
  const [selected, setSelected] = useState(examples[0].id);
  const [traceOpen, setTraceOpen] = useState(false);
  const active = examples.find(item => item.id === selected) ?? examples[0];
  const { evidence, source } = active;
  const parts = evidence && source ? sourceSlice(source, evidence.quote, evidence.start, evidence.end) : null;
  return <div className="product-panel" data-reveal>
    <div className="product-window">
      <div className="window-bar"><span><BrandMark /> Investigation preview</span><span className="window-status"><i/> Saved investigation</span></div>
      <div className="demo-grid">
        <div className="demo-input">
          <label htmlFor="demo-claim">Recorded claim</label>
          <div className="composer">
            <textarea id="demo-claim" value={active.claim} placeholder="Enter a claim about the EU AI Act…" readOnly rows={4}/>
            <div className="composer-tools">
              <label className="sr-only" htmlFor="demo-case">Choose a saved example</label>
              <select id="demo-case" value={active.id} onChange={e => { setSelected(e.target.value); setTraceOpen(false); }}>
                {examples.map(item => <option key={item.id} value={item.id}>{item.id} · {item.verdict.replaceAll("_", " ")}</option>)}
              </select>
              <button className="ring-button" type="button" onClick={() => setTraceOpen(value => !value)} aria-expanded={traceOpen} aria-controls="demo-trace" aria-label={traceOpen ? "Hide recorded trace" : "Show recorded trace"}><Arrow up /></button>
            </div>
          </div>
          <div className="composer-caption"><span>Original EU AI Act corpus</span><span>{Array.from(active.claim).length} characters</span></div>
          <p className="demo-note">Saved investigation — no new model inference.</p>
          <Link className="text-link" href="/workspace">Investigate your own claim <Arrow /></Link>
        </div>
        <div className="demo-output" aria-live="polite">
          <div className="demo-result-top"><span className={`badge ${active.verdict.toLowerCase()}`}>{active.verdict.replaceAll("_", " ")}</span><span className="mono">{active.status} · {active.duration.toFixed(1)} s</span></div>
          <h3>Evidence record</h3>
          {evidence?.verified ? <>
            <div className="evidence-heading"><span>{sectionLabel(evidence.canonical_section_id)}</span><span className="verified"><i /> Source verified</span></div>
            <blockquote>{evidence.quote}</blockquote>
            <a className="text-link" href={evidence.source_url} target="_blank" rel="noreferrer">Read the official source <Arrow /></a>
            {parts && <details className="inline-details"><summary>Original context and offsets</summary>
              <p className="source-code">{evidence.canonical_section_id} · [{evidence.start}, {evidence.end})</p>
              <p className="demo-source-text">{parts.before}<mark>{parts.selected}</mark>{parts.after}</p>
            </details>}
          </> : <p className="muted">The recorded run returned no verified quotation. {active.retrieved && `Its first retrieval result was ${sectionLabel(active.retrieved)}.`}</p>}
          <div id="demo-trace" hidden={!traceOpen}>
            <h4>Recorded trace</h4>
            <ol className="trace-list">{active.trace.map((event, index) => <li key={index}><span>{event.operation}</span><code>{event.node} · {event.status}</code></li>)}</ol>
          </div>
        </div>
      </div>
    </div>
  </div>;
}
