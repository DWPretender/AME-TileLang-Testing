#!/usr/bin/env python3
"""Check the KNOWN differences between every historical per-phase sha256 list
(records/phaseN_files.sha256 — snapshots, never rewritten) and the working tree.

Registry: records/phase_files.errata.json.

Exit 0 iff, for every list:
  * the set of FAILED paths == the set of paths registered for that list, and
  * every registered path currently has the registered sha256, and
  * every registered path is a documentation file (records/, docs/ or README.md).
Any third FAILED path, a registered path that changed again, a list that was
rewritten to pass, or a non-documentation entry is an anomaly -> exit 1.
A list with no registered errata must pass with rc=0 (phase3_files.sha256-style
lists are checked the same way).
"""
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
REG = os.path.join(ROOT, "records", "phase_files.errata.json")
DOC_PREFIXES = ("records/", "docs/", "README.md")


def run_list(lst):
    """(rc, sorted FAILED paths, n from the WARNING summary) for one sha256 list."""
    p = os.path.join(ROOT, lst)
    r = subprocess.run(["sha256sum", "-c", p, "--quiet"], cwd=ROOT, capture_output=True, text=True)
    # with --quiet the "<path>: FAILED" lines go to STDOUT; stderr carries only the WARNING summary
    failed = sorted({l.split(":")[0] for l in r.stdout.splitlines() if l.endswith("FAILED")})
    n_warn = None
    for l in r.stderr.splitlines():
        m = re.search(r"WARNING:\s*(\d+)\s+computed checksums did NOT match", l)
        if m:
            n_warn = int(m.group(1))
    return r.returncode, failed, n_warn


def main():
    reg = json.load(open(REG))
    lists = sorted(reg["lists"])
    all_lists = sorted(set(lists) | {os.path.relpath(os.path.join(ROOT, "records", f), ROOT)
                                     for f in os.listdir(os.path.join(ROOT, "records")) if re.match(r"phase\d+_files\.sha256$", f)})
    ok = True
    for lst in all_lists:
        expected = {e["path"]: e["sha256_current"] for e in reg["lists"].get(lst, [])}
        rc, failed, n_warn = run_list(lst)
        n_total = sum(1 for _ in open(os.path.join(ROOT, lst)))
        if rc != 0 and n_warn != len(failed):
            print("ANOMALY [%s]: sha256sum reported %s mismatches but %d FAILED lines parsed — output format changed?" % (lst, n_warn, len(failed)))
            ok = False
            continue
        if rc == 0 and expected:
            print("ANOMALY [%s]: sha256sum passes although errata are registered — historical list rewritten?" % lst)
            ok = False
            continue
        extra = sorted(set(failed) - set(expected))
        missing = sorted(set(expected) - set(failed))
        drift = sorted(p for p, h in expected.items() if os.path.exists(os.path.join(ROOT, p))
                       and hashlib.sha256(open(os.path.join(ROOT, p), "rb").read()).hexdigest() != h)
        nondoc = sorted(p for p in expected if not p.startswith(DOC_PREFIXES))
        this_ok = True
        for cond, msg in ((extra, "FAILED but not registered"), (missing, "registered but no longer differs (list rewritten / file reverted)"),
                          (drift, "registered path changed again since registration"), (nondoc, "registered path is not a document — data/result/script changes are never registered")):
            if cond:
                this_ok = False
                print("ANOMALY [%s]: %s: %s" % (lst, msg, cond))
        ok &= this_ok
        print("%-30s %5d entries; FAILED = %d (registered %d): %s" % (lst, n_total, len(failed), len(expected), "OK" if this_ok else "ANOMALY"))
        for e in reg["lists"].get(lst, []):
            print("     known: %s" % e["path"])
            print("            %s" % e["changed_by"][:150])
    print("RESULT:", "ALL LISTS CONSISTENT WITH THE ERRATA REGISTRY" if ok else "ANOMALY — see above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
