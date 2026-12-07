#!/usr/bin/env python3
"""Phase 5 — MLIR-layer mutant M-DTYPE-01 (task spec §5.1 "mutant MLIR copy").

The model-layer mutants cannot express a wrong type descriptor (the semantic
model is type-correct by construction).  M-DTYPE-01 is therefore built at the
MLIR layer: a COPY of an already-executed Phase-2 case whose data-descriptor
immediate (`ame.msettyp` operand) is replaced by another legal descriptor.
The element type of the MLIR value, the instruction, the check harness and the
input bytes are left untouched -- exactly a wrong type field in the matrix
register.  Nothing of the backend, the dialect, the harness or the historical
case is modified; the mutants live under tests/mutation/mlir_dtype/.

Layout produced (what src/runner/run_phase2.py consumes):
  tests/mutation/mlir_dtype/case_index.json
  tests/mutation/mlir_dtype/cases/<family>/<case_id>/{case.json, input.with-ownership.mlir, check.c, inputs.json, mutant.diff, mutant.json}

For every mutant the pre-image hash, the post-image hash and the unified diff
are recorded (§5.5 items 2-3).
"""
import difflib
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))          # src/mutation -> repo root
sys.path.insert(0, os.path.join(ROOT, "src", "generators"))
import design_base as B        # noqa: E402  (descriptor table, read-only)

P2_CASES = os.path.join(ROOT, "tests", "phase2")
OUT = os.path.join(ROOT, "tests", "mutation", "mlir_dtype")
DESC_LINE = re.compile(r"^(?P<indent>\s*)%(?P<name>desc|xdesc) = arith\.constant (?P<val>\d+) : i64\s*//\s*(?P<comment>.*)$")

# mutation table: original dtype -> [(new dtype, why)]
TARGETS = {
    "i32": ["u32", "f32"],
    "u32": ["i32", "f32"],
    "f32": ["i32", "u32"],
}
# one representative Phase-2 case per instruction, chosen for DISCRIMINATING inputs:
# all_zero makes every 32-bit datatype coincide (0 is 0 in int and in float), so the
# arithmetic families and the data-movement families all use a random / mixed pattern.
REPRESENTATIVE = {
    "gather": "random1",
    "scatter": "idx_identity.dst_mixed_sign",
    "shift": "s_1",
    "id": "sentinel",
    "zip": "random1",
    "unzip": "random1",
    "reduce": "random1",
}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def mutate_mlir(text, old_dt, new_dt):
    """Replace the DATA descriptor immediate (not the index descriptor).  Returns (new_text, n_replacements)."""
    old_val = str(B.DTYPES[old_dt]["desc"])
    new_val = str(B.DTYPES[new_dt]["desc"])
    lines = text.split("\n")
    out, n = [], 0
    for ln in lines:
        m = DESC_LINE.match(ln)
        if m and m.group("name") == "desc" and m.group("val") == old_val:
            comment = B.DTYPES[new_dt]["spec"] + " 0x%08x" % B.DTYPES[new_dt]["desc"]
            out.append("%s%%desc = arith.constant %s : i64  // %s" % (m.group("indent"), new_val, comment))
            n += 1
        else:
            out.append(ln)
    return "\n".join(out), n


def build():
    index = json.load(open(os.path.join(P2_CASES, "case_index.json")))
    by_key = {}
    for e in index:
        if e["legality"] != "LEGAL" or e["dtype"] not in TARGETS:
            continue
        key = (e["instruction"], e["dtype"])
        want = "." + REPRESENTATIVE[B.OPS[e["instruction"]]["fam"]]
        if e["case_id"].endswith(want):
            if key in by_key:
                raise SystemExit("ambiguous representative for %s: %s" % (key, e["case_id"]))
            by_key[key] = e
    all_keys = {(e["instruction"], e["dtype"]) for e in index if e["legality"] == "LEGAL" and e["dtype"] in TARGETS}
    missing = sorted(all_keys - set(by_key))
    assert not missing, "no representative case for: %s" % missing
    if os.path.exists(OUT):
        print("refusing to overwrite existing mutant tree:", OUT)
        return 2
    os.makedirs(os.path.join(OUT, "cases"))
    new_index, manifest = [], []
    for (instr, dt), e in sorted(by_key.items()):
        src_dir = os.path.join(P2_CASES, "cases", e["rel_dir"])
        mlir_path = os.path.join(src_dir, "input.with-ownership.mlir")
        text = open(mlir_path).read()
        for new_dt in TARGETS[dt]:
            new_text, n = mutate_mlir(text, dt, new_dt)
            if n == 0:
                manifest.append(dict(case_id=None, instruction=instr, dtype=dt, new_dtype=new_dt, status="NOT_BUILT",
                                     reason="no data descriptor line matched in %s" % mlir_path))
                continue
            mcid = "R7M-DTYPE01-%s-%s_to_%s" % (instr.replace(".", "_"), dt, new_dt)
            fam_dir = "fam_" + B.OPS[instr]["fam"]
            dst_dir = os.path.join(OUT, "cases", fam_dir, mcid)
            os.makedirs(dst_dir)
            for fn in ("check.c", "inputs.json"):
                open(os.path.join(dst_dir, fn), "wb").write(open(os.path.join(src_dir, fn), "rb").read())
            open(os.path.join(dst_dir, "input.with-ownership.mlir"), "w").write(new_text)
            case = json.load(open(os.path.join(src_dir, "case.json")))
            case["case_id"] = mcid
            case["phase"] = "5-mutation-mlir"
            case["mutant_of"] = e["case_id"]
            case["mutant_id"] = "M-DTYPE-01"
            case["mutant_change"] = "data descriptor %s (0x%08x) -> %s (0x%08x); instruction / element type / harness / inputs unchanged" % (
                dt, B.DTYPES[dt]["desc"], new_dt, B.DTYPES[new_dt]["desc"])
            case["status"] = "DESIGNED_MUTANT"
            json.dump(case, open(os.path.join(dst_dir, "case.json"), "w"), indent=1)
            diff = "\n".join(difflib.unified_diff(text.split("\n"), new_text.split("\n"),
                                                  fromfile=e["rel_dir"] + "/input.with-ownership.mlir", tofile="cases/%s/%s/input.with-ownership.mlir" % (fam_dir, mcid), lineterm=""))
            open(os.path.join(dst_dir, "mutant.diff"), "w").write(diff + "\n")
            rec = dict(case_id=mcid, mutant_id="M-DTYPE-01", instruction=instr, source_case=e["case_id"], source_dir=e["rel_dir"],
                       orig_dtype=dt, new_dtype=new_dt, orig_desc="0x%08x" % B.DTYPES[dt]["desc"], new_desc="0x%08x" % B.DTYPES[new_dt]["desc"],
                       n_descriptor_lines_replaced=n,
                       pre=dict(path=os.path.relpath(mlir_path, ROOT), sha256=sha(mlir_path)),
                       post=dict(path=os.path.relpath(os.path.join(dst_dir, "input.with-ownership.mlir"), ROOT), sha256=sha(os.path.join(dst_dir, "input.with-ownership.mlir"))),
                       diff_sha256=sha(os.path.join(dst_dir, "mutant.diff")),
                       harness=dict(check_c_sha256=sha(os.path.join(dst_dir, "check.c")), inputs_json_sha256=sha(os.path.join(dst_dir, "inputs.json")),
                                     identical_to_source=sha(os.path.join(dst_dir, "check.c")) == sha(os.path.join(src_dir, "check.c"))
                                     and sha(os.path.join(dst_dir, "inputs.json")) == sha(os.path.join(src_dir, "inputs.json"))),
                       status="BUILT")
            json.dump(rec, open(os.path.join(dst_dir, "mutant.json"), "w"), indent=1)
            manifest.append(rec)
            new_index.append(dict(case_id=mcid, rel_dir="%s/%s" % (fam_dir, mcid), instruction=instr, dtype=new_dt, index_dtype=e.get("index_dtype"),
                                  legality="LEGAL", category="mutation_mlir", status="DESIGNED_MUTANT", mutant_of=e["case_id"]))
    json.dump(new_index, open(os.path.join(OUT, "case_index.json"), "w"), indent=1)
    json.dump(manifest, open(os.path.join(ROOT, "data", "mutant_mlir_dtype_manifest.json"), "w"), indent=1)
    n_built = sum(1 for m in manifest if m["status"] == "BUILT")
    print("M-DTYPE-01 MLIR mutants: %d built, %d not built -> %s" % (n_built, len(manifest) - n_built, os.path.relpath(OUT, ROOT)))
    fams = sorted({B.OPS[m["instruction"]]["fam"] for m in manifest if m["status"] == "BUILT"})
    print("instruction families covered: %d  %s" % (len(fams), fams))
    bad = [m for m in manifest if m["status"] == "BUILT" and not m["harness"]["identical_to_source"]]
    assert not bad, "harness differs from the source case: %s" % [b["case_id"] for b in bad]
    return 0


if __name__ == "__main__":
    sys.exit(build())
