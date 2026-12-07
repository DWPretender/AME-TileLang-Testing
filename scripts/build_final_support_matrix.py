#!/usr/bin/env python3
"""Build the REVISED dtype support matrix (user close-out item 4).

The Phase-1 matrix (data/datatype_support_matrix.csv) and its Phase-4 extension
(data/datatype_support_matrix.phase4.csv) both still carry the column
`oracle_status = "PENDING (Phase 3 reference model)"` on all 106 rows -- that
column was written in Phase 1 and never updated afterwards.

Nothing historical is modified.  A new file is written,
data/datatype_support_matrix.final.csv, which
  * keeps every column of the Phase-4 file (which in turn keeps the 20 Phase-1
    columns byte-for-byte as its prefix),
  * replaces the stale `oracle_status` with the actual final oracle state of the
    cell, COMPUTED from the Phase-3 and Phase-4 manifests (never hand-typed),
  * adds `oracle_status_source` naming the manifests the value was derived from.

Per-cell semantics of `oracle_status` (DATA rows describe the element dtype of
the data operand; INDEX rows are a cross-view of the same cases by index dtype):
  SPEC_UNSUPPORTED (30 rows)      "UNSUPPORTED (UN=1; no numeric oracle)"  -- the
                                  spec forbids the tuple; Phase 1 observed
                                  amestatus.UN = 1; no positive test exists by
                                  design.  Negative evidence: Phase-2/3
                                  AMESTATUS_ONLY cases (20) + Phase-1 probes.
  SPEC_SUPPORTED, DATA (70 rows)  "PASS=<n3+n4> (phase2 <n3> + phase4 <n4>)"
                                  where n3 / n4 are the counts of LEGAL cases of
                                  that (instruction, dtype) in the Phase-3 /
                                  Phase-4 manifest whose oracle status is PASS;
                                  FAIL must be 0 or the script aborts.
                                  Audit: the sum over the 70 DATA rows is
                                  1238 + 2322 = 3560 (every legal Phase-2/3
                                  case incl. the 12 chained zip/unzip
                                  round-trips, plus every Phase-4 case).  This is
                                  NOT the Phase-5 mutation test-set size 3548,
                                  which excludes the 12 chained cases.
  SPEC_SUPPORTED, INDEX (6 rows)  same, restricted to cases with index dtype u32.
"""
import collections
import csv
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
D = os.path.join(ROOT, "data")
SRC = os.path.join(D, "datatype_support_matrix.phase4.csv")
OUT = os.path.join(D, "datatype_support_matrix.final.csv")


def main():
    p3 = [json.loads(l) for l in open(os.path.join(D, "test_case_manifest.phase3.jsonl"))]
    p4 = [json.loads(l) for l in open(os.path.join(D, "stress_case_manifest.phase4.jsonl"))]
    rows = list(csv.DictReader(open(SRC)))

    def counts(instr, dt, idx_dt=None):
        n3 = [r for r in p3 if r["instruction"] == instr and r["dtype"] == dt and r["legality"] == "LEGAL"
              and (idx_dt is None or r.get("index_dtype") == idx_dt)]
        n4 = [r for r in p4 if r["instruction"] == instr and r["dtype"] == dt and r["legality"] == "LEGAL"
              and (idx_dt is None or r.get("index_dtype") == idx_dt)]
        f3 = sum(1 for r in n3 if r["status"] != "PASS")
        f4 = sum(1 for r in n4 if r["oracle"]["status"] != "PASS")
        assert f3 == 0 and f4 == 0, ("non-PASS oracle verdict in a SPEC_SUPPORTED cell", instr, dt, idx_dt, f3, f4)
        return len(n3), len(n4)

    out_rows = []
    for r in rows:
        r = dict(r)
        instr, dt = r["instruction"], r["matrix_element_dtype"]
        is_index_row = r["operand_role"].startswith("INDEX")
        if r["spec_support"] == "SPEC_UNSUPPORTED":
            assert not is_index_row
            val = "UNSUPPORTED (UN=1; no numeric oracle)"
            src = "spec: tuple not supported; Phase-1 probe amestatus.UN=1; data/test_case_manifest.phase3.jsonl AMESTATUS_ONLY negatives; NOT_RUN_PHASE4"
            n3 = n4 = 0
        else:
            idx_dt = "u32" if is_index_row else None
            n3, n4 = counts(instr, dt, idx_dt)
            val = "PASS=%d (phase2 %d + phase4 %d)%s" % (n3 + n4, n3, n4, "; index u32 cross-view" if is_index_row else "")
            src = "data/test_case_manifest.phase3.jsonl + data/stress_case_manifest.phase4.jsonl (LEGAL & oracle PASS)"
        r["oracle_status"] = val
        r["oracle_status_source"] = src
        out_rows.append(r)

    cols = list(rows[0].keys())
    # insert the source column right after oracle_status
    i = cols.index("oracle_status")
    cols.insert(i + 1, "oracle_status_source")
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in out_rows:
            w.writerow({c: r[c] for c in cols})

    # ---- audit ----
    sup_data = [r for r in out_rows if r["spec_support"] == "SPEC_SUPPORTED" and not r["operand_role"].startswith("INDEX")]
    tot = sum(int(r["oracle_status"].split("=")[1].split(" ")[0]) for r in sup_data)
    print("wrote", os.path.relpath(OUT, ROOT), "rows:", len(out_rows), "cols:", len(cols))
    print("oracle_status values:", dict(collections.Counter(r["oracle_status"].split(" ")[0] for r in out_rows)))
    print("DATA supported rows: %d, sum of PASS counts = %d (expected 1238 + 2322 = 3560: all legal oracle-PASS cases incl. the 12 chained round-trips; NOT the Phase-5 mutation test set 3548)" % (len(sup_data), tot))
    assert tot == 3560, tot
    print("PENDING rows left:", sum(1 for r in out_rows if "PENDING" in r["oracle_status"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
