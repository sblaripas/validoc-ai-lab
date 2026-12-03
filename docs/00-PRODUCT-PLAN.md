# ValiDoc AI 3.1 — Product & Technical Plan

**Version:** 3.0.0-plan  
**Date:** 2026-11-24  
**Sources:** Branvatic docs (`00–12`), folder inventory review (`00_REVIEW_FINDINGS`), ValidDoc 0.10.x (dual-OCR, MRKB JSON, batch reprocess, ops)

---

## 1. Problem & goal

Extract structured fields from **scanned Portuguese civil-registry pages** (birth, and later marriage/death) across Nampula, Maputo, Beira (1930s–2000s). Layouts range from colonial narrative to dotted-line 1970s to modern labeled forms.

**3.0 goal:** raise **field completion and accuracy toward ~90%+ on critical fields**, with **reproducible eval**, a **dictionary + gazetteer knowledge base**, and a **closed loop** from human correction → training data → LoRA → re-eval — without treating any model output as authoritative.

---

## 2. Corpus facts (**updated full_inventory.json** — 2026-11-24)

| Fact | Value | Note |
|------|--------|------|
| JPG pages | **18,471** | Single root `./images/` |
| Canonical | **18,306** | Basename dedupe |
| Books | **64** | **0** UNKNOWN |
| Quarantine | **1** | Corrupt tiny page |
| Cities | Nampula 7,376 · Maputo 7,286 · Beira 3,644 | |
| Volume | **~13.55 GB** | |
| Benchmark_v1 draft | 100 + 50 | `data/canonical/benchmark_v1_*.csv` |

See `docs/04-CORPUS-ANALYSIS-RESULTS.md` and `docs/05-CORPUS-SCRIPTS-RUNBOOK.md`.


## 3. Product surfaces (apps)

ValiDoc AI 3.1 is one monorepo with **three workflows** (extends ValidDoc’s two):

| Surface | Path | Purpose |
|---------|------|---------|
| **CMA** | `/cma` | Single-image OCR/HTR, model picker, left/middle/right validation, monitoring |
| **Bulk** | `/upload`, `/operator`, `/qc`, `/operations` | Batches, worker queue, Averbamentos, Auditoria, ops funnel |
| **Lab (3.0)** | `/lab` | Benchmark freeze, dictionary/KB build, eval scorecard, training export, LoRA job status |

Knowledge base UI stays at `/knowledgebase` (MRKB Phase 1+); Lab orchestrates build → eval → train gates.

---

## 4. Focus pillars

### 4.1 OCR & HTR

**Stack (pluggable, from ValidDoc 0.8.2+):**

- **VLM / HTR primary:** Ollama vision models on M1 (`qwen3-vl:8b`, `gemma4:12b`, later larger on DGX).
- **Classic OCR:** Tesseract, docTR, PaddleOCR (Docker APIs on M1).
- **Fusion:** token-level consensus (`OCR_FUSION=consensus`); field-level fallback when VLM confidence &lt; threshold.
- **Layout routing:** `config/ocr-routing.json` — e.g. Paddle-leaning for colonial narrative; Tesseract for modern labeled.

**3.0 improvements:**

| Item | Action |
|------|--------|
| Preprocess | Deskew, contrast, DPI normalize; log params on every run |
| Layout classifier | Heuristic (year/folder) → optional small classifier; selects prompt family |
| Dual-pass HTR | Pass 1 full page; Pass 2 low-confidence regions / lines only |
| Provenance | Every field: `{value, present, confidence, evidence, bbox?, sources[]}` — never bare `""` as success |
| Hallucination guards | Cross-field repeat detection, date plausibility, hierarchical place collision (from robust extraction prompt) |

### 4.2 Dictionary

Lexicons are **first-class artifacts**, not only prompt appendices:

| Lexicon | Content | Source |
|---------|---------|--------|
| `names_person` | Given names + surnames (Mozambique / Indo-Portuguese / Portuguese) | Approved extractions + curator seed |
| `names_place` | Locality, bairro, district, province | Gazetteer + corrections |
| `officers` | Conservadores / notários / ajudantes | Official list (existing `mozambique_knowledge`) |
| `professions` | Abbreviations expansion (sargento C.F.M., doméstica, …) | Curated |
| `form_labels` | Printed form labels by era | Template library |

**Build rules:**

- Normalized form (unaccent, lower) + **verbatim** form kept separate.
- Confidence from frequency × curator weight × multi-source agreement (KB confidence v1).
- Corrections from QC → `corrections.jsonl` → promoted into next snapshot (deterministic JSON under `data/kb/`).

### 4.3 Knowledge base (MRKB → SQLite/JSON hybrid)

**Phase alignment:**

| Phase | Scope | Storage |
|-------|--------|---------|
| P1 (shipped direction) | Fixtures + pilot | Deterministic JSON under `data/kb/<version>/` |
| P2 | Half-corpus approved pages | Same JSON shards + optional SQLite index for search |
| P3 | Full canonical corpus | SQLite (schema from Branvatic `02_data_model`) + embedding index on DGX |

**Lookup integration:** `fuseAllFields()` may apply KB override when `KB_LOOKUP_ENABLED=1` and gazetteer/lexicon confidence ≥ gate — **always logged**, never silent.

**Retrieval prototype (3.0 Lab):**

- Chunk types: full page text, record block, marginal notes.
- Embeddings on DGX (`nomic-embed` / project choice); M1 for query smoke tests only.
- Benchmark pages **excluded** from retrieval index used for prompt/RAG tuning (anti-leakage).

### 4.4 Model training & tuning

| Stage | Where | Gate |
|-------|--------|------|
| Prompt / routing / fusion tuning | M1 | `pnpm eval` vs frozen `benchmark_v1` |
| Annotate 300–500 non-benchmark pages | Humans | QC ≥95% form accuracy, critical fields correct |
| LoRA/QLoRA | **DGX only** | Only if local baseline fails production gates |
| Re-eval | DGX + M1 smoke | CER/WER/field F1; no train on benchmark |
| Deploy adapter | Registry + ValidDoc model_registry UI | Approval + date + metrics |

Training target = **final approved JSON**, never raw AI draft (ValidDoc training policy).

---

## 5. Benchmark program (non-negotiable)

From Branvatic `04_benchmark_design` + ValidDoc eval harness:

| Version | Size | Purpose |
|---------|------|---------|
| `benchmark_v1` | **100 pages** | Frozen gold; CI gate |
| Held-out book | 1+ full books | Generalization |
| `benchmark_v2` | 250–300 | After more annotation |
| `benchmark_v3` | 500–750 | Pre-production acceptance |

**Selection:** stratified by city, year decade, layout family, scan quality tier.  
**Process:** dual cloud (or dual local strong models) → reconcile → human review → freeze.  
**CI:** fail PR if overall F1 drops &gt;2% vs baseline on main (ValidDoc 0.8.1 pattern).

---

## 6. Implementation roadmap (3.0)

### Phase A — Data foundation (week 1–2)

1. Canonical manifest script (folder-first metadata, SHA dedupe, page_conflict, quarantine).
2. Lock file + duplicate review queue UI (or CSV export for humans).
3. Import canonical pages into ValidDoc `documents` **or** parallel SQLite `pages` (Lab).
4. Fix batch re-attach/finalize path (0.10.4) verified on M1 with 50–400 page books.

### Phase B — Eval & Lab UI (week 2–3)

1. Ground-truth fixtures per layout family (extend `data/templates/`).
2. `pnpm eval` → BenchmarkRun DB + `artifacts/eval/`.
3. `/lab/benchmark` scorecard + baseline badge.
4. Dictionary build job + `/knowledgebase` snapshot browser.

### Phase C — OCR/HTR accuracy push (week 3–5)

1. Preprocess pipeline versioned.
2. Layout-aware prompts + fusion defaults for M1 profiles.
3. Field-level fallback + hallucination post-processor mandatory before UI.
4. Measure vs `benchmark_v1`; document deltas per family.

### Phase D — Human gold & train loop (week 5–8)

1. Annotation queue for disagreements / low confidence.
2. Export JSONL vision-conversation format for LoRA.
3. DGX training runbook; register adapter; A/B on held-out book.
4. Only then full-corpus batch with quality gates.

### Phase E — Scale (after gates)

1. Batch-extract canonical corpus; quarantine failures.
2. Expand benchmark_v2/v3.
3. P2/P3 KB materialization; optional embeddings search.

---

## 7. M1 Max 32 GB — how to run (batch + KB)

### 7.1 Prerequisites

```bash
# Docker Desktop running
# Ollama installed; pull at least one vision model, e.g.:
ollama pull qwen3-vl:8b
# Optional smaller/faster for smoke: qwen3.5:4b (text) — vision needs VL model
```

### 7.2 App + Postgres + worker

```bash
cp .env.m1.example .env
# Ensure:
# DATABASE_URL=postgresql://...@localhost:5432/cma
# OLLAMA_HOST=http://localhost:11434
# OLLAMA_TIMEOUT_MS=1800000
# OLLAMA_NUM_CTX=8192
# OCR_PROVIDER=auto
# KB_LOOKUP_ENABLED=0   # enable after first KB build

docker compose -f docker-compose.m1.yml up -d postgres worker
# Optional OCR sidecars when needed:
# docker compose -f docker-compose.m1.yml up -d doctr-api paddleocr-api

pnpm install
npx prisma generate
npx prisma migrate deploy
pnpm db:seed   # if available
pnpm dev       # http://localhost:3000
```

### 7.3 Bulk batch (reprocess-safe)

1. Open `/upload/batch` → create batch + profile (e.g. `m1-qwen` / `qwen3-vl:8b`).
2. Select files (JPEG/PNG/TIFF/PDF). Client computes SHA-256.
3. **Register:** new pages accepted; existing SHA **re-attached** to this batch (`reprocess=true`).
4. **Finalize & enqueue** → documents `queued`, extract jobs created (dedupe key includes `batchRunId`).
5. Worker must be healthy: `docker compose -f docker-compose.m1.yml ps`
6. Monitor: `/operations` (live counts when DB has docs) and `/cma/monitoring` for model load.

If finalize returns `enqueued: 0` and `documents: 0`, registration did not link docs — upgrade to ≥0.10.4 re-attach behavior and re-register.

### 7.4 Knowledge base (Phase 1 on M1)

```bash
# UI
open http://localhost:3000/knowledgebase
# Build P1 from fixtures (or approved pilot pages when wired)
# Snapshots land under data/kb/<version>/ with checksum.sha256

# Optional API
curl -X POST http://localhost:3000/api/kb/build \
  -H 'Content-Type: application/json' \
  -d '{"phase":"P1","useFixtures":true}'
```

Enable fusion lookup only after checksum + hit-rate smoke tests:

```bash
# .env
KB_LOOKUP_ENABLED=1
```

### 7.5 Eval (accuracy scoreboard)

```bash
pnpm eval
# Writes BenchmarkRun + artifacts/eval/<timestamp>.json
# View history under /cma/benchmark or /lab/benchmark
```

### 7.6 Memory discipline on 32 GB

- `MAX_CONCURRENT_INFERENCE=1` (worker).
- Prefer `qwen3-vl:8b` or `gemma4:12b` — avoid loading 20B+ and OCR containers together.
- Stop unused models: `ollama stop <name>`.
- Large batch overnight; daytime use CMA single-image for prompt work.

---

## 8. DGX Spark — training & full batch

- Same Docker Compose profile `docker-compose.dgx.yml` (Ollama on host, more VRAM headroom).
- Training only on **QC-approved** examples; hold out benchmark + held-out book.
- Metrics: CER, WER, critical-field accuracy, hallucination rate, JSON validity, human burden.
- Publish adapter to model registry; production still requires human path for low confidence.

---

## 9. Metrics & quality gates

| Metric | Use |
|--------|-----|
| CER / WER | Free-text / transcription |
| Per-field P/R/F1 | Structured fields |
| Critical-field accuracy | Number, names, dates, parents, registry |
| Form accuracy (weighted) | ValidDoc scoring |
| Hallucination / collision rate | Post-processor flags |
| Human burden | Edits per page, review time |

**Do not** scale to full corpus if any production gate fails — return to prompt, retrieval, preprocess, or annotation (Branvatic decision rule).

---

## 10. Governance

- Version: prompt, model, preprocess, KB snapshot, benchmark, extraction run.
- Audit: image SHA, raw response, normalized fields, corrections, reviewer.
- Privacy: scans local; minimize PII to cloud; cloud mainly for dual-draft on benchmark if policy allows.
- No benchmark leakage into train or RAG used for tuning.

---

## 11. Relationship to ValidDoc 0.10.x

| Keep | Change in 3.0 |
|------|----------------|
| CMA + bulk dual workflow | Add **Lab** surface |
| Dual-OCR fusion + field provenance direction | Enforce post-processor contract everywhere |
| MRKB JSON snapshots | Scale to corpus-backed dictionary + optional SQLite |
| Batch re-attach / finalize (0.10.4) | Canonical manifest import path |
| Operations dashboard | Wire StageEvents for real dwell (replace remaining demo) |
| Eval harness | Official `benchmark_v1` freeze process |

---

## 12. Immediate next engineering tasks

1. ~~Inventory flatten + identity parse + dedupe reports~~ **Done** (`scripts/collect_inventory.py`).
2. ~~Stratified `benchmark_v1` CSV (100+50)~~ **Done** — human gold review still required.
3. **On corpus host:** `scripts/hash_corpus.py` for real SHA-256 → lock file.
4. **Import** hashed manifest → ValidDoc `documents` / Lab SQLite.
5. **Lab UI** stubs + M1 20-page batch drill + `pnpm eval` when gold exists.
