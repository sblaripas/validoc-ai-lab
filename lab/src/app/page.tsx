import Link from "next/link";
import { getCorpusStatus } from "@/lib/status";
import { MetricCard } from "@/components/MetricCard";
import { FileBadge } from "@/components/FileBadge";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const s = getCorpusStatus();
  const lock = s.lock as { canonical_pages?: number; books?: number; page_conflict_pairs?: number } | null;

  return (
    <div className="space-y-8">
      <section className="rounded-2xl border border-slate-200 bg-gradient-to-br from-white to-brand-50 p-6 shadow-sm">
        <p className="text-sm font-medium text-brand-600">ValiDoc AI 3.1 · Lab</p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight text-slate-900">
          Corpus workflow
        </h1>
        <p className="mt-2 max-w-2xl text-slate-600">
          Prepare pilot and full-batch manifests from the canonical lock, hand them to ValidDoc
          bulk upload, and track gold / pipeline readiness on this machine.
        </p>
        <div className="mt-5 flex flex-wrap gap-3">
          <Link
            href="/upload"
            className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-semibold text-white no-underline shadow-sm hover:bg-brand-700"
          >
            Upload manifests
          </Link>
          <Link
            href="/batch"
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 no-underline hover:bg-slate-50"
          >
            Batch pipeline
          </Link>
          <Link
            href="/monitor"
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 no-underline hover:bg-slate-50"
          >
            Monitor
          </Link>
        </div>
      </section>

      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          label="Canonical pages"
          value={lock?.canonical_pages ?? s.counts.allUploadRows || "—"}
          hint="unique SHA-256"
          tone={lock?.canonical_pages ? "ok" : "warn"}
        />
        <MetricCard label="Books" value={lock?.books ?? s.counts.books || "—"} />
        <MetricCard
          label="Pilot ready"
          value={s.counts.pilotRows || "—"}
          hint="upload_manifest_pilot"
          tone={s.files.uploadPilot ? "ok" : "warn"}
        />
        <MetricCard
          label="Gold done"
          value={`${s.counts.goldDone}/${s.counts.goldDone + s.counts.goldTodo || 0}`}
          hint="worklist progress"
        />
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Pipeline artifacts</h2>
        <div className="mt-3 flex flex-wrap gap-2">
          <FileBadge ok={s.files.inventoryPages} label="inventory_pages" />
          <FileBadge ok={s.files.inventoryHashed} label="hashed" />
          <FileBadge ok={s.files.manifestLock} label="manifest_lock" />
          <FileBadge ok={s.files.inventoryCanonical} label="canonical" />
          <FileBadge ok={s.files.inventoryCanonicalClean} label="canonical_clean" />
          <FileBadge ok={s.files.uploadPilot} label="pilot manifest" />
          <FileBadge ok={s.files.uploadAll} label="all manifest" />
          <FileBadge ok={s.files.goldWorklist} label="gold worklist" />
          <FileBadge ok={s.files.pageConflicts} label="conflicts" />
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <WorkflowCard
          step="1"
          title="Upload"
          href="/upload"
          body="Review pilot / benchmark / full manifests. Copy paths or open ValidDoc bulk upload."
        />
        <WorkflowCard
          step="2"
          title="Batch"
          href="/batch"
          body="See which pipeline stages are complete. Run scripts from the documented checklist."
        />
        <WorkflowCard
          step="3"
          title="Monitor"
          href="/monitor"
          body="Lock metrics, conflict resolution, gold progress, and links to ValidDoc operations."
        />
      </section>
    </div>
  );
}

function WorkflowCard({
  step,
  title,
  href,
  body,
}: {
  step: string;
  title: string;
  href: string;
  body: string;
}) {
  return (
    <Link
      href={href}
      className="block rounded-xl border border-slate-200 bg-white p-5 no-underline shadow-sm transition hover:border-brand-500 hover:shadow-md"
    >
      <div className="text-xs font-semibold uppercase tracking-wide text-brand-600">Step {step}</div>
      <div className="mt-1 text-lg font-semibold text-slate-900">{title}</div>
      <p className="mt-2 text-sm text-slate-600">{body}</p>
    </Link>
  );
}
