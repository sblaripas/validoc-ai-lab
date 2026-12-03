# ValidDoc bulk upload from canonical lock

## Files

- Source images: `./images/...`
- Manifest: `validoc-ai-3.1/data/canonical/upload_manifest_pilot.csv` (start here)

## Copy pilot images to a staging folder (optional)

```bash
mkdir -p staging/pilot
python3 - <<'PY'
import csv, shutil
from pathlib import Path
root = Path(".")
manifest = root / "validoc-ai-3.1/data/canonical/upload_manifest_pilot.csv"
dest = root / "staging/pilot"
dest.mkdir(parents=True, exist_ok=True)
n = 0
for r in csv.DictReader(manifest.open()):
    src = root / r["path"].lstrip("./")
    if not src.exists():
        print("MISSING", src)
        continue
    # flatten with book_page name to keep identity visible
    book = r.get("book_id") or "BOOK"
    page = r.get("page") or "0000"
    out = dest / f"{book}_{page}_{src.name}"
    shutil.copy2(src, out)
    n += 1
print("copied", n, "->", dest)
PY
```

## App upload

1. Open ValidDoc `/upload` (bulk workflow).  
2. Template: Assento de nascimento.  
3. Profile: installed VL model on this Mac.  
4. Select files from `staging/pilot` **or** multi-select from original tree using the manifest path list.  
5. Finalize & enqueue.  
6. Confirm worker health and `/operations` funnel moves `queued → ocr → extracted`.

## Dedupe note

SHA-256 in `inventory_canonical.csv` matches ValidDoc immutable scan policy. Re-upload of the same bytes should re-attach, not create duplicate documents (ValidDoc ≥ 0.10.4).

## Monitoring

- CMA `/cma/monitoring` for single-file debugging.  
- ValidDoc `/operations` for batch throughput.  
- Logs: Ollama model load, pass duration, empty-field rate.
