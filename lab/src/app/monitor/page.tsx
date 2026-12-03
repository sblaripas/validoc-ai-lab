"use client";

import { useEffect, useState } from "react";
import { MetricCard } from "@/components/MetricCard";
import { FileBadge } from "@/components/FileBadge";

export default function MonitorPage() {
  const [s, setS] = useState<any>(null);
  const [asOf, setAsOf] = useState<string>("");

  function refresh() {
    void fetch("/api/status")
      .then((r) => r.json())
      .then((j) => {
        setS(j);
        setAsOf(new Date().toLocaleString());
      });
  }

  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 3000);
    return () => clearInterval(t);
  }, []);

  const lock = s?.lock || {};
  const upload = s?.uploadSummary || {};
  const conflict = s?.conflictResolution || {};
  const validoc = s?.validocBaseUrl || "http://localhost:3000";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Monitor</h1>
          <p className="mt-1 text-sm text-slate-600">
            Corpus lock + gold readiness · refreshes every 3s · as of {asOf || "—"}
          </p>
        </div>
        <div className="flex gap-2">
          <button type="button" onClick={refresh} className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm">
            Refresh
          </button>
          <a
            href={`${validoc}/operations`}
            target="_blank"
            rel="noreferrer"
            className="rounded-lg bg-brand-600 px-3 py-1.5 text-sm font-semibold text-white no-underline"
          >
            ValidDoc operations
          </a>
          <a
            href={`${validoc}/cma/monitoring`}
            target="_blank"
            rel="noreferrer"
            className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm no-underline text-slate-800"
          >
            CMA monitoring
          </a>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard label="Canonical pages" value={lock.canonical_pages ?? "—"} tone="ok" />
        <MetricCard label="Unique SHA" value={lock.unique_sha256 ?? "—"} />
        <MetricCard label="Conflict pairs" value={lock.page_conflict_pairs ?? conflict.pairs ?? "—"} tone={lock.page_conflict_pairs ? "warn" : "ok"} />
        <MetricCard label="Quarantine" value={lock.quarantine_rows ?? "—"} />
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard label="Pilot eligible" value={upload.upload_eligible ?? s?.counts?.pilotRows ?? "—"} />
        <MetricCard label="Upload pilot rows" value={s?.counts?.pilotRows ?? "—"} />
        <MetricCard label="Gold done" value={s?.counts?.goldDone ?? 0} />
        <MetricCard label="Gold todo" value={s?.counts?.goldTodo ?? 0} tone={s?.counts?.goldTodo ? "warn" : "ok"} />
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-slate-900">Funnel (corpus → ValidDoc)</h2>
        <div className="mt-4 space-y-2">
          {[
            { label: "Tree inventory", ok: s?.files?.inventoryPages, n: "18k paths" },
            { label: "Hashed", ok: s?.files?.inventoryHashed, n: "SHA-256" },
            { label: "Canonical lock", ok: s?.files?.manifestLock, n: lock.canonical_pages },
            { label: "Conflicts resolved", ok: s?.files?.inventoryCanonicalClean || (lock.page_conflict_pairs === 0), n: conflict.dropped != null ? `dropped ${conflict.dropped}` : "—" },
            { label: "Pilot manifest", ok: s?.files?.uploadPilot, n: s?.counts?.pilotRows },
            { label: "Gold worklist", ok: s?.files?.goldWorklist, n: `${s?.counts?.goldDone || 0} done` },
          ].map((row) => (
            <div key={row.label} className="flex items-center gap-3">
              <div className="w-40 text-sm text-slate-700">{row.label}</div>
              <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
                <div
                  className={`h-full rounded-full ${row.ok ? "bg-emerald-500 w-full" : "bg-slate-300 w-1/4"}`}
                />
              </div>
              <div className="w-28 text-right text-xs text-slate-500">{String(row.n ?? "—")}</div>
              <FileBadge ok={!!row.ok} label={row.ok ? "ok" : "wait"} />
            </div>
          ))}
        </div>
      </section>

      {lock.by_city ? (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-sm font-semibold text-slate-900">By city (lock)</h2>
          <div className="mt-3 grid gap-2 sm:grid-cols-3">
            {Object.entries(lock.by_city as Record<string, number>).map(([city, n]) => (
              <div key={city} className="rounded-lg border border-slate-100 px-3 py-2">
                <div className="text-xs text-slate-500">{city}</div>
                <div className="text-lg font-semibold tabular-nums">{n}</div>
              </div>
            ))}
          </div>
        </section>
      ) : null}

      <section className="rounded-xl border border-slate-200 bg-slate-900 p-4 text-xs text-slate-200">
        <div className="font-semibold text-white">Live JSON snapshot</div>
        <pre className="mt-2 max-h-64 overflow-auto">{JSON.stringify({ lock, upload, conflict, counts: s?.counts }, null, 2)}</pre>
      </section>
    </div>
  );
}
