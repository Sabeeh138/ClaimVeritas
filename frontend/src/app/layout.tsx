import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClaimVeritas | Foundation preview",
  description: "Offline synthetic API contract preview for ClaimVeritas.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
