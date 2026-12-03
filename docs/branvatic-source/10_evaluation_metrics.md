# Evaluation Metrics

Evaluate every model and prompt version against the same frozen benchmark.

## Primary metrics

| Task | Primary metric | Secondary metric |
|---|---|---|
| Full-page transcription | Character error rate | Word error rate, edit distance |
| Record detection | Record-level F1 | Missed records, false records |
| Field extraction | Field-level F1 | Precision, recall |
| Field accuracy | Exact-match accuracy | Normalized-match accuracy |
| Dates | Normalized date accuracy | Invalid-date rate |
| Names | Normalized name accuracy | Hallucination rate |
| Confidence quality | Calibration error | Review escalation rate |
| Retrieval | Recall@K | Source-link accuracy |

## Formulas

\[
CER = edit\_distance / gold\_transcription\_length
\]

\[
WER = word\_edit\_distance / gold\_word\_count
\]

\[
Field\ Precision = correct\_fields / fields\_returned
\]

\[
Field\ Recall = correct\_fields / fields\_expected
\]

\[
Field\ F1 = 2 	imes precision 	imes recall / (precision + recall)
\]

\[
Record\ F1 = 2 	imes record\_precision 	imes record\_recall / (record\_precision + record\_recall)
\]

## Field correctness

A field is correct only when its normalized value matches the human-approved value.

A field is extracted when the model either returns a value or explicitly and correctly reports that it is absent or illegible.

## Segment reporting

Report results separately by:

- City: Nampula, Maputo, Beira
- Era: pre-1975, 1975-2000, post-2000
- Scan tier: high-resolution, standard, corrupt
- Page type: cover, index, entry page, damaged, blank
- Record type: birth, marriage, death, unknown
- Operator, where known
- Individual field name

## Quality gates

| Gate | Initial requirement | Production requirement |
|---|---:|---:|
| Overall validated field accuracy | 99% | 99% |
| Required-field recall | 95% | 98% |
| Date accuracy | 98% | 99% |
| Name accuracy | 97% | 99% |
| Record-boundary F1 | 95% | 98% |
| Hallucination rate | Below 1% | Below 0.5% |
| High-resolution historical accuracy | Tracked separately | No major gap versus modern pages |
| City-level accuracy | Tracked separately | No major gap between cities |

## Benchmark versions

| Benchmark | Pages | Purpose |
|---|---:|---|
| `benchmark_v1` | 100 | Initial development and baseline |
| `benchmark_v2` | 250-300 | Reliable model comparison |
| `benchmark_v3` | 500-750 | Production acceptance |
| Held-out books | 6-10 books | Generalization testing |

Never train on a benchmark. Create a new explicitly versioned benchmark only when a larger evaluation set is needed.
