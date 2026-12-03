#!/usr/bin/env python3
"""
Export gold annotation worklist with dual-review columns (Sprint 1).

Fields for operators (verbatim historical PT; blank → 0):
  critical schema fields + status, reviewer_a, reviewer_b, adjudicator,
  agreement (yes|no|pending), notes
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

FIELDS_TO_ANNOTATE = [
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
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    rows = list(csv.DictReader(args.benchmark.open(encoding="utf-8")))
    out_rows = []
    for r in rows:
        base = {
            "path": r.get("path", ""),
            "sha256": r.get("sha256", ""),
            "book_id": r.get("book_id", ""),
            "city": r.get("city", ""),
            "year": r.get("year", ""),
            "page": r.get("page", ""),
            "status": "todo",
            "reviewer_a": "",
            "reviewer_b": "",
            "adjudicator": "",
            "agreement": "pending",
            "reviewed_at_a": "",
            "reviewed_at_b": "",
            "notes": "",
        }
        for f in FIELDS_TO_ANNOTATE:
            base[f] = ""
            base[f"{f}__b"] = ""  # second annotator (optional)
        out_rows.append(base)
    fields = list(out_rows[0].keys()) if out_rows else []
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)
    print(
        f"Wrote {args.out} n={len(out_rows)} critical_fields={len(FIELDS_TO_ANNOTATE)} dual_review=yes"
    )


if __name__ == "__main__":
    main()
