# Canonical Manifest

The canonical manifest is the controlled inventory used by all later processes. Build it from `manifest.csv`, remove exact duplicates by SHA-256, and preserve original files.

## Canonical selection rule

For each SHA-256 duplicate group:

1. Keep the path under `images/` before `images 2/`.
2. If both are in the same root, keep the shorter path.
3. If still tied, keep the path with the earliest page number.
4. Record every non-selected path in `duplicate_review.csv`.
5. Do not delete originals during this phase.

The `Sample/B41_0012.jpg` and `Sample/B41_0015.jpg` files are exact duplicates of Maputo 1972 L1 pages and must not be treated as unique samples.

## Canonical CSV columns

```csv
page_id,book_id,city,office,year,book_label,page_no,
original_path,canonical_path,sha256,phash,width,height,dpi,bytes,
scan_tier,is_duplicate,duplicate_of,quality_flags,benchmark_selected,benchmark_version
```

## ID conventions

```text
book_id = CITY_YEAR_LBOOK
example: NAMPULA_1935_L1

page_id = PG_ + first 16 characters of UUIDv5 derived from SHA-256
example: PG_1a2b3c4d5e6f7g8h
```

## Scan tiers

| Tier | Rule |
|---|---|
| `high_res` | Width at least 2,000 px |
| `standard` | Width below 2,000 px and readable |
| `corrupt` | Unreadable, extremely small, or failed validation |
| `review` | Unusual dimensions, damage, blank page, or uncertain quality |

## Duplicate review script

Save as `scripts/make_duplicate_review.py`:

```python
#!/usr/bin/env python3
import csv
from collections import defaultdict
from pathlib import Path

SRC = Path("manifest.csv")
OUT = Path("data/canonical/duplicate_review.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
groups = defaultdict(list)

for row in rows:
    groups[row["sha256"]].append(row)

def rank(path: str):
    path = path.replace("\\", "/")
    root_penalty = 0 if path.startswith("images/") else 1
    sample_penalty = 0 if not path.startswith("Sample/") else 10
    return (root_penalty, sample_penalty, len(path), path)

with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "sha256", "keep_path", "duplicate_path",
        "duplicate_bytes", "reason"
    ])

    for sha, members in groups.items():
        if len(members) < 2:
            continue

        members = sorted(members, key=lambda r: rank(r["path"]))
        keep = members[0]

        for duplicate in members[1:]:
            writer.writerow([
                sha,
                keep["path"],
                duplicate["path"],
                duplicate["bytes"],
                "exact_sha256_duplicate"
            ])

print(f"Wrote {OUT}")
```

Run:

```bash
python3 scripts/make_duplicate_review.py
```

## Canonical manifest script

Save as `scripts/make_canonical_manifest.py`:

```python
#!/usr/bin/env python3
import csv
import uuid
from collections import defaultdict
from pathlib import Path

SRC = Path("manifest.csv")
DUP = Path("data/canonical/duplicate_review.csv")
OUT_PAGES = Path("data/canonical/pages.csv")
OUT_BOOKS = Path("data/canonical/books.csv")

OUT_PAGES.parent.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(SRC.open(encoding="utf-8")))
duplicates = set()

if DUP.exists():
    with DUP.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            duplicates.add(row["duplicate_path"])

def clean_city(value):
    return {"CMaputo": "Maputo"}.get(value, value)

def make_book_id(row):
    city = clean_city(row["city"]) or "UNKNOWN"
    year = row["year"] or "UNKNOWN"
    book = row["book"] or "UNKNOWN"
    return f"{city.upper()}_{year}_L{book}"

def scan_tier(row):
    try:
        width = int(row["width"])
    except (TypeError, ValueError):
        return "corrupt"

    if width >= 2000:
        return "high_res"
    if width < 500:
        return "corrupt"
    return "standard"

pages = []
book_counts = defaultdict(int)

for row in rows:
    if row["path"] in duplicates:
        continue

    book_id = make_book_id(row)
    page_id = "PG_" + uuid.uuid5(
        uuid.NAMESPACE_URL,
        row["sha256"]
    ).hex[:16]

    page = {
        "page_id": page_id,
        "book_id": book_id,
        "city": clean_city(row["city"]),
        "office": row["office"],
        "year": row["year"],
        "book_label": row["book"],
        "page_no": row["page"],
        "original_path": row["path"],
        "canonical_path": row["path"],
        "sha256": row["sha256"],
        "phash": "",
        "width": row["width"],
        "height": row["height"],
        "dpi": row["dpi"],
        "bytes": row["bytes"],
        "scan_tier": scan_tier(row),
        "is_duplicate": False,
        "duplicate_of": "",
        "quality_flags": "",
        "benchmark_selected": False,
        "benchmark_version": ""
    }

    pages.append(page)
    book_counts[book_id] += 1

page_fields = list(pages[0].keys())

with OUT_PAGES.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=page_fields)
    writer.writeheader()
    writer.writerows(pages)

with OUT_BOOKS.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "book_id", "city", "office", "year", "book_label",
        "page_count", "coverage_status", "register_type", "notes"
    ])

    for book_id, count in sorted(book_counts.items()):
        sample = next(p for p in pages if p["book_id"] == book_id)
        writer.writerow([
            book_id,
            sample["city"],
            sample["office"],
            sample["year"],
            sample["book_label"],
            count,
            "complete",
            "unknown",
            ""
        ])

print(f"Canonical pages: {len(pages)}")
print(f"Canonical books: {len(book_counts)}")
```

Run:

```bash
python3 scripts/make_canonical_manifest.py
```

## Expected result

After removing 178 duplicate rows from 18,485 readable pages, expect approximately **18,307 canonical pages** and approximately **62 canonical books**.
