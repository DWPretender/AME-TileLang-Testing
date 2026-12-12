#!/usr/bin/env python3
"""Generate type-safe two-instruction R7 cross-family composition probes.

This is a generator/oracle-preparation stage. It deliberately does NOT invoke
Buddy, Ruyi, the linker, or gem5. Those tools must be run in the user's
configured Linux workspace after reviewing the generated cases.

Expected project layout:
  <repo>/src/generators/design_base.py
  <repo>/src/reference/ame_model.py
  <repo>/src/reference/ame_fp.py

Example:
  python3 run_cross_family_batch.py \
      --repo-root ~/gem5_verification \
      --out ~/gem5_verification/results/r7_cross_family/r7-xf-20261211T120000Z \
      --seed 20261211

The output directory must not already exist. Existing evidence is never
modified or reused.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import itertools
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATA_DTYPE = "i32"
INDEX_DTYPE = "i32"
N = 4
WORDS_PER_MATRIX = 16

# These are semantic inputs, not merely syntactic operands. In particular,
# gather/shift/reduce/id destination operands are initialized from the output
# buffer but are not treated as data-dependency ports. Scatter's dst IS read.
CONSUMED_INPUTS = {
    "gather": ("src", "indices"),
    "id": (),
    "shift": ("src",),
    "zip": ("dst0", "dst1"),
    "reduce": ("src",),
    "scatter": ("dst", "values", "indices"),
}

PILOT_SPECS = (
    # ID output is wired to an index port.
    ("mcolid.ew", "mcolgather.ew", ((0, "indices"),)),
    # Both Zip outputs feed two independently consumed Scatter operands.
    ("mcolzip.ew", "mrowscatadd.ew", ((0, "dst"), (1, "values"))),
    # Gather result becomes the source matrix of Reduce.
    ("mcolgather.ew", "mreduceadd.col", ((0, "src"),)),
    # Shift result becomes one input to Zip; the other is external.
    ("mcolshift.ew.x", "mrowzip.ew", ((0, "dst0"),)),
    # Scatter's updated destination becomes the source of Gather.
    ("mrowscatmax.ew", "mrowgather.ew", ((0, "src"),)),
)

OWNERSHIP_MLIR = '''
  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}
'''


def load_project_modules(repo_root: Path):
    gen_dir = repo_root / "src" / "generators"
    ref_dir = repo_root / "src" / "reference"
    for p in (str(gen_dir), str(ref_dir)):
        if p not in sys.path:
            sys.path.insert(0, p)
    B = importlib.import_module("design_base")
    M = importlib.import_module("ame_model")
    return B, M


def family_of(B, op: str) -> str:
    return B.OPS[op]["fam"]


def output_count(B, op: str) -> int:
    return 2 if family_of(B, op) == "zip" else 1


def consumed_roles(B, op: str) -> tuple[str, ...]:
    fam = family_of(B, op)
    if fam not in CONSUMED_INPUTS:
        raise ValueError(f"unregistered instruction family {fam!r} for {op}")
    return CONSUMED_INPUTS[fam]


def port_descriptor(B, op: str, role: str, *, index_dtype: str = INDEX_DTYPE) -> tuple[str, int]:
    """Return (semantic kind, descriptor) for a consumed input port."""
    if role == "indices":
        info = B.IDTYPES[index_dtype]
        if not info.get("legal", False):
            raise ValueError(f"unsupported index dtype {index_dtype} for {op}.{role}")
        return "index", info["desc"]
    return "matrix", B.DTYPES[DATA_DTYPE]["desc"]


def output_descriptor(B, op: str) -> tuple[str, int]:
    # Every R7 instruction in this batch is instantiated as i32. ID produces
    # an i32 matrix whose descriptor is also a legal i32 index descriptor.
    return "matrix", B.DTYPES[DATA_DTYPE]["desc"]


def compatible(B, first: str, second: str, out_idx: int, in_role: str) -> bool:
    if family_of(B, first) == family_of(B, second):
        return False
    if out_idx < 0 or out_idx >= output_count(B, first):
        return False
    if in_role not in consumed_roles(B, second):
        return False
    if DATA_DTYPE not in B.SPEC_SUPPORTED[family_of(B, first)]:
        return False
    if DATA_DTYPE not in B.SPEC_SUPPORTED[family_of(B, second)]:
        return False
    _, out_desc = output_descriptor(B, first)
    _, in_desc = port_descriptor(B, second, in_role)
    # Exact descriptor equality is intentional: i32 and u32 both lower to MLIR
    # i32, but their msettyp descriptors differ and must not be conflated.
    return out_desc == in_desc


def enumerate_binding_maps(B, first: str, second: str) -> list[tuple[tuple[int, str], ...]]:
    """Enumerate one-edge and (when possible) two-edge SSA bindings.

    A first-stage single-result op gets one case for each compatible consumed
    input port of the second op. Zip/Unzip's two outputs additionally get every
    injective two-output -> two-distinct-input mapping. Single-edge cases are
    retained too, so every output and every input port is independently tested.
    """
    if family_of(B, first) == family_of(B, second):
        return []
    roles = consumed_roles(B, second)
    if not roles:
        return []
    nout = output_count(B, first)
    edges = [(o, r) for o in range(nout) for r in roles if compatible(B, first, second, o, r)]
    maps: list[tuple[tuple[int, str], ...]] = [((o, r),) for o, r in edges]
    if nout >= 2:
        for r0, r1 in itertools.combinations(roles, 2):
            for mapping in (((0, r0), (1, r1)), ((0, r1), (1, r0))):
                if all(compatible(B, first, second, o, r) for o, r in mapping):
                    maps.append(mapping)
    # Stable deduplication.
    seen = set()
    unique = []
    for m in maps:
        key = tuple(sorted(m))
        if key not in seen:
            seen.add(key)
            unique.append(key)
    return unique


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()


def _binding_slug(bindings: tuple[tuple[int, str], ...]) -> str:
    return "__".join(f"o{o}_to_{_slug(r)}" for o, r in bindings)


def _external_words(B, seed: int, step: int, role: str) -> list[int]:
    salt = sum((i + 1) * ord(c) for i, c in enumerate(role))
    rng = random.Random(seed ^ (step * 0x9E3779B1) ^ salt)
    if role == "indices":
        patterns = ("identity", "per_line", "dup_pair", "all_to_one")
        return list(B.pack_idx(INDEX_DTYPE, patterns[seed % len(patterns)]))
    # Distinct, small signed values make data provenance visible while keeping
    # i32 arithmetic away from overflow in the initial composition batch.
    vals = [((step + 1) * 1000 + (salt % 97) * 10 + i * 4 + j) for i in range(N) for j in range(N)]
    if role == "dst":
        vals = [v + 17 for v in vals]
    if role == "values":
        vals = [v - 31 for v in vals]
    return list(B.pack(DATA_DTYPE, vals))


def _make_case(B, M, first: str, second: str,
               bindings: tuple[tuple[int, str], ...], seed: int) -> dict[str, Any]:
    binding_by_role = {role: out_idx for out_idx, role in bindings}
    external_inputs: dict[str, list[int]] = {}
    step_inputs: list[dict[str, dict[str, Any]]] = []

    for step, op in enumerate((first, second)):
        role_map: dict[str, dict[str, Any]] = {}
        for role in consumed_roles(B, op):
            if step == 1 and role in binding_by_role:
                role_map[role] = {"from_step": 0, "output": binding_by_role[role]}
            else:
                ext_name = f"s{step}_{role}"
                role_map[role] = {"external": ext_name}
                external_inputs[ext_name] = _external_words(B, seed, step, role)
        step_inputs.append(role_map)

    shifts = {}
    for step, op in enumerate((first, second)):
        if family_of(B, op) == "shift":
            # Fixed, non-zero scalar; negative/large-offset cases can be a
            # separate follow-up suite after the first batch is validated.
            shifts[str(step)] = 1 if seed % 2 else -1

    cid = "R7-XF-%s__%s__%s" % (_slug(first), _slug(second), _binding_slug(bindings))
    case = {
        "case_id": cid,
        "description": "Type-safe two-instruction cross-family SSA composition",
        # Compatibility fields consumed by the established Phase-2 runner.
        # `instruction` is the first op for its initial trace pass; the batch
        # runner below separately requires a trace hit for BOTH instructions.
        "instruction": first,
        "instruction_sequence": [first, second],
        "families": [family_of(B, first), family_of(B, second)],
        "dtype": DATA_DTYPE,
        "index_dtype": INDEX_DTYPE,
        "inputs": external_inputs,
        "legality": "LEGAL",
        "shape": [N, N],
        "unit_bits": 32,
        "seed": seed,
        "bindings": [{"from_step": 0, "output": out_idx, "to_step": 1, "input": role}
                     for out_idx, role in bindings],
        "step_inputs": step_inputs,
        "external_inputs": external_inputs,
        "shifts": shifts,
        "status": "DESIGNED",
    }
    # Compute Oracle before emitting any executable artefacts.
    case["oracle"] = evaluate_sequence(case, M)
    return case


def evaluate_sequence(case: dict[str, Any], model) -> dict[str, Any]:
    """Run each op through the existing independent ame_model and wire outputs.

    For this initial suite, every logical matrix is one i32 square (16 words),
    so a previous step's raw 16-element output is exactly the next step's
    register image. No conversion or reinterpretation is performed.
    """
    step_outputs: list[list[list[int]]] = []
    step_records = []
    for step, op in enumerate(case["instruction_sequence"]):
        operands: dict[str, Any] = {}
        for role, source in case["step_inputs"][step].items():
            if "external" in source:
                operands[role] = list(case["external_inputs"][source["external"]])
            else:
                from_step = int(source["from_step"])
                out_idx = int(source["output"])
                if from_step >= step:
                    raise ValueError(f"forward/self SSA reference in {case['case_id']}: {source}")
                operands[role] = list(step_outputs[from_step][out_idx])
        if family_of_from_case(case, step) in ("gather", "scatter"):
            operands["index_dtype"] = case["index_dtype"]
        shift = case["shifts"].get(str(step))
        result = model.evaluate(op, case["dtype"], operands, shift=shift)
        outputs = result["outputs"]
        expected_nout = 2 if family_of_from_case(case, step) == "zip" else 1
        if len(outputs) != expected_nout:
            raise ValueError(f"{case['case_id']} step {step}: {op} returned {len(outputs)} outputs, expected {expected_nout}")
        for oi, words in enumerate(outputs):
            if len(words) != WORDS_PER_MATRIX:
                raise ValueError(f"{case['case_id']} step {step} output {oi}: expected 16 i32 words, got {len(words)}")
        step_outputs.append([[int(x) & 0xffffffff for x in out] for out in outputs])
        step_records.append({"step": step, "instruction": op, "outputs": step_outputs[-1], "lines": result.get("lines")})
    return {
        "method": "src/reference/ame_model.py:evaluate, sequential composition",
        "dtype": case["dtype"],
        "step_outputs": step_records,
        "final_outputs": step_outputs[-1],
    }


def family_of_from_case(case: dict[str, Any], step: int) -> str:
    return case["families"][step]


def _output_names(case: dict[str, Any]) -> list[list[str]]:
    return [[f"out_s{step}_{oi}" for oi in range(2 if fam == "zip" else 1)]
            for step, fam in enumerate(case["families"])]


def render_mlir(B, case: dict[str, Any]) -> str:
    op_seq = case["instruction_sequence"]
    ext_names = list(case["external_inputs"])
    out_names_by_step = _output_names(case)
    out_names = [x for group in out_names_by_step for x in group]
    fn = "probe_" + _slug(case["case_id"])
    desc = B.DTYPES[DATA_DTYPE]["desc"]

    L = [
        f"// {case['case_id']}",
        "// Generated type-safe two-instruction cross-family composition.",
        "// SSA bindings: " + json.dumps(case["bindings"], sort_keys=True),
        '!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>',
    ]
    if any(fam == "zip" for fam in case["families"]):
        L.append("!pair = !llvm.struct<(!m, !m)>")
    L += ["", "module {"]
    params = [f"%{name}_ptr: !llvm.ptr" for name in ext_names + out_names]
    L.append(f"  func.func @{fn}(")
    L.append(",\n".join("      " + p for p in params))
    L.append("  ) {")
    L.append(f"    %desc = arith.constant {desc} : i64  // Int32 0x{desc:08x}")

    loaded_external: dict[str, str] = {}

    def load_matrix(reg: str, ptr: str) -> str:
        safe = _slug(reg)
        L.append(f"    %{safe}_u = llvm.mlir.undef : !m")
        L.append(f"    %{safe}_t = ame.msettyp %{safe}_u, %desc : (!m, i64) -> !m")
        L.append(f"    %{safe} = ame.mls.rm %{safe}_t, {ptr} : (!m, !llvm.ptr) -> !m")
        return f"%{safe}"

    for ext in ext_names:
        loaded_external[ext] = load_matrix(ext, f"%{ext}_ptr")

    for step, op in enumerate(op_seq):
        fam = case["families"][step]
        role_refs: dict[str, str] = {}
        for role, source in case["step_inputs"][step].items():
            if "external" in source:
                role_refs[role] = loaded_external[source["external"]]
            else:
                role_refs[role] = f"%result_s{source['from_step']}_{source['output']}"

        out_ptrs = out_names_by_step[step]
        if fam in ("gather", "shift", "reduce", "id"):
            # These dialect ops take md as the destination operand, but the
            # reference semantics overwrite it; initialize from its own output
            # buffer exactly as the established Phase-2 generator does.
            dst = load_matrix(f"dst_s{step}", f"%{out_ptrs[0]}_ptr")
        if fam == "gather":
            src, idx = role_refs["src"], role_refs["indices"]
            L.append(f"    %result_s{step}_0 = ame.{op} {dst}, {src}, {idx} : (!m, !m, !m) -> !m")
            L.append(f"    ame.mss.rm %result_s{step}_0, %{out_ptrs[0]}_ptr : (!m, !llvm.ptr) -> ()")
        elif fam == "id":
            L.append(f"    %result_s{step}_0 = ame.{op} {dst} : (!m) -> !m")
            L.append(f"    ame.mss.rm %result_s{step}_0, %{out_ptrs[0]}_ptr : (!m, !llvm.ptr) -> ()")
        elif fam == "shift":
            src = role_refs["src"]
            sv = int(case["shifts"][str(step)])
            hexv = f"0x{(sv & 0xffffffffffffffff):x}"
            L.append(f"    %shift_s{step} = arith.constant {hexv} : i64  // {sv}")
            L.append(f"    %result_s{step}_0 = ame.{op} {dst}, %shift_s{step}, {src} : (!m, i64, !m) -> !m")
            L.append(f"    ame.mss.rm %result_s{step}_0, %{out_ptrs[0]}_ptr : (!m, !llvm.ptr) -> ()")
        elif fam == "zip":
            a, b = role_refs["dst0"], role_refs["dst1"]
            L.append(f"    %pair_s{step} = ame.{op} {a}, {b} : (!m, !m) -> !pair")
            for oi in range(2):
                L.append(f"    %result_s{step}_{oi} = llvm.extractvalue %pair_s{step}[{oi}] : !pair")
                L.append(f"    ame.mss.rm %result_s{step}_{oi}, %{out_ptrs[oi]}_ptr : (!m, !llvm.ptr) -> ()")
        elif fam == "reduce":
            src = role_refs["src"]
            L.append(f"    %result_s{step}_0 = ame.{op} {dst}, {src} : (!m, !m) -> !m")
            L.append(f"    ame.mss.rm %result_s{step}_0, %{out_ptrs[0]}_ptr : (!m, !llvm.ptr) -> ()")
        elif fam == "scatter":
            d, v, idx = role_refs["dst"], role_refs["values"], role_refs["indices"]
            L.append(f"    %result_s{step}_0 = ame.{op} {d}, {v}, {idx} : (!m, !m, !m) -> !m")
            L.append(f"    ame.mss.rm %result_s{step}_0, %{out_ptrs[0]}_ptr : (!m, !llvm.ptr) -> ()")
        else:
            raise ValueError(f"unsupported family {fam}")

    L += ["    return", "  }", OWNERSHIP_MLIR]
    return "\n".join(L)


def render_check_c(case: dict[str, Any]) -> str:
    ext_names = list(case["external_inputs"])
    out_names_by_step = _output_names(case)
    out_names = [x for group in out_names_by_step for x in group]
    fn = "probe_" + _slug(case["case_id"])
    params = ["uint32_t *"] * (len(ext_names) + len(out_names))
    L = [
        "#include <stdint.h>",
        "#include <stdio.h>",
        f'const char ztt_target[] = "{case["case_id"]}";',
        "const uint64_t ztt_expected_mcause = UINT64_MAX;",
        "extern uint64_t ame_test_acquire(void);",
        "extern void ame_test_release(void);",
        f"extern void {fn}({', '.join(params)});",
    ]
    for name, words in case["external_inputs"].items():
        L.append(f"_Alignas(16) static const uint32_t in_{name}[16] = {{{', '.join(f'0x{x & 0xffffffff:08x}U' for x in words)}}};")
    for idx, name in enumerate(out_names):
        L.append(f"_Alignas(16) static uint32_t out{idx}[16] = {{{', '.join(['0xCDCDCDCDU'] * 16)}}};")
    L += ["", "int verify_generated(void)", "{"]
    L += [
        "    uint64_t owner = ame_test_acquire();",
        "    if ((owner & 1ULL) == 0) {",
        '        fprintf(stderr, "ACQUIRE owner=0x%016llx\\n", (unsigned long long)owner);',
        "        return 2;",
        "    }",
        '    fprintf(stderr, "ACQUIRE owner=0x%016llx\\n", (unsigned long long)owner);',
        '    __asm__ volatile("csrw 0x800, zero" ::: "memory");',
    ]
    args = [f"(uint32_t *)in_{name}" for name in ext_names] + [f"out{i}" for i in range(len(out_names))]
    L.append(f"    {fn}({', '.join(args)});")
    L += [
        '    __asm__ volatile("fence rw, rw" ::: "memory");',
        "    uint64_t st = 0;",
        '    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");',
        "    ame_test_release();",
        "    uint64_t own_after = 0;",
        '    __asm__ volatile("csrr %0, 0xcc3" : "=r"(own_after) :: "memory");',
        '    fprintf(stderr, "AMESTATUS=0x%016llx\\n", (unsigned long long)st);',
        '    fprintf(stderr, "AMEOWN_AFTER=0x%016llx\\n", (unsigned long long)own_after);',
        '    fprintf(stderr, "RELEASE_DONE\\n");',
    ]
    for idx in range(len(out_names)):
        L.append(f'    fprintf(stderr, "OUT{idx}=");')
        L.append(f'    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out{idx}[i]);')
        L.append('    fprintf(stderr, "\\n");')
    for name, words in case["external_inputs"].items():
        L.append(f'    fprintf(stderr, "IN_{name.upper()}=");')
        L.append(f'    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_{name}[i]);')
        L.append('    fprintf(stderr, "\\n");')
    L += ["    return 0;", "}", ""]
    return "\n".join(L)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def validate_case(B, case: dict[str, Any]) -> None:
    seq = case["instruction_sequence"]
    if len(seq) != 2:
        raise ValueError("only two-instruction sequences are supported in this phase")
    if family_of(B, seq[0]) == family_of(B, seq[1]):
        raise ValueError(f"not cross-family: {seq}")
    seen_roles = set()
    for binding in case["bindings"]:
        if binding["from_step"] != 0 or binding["to_step"] != 1:
            raise ValueError(f"unexpected binding stage: {binding}")
        role = binding["input"]
        if role in seen_roles:
            raise ValueError(f"duplicate binding to second-step role {role}")
        seen_roles.add(role)
        if not compatible(B, seq[0], seq[1], binding["output"], role):
            raise ValueError(f"incompatible binding: {binding}")
    for step, op in enumerate(seq):
        expected_roles = set(consumed_roles(B, op))
        actual_roles = set(case["step_inputs"][step])
        if expected_roles != actual_roles:
            raise ValueError(f"step {step} role mismatch: expected={expected_roles}, actual={actual_roles}")
        for role, source in case["step_inputs"][step].items():
            if "external" in source:
                if source["external"] not in case["external_inputs"]:
                    raise ValueError(f"missing external input {source['external']}")
            else:
                if step == 0 or source["from_step"] != 0:
                    raise ValueError(f"invalid SSA source {source}")
                if source["output"] >= output_count(B, seq[0]):
                    raise ValueError(f"output index out of range: {source}")


def build_all_cases(B, M, seed: int) -> list[dict[str, Any]]:
    ops = list(B.OPS)
    model_ops = set(M.INSTRUCTIONS)
    if set(ops) != model_ops:
        raise ValueError(f"design_base/model instruction mismatch: design_only={sorted(set(ops)-model_ops)}, model_only={sorted(model_ops-set(ops))}")
    cases = []
    case_seed = seed
    for first in ops:
        for second in ops:
            for bindings in enumerate_binding_maps(B, first, second):
                case_seed += 1
                case = _make_case(B, M, first, second, bindings, case_seed)
                validate_case(B, case)
                cases.append(case)
    ids = [c["case_id"] for c in cases]
    if len(ids) != len(set(ids)):
        dup = [x for x, n in Counter(ids).items() if n > 1]
        raise ValueError(f"duplicate case ids: {dup[:10]}")
    return cases


def pilot_case_ids(B) -> list[str]:
    ids = []
    for first, second, bindings in PILOT_SPECS:
        m = tuple(sorted(bindings))
        cid = "R7-XF-%s__%s__%s" % (_slug(first), _slug(second), _binding_slug(m))
        ids.append(cid)
    return ids


def write_outputs(B, cases: list[dict[str, Any]], out: Path, seed: int, repo_root: Path) -> dict[str, Any]:
    if out.exists():
        raise FileExistsError(f"output directory already exists; refusing to overwrite: {out}")
    out.mkdir(parents=True)
    case_root = out / "cases"
    case_root.mkdir()
    index = []
    phase2_index = []
    csv_rows = []
    pilot_ids = set(pilot_case_ids(B))

    for case in cases:
        cdir = case_root / case["case_id"]
        cdir.mkdir()
        mlir = render_mlir(B, case)
        csrc = render_check_c(case)
        inputs_json = {k: v for k, v in case["external_inputs"].items()}
        oracle_json = case["oracle"]
        files = {
            "input.with-ownership.mlir": mlir,
            "check.c": csrc,
            "case.json": json.dumps(case, indent=2, sort_keys=True) + "\n",
            "inputs.json": json.dumps(inputs_json, indent=2, sort_keys=True) + "\n",
            "oracle.json": json.dumps(oracle_json, indent=2, sort_keys=True) + "\n",
        }
        hashes = {}
        for name, content in files.items():
            p = cdir / name
            p.write_text(content, encoding="utf-8")
            hashes[name] = sha256(p)
        entry = {
            "case_id": case["case_id"],
            "case_json": str((cdir / "case.json").relative_to(out)),
            "mlir": str((cdir / "input.with-ownership.mlir").relative_to(out)),
            "check_c": str((cdir / "check.c").relative_to(out)),
            "oracle": str((cdir / "oracle.json").relative_to(out)),
            "instruction_sequence": case["instruction_sequence"],
            "bindings": case["bindings"],
            "pilot": case["case_id"] in pilot_ids,
            "sha256": hashes,
        }
        index.append(entry)
        phase2_index.append({
            "case_id": case["case_id"],
            "rel_dir": case["case_id"],
            "instruction": case["instruction"],
            "dtype": case["dtype"],
            "index_dtype": case["index_dtype"],
            "legality": case["legality"],
            "status": "DESIGNED",
        })
        csv_rows.append({
            "case_id": case["case_id"],
            "instruction_1": case["instruction_sequence"][0],
            "instruction_2": case["instruction_sequence"][1],
            "family_1": case["families"][0],
            "family_2": case["families"][1],
            "bindings": json.dumps(case["bindings"], sort_keys=True),
            "external_input_count": len(case["external_inputs"]),
            "seed": case["seed"],
            "pilot": case["case_id"] in pilot_ids,
        })

    pair_counter = Counter((c["families"][0], c["families"][1]) for c in cases)
    op_pair_counter = Counter(tuple(c["instruction_sequence"]) for c in cases)
    stats = {
        "stage": "GENERATED_ORACLE_READY_NOT_GEM5_EXECUTED",
        "dtype": DATA_DTYPE,
        "index_dtype": INDEX_DTYPE,
        "shape": [N, N],
        "seed_base": seed,
        "case_count": len(cases),
        "unique_ordered_instruction_pairs": len(op_pair_counter),
        "family_pair_case_counts": {f"{a}->{b}": n for (a, b), n in sorted(pair_counter.items())},
        "instruction_pair_case_counts": {f"{a}->{b}": n for (a, b), n in sorted(op_pair_counter.items())},
        "pilot_count": sum(1 for c in cases if c["case_id"] in pilot_ids),
        "cases_with_oracle": sum(1 for c in cases if c.get("oracle")),
        "gem5_executed": 0,
        "buddy_executed": 0,
        "ruyi_executed": 0,
        "machine_code_compared": 0,
        "note": "Generation and Python Oracle only. No Buddy/Ruyi/gem5 claims are made by this script.",
    }
    manifest = {
        "schema_version": "1.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed_base": seed,
        "dtype": DATA_DTYPE,
        "index_dtype": INDEX_DTYPE,
        "shape": [N, N],
        "instruction_set": list(B.OPS),
        "case_count": len(cases),
        "pilot_case_ids": [x for x in pilot_case_ids(B) if x in {c["case_id"] for c in cases}],
        "cases": index,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out / "case_index.json").write_text(json.dumps(phase2_index, indent=2) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(csv_rows, indent=2) + "\n", encoding="utf-8")
    (out / "summary_stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    with (out / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0]) if csv_rows else ["case_id"])
        writer.writeheader()
        writer.writerows(csv_rows)
    (out / "README_GENERATED.txt").write_text(
        "Generated R7 cross-family composition cases.\n"
        "Status: generated + Python Oracle only; NOT run on Buddy/Ruyi/gem5.\n"
        "Review manifest.json and each case's MLIR/C/inputs/Oracle before execution.\n",
        encoding="utf-8",
    )
    return stats


def select_pilots(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {c["case_id"]: c for c in cases}
    # Use the actual canonical cases, not a separately re-created test object.
    wanted = []
    for first, second, bindings in PILOT_SPECS:
        key = "R7-XF-%s__%s__%s" % (_slug(first), _slug(second), _binding_slug(tuple(sorted(bindings))))
        if key not in by_id:
            raise ValueError(f"required pilot case not generated: {key}")
        wanted.append(by_id[key])
    return wanted


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-root", required=True, help="root of gem5_verification")
    ap.add_argument("--out", required=True, help="new, non-existing output directory")
    ap.add_argument("--seed", type=int, default=20261211)
    ap.add_argument("--pilot-only", action="store_true", help="emit only the five representative pilot cases")
    ap.add_argument("--max-cases", type=int, default=0, help="debug cap; 0 means all generated cases")
    a = ap.parse_args()

    repo_root = Path(a.repo_root).expanduser().resolve()
    out = Path(a.out).expanduser().resolve()
    if not (repo_root / "src/generators/design_base.py").is_file():
        ap.error(f"not a gem5_verification root: missing {repo_root / 'src/generators/design_base.py'}")
    if out.exists():
        ap.error(f"output directory already exists; choose a new run_id: {out}")
    results_root = (repo_root / "results").resolve()
    if not out.is_relative_to(results_root):
        ap.error(f"generated cases must stay under {results_root}; got {out}")
    protected = [Path("/home/dw/AME_Dialect_testing"), Path("/home/dw/AME_Dialect_env"),
                 Path("/home/dw/AME_gem5-ztt"), Path("/tmp/opencode")]
    if any(out == x or x in out.parents for x in protected):
        ap.error(f"refusing to write into a protected historical/toolchain directory: {out}")

    B, M = load_project_modules(repo_root)
    cases = build_all_cases(B, M, a.seed)
    total_before_filter = len(cases)
    if a.pilot_only:
        cases = select_pilots(cases)
    elif a.max_cases:
        if a.max_cases < 1:
            ap.error("--max-cases must be positive")
        cases = cases[:a.max_cases]

    stats = write_outputs(B, cases, out, a.seed, repo_root)
    stats["full_design_case_count"] = total_before_filter
    stats["pilot_only"] = bool(a.pilot_only)
    (out / "summary_stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "output": str(out),
        "full_design_case_count": total_before_filter,
        "emitted_case_count": len(cases),
        "pilot_count": stats["pilot_count"],
        "unique_ordered_instruction_pairs": stats["unique_ordered_instruction_pairs"],
        "status": stats["stage"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
