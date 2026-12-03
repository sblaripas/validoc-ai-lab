# Corpus scripts runbook (updated layout)

Assume working directory is the **corpus root** (parent of `images/`, `scripts/`, `validoc-ai-3.1/`).

## A. Inventory → canonical tables (no GPU)

```bash
python3 validoc-ai-3.1/scripts/collect_inventory.py \
  --inventory full_inventory.json \
  --out-dir validoc-ai-3.1/data/canonical

python3 validoc-ai-3.1/scripts/select_benchmark_v1.py \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --core 100 --reserve 50 --seed 42
```

## B. On-disk SHA-256 lock

```bash
python3 validoc-ai-3.1/scripts/hash_corpus.py \
  --root . \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv \
  --out validoc-ai-3.1/data/canonical/inventory_pages_hashed.csv
```

Paths in CSV are `./images/...` relative to this root.

## C. Host pipeline scripts (under `./scripts/`)

These live beside the images on the corpus machine:

| Script | Intended role |
|--------|----------------|
| `01_audit.py` | Structure / count audit |
| `02_quality.py` | Scan quality signals |
| `03_embed.py` | Embeddings (DGX preferred) |
| `04_sample.py` | Sampling helpers |
| `05_make_pack.py` | Pack export |
| `06_db.py` | DB load |
| `07_infer.py` | Local inference batch |
| `08_gold.py` | Gold / review helpers |
| `common.py` | Shared paths/config |

Wire them to read `validoc-ai-3.1/data/canonical/inventory_pages.csv` (or hashed) as the page list so audit and infer stay aligned with ValiDoc book_ids.

## D. ValidDoc bulk (M1)

1. Prefer uploading **canonical** paths only (`canonical_candidate=yes`, not quarantine).  
2. Use batch profile with installed VL model.  
3. Worker + Postgres via `docker-compose.m1.yml`.  
4. Re-attach/finalize behavior requires ValidDoc ≥ **0.10.4**.

## E. Expected checks after collect

- `unknown_book_rows == 0`  
- `unique_book_ids == 64`  
- `quarantine_rows == 1` (Nampula 1998 L2C tiny page)  
- Beira 1970 L6 p.165 still in `page_conflicts.csv` until human keeps larger file only  
