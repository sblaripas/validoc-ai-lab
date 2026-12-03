#!/usr/bin/env python3
"""Freeze a benchmark: write SHA-256 of every file, then make the folder read-only."""
import hashlib, os, sys
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/benchmark/v1")
lock = root / "benchmark.lock"
files = sorted(p for p in root.rglob("*") if p.is_file() and p.name != "benchmark.lock" and "evaluation" not in p.parts and "cloud_runs" not in p.parts)
with lock.open("w") as f:
    for p in files:
        f.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n")
for p in files + [lock]: os.chmod(p, 0o444)
print(f"locked {len(files)} files -> {lock}")
