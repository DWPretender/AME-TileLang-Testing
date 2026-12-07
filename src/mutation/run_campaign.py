#!/usr/bin/env python3
"""Phase 5 — semantic mutation campaign (task spec §5.3 / §5.4 / §5.5).

For every mutant (operator x instruction) and every REAL test input of the
existing test set (Phase 2: 1258 cases, Phase 4: 2322 cases -- all executed on
gem5 with a PASSING baseline), the three-way comparison of §5.4 is recorded:

  A  baseline (gem5) vs independent oracle        -- taken from the Phase-2/3/4
                                                   manifests (already judged)
  B  mutant output      vs independent oracle      -- judged by the SAME oracle
                                                   functions (compare_exact /
                                                   compare_assoc_set), never by a
                                                   second standard
  C  baseline output vs mutant output, bit-for-bit (NaN-aware: raw patterns)

Mutant status (§5.3):
  KILLED        some legal input has A=PASS and B=FAIL (SPEC_VIOLATION observed)
  SURVIVED      mutant valid + executable, whole test set run, never B=FAIL
  EQUIVALENT    proven equivalent (not in this run: the witness gate already
                showed a differing input for every triple)
  STILLBORN     cannot be built / raises (model layer: an operator that raises)
  INCONCLUSIVE  only INCONCLUSIVE B verdicts were produced (e.g. inside the wide
                any-leaf-order set only), or an oracle exception
  UNRESOLVED    no witness (none in this run)
Mutation score = KILLED / (KILLED + SURVIVED).  STILLBORN / INCONCLUSIVE /
UNRESOLVED are reported separately and never counted as KILLED.

Output: data/mutant_manifest.jsonl -- ONE LINE PER MUTANT (operator x instruction x
dtype): status, the three-way class counts over the whole test set, the killing
cases (§5.5 item 6: case id / seed / input hash / first differing words) and a
survival sample.  data/mutant_summary.json holds the totals and the score.
"""
import argparse
import collections
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("src/reference", "src/generators", "src/mutation/operators"):
    sys.path.insert(0, os.path.join(ROOT, p))
import ame_model as M            # noqa: E402
import compare_oracle as CO      # noqa: E402  (Phase-3 oracle: compare_exact / compare_assoc_set / inputs_hash)
import catalog as C              # noqa: E402
import mutant_model as MM        # noqa: E402

MANIFESTS = [
    ("phase2", os.path.join(ROOT, "data", "test_case_manifest.phase3.jsonl")),      # Phase-2 cases judged by the Phase-3 oracle
    ("phase4", os.path.join(ROOT, "data", "stress_case_manifest.phase4.jsonl")),
]


def load_cases():
    """Real gem5 inputs with a PASSING baseline: (phase, case dict, baseline outs words, case id).
    Phase-3 manifest rows carry the oracle verdict at the top level (status /
    comparison_method), Phase-4 rows nest it under `oracle`."""
    out = []
    for phase, path in MANIFESTS:
        for line in open(path):
            r = json.loads(line)
            if r.get("legality") == "ILLEGAL":
                continue                                   # negative cases are not inputs for mutants
            o = r.get("oracle") if isinstance(r.get("oracle"), dict) else r
            if o.get("status") != "PASS":
                continue                                   # A must be PASS
            case = json.load(open(os.path.join(ROOT, r["case_dir"], "case.json")))
            if case.get("chain"):
                continue                                   # chained zip<->unzip: outside the single-instruction mutant model
            out.append((phase, case, r["outs"], r["case_id"]))
    return out


def operands_of(case):
    """Every input role of the case as a register image (a superset of what
    compare_oracle.oracle_expected assembles: `dst` is kept because store-type
    mutants need the pre-instruction destination image)."""
    ins = case["inputs"]
    instr = case["instruction"]
    if instr in ("mcolgather.ew", "mrowgather.ew"):
        return {"dst": ins["dst"], "src": ins["src"], "indices": ins["indices"]}
    if instr in ("mcolshift.ew.x", "mrowshift.ew.x"):
        return {"dst": ins["dst"], "src": ins["src"]}
    if instr in ("mcolid.ew", "mrowid.ew"):
        return {"dst": ins["dst"]}
    if instr in ("mcolzip.ew", "mcolunzip.ew", "mrowzip.ew", "mrowunzip.ew"):
        return {"dst0": ins["dst0"], "dst1": ins["dst1"]}
    if instr.startswith("mreduce"):
        return {"dst": ins["dst"], "src": ins["src"]}
    if instr.startswith(("mrowscat", "mcolscat")):
        return {"dst": ins["dst"], "values": ins["values"], "indices": ins["indices"], "index_dtype": case.get("index_dtype", "u32")}
    raise ValueError(instr)


def shift_of(case):
    return int(case["shift"]) if case.get("shift") is not None else None


def judge(case, exp, actual_words):
    """B: is `actual_words` (16-word registers) conforming to the oracle contract?
    Uses the Phase-3 oracle functions unchanged.  Returns (verdict, method, reason)."""
    dt = case["dtype"]
    instr = case["instruction"]
    exp_words = [CO.to_output_words(dt, sq) for sq in exp["outputs"]]
    if len(exp_words) != len(actual_words):
        return "FAIL", "SHAPE", "mutant produced %d outputs, oracle %d" % (len(actual_words), len(exp_words))
    if instr in ("mreduceadd.col", "mreduceadd.row") and M.F.is_fp(dt):
        ok, detail = CO.compare_assoc_set(case, exp, actual_words, dt)
        if ok is True:
            return "PASS", "FP_ASSOC_SET", detail["note"]
        if ok is False:
            return "FAIL", "FP_ASSOC_SET", detail["note"]
        return "INCONCLUSIVE", "FP_ASSOC_SET_WIDE", detail["note"]
    for k, (a, e) in enumerate(zip(actual_words, exp_words)):
        if not CO.compare_exact(a, e):
            d = [(i, "%08x" % x, "%08x" % y) for i, (x, y) in enumerate(zip(a, e)) if (x & 0xffffffff) != (y & 0xffffffff)]
            return "FAIL", "EXACT_BITWISE", "output %d differs at %d words; first %s" % (k, len(d), d[:3])
    return "PASS", "EXACT_BITWISE", "bit-exact match"


def same_bits(a, b):
    """C: raw 32-bit pattern equality of every output register (NaN-aware by construction)."""
    return [[w & 0xffffffff for w in x] for x in a] == [[w & 0xffffffff for w in x] for x in b]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mutant_manifest.jsonl"))
    ap.add_argument("--witnesses", default=os.path.join(ROOT, "data", "mutant_witnesses.json"))
    a = ap.parse_args()
    t0 = time.time()
    cases = load_cases()
    by_instr = collections.defaultdict(list)
    for ph, case, outs, cid in cases:
        by_instr[case["instruction"]].append((ph, case, outs, cid))
    wit = {(w["mutant_id"], w["instruction"], w["dtype"]): w["status"] for w in json.load(open(a.witnesses))}
    print("test set: %d legal inputs with PASS baseline (%s)" % (
        len(cases), ", ".join("%s=%d" % kv for kv in sorted(collections.Counter(c[0] for c in cases).items()))))

    # pre-compute the oracle expectation once per case
    expect = {}
    for ph, case, outs, cid in cases:
        expect[cid] = CO.oracle_expected(case)

    summary = []
    with open(a.out, "w") as f:
        for o in C.CATALOG:
            for instr in o["applies_to"]:
                dts = sorted({c["dtype"] for _, c, _, _ in by_instr[instr]})
                for dt in dts:
                    mid = "%s|%s|%s" % (o["id"], instr, dt)
                    wstat = wit.get((o["id"], instr, dt), "UNRESOLVED")
                    st = collections.Counter()
                    kills, survivors_sample = [], []
                    edo_reasons, inconclusive_reasons = collections.Counter(), collections.Counter()
                    raised = None
                    n_in = 0
                    for ph, case, base_outs, cid in by_instr[instr]:
                        if case["dtype"] != dt:
                            continue
                        if not o["legality"](instr, case):
                            continue
                        n_in += 1
                        try:
                            mres = MM.evaluate_mutant(o["id"], instr, dt, operands_of(case), shift_of(case))
                        except Exception as ex:          # noqa: BLE001
                            raised = "%s: %s" % (type(ex).__name__, ex)
                            st["STILLBORN"] += 1
                            break
                        m_words = [CO.to_output_words(dt, sq) for sq in mres["outputs"]]
                        verdict, method, reason = judge(case, expect[cid], m_words)
                        c_same = same_bits(base_outs, m_words)
                        # §5.4 table
                        if verdict == "FAIL":
                            cls = "SPEC_VIOLATION"
                        elif verdict == "PASS" and not c_same:
                            cls = "EXACT_DIVERGENCE_ONLY"
                        else:
                            cls = "INDISTINGUISHED"
                        if verdict == "INCONCLUSIVE":
                            cls = "INCONCLUSIVE"
                        st[cls] += 1
                        rec = dict(mutant_id=o["id"], instruction=instr, dtype=dt, case_id=cid, phase=ph,
                                   input_hash=CO.inputs_hash(case["inputs"]), seed=case.get("seed"),
                                   A="PASS", B=verdict, C=c_same, tri=cls, method=method, reason=reason,
                                   n_diff_words=sum(1 for x, y in zip(base_outs, m_words) for p, q in zip(x, y) if (p & 0xffffffff) != (q & 0xffffffff)),
                                   first_diff=next((("%08x" % p, "%08x" % q) for x, y in zip(base_outs, m_words) for p, q in zip(x, y) if (p & 0xffffffff) != (q & 0xffffffff)), None))
                        if cls == "SPEC_VIOLATION" and len(kills) < 5:
                            kills.append(rec)
                        if cls == "INDISTINGUISHED" and len(survivors_sample) < 3:
                            survivors_sample.append(rec)
                        if cls == "EXACT_DIVERGENCE_ONLY":
                            edo_reasons[reason[:80]] += 1
                        if cls == "INCONCLUSIVE":
                            inconclusive_reasons[reason[:80]] += 1
                    if raised:
                        status = "STILLBORN"
                    elif wstat != "HAS_WITNESS":
                        status = "UNRESOLVED"
                    elif st["SPEC_VIOLATION"] > 0:
                        status = "KILLED"
                    elif n_in == 0:
                        status = "STILLBORN"           # no constructible legal input for this operator
                    elif st["INCONCLUSIVE"] > 0 and st["INDISTINGUISHED"] == 0 and st["EXACT_DIVERGENCE_ONLY"] == 0:
                        status = "INCONCLUSIVE"
                    else:
                        status = "SURVIVED"
                    row = dict(
                        mutant_id=o["id"], kind=o["kind"], instruction=instr, dtype=dt, status=status,
                        n_inputs=n_in, tri=dict((k, v) for k, v in st.items() if not k.startswith("_")),
                        witness_gate=wstat, raised=raised,
                        killed_by=[dict(case_id=k["case_id"], phase=k["phase"], seed=k["seed"], input_hash=k["input_hash"], method=k["method"],
                                        reason=k["reason"], n_diff_words=k["n_diff_words"], first_diff=k["first_diff"]) for k in kills],
                        survived_sample=[dict(case_id=s["case_id"], phase=s["phase"], seed=s["seed"], input_hash=s["input_hash"]) for s in survivors_sample],
                        inconclusive_reasons=dict(inconclusive_reasons),
                        exact_divergence_reasons=dict(edo_reasons),
                        definition=o["definition"], expected=o["expected"],
                    )
                    f.write(json.dumps(row, sort_keys=True) + "\n")
                    summary.append(row)
                    print("  %-12s %-16s %-5s %-11s inputs=%4d  %s" % (o["id"], instr, dt, status, n_in, row["tri"]))
    # overall
    tot = collections.Counter(r["status"] for r in summary)
    k, s = tot["KILLED"], tot["SURVIVED"]
    score = (k / (k + s)) if (k + s) else None
    by_op = collections.defaultdict(collections.Counter)
    for r in summary:
        by_op[r["mutant_id"]][r["status"]] += 1
    print()
    print("mutants: %d   KILLED %d  SURVIVED %d  STILLBORN %d  EQUIVALENT %d  INCONCLUSIVE %d  UNRESOLVED %d" % (
        len(summary), k, s, tot["STILLBORN"], tot["EQUIVALENT"], tot["INCONCLUSIVE"], tot["UNRESOLVED"]))
    print("MUTATION SCORE = KILLED / (KILLED + SURVIVED) = %d / %d = %s" % (k, k + s, ("%.4f" % score) if score is not None else "n/a"))
    print("per operator:")
    for op in sorted(by_op):
        print("   %-12s %s" % (op, dict(by_op[op])))
    print("tri-class totals over all (mutant x input) pairs:", dict(collections.Counter(
        t for r in summary for t, n in r["tri"].items() for _ in range(n))))
    json.dump(dict(n_mutants=len(summary), status=dict(tot), mutation_score=score,
                   per_operator={op: dict(c) for op, c in sorted(by_op.items())},
                   test_set=dict(collections.Counter(c[0] for c in cases)), elapsed_s=round(time.time() - t0, 1)),
              open(os.path.join(ROOT, "data", "mutant_summary.json"), "w"), indent=1)
    print("elapsed %.1f s -> data/mutant_manifest.jsonl (%d lines incl. per-mutant rows), data/mutant_summary.json" % (time.time() - t0, len(summary)))


if __name__ == "__main__":
    main()
