#!/usr/bin/env python3
"""Frozen build configurations for the Ruyi full gem5 acceptance.

Single source of truth for every compiler / linker / simulator argument used by
scripts/run_ruyi_gem5_acceptance.py.  Nothing here is guessed: each value is
either taken from the already-verified Ruyi ELF smoke configuration
(scripts/backend_workflows.py::ruyi_gem5, records/gem5_e2e_20261208T041023Z/smoke-*/
commands.jsonl) or from the frozen batch compile record
(results/r7-e2e-20261208T041023Z/phase*/run_meta.json).  See PROVENANCE.

CONFIG_A  LEGACY_VERIFIED_HYBRID   historical baseline (3/3 smoke PASS).
    probe object : NEW Ruyi clang (xame profile) + integrated assembler
    glue + link  : ONE driver invocation of the OLD Ruyi bare-metal clang
                   (boscztt profile) with --ld-path=<OLD ld.lld>
    NOT reported as satisfying task §5.3.

CONFIG_B  FULL_NEW_RUYI_XAME      formal full-run configuration.
    probe object : NEW Ruyi clang (xame profile) + integrated assembler  (same as A)
    glue + link  : ONE driver invocation of the NEW Ruyi clang (xame profile)
                   with --ld-path=<NEW ld.lld>
    Glue sources, headers, linker script, flags: byte-identical to A.

Both configurations share: the same frozen buddy.ll, the same check.c / inputs.json /
case.json, the same Oracle, and the same gem5 command line.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW_BIN = Path("/home/dw/AME_Dialect_env/ruyi-xame/build/bin")
OLD_BIN = Path("/home/dw/AME_gem5-ztt/toolchain/install/bin")
GEM5 = Path("/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt")
GEM5_CONFIG = Path("/home/dw/AME_gem5-ztt/example/ame_config.py")
GLUE = Path("/home/dw/AME_gem5-ztt/example/common")
ISA = Path("/home/dw/AME_Dialect_testing/isa")
FROZEN_SUITE = ROOT / "results" / "r7-e2e-20261208T041023Z"   # read-only source of the shared .ll

# --- target profiles (verbatim) ---------------------------------------------------------------
TARGET = "--target=riscv64-unknown-elf"
# run_meta.commands.new_ruyi_ir / new_ruyi_asm ; backend_workflows.NEW_TARGET
XAME = (TARGET, "-march=rv64gc_xame", "-Xclang", "-target-feature", "-Xclang", "+xame-gem5", "-mabi=lp64d")
# run_meta.commands.old_ruyi_march ; backend_workflows.OLD_TARGET
BOSCZTT = (TARGET, "-march=rv64gcv_boscztt", "-mboscztt-profile=ame-gem5", "-mabi=lp64d")

# --- probe object (identical in A and B; Ruyi clang in both) -----------------------------------
IR_FLAGS = ("-mcmodel=medany", "-O2", "-Wno-override-module", "-x", "ir", "-S")
ASM_FLAGS = ("-c",)

# --- glue + link: ONE driver invocation, flags verbatim from the verified smoke command ------
GLUE_CFLAGS = ("-O2", "-g", "-Wall", "-Wextra", "-Werror", "-ffreestanding", "-fno-builtin",
               "-mcmodel=medany", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
               "-ffunction-sections", "-fdata-sections", "-fno-vectorize", "-fno-slp-vectorize",
               "-DCASE_CUSTOM")
LINK_TAIL = ("-nostdlib", "-static", "-Wl,-T,{link_ld}", "-Wl,--gc-sections", "-Wl,--build-id=none")

# --- simulator (identical to the Buddy batch and the Ruyi smoke) ------------------------------
GEM5_CMD = ("-d", "{m5out}", "--debug-flags=Exec", "--debug-file=exec.log", str(GEM5_CONFIG),
            "--cpu", "minor", "--mem-size", "128MiB", "--cmd", "{elf}")
GEM5_TIMEOUT_S = 180          # backend_workflows.Run.command default used by the verified smoke
TOOL_TIMEOUT_S = 120

GLUE_SOURCES = (GLUE / "crt0.S", GLUE / "runtime.c", ISA / "main.c", ISA / "trap.S")
GLUE_HEADERS = (GLUE / "include", ISA)
LINK_LD = GLUE / "link.ld"
INPUT_FILES = ("input.with-ownership.mlir", "case.json", "inputs.json", "check.c")

# Provenance of the glue objects: -save-temps makes the driver keep the very objects it compiles and
# links (crt0.o, runtime.o, main.o, trap.o, check.o) instead of deleting them; -v prints the ld.lld
# invocation, which names every input object.  Verified: the linked ELF's loadable sections are
# byte-identical with and without these two options (they change bookkeeping, not code generation).
PROVENANCE_FLAGS = ("-save-temps", "-v")

CONFIGS = {
    "A": {
        "name": "LEGACY_VERIFIED_HYBRID",
        "probe_clang": NEW_BIN / "clang",
        "driver": OLD_BIN / "clang", "driver_target": BOSCZTT, "ld_path": OLD_BIN / "ld.lld",
        "role": "historical verified baseline (3/3 smoke PASS); NOT reported as §5.3-complete",
    },
    "B": {
        "name": "FULL_NEW_RUYI_XAME",
        "probe_clang": NEW_BIN / "clang",
        "driver": NEW_BIN / "clang", "driver_target": XAME, "ld_path": NEW_BIN / "ld.lld",
        "role": "formal full-run configuration",
    },
}

PROVENANCE = {
    "XAME": "run_meta.json:commands.new_ruyi_ir/new_ruyi_asm; backend_workflows.NEW_TARGET; verified by the 3/3 Ruyi smoke",
    "BOSCZTT": "run_meta.json:commands.old_ruyi_march; backend_workflows.OLD_TARGET",
    "IR_FLAGS": "run_meta.json:commands.new_ruyi_ir (-mcmodel=medany -O2 -Wno-override-module -x ir -S)",
    "GLUE_CFLAGS": "run_meta.json:commands.link_flags and smoke commands.jsonl link_ruyi (identical list)",
    "LINK_TAIL": "smoke commands.jsonl link_ruyi (-nostdlib -static -Wl,-T -Wl,--gc-sections -Wl,--build-id=none)",
    "GEM5_CMD": "smoke commands.jsonl gem5 (minor CPU, 128MiB, Exec trace); same as the Buddy batch",
    "A": "scripts/backend_workflows.py::ruyi_gem5 (the configuration that produced the 3/3 smoke PASS)",
    "B.driver_target": "CONFIG_B requirement (user decision): every target-side object built by the new Ruyi toolchain; profile = the verified XAME profile, not guessed",
}


def source_paths(case_dir):
    """Glue sources in the verified order, then the case's own check.c."""
    return (*GLUE_SOURCES, Path(case_dir) / "check.c")


def commands(config, llvm_ir, case_dir, out_dir):
    """Ordered (stage, argv) list for one case under `config` ('A' or 'B').

    Stages: ruyi_ir, ruyi_asm, link  (the link is ONE driver invocation, exactly like the verified smoke).
    """
    c = CONFIGS[config]
    out_dir = Path(out_dir)
    asm, obj, elf = out_dir / "ruyi.s", out_dir / "ruyi.o", out_dir / "probe_ruyi.elf"
    include = [part for header in (*GLUE_HEADERS, Path(case_dir)) for part in ("-I", header)]
    return [
        ("ruyi_ir", [c["probe_clang"], *XAME, *IR_FLAGS, llvm_ir, "-o", asm]),
        ("ruyi_asm", [c["probe_clang"], *XAME, *ASM_FLAGS, asm, "-o", obj]),
        ("link", [c["driver"], *c["driver_target"], *GLUE_CFLAGS, *include, *source_paths(case_dir), obj,
                  f"--ld-path={c['ld_path']}", *PROVENANCE_FLAGS,
                  *[x.format(link_ld=LINK_LD) for x in LINK_TAIL], "-o", elf]),
    ], obj, elf


def gem5_command(elf, m5out):
    return [GEM5] + [x.format(m5out=m5out, elf=elf) for x in GEM5_CMD]
