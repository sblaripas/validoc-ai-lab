# Human Review and Gold Data

Human validation converts cloud-model drafts into the benchmark gold standard.

## Review statuses

| Status | Meaning | Action |
|---|---|---|
| `auto` | Cloud models agree and confidence is high | Fast verification |
| `needs_review` | Models disagree, confidence is low, or fields are missing | Detailed review |
| `approved` | Human confirmed or corrected all fields | Freeze as gold |
| `rejected` | Image is unusable or belongs to the wrong book | Replace from reserve pool |

## Reviewer inputs

For every page, the reviewer must see:

- Original image
- Cloud A transcription
- Cloud B transcription
- Extracted JSON from both models
- Book metadata
- Previous and next page context, where useful

## Field-level review

For each field, record:

```text
raw_value
normalized_value
human_value
validation_status
annotator
review_timestamp
change_reason
```

A field becomes `approved` only when the reviewer confirms the cloud value or supplies a corrected value based on the image.

## Gold JSONL format

Save one JSON object per page in:

```text
data/benchmark/v1/gold/gold_pages.jsonl
```

```json
{
  "page_id": "PG_000123",
  "book_id": "NAMPULA_1935_L1",
  "benchmark_version": "v1",
  "page_type": "registry_entry",
  "image_path": "data/benchmark/v1/images/PG_000123.jpg",
  "gold_transcription": "...",
  "records": [
    {
      "record_id": "REC_000123_01",
      "record_type": "birth",
      "entry_no": "123",
      "event_date": "1935-04-18",
      "event_place": "Nampula",
      "fields": [
        {
          "field_name": "child_full_name",
          "raw_value": "João Manuel",
          "normalized_value": "João Manuel",
          "source_span": "line 4",
          "confidence": 1.0,
          "validation_status": "approved",
          "annotator": "reviewer_01",
          "notes": ""
        }
      ]
    }
  ],
  "page_quality": {
    "legibility": "good",
    "damage": "none",
    "handwriting": "mixed",
    "has_stamp": false,
    "has_marginal_notes": true
  },
  "validation": {
    "cloud_model_a": "approved_with_corrections",
    "cloud_model_b": "approved_with_corrections",
    "review_rounds": 2,
    "approved_at": "2026-11-30T10:00:00Z"
  }
}
```

## Review priorities

Send these to detailed review first:

- Cloud models disagree on a critical field.
- Required field is missing.
- Confidence is below threshold.
- Date normalization fails.
- Record type is unknown.
- Page has damage, stamps, or dense marginal notes.
- Page belongs to a high-resolution historical book.
- Page is from a partial book.

## Quality control

- Review every page against its source image.
- Correct transcription errors.
- Correct or confirm every structured field.
- Mark absent, illegible, damaged, or ambiguous fields explicitly.
- Record reviewer ID, timestamp, and change reason.
- Perform a second-pass review on disputed or low-confidence fields.
- Freeze the benchmark as `benchmark_v1` only after all pages are approved.
