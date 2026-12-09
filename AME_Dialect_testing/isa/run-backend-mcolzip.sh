#!/usr/bin/env bash
set -euo pipefail

LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

GEM5_ROOT="${AME_GEM5:-$HOME/AME_gem5-ztt}"
LLVM_ROOT="${LLVM_ROOT:-$GEM5_ROOT/toolchain/install}"

CLANG="$LLVM_ROOT/bin/clang"
LLVM_OBJDUMP="$LLVM_ROOT/bin/llvm-objdump"

GEM5="$GEM5_ROOT/build/RISCV/gem5.opt"
RUNTIME="$GEM5_ROOT/example/common"

# Original, already-tested mcolzip case.
BASE="${1:-$LAB/results/llvm.st8cV0}"

for f in \
    "$CLANG" \
    "$LLVM_OBJDUMP" \
    "$GEM5" \
    "$RUNTIME/crt0.S" \
    "$RUNTIME/runtime.c" \
    "$RUNTIME/link.ld" \
    "$BASE/case.S" \
    "$BASE/case.c" \
    "$LAB/main.c" \
    "$LAB/trap.S" \
    "$LAB/case_checks.h"
do
    [[ -e "$f" ]] || {
        echo "[FAIL] Missing: $f"
        exit 2
    }
done

mkdir -p "$LAB/results"

OUT="$(mktemp -d "$LAB/results/backend-mcolzip.XXXXXX")"

IR="$OUT/backend.ame.ll"
OBJ="$OUT/backend.o"
ELF="$OUT/probe.elf"

echo "========================================"
echo " LLVM Backend + AME_gem5: mcolzip.ew"
echo "========================================"
echo "Output: $OUT"

# 1. Prepare AME-compatible 4x4 LLVM IR.
TEST="$GEM5_ROOT/toolchain/AME_llvm/llvm/test/CodeGen/RISCV/boscztt/boscztt-intrinsics-rv64.ll"

sed \
  's/, 8, 8)/, 4, 4)/g; s/_8_8t/_4_4t/g' \
  "$TEST" > "$IR"

echo "[PASS] Prepared LLVM IR"

# 2. Copy original test files.
cp "$BASE/case.S" "$OUT/case.S"
cp "$BASE/case.c" "$OUT/case.c"

# 3. Replace ONLY the mcolzip instruction.
#    Save and restore ra around the LLVM-generated function call.
python3 - "$OUT/case.S" <<'PY'
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
src = p.read_text()

old = ".4byte 0xc410002b # mcolzip.ew"

new = """addi sp, sp, -16
sd ra, 8(sp)
call test_mcolzip_ew
ld ra, 8(sp)
addi sp, sp, 16"""

if src.count(old) != 1:
    raise SystemExit(
        f"[FAIL] Expected exactly one mcolzip instruction, found {src.count(old)}"
    )

p.write_text(src.replace(old, new))

print("[PASS] Replaced manual mcolzip encoding")
PY

# 4. LLVM IR -> RISC-V object.
"$CLANG" \
    --target=riscv64-unknown-elf \
    -march=rv64gcv_boscztt \
    -mboscztt-profile=ame-gem5 \
    -mabi=lp64d \
    -O0 \
    -ffunction-sections \
    -fdata-sections \
    -fno-vectorize \
    -fno-slp-vectorize \
    -c "$IR" \
    -o "$OBJ"

echo "[PASS] LLVM Backend object generation"

# 5. Verify actual machine instruction.
"$LLVM_OBJDUMP" \
    -d --mattr=+boscztt,+boscztt-ame-gem5 \
    "$OBJ" > "$OUT/backend.dis"

grep -n -B 2 -A 3 'mcolzip.ew' "$OUT/backend.dis"

grep -q 'mcolzip.ew' "$OUT/backend.dis" || {
    echo "[FAIL] LLVM object has no mcolzip instruction"
    exit 2
}

echo "[PASS] LLVM-generated mcolzip verified"

# 6. Link LLVM object with original AME runtime and test.
common_flags=(
    --target=riscv64-unknown-elf
    -march=rv64gcv_boscztt
    -mboscztt-profile=ame-gem5
    -mabi=lp64d
    -O2 -g
    -Wall -Wextra -Werror
    -ffreestanding
    -fno-builtin
    -mcmodel=medany
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
    -ffunction-sections
    -fdata-sections
    -fno-vectorize
    -fno-slp-vectorize
    -DCASE_CUSTOM
    -I"$RUNTIME/include"
    -I"$LAB"
)

link_flags=(
    -fuse-ld=lld
    -nostdlib
    -static
    -Wl,-T,"$RUNTIME/link.ld"
    -Wl,--gc-sections
    -Wl,--build-id=none
)

"$CLANG" \
    "${common_flags[@]}" \
    "$RUNTIME/crt0.S" \
    "$RUNTIME/runtime.c" \
    "$LAB/main.c" \
    "$LAB/trap.S" \
    "$OUT/case.S" \
    "$OUT/case.c" \
    "$OBJ" \
    "${link_flags[@]}" \
    -o "$ELF"

echo "[PASS] LLVM + AME runtime linking"

# 7. Inspect final ELF.
file "$ELF"

"$LLVM_OBJDUMP" \
    -d --mattr=+boscztt,+boscztt-ame-gem5 \
    "$ELF" > "$OUT/probe.dis"

echo
echo "========== Final ELF: mcolzip =========="

grep -n -B 3 -A 5 'mcolzip.ew' "$OUT/probe.dis"

# 8. Execute on AME_gem5.
cmdline="$(python3 -c \
    'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$ELF")"

echo
echo "========== Running AME_gem5 =========="

run_status=0

if timeout "${ZTT_TIMEOUT:-60s}" \
    "$GEM5" \
    -d "$OUT/m5out" \
    --debug-flags=Exec \
    --debug-file=exec.log \
    "$GEM5_ROOT/example/ame_config.py" \
    --cpu minor \
    --mem-size 128MiB \
    --cmd "$cmdline" \
    2>&1 | tee "$OUT/run.log"
then
    run_status=0
else
    run_status=$?
fi

sed -n 's/^ACTUAL //p' "$OUT/run.log" > "$OUT/actual.txt"

if (( run_status != 0 )); then
    echo "[FAIL] AME_gem5 execution (exit=$run_status)"
    echo "See $OUT/run.log"
    exit "$run_status"
fi

if ! grep -Fxq "PASS case" "$OUT/run.log"; then
    echo "[FAIL] No guest PASS marker"
    exit 2
fi

echo
echo "========================================"
echo "[PASS] LLVM Backend + AME_gem5 mcolzip"
echo "Report directory: $OUT"
echo "========================================"
