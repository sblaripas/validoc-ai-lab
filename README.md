# ValiDoc AI 3.1

Corpus tools, canonical lock pipeline, gold/pilot manifests, and step-by-step guides for the Branvatic civil-registry image set (Mozambique birth certificates).

**Version:** 3.2.0 · **Focus:** OCR / HTR / dictionary / knowledge base / training readiness  
**Hardware path:** M1 Max 32 GB (pilot) → DGX Spark (LoRA)

---

## Lab UI (Upload · Batch · Monitor)

```bash
cd validoc-ai-3.1/lab && pnpm install && pnpm dev
# → http://localhost:3010
```

| Route | UX |
|-------|-----|
| `/upload` | Manifest browser, copy paths, open ValidDoc bulk upload |
| `/batch` | Pipeline stage checklist |
| `/monitor` | Lock funnel, gold progress, ValidDoc ops links |

## What this package is

| Layer | Contents |
|-------|----------|
| `scripts/` | Inventory → hash → canonical lock → upload manifests → gold worklist |
| `docs/` | Product plan, runbooks, phase checklist, Branvatic source notes |
| `data/canonical/` | Reference CSVs from the measured tree (re-run scripts on live corpus) |
| `data/gold/` | Place frozen gold JSON after human annotation |
| `data/kb/` | Place MRKB snapshots after Phase 3 |

This is **not** the Next.js ValidDoc/CMA application. Point these manifests at ValidDoc ≥ **0.10.4** for bulk upload.

---

## Measured corpus (lock baseline)

| Metric | Value |
|--------|------:|
| JPG paths | 18,471 |
| Unique SHA-256 (canonical) | **18,307** |
| Books | **64** |
| UNKNOWN identity | **0** |
| Quarantine | 1 |
| Page conflict pairs | 1 (Beira 1970 L6 p.165) |
| Cities | Nampula 7,376 · Maputo 7,286 · Beira 3,645 |

Live lock files (`inventory_canonical.csv`, `manifest_lock.json`, `inventory_pages_hashed.csv`) are produced **on the corpus machine** and are not shipped in this zip (size).

---

## Quick start (corpus root)

Corpus root = directory that contains `images/`, `full_inventory.json`, and this folder as `validoc-ai-3.1/`.

```bash
cd /path/to/bravantic_imagens_2

# Optional: rename or symlink
# ln -sfn validoc-ai-3.1 validoc-ai-3.0   # if old paths expected

# Full pipeline — see docs/STEP-BY-STEP.md
python3 validoc-ai-3.1/scripts/collect_inventory.py \
  --inventory full_inventory.json \
  --out-dir validoc-ai-3.1/data/canonical

python3 validoc-ai-3.1/scripts/hash_corpus.py \
  --root . \
  --inventory validoc-ai-3.1/data/canonical/inventory_pages.csv

python3 validoc-ai-3.1/scripts/finalize_canonical_from_hashes.py \
  --hashed validoc-ai-3.1/data/canonical/inventory_pages_hashed.csv \
  --out-dir validoc-ai-3.1/data/canonical

python3 validoc-ai-3.1/scripts/make_upload_manifest.py \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --pilot-size 400 --seed 42

python3 validoc-ai-3.1/scripts/export_gold_worklist.py \
  --benchmark validoc-ai-3.1/data/canonical/benchmark_v1_selection.csv \
  --out validoc-ai-3.1/data/canonical/gold_worklist.csv
```

---

## Sprint 1 (3.2.0) — governance

```bash
python3 validoc-ai-3.1/scripts/validate_canonical_lock.py --root . --canonical-dir validoc-ai-3.1/data/canonical --sample 50
python3 validoc-ai-3.1/scripts/verify_benchmark_integrity.py \
  --selection validoc-ai-3.1/data/canonical/benchmark_v1_selection.csv \
  --reserve validoc-ai-3.1/data/canonical/benchmark_v1_reserve.csv \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out validoc-ai-3.1/data/canonical/benchmark_v1_integrity.json
python3 validoc-ai-3.1/scripts/corpus_snapshot.py \
  --canonical-dir validoc-ai-3.1/data/canonical \
  --out validoc-ai-3.1/data/canonical/corpus_snapshot.json
```

Docs: `docs/IMPLEMENTATION_GAP_ANALYSIS.md`, `docs/IMPLEMENTATION_ROADMAP.md`

## Documentation map

Start here: **[docs/STEP-BY-STEP.md](docs/STEP-BY-STEP.md)**

| Doc | Topic |
|-----|--------|
| [docs/INDEX.md](docs/INDEX.md) | Index of all guides |
| [docs/00-PRODUCT-PLAN.md](docs/00-PRODUCT-PLAN.md) | Product goals & surfaces |
| [docs/09-PHASE-CHECKLIST-3.0.md](docs/09-PHASE-CHECKLIST-3.0.md) | Phase 0–5 checklist |
| [docs/07-GOLD-AND-PILOT.md](docs/07-GOLD-AND-PILOT.md) | Gold freeze + pilot gates |
| [docs/08-VALIDDOC-UPLOAD-RUNBOOK.md](docs/08-VALIDDOC-UPLOAD-RUNBOOK.md) | Bulk upload on M1 |
| [docs/01-M1-BATCH-AND-KB-RUNBOOK.md](docs/01-M1-BATCH-AND-KB-RUNBOOK.md) | M1 + knowledge base |
| [docs/branvatic-source/](docs/branvatic-source/) | Original Branvatic design notes |

---

## Scripts

| Script | Role |
|--------|------|
| `collect_inventory.py` | Tree JSON → inventory_pages + dups + books |
| `select_benchmark_v1.py` | Stratified 100+50 benchmark |
| `hash_corpus.py` | SHA-256 every path |
| `finalize_canonical_from_hashes.py` | One path per SHA + lock JSON |
| `make_upload_manifest.py` | Pilot / benchmark / all upload CSVs |
| `export_gold_worklist.py` | Human annotation spreadsheet |
| `inventory_common.py` | Folder-first identity parser |
| resolve_page_conflicts.py | Keep larger bytes on page conflicts |
| `verify_paths.py` | Check manifest files exist on disk |
| `freeze_gold_v1.py` | Freeze gold_worklist → data/gold/v1/ |
| `run_pipeline.sh` | One-shot Steps 1–7 |
| Others | Legacy helpers |

---

## Version history

| Ver | Notes |
|-----|--------|
| 3.0 | Plan + corpus analysis scripts |
| 3.0 hash-finalize | SHA lock |
| 3.0 pilot-tools | Upload + gold worklist |
| **3.1** | Combined package, STEP-BY-STEP, VERSION file |
| **3.2.0** | Conflict resolve, path verify, gold freeze, run_pipeline.sh |
