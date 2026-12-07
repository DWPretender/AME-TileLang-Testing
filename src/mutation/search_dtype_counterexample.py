#!/usr/bin/env python3
"""Phase 5 — targeted counterexample search for the MLIR-layer M-DTYPE-01 mutants
that were INDISTINGUISHED on their first input (task spec §5.5 item 7).

For each such mutant (instruction, orig dtype -> new dtype) the ORACLE is asked
whether ANY legal input tells the two datatypes apart.  Two outcomes:

  ORACLE_CANNOT_DISTINGUISH  the oracle gives the same words for both datatypes
                             on every probe -> the mutant is EQUIVALENT by
                             exhaustion of the probe space is NOT claimed; it is
                             reported as UNRESOLVED (equivalence would need a
                             proof over all inputs).
  ORACLE_CAN_DISTINGUISH     a probe was found on which the oracle differs -> the
                             probe is turned into a REAL MLIR mutant case (new
                             inputs.json + MLIR with the new descriptor) and run
                             on gem5.  The mutant is then KILLED / SURVIVED by the
                             real run, never by the oracle alone.

Nothing historical is modified: the new cases are written under
tests/mutation/mlir_dtype_followup/ with their own inputs.
"""
import collections
import glob
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in ("src/reference", "src/generators", "src/mutation"):
    sys.path.insert(0, os.path.join(ROOT, p))
import ame_model as M            # noqa: E402
import compare_oracle as CO      # noqa: E402
import design_base as B          # noqa: E402
import stress_policies as S      # noqa: E402
import gen_mlir_dtype_mutants as G   # noqa: E402  (mutate_mlir, descriptor table)
import gen_cases as GC                # noqa: E402  (render_check_c: the harness hard-codes the inputs)

RESULTS = os.path.join(ROOT, "data", "mutant_mlir_dtype_results.jsonl")
RUN2 = os.path.join(ROOT, "results", "mutation", "mlir_dtype_v2")
OUT = os.path.join(ROOT, "tests", "mutation", "mlir_dtype_followup")
SENTINEL = 0xDEADBEEF


def oracle_words(instr, dt, op):
    r = M.evaluate(instr, dt, op)
    return [CO.to_output_words(dt, sq) for sq in r["outputs"]]


def probe_inputs(instr, seed):
    """A legal input for `instr` from the Phase-4 stress policies (values drawn to
    make int / float interpretations diverge: mixed signs, specials, large/small)."""
    rng = random.Random(seed)
    pol = rng.choice(list(S.VALUE_POLICIES))
    vals = S.pack("f32", S.VALUE_POLICIES[pol]("f32", rng))           # draw as f32 bit patterns, reinterpret for ints
    pol2 = rng.choice(list(S.VALUE_POLICIES))
    second = S.pack("f32", S.VALUE_POLICIES[pol2]("f32", rng))
    idx_pol = rng.choice(list(S.INDEX_POLICIES))
    idx = S.INDEX_POLICIES[idx_pol](rng)
    op = {}
    if B.OPS[instr]["fam"] == "gather":
        op = {"dst": [SENTINEL] * 16, "src": vals, "indices": idx}
    elif B.OPS[instr]["fam"] == "shift":
        op = {"dst": [SENTINEL] * 16, "src": vals}
    elif B.OPS[instr]["fam"] == "id":
        op = {"dst": [SENTINEL] * 16}
    elif B.OPS[instr]["fam"] in ("zip", "unzip"):
        op = {"dst0": vals, "dst1": second}
    elif B.OPS[instr]["fam"] == "reduce":
        op = {"dst": [SENTINEL] * 16, "src": vals}
    elif B.OPS[instr]["fam"] == "scatter":
        op = {"dst": second, "values": vals, "indices": idx, "index_dtype": "u32"}
    return op, dict(policy=pol, policy2=pol2, index_policy=idx_pol, seed=seed)


def find_distinguishing(instr, a_dt, b_dt, n=400):
    """Return (operands, provenance) of the first probe on which the oracle differs between a_dt and b_dt."""
    for seed in range(n):
        op, prov = probe_inputs(instr, seed)
        try:
            wa, wb = oracle_words(instr, a_dt, op), oracle_words(instr, b_dt, op)
        except Exception:            # noqa: BLE001  (a policy not valid for this dtype: skip)
            continue
        if wa != wb:
            assert not (instr.split(".")[0].endswith("reduceadd") or instr.endswith("scatadd.ew")) or {a_dt, b_dt} != {"i32", "u32"}, \
                "i32/u32 add distinguished by the oracle: the equivalence argument is wrong"
            return op, prov, wa, wb
    return None


def write_case(instr, orig_dt, src_case_dir, new_dt, op, tag):
    """Materialise a follow-up MLIR mutant case with NEW inputs (own tree, nothing historical touched).

    IMPORTANT: the guest-side check.c HARD-CODES the input words (the historical
    contract, isa/main.c) -- inputs.json is only a record.  The harness is therefore
    RE-RENDERED from the new inputs with the Phase-2 generator (gen_cases.render_check_c,
    imported read-only); copying the source check.c would silently run the OLD input.
    The MLIR keeps the original element type and only the data-descriptor immediate is
    replaced (same fault model as the v2 mutants)."""
    cid = "R7M-DTYPE01F-%s-%s_to_%s-%s" % (instr.replace(".", "_"), orig_dt, new_dt, tag)
    d = os.path.join(OUT, "cases", cid)
    os.makedirs(d, exist_ok=True)
    src_case = json.load(open(os.path.join(src_case_dir, "case.json")))
    text = open(os.path.join(src_case_dir, "input.with-ownership.mlir")).read()
    new_text, n = G.mutate_mlir(text, orig_dt, new_dt)
    assert n >= 1, "no data descriptor replaced"
    open(os.path.join(d, "input.with-ownership.mlir"), "w").write(new_text)
    # case dict for the ORIGINAL datatype (what the test set asserts), with the new inputs
    case = dict(src_case)
    case["case_id"] = cid
    case["dtype"] = orig_dt
    case["phase"] = "5-mutation-mlir-followup"
    case["mutant_id"] = "M-DTYPE-01"
    case["mutant_dtype"] = new_dt
    case["inputs"] = {k: list(v) for k, v in op.items() if k != "index_dtype"}
    case["index_dtype"] = op.get("index_dtype", case.get("index_dtype"))
    case["status"] = "DESIGNED_MUTANT_FOLLOWUP"
    case.pop("chain", None)
    csrc, meta = GC.render_check_c(case)
    open(os.path.join(d, "check.c"), "w").write(csrc)
    case["out_shape"] = meta
    json.dump(case["inputs"], open(os.path.join(d, "inputs.json"), "w"), indent=1)
    json.dump(case, open(os.path.join(d, "case.json"), "w"), indent=1)
    return cid, d


def main():
    rows = [json.loads(l) for l in open(RESULTS)]
    cand = [r for r in rows if r["status"] == "EQUIVALENT_CANDIDATE" and r["family"] in ("reduce", "scatter")]
    print("MLIR-layer M-DTYPE-01: %d arithmetic mutants were indistinguishable on their first input" % len(cand))
    report = []
    index = []
    os.makedirs(os.path.join(OUT, "cases"), exist_ok=True)
    for r in cand:
        instr, a, b = r["instruction"], r["orig_dtype"], r["new_dtype"]
        hit = find_distinguishing(instr, a, b)
        if hit is None:
            report.append(dict(case_id=r["case_id"], instruction=instr, orig_dtype=a, new_dtype=b, search="ORACLE_CANNOT_DISTINGUISH", probes=400))
            continue
        op, prov, wa, wb = hit
        # start from the ORIGINAL Phase-2 case (historical MLIR, read-only): its descriptor is the original dtype's
        src_rel = next(m["source_dir"] for m in json.load(open(os.path.join(ROOT, "data", "mutant_mlir_dtype_manifest.json"))) if m["case_id"] == r["case_id"])
        src_case_dir = os.path.join(ROOT, "tests", "phase2", "cases", src_rel)
        cid, d = write_case(instr, a, src_case_dir, b, op, "f%d" % prov["seed"])
        index.append(dict(case_id=cid, rel_dir=cid, instruction=instr, dtype=a, index_dtype=op.get("index_dtype", "u32"), legality="LEGAL",
                          category="mutation_mlir_followup", status="DESIGNED_MUTANT_FOLLOWUP", mutant_of=r["case_id"]))
        report.append(dict(case_id=r["case_id"], instruction=instr, orig_dtype=a, new_dtype=b, search="ORACLE_CAN_DISTINGUISH",
                           followup_case=cid, probe=prov, oracle_orig_first_word="%08x" % wa[0][0], oracle_new_first_word="%08x" % wb[0][0],
                           n_diff_words=sum(1 for x, y in zip(wa, wb) for p, q in zip(x, y) if p != q)))
    json.dump(index, open(os.path.join(OUT, "case_index.json"), "w"), indent=1)
    json.dump(report, open(os.path.join(ROOT, "data", "mutant_mlir_dtype_followup_search.json"), "w"), indent=1)
    c = collections.Counter(x["search"] for x in report)
    print("  oracle can distinguish (follow-up real run): %d" % c["ORACLE_CAN_DISTINGUISH"])
    print("  oracle cannot distinguish on 400 probes (UNRESOLVED): %d" % c["ORACLE_CANNOT_DISTINGUISH"])
    for x in report:
        if x["search"] == "ORACLE_CANNOT_DISTINGUISH":
            print("     ", x["instruction"], x["orig_dtype"], "->", x["new_dtype"])
    print("wrote", os.path.relpath(OUT, ROOT), "and data/mutant_mlir_dtype_followup_search.json")


if __name__ == "__main__":
    main()
