# DGX Spark 128 GB Training and Production

Use the DGX Spark for baseline evaluation, LoRA/QLoRA fine-tuning, embeddings, and full-corpus batch extraction.

## Responsibilities

- Run base-model benchmark evaluation.
- Train LoRA or QLoRA adapters.
- Generate embeddings for the knowledge base.
- Run batch extraction across the canonical corpus.
- Manage active-learning queues.
- Maintain model and evaluation registries.

## Training sequence

1. Run the base model on `benchmark_v1`.
2. Save results as `evaluation_runs/base_v1`.
3. Identify systematic failures by city, era, scan tier, and field.
4. Prepare training data from human-approved pages outside the benchmark.
5. Fine-tune with LoRA or QLoRA.
6. Re-run `benchmark_v1`.
7. Compare against the base model and cloud reconciliation.
8. Use active learning to prioritize difficult pages.
9. Repeat until benchmark and held-out-book metrics stabilize.

## Data splits

Split by `book_id`, never by page.

```text
Training: approximately 80% of books
Validation: approximately 10% of books
Final test: approximately 10% of books
Benchmark: 100 fixed pages, never used in training
```

## Training JSONL format

```json
{
  "page_id": "PG_000456",
  "book_id": "MAPUTO_1979_L20",
  "image_path": "images/...",
  "instruction": "Transcreva e extraia os campos estruturados desta página.",
  "gold_transcription": "...",
  "gold_fields": {},
  "page_type": "registry_entry",
  "city": "Maputo",
  "year": 1979,
  "scan_tier": "standard"
}
```

## Training command pattern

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

## When to train

Train only after:

1. `benchmark_v1` is frozen.
2. Local baseline is established.
3. Error analysis is complete.
4. At least 300-500 human-approved non-benchmark pages exist.
5. Retrieval baseline is established.
6. Prompt engineering and normalization have been tested.

## Active learning

Send pages or records to review when:

- Required-field confidence is below 0.85.
- Two models disagree on a critical field.
- A required field is missing or illegible.
- Record type is unknown.
- Date normalization fails.
- A person name contains unusual characters or conflicting spellings.
- Page has damage, stamps, or dense marginal notes.
- Retrieval returns conflicting records.

Priority formula:

\[
priority = 0.4(1 - confidence) + 0.3(disagreement) + 0.2(quality\_risk) + 0.1(historical\_rarity)
\]

## Full-corpus extraction

```text
Canonical pages
  -> preprocessing
  -> model inference
  -> schema validation
  -> confidence scoring
  -> knowledge-base insertion
  -> automatic quality checks
  -> review queue
  -> human approval
  -> final database update
```

Start with batches of 50-200 pages. Track pages processed, failures, missing fields, low-confidence fields, review requirements, processing time, model ID, and prompt version.
