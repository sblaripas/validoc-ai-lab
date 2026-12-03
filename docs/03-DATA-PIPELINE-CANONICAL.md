# Canonical corpus pipeline (from Branvatic + review)

1. **Inventory** folders under `Imagens 2/` (and any `Sample` rename).
2. **Parse metadata** from folder path first (`City / Year / Book`), filename second.
3. **Hash** every readable image; group by SHA-256.
4. **Dedupe:** one canonical row per SHA; prefer complete book copy.
5. **Conflicts:** same book+page_no, different SHA → `page_conflict` + human.
6. **Quarantine:** corrupt dimensions, truncated pairs, unreadable.
7. **Emit** `manifest_canonical.csv` + `quarantine.csv` + lock hash.
8. **Import** into ValiDoc documents or Lab `pages` table.
9. **Never** put quarantine or unresolved conflicts into benchmark or train.

Scripts in upstream Branvatic set: `make_canonical_manifest.py`, `make_duplicate_review.py`, `make_lock.py`, `select_benchmark.py` — port or wrap under `scripts/` in this monorepo.

