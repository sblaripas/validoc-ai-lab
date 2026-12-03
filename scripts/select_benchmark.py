#!/usr/bin/env python3
"""Quota-based, capped, seeded selection. Writes <out>/benchmark_selection.csv (core) and reserve.csv."""
import argparse, csv, random
from collections import defaultdict
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--version", default="v1"); ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--core", type=int, default=90); ap.add_argument("--reserve", type=int, default=10)
ap.add_argument("--exclude", nargs="*", default=[], help="selection CSVs of earlier benchmarks to keep (v2 = superset of v1)")
a = ap.parse_args()
OUT = Path(f"data/benchmark/{a.version}"); OUT.mkdir(parents=True, exist_ok=True)

pages = list(csv.DictReader(Path("data/canonical/pages.csv").open(encoding="utf-8")))
books_meta = {b["book_id"]: b for b in csv.DictReader(Path("data/canonical/books.csv").open(encoding="utf-8"))}
pn = lambda r: int(float(r["page_no"] or 0))
by_book = defaultdict(list)
for p in pages:
    if p["scan_tier"] != "corrupt" and "page_conflict" not in p["quality_flags"] and "sample_folder_only" not in p["quality_flags"]:
        by_book[p["book_id"]].append(p)
for b in by_book: by_book[b].sort(key=pn)

def stratum(bid):
    ps = by_book[bid]; hr = sum(p["scan_tier"] == "high_res" for p in ps) / len(ps)
    if hr >= 0.5: return "high_res"
    if books_meta[bid]["coverage_status"] != "complete" or len(ps) < 150: return "partial"
    return "standard"
strata = defaultdict(list)
for b in sorted(by_book): strata[stratum(b)].append(b)

quota = {"high_res": 25, "standard": 45, "partial": 10}
quota["edge"] = a.core - sum(quota.values())          # remainder -> edge cases (covers, stamps, damage)
rng = random.Random(a.seed)
chosen, used = [], set(); reserve_pool = []

def positions(ps, k):                                  # k pages spread over the book (0,25,50,75,100%)
    idx = sorted({round(i * (len(ps) - 1) / max(k - 1, 1)) for i in range(k)})
    return [ps[i] for i in idx]

def fill(name, n, per_book):
    books = strata[name][:]; rng.shuffle(books); got = 0
    for b in books:
        if got >= n: break
        for p in positions(by_book[b], per_book):
            if got >= n: break
            if p["page_id"] in used: continue
            used.add(p["page_id"]); chosen.append({**p, "stratum": name, "selection_reason": f"{name}_positional"}); got += 1
    return got

# few books x several pages for scarce strata; many books x 1-2 pages for the dominant one
fill("high_res", quota["high_res"], 4)
fill("partial", quota["partial"], 3)
fill("standard", quota["standard"], 2)
# edge: pages near book boundaries (covers/indexes/stamps) and any human-flagged pages
edge_pool = [p for b, ps in by_book.items() for p in (ps[:2] + ps[-2:]) if p["page_id"] not in used]
flagged = [p for p in edge_pool if p["quality_flags"]]
rng.shuffle(edge_pool)
for p in (flagged + edge_pool)[:quota["edge"]]:
    used.add(p["page_id"]); chosen.append({**p, "stratum": "edge", "selection_reason": "edge_boundary_or_flagged"})

rest = [p for ps in by_book.values() for p in ps if p["page_id"] not in used]; rng.shuffle(rest)
reserve = [{**p, "stratum": "reserve", "selection_reason": "reserve"} for p in rest[:a.reserve]]

fields = list(pages[0]) + ["stratum", "selection_reason"]
for name, data in (("benchmark_selection.csv", chosen), ("reserve.csv", reserve)):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader()
        for r in data:
            r["benchmark_selected"] = True; r["benchmark_version"] = a.version; w.writerow(r)
print(f"core={len(chosen)} reserve={len(reserve)} books_covered={len({p['book_id'] for p in chosen})} -> {OUT}")
if len(chosen) != a.core: print("WARNING: core size differs from target; inspect strata")
