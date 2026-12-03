#!/usr/bin/env python3
"""
Verify that paths in a manifest CSV exist under --root.

Usage:
  python3 validoc-ai-3.1/scripts/verify_paths.py \
    --root . \
    --manifest validoc-ai-3.1/data/canonical/upload_manifest_pilot.csv
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--path-column", default="path")
    args = ap.parse_args()

    rows = list(csv.DictReader(args.manifest.open(encoding="utf-8")))
    ok, missing = [], []
    for r in rows:
        rel = (r.get(args.path_column) or "").lstrip("./")
        p = args.root / rel
        if p.is_file():
            ok.append(rel)
        else:
            missing.append(rel)

    out = {
        "manifest": str(args.manifest),
        "total": len(rows),
        "found": len(ok),
        "missing": len(missing),
        "missing_paths": missing[:50],
        "missing_truncated": len(missing) > 50,
    }
    print(json.dumps(out, indent=2))
    if missing:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
