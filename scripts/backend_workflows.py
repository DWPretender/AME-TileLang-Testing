#!/usr/bin/env python3
"""§19 entry points. Existing run directories are inputs only."""
import argparse
import hashlib
import json
import os
import platform
import re
import shlex
import subprocess
import sys
from pathlib import Path
from struct import error as StructError

from backend_verdict import classify, function_words, self_test
from compare_backends import OD_MATTR, elf_functions

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
LOWER = (
    "--lower-ame", "--expand-strided-metadata", "--convert-arith-to-llvm",
    "--finalize-memref-to-llvm", "--convert-func-to-llvm=use-bare-ptr-memref-call-conv",
    "--reconcile-unrealized-casts",
)
TARGET = "--target=riscv64-unknown-elf"
OLD_TARGET = (TARGET, "-march=rv64gcv_boscztt", "-mboscztt-profile=ame-gem5", "-mabi=lp64d")
NEW_TARGET = (TARGET, "-march=rv64gc_xame", "-Xclang", "-target-feature", "-Xclang", "+xame-gem5", "-mabi=lp64d")


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def explicit_path(variable, *parts):
    value = os.getenv(variable)
    if not value:
        raise ValueError(f"{variable} must be provided explicitly")
    path = Path(value).joinpath(*parts).absolute()
    path.stat()  # Keep the invoked name: a symlink named ld.lld must not become generic lld.
    return path


class Run:
    def __init__(self, output, workflow):
        if output.is_symlink():
            raise ValueError("output must not be a symbolic link")
        self.out = output.resolve()
        parents = (RESULTS, RESULTS / "backend_compare", RESULTS / "ruyi_gem5")
        if self.out.parent not in parents:
            raise ValueError("output must be a new child of results/, results/backend_compare/ or results/ruyi_gem5/")
        self.out.mkdir(exist_ok=False)
        self.stage = "setup"
        self.inputs = {}
        self.write("environment.json", {
            "workflow": workflow, "run_id": self.out.name, "host": platform.uname()._asdict(),
            "python": sys.version, "argv": sys.argv, "cwd": str(Path.cwd()),
        })

    def write(self, path, data):
        (self.out / path).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")

    def record_inputs(self, *paths):
        for path in paths:
            self.inputs[str(path)] = digest(path)
        self.write("inputs.sha256.json", self.inputs)

    def command(self, directory, stage, *args, timeout=120):
        self.stage = str((directory / stage).relative_to(self.out))
        argv = [str(arg) for arg in args]
        stdout = directory / f"{stage}.stdout"
        stderr = directory / f"{stage}.stderr"
        event = {"stage": self.stage, "argv": argv, "cwd": str(directory), "timeout_s": timeout,
                 "stdout": str(stdout.relative_to(self.out)), "stderr": str(stderr.relative_to(self.out))}
        with (self.out / "commands.jsonl").open("a") as log, stdout.open("wb") as out, stderr.open("wb") as err:
            try:
                env = {**os.environ, "TMPDIR": str(self.out)}
                rc = subprocess.run(argv, cwd=directory, stdout=out, stderr=err, env=env, timeout=timeout).returncode
                event["returncode"] = rc
            except subprocess.TimeoutExpired:
                event["timeout"] = True
                raise
            except OSError as exc:
                event["launch_error"] = str(exc)
                raise
            finally:
                log.write(json.dumps(event) + "\n")
        if rc:
            sys.stderr.write(stderr.read_text(errors="replace"))
            raise subprocess.CalledProcessError(rc, argv)
        return stdout

    def finish(self, status, **fields):
        self.write("run.json", {"status": status, "stage": self.stage, **fields})
        self.write("outputs.sha256.json", {
            str(path.relative_to(self.out)): digest(path)
            for path in sorted(self.out.rglob("*"))
            if path.is_file() and path.name != "outputs.sha256.json"
        })


def check_comparator(run):
    checks = self_test()
    run.write("comparator_selftest.json", checks)
    if not all(checks.values()):
        raise ValueError("function-verdict self-test failed")


def compare(run, directory, buddy, ruyi, objdump):
    run.stage = str((directory / "compare").relative_to(run.out))
    compiled = [elf_functions(path) for path in (buddy, ruyi)]
    if not compiled[0] or compiled[0].keys() != compiled[1].keys():
        raise ValueError("ELF objects do not have the same nonempty sized function set")
    listings = [run.command(directory, f"{side}_objdump", objdump, "-d", f"--mattr={OD_MATTR}", obj)
                for side, obj in (("buddy", buddy), ("ruyi", ruyi))]
    if compiled[0] == compiled[1]:
        verdict = "IDENTICAL"
    else:
        decoded = []
        for side, listing, functions in zip(("buddy", "ruyi"), listings, compiled):
            words = function_words(listing.read_text(), {name: len(code) for name, code in functions.items()})
            if any(b"".join(raw for raw, _ in words[name]) != code for name, code in functions.items()):
                raise ValueError(f"{side} disassembly and ELF bytes disagree")
            decoded.append(words)
        verdict = classify(*decoded)
    return {"verdict": verdict, "functions": sorted(compiled[0]),
            "buddy_object_sha256": digest(buddy), "ruyi_object_sha256": digest(ruyi)}


def compile_ruyi(run, directory, clang, llvm_ir):
    asm = directory / "ruyi.s"
    obj = directory / "ruyi.o"
    run.command(directory, "ruyi_ir", clang, *NEW_TARGET, "-mcmodel=medany", "-O2", "-Wno-override-module",
                "-x", "ir", "-S", llvm_ir, "-o", asm)
    run.command(directory, "ruyi_assemble", clang, *NEW_TARGET, "-c", asm, "-o", obj)
    return obj


def dual_backend(run, args):
    buddy_opt = explicit_path("BUDDY_BIN", "buddy-opt")
    translate = explicit_path("BUDDY_BIN", "buddy-translate")
    llc = explicit_path("BUDDY_BIN", "buddy-llc")
    old_clang = explicit_path("RUYI_OLD_BIN", "clang")
    new_clang = explicit_path("RUYI_NEW_BIN", "clang")
    objdump = explicit_path("RUYI_OLD_BIN", "llvm-objdump")
    cases = sorted(args.source.resolve().glob("*.mlir"))
    if not cases:
        raise ValueError("input directory contains no MLIR files")
    run.record_inputs(buddy_opt, translate, llc, old_clang, new_clang, objdump, *cases)
    check_comparator(run)
    for source in cases:
        directory = run.out / "cases" / source.stem
        directory.mkdir(parents=True)
        lowered = directory / "lowered.mlir"
        llvm_ir = directory / "buddy.ll"
        buddy_asm = directory / "buddy.s"
        buddy_obj = directory / "buddy.o"
        run.command(directory, "verify", buddy_opt, source, "-o", directory / "verified.mlir")
        run.command(directory, "lower", buddy_opt, source, *LOWER, "-o", lowered)
        run.command(directory, "translate", translate, "--buddy-to-llvmir", lowered, "-o", llvm_ir)
        ir_hash = digest(llvm_ir)
        run.command(directory, "buddy_llc", llc, llvm_ir, "-filetype=asm", "-mtriple=riscv64",
                    "-target-abi=lp64d", "-mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5",
                    "--code-model=medium", "-o", buddy_asm)
        # The old assembler accepts boscztt spelled in -march, not the emitted XAME arch attribute.
        assembly_input = directory / "buddy.clang.s"
        assembly_input.write_text(re.sub(r"(?m)^[ \t]*\.attribute[ \t]+5[ \t]*,.*\n", "", buddy_asm.read_text()))
        run.command(directory, "buddy_assemble", old_clang, *OLD_TARGET, "-c", assembly_input, "-o", buddy_obj)
        ruyi_obj = compile_ruyi(run, directory, new_clang, llvm_ir)
        if digest(llvm_ir) != ir_hash:
            raise ValueError("shared LLVM IR changed during compilation")
        result = compare(run, directory, buddy_obj, ruyi_obj, objdump)
        run.write(directory / "backend_compare.json", {**result, "ll_sha256": ir_hash})
    run.finish("COMPARED", cases=len(cases))


def ruyi_gem5(run, args):
    llvm_ir = args.llvm_ir.resolve(strict=True)
    check = args.case.resolve(strict=True) / "check.c"
    case_inputs = args.case.resolve(strict=True) / "inputs.json"
    old_clang = explicit_path("RUYI_OLD_BIN", "clang")
    new_clang = explicit_path("RUYI_NEW_BIN", "clang")
    lld = explicit_path("RUYI_OLD_BIN", "ld.lld")
    gem5 = explicit_path("GEM5_BIN")
    config = explicit_path("GEM5_CONFIG")
    glue = explicit_path("RUNTIME_GLUE_DIR")
    isa = explicit_path("ISA_DIR")
    sources = (glue / "crt0.S", glue / "runtime.c", isa / "main.c", isa / "trap.S", check)
    linker = glue / "link.ld"
    headers = sorted((glue / "include").glob("*.h"))
    run.record_inputs(llvm_ir, case_inputs, old_clang, new_clang, lld, gem5, config, linker, *sources, *headers)
    ruyi_obj = compile_ruyi(run, run.out, new_clang, llvm_ir)
    elf = run.out / "probe_ruyi.elf"
    run.command(run.out, "link_ruyi", old_clang, *OLD_TARGET,
                "-O2", "-g", "-Wall", "-Wextra", "-Werror", "-ffreestanding", "-fno-builtin",
                "-mcmodel=medany", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                "-ffunction-sections", "-fdata-sections", "-fno-vectorize", "-fno-slp-vectorize",
                "-DCASE_CUSTOM", "-I", glue / "include", "-I", isa, "-I", check.parent,
                *sources, ruyi_obj, f"--ld-path={lld}", "-nostdlib", "-static", f"-Wl,-T,{linker}",
                "-Wl,--gc-sections", "-Wl,--build-id=none", "-o", elf)
    run.command(run.out, "gem5", gem5, "-d", run.out / "m5out", "--debug-flags=Exec",
                "--debug-file=exec.log", config, "--cpu", "minor", "--mem-size", "128MiB",
                "--cmd", elf, timeout=180)
    run.finish("GEM5_EXIT_0", gem5_backend="Ruyi-LLVM", oracle_status="NOT_RUN")


def compare_objects(run, args):
    source = args.source.resolve(strict=True)
    buddy, ruyi = source / "buddy.o", source / "ruyi.o"
    objdump = explicit_path("RUYI_OLD_BIN", "llvm-objdump")
    run.record_inputs(buddy, ruyi, objdump)
    check_comparator(run)
    result = compare(run, run.out, buddy, ruyi, objdump)
    run.write("backend_compare.json", {**result, "shared_ir_provenance": "NOT_VERIFIED"})
    run.finish("COMPARED")


def verify_ownership(run, args):
    run.stage = "verify_ownership"
    summary = []
    for directory in (args.phase2.resolve(strict=True), args.phase4.resolve(strict=True)):
        meta = directory / "run_meta.json"
        expected = json.loads(meta.read_text())["n_cases"]
        records = sorted(directory.glob("*/result.json"))
        run.record_inputs(meta, *records)
        ids = set()
        failures = []
        for path in records:
            result = json.loads(path.read_text())
            case = result["case_id"]
            if (case != path.parent.name or case in ids or result.get("owner_acquire_status") != "OK"
                    or result.get("owner_release_status") != "OK" or result.get("owner_clear_after_release") is not True):
                failures.append(str(path))
            ids.add(case)
        summary.append({"run": str(directory), "expected": expected, "found": len(records),
                        "not_ok": failures, "complete": len(ids) == len(records) == expected and expected > 0})
    run.write("ownership.json", summary)
    if any(not result["complete"] or result["not_ok"] for result in summary):
        raise ValueError("missing, duplicate, or non-OK ownership records")
    run.finish("OWNERSHIP_RECORDS_VERIFIED", cases=sum(result["found"] for result in summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    workflows = parser.add_subparsers(dest="workflow", required=True)
    dual = workflows.add_parser("dual-backend", description="Set BUDDY_BIN, RUYI_NEW_BIN and RUYI_OLD_BIN explicitly.")
    gem5 = workflows.add_parser("ruyi-gem5", description="Set RUYI_NEW_BIN, RUYI_OLD_BIN, GEM5_BIN, GEM5_CONFIG, RUNTIME_GLUE_DIR and ISA_DIR explicitly.")
    objects = workflows.add_parser("compare-objects", description="Set RUYI_OLD_BIN explicitly for llvm-objdump.")
    ownership = workflows.add_parser("verify-ownership", help="Verify ownership records without running gem5.")
    for entry, handler in ((dual, dual_backend), (gem5, ruyi_gem5), (objects, compare_objects), (ownership, verify_ownership)):
        entry.add_argument("output", type=Path, help="new directory under a workspace results parent")
        entry.set_defaults(handler=handler)
    dual.add_argument("source", type=Path, nargs="?", default=RESULTS / "phase1_dtype_probe" / "mlir")
    gem5.add_argument("llvm_ir", type=Path)
    gem5.add_argument("case", type=Path)
    objects.add_argument("source", type=Path)
    ownership.add_argument("phase2", type=Path, nargs="?", default=RESULTS / "phase2_runs" / "r7-p2-20261207T032243Z")
    ownership.add_argument("phase4", type=Path, nargs="?", default=RESULTS / "phase4_runs" / "stress_v1")
    args = parser.parse_args()
    try:
        run = Run(args.output, args.workflow)
    except (OSError, ValueError) as exc:
        print(f"setup: {exc}", file=sys.stderr)
        return 2
    try:
        args.handler(run, args)
    except (OSError, ValueError, LookupError, StructError, subprocess.SubprocessError) as exc:
        rc = (124 if isinstance(exc, subprocess.TimeoutExpired) else
              128 - exc.returncode if isinstance(exc, subprocess.CalledProcessError) and exc.returncode < 0 else
              exc.returncode if isinstance(exc, subprocess.CalledProcessError) else 1)
        message = str(exc)
        if isinstance(exc, (subprocess.TimeoutExpired, subprocess.CalledProcessError)):
            message = shlex.join(exc.cmd) + f" exited with status {rc}"
        print(f"{run.stage}: {message}", file=sys.stderr)
        run.finish("FAILED", exit_code=rc, error=message)
        return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
