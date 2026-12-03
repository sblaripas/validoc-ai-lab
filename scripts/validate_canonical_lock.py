#!/usr/bin/env python3
"""
Validate corpus canonical lock integrity.

Checks:
  - manifest_lock.json present and readable
  - inventory_canonical.csv (or _clean) rows match lock.canonical_pages (± tolerance)
  - optional: re-hash a sample or all paths under --root and compare sha256
  - report missing files

Usage (corpus root):
  python3 validoc-ai-3.1/scripts/validate_canonical_lock.py \
    --root . \
    --canonical-dir validoc-ai-3.1/data/canonical \
    --sample 0
  # --sample 0 = full re-hash (slow); --sample 100 = random 100 files
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from pathlib import Path


def sha256_file(p: Path, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--canonical-dir", type=Path, required=True)
    ap.add_argument("--sample", type=int, default=50, help="0=all, N=random sample")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    can = args.canonical_dir

    report: dict = {"ok": True, "errors": [], "warnings": []}

    lock_path = can / "manifest_lock.json"
    if not lock_path.exists():
        report["ok"] = False
        report["errors"].append("missing manifest_lock.json")
        print(json.dumps(report, indent=2))
        sys.exit(2)

    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    report["lock"] = {
        "canonical_pages": lock.get("canonical_pages"),
        "unique_sha256": lock.get("unique_sha256"),
        "books": lock.get("books"),
        "locked_at": lock.get("locked_at"),
    }

    inv_path = can / "inventory_canonical_clean.csv"
    if not inv_path.exists():
        inv_path = can / "inventory_canonical.csv"
    if not inv_path.exists():
        report["ok"] = False
        report["errors"].append("missing inventory_canonical.csv")
        print(json.dumps(report, indent=2))
        sys.exit(2)

    rows = list(csv.DictReader(inv_path.open(encoding="utf-8")))
    report["inventory_rows"] = len(rows)
    expected = lock.get("canonical_pages") or lock.get("unique_sha256")
    if expected is not None and abs(len(rows) - int(expected)) > 2:
        # clean may drop conflict losers
        if "clean" not in inv_path.name:
            report["warnings"].append(
                f"row count {len(rows)} vs lock canonical_pages {expected}"
            )
        else:
            report["inventory_note"] = "using clean inventory (conflicts dropped)"

    # path existence
    missing = []
    for r in rows:
        rel = (r.get("path") or "").lstrip("./")
        if not (args.root / rel).is_file():
            missing.append(rel)
    report["missing_files"] = len(missing)
    report["missing_sample"] = missing[:20]
    if missing:
        report["ok"] = False
        report["errors"].append(f"{len(missing)} paths missing on disk")

    # optional re-hash
    candidates = [r for r in rows if r.get("sha256") and r.get("path")]
    if args.sample == 0:
        sample = candidates
    else:
        rng = random.Random(args.seed)
        sample = rng.sample(candidates, min(args.sample, len(candidates))) if candidates else []

    mismatches = []
    checked = 0
    for r in sample:
        rel = (r.get("path") or "").lstrip("./")
        p = args.root / rel
        if not p.is_file():
            continue
        got = sha256_file(p)
        checked += 1
        if got.lower() != (r.get("sha256") or "").lower():
            mismatches.append({"path": rel, "expected": r["sha256"], "got": got})

    report["rehash_checked"] = checked
    report["rehash_mismatches"] = len(mismatches)
    report["rehash_mismatch_sample"] = mismatches[:10]
    if mismatches:
        report["ok"] = False
        report["errors"].append(f"{len(mismatches)} SHA-256 mismatches")

    out = can / "lock_validation.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
