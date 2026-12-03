# ValiDoc AI 3.1 — Step-by-step guide

**Audience:** junior developers and operators on the M1 Max corpus machine.  
**Goal:** from raw `images/` tree → canonical lock → pilot upload → gold freeze.

Assume:

```text
/Users/larslemos/Pictures/Branvatic-Amostra/bravantic_imagens_2/   # corpus root
  images/
  full_inventory.json          # tree export (or re-generate)
  scripts/                     # optional host 01_audit … 08_gold
  validoc-ai-3.1/              # this package
```

All commands below run from **corpus root**.

---

## Step 0 — Unpack

```bash
cd /Users/larslemos/Pictures/Branvatic-Amostra/bravantic_imagens_2
unzip -o ~/Downloads/validoc-ai-3.1.zip
# optional alias for older docs that say validoc-ai-3.0
ln -sfn validoc-ai-3.1 validoc-ai-3.0
python3 --version   # 3.10+
```

---

## Step 1 — Inventory from tree JSON

```bash
python3 validoc-ai-3.1/scripts/collect_inventory.py \
  --inventory full_inventory.json \
  --out-dir validoc-ai-3.1/data/canonical
```

**Expect:** ~18,471 rows · 18,306 basename-canonical · 64 books · 0 UNKNOWN.

Outputs: `inventory_pages.csv`, `duplicate_review.csv`, `books_summary.csv`, …

---

## Step 2 — Stratified benchmark draft

```bash
python3 validoc-ai-3.1/scripts/select_benchmark_v1.py \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --core 100 --reserve 50 --seed 42
```

**Expect:** `benchmark_v1_selection.csv` (100) + `benchmark_v1_reserve.csv` (50).

---

## Step 3 — SHA-256 hash (slow, one-time)

```bash
python3 validoc-ai-3.1/scripts/hash_corpus.py \
  --root . \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv
```

**Expect:** progress every 500 files → `inventory_pages_hashed.csv`.

---

## Step 4 — Canonical lock

```bash
python3 validoc-ai-3.1/scripts/finalize_canonical_from_hashes.py \
  --hashed validoc-ai-3.1/data/canonical/inventory_pages_hashed.csv \
  --out-dir validoc-ai-3.1/data/canonical
```

**Expect:**

| Field | Typical |
|-------|--------:|
| `unique_sha256` / `canonical_pages` | **18,307** |
| `sha_groups_with_multiple_paths` | ~164 |
| `page_conflict_pairs` | 1 |
| `quarantine_rows` | 1 |
| `books` | 64 |

Outputs: `inventory_canonical.csv`, `manifest_lock.json`, `sha_duplicate_groups.csv`, `page_conflicts_sha.csv`, `quarantine_final.csv`.

---

## Step 5 — Resolve the Beira conflict (human)

```bash
cat validoc-ai-3.1/data/canonical/page_conflicts_sha.csv
```

Same book+page, two different hashes. **Keep the larger `bytes` row** (`canonical_keep=yes`). Do not upload or gold the loser.

---

## Step 6 — Upload manifests

```bash
python3 validoc-ai-3.1/scripts/make_upload_manifest.py \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --pilot-size 400 --seed 42
```

| File | Use |
|------|-----|
| `upload_manifest_pilot.csv` | First ValidDoc batch |
| `upload_manifest_benchmark.csv` | Gold / eval |
| `upload_manifest_all.csv` | Full corpus later |
| `upload_paths_all.txt` | Path list |
| `upload_summary.json` | Counts |

---

## Step 7 — Gold worklist

```bash
python3 validoc-ai-3.1/scripts/export_gold_worklist.py \
  --benchmark validoc-ai-3.1/data/canonical/benchmark_v1_selection.csv \
  --out validoc-ai-3.1/data/canonical/gold_worklist.csv
```

Operators fill critical fields; blank/rasurado → `0`. Status: `todo` → `done`.

Freeze rule: ≥95% `done` + 20-page dual review agreement. Save approved JSON under `data/gold/v1/`.

---

## Step 8 — ValidDoc pilot on M1

1. Start stack: `docker compose -f docker-compose.m1.yml up -d` (in ValidDoc app repo).  
2. Ollama on host with a vision model (`qwen3-vl:8b` / `gemma4:12b`).  
3. Upload **only** pilot paths (see `docs/08-VALIDDOC-UPLOAD-RUNBOOK.md`).  
4. Worker: `MAX_CONCURRENT_INFERENCE=1`.  
5. Watch `/operations` funnel: queued → ocr → extracted → operator → qc.

**Gates before full 18k:** ≥95% pilot reach `transcribed`; critical field fill ≥70%; hallucination spot-check ≤5% on 40 pages; gold frozen.

---

## Step 9 — Knowledge base (after ≥300 QC-approved)

```text
KB_LOOKUP_ENABLED=true
# build snapshot from approved pilot JSON → data/kb/
```

See `docs/01-M1-BATCH-AND-KB-RUNBOOK.md` and ValidDoc `/knowledgebase`.

---

## Step 10 — Training export (DGX)

Only QC-approved forms with form accuracy ≥95% and all critical fields correct.  
**Exclude** frozen gold 100 from training. Hold-out = gold.

---

## Troubleshooting

| Symptom | Check |
|---------|--------|
| UNKNOWN books | Folder naming; `inventory_common.py` FOLDER_ID_RE |
| `missing_sha_rows` > 0 | Paths relative to `--root`; files moved |
| Enqueued 0 jobs | ValidDoc ≥ 0.10.4; finalize after register; worker up |
| Ollama timeout | `OLLAMA_TIMEOUT_MS=1800000`; single concurrency |
| Docker port 8080 busy | Stop other docTR / change compose ports |

---

## Checklist pointer

Track progress in [09-PHASE-CHECKLIST-3.0.md](09-PHASE-CHECKLIST-3.0.md).

---

## Automation (3.1.1)

### One-shot pipeline (from corpus root)

```bash
bash validoc-ai-3.1/scripts/run_pipeline.sh .
```

Runs collect → benchmark → hash → finalize → conflict resolve → upload manifests → gold worklist → path verify.

Skip hash if `inventory_pages_hashed.csv` already exists by running steps 5–7 manually (see below).

### After lock is already done

```bash
# Resolve Beira conflict (keep larger file)
python3 validoc-ai-3.1/scripts/resolve_page_conflicts.py \
  --conflicts validoc-ai-3.1/data/canonical/page_conflicts_sha.csv \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out-dir validoc-ai-3.1/data/canonical

# Manifests from cleaned canonical
python3 validoc-ai-3.1/scripts/make_upload_manifest.py \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical_clean.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --pilot-size 400 --seed 42

# Verify pilot files exist on disk
python3 validoc-ai-3.1/scripts/verify_paths.py \
  --root . \
  --manifest validoc-ai-3.1/data/canonical/upload_manifest_pilot.csv

# Gold worklist
python3 validoc-ai-3.1/scripts/export_gold_worklist.py \
  --benchmark validoc-ai-3.1/data/canonical/benchmark_v1_selection.csv \
  --out validoc-ai-3.1/data/canonical/gold_worklist.csv
```

### Freeze gold (after annotation ≥95% done)

```bash
python3 validoc-ai-3.1/scripts/freeze_gold_v1.py \
  --worklist validoc-ai-3.1/data/canonical/gold_worklist.csv \
  --out-dir validoc-ai-3.1/data/gold/v1
```

Schema: `schema/gold-record.schema.json`.

---

## Lab UI (3.1.2) — Upload / Batch / Monitor

```bash
cd validoc-ai-3.1/lab
pnpm install
pnpm dev
# open http://localhost:3010
```

1. **Monitor** — confirm lock + pilot artifacts are present.  
2. **Upload** — select `pilot`, copy paths or download CSV, open ValidDoc `/upload`.  
3. **Batch** — verify all pipeline stages show ready before full 18k enqueue.  
4. Keep ValidDoc worker + Postgres up; Lab only reads `data/canonical` files.

Env: `VALIDOC_BASE_URL=http://localhost:3000` (default).
