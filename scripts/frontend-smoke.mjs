import assert from "node:assert/strict";
const base = process.env.FRONTEND_URL ?? "http://127.0.0.1:3000";
const get = (route, options = {}) => fetch(base + route, { signal: AbortSignal.timeout(15000), ...options });

const landing = await get("/");
assert.equal(landing.status, 200);
const landingHtml = await landing.text();
for (const text of ["Verify claims.", "Saved investigation — no new model inference.", "id=\"workflow\"", "id=\"evaluation\""]) {
  assert.ok(landingHtml.includes(text), text);
}

const legacyId = "a93313c1-0a16-48d2-ab8a-f2850d89b7a6";
const legacy = await get("/?run=" + legacyId, { redirect: "manual" });
assert.equal(legacy.status, 307);
assert.equal(legacy.headers.get("location"), "/workspace?run=" + legacyId);

const response = await fetch(base + "/workspace", { signal: AbortSignal.timeout(15000) });
assert.equal(response.status, 200);
const html = await response.text();
for (const text of ["Ask a regulatory question.", "What would you like to verify?",
  "Evidence starts with a question.", "Saved run ID", "Not legal advice"]) {
  assert.ok(html.includes(text), text);
}
assert.ok(html.includes('id="claim"'));
assert.ok(html.includes('aria-live="polite"'));
assert.ok(!html.includes("Offline mock assessment scenario"));
const status = await (await fetch(base+"/api/v1/investigate")).json();
assert.equal(typeof status.available,"boolean");
assert.equal(status.authorized,process.env.CLAIMVERITAS_EXPECT_LOCAL_AUTO_UNLOCK === "1");
console.log("G6 frontend HTTP smoke passed: labelled form, empty state, saved-run control and disclaimer.");
console.log("Landing and legacy saved-run redirect passed.");
