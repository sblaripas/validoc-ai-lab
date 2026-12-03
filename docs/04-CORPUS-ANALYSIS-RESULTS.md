# Corpus analysis results (updated inventory)

**Generated:** 2026-11-24  
**Source:** `full_inventory.json` (unified tree under `./images/`)  
**Scripts:** `validoc-ai-3.1/scripts/collect_inventory.py`, `select_benchmark_v1.py`

## Headline numbers

| Metric | Value | vs prior tree inventory |
|--------|------:|-------------------------|
| Total JPG files | **18,471** | −14 (sample / `Imagens 2` loose files removed) |
| Canonical candidates | **18,306** | same |
| Surplus duplicate rows | **165** | −14 |
| Basename duplicate groups | **165** | |
| Unique `book_id`s | **64** | no UNKNOWN book |
| UNKNOWN identity rows | **0** | was 2 |
| Quarantine | **1** | corrupt page only |
| Page conflicts | **2 rows** | Beira 1970 L6 p.165 (1.835 vs 2.179 MB) |
| XML sidecars (same stem) | **18,470** | |
| Roots | **`images` only** | was `images` + `images 2` + `Imagens 2` |
| Total image bytes | **~13.55 GB** | |
| Canonical bytes | **~13.19 GB** | |

## Cities (canonical)

| City | Pages |
|------|------:|
| Nampula | 7,376 |
| Maputo | 7,286 |
| Beira | 3,644 |

## Layout on disk (updated)

```text
./images/<batch>_<office?><City><Year>L<Book>[_operator]/
    <files>.jpg + .xml
./scripts/          # 01_audit … 08_gold + common.py
./stats/            # exported tree JSONs
./validoc-ai-3.1/   # plan, canonical CSVs, collect scripts
```

Maputo 1972 L1 remains under nested `B41_*` folders; identity is still folder-first → `MAPUTO_1972_L1`.

## Benchmark_v1 draft

- 100 core + 50 reserve, seed 42  
- 64 books, Beira / Maputo / Nampula  
- Files: `data/canonical/benchmark_v1_selection.csv`, `benchmark_v1_reserve.csv`

## Outputs

```text
data/canonical/inventory_pages.csv
data/canonical/duplicate_review.csv
data/canonical/page_conflicts.csv
data/canonical/quarantine.csv
data/canonical/books_summary.csv
data/reports/inventory_summary.json
```

## Commands (from corpus root)

```bash
# Re-analyze tree JSON
python3 validoc-ai-3.1/scripts/collect_inventory.py \
  --inventory full_inventory.json \
  --out-dir validoc-ai-3.1/data/canonical

python3 validoc-ai-3.1/scripts/select_benchmark_v1.py \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv \
  --out-dir validoc-ai-3.1/data/canonical

# SHA-256 when files are local (root = directory that contains images/)
python3 validoc-ai-3.1/scripts/hash_corpus.py \
  --root . \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv
```
