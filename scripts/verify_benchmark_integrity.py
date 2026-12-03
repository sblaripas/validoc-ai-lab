#!/usr/bin/env python3
"""
Record and verify benchmark_v1 selection integrity (paths + optional sha256).

Writes data/canonical/benchmark_v1_integrity.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selection", type=Path, required=True)
    ap.add_argument("--reserve", type=Path, default=None)
    ap.add_argument("--canonical", type=Path, default=None, help="inventory with sha256")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    sel = list(csv.DictReader(args.selection.open(encoding="utf-8")))
    res = list(csv.DictReader(args.reserve.open(encoding="utf-8"))) if args.reserve and args.reserve.exists() else []

    sha_map = {}
    if args.canonical and args.canonical.exists():
        for r in csv.DictReader(args.canonical.open(encoding="utf-8")):
            if r.get("path") and r.get("sha256"):
                sha_map[r["path"]] = r["sha256"]

    def pack(rows: list[dict], label: str) -> dict:
        paths = [r.get("path") or "" for r in rows]
        blob = "\n".join(sorted(paths)).encode("utf-8")
        return {
            "label": label,
            "count": len(rows),
            "path_list_sha256": hashlib.sha256(blob).hexdigest(),
            "cities": sorted({r.get("city") for r in rows if r.get("city")}),
            "books": sorted({r.get("book_id") for r in rows if r.get("book_id")}),
            "with_sha256": sum(1 for p in paths if sha_map.get(p)),
        }

    doc = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "selection": pack(sel, "benchmark_v1"),
        "reserve": pack(res, "benchmark_v1_reserve") if res else None,
        "policy": {
            "training_exclusion": True,
            "prompt_optimization_exclusion": True,
            "note": "Frozen benchmark pages must not enter training or answer-leaking indexes.",
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(doc, indent=2))


if __name__ == "__main__":
    main()
