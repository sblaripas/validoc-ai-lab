#!/usr/bin/env python3
"""
Flatten Branvatic tree inventories (07_full_inventory.json) into a page-level table,
parse book identity (folder-first), flag duplicates/conflicts/quarantine, and write reports.

Usage:
  python3 collect_inventory.py \
    --inventory /path/to/07_full_inventory.json \
    --out-dir data/canonical
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

# allow running from scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventory_common import parse_identity, scan_tier, decade  # noqa: E402


def walk_files(node, acc=None):
    if acc is None:
        acc = []
    if isinstance(node, list):
        for n in node:
            walk_files(n, acc)
        return acc
    if not isinstance(node, dict):
        return acc
    if node.get("type") == "file":
        acc.append(node)
    for c in node.get("contents") or []:
        walk_files(c, acc)
    return acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=Path("data/canonical"))
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    reports = args.out_dir.parent / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    raw = json.loads(args.inventory.read_text(encoding="utf-8"))
    files = walk_files(raw)
    imgs = [
        f
        for f in files
        if str(f.get("name", "")).lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff"))
    ]

    rows = []
    for f in imgs:
        path = f.get("name", "")
        size = f.get("size")
        if not isinstance(size, (int, float)):
            size = None
        else:
            size = int(size)
        ident = parse_identity(path)
        tier = scan_tier(size)
        rows.append(
            {
                **ident,
                "bytes": size if size is not None else "",
                "scan_tier": tier,
                "mode": f.get("mode", ""),
                "mtime": f.get("time", ""),
                "decade": decade(ident["year"]),
                "has_xml_sidecar_guess": "",  # filled below if we index xml
            }
        )

    # XML sidecars by stem
    xml_stems = set()
    for f in files:
        n = str(f.get("name", ""))
        if n.lower().endswith(".xml"):
            xml_stems.add(Path(n).stem.lower())
    for r in rows:
        stem = Path(r["basename"]).stem.lower()
        r["has_xml_sidecar_guess"] = "yes" if stem in xml_stems else "no"

    # Basename groups → weak duplicate signal (SHA not in inventory)
    by_base = defaultdict(list)
    for i, r in enumerate(rows):
        by_base[r["basename"]].append(i)

    for r in rows:
        r["basename_dup_count"] = len(by_base[r["basename"]])
        r["flag_basename_dup"] = "yes" if r["basename_dup_count"] > 1 else "no"

    # Same book_id + page_no, different basename or size → page_conflict
    by_book_page = defaultdict(list)
    for i, r in enumerate(rows):
        if r["book_id"] != "UNKNOWN" and r["page_no"] is not None:
            by_book_page[(r["book_id"], r["page_no"])].append(i)

    conflict_ids = set()
    for key, idxs in by_book_page.items():
        if len(idxs) < 2:
            continue
        sizes = {rows[i]["bytes"] for i in idxs}
        bases = {rows[i]["basename"] for i in idxs}
        if len(bases) > 1 or len(sizes) > 1:
            for i in idxs:
                conflict_ids.add(i)
                rows[i]["flag_page_conflict"] = "yes"
        else:
            for i in idxs:
                rows[i]["flag_page_conflict"] = rows[i].get("flag_page_conflict") or "no"
    for i, r in enumerate(rows):
        if "flag_page_conflict" not in r:
            r["flag_page_conflict"] = "yes" if i in conflict_ids else "no"

    # Quarantine
    for r in rows:
        reasons = []
        if r["scan_tier"] == "corrupt":
            reasons.append("tiny_or_corrupt_bytes")
        if r["unknown"]:
            reasons.append("unknown_book_identity")
        if r["flag_page_conflict"] == "yes" and r["bytes"] and isinstance(r["bytes"], int):
            # mark smaller sibling in conflict as truncated candidate
            pass
        r["quarantine"] = "yes" if reasons else "no"
        r["quarantine_reason"] = "|".join(reasons)

    # Prefer complete copy within basename dups: larger bytes, has xml, preferred root
    ROOT_PREF = {"images": 0, "images 2": 1, "Imagens 2": 2}
    canonical_flags = {i: "no" for i in range(len(rows))}
    for base, idxs in by_base.items():
        if len(idxs) == 1:
            canonical_flags[idxs[0]] = "yes"
            continue
        def score(i):
            r = rows[i]
            b = r["bytes"] if isinstance(r["bytes"], int) else -1
            xml = 1 if r["has_xml_sidecar_guess"] == "yes" else 0
            root_p = ROOT_PREF.get(r["root"], 9)
            return (b, xml, -root_p)
        best = max(idxs, key=score)
        for i in idxs:
            canonical_flags[i] = "yes" if i == best else "no"
    for i, r in enumerate(rows):
        r["canonical_candidate"] = canonical_flags[i]

    # Write inventory CSV
    inv_path = args.out_dir / "inventory_pages.csv"
    fields = [
        "path", "basename", "root", "city", "year", "decade", "book", "office",
        "page", "page_no", "book_id", "operator", "bytes", "scan_tier",
        "has_xml_sidecar_guess", "basename_dup_count", "flag_basename_dup",
        "flag_page_conflict", "canonical_candidate", "quarantine", "quarantine_reason",
        "unknown", "mtime",
    ]
    with inv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            out = {k: r.get(k, "") for k in fields}
            out["unknown"] = "yes" if r.get("unknown") else "no"
            w.writerow(out)

    # Duplicate review
    dup_path = args.out_dir / "duplicate_review.csv"
    with dup_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "basename", "keep_path", "duplicate_path", "keep_bytes", "dup_bytes",
                "keep_root", "dup_root", "book_id", "page",
            ],
        )
        w.writeheader()
        for base, idxs in sorted(by_base.items()):
            if len(idxs) < 2:
                continue
            keep_i = max(idxs, key=lambda i: canonical_flags[i] == "yes")
            keep = rows[keep_i]
            for i in idxs:
                if i == keep_i:
                    continue
                d = rows[i]
                w.writerow(
                    {
                        "basename": base,
                        "keep_path": keep["path"],
                        "duplicate_path": d["path"],
                        "keep_bytes": keep["bytes"],
                        "dup_bytes": d["bytes"],
                        "keep_root": keep["root"],
                        "dup_root": d["root"],
                        "book_id": keep["book_id"],
                        "page": keep["page"],
                    }
                )

    # Page conflicts detail
    conf_path = args.out_dir / "page_conflicts.csv"
    with conf_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["book_id", "page_no", "path", "basename", "bytes", "root", "canonical_candidate"],
        )
        w.writeheader()
        for i in sorted(conflict_ids):
            r = rows[i]
            w.writerow(
                {
                    "book_id": r["book_id"],
                    "page_no": r["page_no"],
                    "path": r["path"],
                    "basename": r["basename"],
                    "bytes": r["bytes"],
                    "root": r["root"],
                    "canonical_candidate": r["canonical_candidate"],
                }
            )

    # Quarantine list
    quar_path = args.out_dir / "quarantine.csv"
    with quar_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "book_id", "page", "bytes", "quarantine_reason"])
        w.writeheader()
        for r in rows:
            if r["quarantine"] == "yes":
                w.writerow(
                    {
                        "path": r["path"],
                        "book_id": r["book_id"],
                        "page": r["page"],
                        "bytes": r["bytes"],
                        "quarantine_reason": r["quarantine_reason"],
                    }
                )

    # Book summary
    books = defaultdict(lambda: {
        "pages": 0, "canonical_pages": 0, "bytes": 0, "operators": set(),
        "roots": set(), "xml_yes": 0, "dups": 0, "conflicts": 0,
    })
    for r in rows:
        b = books[r["book_id"]]
        b["pages"] += 1
        if r["canonical_candidate"] == "yes":
            b["canonical_pages"] += 1
        if isinstance(r["bytes"], int):
            b["bytes"] += r["bytes"]
        if r["operator"]:
            b["operators"].add(r["operator"])
        b["roots"].add(r["root"])
        if r["has_xml_sidecar_guess"] == "yes":
            b["xml_yes"] += 1
        if r["flag_basename_dup"] == "yes":
            b["dups"] += 1
        if r["flag_page_conflict"] == "yes":
            b["conflicts"] += 1

    book_path = args.out_dir / "books_summary.csv"
    with book_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "book_id", "city", "year", "book", "pages", "canonical_pages",
                "approx_mb", "operators", "roots", "xml_pages", "dup_rows", "conflict_rows",
            ],
        )
        w.writeheader()
        for book_id, b in sorted(books.items(), key=lambda x: -x[1]["pages"]):
            city = year = book = ""
            if book_id != "UNKNOWN":
                # CITY_YEAR_Lbook
                try:
                    city, rest = book_id.split("_", 1)
                    year, book = rest.split("_L", 1)
                except ValueError:
                    pass
            w.writerow(
                {
                    "book_id": book_id,
                    "city": city,
                    "year": year,
                    "book": book,
                    "pages": b["pages"],
                    "canonical_pages": b["canonical_pages"],
                    "approx_mb": round(b["bytes"] / 1e6, 1),
                    "operators": "|".join(sorted(b["operators"])),
                    "roots": "|".join(sorted(b["roots"])),
                    "xml_pages": b["xml_yes"],
                    "dup_rows": b["dups"],
                    "conflict_rows": b["conflicts"],
                }
            )

    # Summary JSON
    canonical_rows = [r for r in rows if r["canonical_candidate"] == "yes"]
    summary = {
        "source_inventory": str(args.inventory),
        "total_image_files": len(rows),
        "canonical_candidate_pages": len(canonical_rows),
        "surplus_duplicate_rows": len(rows) - len(canonical_rows),
        "basename_duplicate_groups": sum(1 for idxs in by_base.values() if len(idxs) > 1),
        "page_conflict_rows": len(conflict_ids),
        "quarantine_rows": sum(1 for r in rows if r["quarantine"] == "yes"),
        "unknown_book_rows": sum(1 for r in rows if r["unknown"]),
        "unique_book_ids": len(books),
        "unknown_book_id_present": "UNKNOWN" in books,
        "by_root": dict(Counter(r["root"] for r in rows)),
        "by_city_canonical": dict(Counter(r["city"] for r in canonical_rows)),
        "by_decade_canonical": dict(Counter(r["decade"] for r in canonical_rows)),
        "by_scan_tier": dict(Counter(r["scan_tier"] for r in rows)),
        "xml_sidecar_yes": sum(1 for r in rows if r["has_xml_sidecar_guess"] == "yes"),
        "bytes_total": sum(r["bytes"] for r in rows if isinstance(r["bytes"], int)),
        "bytes_canonical": sum(r["bytes"] for r in canonical_rows if isinstance(r["bytes"], int)),
        "note": "SHA-256 not present in tree inventory; run hash_corpus.py on disk for true dedupe.",
        "outputs": {
            "inventory_pages": str(inv_path),
            "duplicate_review": str(dup_path),
            "page_conflicts": str(conf_path),
            "quarantine": str(quar_path),
            "books_summary": str(book_path),
        },
    }
    sum_path = reports / "inventory_summary.json"
    sum_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2))
    print(f"\nWrote {inv_path} ({len(rows)} rows)")
    print(f"Canonical candidates: {len(canonical_rows)}")
    print(f"Books: {len(books)} (UNKNOWN pages={books.get('UNKNOWN', {}).get('pages', 0)})")


if __name__ == "__main__":
    main()
