import type { Metadata } from "next";
import "@fontsource-variable/instrument-sans";
import "@fontsource/ibm-plex-mono/latin-400.css";
import { SiteNav } from "@/components/site-nav";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "ClaimVeritas — Regulatory intelligence", template: "%s · ClaimVeritas" },
  description: "Investigate regulatory claims against a frozen EU AI Act corpus, with original quotations and reviewable verdicts.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>
    <a className="skip-link" href="#main-content">Skip to content</a>
    <SiteNav />
    {children}
  </body></html>;
}
