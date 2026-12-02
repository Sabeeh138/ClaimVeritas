import { Workspace } from "@/components/workspace";
import Link from "next/link";
export default async function Home({
  searchParams,
}: {
  searchParams: Promise<{ run?: string }>;
}) {
  const { run } = await searchParams;
  const initialRunId =
    typeof run === "string" && /^[0-9a-f-]{36}$/i.test(run) ? run : "";
  return (
    <main>
      <header>
        <p className="eyebrow">CLAIMVERITAS / RESEARCH WORKSPACE</p>
        <h1>
          Check the claim.
          <br />
          Inspect the evidence.
        </h1>
        <p>
          Explore claims against a pinned English EU AI Act source, with
          original quotations and reviewable decisions.
        </p>
      </header>
      <p className="notice">
        <strong>Offline demonstration</strong> · Choose the mock assessment
        behavior. Every submission runs real retrieval, reference traversal and
        quotation checks. Mock verdicts demonstrate routing and require
        independent human interpretation.
      </p>
      <p><Link href="/presentation">Open the authentic saved OpenAI execution →</Link> · Read-only historical result; no API credits spent.</p>
      <Workspace initialRunId={initialRunId} />
      <footer>
        University research prototype. Not legal advice or compliance
        certification.
      </footer>
    </main>
  );
}
