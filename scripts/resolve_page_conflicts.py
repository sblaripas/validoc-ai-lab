#!/usr/bin/env python3
"""
Resolve page_conflicts_sha.csv by keeping the larger-bytes path per (book_id, page).

Rewrites page_conflicts_sha.csv with canonical_keep yes/no, writes
conflict_resolution.json, and optionally filters inventory_canonical.csv
into inventory_canonical_clean.csv (drops losers).

Usage:
  python3 validoc-ai-3.1/scripts/resolve_page_conflicts.py \
    --conflicts validoc-ai-3.1/data/canonical/page_conflicts_sha.csv \
    --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
    --out-dir validoc-ai-3.1/data/canonical
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conflicts", type=Path, required=True)
    ap.add_argument("--canonical", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if not args.conflicts.exists():
        print(json.dumps({"ok": True, "message": "no conflicts file", "pairs": 0}))
        return

    rows = list(csv.DictReader(args.conflicts.open(encoding="utf-8")))
    if not rows:
        print(json.dumps({"ok": True, "message": "empty conflicts", "pairs": 0}))
        return

    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r.get("book_id") or "", r.get("page") or "")].append(r)

    drop_paths: set[str] = set()
    keep_paths: set[str] = set()
    resolved = []
    for (bid, page), group in groups.items():
        def b(r):
            try:
                return int(r.get("bytes") or 0)
            except ValueError:
                return 0

        ordered = sorted(group, key=b, reverse=True)
        for i, r in enumerate(ordered):
            r = dict(r)
            r["canonical_keep"] = "yes" if i == 0 else "no"
            r["resolution"] = "keep_larger_bytes" if i == 0 else "drop_smaller_or_equal"
            resolved.append(r)
            if i == 0:
                keep_paths.add(r["path"])
            else:
                drop_paths.add(r["path"])

    fields = list(resolved[0].keys())
    out_conflicts = args.out_dir / "page_conflicts_sha.csv"
    with out_conflicts.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(resolved)

    # filter canonical
    canon = list(csv.DictReader(args.canonical.open(encoding="utf-8")))
    clean = [r for r in canon if r.get("path") not in drop_paths]
    out_clean = args.out_dir / "inventory_canonical_clean.csv"
    if clean:
        with out_clean.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(clean[0].keys()), extrasaction="ignore")
            w.writeheader()
            w.writerows(clean)

    summary = {
        "pairs": len(groups),
        "kept": len(keep_paths),
        "dropped": len(drop_paths),
        "canonical_in": len(canon),
        "canonical_clean": len(clean),
        "drop_paths": sorted(drop_paths),
        "outputs": {
            "page_conflicts_sha": str(out_conflicts),
            "inventory_canonical_clean": str(out_clean),
        },
    }
    (args.out_dir / "conflict_resolution.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
