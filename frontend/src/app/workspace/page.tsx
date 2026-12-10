import type { Metadata } from "next";
import { Suspense } from "react";
import Link from "next/link";
import { Workspace } from "@/components/workspace";
import { Arrow } from "@/components/brand";
import { readBackend } from "@/lib/server-api";
import snapshot from "../showcase/snapshot.json";

export const metadata: Metadata = { title: "Verification workspace" };

async function WorkspaceData({ runId, archivedRun, invalid }: {
  runId: string; archivedRun?: unknown; invalid: boolean;
}) {
  const [availability, saved] = await Promise.all([
    readBackend("investigate"),
    runId ? readBackend("runs/" + runId, runId) : undefined,
  ]);
  const error = invalid ? "Enter a valid investigation ID."
    : saved?.status === 404 ? "This investigation was not found."
    : saved?.status === 403 ? "Open this investigation in the browser that submitted it."
    : saved && saved.status !== 200 ? "The saved investigation is temporarily unavailable."
    : saved?.data && (saved.data as {assessment_mode?: string}).assessment_mode !== "hosted" ? "This investigation is unavailable in the live workspace." : "";
  return <Workspace key={runId} initialRunId={runId} archivedRun={archivedRun}
    initialRun={error ? undefined : saved?.data} initialAvailability={availability.data} initialError={error} initialProgress={saved?.scoped} />;
}

export default async function WorkspacePage({
  searchParams,
}: {
  searchParams: Promise<{ run?: string; case?: string }>;
}) {
  const { run, case: caseId } = await searchParams;
  const initialRunId = typeof run === "string" && /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(run) ? run : "";
  const archivedRun = typeof caseId === "string" && Object.hasOwn(snapshot.runs, caseId)
    ? snapshot.runs[caseId as keyof typeof snapshot.runs]
    : undefined;
  const workspace = <WorkspaceData runId={initialRunId} archivedRun={archivedRun} invalid={Boolean(run) && !initialRunId} />;
  return <main id="main-content" tabIndex={-1} className="product-page wrap">
    <header className="product-heading">
      <div><p className="eyebrow">EU AI Act investigation</p><h1>Ask a regulatory question.</h1><p>Investigate a question or claim against the pinned EU AI Act corpus and read the verified sources behind the answer.</p></div>
      <Link className="text-link" href="/showcase#demo">Browse recorded cases <Arrow /></Link>
    </header>
    {run || caseId ? await WorkspaceData({runId: initialRunId, archivedRun, invalid: Boolean(run) && !initialRunId}) :
      <Suspense fallback={<p role="status" className="notice">Loading workspace…</p>}>{workspace}</Suspense>}
    <footer className="product-footer">Frozen official English EU AI Act subset · Not legal advice or compliance certification.</footer>
  </main>;
}
