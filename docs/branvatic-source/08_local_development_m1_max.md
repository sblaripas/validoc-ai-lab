# M1 Max 32 GB Development Environment

Use the M1 Max for local development, prompt iteration, review, retrieval testing, and small-scale inference. Do not use it for full LoRA training.

## Responsibilities

- Run Ollama or llama.cpp with a quantized vision-language model.
- Develop transcription and extraction prompts.
- Validate JSON schemas.
- Build the SQLite knowledge base.
- Build the review interface.
- Test retrieval.
- Review low-confidence outputs.
- Process small pilot batches.
- Establish the local baseline on `benchmark_v1`.

## Development loop

```text
Benchmark image
  -> local VLM transcription
  -> local VLM extraction
  -> schema validation
  -> normalization
  -> compare with benchmark_v1
  -> error report
  -> prompt or retrieval adjustment
  -> repeat
```

## Local model guidance

Start with a quantized Portuguese-capable vision-language model in the 7B-12B parameter range.

Evaluate candidates against `benchmark_v1` using:

- Field F1
- Field accuracy
- Record F1
- Hallucination rate
- Transcription CER and WER
- Performance on high-resolution historical pages
- Performance by city and era

Choose the production model only after benchmark testing.

## Local commands

```bash
source .venv/bin/activate

python3 scripts/run_local_extraction.py \
  --benchmark data/benchmark/v1 \
  --model local_vlm \
  --prompt prompts/extraction_v1.txt

python3 scripts/evaluate_benchmark.py \
  --benchmark data/benchmark/v1 \
  --run local_vlm_extraction_v1
```

## Review interface requirements

The review interface should allow a reviewer to:

- View the source image.
- View cloud and local transcriptions side by side.
- Edit extracted fields.
- Mark fields as absent, illegible, or uncertain.
- Assign confidence.
- Save reviewer ID and timestamp.
- Flag pages for second review.
- Export approved gold JSONL.

## What not to do on M1 Max

- Do not fine-tune large vision-language models.
- Do not use benchmark pages for training.
- Do not process the full 18,485-page corpus as the first test.
- Do not overwrite original images.
- Do not treat cloud output as validated truth.
