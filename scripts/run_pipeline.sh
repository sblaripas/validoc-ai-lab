#!/usr/bin/env bash
# ValiDoc AI 3.2 — pipeline through manifests + integrity snapshots
set -euo pipefail

ROOT_DIR="${1:-.}"
PKG="${ROOT_DIR}/validoc-ai-3.1"
# allow 3.2 folder name
if [[ ! -d "$PKG" && -d "${ROOT_DIR}/validoc-ai-3.2" ]]; then
  PKG="${ROOT_DIR}/validoc-ai-3.2"
fi
OUT="${PKG}/data/canonical"
INV_JSON="${ROOT_DIR}/full_inventory.json"
SCRIPTS="${PKG}/scripts"

if [[ ! -d "$PKG" ]]; then
  echo "Package not found: $PKG" >&2
  exit 1
fi

mkdir -p "$OUT" "${PKG}/data/gold/v1" "${PKG}/data/reports"

if [[ -f "$INV_JSON" ]]; then
  echo "== collect_inventory =="
  python3 "$SCRIPTS/collect_inventory.py" --inventory "$INV_JSON" --out-dir "$OUT"
  echo "== select_benchmark_v1 =="
  python3 "$SCRIPTS/select_benchmark_v1.py" --inventory "$OUT/inventory_pages.csv" --out-dir "$OUT" --core 100 --reserve 50 --seed 42
fi

if [[ -f "$OUT/inventory_pages.csv" && ! -f "$OUT/inventory_pages_hashed.csv" ]]; then
  echo "== hash_corpus =="
  python3 "$SCRIPTS/hash_corpus.py" --root "$ROOT_DIR" --inventory "$OUT/inventory_pages.csv"
fi

if [[ -f "$OUT/inventory_pages_hashed.csv" && ! -f "$OUT/manifest_lock.json" ]]; then
  echo "== finalize_canonical =="
  python3 "$SCRIPTS/finalize_canonical_from_hashes.py" \
    --hashed "$OUT/inventory_pages_hashed.csv" --out-dir "$OUT"
fi

if [[ -f "$OUT/page_conflicts_sha.csv" ]]; then
  echo "== resolve_page_conflicts =="
  python3 "$SCRIPTS/resolve_page_conflicts.py" \
    --conflicts "$OUT/page_conflicts_sha.csv" \
    --canonical "$OUT/inventory_canonical.csv" --out-dir "$OUT"
  CANON="$OUT/inventory_canonical_clean.csv"
else
  CANON="$OUT/inventory_canonical.csv"
fi

if [[ -f "$CANON" ]]; then
  echo "== make_upload_manifest =="
  python3 "$SCRIPTS/make_upload_manifest.py" --canonical "$CANON" --out-dir "$OUT" --pilot-size 400 --seed 42
fi

if [[ -f "$OUT/benchmark_v1_selection.csv" ]]; then
  echo "== export_gold_worklist =="
  python3 "$SCRIPTS/export_gold_worklist.py" \
    --benchmark "$OUT/benchmark_v1_selection.csv" --out "$OUT/gold_worklist.csv"
  echo "== verify_benchmark_integrity =="
  python3 "$SCRIPTS/verify_benchmark_integrity.py" \
    --selection "$OUT/benchmark_v1_selection.csv" \
    --reserve "$OUT/benchmark_v1_reserve.csv" \
    --canonical "${CANON:-$OUT/inventory_canonical.csv}" \
    --out "$OUT/benchmark_v1_integrity.json"
fi

if [[ -f "$OUT/manifest_lock.json" ]]; then
  echo "== validate_canonical_lock (sample 50) =="
  python3 "$SCRIPTS/validate_canonical_lock.py" \
    --root "$ROOT_DIR" --canonical-dir "$OUT" --sample 50 || true
  echo "== corpus_snapshot =="
  python3 "$SCRIPTS/corpus_snapshot.py" --canonical-dir "$OUT" --out "$OUT/corpus_snapshot.json"
fi

echo "DONE Sprint-1 pipeline helpers."
