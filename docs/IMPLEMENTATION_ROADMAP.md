# ValiDoc AI — Implementation Roadmap (3.2 → 4.0)

Aligned with Master Implementation Prompt. Adjusted to **existing** validdoc **0.10.4** + validoc-ai-**3.1.2**.

| Version | Sprint | Objective | Primary repo | Depends on |
|---------|--------|-----------|--------------|------------|
| **3.2.0** | 1 | Corpus governance + gold factory | validoc-ai-3.x | — |
| **3.3.0** | 2 | Portuguese MRKB lifecycle + pilot build | validdoc + kb | Sprint 1 gold |
| **3.4.0** | 3 | Operator/QC UX + audit trail polish | validdoc | — |
| **3.5.0** | 4 | M1 OCR/HTR baseline vs frozen gold | both | Sprint 1 |
| **3.6.0** | 5 | Training data factory (book splits) | validdoc | Sprint 1–3 |
| **3.7.0** | 6 | DGX LoRA/QLoRA + promotion rules | scripts + registry | Sprint 5 |
| **3.8.0** | 7 | Historical search & entity explorer | validdoc | Sprint 2 |
| **4.0.0** | 8 | Controlled full-corpus processing | both | All gates |

## Sprint 1 acceptance (3.2.0)

- [ ] `validate_canonical_lock.py` passes on machine lock  
- [ ] Conflicts resolved (`inventory_canonical_clean.csv`)  
- [ ] Benchmark selection checksum recorded  
- [ ] Gold worklist supports dual review fields  
- [ ] `freeze_gold_v1.py` writes `GOLD_MANIFEST.json` + per-page JSON  
- [ ] `corpus_snapshot.json` ties lock + benchmark + gold versions  
- [ ] No source images modified  

## Sprint 2 acceptance (3.3.0)

- [ ] MRKB build from QC-approved pilot only  
- [ ] Entries carry DRAFT|UNDER_REVIEW|APPROVED|FROZEN  
- [ ] Lookup does not override verbatim transcription  

## Global gates before Sprint 8

Canonical verified · Gold frozen · M1 baseline · Pilot ≥95% transcribed · Operator/QC live · Critical-field quality OK · Hallucination rate OK · Storage OK · Retry tested.

## Principle

**Data Quality → Human Validation → Historical Knowledge → Reproducible Evaluation → Model Improvement → Controlled Scale.**

