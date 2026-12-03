#!/usr/bin/env python3
"""
Freeze gold from completed gold_worklist.csv into data/gold/v1/.

Requires status=done, critical fields filled (or 0), and agreement!=no.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

CRITICAL = [
    "numero_assento",
    "nomes_registando",
    "apelido_registando",
    "sexo",
    "data_nascimento",
    "local_nascimento",
    "distrito",
    "nome_completo_pai",
    "nome_completo_mae",
    "data_registo",
    "conservador_notario",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--worklist", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--min-done-pct", type=float, default=95.0)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader(args.worklist.open(encoding="utf-8")))
    total = len(rows)
    done = [r for r in rows if (r.get("status") or "").strip().lower() == "done"]
    pct = (100.0 * len(done) / total) if total else 0.0
    if pct < args.min_done_pct:
        raise SystemExit(
            f"Refuse freeze: {len(done)}/{total} done = {pct:.1f}% < {args.min_done_pct}%"
        )

    written = 0
    skipped = 0
    disagreed = 0
    for r in done:
        if (r.get("agreement") or "pending").strip().lower() == "no":
            disagreed += 1
            skipped += 1
            continue
        fields = {}
        incomplete = False
        for k in CRITICAL:
            v = (r.get(k) or "").strip()
            if v == "":
                incomplete = True
                break
            fields[k] = v
        if incomplete:
            skipped += 1
            continue
        meta = {
            "path": r.get("path"),
            "sha256": r.get("sha256"),
            "book_id": r.get("book_id"),
            "city": r.get("city"),
            "year": r.get("year"),
            "page": r.get("page"),
            "reviewer_a": r.get("reviewer_a") or r.get("reviewer"),
            "reviewer_b": r.get("reviewer_b"),
            "adjudicator": r.get("adjudicator"),
            "agreement": r.get("agreement") or "pending",
            "notes": r.get("notes"),
            "frozen_at": datetime.now(timezone.utc).isoformat(),
            "fields": fields,
        }
        name = (r.get("sha256") or f"{r.get('book_id')}_{r.get('page')}").strip()
        name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)[:80]
        path = args.out_dir / f"{name}.json"
        path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written += 1

    manifest = {
        "frozen_at": datetime.now(timezone.utc).isoformat(),
        "worklist": str(args.worklist),
        "total_rows": total,
        "done_rows": len(done),
        "done_pct": round(pct, 2),
        "written": written,
        "skipped_incomplete_or_disagreement": skipped,
        "disagreement_rows": disagreed,
        "critical_fields": CRITICAL,
        "policy": {
            "min_done_pct": args.min_done_pct,
            "exclude_from_training": True,
            "target_field_accuracy": 0.99,
            "dual_review_sample_min": 20,
        },
    }
    (args.out_dir / "GOLD_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
