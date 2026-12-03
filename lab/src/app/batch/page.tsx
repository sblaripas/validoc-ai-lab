"use client";

import { useEffect, useState } from "react";
import { MetricCard } from "@/components/MetricCard";
import { FileBadge } from "@/components/FileBadge";

type Status = ReturnType<typeof Object> & {
  files: Record<string, boolean>;
  counts: Record<string, number>;
  lock: Record<string, unknown> | null;
  version: string | null;
  packageRoot: string;
};

const STAGES = [
  { key: "inventoryPages", label: "1. Inventory", cmd: "collect_inventory.py" },
  { key: "inventoryHashed", label: "2. SHA-256 hash", cmd: "hash_corpus.py" },
  { key: "manifestLock", label: "3. Canonical lock", cmd: "finalize_canonical_from_hashes.py" },
  { key: "inventoryCanonicalClean", label: "4. Conflict resolve", cmd: "resolve_page_conflicts.py" },
  { key: "uploadPilot", label: "5. Upload manifests", cmd: "make_upload_manifest.py" },
  { key: "goldWorklist", label: "6. Gold worklist", cmd: "export_gold_worklist.py" },
] as const;

export default function BatchPage() {
  const [status, setStatus] = useState<any>(null);
  const [log, setLog] = useState<string>("");

  function refresh() {
    void fetch("/api/status")
      .then((r) => r.json())
      .then(setStatus);
  }

  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 5000);
    return () => clearInterval(t);
  }, []);

  const files = status?.files || {};
  const doneCount = STAGES.filter((s) => files[s.key]).length;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Batch pipeline</h1>
          <p className="mt-1 text-sm text-slate-600">
            Corpus-side stages before ValidDoc extraction. Scripts run on the host; this page tracks artifacts.
          </p>
        </div>
        <button
          type="button"
          onClick={refresh}
          className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium"
        >
          Refresh
        </button>
      </div>

      <div className="grid gap-3 sm:grid-cols-4">
        <MetricCard label="Stages complete" value={`${doneCount}/${STAGES.length}`} tone={doneCount === STAGES.length ? "ok" : "warn"} />
        <MetricCard label="Canonical" value={(status?.lock as any)?.canonical_pages ?? "—"} />
        <MetricCard label="Pilot rows" value={status?.counts?.pilotRows ?? "—"} />
        <MetricCard label="Package" value={status?.version ?? "—"} />
      </div>

      <ol className="space-y-3">
        {STAGES.map((stage, i) => {
          const ok = !!files[stage.key];
          return (
            <li
              key={stage.key}
              className={`flex items-start gap-4 rounded-xl border px-4 py-3 ${
                ok ? "border-emerald-200 bg-emerald-50/50" : "border-slate-200 bg-white"
              }`}
            >
              <div
                className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                  ok ? "bg-emerald-600 text-white" : "bg-slate-200 text-slate-600"
                }`}
              >
                {ok ? "✓" : i + 1}
              </div>
              <div className="min-w-0 flex-1">
                <div className="font-semibold text-slate-900">{stage.label}</div>
                <code className="mt-0.5 block truncate text-xs text-slate-500">{stage.cmd}</code>
              </div>
              <FileBadge ok={ok} label={ok ? "ready" : "pending"} />
            </li>
          );
        })}
      </ol>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Run on host (corpus root)</h2>
        <pre className="mt-3 overflow-x-auto rounded-lg bg-slate-900 p-4 text-xs leading-relaxed text-slate-100">
{`# One-shot (includes hash — long)
bash validoc-ai-3.1/scripts/run_pipeline.sh .

# Or after lock already exists:
python3 validoc-ai-3.1/scripts/resolve_page_conflicts.py \\
  --conflicts validoc-ai-3.1/data/canonical/page_conflicts_sha.csv \\
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \\
  --out-dir validoc-ai-3.1/data/canonical

python3 validoc-ai-3.1/scripts/make_upload_manifest.py \\
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical_clean.csv \\
  --out-dir validoc-ai-3.1/data/canonical --pilot-size 400 --seed 42`}
        </pre>
        <p className="mt-3 text-xs text-slate-500">
          Package root detected: <span className="font-mono">{status?.packageRoot || "—"}</span>
        </p>
      </section>

      <section className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
        <strong>ValidDoc extraction batch</strong> is separate: after pilot manifest is ready, open{" "}
        <a href={(status?.validocBaseUrl || "http://localhost:3000") + "/upload"} className="font-medium underline">
          ValidDoc /upload
        </a>
        , enqueue jobs, and ensure the Docker worker is healthy.
      </section>
    </div>
  );
}
