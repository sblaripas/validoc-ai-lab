#!/usr/bin/env python3
"""
Build true canonical lock from inventory_pages_hashed.csv.

- Groups by sha256 (empty hash → quarantine / missing_file)
- Within each SHA group keeps one path (prefer has_xml, larger bytes, shorter path)
- Re-detects book+page conflicts across different SHAs
- Writes:
    inventory_canonical.csv   # one row per kept SHA
    sha_duplicate_groups.csv  # multi-path same hash
    page_conflicts_sha.csv    # same book_id+page_no, different sha
    quarantine_final.csv
    manifest_lock.json        # counts + lock timestamp
    books_summary_canonical.csv

Usage (from corpus root):
  python3 validoc-ai-3.0/scripts/finalize_canonical_from_hashes.py \
    --hashed validoc-ai-3.0/data/canonical/inventory_pages_hashed.csv \
    --out-dir validoc-ai-3.0/data/canonical
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


def score(row: dict) -> tuple:
    xml = 1 if row.get("has_xml_sidecar_guess") == "yes" else 0
    try:
        b = int(row.get("bytes") or 0)
    except ValueError:
        b = 0
    # shorter path slightly preferred (less nesting noise)
    plen = -len(row.get("path") or "")
    return (b, xml, plen)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hashed", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    rows = list(csv.DictReader(args.hashed.open(encoding="utf-8")))
    if not rows:
        raise SystemExit("empty hashed inventory")
    if "sha256" not in rows[0]:
        raise SystemExit("column sha256 missing — run hash_corpus.py first")

    by_sha: dict[str, list[dict]] = defaultdict(list)
    missing = []
    for r in rows:
        h = (r.get("sha256") or "").strip().lower()
        if not h or len(h) < 32:
            missing.append(r)
            continue
        by_sha[h].append(r)

    keep_rows = []
    dup_group_rows = []
    multi = 0
    for h, group in by_sha.items():
        group_sorted = sorted(group, key=score, reverse=True)
        keep = group_sorted[0]
        keep_rows.append({**keep, "sha256": h, "sha_group_size": len(group)})
        if len(group) > 1:
            multi += 1
            for g in group_sorted[1:]:
                dup_group_rows.append(
                    {
                        "sha256": h,
                        "keep_path": keep["path"],
                        "duplicate_path": g["path"],
                        "keep_bytes": keep.get("bytes"),
                        "dup_bytes": g.get("bytes"),
                        "book_id": keep.get("book_id"),
                        "page": keep.get("page"),
                    }
                )

    # page conflicts: same book+page, different sha
    by_bp: dict[tuple, list[dict]] = defaultdict(list)
    for r in keep_rows:
        bid = r.get("book_id") or ""
        page = r.get("page") or r.get("page_no") or ""
        if bid and bid != "UNKNOWN" and page:
            by_bp[(bid, str(page))].append(r)

    conflict_rows = []
    for (bid, page), group in by_bp.items():
        shas = {g["sha256"] for g in group}
        if len(shas) > 1:
            for g in group:
                conflict_rows.append(
                    {
                        "book_id": bid,
                        "page": page,
                        "sha256": g["sha256"],
                        "path": g["path"],
                        "bytes": g.get("bytes"),
                        "canonical_keep": "yes" if g is max(group, key=score) else "no",
                    }
                )

    quar = []
    for r in missing:
        quar.append(
            {
                "path": r.get("path"),
                "book_id": r.get("book_id"),
                "page": r.get("page"),
                "bytes": r.get("bytes"),
                "reason": "missing_or_empty_sha256",
            }
        )
    for r in rows:
        if r.get("quarantine") == "yes" or r.get("scan_tier") == "corrupt":
            quar.append(
                {
                    "path": r.get("path"),
                    "book_id": r.get("book_id"),
                    "page": r.get("page"),
                    "bytes": r.get("bytes"),
                    "reason": r.get("quarantine_reason") or r.get("scan_tier") or "quarantine",
                }
            )

    # write keep inventory
    fields = list(keep_rows[0].keys())
    inv_out = args.out_dir / "inventory_canonical.csv"
    with inv_out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(keep_rows)

    with (args.out_dir / "sha_duplicate_groups.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "sha256", "keep_path", "duplicate_path", "keep_bytes", "dup_bytes", "book_id", "page",
            ],
        )
        w.writeheader()
        w.writerows(dup_group_rows)

    with (args.out_dir / "page_conflicts_sha.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["book_id", "page", "sha256", "path", "bytes", "canonical_keep"],
        )
        w.writeheader()
        w.writerows(conflict_rows)

    # unique quarantine by path
    seen = set()
    quar_u = []
    for q in quar:
        p = q.get("path")
        if p in seen:
            continue
        seen.add(p)
        quar_u.append(q)
    with (args.out_dir / "quarantine_final.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "book_id", "page", "bytes", "reason"])
        w.writeheader()
        w.writerows(quar_u)

    books = Counter(r.get("book_id") for r in keep_rows)
    cities = Counter(r.get("city") for r in keep_rows)
    with (args.out_dir / "books_summary_canonical.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["book_id", "pages"])
        w.writeheader()
        for bid, n in books.most_common():
            w.writerow({"book_id": bid, "pages": n})

    lock = {
        "locked_at": datetime.now(timezone.utc).isoformat(),
        "source_hashed": str(args.hashed),
        "input_rows": len(rows),
        "unique_sha256": len(by_sha),
        "canonical_pages": len(keep_rows),
        "sha_groups_with_multiple_paths": multi,
        "surplus_path_rows_same_sha": len(dup_group_rows),
        "missing_sha_rows": len(missing),
        "page_conflict_rows": len(conflict_rows),
        "page_conflict_pairs": len({(c["book_id"], c["page"]) for c in conflict_rows}),
        "quarantine_rows": len(quar_u),
        "books": len(books),
        "by_city": dict(cities),
        "outputs": {
            "inventory_canonical": str(inv_out),
            "sha_duplicate_groups": str(args.out_dir / "sha_duplicate_groups.csv"),
            "page_conflicts_sha": str(args.out_dir / "page_conflicts_sha.csv"),
            "quarantine_final": str(args.out_dir / "quarantine_final.csv"),
            "books_summary_canonical": str(args.out_dir / "books_summary_canonical.csv"),
        },
        "note": "Canonical = one path per SHA-256. Resolve page_conflicts_sha before gold freeze.",
    }
    lock_path = args.out_dir / "manifest_lock.json"
    lock_path.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(lock, indent=2))


if __name__ == "__main__":
    main()
