"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { MetricCard } from "@/components/MetricCard";

type ManifestKind = "pilot" | "benchmark" | "all";

type ManifestPayload = {
  kind: string;
  rows: Array<Record<string, string>>;
  total: number;
  error?: string;
};

type Status = {
  counts: { pilotRows: number; benchmarkRows: number; allUploadRows: number };
  files: { uploadPilot: boolean; uploadBenchmark: boolean; uploadAll: boolean };
  validocBaseUrl: string;
};

export default function UploadPage() {
  const [kind, setKind] = useState<ManifestKind>("pilot");
  const [q, setQ] = useState("");
  const [data, setData] = useState<ManifestPayload | null>(null);
  const [status, setStatus] = useState<Status | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void fetch("/api/status")
      .then((r) => r.json())
      .then(setStatus)
      .catch(() => null);
  }, []);

  useEffect(() => {
    setLoading(true);
    setError(null);
    void fetch(`/api/manifests/${kind}?limit=200`)
      .then(async (r) => {
        const j = await r.json();
        if (!r.ok) throw new Error(j.error || "Failed");
        setData(j);
      })
      .catch((e) => setError(String(e.message || e)))
      .finally(() => setLoading(false));
  }, [kind]);

  const filtered = useMemo(() => {
    const rows = data?.rows || [];
    if (!q.trim()) return rows;
    const needle = q.toLowerCase();
    return rows.filter((r) =>
      [r.path, r.book_id, r.city, r.page, r.sha256].join(" ").toLowerCase().includes(needle),
    );
  }, [data, q]);

  function downloadCsv() {
    window.open(`/api/manifests/${kind}?download=1`, "_blank");
  }

  function copyPaths() {
    const text = filtered.map((r) => r.path).filter(Boolean).join("\n");
    void navigator.clipboard.writeText(text);
  }

  const validoc = status?.validocBaseUrl || "http://localhost:3000";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Upload</h1>
        <p className="mt-1 text-sm text-slate-600">
          Choose a canonical manifest, review pages, then send files into{" "}
          <strong>ValidDoc bulk</strong> (<code className="text-xs">/upload</code>).
        </p>
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <MetricCard label="Pilot" value={status?.counts.pilotRows ?? "—"} tone={status?.files.uploadPilot ? "ok" : "warn"} />
        <MetricCard label="Benchmark" value={status?.counts.benchmarkRows ?? "—"} />
        <MetricCard label="Full corpus" value={status?.counts.allUploadRows ?? "—"} />
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {(["pilot", "benchmark", "all"] as ManifestKind[]).map((k) => (
          <button
            key={k}
            type="button"
            onClick={() => setKind(k)}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium ${
              kind === k ? "bg-brand-600 text-white" : "bg-white border border-slate-200 text-slate-700"
            }`}
          >
            {k}
          </button>
        ))}
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Filter path, book, city…"
          className="ml-auto min-w-[200px] flex-1 rounded-lg border border-slate-200 px-3 py-1.5 text-sm"
        />
        <button type="button" onClick={copyPaths} className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm">
          Copy paths
        </button>
        <button type="button" onClick={downloadCsv} className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-sm">
          Download CSV
        </button>
        <a
          href={`${validoc}/upload`}
          target="_blank"
          rel="noreferrer"
          className="rounded-lg bg-brand-600 px-3 py-1.5 text-sm font-semibold text-white no-underline"
        >
          Open ValidDoc upload
        </a>
      </div>

      {error ? (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          {error}
          <div className="mt-1 text-xs">
            Generate manifests first:{" "}
            <code>python3 validoc-ai-3.1/scripts/make_upload_manifest.py …</code>
          </div>
        </div>
      ) : null}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-4 py-2 text-xs text-slate-500">
          {loading ? "Loading…" : `${filtered.length} rows shown`}
          {data?.total ? ` · ${data.total} in file` : ""}
        </div>
        <div className="max-h-[480px] overflow-auto">
          <table className="min-w-full text-left text-sm">
            <thead className="sticky top-0 bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-3 py-2">Book</th>
                <th className="px-3 py-2">Page</th>
                <th className="px-3 py-2">City</th>
                <th className="px-3 py-2">Bytes</th>
                <th className="px-3 py-2">Path</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((r, i) => (
                <tr key={r.path || i} className="border-t border-slate-100 hover:bg-slate-50">
                  <td className="px-3 py-1.5 font-mono text-xs">{r.book_id}</td>
                  <td className="px-3 py-1.5 tabular-nums">{r.page}</td>
                  <td className="px-3 py-1.5">{r.city}</td>
                  <td className="px-3 py-1.5 tabular-nums text-xs text-slate-500">{r.bytes}</td>
                  <td className="max-w-md truncate px-3 py-1.5 font-mono text-[11px] text-slate-600" title={r.path}>
                    {r.path}
                  </td>
                </tr>
              ))}
              {!loading && filtered.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-3 py-8 text-center text-slate-500">
                    No rows. Run make_upload_manifest.py from the corpus root.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </div>

      <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-600">
        <li>Prefer <strong>pilot</strong> first (~400 pages including benchmark).</li>
        <li>
          In ValidDoc, use batch upload wizard → register → finalize &amp; enqueue (app ≥ 0.10.4).
        </li>
        <li>
          Watch progress on{" "}
          <Link href="/monitor" className="font-medium">
            Lab Monitor
          </Link>{" "}
          and{" "}
          <a href={`${validoc}/operations`} target="_blank" rel="noreferrer">
            ValidDoc /operations
          </a>
          .
        </li>
      </ol>
    </div>
  );
}
