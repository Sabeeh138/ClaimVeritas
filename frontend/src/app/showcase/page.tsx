import type { Metadata } from "next";
import snapshot from "./snapshot.json";
import { Showcase } from "./showcase";
import type { ShowcaseData } from "./types";

export const metadata: Metadata = { title: "Research showcase", description: "Explore all 20 measured cases, their source evidence and recorded investigation traces." };

export default function SavedDemoAlias() {
  const data = snapshot as unknown as ShowcaseData;
  return <Showcase data={{
    ...data, runs: { "CV-01": data.runs["CV-01"] }, sources: {}, retrieval: {},
  }} archiveOnDemand />;
}
