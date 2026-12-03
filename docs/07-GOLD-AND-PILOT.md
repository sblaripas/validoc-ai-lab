# Gold freeze + pilot extraction (ValiDoc AI 3.0)

**Prerequisite:** `manifest_lock.json` exists and `finalize_canonical_from_hashes.py` has been run.

## Status after lock (measured)

| Item | Value |
|------|------:|
| Canonical pages (unique SHA) | 18,307 |
| Multi-path SHA groups | 164 |
| Page conflict pairs | 1 (Beira 1970 L6 p.165) |
| Quarantine | 1 |
| Books | 64 |

## Step A — Resolve conflict (required before gold)

```bash
cat validoc-ai-3.1/data/canonical/page_conflicts_sha.csv
```

Keep the larger-bytes row. Ensure the loser has `canonical_keep=no` (script sets this). Do not include the loser in upload or gold.

## Step B — Upload manifests

```bash
cd /Users/larslemos/Pictures/Branvatic-Amostra/bravantic_imagens_2

python3 validoc-ai-3.1/scripts/make_upload_manifest.py \
  --canonical validoc-ai-3.1/data/canonical/inventory_canonical.csv \
  --out-dir validoc-ai-3.1/data/canonical \
  --pilot-size 400 --seed 42
```

Outputs:

| File | Use |
|------|-----|
| `upload_manifest_pilot.csv` | **First** M1 ValidDoc batch (~400, includes benchmark) |
| `upload_manifest_benchmark.csv` | Gold / eval only |
| `upload_manifest_all.csv` | Full corpus after pilot gates |
| `upload_paths_all.txt` | Path list for rsync/copy |

## Step C — Gold worklist (human)

```bash
python3 validoc-ai-3.1/scripts/export_gold_worklist.py \
  --benchmark validoc-ai-3.1/data/canonical/benchmark_v1_selection.csv \
  --out validoc-ai-3.1/data/canonical/gold_worklist.csv
```

Critical fields on the worklist:

- `numero_assento`, `nomes_registando`, `apelido_registando`, `sexo`
- `data_nascimento`, `local_nascimento`, `distrito`
- `nome_completo_pai`, `nome_completo_mae`
- `data_registo`, `conservador_notario`

Rules:

1. Transcribe **verbatim** from the scan (paleographic), not normalized.
2. Blank / rasurado → `0` (never invent).
3. Status: `todo` → `done` | `skip`.
4. Freeze only when **≥95%** of rows are `done` and two reviewers agree on a 20-page sample.

## Step D — M1 pilot extraction (ValidDoc ≥ 0.10.4)

1. `docker compose -f docker-compose.m1.yml up -d` (Postgres + worker).  
2. Ollama on host with a vision model (`qwen3-vl:8b` or `gemma4:12b`).  
3. Batch-upload **pilot** paths only (`upload_manifest_pilot.csv`).  
4. Worker: `MAX_CONCURRENT_INFERENCE=1`.  
5. Operator → QC on pilot; export CER/WER vs gold when gold is ready.

## Step E — Gates before full 18k upload

| Gate | Pass criteria |
|------|----------------|
| Conflict resolved | 0 unresolved `page_conflicts_sha` keep=no still queued |
| Pilot job success | ≥95% pilot pages reach `transcribed` without crash |
| Field fill rate | Critical fields non-empty ≥70% on pilot (LLM+OCR) |
| Hallucination spot-check | ≤5% invented names on 40-page sample |
| Gold freeze | 100-page benchmark annotated |

Only then enqueue `upload_manifest_all.csv`.

## Step F — Knowledge base Phase 1

After ≥300 QC-approved forms (≥95% form accuracy):

```text
KB_LOOKUP_ENABLED=true
pnpm → /knowledgebase build (fixtures first, then pilot approved JSON)
```

See existing `docs/01-M1-BATCH-AND-KB-RUNBOOK.md`.
