#!/usr/bin/env python3

import argparse
import csv
import hashlib
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path.cwd().resolve()
ROOT = PROJECT / "AME_Dialect_testing/R7_Composition_Probes"

BUDDY = Path(os.getenv(
    "BUDDY_BIN",
    str(Path.home() / "AME_Dialect_env/buddy-v0.1.8/bin")
))
AME_GEM5 = Path(os.getenv(
    "AME_GEM5",
    str(Path.home() / "AME_gem5-ztt")
))
CLANG = Path(os.getenv(
    "CLANG",
    str(AME_GEM5 / "toolchain/install/bin/clang")
))
OBJDUMP = Path(os.getenv(
    "LLVM_OBJDUMP",
    str(AME_GEM5 / "toolchain/install/bin/llvm-objdump")
))
GEM5 = Path(os.getenv(
    "GEM5_BIN",
    str(AME_GEM5 / "build/RISCV/gem5.opt")
))
RUNTIME = AME_GEM5 / "example/common"

MATTR = "+m,+xame,+xame-gem5"

INSTRUCTION_MAP = {
    "mcolzip.ew": "zip_col",
    "mcolunzip.ew": "unzip_col",
    "mrowzip.ew": "zip_row",
    "mrowunzip.ew": "unzip_row"
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def execute(cmd, log, timeout=120):
    cmd = [str(x) for x in cmd]

    with open(log, "w") as f:
        f.write("$ " + shlex.join(cmd) + "\n\n")
        f.flush()

        try:
            result = subprocess.run(
                cmd,
                cwd=PROJECT,
                stdout=f,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                check=False
            )
            rc = result.returncode
        except subprocess.TimeoutExpired:
            f.write("\nTIMEOUT\n")
            rc = 124

    if rc != 0:
        raise RuntimeError(
            f"Command failed (exit={rc}), log={log}"
        )


def load_oracle():
    path = PROJECT / "src/reference/ame_model.py"

    # Make sibling reference modules (e.g. ame_fp.py)
    # importable when loading ame_model.py dynamically.
    sys.path.insert(0, str(path.parent))

    spec = importlib.util.spec_from_file_location(
        "ame_reference_model", path
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def calculate_oracle(case, model, output_names):
    assert case["dtype"] == "i32"
    assert case["shape"] == [4, 4]

    A = case["inputs"]["A"]
    B = case["inputs"]["B"]

    assert len(A) == 16 and len(B) == 16

    current = (A, B)

    for mnemonic in case["instruction_sequence"]:
        if mnemonic not in INSTRUCTION_MAP:
            raise ValueError(
                f"Unsupported oracle instruction: {mnemonic}"
            )

        fn = getattr(model, INSTRUCTION_MAP[mnemonic])
        current = fn(*current)

    assert len(output_names) == 2

    outputs = {
        output_names[0]: list(current[0]),
        output_names[1]: list(current[1])
    }

    for name, values in outputs.items():
        assert len(values) == 16, name

    # If an expected result was supplied independently,
    # compare it with the reference model before DUT execution.
    declared = case.get("expected", {})

    for name, values in declared.items():
        if name in outputs:
            if list(values) != outputs[name]:
                raise ValueError(
                    f"Oracle/reference mismatch: {name}"
                )

    return outputs


def add_ownership(source):
    has_acquire = "@ame_test_acquire" in source
    has_release = "@ame_test_release" in source

    if has_acquire != has_release:
        raise ValueError("Incomplete ownership helper definitions")

    if has_acquire:
        return source

    pos = source.rfind("}")
    if pos < 0:
        raise ValueError("MLIR module closing brace not found")

    helpers = """
  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
"""
    return source[:pos] + helpers + "\n" + source[pos:]


def get_function_name(source):
    matches = re.findall(
        r"func\.func\s+@([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        source
    )

    matches = [
        name for name in matches
        if not name.startswith("ame_test_")
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected one probe function, found {matches}"
        )

    return matches[0]


def generate_check(case, outputs, function_name, path):
    A = case["inputs"]["A"]
    B = case["inputs"]["B"]

    def array(name, values, const=False):
        qualifier = "static const" if const else "static"
        body = ", ".join(f"{int(x) & 0xffffffff}U" for x in values)
        return (
            f"{qualifier} _Alignas(16) uint32_t "
            f"{name}[16] = {{{body}}};"
        )

    lines = [
        "#include <stdint.h>",
        "#include <stdio.h>",
        "",
        'const char ztt_target[] = "composition_probe";',
        "const uint64_t ztt_expected_mcause = UINT64_MAX;",
        "",
        "extern uint64_t ame_test_acquire(void);",
        "extern void ame_test_release(void);",
        f"extern void {function_name}(void *, void *, void *, void *);",
        "",
        array("input_A", A),
        array("input_B", B),
        "static _Alignas(16) uint32_t output_A[16];",
        "static _Alignas(16) uint32_t output_B[16];",
        "",
    ]

    for i, values in enumerate(outputs.values()):
        lines.append(array(f"expected_{i}", values, True))

    lines.extend([
        "",
        "static int check_words(const char *name,",
        "    const uint32_t *actual, const uint32_t *expected)",
        "{",
        "    int errors = 0;",
        "    for (unsigned i = 0; i < 16; ++i) {",
        "        if (actual[i] != expected[i]) {",
        '            fprintf(stderr, "FAIL %s[%u]: actual=%u expected=%u\\n",',
        "                name, i, actual[i], expected[i]);",
        "            ++errors;",
        "        }",
        "    }",
        "    return errors;",
        "}",
        "",
        "int verify_generated(void)",
        "{",
        "    int errors = 0;",
        "    uint64_t owner = ame_test_acquire();",
        "    if (!(owner & 1ULL)) {",
        '        fprintf(stderr, "FAIL AME acquire\\n");',
        "        return 2;",
        "    }",
        "    uint64_t owner_csr = 0;",
        '    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_csr) :: "memory");',
        "    if (!(owner_csr & 1ULL)) {",
        '        fprintf(stderr, "FAIL ownership CSR\\n");',
        "        ame_test_release();",
        "        return 2;",
        "    }",
        '    __asm__ volatile("csrw 0x800, zero" ::: "memory");',
        f"    {function_name}(input_A, input_B, output_A, output_B);",
        '    __asm__ volatile("fence rw, rw" ::: "memory");',
        "    uint64_t status = 0;",
        '    __asm__ volatile("csrr %0, 0x800" : "=r"(status) :: "memory");',
        "    ame_test_release();",
        '    __asm__ volatile("fence rw, rw" ::: "memory");',
        "    uint64_t owner_after = 0;",
        '    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_after) :: "memory");',
        "    if (owner_after & 1ULL) {",
        '        fprintf(stderr, "FAIL AME release\\n");',
        "        ++errors;",
        "    }",
        "    if (status != 0) {",
        '        fprintf(stderr, "FAIL AMESTATUS=0x%llx\\n",',
        "            (unsigned long long)status);",
        "        ++errors;",
        "    }",
        '    errors += check_words("OUT0", output_A, expected_0);',
        '    errors += check_words("OUT1", output_B, expected_1);',
        '    if (!errors) fprintf(stderr, "PASS case\\n");',
        "    return errors ? 1 : 0;",
        "}",
        ""
    ])

    path.write_text("\n".join(lines))


def verify_trace(path, instructions):
    if not path.exists():
        raise RuntimeError("gem5 Exec trace missing")

    text = path.read_text(errors="replace")

    for instruction in instructions:
        trace_name = "ztt_" + instruction.replace(".", "_")

        if not re.search(
            r":\s*" + re.escape(trace_name) + r"\s*:",
            text
        ):
            raise RuntimeError(
                f"Target instruction not executed: {instruction}"
            )


def run_case(entry, timestamp):
    cid = entry["case_id"]
    out = ROOT / "results" / timestamp / cid
    out.mkdir(parents=True, exist_ok=True)

    print(f"\n========== {cid} ==========")

    result = {
        "case_id": cid,
        "status": "FAIL",
        "failed_stage": None,
        "instructions": [],
        "artifacts": {}
    }

    stage = "PREPARE"

    try:
        case_path = ROOT / entry["case_json"]
        mlir_path = ROOT / entry["mlir"]

        case = json.loads(case_path.read_text())
        instructions = case["instruction_sequence"]

        if case["case_id"] != cid:
            raise ValueError("Manifest and case ID mismatch")

        if not mlir_path.exists():
            raise FileNotFoundError(mlir_path)

        if not BUDDY.joinpath("buddy-opt").exists():
            raise FileNotFoundError(BUDDY / "buddy-opt")

        if not CLANG.exists() or not GEM5.exists():
            raise FileNotFoundError("Clang or gem5 not found")

        model = load_oracle()
        outputs = calculate_oracle(
            case, model, entry["outputs"]
        )

        oracle_record = {
            "case_id": cid,
            "instruction_sequence": instructions,
            "dtype": case["dtype"],
            "shape": case["shape"],
            "inputs": case["inputs"],
            "expected": outputs,
            "oracle_source": "src/reference/ame_model.py"
        }

        oracle_path = out / "oracle.json"
        oracle_path.write_text(
            json.dumps(oracle_record, indent=2) + "\n"
        )

        source = add_ownership(mlir_path.read_text())
        function_name = get_function_name(source)

        owned_mlir = out / "input.with-ownership.mlir"
        owned_mlir.write_text(source)

        check_c = out / "check.c"
        generate_check(case, outputs, function_name, check_c)

        stage = "MLIR_VERIFY"
        execute(
            [BUDDY / "buddy-opt", owned_mlir, "-o", "/dev/null"],
            out / "verify.log"
        )

        stage = "LOWERING"
        lower_dir = out / "lowering"
        lower_dir.mkdir()

        lowered = lower_dir / "lowered.mlir"
        buddy_ll = lower_dir / "buddy.ll"

        execute([
            BUDDY / "buddy-opt",
            owned_mlir,
            "--lower-ame",
            "--expand-strided-metadata",
            "--convert-arith-to-llvm",
            "--finalize-memref-to-llvm",
            "--convert-func-to-llvm=use-bare-ptr-memref-call-conv",
            "--reconcile-unrealized-casts",
            "-o", lowered
        ], lower_dir / "lower.log")

        execute([
            BUDDY / "buddy-translate",
            "--buddy-to-llvmir",
            lowered,
            "-o", buddy_ll
        ], lower_dir / "translate.log")

        ir = buddy_ll.read_text()

        for mnemonic in instructions:
            intrinsic = "llvm.riscv.ztt." + mnemonic
            if intrinsic not in ir:
                raise RuntimeError(
                    f"Missing LLVM intrinsic: {intrinsic}"
                )

        for helper in ("ame_test_acquire", "ame_test_release"):
            if f"@{helper}" not in ir:
                raise RuntimeError(f"Missing ownership function: {helper}")

        stage = "BACKEND"
        asm = out / "buddy.s"

        execute([
            BUDDY / "buddy-llc",
            buddy_ll,
            "-filetype=asm",
            "-mtriple=riscv64",
            "-target-abi=lp64d",
            f"-mattr={MATTR}",
            "-o", asm
        ], out / "llc.log", timeout=120)

        asm_text = asm.read_text()

        for mnemonic in instructions:
            if mnemonic not in asm_text:
                raise RuntimeError(
                    f"Missing assembly instruction: {mnemonic}"
                )

        if "ame.acquire" not in asm_text or "ame.release" not in asm_text:
            raise RuntimeError("Ownership instructions missing")

        # Remove only the foreign architecture attribute metadata
        # from the temporary Clang input, preserving buddy.s.
        clang_asm = out / "buddy.clang.s"
        clang_asm.write_text(
            re.sub(
                r"(?m)^[ \t]*\.attribute[ \t]+5[ \t]*,.*\n",
                "",
                asm_text
            )
        )

        stage = "ASSEMBLE"
        obj = out / "probe.o"

        execute([
            CLANG,
            "--target=riscv64-unknown-elf",
            "-march=rv64gcv_boscztt",
            "-mboscztt-profile=ame-gem5",
            "-mabi=lp64d",
            "-c", clang_asm,
            "-o", obj
        ], out / "assemble.log")

        stage = "LINK"
        elf = out / "probe.elf"

        flags = [
            "--target=riscv64-unknown-elf",
            "-march=rv64gcv_boscztt",
            "-mboscztt-profile=ame-gem5",
            "-mabi=lp64d",
            "-O2", "-g",
            "-Wall", "-Wextra", "-Werror",
            "-ffreestanding", "-fno-builtin",
            "-mcmodel=medany",
            "-fno-unwind-tables",
            "-fno-asynchronous-unwind-tables",
            "-ffunction-sections",
            "-fdata-sections",
            "-fno-vectorize",
            "-fno-slp-vectorize",
            "-DCASE_CUSTOM",
            f"-I{RUNTIME / 'include'}",
            f"-I{PROJECT / 'AME_Dialect_testing/isa'}",
            f"-I{out}"
        ]

        execute([
            CLANG, *flags,
            RUNTIME / "crt0.S",
            RUNTIME / "runtime.c",
            PROJECT / "AME_Dialect_testing/isa/main.c",
            PROJECT / "AME_Dialect_testing/isa/trap.S",
            check_c,
            obj,
            "-fuse-ld=lld",
            "-nostdlib",
            "-static",
            f"-Wl,-T,{RUNTIME / 'link.ld'}",
            "-Wl,--gc-sections",
            "-Wl,--build-id=none",
            "-o", elf
        ], out / "link.log")

        stage = "OBJDUMP"
        dis = out / "probe.dis"

        execute([
            OBJDUMP,
            "-d",
            "--mattr=+boscztt,+boscztt-ame-gem5",
            elf
        ], out / "objdump.log")

        # Capture the disassembly separately.
        with open(dis, "w") as f:
            subprocess.run(
                [str(OBJDUMP), "-d",
                 "--mattr=+boscztt,+boscztt-ame-gem5", str(elf)],
                stdout=f, stderr=subprocess.STDOUT,
                check=True
            )

        dis_text = dis.read_text()

        for mnemonic in instructions:
            if mnemonic not in dis_text:
                raise RuntimeError(
                    f"Instruction absent from final ELF: {mnemonic}"
                )

        stage = "GEM5"
        m5out = out / "m5out"
        m5out.mkdir()

        command = shlex.quote(str(elf))

        execute([
            GEM5,
            "-d", m5out,
            "--debug-flags=Exec",
            "--debug-file=exec.log",
            AME_GEM5 / "example/ame_config.py",
            "--cpu", "minor",
            "--mem-size", "128MiB",
            "--cmd", command
        ], out / "run.log", timeout=300)

        runlog = (out / "run.log").read_text(errors="replace")

        if "PASS case" not in runlog:
            raise RuntimeError("Guest did not report PASS case")

        if "ADP_Stopped_ApplicationExit" not in runlog:
            raise RuntimeError("Guest did not exit normally")

        stage = "TRACE"
        trace = m5out / "exec.log"
        verify_trace(trace, instructions)

        result["instructions"] = instructions
        result["status"] = "PASS"
        result["failed_stage"] = None

        for p in (
            owned_mlir, check_c, oracle_path, buddy_ll,
            asm, obj, elf, dis, trace, out / "run.log"
        ):
            result["artifacts"][p.name] = {
                "path": str(p.relative_to(PROJECT)),
                "sha256": sha256(p)
            }

        print(f"[PASS] {cid}")

    except Exception as exc:
        result["status"] = "FAIL"
        result["failed_stage"] = stage
        result["error"] = str(exc)

        print(f"[FAIL] {cid} at {stage}: {exc}")

    (out / "result.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )

    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--manifest",
        default=str(ROOT / "cases/manifest.json")
    )
    parser.add_argument("--case", default=None)
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text())

    timestamp = time.strftime("%Y%m%dT%H%M%S")
    entries = manifest["cases"]

    if args.case:
        entries = [
            e for e in entries if e["case_id"] == args.case
        ]
        if not entries:
            raise SystemExit("Requested case not found")

    print("R7 Composition Suite")
    print("Cases:", len(entries))
    print("BUDDY:", BUDDY)
    print("AME_GEM5:", AME_GEM5)

    results = [
        run_case(entry, timestamp)
        for entry in entries
    ]

    report_dir = ROOT / "results" / timestamp
    report_dir.mkdir(parents=True, exist_ok=True)

    json_path = report_dir / "summary.json"
    json_path.write_text(
        json.dumps(results, indent=2) + "\n"
    )

    csv_path = report_dir / "summary.csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "case_id", "status", "failed_stage", "error"
            ]
        )
        writer.writeheader()

        for r in results:
            writer.writerow({
                "case_id": r["case_id"],
                "status": r["status"],
                "failed_stage": r["failed_stage"],
                "error": r.get("error", "")
            })

    passed = sum(r["status"] == "PASS" for r in results)
    failed = len(results) - passed

    print("\n========== SUITE SUMMARY ==========")
    print(f"TOTAL : {len(results)}")
    print(f"PASS  : {passed}")
    print(f"FAIL  : {failed}")
    print(f"REPORT: {report_dir}")

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
