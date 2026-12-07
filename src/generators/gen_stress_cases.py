#!/usr/bin/env python3
"""Phase 4 generator: stress-policy x datatype cases -> executable probe directory.

For every instruction and every SPEC_SUPPORTED datatype (Phase-1 matrix,
records/01_spec_and_dtype_review.md section 2) this builds one case per
applicable stress policy (src/generators/stress_policies.py):

  family   value policies                 extra dimension
  gather   policies_for("gather", dt)  x  the 5 index policies
  id       (no data input)                 the datatype itself  (dst sentinel only)
  shift    policies_for("shift", dt)   x  SHIFT_AMOUNTS (17 scalars, low-32-bit signed)
  zip      policies_for("zip", dt)     x  a second policy for ms2 (pairs)
  reduce   policies_for("reduce", dt)
  scatter  policies_for("scatter", dt) x  {index_repeated, index_random_legal}
           + scatter_collision_heavy (dst / values / indices triple)

Legality is derived from the spec layer (design_base.SPEC_SUPPORTED +
IDX_LEGAL), never asserted by hand.  The probe text (MLIR / check.c /
ownership helpers) is rendered by the Phase-2 functions in gen_cases.py --
imported, not copied, so the probe is byte-for-byte the Phase-1/2 template.
The only Phase-2 code reused is that template; the inputs come from the
Phase-4 policy library only.

Output layout (consumed unchanged by src/runner/run_phase2.py):
  <out>/cases/<group>/<case_id>/{case.json,input.with-ownership.mlir,check.c,inputs.json}
  <out>/case_index.json
  <out>/design_summary.json
"""
import argparse
import collections
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_base as B                                   # noqa: E402  (spec layer: OPS, SPEC_SUPPORTED, IDX_LEGAL)
import gen_cases as G                                     # noqa: E402  (probe template renderers)
import stress_policies as S                               # noqa: E402  (Phase-4 policies)

SENTINEL = 0xDEADBEEF
GROUP_OF = {"gather": "gather_id_shift", "id": "gather_id_shift", "shift": "gather_id_shift",
            "zip": "zip_unzip", "reduce": "reduction", "scatter": "scatter"}
INDEX_DTYPES = ("i32", "u32")
ORACLE_OF_FAM = {"gather": "EXACT_BITWISE", "id": "EXACT_BITWISE", "shift": "EXACT_BITWISE", "zip": "EXACT_BITWISE",
                 "reduce": "EXACT_BITWISE", "scatter": "EXACT_BITWISE"}

SPEC_TEXT = {
    "gather": "Ztt §6.25/6.107: D[i,j] = A[i, idx[i,j]] (col) / A[idx[i,j], j] (row); effective index = low log2(N) bits of the "
              "low-32-bit U32 raw value, higher bits ignored; pure element move (bit-for-bit); md fully overwritten",
    "id": "Ztt §6.26/6.108: D[i,j] = j (col id) / i (row id), zero-based indices exactly representable; md fully overwritten",
    "shift": "Ztt §6.27/6.109: c = low 32 bits of rs1 as signed two's complement; D[i,j] = A[i, j+c] (col) / A[i+c, j] (row) "
             "when the source coordinate is in range, else zero(Md[md]) (all-zero bits); no wrap; md fully overwritten",
    "zip": "Ztt §6.28–6.29/6.110–6.111: ms1 / ms2 = interleaved (zip) or de-interleaved (unzip) halves of (A, B); every element "
           "copied bit-for-bit in the common datatype representation (NaN payloads and signed zeros preserved)",
    "reduce": "Ztt §6.100–6.105: per-line reduction broadcast to every element of the line. add: integer ascending fold mod 2^32; "
              "FP implementation-defined association tree, every node rounded to Md[md] (oracle: membership in the 5-tree set). "
              "max/min: NaN -> canonical quiet NaN, -0/+0 tie -> +0 / -0",
    "scatter": "Ztt §6.113–6.116: D[i, idx[i,j]] (col) / D[idx[i,j], j] (row) += A[i,j] (scatadd) or = max(D, A[i,j]) (scatmax); "
               "ascending row-major order, first contribution reads pre-instruction md, later ones read the staged result; "
               "FP addition rounded to Md[md] per step; md elsewhere unchanged",
}


class Design:
    def __init__(self):
        self.cases = []
        self._ids = set()

    def add(self, op, suffix, inputs, *, dtype, index_dtype=None, shift=None, policy="", policy2="", index_policy="",
            seed=None, legality="LEGAL", note=""):
        fam = B.OPS[op]["fam"]
        cid = "R7P4-%s-%s" % (op.replace(".", "_"), suffix)
        if cid in self._ids:
            raise ValueError("duplicate case_id %s" % cid)
        self._ids.add(cid)
        idx_ok = fam not in ("gather", "scatter") or index_dtype in B.IDX_LEGAL
        spec_legal = dtype in B.SPEC_SUPPORTED[fam] and idx_ok
        if spec_legal != (legality == "LEGAL"):
            raise ValueError("%s: legality %s disagrees with the spec layer (%s x %s)" % (cid, legality, op, dtype))
        oracle = ORACLE_OF_FAM[fam]
        if fam == "reduce" and "add" in op and dtype in ("f16", "bf16", "f32"):
            oracle = "FP_ASSOC_SET"          # same comparison class as Phase 3 (docs/oracle_policy.md)
        c = dict(
            case_id=cid, instruction=op, phase=4, spec_section="§" + B.OPS[op]["sec"] + " (p.%d)" % B.OPS[op]["page"],
            dtype=dtype, index_dtype=index_dtype or "n/a", shape="4x4 (N=4)", layout="row-major logical square" +
            ("; packed x2 (16-bit elements)" if dtype in ("f16", "bf16") else ""),
            input_generation_policy="stress-policy: %s%s%s" % (policy, (" + " + policy2) if policy2 else "",
                                                              (" / index: " + index_policy) if index_policy else ""),
            stress_policy=policy, stress_policy2=policy2, index_policy=index_policy, seed=seed, boundary_category=policy,
            expected_behavior=SPEC_TEXT[fam], oracle_method=oracle, legality=legality, priority="P2", status="DESIGNED",
            family=fam, inputs={k: list(v) for k, v in inputs.items()}, shift=shift, chain=[], note=note,
            category="stress", negative=False, coverpoints=[],
        )
        self.cases.append(c)
        return c


def _rng(*keys):
    """Deterministic seed from (op, dtype, policy...) -- stable across runs, recorded in case.json."""
    h = 0
    for k in keys:
        h = (h * 1000003 + sum((i + 1) * ord(ch) for i, ch in enumerate(str(k)))) & 0x7fffffff
    return h


def build_gather(D, op):
    """Every value policy x every index policy with Int32 indices; Uint32 indices only with the
    one index policy whose raw bits differ between the two index dtypes (index_random_legal:
    bit 31 may be set, i32 view negative / u32 view large -- same effective index)."""
    fam = "gather"
    for dt in sorted(B.SPEC_SUPPORTED[fam]):
        for pol in S.policies_for(fam, dt):
            for ipol in S.INDEX_POLICIES:
                idts = INDEX_DTYPES if ipol == "index_random_legal" else ("i32",)
                for idt in idts:
                    seed = _rng(op, dt, pol, ipol, idt)
                    rng = random.Random(seed)
                    src = S.pack(dt, S.VALUE_POLICIES[pol](dt, rng))
                    idx = S.pack("i32", S.INDEX_POLICIES[ipol](rng))
                    D.add(op, "%s.%s.%s.idxdt_%s" % (dt, pol, ipol, idt), {"dst": [SENTINEL] * 16, "src": src, "indices": idx},
                          dtype=dt, index_dtype=idt, policy=pol, index_policy=ipol, seed=seed)


def build_id(D, op):
    for dt in sorted(B.SPEC_SUPPORTED["id"]):
        seed = _rng(op, dt, "id")
        D.add(op, "%s.sentinel" % dt, {"dst": [SENTINEL] * 16}, dtype=dt, policy="id_sentinel", seed=seed,
              note="id has no data input: the stress dimension is the destination dtype")


# the shift amount is a scalar with ONE semantic (low 32 bits signed); it is swept completely
# against an identifiable ramp, and every value policy sees three representative amounts
SHIFT_FULL_WITH = "structured_ramp"
SHIFT_REPRESENTATIVE = ("zero", "min_nonzero", "out")


def build_shift(D, op):
    fam = "shift"
    for dt in sorted(B.SPEC_SUPPORTED[fam]):
        pols = S.policies_for(fam, dt)
        # (1) all 17 amounts x the identifiable ramp
        for s, tag in S.SHIFT_AMOUNTS:
            seed = _rng(op, dt, SHIFT_FULL_WITH, tag)
            rng = random.Random(seed)
            src = S.pack(dt, S.VALUE_POLICIES[SHIFT_FULL_WITH](dt, rng))
            D.add(op, "%s.%s.s_%s" % (dt, SHIFT_FULL_WITH, tag), {"dst": [SENTINEL] * 16, "src": src}, dtype=dt, shift=s,
                  policy=SHIFT_FULL_WITH, seed=seed, note="rs1 = %d (0x%x); c = low32 signed = %d" % (s, s & 0xffffffffffffffff, S.shift_low32(s)))
        # (2) every value policy x three representative amounts
        for pol in pols:
            if pol == SHIFT_FULL_WITH:
                continue
            for s, tag in S.SHIFT_AMOUNTS:
                if tag not in SHIFT_REPRESENTATIVE:
                    continue
                seed = _rng(op, dt, pol, tag)
                rng = random.Random(seed)
                src = S.pack(dt, S.VALUE_POLICIES[pol](dt, rng))
                D.add(op, "%s.%s.s_%s" % (dt, pol, tag), {"dst": [SENTINEL] * 16, "src": src}, dtype=dt, shift=s, policy=pol,
                      seed=seed, note="rs1 = %d (0x%x); c = low32 signed = %d" % (s, s & 0xffffffffffffffff, S.shift_low32(s)))


def build_zip(D, op):
    """(A, B) pairs: every value policy appears as ms1 at least once, paired with the next policy
    as ms2 (so both halves carry distinguishable content), plus each policy with itself."""
    fam = "zip"
    for dt in sorted(B.SPEC_SUPPORTED[fam]):
        pols = S.policies_for(fam, dt)
        for i, a in enumerate(pols):
            b = pols[(i + 1) % len(pols)]
            seed = _rng(op, dt, a, b)
            rng = random.Random(seed)
            A = S.pack(dt, S.VALUE_POLICIES[a](dt, rng))
            Bq = S.pack(dt, S.VALUE_POLICIES[b](dt, rng))
            D.add(op, "%s.%s__%s" % (dt, a, b), {"dst0": A, "dst1": Bq}, dtype=dt, policy=a, policy2=b, seed=seed)
        a = "structured_ramp"
        seed = _rng(op, dt, a, a)
        rng = random.Random(seed)
        A = S.pack(dt, S.VALUE_POLICIES[a](dt, rng))
        D.add(op, "%s.%s__same" % (dt, a), {"dst0": A, "dst1": list(A)}, dtype=dt, policy=a, policy2=a, seed=seed,
              note="identical inputs: ms1 = first halves, ms2 = second halves (outputs differ; D-045)")


def build_reduce(D, op):
    fam = "reduce"
    for dt in sorted(B.SPEC_SUPPORTED[fam]):
        for pol in S.policies_for(fam, dt):
            seed = _rng(op, dt, pol)
            rng = random.Random(seed)
            src = S.pack(dt, S.VALUE_POLICIES[pol](dt, rng))
            D.add(op, "%s.%s" % (dt, pol), {"dst": [SENTINEL] * 16, "src": src}, dtype=dt, policy=pol, seed=seed)


def build_scatter(D, op):
    """dst = uniform non-zero constant (so every write is visible), values = every value policy;
    index: index_repeated (collisions, spec-defined ascending order) and index_random_legal
    (ignorable high bits, random collisions); Uint32 indices only with index_random_legal."""
    fam = "scatter"
    for dt in sorted(B.SPEC_SUPPORTED[fam]):
        for pol in S.policies_for(fam, dt):
            for ipol in ("index_repeated", "index_random_legal"):
                idts = INDEX_DTYPES if ipol == "index_random_legal" else ("i32",)
                for idt in idts:
                    seed = _rng(op, dt, pol, ipol, idt)
                    rng = random.Random(seed)
                    dst = S.pack(dt, S.VALUE_POLICIES["uniform_constant"](dt, rng))
                    vals = S.pack(dt, S.VALUE_POLICIES[pol](dt, rng))
                    idx = S.pack("i32", S.INDEX_POLICIES[ipol](rng))
                    D.add(op, "%s.val_%s.%s.idxdt_%s" % (dt, pol, ipol, idt), {"dst": dst, "values": vals, "indices": idx},
                          dtype=dt, index_dtype=idt, policy=pol, index_policy=ipol, seed=seed)
        seed = _rng(op, dt, "collision_heavy")
        rng = random.Random(seed)
        dst, vals, idx = S.SCATTER_POLICIES["scatter_collision_heavy"](dt, rng)
        D.add(op, "%s.scatter_collision_heavy" % dt, {"dst": S.pack(dt, dst), "values": S.pack(dt, vals), "indices": S.pack("i32", idx)},
              dtype=dt, index_dtype="i32", policy="scatter_collision_heavy", seed=seed)


BUILDERS = {"gather": build_gather, "id": build_id, "shift": build_shift, "zip": build_zip, "reduce": build_reduce, "scatter": build_scatter}


def build_all():
    D = Design()
    for op in B.OPS:
        BUILDERS[B.OPS[op]["fam"]](D, op)
    return D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="comma-separated case_ids")
    a = ap.parse_args()
    D = build_all()
    cases = [c for c in D.cases if not a.only or c["case_id"] in a.only.split(",")]
    if a.only and len(cases) != len(a.only.split(",")):
        raise SystemExit("unknown case id in --only")
    root = os.path.join(a.out, "cases")
    os.makedirs(root, exist_ok=True)
    index = []
    for c in cases:
        rel = os.path.join(GROUP_OF[c["family"]], c["case_id"])
        d = os.path.join(root, rel)
        os.makedirs(d, exist_ok=True)
        mlir = G.render_mlir(c)
        assert mlir.rstrip().endswith("}")
        open(os.path.join(d, "input.with-ownership.mlir"), "w").write(mlir.rstrip()[:-1] + G.OWNERSHIP_MLIR)
        csrc, meta = G.render_check_c(c)
        open(os.path.join(d, "check.c"), "w").write(csrc)
        c["out_shape"] = meta
        json.dump(c, open(os.path.join(d, "case.json"), "w"), indent=1, default=str)
        json.dump({r: list(w) for r, w in c["inputs"].items()}, open(os.path.join(d, "inputs.json"), "w"))
        index.append(dict(case_id=c["case_id"], rel_dir=rel, instruction=c["instruction"], dtype=c["dtype"], index_dtype=c["index_dtype"],
                          legality=c["legality"], category=c["category"], status=c["status"]))
    json.dump(index, open(os.path.join(a.out, "case_index.json"), "w"), indent=1)
    # design summary: every (instruction, dtype) cell and the policies that hit it
    cell = collections.defaultdict(lambda: collections.Counter())
    for c in cases:
        cell[(c["instruction"], c["dtype"])][c["stress_policy"]] += 1
    summary = dict(
        n_cases=len(cases),
        per_family=dict(collections.Counter(c["family"] for c in cases)),
        per_dtype=dict(collections.Counter(c["dtype"] for c in cases)),
        per_instruction={op: dict(collections.Counter(c["dtype"] for c in cases if c["instruction"] == op)) for op in B.OPS},
        policies_per_cell={"%s|%s" % k: dict(v) for k, v in sorted(cell.items())},
        not_generated_reasons={"%s|%s" % (op, dt): ("SPEC_UNSUPPORTED" if dt not in B.SPEC_SUPPORTED[B.OPS[op]["fam"]] else "n/a")
                               for op in B.OPS for dt in ("i32", "u32", "f16", "bf16", "f32")},
        index_policies=sorted(S.INDEX_POLICIES), shift_amounts=[s for s, _ in S.SHIFT_AMOUNTS],
        spec_supported={fam: sorted(v) for fam, v in B.SPEC_SUPPORTED.items()},
    )
    json.dump(summary, open(os.path.join(a.out, "design_summary.json"), "w"), indent=1)
    print("wrote %d case dirs to %s" % (len(cases), root))
    print("per family:", dict(summary["per_family"]))
    print("per dtype :", dict(summary["per_dtype"]))


if __name__ == "__main__":
    main()
