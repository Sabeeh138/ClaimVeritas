import { BrandMark } from "./brand";

export function VerificationFlow() {
  return <figure className="verification-flow" aria-labelledby="flow-caption">
    <div className="flow-heading"><span><i /> Evidence pipeline</span><span>System diagram</span></div>
    <div className="flow-diagram">
      <div className="flow-pills flow-inputs"><span>User claim</span><span>Legal corpus</span><span>Linked references</span></div>
      <svg className="flow-connectors" viewBox="0 0 450 205" preserveAspectRatio="none" aria-hidden="true" fill="none">
        <path d="M70 18v20q0 16 17 16h113q25 0 25 21v8m0-65v65m155-65v20q0 16-17 16H250q-25 0-25 21v8M225 118v15q0 20-23 20H88q-18 0-18 19v14m155-68v68m0-68v15q0 20 23 20h114q18 0 18 19v14m-155 1v18" pathLength="1"/>
        <circle cx="70" cy="54" r="2"/><circle cx="380" cy="54" r="2"/><circle cx="225" cy="152" r="2"/>
      </svg>
      <div className="flow-hub"><BrandMark /><span><strong>ClaimVeritas</strong><small>Verification engine</small></span></div>
      <div className="flow-pills flow-outputs"><span>Source checked</span><span>Verified quote</span><span>Traced verdict</span></div>
    </div>
    <figcaption id="flow-caption">Quotation integrity confirms the source text. Verdicts also depend on how the evidence is interpreted.</figcaption>
  </figure>;
}
