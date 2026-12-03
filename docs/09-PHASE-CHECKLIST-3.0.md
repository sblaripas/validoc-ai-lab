# ValiDoc AI 3.1 — phase checklist

## Phase 0 — Corpus lock ✅ (done on your machine)

- [x] Tree inventory → 18,471 JPG  
- [x] Basename + folder identity → 64 books, 0 UNKNOWN  
- [x] SHA-256 hash of all paths  
- [x] `finalize_canonical_from_hashes` → **18,307** canonical  
- [ ] Resolve Beira L6 p.165 conflict (human)  
- [ ] `make_upload_manifest.py`  
- [ ] `export_gold_worklist.py`

## Phase 1 — Pilot + gold (this week)

- [ ] Upload pilot (~400) to ValidDoc on M1  
- [ ] Worker completes ≥95% without stall  
- [ ] Annotate gold 100 (`gold_worklist.csv`)  
- [ ] Freeze gold JSON under `data/gold/v1/`  
- [ ] Run eval harness vs gold (CER/WER/F1)

## Phase 2 — OCR/HTR accuracy push

- [ ] Layout-aware prompts per family (colonial / dotted / modern / left-column)  
- [ ] Dual-OCR fusion (VLM + docTR/Paddle) on pilot  
- [ ] Field-level fallback when confidence < 0.75  
- [ ] Target: critical-field F1 ≥ 0.90 on gold

## Phase 3 — Dictionary + MRKB

- [ ] Build gazetteer/lexicon snapshots from QC-approved pilot  
- [ ] `KB_LOOKUP_ENABLED` in `fuseAllFields`  
- [ ] Determinism gate (byte-identical rebuild)

## Phase 4 — Training / LoRA (DGX)

- [ ] Export ≥300–500 QC-approved examples (exclude gold)  
- [ ] Hold-out = frozen gold 100  
- [ ] LoRA on Qwen3-VL class model; evaluate vs baseline

## Phase 5 — Scale

- [ ] Full `upload_manifest_all.csv` (18,307)  
- [ ] Operator/QC staffing plan  
- [ ] Nightly metrics + SLA
