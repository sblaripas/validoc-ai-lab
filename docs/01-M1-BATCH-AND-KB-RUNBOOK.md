# M1 Max 32 GB — Batch extraction & Knowledge base runbook

## A. One-time setup

1. Install Docker Desktop, Node 20+, pnpm, Ollama.
2. `ollama pull qwen3-vl:8b` (primary vision). Optional: `gemma4:12b`, `deepseek-ocr:3b`.
3. Clone/unzip ValiDoc / ValidDoc release ≥ **0.10.4**.
4. `cp .env.m1.example .env` and set `DATABASE_URL`, `OLLAMA_HOST=http://localhost:11434`, long `OLLAMA_TIMEOUT_MS`.
5. `docker compose -f docker-compose.m1.yml up -d postgres worker`
6. `pnpm install && npx prisma generate && npx prisma migrate deploy && pnpm db:seed`
7. `pnpm dev` → http://localhost:3000 — footer should show **v0.10.4+**.

## B. First bulk batch (smoke: 5–20 pages)

1. `/upload/batch` → template Assento → profile matching a **installed** VL model.
2. Select images → wait for hashing/register.
3. Pre-flight: **accepted** (new or reattached) should be &gt; 0 before finalize.
4. **Finalize & enqueue** → note `enqueued` in response / UI.
5. `docker compose -f docker-compose.m1.yml logs -f worker`
6. `/operations` — document counts should move from uploaded/queued toward transcribed.
7. `/operator` when status is transcribed/qa.

### Troubleshooting

| Symptom | Check |
|---------|--------|
| All **deduped**, 0 accepted | Need ≥0.10.4 re-attach; or new batch after code update and re-register |
| Enqueued 0, documents 0 | Docs not linked to batchId — re-register after upgrade |
| Enqueued &gt;0 but no progress | Worker down; Ollama down; wrong model name in profile |
| Ollama timeout | Raise `OLLAMA_TIMEOUT_MS`; reduce concurrent; unload other models |
| Port 8080 in use | Stop other docTR; change compose ports |
| Paddle `libGL.so.1` | Install headless OpenGL deps in Dockerfile or disable Paddle on M1 |

## C. Knowledge base Phase 1

1. `/knowledgebase` → Build with fixtures (or pilot approved set).
2. Confirm `data/kb/<ver>/checksum.sha256` and deterministic rebuild (second build identical checksum).
3. Lookup API smoke: `/api/kb/lookup/...` if enabled.
4. Set `KB_LOOKUP_ENABLED=1` only after checks; re-run one CMA extraction and inspect field `sources` / KB flags in logs.

## D. Eval baseline

```bash
pnpm eval
```

Compare F1/CER to last BenchmarkRun before changing prompts or fusion.

## E. Overnight larger batch

- Leave only one VL model loaded.
- `MAX_CONCURRENT_INFERENCE=1`.
- Prefer books already in canonical manifest (no quarantine flags).
- Next morning: operations funnel + sample QC on 10 random pages.

