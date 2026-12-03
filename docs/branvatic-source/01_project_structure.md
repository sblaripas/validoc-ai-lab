# Project Structure

Create this structure beside the existing `images/`, `images 2/`, and `Sample/` directories.

```text
Branvatic-Amostra/
├── manifest.csv
├── images/
├── images 2/
├── images 2.zip
├── Sample/
│
├── scripts/
│   ├── make_duplicate_review.py
│   ├── make_canonical_manifest.py
│   ├── select_benchmark.py
│   ├── export_benchmark.py
│   ├── run_cloud_extraction.py
│   ├── reconcile_cloud_outputs.py
│   ├── launch_review_queue.py
│   ├── import_gold_benchmark.py
│   ├── build_knowledge_base.py
│   ├── run_local_extraction.py
│   ├── evaluate_benchmark.py
│   ├── prepare_training_data.py
│   ├── train_lora.py
│   ├── batch_extract_corpus.py
│   └── create_error_review_queue.py
│
├── data/
│   ├── canonical/
│   │   ├── manifest_canonical.csv
│   │   ├── books.csv
│   │   ├── pages.csv
│   │   ├── duplicate_review.csv
│   │   └── quality_flags.csv
│   │
│   ├── benchmark/
│   │   └── v1/
│   │       ├── benchmark_selection.csv
│   │       ├── manifest.csv
│   │       ├── image_list.txt
│   │       ├── images/
│   │       ├── cloud_runs/
│   │       ├── gold/
│   │       ├── review_queue.csv
│   │       └── evaluation/
│   │
│   └── training/
│       ├── train_pages.jsonl
│       ├── validation_pages.jsonl
│       └── active_learning_queue.csv
│
├── knowledge_base/
│   ├── db/
│   │   └── registry.sqlite
│   ├── vectors/
│   │   ├── pages.faiss
│   │   └── records.faiss
│   └── exports/
│
├── models/
│   ├── base/
│   ├── lora/
│   └── registry.json
│
├── prompts/
│   ├── transcription_v1.txt
│   ├── extraction_v1.txt
│   ├── normalization_v1.txt
│   └── reconciliation_v1.txt
│
├── review/
│   ├── approved/
│   ├── disputed/
│   └── rejected/
│
└── reports/
    ├── benchmark_scorecard.csv
    ├── model_comparison.csv
    └── corpus_progress.csv
```

## Environment setup

```bash
cd ~/path/to/Branvatic-Amostra
python3 -m venv .venv
source .venv/bin/activate
pip install pillow pandas
```

Run Python scripts explicitly:

```bash
python3 scripts/make_duplicate_review.py
```

Do not run `.py` files directly unless they begin with:

```python
#!/usr/bin/env python3
```

Even then, `python3 script.py` is the safest command.
