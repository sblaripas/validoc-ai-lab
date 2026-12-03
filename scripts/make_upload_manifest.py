#!/usr/bin/env python3
"""
Build ValidDoc bulk-upload manifests from inventory_canonical.csv.

Excludes:
  - paths in quarantine_final.csv
  - page_conflicts_sha rows with canonical_keep == no

Writes:
  upload_manifest_all.csv          # full canonical ready to upload
  upload_manifest_pilot.csv        # stratified pilot (default 400 pages)
  upload_manifest_benchmark.csv    # benchmark_v1 core paths only
  upload_paths_all.txt             # one relative path per line (rsync/cp friendly)
  upload_summary.json

Usage (corpus root):
  python3 validoc-ai-3.0/scripts/make_upload_manifest.py \
    --canonical validoc-ai-3.0/data/canonical/inventory_canonical.csv \
    --out-dir validoc-ai-3.0/data/canonical \
    --pilot-size 400 --seed 42
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


def load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return list(csv.DictReader(path.open(encoding="utf-8")))


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = fields or list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--quarantine", type=Path, default=None)
    ap.add_argument("--conflicts", type=Path, default=None)
    ap.add_argument("--benchmark", type=Path, default=None)
    ap.add_argument("--pilot-size", type=int, default=400)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    base = args.canonical.parent
    quarantine_path = args.quarantine or (base / "quarantine_final.csv")
    conflicts_path = args.conflicts or (base / "page_conflicts_sha.csv")
    benchmark_path = args.benchmark or (base / "benchmark_v1_selection.csv")

    rows = load_csv(args.canonical)
    if not rows:
        raise SystemExit(f"empty canonical: {args.canonical}")

    drop_paths: set[str] = set()
    for q in load_csv(quarantine_path):
        if q.get("path"):
            drop_paths.add(q["path"])
    for c in load_csv(conflicts_path):
        if c.get("canonical_keep") == "no" and c.get("path"):
            drop_paths.add(c["path"])

    ready = [r for r in rows if r.get("path") not in drop_paths]
    for r in ready:
        r["upload_eligible"] = "yes"

    # path list
    paths_txt = out / "upload_paths_all.txt"
    paths_txt.write_text("\n".join(r["path"] for r in ready) + "\n", encoding="utf-8")

    # full manifest (slim columns for operators)
    slim_fields = [
        "path", "sha256", "book_id", "city", "year", "page", "bytes",
        "has_xml_sidecar_guess", "upload_eligible",
    ]
    # tolerate missing optional cols
    for r in ready:
        for f in slim_fields:
            r.setdefault(f, "")
    write_csv(out / "upload_manifest_all.csv", ready, slim_fields)

    # benchmark subset
    bench_rows = load_csv(benchmark_path)
    bench_paths = {r.get("path") for r in bench_rows if r.get("path")}
    bench_ready = [r for r in ready if r["path"] in bench_paths]
    write_csv(out / "upload_manifest_benchmark.csv", bench_ready, slim_fields)

    # stratified pilot: by city then book
    rng = random.Random(args.seed)
    by_city: dict[str, list[dict]] = defaultdict(list)
    for r in ready:
        by_city[r.get("city") or "UNK"].append(r)

    pilot: list[dict] = []
    # ensure benchmark pages included first
    pilot_paths = set()
    for r in bench_ready:
        pilot.append(r)
        pilot_paths.add(r["path"])

    remaining_slots = max(0, args.pilot_size - len(pilot))
    cities = sorted(by_city.keys())
    if cities and remaining_slots:
        per_city = max(1, remaining_slots // len(cities))
        extras = remaining_slots - per_city * len(cities)
        for i, city in enumerate(cities):
            pool = [r for r in by_city[city] if r["path"] not in pilot_paths]
            rng.shuffle(pool)
            take = per_city + (1 if i < extras else 0)
            for r in pool[:take]:
                pilot.append(r)
                pilot_paths.add(r["path"])

    write_csv(out / "upload_manifest_pilot.csv", pilot[: args.pilot_size], slim_fields)

    summary = {
        "canonical_input": len(rows),
        "dropped_quarantine_or_conflict": len(drop_paths),
        "upload_eligible": len(ready),
        "benchmark_in_upload": len(bench_ready),
        "pilot_size": len(pilot[: args.pilot_size]),
        "by_city_eligible": dict(Counter(r.get("city") for r in ready)),
        "by_city_pilot": dict(Counter(r.get("city") for r in pilot[: args.pilot_size])),
        "outputs": {
            "upload_manifest_all": str(out / "upload_manifest_all.csv"),
            "upload_manifest_pilot": str(out / "upload_manifest_pilot.csv"),
            "upload_manifest_benchmark": str(out / "upload_manifest_benchmark.csv"),
            "upload_paths_all": str(paths_txt),
        },
        "note": "Use pilot first on M1; full all.csv only after pilot QC gates pass.",
    }
    (out / "upload_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
