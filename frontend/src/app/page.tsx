import fixture from "../../../contracts/fixtures/mock_run.json";
import { ContractPreview } from "@/components/contract-preview";
import type { components } from "@/lib/api.generated";

// Imported JSON widens enum literals. Backend contract tests validate this exact file.
const mockRun = fixture as components["schemas"]["RunResponse"];

export default function Home() {
  return <main>
    <p className="eyebrow">CLAIMVERITAS · G0 FOUNDATION</p>
    <h1>Traceable evidence. Reviewable claims.</h1>
    <p className="notice">Synthetic contract preview only. These fixtures are invented test data, contain no EU AI Act quotations, and are not claim-verification results.</p>
    <p>The MVP will accept up to 1,500 characters and five atomic claims. Verification, retrieval and review submission arrive in later goals.</p>
    <ContractPreview run={mockRun} />
    <footer><p>University research prototype. Not legal advice or compliance certification.</p></footer>
  </main>;
}
