#!/usr/bin/env python3
"""
Stratified benchmark_v1 selection from inventory_pages.csv (canonical candidates only).

Targets ~100 core pages + reserve, stratified by city, decade, book, scan tier.
Excludes quarantine and UNKNOWN.
"""
from __future__ import annotations

import argparse
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", type=Path, default=Path("data/canonical/inventory_pages.csv"))
    ap.add_argument("--out-dir", type=Path, default=Path("data/canonical"))
    ap.add_argument("--core", type=int, default=100)
    ap.add_argument("--reserve", type=int, default=50)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--version", default="benchmark_v1")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)

    pages = []
    with args.inventory.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("canonical_candidate") != "yes":
                continue
            if r.get("quarantine") == "yes":
                continue
            if r.get("unknown") == "yes" or r.get("book_id") == "UNKNOWN":
                continue
            pages.append(r)

    by_city = defaultdict(list)
    by_decade = defaultdict(list)
    by_book = defaultdict(list)
    for p in pages:
        by_city[p["city"]].append(p)
        by_decade[p["decade"]].append(p)
        by_book[p["book_id"]].append(p)

    # Aim: cover all cities, many decades, ≥1 page from as many books as possible
    chosen = []
    used = set()

    def take(pool, n, stratum, reason):
        pool = [p for p in pool if p["path"] not in used]
        rng.shuffle(pool)
        for p in pool[:n]:
            used.add(p["path"])
            chosen.append({**p, "stratum": stratum, "selection_reason": reason, "benchmark_version": args.version})

    # 1) one page per book until budget pressure (cap books)
    books = list(by_book.keys())
    rng.shuffle(books)
    per_book = max(1, args.core // max(1, min(len(books), 60)))
    for b in books:
        if len(chosen) >= args.core:
            break
        take(by_book[b], min(per_book, args.core - len(chosen)), "book_coverage", f"book:{b}")

    # 2) balance cities
    for city, pool in by_city.items():
        if len(chosen) >= args.core:
            break
        need = max(0, args.core // max(1, len(by_city)) - sum(1 for c in chosen if c["city"] == city))
        if need:
            take(pool, need, "city_balance", f"city:{city}")

    # 3) decades
    for dec, pool in by_decade.items():
        if len(chosen) >= args.core:
            break
        if not any(c["decade"] == dec for c in chosen):
            take(pool, min(3, args.core - len(chosen)), "decade_coverage", f"decade:{dec}")

    # 4) edge: corrupt excluded; take high_res + standard mix remaining
    rest = [p for p in pages if p["path"] not in used]
    high = [p for p in rest if p.get("scan_tier") == "high_res"]
    take(high, min(10, args.core - len(chosen)), "high_res", "scan_tier:high_res")
    rest = [p for p in pages if p["path"] not in used]
    take(rest, args.core - len(chosen), "fill", "fill_to_core")

    # reserve
    rest = [p for p in pages if p["path"] not in used]
    rng.shuffle(rest)
    reserve = [
        {**p, "stratum": "reserve", "selection_reason": "reserve", "benchmark_version": args.version}
        for p in rest[: args.reserve]
    ]

    fields = list(pages[0].keys()) + ["stratum", "selection_reason", "benchmark_version"]
    for name, data in (
        (f"{args.version}_selection.csv", chosen),
        (f"{args.version}_reserve.csv", reserve),
    ):
        out = args.out_dir / name
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for r in data:
                w.writerow(r)
        print(f"Wrote {out} n={len(data)}")

    print(
        f"core={len(chosen)} reserve={len(reserve)} "
        f"books={len({c['book_id'] for c in chosen})} "
        f"cities={sorted({c['city'] for c in chosen})}"
    )


if __name__ == "__main__":
    main()
