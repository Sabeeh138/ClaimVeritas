import { Workspace } from "@/components/workspace";
export default function Home() {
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
        <strong>Offline demonstration</strong> · Verdicts use explicit scripted
        fixtures. New statements receive an insufficient-evidence fixture
        outcome.
      </p>
      <Workspace />
      <footer>
        University research prototype. Not legal advice or compliance
        certification.
      </footer>
    </main>
  );
}
