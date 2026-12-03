import type { Metadata } from "next";
import "./globals.css";
import { SiteHeader } from "@/components/SiteHeader";
import { getCorpusStatus } from "@/lib/status";

export const metadata: Metadata = {
  title: "ValiDoc AI Lab — Corpus workflow",
  description: "Upload manifests, batch pipeline, and monitoring for ValiDoc AI 3.1",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const status = getCorpusStatus();
  return (
    <html lang="en">
      <body>
        <SiteHeader version={status.version} />
        <main id="main-content" className="mx-auto max-w-6xl px-4 py-6">
          {children}
        </main>
        <footer className="border-t border-slate-200 bg-white">
          <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3 text-xs text-slate-500">
            <span>validoc-ai-lab · v{status.version || "3.1.1"}</span>
            <span className="font-mono text-[10px] text-slate-400 truncate max-w-md">
              {status.packageRoot}
            </span>
            <a
              href={status.validocBaseUrl}
              target="_blank"
              rel="noreferrer"
              className="text-brand-600"
            >
              Open ValidDoc app →
            </a>
          </div>
        </footer>
      </body>
    </html>
  );
}
