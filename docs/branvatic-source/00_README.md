# Branvatic Civil-Registry Extraction System

This documentation set defines an end-to-end system to transcribe scanned civil-registry pages, extract structured fields, build a searchable knowledge base, and train/tune local vision-language models.

## Corpus facts

- Source inventory: `manifest.csv`
- Readable JPG pages: **18,485**
- Cities: Nampula, Maputo, Beira
- Approximate page count by city: Nampula 7,084; Maputo 6,913; Beira 3,809
- Distinct city-year-book groups in manifest: 62
- Image DPI: 200
- Typical page dimensions: approximately 1,600 x 2,300 px
- High-resolution historical scans: approximately 2,100-2,350 px wide
- Exact duplicate SHA-256 groups: 175
- Surplus duplicate rows: 178
- Known corrupt page: Nampula 1998 L2C page 0069, 1.7 KB, 49 x 121 px

## Core principle

Cloud models create **draft extractions**.  
Humans create the **validated benchmark**.  
The benchmark governs every local-model, prompt, retrieval, and fine-tuning improvement.

## Hardware roles

| Machine | Role |
|---|---|
| M1 Max 32 GB | Development, local Ollama/llama.cpp inference, prompt iteration, review UI, retrieval prototype, small batches |
| DGX Spark 128 GB | LoRA/QLoRA training, benchmark evaluation, embeddings, full-corpus batch extraction, production inference |

## Implementation order

1. Build canonical manifest and quarantine duplicates.
2. Select and freeze a 100-page benchmark, `benchmark_v1`.
3. Run two cloud vision models on the same 100 pages.
4. Reconcile outputs and create a human-review queue.
5. Human-validate all 100 pages to at least 99% field accuracy.
6. Freeze `benchmark_v1`.
7. Build the SQLite knowledge base and retrieval prototype.
8. Establish the M1 Max local baseline.
9. Create a held-out book test set.
10. Annotate 300-500 additional non-benchmark pages.
11. Train LoRA/QLoRA on DGX only if needed.
12. Expand to `benchmark_v2` with 250-300 pages.
13. Batch-extract the canonical corpus with quality gates.
14. Expand to `benchmark_v3` with 500-750 pages before final acceptance.

## Documents

- `01_project_structure.md`
- `02_data_model.md`
- `03_canonical_manifest.md`
- `04_benchmark_design.md`
- `05_cloud_extraction.md`
- `06_human_review.md`
- `07_knowledge_base.md`
- `08_local_development_m1_max.md`
- `09_training_dgx_spark.md`
- `10_evaluation_metrics.md`
- `11_scripts_and_runbook.md`
- `12_risks_and_governance.md`
