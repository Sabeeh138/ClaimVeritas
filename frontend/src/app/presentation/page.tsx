import type { Metadata } from "next";
import Link from "next/link";
import { Arrow } from "@/components/brand";
import { HistoricalResult } from "@/components/historical-result";
import historicalRecord from "../../../../docs/presentation-assets/accepted-art11.json";

export const metadata: Metadata = { title: "Historical OpenAI execution" };

export default async function PresentationPage() {
  let savedRecord: unknown;
  try {
    const backend = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(backend + "/api/v1/presentation/art11", {
      cache: "no-store",
      signal: AbortSignal.timeout(4000),
    });
    if (response.ok) savedRecord = await response.json();
  } catch {
    // The documented historical export remains available when PostgreSQL is offline.
  }
  return <main id="main-content" tabIndex={-1} className="product-page presentation-page wrap">
    <header className="product-heading"><div>
      <p className="eyebrow">Historical execution · Article 11</p>
      <h1>Saved OpenAI verification.</h1>
      <p>Original English Official Journal, 12 July 2024. Read the recorded verdict, provider accounting, and checked source quotations.</p>
    </div><Link href="/workspace" className="text-link">Open workspace <Arrow /></Link></header>
    <HistoricalResult savedRecord={savedRecord} archivedRecord={historicalRecord} />
    <footer className="product-footer">Quotation integrity does not establish correct legal interpretation.</footer>
  </main>;
}
