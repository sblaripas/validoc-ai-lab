#!/usr/bin/env python3
"""Exact-SHA duplicates. Keep the copy from the most complete source, not the shortest path."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
from _common import root_of, ROOT_RANK, norm

SRC = Path("manifest.csv")
OUT = Path("data/canonical/duplicate_review.csv")
OUT.parent.mkdir(parents=True, exist_ok=True)

rows = [r for r in csv.DictReader(SRC.open(encoding="utf-8")) if r["path"].lower().endswith(".jpg")]
folder_size = Counter(Path(norm(r["path"])).parent.as_posix() for r in rows)   # completeness proxy

def has_xml(path):
    return Path(path).with_suffix(".xml").exists()

def rank(r):
    p = norm(r["path"])
    return (
        ROOT_RANK.get(root_of(p), 5),          # 1. images/ > images 2/ > Imagens 2/
        0 if has_xml(r["path"]) else 1,        # 2. sidecar present
        -folder_size[Path(p).parent.as_posix()],  # 3. larger (more complete) delivery folder
        len(p), p,                             # 4. deterministic tie-break
    )

groups = defaultdict(list)
for r in rows:
    groups[r["sha256"]].append(r)

n_groups = n_surplus = 0
with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sha256", "keep_path", "duplicate_path", "duplicate_bytes", "reason"])
    for sha, members in groups.items():
        if len(members) < 2:
            continue
        members.sort(key=rank)
        n_groups += 1
        for d in members[1:]:
            n_surplus += 1
            w.writerow([sha, members[0]["path"], d["path"], d["bytes"], "exact_sha256_duplicate"])
print(f"{n_groups} duplicate groups, {n_surplus} surplus rows -> {OUT}")
