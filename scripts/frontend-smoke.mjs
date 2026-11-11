import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const base = process.env.FRONTEND_URL ?? "http://127.0.0.1:3000";
const response = await fetch(base, { signal: AbortSignal.timeout(15000) });
assert.equal(response.status, 200);
const html = await response.text();
const fixture = JSON.parse(await readFile(new URL("../contracts/fixtures/mock_run.json", import.meta.url), "utf8"));
for (const token of ["Synthetic contract preview only", "SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NEEDS_REVIEW", "No evidence in this fixture.", "Human review requested.", "Synthetic review:", fixture.atomic_results[0].evidence[0].quote]) {
  assert.ok(html.includes(token), `Missing rendered content: ${token}`);
}
assert.ok(!html.includes("<form"), "G0 preview must not pretend to submit a claim.");
console.log("Frontend HTTP render smoke passed: four verdicts, fixture quote, review and empty evidence.");
