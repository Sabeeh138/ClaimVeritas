"use client";

export default function WorkspaceError({ reset }: { reset: () => void }) {
  return <main id="main-content" tabIndex={-1} className="product-page wrap">
    <h1>Investigation unavailable</h1>
    <p role="alert">The workspace could not load. Try loading this page again.</p>
    <button onClick={reset}>Retry loading workspace</button>
  </main>;
}
