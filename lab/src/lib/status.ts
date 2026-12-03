import path from "node:path";
import { existsSync, readFileSync } from "node:fs";
import { canonicalDir, reportsDir, packageRoot } from "./paths";
import { readCsv, readJsonFile } from "./csv";

export type CorpusStatus = {
  packageRoot: string;
  version: string | null;
  lock: Record<string, unknown> | null;
  uploadSummary: Record<string, unknown> | null;
  conflictResolution: Record<string, unknown> | null;
  inventorySummary: Record<string, unknown> | null;
  files: {
    inventoryPages: boolean;
    inventoryHashed: boolean;
    inventoryCanonical: boolean;
    inventoryCanonicalClean: boolean;
    uploadPilot: boolean;
    uploadAll: boolean;
    uploadBenchmark: boolean;
    goldWorklist: boolean;
    pageConflicts: boolean;
    quarantine: boolean;
    manifestLock: boolean;
  };
  counts: {
    pilotRows: number;
    benchmarkRows: number;
    allUploadRows: number;
    goldTodo: number;
    goldDone: number;
    books: number;
  };
  validocBaseUrl: string;
};

function countCsv(name: string): number {
  return readCsv(path.join(canonicalDir(), name)).length;
}

export function getCorpusStatus(): CorpusStatus {
  const root = packageRoot();
  const can = canonicalDir();
  const f = (name: string) => existsSync(path.join(can, name));

  const gold = readCsv(path.join(can, "gold_worklist.csv"));
  const goldDone = gold.filter((r) => (r.status || "").toLowerCase() === "done").length;

  const versionPath = path.join(root, "VERSION");
  let version: string | null = null;
  if (existsSync(versionPath)) {
    version = readFileSync(versionPath, "utf8").trim().split("\n")[0];
  }

  return {
    packageRoot: root,
    version,
    lock: readJsonFile(path.join(can, "manifest_lock.json")),
    uploadSummary: readJsonFile(path.join(can, "upload_summary.json")),
    conflictResolution: readJsonFile(path.join(can, "conflict_resolution.json")),
    inventorySummary: readJsonFile(path.join(reportsDir(), "inventory_summary.json")),
    files: {
      inventoryPages: f("inventory_pages.csv"),
      inventoryHashed: f("inventory_pages_hashed.csv"),
      inventoryCanonical: f("inventory_canonical.csv"),
      inventoryCanonicalClean: f("inventory_canonical_clean.csv"),
      uploadPilot: f("upload_manifest_pilot.csv"),
      uploadAll: f("upload_manifest_all.csv"),
      uploadBenchmark: f("upload_manifest_benchmark.csv"),
      goldWorklist: f("gold_worklist.csv"),
      pageConflicts: f("page_conflicts_sha.csv"),
      quarantine: f("quarantine_final.csv") || f("quarantine.csv"),
      manifestLock: f("manifest_lock.json"),
    },
    counts: {
      pilotRows: countCsv("upload_manifest_pilot.csv"),
      benchmarkRows:
        countCsv("upload_manifest_benchmark.csv") || countCsv("benchmark_v1_selection.csv"),
      allUploadRows: countCsv("upload_manifest_all.csv"),
      goldTodo: gold.filter((r) => (r.status || "todo").toLowerCase() === "todo").length,
      goldDone,
      books: countCsv("books_summary.csv") || countCsv("books_summary_canonical.csv"),
    },
    validocBaseUrl: process.env.VALIDOC_BASE_URL || "http://localhost:3000",
  };
}
