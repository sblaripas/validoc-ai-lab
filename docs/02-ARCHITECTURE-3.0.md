# ValiDoc AI 3.0 — Architecture sketch

```text
[Browser]
   │
   ├─ /cma          single image, file tasks, monitoring
   ├─ /upload|op|qc bulk ValidDoc pipeline
   ├─ /knowledgebase MRKB snapshots & lookup
   └─ /lab          benchmark, dict build, train export, eval

[Next.js :3000]
   ├─ API routes (documents, batches, jobs, kb, eval, operations)
   ├─ after() / worker client → extract
   └─ fuseAllFields(llm, doctr?, paddle?, kb?)

[Postgres 16]     documents, extractions, jobs, BenchmarkRun, …
[data/kb/]        deterministic JSON snapshots (checksummed)
[data/scans/]     immutable originals by SHA-256
[Ollama host]     VLM HTR
[docTR|Paddle]    optional OCR APIs (Docker)

[DGX]
   └─ LoRA train, embeddings, full-corpus jobs
```

**Extract path:** image → preprocess(v) → OCR providers → VLM JSON (schema) → post-process (dates, hallucination, hierarchy) → optional KB lookup → persist draft → human → gold → train export.

