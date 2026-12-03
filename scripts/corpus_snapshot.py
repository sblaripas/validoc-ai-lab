#!/usr/bin/env python3
"""
Write corpus_snapshot.json linking lock + benchmark + gold versions.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def load(p: Path):
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"raw_exists": True, "path": str(p)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical-dir", type=Path, required=True)
    ap.add_argument("--gold-dir", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    can = args.canonical_dir
    gold_dir = args.gold_dir or (can.parent / "gold" / "v1")

    snap = {
        "snapshot_at": datetime.now(timezone.utc).isoformat(),
        "version": "corpus-snapshot-v1",
        "lock": load(can / "manifest_lock.json"),
        "lock_validation": load(can / "lock_validation.json"),
        "conflict_resolution": load(can / "conflict_resolution.json"),
        "upload_summary": load(can / "upload_summary.json"),
        "benchmark_integrity": load(can / "benchmark_v1_integrity.json"),
        "gold_manifest": load(gold_dir / "GOLD_MANIFEST.json"),
        "artifacts": {
            "inventory_canonical": (can / "inventory_canonical.csv").exists(),
            "inventory_canonical_clean": (can / "inventory_canonical_clean.csv").exists(),
            "upload_pilot": (can / "upload_manifest_pilot.csv").exists(),
            "gold_worklist": (can / "gold_worklist.csv").exists(),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"wrote": str(args.out), "has_lock": snap["lock"] is not None}, indent=2))


if __name__ == "__main__":
    main()
