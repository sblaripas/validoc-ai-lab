#!/usr/bin/env python3
import csv, uuid
from collections import defaultdict
from pathlib import Path
from _common import parse_identity, book_id, to_int, root_of

SRC = Path("manifest.csv"); DUP = Path("data/canonical/duplicate_review.csv")
OUT_DIR = Path("data/canonical"); OUT_DIR.mkdir(parents=True, exist_ok=True)

rows = [r for r in csv.DictReader(SRC.open(encoding="utf-8")) if r["path"].lower().endswith(".jpg")]
dups = {}
if DUP.exists():
    for r in csv.DictReader(DUP.open(encoding="utf-8")):
        dups[r["duplicate_path"]] = r["keep_path"]

def scan_tier(row):
    w, b = to_int(row.get("width")), to_int(row.get("bytes"))
    if w < 500 or b < 20_000: return "corrupt"
    return "high_res" if w >= 2000 else "standard"

pages = []
for r in rows:
    if r["path"] in dups:
        continue
    city, year, book, office, page = parse_identity(r)
    bid = book_id(city, year, book)                # raises on UNKNOWN: fix input, never bucket silently
    flags = []
    if root_of(r["path"]) == "Imagens 2": flags.append("sample_folder_only")
    if not Path(r["path"]).with_suffix(".xml").exists(): flags.append("no_sidecar_xml")
    t = scan_tier(r)
    if t == "corrupt": flags.append("corrupt")
    pages.append({
        "page_id": "PG_" + uuid.uuid5(uuid.NAMESPACE_URL, r["sha256"]).hex[:16],
        "book_id": bid, "city": city, "office": office, "year": year, "book_label": book,
        "page_no": page, "original_path": r["path"], "canonical_path": r["path"],
        "sha256": r["sha256"], "phash": "", "width": r["width"], "height": r["height"],
        "dpi": r["dpi"], "bytes": r["bytes"], "scan_tier": t, "is_duplicate": False,
        "duplicate_of": "", "quality_flags": ";".join(flags),
        "benchmark_selected": False, "benchmark_version": "",
    })

# Same book + page_no but different SHA (e.g. Beira 1970 L6 p.0165): keep larger file, flag for review.
by_key = defaultdict(list)
for p in pages: by_key[(p["book_id"], p["page_no"])].append(p)
conflicts, drop = [], set()
for k, ps in by_key.items():
    if len(ps) > 1:
        ps.sort(key=lambda p: -to_int(p["bytes"]))
        for p in ps: p["quality_flags"] = (p["quality_flags"] + ";page_conflict").strip(";")
        for loser in ps[1:]:
            drop.add(loser["page_id"])
            conflicts.append([k[0], k[1], ps[0]["original_path"], loser["original_path"],
                              ps[0]["bytes"], loser["bytes"]])
pages = [p for p in pages if p["page_id"] not in drop]

with (OUT_DIR / "page_conflicts.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["book_id", "page_no", "kept_path", "dropped_path", "kept_bytes", "dropped_bytes"])
    w.writerows(conflicts)

for name in ("pages.csv", "manifest_canonical.csv"):
    with (OUT_DIR / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pages[0])); w.writeheader(); w.writerows(pages)

books = defaultdict(list)
for p in pages: books[p["book_id"]].append(p)
with (OUT_DIR / "books.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["book_id","city","office","year","book_label","page_count","first_page","last_page","coverage_status","register_type","notes"])
    for bid, ps in sorted(books.items()):
        nums = sorted(to_int(p["page_no"]) for p in ps)
        if nums[0] > 1: cov = "partial_start"
        elif nums[-1] - nums[0] + 1 != len(set(nums)): cov = "partial_gaps"
        else: cov = "complete"
        s = ps[0]
        w.writerow([bid, s["city"], s["office"], s["year"], s["book_label"], len(ps), nums[0], nums[-1], cov, "unknown", ""])
print(f"pages={len(pages)} books={len(books)} conflicts={len(conflicts)}")
