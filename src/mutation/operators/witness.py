#!/usr/bin/env python3
"""Phase 5 — non-equivalence gate (task spec §5.2 item 5, §8 stop condition).

For every (operator x instruction x datatype) the gate searches a WITNESS: a
concrete legal input on which the mutant's output differs from the independent
oracle's output.  The witness is constructive proof that the mutant is a
non-equivalent fault on that datatype; it is recorded in the manifest (input
hash + first differing element).  A triple without a witness is reported
UNRESOLVED and never enters the mutation-score denominator.

Search order (deterministic):
  1. directed probes: ramp / identity-index / sentinel inputs that expose the
     operator's own definition (e.g. index off-by-one on an identity index);
  2. random probes (seeded) with the Phase-4 stress policies as sources;
  3. the real Phase-2 / Phase-4 gem5 inputs are NOT used here (they are the
     test set; using them for the gate would make the gate and the score the
     same evidence).
"""
import hashlib
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "reference"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "generators"))
sys.path.insert(0, HERE)
import ame_model as M          # noqa: E402
import design_base as B        # noqa: E402  (SPEC_SUPPORTED per family)
import stress_policies as S    # noqa: E402
import catalog as C            # noqa: E402
import mutant_model as MM      # noqa: E402

N = M.N
SENTINEL = 0xDEADBEEF
DTYPES = ("i32", "u32", "f16", "bf16", "f32")


def _ramp(dt):
    return S.pack(dt, S.ramp_values(dt))


def build_operands(instr, dt, *, src=None, dst=None, idx=None, shift=None, second=None):
    fam = B.OPS[instr]["fam"]
    op = {}
    if fam == "gather":
        op = {"dst": [SENTINEL] * 16, "src": src, "indices": idx}
    elif fam == "shift":
        op = {"dst": [SENTINEL] * 16, "src": src}
    elif fam == "id":
        op = {"dst": [SENTINEL] * 16}
    elif fam == "zip":
        op = {"dst0": src, "dst1": second}
    elif fam == "reduce":
        op = {"dst": [SENTINEL] * 16, "src": src}
    elif fam == "scatter":
        op = {"dst": dst, "values": src, "indices": idx}
    return op


def first_diff(a, b):
    """First differing (output index, element index) between two output lists; None if equal."""
    for k, (x, y) in enumerate(zip(a, b)):
        for e, (p, q) in enumerate(zip(x, y)):
            if p != q:
                return (k, e, p, q)
    if len(a) != len(b):
        return (len(b), 0, None, None)
    return None


def violates_contract(instr, dt, oracle, mutant):
    """Does the mutant's OUTPUT violate the ORACLE CONTRACT?
    Non-FP-add: any differing element.  FP reduce-add (contract = per-line set membership):
    some line of the mutant's output is outside the oracle's set for that line."""
    if instr in ("mreduceadd.col", "mreduceadd.row") and M.F.is_fp(dt):
        direction = instr.split(".")[1]
        # ame_model.evaluate / evaluate_mutant return ELEMENT patterns (packed dtypes: 2 logical
        # squares of N*N 16-bit elements in outputs[0]); oracle lines: one list per logical square
        elems = mutant["outputs"][0]
        n_sq = len(oracle["lines"])
        per = N * N
        assert len(elems) == n_sq * per, (len(elems), n_sq)
        for s in range(n_sq):
            sq = elems[s * per:(s + 1) * per]
            for l in range(N):
                vals = [sq[k * N + l] for k in range(N)] if direction == "col" else [sq[l * N + k] for k in range(N)]
                acc = oracle["lines"][s][l]
                if any(v not in acc for v in vals):
                    return True
        return False
    return first_diff(oracle["outputs"], mutant["outputs"]) is not None


def directed_inputs(instr, dt, rng):
    """Yield (shift, src, dst, idx, second) probes that expose each operator's own definition.
    For the shift family ONLY rs1 probes are produced (a shift instruction has no index operand
    and needs an rs1 value); for the other families the rs1 field is absent."""
    fam = B.OPS[instr]["fam"]
    ident = [j for i in range(N) for j in range(N)]
    identT = [i for i in range(N) for j in range(N)]
    ramp = _ramp(dt)
    vals = list(S.VALUE_POLICIES)
    probes = []
    if fam == "shift":
        # all 17 amounts with a ramp, then every value policy with a few amounts
        for s, _tag in S.SHIFT_AMOUNTS:
            probes.append(dict(src=ramp, dst=[1] * 16, idx=ident, second=ramp, shift=s))
        for pol in vals:
            if pol in S._FP_ONLY and dt in S.INT_DTYPES or pol in S._SIGNED_ONLY and dt == "u32":
                continue
            src = S.pack(dt, S.VALUE_POLICIES[pol](dt, random.Random(7)))
            for s in (1, -1, 2, -2, 4, -5, 0):
                probes.append(dict(src=src, dst=[1] * 16, idx=ident, second=ramp, shift=s))
        for seed in range(40):
            probes.append(dict(src=S.pack(dt, S.VALUE_POLICIES["dense_nonzero"](dt, random.Random(seed))), dst=[1] * 16, idx=ident, second=ramp,
                               shift=random.Random(seed).choice([s for s, _ in S.SHIFT_AMOUNTS])))
        return probes
    # 1. ramp source, identity index
    probes.append(dict(src=ramp, dst=[1] * 16, idx=ident, second=_ramp(dt)))
    # 2. ramp source, transposed-identity index
    probes.append(dict(src=ramp, dst=[1] * 16, idx=identT, second=ramp))
    # 3.. every stress policy as source with identity index / constant dst
    for pol in vals:
        if pol in S._FP_ONLY and dt in S.INT_DTYPES:
            continue
        if pol in S._SIGNED_ONLY and dt == "u32":
            continue
        probes.append(dict(src=S.pack(dt, S.VALUE_POLICIES[pol](dt, random.Random(7))), dst=[3] * 16, idx=ident,
                           second=S.pack(dt, S.VALUE_POLICIES[pol](dt, random.Random(11)))))
    # random index matrices from the Phase-4 index policies
    for ip in S.INDEX_POLICIES:
        for seed in range(4):
            probes.append(dict(src=ramp, dst=[1] * 16, idx=S.INDEX_POLICIES[ip](random.Random(seed)), second=ramp))
    # random fills
    for seed in range(40):
        probes.append(dict(src=S.pack(dt, S.VALUE_POLICIES["dense_nonzero"](dt, random.Random(seed))), dst=S.pack(dt, S.VALUE_POLICIES["uniform_constant"](dt, random.Random(seed))),
                           idx=S.INDEX_POLICIES["index_random_legal"](random.Random(seed)), second=S.pack(dt, S.VALUE_POLICIES["dense_nonzero"](dt, random.Random(seed + 1000)))))
    return probes


def find_witness(mutant_id, instr, dt, max_probes=400):
    """Return the first witness dict or None."""
    if not MM.mutant_applies(mutant_id, instr):
        return None
    fam = B.OPS[instr]["fam"]
    tried = 0
    for k, pr in enumerate(directed_inputs(instr, dt, random.Random(0))):
        if tried >= max_probes:
            break
        if fam == "shift" and pr.get("shift") is None:
            continue                               # a shift instruction needs an rs1 value
        case = {"shift": pr.get("shift")}
        if not C.BY_ID[mutant_id]["legality"](instr, case):
            continue
        tried += 1
        op = build_operands(instr, dt, src=pr["src"], dst=pr.get("dst"), idx=pr.get("idx"), shift=pr.get("shift"), second=pr.get("second"))
        o = M.evaluate(instr, dt, op, shift=pr.get("shift"))
        try:
            m = MM.evaluate_mutant(mutant_id, instr, dt, op, shift=pr.get("shift"))
        except Exception as ex:               # noqa: BLE001  (an operator that cannot be built = no witness)
            return {"status": "UNRESOLVED", "reason": "mutant raised: %s" % ex}
        if violates_contract(instr, dt, o, m):
            d = first_diff(o["outputs"], m["outputs"])
            return {"status": "HAS_WITNESS", "probe": k, "shift": pr.get("shift"), "first_diff": d,
                    "inputs_sha256": hashlib.sha256(json.dumps({k2: v for k2, v in op.items() if k2 != "index_dtype"}, sort_keys=True).encode()).hexdigest(),
                    "oracle_out_sha256": hashlib.sha256(json.dumps(o["outputs"]).encode()).hexdigest(),
                    "mutant_out_sha256": hashlib.sha256(json.dumps(m["outputs"]).encode()).hexdigest()}
    return None


def gate_report():
    rows = []
    for o in C.CATALOG:
        for instr in o["applies_to"]:
            for dt in sorted(B.SPEC_SUPPORTED[B.OPS[instr]["fam"]]):
                w = find_witness(o["id"], instr, dt)
                rows.append(dict(mutant_id=o["id"], instruction=instr, dtype=dt,
                                 status=(w["status"] if w else "UNRESOLVED"), witness=w))
    return rows


if __name__ == "__main__":
    C.check_catalog()
    MM.check_impl()
    rows = gate_report()
    n_ok = sum(1 for r in rows if r["status"] == "HAS_WITNESS")
    print("non-equivalence gate: %d (operator, instruction, dtype) triples, %d with witness, %d UNRESOLVED" % (len(rows), n_ok, len(rows) - n_ok))
    for r in rows:
        if r["status"] != "HAS_WITNESS":
            print("   UNRESOLVED:", r["mutant_id"], r["instruction"], r["dtype"], (r["witness"] or {}).get("reason", "no differing probe found"))
    out = os.path.join(HERE, "..", "..", "..", "data", "mutant_witnesses.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(rows, open(out, "w"), indent=1)
    print("wrote", os.path.relpath(out))
