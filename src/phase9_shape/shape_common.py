#!/usr/bin/env python3
"""Phase 9 shared constants: tool paths, profile table, stage vocabulary.

Everything here is READ-ONLY metadata.  Tool paths are explicit (never resolved
via PATH; see AGENTS.md).  No toolchain is installed, rebuilt or modified.

The XAME profile table is transcribed from the new-Ruyi source tree
(llvm/include/llvm/Support/RISCVXAME.h) and cross-checked against the
diagnostic strings embedded in the Buddy binaries by
phase91_inventory.py.
"""
import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RECORDS = os.path.join(ROOT, "records", "phase9_shape")

# --- toolchains (explicit paths; identical to records/environment_snapshot.sha256) ---
BUDDY_BIN = "/home/dw/AME_Dialect_env/buddy-v0.1.9/bin"
NEW_RUYI_BIN = "/home/dw/AME_Dialect_env/ruyi-xame/build/bin"
NEW_RUYI_SRC = "/home/dw/AME_Dialect_env/ruyi-xame/llvm-project"
OLD_RUYI = "/home/dw/AME_gem5-ztt/toolchain/install"
AME_GEM5 = "/home/dw/AME_gem5-ztt"
GEM5 = AME_GEM5 + "/build/RISCV/gem5.opt"
GEM5_CONFIG = AME_GEM5 + "/example/ame_config.py"
RUNTIME = AME_GEM5 + "/example/common"          # crt0.S runtime.c link.ld include/
ISA_DIR = "/home/dw/AME_Dialect_testing/isa"     # historical trap.S (read-only use)

TOOLS = {
    "buddy-opt": BUDDY_BIN + "/buddy-opt",
    "buddy-translate": BUDDY_BIN + "/buddy-translate",
    "buddy-llc": BUDDY_BIN + "/buddy-llc",
    "ruyi-clang": NEW_RUYI_BIN + "/clang",
    "ruyi-llvm-mc": NEW_RUYI_BIN + "/llvm-mc",
    "ruyi-llvm-objdump": NEW_RUYI_BIN + "/llvm-objdump",
    "old-ruyi-clang": OLD_RUYI + "/bin/clang",
    "old-ruyi-ld.lld": OLD_RUYI + "/bin/ld.lld",
    "old-ruyi-llvm-objdump": OLD_RUYI + "/bin/llvm-objdump",
    "gem5.opt": GEM5,
    "ame_config.py": GEM5_CONFIG,
}

# --- candidate shapes (task sheet section 4) ---
# AME_NELEM = N*N must be a power of 4 (Ztt v0.6 section 4.1): 4, 16, 64, 256 = 4^1..4^4.
CANDIDATES = (2, 4, 8, 16)

# --- XAME implementation profiles (RISCVXAME.h) ---
#   XAMEDefaultProfile{8, 16, 8, 64}   : TileSide, MRegisters, AccRegisters, MaxElementBits
#   XAMEGem5Profile  {4, 32, 4, 128}
XAME_PROFILES = {
    "default": dict(tile_side=8, m_registers=16, acc_registers=8, max_element_bits=64,
                    ruyi_flags=["-march=rv64gc_xame"],
                    buddy_mattr="+m,+a,+f,+d,+c,+xame",
                    feature="+xame"),
    "xame-gem5": dict(tile_side=4, m_registers=32, acc_registers=4, max_element_bits=128,
                      ruyi_flags=["-march=rv64gc_xame", "-Xclang", "-target-feature", "-Xclang", "+xame-gem5"],
                      buddy_mattr="+m,+a,+f,+d,+c,+xame,+xame-gem5",
                      feature="+xame-gem5"),
}
# LLVM layer (Type.cpp) accepts only these tile sides for riscv.ztt.matrix
LLVM_ACCEPTED_SIDES = (4, 8)

# gem5 (isa.cc) hard-codes AMENLEN=4 / AMEUDSZ=32 and ignores writes to those CSRs
GEM5_AMENLEN = 4
GEM5_AMEUDSZ = 32
GEM5_MAT_CONTAINER_BITS = 2048       # MaxMatLenInBits (types.hh)
GEM5_MAT_ROW_BITS = 128              # MaxMatRowLenInBits

# --- 20 R7 instructions (same order as the task sheet, section 6) ---
INSTRUCTIONS = (
    "mcolgather.ew", "mrowgather.ew", "mcolid.ew", "mrowid.ew",
    "mcolshift.ew.x", "mrowshift.ew.x",
    "mcolzip.ew", "mrowzip.ew", "mcolunzip.ew", "mrowunzip.ew",
    "mreduceadd.col", "mreduceadd.row", "mreducemax.col", "mreducemax.row",
    "mreducemin.col", "mreducemin.row",
    "mrowscatadd.ew", "mcolscatadd.ew", "mrowscatmax.ew", "mcolscatmax.ew",
)
FAMILY = {
    "mcolgather.ew": "gather", "mrowgather.ew": "gather",
    "mcolid.ew": "id", "mrowid.ew": "id",
    "mcolshift.ew.x": "shift", "mrowshift.ew.x": "shift",
    "mcolzip.ew": "zip", "mrowzip.ew": "zip", "mcolunzip.ew": "zip", "mrowunzip.ew": "zip",
    "mreduceadd.col": "reduce", "mreduceadd.row": "reduce",
    "mreducemax.col": "reduce", "mreducemax.row": "reduce",
    "mreducemin.col": "reduce", "mreducemin.row": "reduce",
    "mrowscatadd.ew": "scatter", "mcolscatadd.ew": "scatter",
    "mrowscatmax.ew": "scatter", "mcolscatmax.ew": "scatter",
}

# --- pipeline stages, in execution order (task sheet section 4) ---
STAGES = ("SPEC_LEGAL", "DIALECT_VERIFY", "LOWER", "TRANSLATE", "BUDDY_BACKEND", "RUYI_BACKEND",
          "ASSEMBLER", "GEM5_PROFILE_MATCH", "GEM5_RUNTIME", "ORACLE")

# --- stage value vocabulary ---
#   PASS            stage produced the expected artefact
#   FAIL            tool returned non-zero WITH a diagnostic (clean rejection)
#   CRASH:<sig>     tool killed by a signal (SIGSEGV / SIGABRT / ...); NOT a normal rejection
#   NOT_RUN         deliberately not executed (with a reason)
#   MISMATCH        profile does not match the shape (no matching gem5 profile)
#   ILLEGAL         spec does not allow the shape (not used for N in CANDIDATES; see D-061a)
OK = "PASS"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_power_of_four(n):
    p = 1
    k = 0
    while p < n:
        p *= 4
        k += 1
    return p == n, k


def mlir_type(n, elem="i32"):
    """MLIR target-extension type for an N x N square (3-int-parameter form with square count 1
    is also accepted by LLVM; the 2-parameter form is what Phase 2 used and is kept here)."""
    return '!llvm.target<"riscv.ztt.matrix", %s, %d, %d>' % (elem, n, n)


def shape_facts(n):
    legal, k = is_power_of_four(n * n)
    bits = n * n * 32
    row_bits = n * 32
    return dict(
        N=n, AME_NELEM=n * n, nelem_is_power_of_4=legal, nelem_pow4_exp=k,
        INDEX_BITS=(n * n).bit_length() // 2 if n in (2, 4, 8, 16) else None,
        register_bits_i32=bits, row_bits_i32=row_bits,
        # gem5 zttTileLen checks ONLY: len*len*type.bits <= MatRegContainer bits (2048).  It does not
        # check the row width; MaxMatRowLenInBits (128) bounds MatRegContainer::row, a storage
        # dimension, and is reported separately so the two are not conflated.
        tile_bits_fit_gem5_zttTileLen=(bits <= GEM5_MAT_CONTAINER_BITS),
        row_bits_leq_gem5_MaxMatRowLenInBits=(row_bits <= GEM5_MAT_ROW_BITS),
    )
