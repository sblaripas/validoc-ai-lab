# ValiDoc AI — Implementation Gap Analysis

**Audit date:** 2026-12-02  
**Corpus tools:** validoc-ai-3.1.2 (package)  
**Main application:** validdoc **0.10.4** (Next.js)  
**Directive:** Master Implementation Prompt (3.2 → 4.0)

## Scope of audit

| Component | Artifact inspected |
|-----------|-------------------|
| Corpus Lab | `validoc-ai-3.1/` scripts, data/canonical, lab UI, docs |
| Main app | `validdoc-0.10.4/` src/, prisma/, worker/, docker/, docs/ |
| OCR/HTR | `src/lib/ocr/*`, `src/lib/cma/ollama.ts`, doctr-api, paddleocr-api |
| KB | `src/lib/kb/*`, `/knowledgebase`, phases.config |
| Ops | `/operator`, `/qc`, `/operations`, `/upload`, `/cma` |

---

## Summary matrix

| Area | Current state | Gap | Proposed improvement | Priority |
|------|---------------|-----|----------------------|----------|
| **Corpus governance** | Strong offline pipeline: inventory, SHA-256, canonical lock, conflicts, quarantine, manifests, Lab UI | No automated lock re-verify; dual-review gold incomplete; no snapshot registry beyond JSON | `validate_canonical_lock.py`, dual-annotator gold, `benchmark_integrity.json` | **P0 Sprint 1** |
| **OCR/HTR** | Pluggable Tesseract/Paddle/docTR + Ollama VLM; layout routing; token fusion; CMA `fuseAllFields` | Bulk worker weaker on classical OCR fusion than CMA; robust evidence post-processor incomplete | Align worker with CMA fusion; field evidence objects; layout classifier hardening | **P0 Sprint 4** |
| **Extraction** | JSON schema fields, confidence, prompt versions, extractions table | Epistemic field objects (`present`/`evidence`) not fully enforced; hallucination guards partial | Mandatory post-processor; empty ≠ success | **P1 Sprint 4** |
| **Operator workflow** | `/operator` queue, claim-next, review UI (~458 lines), field edits | No MRKB-assisted suggestions in UI; bbox overlay limited; PT copy incomplete | Wire KB lookup in review; evidence panes; full PT labels | **P1 Sprint 3** |
| **QC workflow** | `/qc` queue, field verdicts, form accuracy, thresholds | Dual adjudication UI thin; no explicit hallucination checklist | QC checklist + disagreement workflow | **P1 Sprint 3** |
| **Knowledge Base** | JSON MRKB: build, serialize, lookup, fuse hook, fixtures, `/knowledgebase` | Lifecycle DRAFT→FROZEN partial; no relationship graph UI; semantic search limited | Promote lifecycle; entity explorer; embeddings on DGX | **P0 Sprint 2** |
| **Training datasets** | `TrainingExample`, export JSONL, ≥95% form accuracy gate | Book-level splits not enforced; multi-task formats (HTR/layout) missing | Training data factory; book hold-outs; format exporters | **P1 Sprint 5** |
| **Model evaluation** | `BenchmarkRun`, `eval-extraction.ts`, CMA benchmark UI | Gold not fully frozen/linked; multi-model matrix incomplete on M1 | Tie eval to frozen gold v1; CER/WER dashboard | **P0 Sprint 4** |
| **MLOps** | ModelRegistry, profiles m1/dgx, Docker compose, version bump script | No promotion workflow UI; LoRA training scripts not in-app | DGX train scripts + registry approval gates | **P2 Sprint 6** |
| **Portuguese UX** | Scattered `pt-PT` formatting; CMA labels mixed EN/PT | No i18n layer; nav/errors largely English | Default PT glossary + message catalog | **P1 continuous** |
| **Historical search** | Not a product surface | Entity explorer / timeline missing | Sprint 7 search + provenance | **P2 Sprint 7** |
| **Full corpus scale** | Pilot manifests (400); batch upload exists | Controlled book-level batching + reconciliation incomplete | Sprint 8 batch orchestration | **P2 Sprint 8** |

---

## Detailed findings

### A. Corpus governance (validoc-ai-3.1)

**Implemented**

- `collect_inventory.py` → 18,471 paths, folder-first book identity, 64 books, 0 UNKNOWN  
- `hash_corpus.py` → SHA-256  
- `finalize_canonical_from_hashes.py` → ~18,307 unique content hashes, `manifest_lock.json`  
- `resolve_page_conflicts.py`, quarantine CSVs  
- `make_upload_manifest.py` (pilot / benchmark / all)  
- `export_gold_worklist.py`, `freeze_gold_v1.py` (95% done gate)  
- `verify_paths.py`, `run_pipeline.sh`  
- Lab UI `:3010` — Upload / Batch / Monitor  

**Gaps**

1. Lock integrity not re-checked after file moves (missing SHA re-verify).  
2. Gold worklist lacks dual-reviewer / adjudication columns.  
3. Benchmark freeze metadata (checksum of selection + annotations) not standardized.  
4. No `corpus_snapshot.json` linking lock + benchmark + gold versions.  
5. Live lock files are machine-local (correct); package ships reference CSVs only.

**Do not replace:** inventory identity parser, SHA lock, upload manifests.

### B. Main application (validdoc 0.10.4)

**Implemented**

- Dual workflow: CMA (file-store single image) + ValidDoc bulk (Postgres + worker)  
- Prisma: Document, Extraction, QaReview, FieldValidation, FormValidation, TrainingExample, BenchmarkRun, StageEvent, Job, ModelRegistry, …  
- Upload batches, operator claim, QC scoring thresholds  
- Operations dashboard APIs  
- OCR registry + fusion + layout prompts  
- KB JSON snapshots + lookup APIs  
- Training export with min form accuracy  

**Gaps**

1. Worker OCR path not parity with CMA dual fusion.  
2. Portuguese-first nav/copy incomplete.  
3. Historical entity search not built.  
4. Gold benchmark not wired as eval baseline in CI from corpus package.  
5. Some ops metrics historically fell back to demo data when DB empty (fixed path in later patches — verify on deploy).

**Do not replace:** Prisma schema core, CMA extraction, fuseAllFields contract, KB deterministic serialize.

### C. OCR/HTR engine

See prior investigation. Strength: pluggable providers + VLM. Weakness: bulk fusion parity, evidence-required fields, layout detection quality.

### D. What is *not* missing (avoid rewrite)

| Keep | Reason |
|------|--------|
| Canonical SHA lock | Proven on 18k corpus |
| CMA left/middle/right validation | Production-tested path |
| `fuseAllFields` source split | Operator-visible provenance |
| KB JSON snapshots + checksum | Deterministic, git-friendly |
| Training ≥95% eligibility | Matches policy |

---

## Risks if Sprint order is ignored

- Training before frozen gold → leakage and false metrics.  
- Full 18k enqueue before pilot gates → queue collapse / cost.  
- KB from AI drafts without QC → contaminated gazetteer.  
- LoRA without held-out books → overfit to templates.

---

## Recommended first code changes (Sprint 1 only)

1. `validate_canonical_lock.py` — re-hash sample or full, report drift.  
2. Extend gold worklist schema (reviewer_a, reviewer_b, adjudicator, agreement).  
3. `verify_benchmark_integrity.py` + `corpus_snapshot.py`.  
4. Docs: this file + `IMPLEMENTATION_ROADMAP.md`.  
5. Lab Monitor: surface validation status JSON.

