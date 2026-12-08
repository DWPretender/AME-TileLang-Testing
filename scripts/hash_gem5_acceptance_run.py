#!/usr/bin/env python3
"""Hash manifest of the raw local acceptance run directories.

The raw simulator output (9.9 GB, 3,580 full Exec traces) stays local and is
ignored by git.  This script writes one sha256 manifest so the committed evidence
is anchored to exactly those bytes.  Full Exec traces are already hashed per case
by check_gem5_acceptance.py (cases.jsonl: exec_log_sha256) and are NOT re-read
here; every other file of the run directories is hashed.

Usage: python3 -B scripts/hash_gem5_acceptance_run.py --suite results/r7-e2e-<id> --out <new file>
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suite", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    suite = a.suite.resolve(strict=True)
    if not a.out.is_absolute():
        a.out = ROOT / a.out
    lines, n_exec, n_bytes = [], 0, 0
    for directory in sorted(suite.parent.glob(suite.name + "*")):
        for path in sorted(p for p in directory.rglob("*") if p.is_file() and "m5out" not in p.parts):
            with path.open("rb") as f:
                h = hashlib.file_digest(f, "sha256").hexdigest()
            n_bytes += path.stat().st_size
            lines.append("%s  %s\n" % (h, path))
        n_exec += sum(1 for p in directory.rglob("m5out/exec.log") if p.is_file())
    with a.out.open("x") as f:
        f.writelines(lines)
    print(json.dumps({"files_hashed": len(lines), "bytes_hashed": n_bytes, "exec_logs_covered_by_cases_jsonl": n_exec,
                      "out": str(a.out)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
