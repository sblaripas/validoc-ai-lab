# ValiDoc AI Lab (UI)

Next.js lab UI for **Upload · Batch · Monitor** against `validoc-ai-3.1/data/canonical`.

## Run

From the package (sibling of `data/`):

```bash
cd validoc-ai-3.1/lab
pnpm install   # or npm install
pnpm dev       # http://localhost:3010
```

Optional: point links to your ValidDoc app:

```bash
VALIDOC_BASE_URL=http://localhost:3000 pnpm dev
```

## Pages

| Route | Purpose |
|-------|---------|
| `/` | Corpus status overview |
| `/upload` | Pilot / benchmark / all manifests — filter, copy paths, download CSV, open ValidDoc upload |
| `/batch` | Pipeline stage checklist (inventory → hash → lock → manifests → gold) |
| `/monitor` | Lock metrics, funnel, gold progress, links to ValidDoc `/operations` and CMA monitoring |

## APIs

- `GET /api/status` — artifact presence + counts from `data/canonical`
- `GET /api/manifests/pilot|benchmark|all` — CSV rows JSON
- `GET /api/manifests/...?download=1` — raw CSV download

Lab does **not** replace ValidDoc extraction. It prepares and monitors corpus-side artifacts; enqueue still happens in ValidDoc ≥ 0.10.4.
