# Benchmark Design

The 100-page benchmark is the initial fixed evaluation set. It must be human-validated and must never be used for training, retrieval tuning, or prompt optimization.

## Purpose

`benchmark_v1` establishes:

- Cloud-model draft quality.
- Human gold-standard fields.
- Local-model baseline.
- Prompt-version comparison.
- Early LoRA/QLoRA evaluation.
- Error analysis by city, era, and scan tier.

## Is 100 pages enough?

| Use | 100 pages sufficient? |
|---|---|
| Initial workflow validation | Yes |
| Cloud reconciliation | Yes |
| First local baseline | Yes |
| Final production acceptance | No |
| Measuring all book, city, era, and operator variation | No |

One hundred pages is approximately 0.54% of 18,485 readable pages. It is enough to establish the system, but not enough to certify production quality across the full corpus.

## Benchmark tiers

| Benchmark | Pages | Purpose | When |
|---|---:|---|---|
| `benchmark_v1` | 100 | Initial gold standard and local baseline | Immediately |
| `benchmark_v2` | 250-300 | More reliable model comparison | After first local baseline |
| `benchmark_v3` | 500-750 | Production acceptance | Before full rollout |
| Held-out books | 6-10 entire books | Generalization testing | Before training |
| Active-learning set | Growing | Real production performance | Continuous |

## Selection quotas

| Stratum | Pages | Purpose |
|---|---:|---|
| High-resolution historical | 25 | Older handwriting, larger scans, older layouts |
| Standard modern | 45 | Dominant corpus distribution |
| Partial or unusual books | 10 | Incomplete or irregular registers |
| Edge cases | 10 | Covers, indexes, stamps, damage, blanks, marginal notes |
| Reserve | 10 | Replacement pages if initial pages are unusable |
| **Total** | **100** |  |

## Page selection rules

For each selected book:

1. Include the first readable page.
2. Include the last readable page.
3. Include pages at approximately 25%, 50%, and 75% of the book.
4. Include one visually difficult page, if available.
5. Avoid selecting multiple pages from the same book unless it is high-resolution or structurally unusual.
6. Include operator variation where available.

## High-resolution priority books

Prioritize these scan families:

- Nampula 1935 L1
- Nampula 1947 L1
- Nampula 1965 L2
- Beira 1961 L2
- Beira 1963 L1
- Beira 1970 L6

## Partial and edge-case books

Include pages from:

- Nampula 1972 L2B
- Nampula 2007 L43B
- Maputo 2017 L1
- Beira 2009 L1
- Any book with unusual page count, damage, stamps, or marginal notes

## Selection script

Save as `scripts/select_benchmark.py`:

```python
#!/usr/bin/env python3
import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path

PAGES = Path("data/canonical/pages.csv")
OUT = Path("data/benchmark/v1/benchmark_selection.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

parser = argparse.ArgumentParser()
parser.add_argument("--size", type=int, default=100)
parser.add_argument("--version", default="v1")
parser.add_argument("--seed", type=int, default=42)
args = parser.parse_args()

rows = list(csv.DictReader(PAGES.open(encoding="utf-8")))

def page_number(row):
    try:
        return int(float(row["page_no"]))
    except (TypeError, ValueError):
        return 0

books = defaultdict(list)
for row in rows:
    if row["scan_tier"] != "corrupt":
        books[row["book_id"]].append(row)

for book_id in books:
    books[book_id].sort(key=page_number)

selected = []
selection_reasons = []

def add(page, reason):
    if page["page_id"] in {p["page_id"] for p in selected}:
        return
    selected.append(page)
    selection_reasons.append(reason)

high_res_books = [
    book_id for book_id, pages in books.items()
    if any(p["scan_tier"] == "high_res" for p in pages)
]

for book_id in sorted(high_res_books):
    pages = books[book_id]
    for page in [pages[0], pages[len(pages) // 2], pages[-1]]:
        add(page, "high_res_stratified")

standard_books = [
    book_id for book_id, pages in books.items()
    if all(p["scan_tier"] == "standard" for p in pages)
]

for book_id in sorted(standard_books):
    pages = books[book_id]
    for page in [pages[0], pages[len(pages) // 2], pages[-1]]:
        add(page, "standard_stratified")

random.seed(args.seed)
remaining = [
    row for row in rows
    if row["scan_tier"] != "corrupt"
    and row["page_id"] not in {p["page_id"] for p in selected}
]

random.shuffle(remaining)

for page in remaining:
    if len(selected) >= args.size - 10:
        break
    add(page, "random_diversity")

for page in remaining:
    if len(selected) >= args.size:
        break
    if page["page_id"] not in {p["page_id"] for p in selected}:
        add(page, "reserve")

with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(rows[0].keys()) + ["selection_reason"]
    )
    writer.writeheader()

    for page, reason in zip(selected, selection_reasons):
        page["benchmark_selected"] = True
        page["benchmark_version"] = args.version
        page["selection_reason"] = reason
        writer.writerow(page)

print(f"Selected {len(selected)} pages for benchmark {args.version}")
```

Run:

```bash
python3 scripts/select_benchmark.py --size 100 --version v1
```

## Export script

Save as `scripts/export_benchmark.py`:

```python
#!/usr/bin/env python3
import csv
import shutil
from pathlib import Path

SELECTION = Path("data/benchmark/v1/benchmark_selection.csv")
OUT = Path("data/benchmark/v1")
IMAGES = OUT / "images"
IMAGES.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(SELECTION.open(encoding="utf-8")))

with (OUT / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
    fields = list(rows[0].keys())
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

with (OUT / "image_list.txt").open("w", encoding="utf-8") as f:
    for row in rows:
        source = Path(row["canonical_path"])
        target = IMAGES / f"{row['page_id']}.jpg"
        shutil.copy2(source, target)
        f.write(f"{target}\n")

print(f"Exported {len(rows)} benchmark images to {IMAGES}")
```

Run:

```bash
python3 scripts/export_benchmark.py
```

## Acceptance criteria

| Metric | Target |
|---|---:|
| Pages processed | 100/100 |
| Required fields identified | At least 99% |
| Fields human-validated | 100% |
| Field-level accuracy after validation | At least 99% |
| Date normalization accuracy | At least 99% |
| Name normalization accuracy | At least 99% |
| Record-boundary accuracy | At least 99% |
| Source traceability | 100% |
