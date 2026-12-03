# Risks and Governance

## Key risks

| Risk | Control |
|---|---|
| Benchmark leakage | Keep `benchmark_v1` out of training, retrieval tuning, and prompt optimization |
| Cloud-model hallucination | Require human validation and source-image evidence |
| Duplicate pages | Deduplicate by SHA-256 before benchmarking or training |
| Corrupt scans | Quarantine and exclude from training; record reason |
| Partial books | Mark `coverage_status=partial`; do not assume missing pages are blank |
| City or era bias | Report metrics separately by city, year, and scan tier |
| Privacy exposure | Minimize personal data sent to cloud providers; control database access |
| Schema drift | Version every prompt, schema, model, and extraction run |
| Silent quality decline | Re-run benchmark after every model or prompt change |
| Irreproducible results | Store seed, image hash, model ID, prompt hash, and runtime configuration |

## Privacy controls

These appear to be civil-registry records containing personal data.

- Keep original scans local or in an access-controlled store.
- Minimize personally identifiable data sent to cloud models.
- Use cloud models only for the benchmark and approved development samples unless policy permits broader processing.
- Redact or mask names, identification numbers, and other direct identifiers when possible.
- Retain audit logs for every cloud call, model version, prompt version, and human correction.
- Restrict database access by role.
- Version every benchmark, prompt, model, and extraction run.

## Audit requirements

For every extraction run, retain:

```text
run_id
model_id
model_version
prompt_version
prompt_hash
benchmark_version
image_sha256
preprocessing_parameters
cloud_provider
cloud_request_id
raw_response
normalized_response
human corrections
reviewer_id
review_timestamp
```

## Final decision rule

Do not scale a model to the full corpus if it fails any production quality gate.

Return to:

- Prompt design
- Retrieval improvement
- Preprocessing
- Normalization
- Fine-tuning
- Additional human annotation
