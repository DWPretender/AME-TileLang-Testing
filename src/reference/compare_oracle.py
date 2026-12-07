"""Phase-3 comparison harness: Independent Oracle vs. Phase-2 evidence.

For every case in data/test_case_manifest.jsonl this program

  1. loads the *inputs* (case.json.inputs / inputs.json, 32-bit words),
  2. runs the independent reference model (ame_model) to obtain the oracle
     expectation -- never the DUT output, never the Dialect/LLVM/gem5 code,
  3. compares it with
       (a) the Phase-2 "JSON expected": there is none in numeric form
           (0 / 1258 cases carry a numeric expected output), recorded as
           N/A_NO_NUMERIC_EXPECTED_IN_PHASE2,
       (b) the gem5 actual output (result.json.outs),
  4. records dtype / shape / layout consistency, NaN / Inf / signed-zero
     handling, and classifies anything the spec leaves open.

Comparison policy (docs/oracle_policy.md):
  * integers and pure data movement : exact bitwise comparison
  * FP max / min / scatter-max      : exact bitwise (the spec selects one
                                      input exactly / a canonical qNaN)
  * FP reduce-add                   : the actual must be a member of the
                                      set of results over the 5 association
                                      trees (fixed leaf order, Ztt §6.100).
                                      If it is only in the wider
                                      "any leaf order" set, the case is
                                      INCONCLUSIVE (interpretation item E9),
                                      never FAIL and never PASS.
  * negative cases                  : contract only: amestatus == 1, md
                                      unchanged, no trap, ownership released.

Status vocabulary (task spec §6): PASS / FAIL / INCONCLUSIVE / UNSUPPORTED /
NOT_RUN.  A case with no actual output can never be PASS.

Outputs (Phase-3 files; the Phase-2 manifest is left untouched):
  data/test_case_manifest.phase3.jsonl   one line per case (same case_id)
  data/oracle_comparison.phase3.csv      flat summary
  data/oracle_mismatches.phase3.json     full detail of every non-PASS case
  results/phase3_oracle/compare_log.txt  human-readable run log

Usage:
  python3 src/reference/compare_oracle.py [--manifest data/test_case_manifest.jsonl]
      [--out data] [--log results/phase3_oracle] [--only SUBSTR] [--jobs N]
"""

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ame_fp as F        # noqa: E402
import ame_model as M     # noqa: E402

ORACLE_VERSION = F.ORACLE_VERSION
POLICY_VERSION = "oracle-policy/1.0"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_words(words):
    """Stable hash of a list of 32-bit words (hex string, canonical order)."""
    return sha256_bytes((",".join("%08x" % (w & 0xffffffff) for w in words)).encode())


def inputs_hash(inp):
    """Hash of the whole input dict (role -> words), sorted by role."""
    h = hashlib.sha256()
    for role in sorted(inp):
        h.update(role.encode())
        h.update((",".join("%08x" % (w & 0xffffffff) for w in inp[role])).encode())
    return h.hexdigest()


# ---------------------------------------------------------------------------

def load_case(row):
    cid = row["case_id"]
    cpath = os.path.join(row["case_dir"], "case.json")
    rpath = os.path.join(row["run_dir"], cid, "result.json")
    with open(cpath) as f:
        case = json.load(f)
    with open(rpath) as f:
        res = json.load(f)
    return case, res


def operand_words(case):
    """case.json.inputs -> dict role -> list of words (copy)."""
    return {k: [int(x) & 0xffffffff for x in v] for k, v in case["inputs"].items()}


def oracle_expected(case):
    """Run the independent model.  Returns dict with 'outs' (list of squares,
    each a flat list of raw element patterns in the *destination* dtype
    width) and 'lines' for reductions, plus metadata."""
    ins = case["inputs"]
    instr = case["instruction"]
    dt = case["dtype"]
    operands = {}
    shift = None
    chain = case.get("chain") or None
    chain = chain[0] if chain else None
    if instr in ("mcolgather.ew", "mrowgather.ew"):
        operands = {"src": ins["src"], "indices": ins["indices"]}
    elif instr in ("mcolshift.ew.x", "mrowshift.ew.x"):
        operands = {"src": ins["src"]}
        shift = int(case["shift"])
    elif instr in ("mcolid.ew", "mrowid.ew"):
        operands = {}
    elif instr in ("mcolzip.ew", "mcolunzip.ew", "mrowzip.ew", "mrowunzip.ew"):
        operands = {"dst0": ins["dst0"], "dst1": ins["dst1"]}
    elif instr.startswith("mreduce"):
        operands = {"src": ins["src"]}
    elif instr.startswith(("mrowscat", "mcolscat")):
        operands = {"dst": ins["dst"], "values": ins["values"], "indices": ins["indices"],
                    "index_dtype": case.get("index_dtype", "u32")}
    else:
        raise ValueError(instr)
    r = M.evaluate(instr, dt, operands, shift=shift, chain=chain)
    return r


def to_output_words(dt, square_flat):
    """Raw element patterns -> the 32-bit words of the output register."""
    return M.to_words(dt, [square_flat]) if M.PACK_FACTOR[dt] == 1 else M.to_words(dt, [square_flat[:16], square_flat[16:]])


# ---------------------------------------------------------------------------

def compare_exact(actual_words, expected_words):
    return [w & 0xffffffff for w in actual_words] == [w & 0xffffffff for w in expected_words]


def fp_special_check(dt, actual_words, expected_words):
    """Per-element NaN / Inf / signed-zero comparison in the destination dtype.

    Returns (ok, detail).  'ok' is None when there are no special values.
    """
    f = F.FMT[dt]
    a = M.unpack_elements(dt, actual_words)
    e = M.unpack_elements(dt, expected_words)
    notes = []
    ok = True
    for k, (x, y) in enumerate(zip(a, e)):
        cx, cy = F.classify(dt, x), F.classify(dt, y)
        if cx != cy:
            ok = False
            notes.append("elem%d class %s != %s" % (k, cx, cy))
        elif cx in ("zero", "inf") and F.sign_of(dt, x) != F.sign_of(dt, y):
            ok = False
            notes.append("elem%d sign of %s differs" % (k, cx))
        elif cx == "nan" and x != y:
            notes.append("elem%d NaN payload %04x != canonical %04x" % (k, x, y))
            ok = False
    return ok, notes


def compare_case(row):
    case, res = load_case(row)
    cid = case["case_id"]
    dt = case["dtype"]
    instr = case["instruction"]
    out = {
        "case_id": cid,
        "instruction": instr,
        "dtype": dt,
        "index_dtype": case.get("index_dtype"),
        "seed": case.get("seed"),
        "category": case.get("category"),
        "legality": case["legality"],
        "input_hash": inputs_hash(case["inputs"]),
        "oracle_version": ORACLE_VERSION,
        "policy_version": POLICY_VERSION,
        "comparison_method": None,
        "tolerance_policy": None,
        "json_expected_match": "N/A_NO_NUMERIC_EXPECTED_IN_PHASE2",
        "gem5_actual_match": None,
        "oracle_output_hash": None,
        "oracle_output": None,
        "status": None,
        "reason": None,
        "phase2_status": row.get("phase2_status"),
        "gem5_backend": row.get("gem5_backend"),
        "detail": {},
    }
    actual = res.get("outs")
    if not actual:
        out["status"] = "NOT_RUN"
        out["reason"] = "no actual output in result.json"
        return out
    if case["legality"] == "ILLEGAL":
        return compare_negative(case, res, out, row["case_dir"])
    if res.get("trap"):
        out["status"] = "FAIL"
        out["reason"] = "gem5 reported a trap on a legal case"
        out["comparison_method"] = "TRAP_CHECK"
        return out
    if int(str(res.get("amestatus", "0x0")), 16) != 0:
        out["status"] = "FAIL"
        out["reason"] = "amestatus != 0 on a legal case (amestatus=%s)" % res.get("amestatus")
        out["comparison_method"] = "AMESTATUS_CHECK"
        return out

    exp = oracle_expected(case)
    exp_squares = exp["outputs"]
    if len(exp_squares) != len(actual):
        out["status"] = "INCONCLUSIVE"
        out["reason"] = "oracle produced %d outputs, gem5 recorded %d" % (len(exp_squares), len(actual))
        return out
    exp_words = [to_output_words(dt, sq) for sq in exp_squares]
    out["oracle_output"] = exp_words
    out["oracle_output_hash"] = sha256_bytes(json.dumps(exp_words).encode())

    is_fp = F.is_fp(dt)
    is_reduce_add_fp = instr in ("mreduceadd.col", "mreduceadd.row") and is_fp

    if is_reduce_add_fp:
        # Set membership per line; the oracle output recorded above is the
        # first (deterministic) tree's result for traceability only.
        ok, detail = compare_assoc_set(case, exp, actual, dt)
        out["comparison_method"] = "FP_ASSOC_SET"
        out["tolerance_policy"] = "NONE (exact membership in the set of 5 association trees, Ztt 6.100)"
        if ok is True:
            out["gem5_actual_match"] = True
            out["status"] = "PASS"
            out["reason"] = detail.get("note", "actual in association set")
        elif ok is False:
            out["gem5_actual_match"] = False
            out["status"] = "FAIL"
            out["reason"] = detail.get("note", "actual outside association set")
        else:
            out["gem5_actual_match"] = None
            out["status"] = "INCONCLUSIVE"
            out["reason"] = detail.get("note", "actual only in the any-leaf-order set")
        out["detail"] = detail
        return out

    # exact comparison (integers, data movement, FP max/min, FP scatter)
    mism = []
    for k, (a, e) in enumerate(zip(actual, exp_words)):
        if not compare_exact(a, e):
            diffs = [(i, x, y) for i, (x, y) in enumerate(zip(a, e)) if (x & 0xffffffff) != (y & 0xffffffff)]
            mism.append({"out": k, "n_diff_words": len(diffs), "first": [(i, "%08x" % x, "%08x" % y) for i, x, y in diffs[:8]]})
    if is_fp:
        sc_ok, sc_notes = fp_special_check(dt, actual[0], exp_words[0])
    else:
        sc_ok, sc_notes = None, []
    out["comparison_method"] = "EXACT_BITWISE" + ("+FP_SPECIAL" if is_fp else "")
    out["tolerance_policy"] = "NONE (bit-exact; %s)" % (
        "pure data movement, spec guarantees bit-for-bit copy" if instr.startswith(("mcol", "mrow")) and ("zip" in instr or "gather" in instr or "shift" in instr or "id" in instr)
        else "spec defines the result exactly for this operation")
    if not mism:
        out["gem5_actual_match"] = True
        out["status"] = "PASS"
        out["reason"] = "bit-exact match" + ("; NaN/Inf/signed-zero as specified" if is_fp and sc_notes is not None else "")
        if is_fp and sc_notes:
            out["reason"] += " (" + "; ".join(sc_notes[:3]) + ")"
    else:
        out["gem5_actual_match"] = False
        out["status"] = "FAIL"
        out["reason"] = "%d output register(s) differ" % len(mism)
        out["detail"]["mismatches"] = mism
        out["detail"]["fp_special"] = {"ok": sc_ok, "notes": sc_notes}
    return out


def probe_md_preimage(case_dir, case):
    """What the probe loaded into md before the instruction.

    The probe MLIR is always  %dst = mls.rm <mem>;  %r = op %dst ...;  mss.rm %r, out0.
    * scatter (in_dst is a separate memory operand): <mem> = case.inputs.dst
    * everything else (md is loaded from out0 itself)        : <mem> = the
      out0[] initialiser in check.c.  Phase 2 also records that image as
      case.inputs.dst; both sources are read and must agree, otherwise the
      case is refused instead of passing on an unverified assumption.

    Returns (words, source).  Raises if anything cannot be established.
    """
    ins = case["inputs"]
    import re
    with open(os.path.join(case_dir, "check.c"), encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"out0\[16\]\s*=\s*\{([^}]*)\}", src)
    if not m:
        raise ValueError("cannot locate out0[16] initialiser in check.c")
    sentinel = [int(t.strip().rstrip("Uu"), 16) & 0xffffffff for t in m.group(1).split(",")]
    if len(sentinel) != 16:
        raise ValueError("out0 initialiser has %d words, expected 16" % len(sentinel))
    dst = [int(w) & 0xffffffff for w in ins["dst"]] if "dst" in ins else None
    if dst is not None and "in_dst" in src and "static uint32_t in_dst" in src:
        return dst, "case.inputs.dst (in_dst memory operand)"
    if dst is None or dst != sentinel:
        raise ValueError("md pre-image ambiguous: case.inputs.dst=%s, check.c out0=%s" % (
            None if dst is None else "%08x" % dst[0], "%08x" % sentinel[0]))
    return sentinel, "check.c out0[] sentinel (== case.inputs.dst)"


def compare_negative(case, res, out, case_dir):
    """Negative case: contract only (UN=1, md not written, no trap, owner ok).

    Evidence for 'md not written': the probe stores the *result SSA value*
    to OUT0 after the instruction.  For an unsupported tuple the instruction
    must leave md exactly as loaded, so OUT0 must equal the pre-instruction
    md image (case.inputs.dst for scatter, the OUT0 sentinel otherwise).
    """
    out["comparison_method"] = "AMESTATUS_ONLY"
    out["tolerance_policy"] = "NONE (contract check)"
    st = int(str(res.get("amestatus", "0x0")), 16)
    pre, pre_src = probe_md_preimage(case_dir, case)
    outs = res.get("outs") or []
    md_ok = bool(outs) and [w & 0xffffffff for w in outs[0]] == pre
    # the destination *memory* image must also be intact (input_integrity is
    # the probe's own sha check that no input buffer was modified)
    ins_after = {k: v for k, v in (res.get("ins_after") or [])}
    dst_mem_ok = True
    if "dst" in case["inputs"] and "DST" in ins_after:
        dst_mem_ok = [w & 0xffffffff for w in ins_after["DST"]] == [int(w) & 0xffffffff for w in case["inputs"]["dst"]]
    owner_ok = (res.get("owner_acquire_status") == "OK" and res.get("owner_release_status") == "OK"
                and bool(res.get("owner_clear_after_release")))
    checks = {
        "amestatus_is_exactly_un": st == 1,
        "out0_equals_pre_instruction_md": md_ok,
        "dst_memory_intact": dst_mem_ok,
        "input_integrity_flag": bool(res.get("input_integrity")),
        "no_trap": not res.get("trap"),
        "ownership_released": owner_ok,
    }
    out["detail"] = {"checks": checks, "amestatus": res.get("amestatus"),
                     "md_preimage_source": pre_src, "md_preimage_words": ["%08x" % w for w in pre],
                     "negative_kind": case.get("boundary_category")}
    if all(checks.values()):
        out["gem5_actual_match"] = True
        out["status"] = "PASS"
        out["reason"] = "unsupported-datatype-tuple contract observed: amestatus.UN=1 only, md not written, no trap"
    else:
        out["gem5_actual_match"] = False
        out["status"] = "FAIL"
        out["reason"] = "contract violated: " + ", ".join(k for k, v in checks.items() if not v)
    return out


# --- FP_ASSOC_SET -------------------------------------------------------------

def all_leaf_orders_results(dt, leaves):
    """Wider (alternative) interpretation: any leaf order, any tree shape."""
    import itertools
    res = set()
    for perm in set(itertools.permutations(range(4))):
        vals = [leaves[p] for p in perm]
        r, _ = M.all_association_results(dt, vals)
        res.update(r)
    return sorted(res)


def compare_assoc_set(case, exp, actual, dt):
    """Returns (True | False | None, detail).  None = only in the wide set."""
    lines = exp["lines"]              # [sq][line] -> list of acceptable patterns
    src_sq = M.from_words(dt, case["inputs"]["src"])
    detail = {"per_line": [], "note": None}
    in_narrow = True
    in_wide = True
    n_distinct_lines = 0
    for si, sq_lines in enumerate(lines):
        act_sq = M.from_words(dt, actual[0])[si] if M.PACK_FACTOR[dt] > 1 else M.from_words(dt, actual[0])[0]
        for li, acc in enumerate(sq_lines):
            # gather the actual values along this line (they must all be equal: broadcast)
            if case["instruction"].endswith(".col"):
                act_vals = [act_sq[k * M.N + li] for k in range(M.N)]
                leaves = [src_sq[si][k * M.N + li] for k in range(M.N)]
            else:
                act_vals = [act_sq[li * M.N + k] for k in range(M.N)]
                leaves = [src_sq[si][li * M.N + k] for k in range(M.N)]
            broadcast_ok = len(set(act_vals)) == 1
            v = act_vals[0]
            if len(acc) > 1:
                n_distinct_lines += 1
            member_narrow = v in acc
            wide = all_leaf_orders_results(dt, leaves) if not member_narrow else None
            member_wide = True if member_narrow else (v in wide)
            in_narrow = in_narrow and member_narrow and broadcast_ok
            in_wide = in_wide and member_wide and broadcast_ok
            detail["per_line"].append({
                "sq": si, "line": li, "leaves": ["%0*x" % (M.ELEM_BITS[dt] // 4, x) for x in leaves],
                "set": ["%0*x" % (M.ELEM_BITS[dt] // 4, x) for x in acc],
                "actual": "%0*x" % (M.ELEM_BITS[dt] // 4, v),
                "broadcast_consistent": broadcast_ok,
                "in_narrow_set": member_narrow, "in_wide_set": member_wide,
                "wide_set": None if wide is None else ["%0*x" % (M.ELEM_BITS[dt] // 4, x) for x in wide],
            })
    detail["lines_with_nontrivial_set"] = n_distinct_lines
    detail["set_size_max"] = max(len(a) for sq in lines for a in sq)
    if in_narrow:
        detail["note"] = "all lines: actual is in the 5-tree association set (%d of %d lines have a non-trivial set)" % (
            n_distinct_lines, sum(len(s) for s in lines))
        return True, detail
    if in_wide:
        detail["note"] = "actual outside the 5 fixed-leaf-order trees but inside the any-leaf-order set (interpretation E9)"
        return None, detail
    detail["note"] = "actual outside every association set (fixed and any leaf order)"
    return False, detail


# ---------------------------------------------------------------------------

def worker(row):
    try:
        return compare_case(row)
    except Exception as e:  # noqa: BLE001
        import traceback
        return {"case_id": row["case_id"], "status": "INCONCLUSIVE", "reason": "oracle exception: %s" % e,
                "traceback": traceback.format_exc(), "instruction": row["instruction"], "dtype": row["dtype"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="data/test_case_manifest.jsonl")
    ap.add_argument("--out", default="data")
    ap.add_argument("--log", default="results/phase3_oracle")
    ap.add_argument("--only", default=None)
    ap.add_argument("--jobs", type=int, default=min(24, os.cpu_count() or 1))
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.manifest)]
    total_rows = len(rows)
    if a.only:
        rows = [r for r in rows if a.only in r["case_id"]]
    if not rows:
        print("ERROR: --only %r matched 0 cases in %s" % (a.only, a.manifest), file=sys.stderr)
        return 2
    print("comparing %d cases (of %d in manifest) with %d workers" % (len(rows), total_rows, a.jobs), file=sys.stderr)
    os.makedirs(a.log, exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        results = list(ex.map(worker, rows, chunksize=16))
    by_id = {r["case_id"]: r for r in results}

    # merge with the Phase-2 row (one-to-one on case_id) into the Phase-3 manifest
    p3_path = os.path.join(a.out, "test_case_manifest.phase3.jsonl")
    with open(p3_path, "w") as f:
        for row in rows:
            r = dict(row)
            r.update(by_id[row["case_id"]])
            r["phase3_record"] = {k: by_id[row["case_id"]][k] for k in (
                "input_hash", "oracle_version", "oracle_output_hash", "json_expected_match", "gem5_actual_match",
                "comparison_method", "tolerance_policy", "status", "reason")}
            f.write(json.dumps(r, sort_keys=True) + "\n")

    # summary
    from collections import Counter
    st = Counter(r["status"] for r in results)
    cm = Counter((r["instruction"], r["comparison_method"], r["status"]) for r in results)
    nonpass = [r for r in results if r["status"] != "PASS"]
    with open(os.path.join(a.out, "oracle_mismatches.phase3.json"), "w") as f:
        json.dump({"oracle_version": ORACLE_VERSION, "policy_version": POLICY_VERSION,
                   "counts": dict(st), "n": len(results), "cases": nonpass}, f, indent=1, sort_keys=True)
    with open(os.path.join(a.out, "oracle_comparison.phase3.csv"), "w") as f:
        f.write("case_id,instruction,dtype,legality,phase2_status,gem5_backend,comparison_method,tolerance_policy,json_expected_match,gem5_actual_match,status,reason,oracle_output_hash\n")
        for r in results:
            f.write(",".join(json.dumps(x) if ("," in str(x) or '"' in str(x)) else str(x) for x in (
                r["case_id"], r["instruction"], r["dtype"], r["legality"], r.get("phase2_status"), r.get("gem5_backend"),
                r["comparison_method"], r["tolerance_policy"], r["json_expected_match"], r["gem5_actual_match"],
                r["status"], r["reason"], r["oracle_output_hash"])) + "\n")
    lines = ["oracle %s / policy %s" % (ORACLE_VERSION, POLICY_VERSION),
             "manifest: %s (%d cases)" % (a.manifest, len(results)),
             "status counts: %s" % dict(sorted(st.items())), ""]
    for (instr, method, s), n in sorted(cm.items()):
        lines.append("  %-18s %-26s %-12s %d" % (instr, method, s, n))
    lines.append("")
    lines.append("non-PASS cases: %d" % len(nonpass))
    for r in nonpass[:200]:
        lines.append("  %-50s %-12s %s" % (r["case_id"], r["status"], (r.get("reason") or "")[:120]))
    txt = "\n".join(lines)
    with open(os.path.join(a.log, "compare_log.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
