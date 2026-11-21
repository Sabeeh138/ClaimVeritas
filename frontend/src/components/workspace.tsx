"use client";
import { FormEvent, useState } from "react";
import type { components } from "@/lib/api.generated";
type Run = components["schemas"]["RunResponse"];
type Result = components["schemas"]["AtomicResult"];
const verdicts = [
  "SUPPORTED",
  "CONTRADICTED",
  "INSUFFICIENT_EVIDENCE",
  "NEEDS_REVIEW",
] as const;
const examples = [
  "Technical documentation must be prepared before market placement.",
  "Technical documentation may always be prepared after market placement.",
  "The requirements have uncertain applicability to my system.",
  "The corpus establishes a worldwide tax rate.",
];

export function parseRun(value: unknown): Run {
  const run = value as Run;
  if (
    !run ||
    typeof run.run_id !== "string" ||
    run.model_id !== "offline-g6-fixture" ||
    !Array.isArray(run.atomic_results) ||
    !run.atomic_results.length ||
    run.atomic_results.length > 5
  )
    throw new Error("Invalid API result.");
  for (const result of run.atomic_results) {
    if (
      !verdicts.includes(result.machine_verdict) ||
      typeof result.atomic_claim !== "string" ||
      typeof result.reasoning !== "string" ||
      !Array.isArray(result.evidence) ||
      !Array.isArray(result.review_history)
    )
      throw new Error("Invalid claim response.");
    for (const e of result.evidence) {
      if (
        e.verified !== true ||
        e.document_version !== run.document_version ||
        typeof e.quote !== "string" ||
        !e.quote.trim() ||
        !Number.isInteger(e.start) ||
        !Number.isInteger(e.end) ||
        e.start < 0 ||
        e.end - e.start !== Array.from(e.quote).length ||
        !e.canonical_section_id.startsWith(run.document_version + ":") ||
        !e.source_url.startsWith(
          "https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#",
        )
      )
        throw new Error("Invalid evidence response.");
    }
  }
  return run;
}
export async function api(path: string, body?: unknown): Promise<unknown> {
  const response = await fetch("/api/v1/" + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: AbortSignal.timeout(25000),
    cache: "no-store",
  });
  if (!response.ok)
    throw new Error(
      response.status === 404
        ? "Result not found."
        : "Request failed. Check the local services and retry.",
    );
  return response.json();
}
function Review({
  result,
  refresh,
}: {
  result: Result;
  refresh: () => Promise<void>;
}) {
  const [verdict, setVerdict] = useState(
    result.review_decision?.final_verdict ?? result.machine_verdict,
  );
  const [note, setNote] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  async function save(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      await api(`results/${result.result_id}/reviews`, {
        final_verdict: verdict,
        note,
      });
      await refresh();
      setStatus("Review saved.");
      setNote("");
    } catch {
      setStatus("Review failed. Check whether reviewer writes are enabled.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>
        Local reviewer decision · {(result.review_history ?? []).length} saved
      </summary>
      <p>Original suggestion · {result.machine_verdict}</p>
      <form onSubmit={save}>
        <label>
          Reviewer verdict
          <select
            value={verdict}
            onChange={(e) => setVerdict(e.target.value as typeof verdict)}
          >
            {verdicts.map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
        <label>
          Note
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            maxLength={1000}
            rows={3}
          />
        </label>
        <button disabled={busy}>{busy ? "Saving…" : "Save review"}</button>
        <p role="status">{status}</p>
      </form>
      {(result.review_history ?? []).map((r) => (
        <p key={r.review_id}>
          {r.final_verdict} · {r.note || "No note"} · {r.created_at}
        </p>
      ))}
    </details>
  );
}
export function ResultCards({
  run,
  refresh,
}: {
  run: Run;
  refresh: () => Promise<void>;
}) {
  return (
    <section aria-label="Claim results">
      {run.atomic_results.map((result) => (
        <article key={result.result_id}>
          <span className={`badge ${result.machine_verdict.toLowerCase()}`}>
            {result.machine_verdict.replaceAll("_", " ")}
          </span>
          <h2>{result.atomic_claim}</h2>
          <p>{result.reasoning}</p>
          {result.needs_review && <p>Human review requested</p>}
          {!result.evidence.length && (
            <p>No verified evidence for this fixture.</p>
          )}
          {result.evidence
            .filter((e) => e.verified === true)
            .map((e, i) => (
              <section className="evidence" key={i}>
                <strong>{e.canonical_section_id.split(":").at(-1)}</strong>
                <p className="metadata">Quotation checked against source</p>
                <blockquote>{e.quote}</blockquote>
                <a href={e.source_url} target="_blank" rel="noreferrer">
                  Open official source ↗
                </a>
                <details>
                  <summary>Citation details</summary>
                  <p className="metadata">
                    {e.document_version} · offsets [{e.start}, {e.end}) ·{" "}
                    {e.retrieval_method}
                  </p>
                  {e.retrieval_path.length ? (
                    e.retrieval_path.map((p, n) => (
                      <p key={n}>
                        {p.from_section_id} → {p.to_section_id}
                      </p>
                    ))
                  ) : (
                    <p>Direct source selection in offline fixture.</p>
                  )}
                  <button
                    onClick={() =>
                      navigator.clipboard.writeText(
                        `${e.canonical_section_id} ${e.source_url}`,
                      )
                    }
                  >
                    Copy citation
                  </button>
                </details>
              </section>
            ))}
          <Review result={result} refresh={refresh} />
        </article>
      ))}
    </section>
  );
}
export function ResultArea({
  busy,
  error,
  run,
  refresh,
}: {
  busy: boolean;
  error: string;
  run: Run | null;
  refresh: () => Promise<void>;
}) {
  return (
    <section aria-live="polite" aria-busy={busy}>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {busy ? (
        <p role="status">Checking the local source…</p>
      ) : run ? (
        <>
          <p className="metadata">
            Offline mock assessment · saved run {run.run_id}
          </p>
          <ResultCards run={run} refresh={refresh} />
        </>
      ) : (
        <div className="empty">
          <h2>Evidence starts with a claim.</h2>
          <p>
            Submit a statement to inspect source quotations and record a review.
          </p>
        </div>
      )}
    </section>
  );
}

export function Workspace() {
  const [text, setText] = useState("");
  const [run, setRun] = useState<Run | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [savedId, setSavedId] = useState("");
  async function load() {
    setRun(parseRun(await api("runs/" + encodeURIComponent(savedId))));
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (
      !text.trim() ||
      Array.from(text).length > 1500 ||
      text.split("\n").filter((s) => s.trim()).length > 5
    ) {
      setError("Enter up to five nonempty lines and 1,500 characters.");
      return;
    }
    setBusy(true);
    setRun(null);
    try {
      const data = parseRun(await api("verify", { text }));
      setRun(data);
      setSavedId(data.run_id);
    } catch {
      setError(
        "Submission failed or timed out. Check local services and retry.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="workspace">
      <section className="input-panel">
        <form onSubmit={submit}>
          <label htmlFor="claim">What would you like to check?</label>
          <textarea
            id="claim"
            rows={6}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Use one line per atomic claim."
            aria-describedby="limits"
          />
          <p id="limits" className="metadata">
            {Array.from(text).length}/1,500 characters · up to five claims
          </p>
          <button disabled={busy || !text.trim()}>
            {busy ? "Checking source…" : "Check claim"}
          </button>
        </form>
        <details>
          <summary>Try an offline example</summary>
          {examples.map((e) => (
            <button className="example" key={e} onClick={() => setText(e)}>
              {e}
            </button>
          ))}
          <button
            className="example"
            onClick={() => setText(examples.join("\n"))}
          >
            Try all four outcomes
          </button>
        </details>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            setBusy(true);
            setError("");
            try {
              await load();
            } catch {
              setError("Cannot load that saved result.");
            } finally {
              setBusy(false);
            }
          }}
        >
          <label>
            Saved run ID
            <input
              value={savedId}
              onChange={(e) => setSavedId(e.target.value)}
            />
          </label>
          <button disabled={busy || !savedId}>Load saved result</button>
        </form>
      </section>
      <ResultArea busy={busy} error={error} run={run} refresh={load} />
    </div>
  );
}
