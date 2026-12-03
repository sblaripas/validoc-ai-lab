# Scripts and Runbook

## Daily development loop

```bash
cd ~/path/to/Branvatic-Amostra
source .venv/bin/activate

# 1. Refresh canonical data
python3 scripts/make_duplicate_review.py
python3 scripts/make_canonical_manifest.py

# 2. Select and export benchmark
python3 scripts/select_benchmark.py --size 100 --version v1
python3 scripts/export_benchmark.py

# 3. Run cloud extraction
python3 scripts/run_cloud_extraction.py \
  --benchmark data/benchmark/v1 \
  --model cloud_model_a

python3 scripts/run_cloud_extraction.py \
  --benchmark data/benchmark/v1 \
  --model cloud_model_b

# 4. Reconcile cloud outputs
python3 scripts/reconcile_cloud_outputs.py \
  --benchmark data/benchmark/v1

# 5. Launch human review
python3 scripts/launch_review_queue.py \
  --benchmark data/benchmark/v1

# 6. Import approved benchmark
python3 scripts/import_gold_benchmark.py \
  --benchmark data/benchmark/v1

# 7. Build knowledge base
python3 scripts/build_knowledge_base.py \
  --benchmark data/benchmark/v1

# 8. Run local extraction
python3 scripts/run_local_extraction.py \
  --benchmark data/benchmark/v1 \
  --model local_vlm \
  --prompt prompts/extraction_v1.txt

# 9. Evaluate
python3 scripts/evaluate_benchmark.py \
  --benchmark data/benchmark/v1 \
  --run local_vlm_extraction_v1

# 10. Review failures
python3 scripts/create_error_review_queue.py \
  --run local_vlm_extraction_v1
```

## DGX training loop

```bash
python3 scripts/prepare_training_data.py \
  --benchmark data/benchmark/v1 \
  --train data/training/train_pages.jsonl \
  --validation data/training/validation_pages.jsonl

python3 scripts/train_lora.py \
  --base-model models/base/<model> \
  --train data/training/train_pages.jsonl \
  --validation data/training/validation_pages.jsonl \
  --output models/lora/<run_id>

python3 scripts/evaluate_benchmark.py \
  --benchmark data/benchmark/v1 \
  --model models/lora/<run_id> \
  --run <run_id>
```

## Full-corpus extraction

```bash
python3 scripts/batch_extract_corpus.py \
  --manifest data/canonical/pages.csv \
  --model models/lora/<run_id> \
  --prompt prompts/extraction_v1.txt \
  --batch-size 100 \
  --output knowledge_base/exports
```

## Milestone definition

The project is ready for full-corpus extraction when:

1. `manifest_canonical.csv` is complete and deduplicated.
2. `benchmark_v1` contains 100 selected pages.
3. Two cloud models have processed all 100 pages.
4. All 100 pages have been human-validated.
5. At least 99% of expected fields are correctly extracted and validated.
6. Every approved field links to a source image and page.
7. The SQLite knowledge base contains canonical pages, books, records, fields, and embeddings.
8. The M1 Max can run the local extraction workflow end to end.
9. The DGX Spark can train, evaluate, and batch-extract.
10. The benchmark scorecard shows a stable, reproducible baseline.
