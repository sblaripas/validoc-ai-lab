#!/usr/bin/env python3
"""
Compute SHA-256 for images under a corpus root and merge into inventory_pages.csv.
Run on the machine that holds the files (M1 / DGX NAS).

  python3 hash_corpus.py --root "/path/to/corpus" --inventory data/canonical/inventory_pages.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path


def sha256_file(path: Path, chunk=1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True, help="Corpus root containing images/, images 2/, …")
    ap.add_argument("--inventory", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    out = args.out or args.inventory.with_name("inventory_pages_hashed.csv")

    rows = list(csv.DictReader(args.inventory.open(encoding="utf-8")))
    fields = list(rows[0].keys())
    if "sha256" not in fields:
        fields.append("sha256")

    for i, r in enumerate(rows):
        rel = r["path"]
        if rel.startswith("./"):
            rel = rel[2:]
        fp = args.root / rel
        if not fp.is_file():
            # try without first component mismatch
            r["sha256"] = ""
            continue
        r["sha256"] = sha256_file(fp)
        if (i + 1) % 500 == 0:
            print(f"hashed {i+1}/{len(rows)}")

    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
