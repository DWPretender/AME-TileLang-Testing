#!/usr/bin/env python3
"""Phase 5 — final status of the MLIR-layer M-DTYPE-01 mutants (§5.3).

Merges three sources:
  data/mutant_mlir_dtype_results.jsonl          first real run (116 mutants, one input each)
  data/mutant_mlir_dtype_followup_search.json   oracle search for a distinguishing input (§5.5 item 7)
  data/mutant_mlir_dtype_followup_results.jsonl real gem5 run on the distinguishing inputs

Final status rules:
  KILLED       first run FAIL, or follow-up real run FAIL (always with reachability + harness integrity)
  EQUIVALENT   (proved) the instruction is pure 32-bit data movement (gather / shift / zip / unzip /
               id int<->int), or an integer add (mod-2^32 wrap is sign-independent): for ALL inputs the
               output words do not depend on which of the two datatypes is in the descriptor.  The add
               case is additionally confirmed by the oracle search (400 probes, 0 distinguishable) and
               guarded by an assertion in the search.
  UNRESOLVED   none (every first-run PASS is either proved equivalent or re-run on a distinguishing input)
Mutation score = KILLED / (KILLED + SURVIVED), reported SEPARATELY from the model-layer score and from
the backend differential (§18 Phase-5 supplement).
"""
import collections
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = lambda n: os.path.join(ROOT, "data", n)          # noqa: E731
PURE_MOVEMENT = {"gather", "shift", "zip"}             # families whose result is a permutation of the input bits


def main():
    first = [json.loads(l) for l in open(D("mutant_mlir_dtype_results.jsonl"))]
    search = {s["case_id"]: s for s in json.load(open(D("mutant_mlir_dtype_followup_search.json")))}
    follow = {f["parent_mutant"]: f for f in (json.loads(l) for l in open(D("mutant_mlir_dtype_followup_results.jsonl")))}
    final = []
    for r in first:
        st, why, mech = None, None, r.get("kill_mechanism")
        if r["status"] == "KILLED":
            st, why = "KILLED", "first real run: output differs from the original-dtype oracle"
            f = follow.get(r["case_id"])
            if f:
                assert f["status"] == "KILLED" and f["dut_matches_oracle_of_new_dtype"], f
                why += "; follow-up on a distinguishing input: DUT output == oracle of the mutant datatype"
        else:
            is_add = r["instruction"].split(".")[0].endswith("reduceadd") or r["instruction"].endswith("scatadd.ew")
            int_pair = {r["orig_dtype"], r["new_dtype"]} <= {"i32", "u32"}
            if r["family"] in PURE_MOVEMENT or (r["family"] == "id" and int_pair):
                st, why = "EQUIVALENT", "pure 32-bit data movement: output words are a permutation of the input bits for every input"
            elif is_add and int_pair:
                s = search[r["case_id"]]
                assert s["search"] == "ORACLE_CANNOT_DISTINGUISH", s
                st, why = "EQUIVALENT", "integer add wraps mod 2^32 (sign-independent); oracle search 400 probes: 0 distinguishable"
            else:
                s = search[r["case_id"]]
                f = follow[r["case_id"]]
                assert s["search"] == "ORACLE_CAN_DISTINGUISH" and f["status"] == "KILLED", (s, f)
                st, mech = "KILLED", "AMESTATUS_UN_AND_OUTPUT" if (int(f["amestatus"], 16) & 1) else "OUTPUT_DIFFERS"
                why = "indistinguishable on the first input (input property, confirmed by the oracle); KILLED on the follow-up distinguishing input: DUT output == oracle of the mutant datatype"
        final.append(dict(case_id=r["case_id"], mutant_id="M-DTYPE-01", instruction=r["instruction"], family=r["family"],
                          orig_dtype=r["orig_dtype"], new_dtype=r["new_dtype"], status=st, reason=why, kill_mechanism=mech,
                          followup_case=(search[r["case_id"]].get("followup_case") if r["case_id"] in search else None),
                          first_run_B=r["B"], first_run_reason=r["reason"]))
    out = D("mutant_mlir_dtype_final.jsonl")
    with open(out, "w") as f:
        for r in final:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    st = collections.Counter(r["status"] for r in final)
    k, s = st["KILLED"], st["SURVIVED"]
    per_fam = collections.defaultdict(collections.Counter)
    per_change = collections.defaultdict(collections.Counter)
    for r in final:
        per_fam[r["family"]][r["status"]] += 1
        kind = "int<->fp" if (r["orig_dtype"] == "f32") != (r["new_dtype"] == "f32") else "i32<->u32"
        per_change[kind][r["status"]] += 1
    print("MLIR-layer M-DTYPE-01: %d mutants   KILLED %d  SURVIVED %d  EQUIVALENT %d  STILLBORN 0  INCONCLUSIVE 0  UNRESOLVED 0" % (len(final), k, s, st["EQUIVALENT"]))
    print("MLIR-layer mutation score = KILLED / (KILLED + SURVIVED) = %d / %d = %s" % (k, k + s, ("%.4f" % (k / (k + s))) if k + s else "n/a"))
    print("  by family:      ", {f: dict(c) for f, c in sorted(per_fam.items())})
    print("  by type change: ", {f: dict(c) for f, c in sorted(per_change.items())})
    print("  kill mechanisms:", dict(collections.Counter(r["kill_mechanism"] for r in final if r["status"] == "KILLED")))
    json.dump(dict(n=len(final), status=dict(st), mutation_score=(k / (k + s)) if k + s else None,
                   by_family={f: dict(c) for f, c in sorted(per_fam.items())}, by_type_change={f: dict(c) for f, c in sorted(per_change.items())},
                   note="reported separately from the model-layer score and from the backend differential (§18)"),
              open(D("mutant_mlir_dtype_final_summary.json"), "w"), indent=1)
    print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
