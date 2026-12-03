# After `hash_corpus.py` — next steps

You already have:

- `inventory_pages.csv` — 18,471 rows  
- `inventory_pages_hashed.csv` — SHA-256 per path  
- `benchmark_v1_selection.csv` / `reserve.csv`  

## 1. Finalize canonical lock (run now)

```bash
cd /Users/larslemos/Pictures/Branvatic-Amostra/bravantic_imagens_2

python3 validoc-ai-3.1/scripts/finalize_canonical_from_hashes.py \
  --hashed validoc-ai-3.1/data/canonical/inventory_pages_hashed.csv \
  --out-dir validoc-ai-3.1/data/canonical
```

Expect roughly:

- `canonical_pages` ≈ unique SHA count (likely ≤ 18,306; may drop if true byte-identical dups exceed basename groups)
- `sha_duplicate_groups.csv` — paths that share a hash  
- `page_conflicts_sha.csv` — same book+page, **different** bytes/hash (e.g. Beira 1970 L6 p.165)  
- `manifest_lock.json` — lock summary  

## 2. Human decisions (short)

| Item | Action |
|------|--------|
| Beira 1970 L6 p.165 | Keep **larger** file only in gold/train; mark other as non-canonical |
| `quarantine_final.csv` | Do not upload / do not train |
| SHA multi-path groups | Keep path chosen by script (or override in a small CSV) |

## 3. Re-select benchmark from **canonical** only (optional but recommended)

```bash
python3 validoc-ai-3.1/scripts/select_benchmark_v1.py \
  --inventory validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --core 100 --reserve 50 --seed 42
```

(If `select_benchmark_v1.py` requires `canonical_candidate=yes`, either add that column as `yes` for all rows in `inventory_canonical.csv`, or point it at hashed inventory filtered to keep paths.)

Quick filter without re-coding:

```bash
python3 - <<'PY'
import csv
from pathlib import Path
src = Path("validoc-ai-3.1/data/canonical/inventory_canonical.csv")
dst = Path("validoc-ai-3.1/data/canonical/inventory_canonical_for_bench.csv")
rows = list(csv.DictReader(src.open()))
for r in rows:
    r["canonical_candidate"] = "yes"
    r["quarantine"] = "no"
    r["unknown"] = "no"
fields = list(rows[0].keys())
with dst.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)
print("wrote", dst, "n=", len(rows))
PY

python3 validoc-ai-3.1/scripts/select_benchmark_v1.py \
  --inventory validoc-ai-3.1/data/canonical/inventory_canonical_for_bench.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --core 100 --reserve 50 --seed 42
```

## 4. ValidDoc bulk upload (M1)

- Upload only paths in `inventory_canonical.csv` (or a book subset).  
- Skip quarantine + non-kept conflict pages.  
- ValidDoc ≥ 0.10.4 for dedupe re-attach.  
- Profile = installed VL model (`qwen3-vl:8b` etc.).

## 5. Gold / training gate

- Human-validate `benchmark_v1_selection.csv` (100 pages) before freeze.  
- Do not train on benchmark pages.  
- Export QC-approved JSON only after form accuracy gates.
