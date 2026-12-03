# Data Model

Use SQLite during development. Move to PostgreSQL only when multi-user review, concurrent ingestion, or larger-scale production requires it.

## Core principle

- Original scans remain immutable.
- The canonical manifest identifies one authoritative copy per unique image.
- Every extracted field remains traceable to its source page.
- Model outputs are versioned; never overwrite previous extraction results.

## Tables

### books

```sql
CREATE TABLE books (
  book_id TEXT PRIMARY KEY,
  city TEXT NOT NULL,
  office TEXT,
  year INTEGER,
  book_label TEXT,
  register_type TEXT,
  page_count INTEGER,
  coverage_status TEXT,
  notes TEXT
);
```

### pages

```sql
CREATE TABLE pages (
  page_id TEXT PRIMARY KEY,
  book_id TEXT NOT NULL REFERENCES books(book_id),
  page_no INTEGER,
  canonical_path TEXT NOT NULL,
  original_path TEXT,
  sha256 TEXT UNIQUE NOT NULL,
  phash TEXT,
  width INTEGER,
  height INTEGER,
  dpi INTEGER,
  bytes INTEGER,
  scan_tier TEXT,
  quality_flags TEXT,
  benchmark_selected INTEGER DEFAULT 0,
  benchmark_version TEXT
);
```

### page_transcriptions

```sql
CREATE TABLE page_transcriptions (
  transcription_id TEXT PRIMARY KEY,
  page_id TEXT NOT NULL REFERENCES pages(page_id),
  model_id TEXT NOT NULL,
  prompt_version TEXT NOT NULL,
  raw_text TEXT,
  normalized_text TEXT,
  confidence REAL,
  status TEXT,
  created_at TEXT
);
```

### records

```sql
CREATE TABLE records (
  record_id TEXT PRIMARY KEY,
  page_id TEXT NOT NULL REFERENCES pages(page_id),
  book_id TEXT NOT NULL REFERENCES books(book_id),
  record_type TEXT,
  entry_no TEXT,
  confidence REAL,
  review_status TEXT,
  created_at TEXT
);
```

### record_fields

```sql
CREATE TABLE record_fields (
  field_id TEXT PRIMARY KEY,
  record_id TEXT NOT NULL REFERENCES records(record_id),
  field_name TEXT NOT NULL,
  raw_value TEXT,
  normalized_value TEXT,
  source_span TEXT,
  confidence REAL,
  source TEXT,
  validator TEXT,
  validation_status TEXT,
  notes TEXT
);
```

### benchmark_pages

```sql
CREATE TABLE benchmark_pages (
  page_id TEXT PRIMARY KEY REFERENCES pages(page_id),
  benchmark_version TEXT NOT NULL,
  selection_reason TEXT,
  cloud_model_a TEXT,
  cloud_model_b TEXT,
  cloud_run_id TEXT,
  validation_status TEXT
);
```

### benchmark_ground_truth

```sql
CREATE TABLE benchmark_ground_truth (
  page_id TEXT PRIMARY KEY REFERENCES pages(page_id),
  benchmark_version TEXT NOT NULL,
  gold_transcription TEXT,
  gold_fields_json TEXT,
  annotator TEXT,
  review_rounds INTEGER,
  approved_at TEXT
);
```

### evaluation_runs

```sql
CREATE TABLE evaluation_runs (
  run_id TEXT PRIMARY KEY,
  model_id TEXT NOT NULL,
  prompt_version TEXT NOT NULL,
  benchmark_version TEXT NOT NULL,
  cer REAL,
  wer REAL,
  field_f1 REAL,
  field_accuracy REAL,
  record_f1 REAL,
  notes TEXT,
  created_at TEXT
);
```

### knowledge_chunks

```sql
CREATE TABLE knowledge_chunks (
  chunk_id TEXT PRIMARY KEY,
  page_id TEXT NOT NULL REFERENCES pages(page_id),
  record_id TEXT REFERENCES records(record_id),
  chunk_type TEXT,
  text TEXT,
  embedding_model TEXT,
  embedding_version TEXT
);
```

### annotation_queue

```sql
CREATE TABLE annotation_queue (
  queue_id TEXT PRIMARY KEY,
  page_id TEXT REFERENCES pages(page_id),
  record_id TEXT REFERENCES records(record_id),
  reason TEXT,
  priority REAL,
  assigned_to TEXT,
  status TEXT,
  created_at TEXT
);
```

## Extraction field schema

```json
{
  "record_type": "birth | marriage | death | unknown",
  "entry_no": "",
  "event_date": "",
  "event_place": "",
  "person": {
    "full_name": "",
    "sex": "",
    "birth_date": "",
    "birth_place": "",
    "parents": []
  },
  "spouse": [],
  "witnesses": [],
  "officiant": "",
  "marginal_notes": [],
  "raw_text": "",
  "confidence": 0.0,
  "review_status": "auto | needs_review | approved"
}
```

## Required fields

```text
record_type
entry_no
event_date
event_place
person_full_name
person_sex
person_birth_date
person_birth_place
father_name
mother_name
spouse_name
spouse_birth_date
spouse_birth_place
officiant_name
witness_names
marginal_notes
```

## Field states

| Status | Meaning |
|---|---|
| `extracted` | Value was read from the image |
| `absent` | Field is not present on the page |
| `illegible` | Field exists but cannot be read |
| `uncertain` | Field is partially readable or ambiguous |
| `approved` | Human confirmed or corrected the value |
| `rejected` | Value was rejected or page was unusable |
