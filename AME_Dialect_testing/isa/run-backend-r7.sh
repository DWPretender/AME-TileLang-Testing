#!/usr/bin/env bash
# Batch LLVM Backend -> AME_gem5 runner for the R7 matrix instruction cases.
# Usage:
#   ./run-backend-r7.sh                         # scan examples/ and r7-variations/
#   ./run-backend-r7.sh examples/mcolzip.ew.json # run selected case(s)
#
# The script compiles the LLVM IR test file once, then reuses that object for
# each JSON case. It regenerates case.S/case.c through case_recipe.py, replaces
# only ztt_target's hand-encoded instruction with a call to the LLVM-generated
# test function, verifies the exact instruction word, links, and runs gem5.

set -uo pipefail

LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GEM5_ROOT="${AME_GEM5:-$HOME/AME_gem5-ztt}"
LLVM_ROOT="${LLVM_ROOT:-$GEM5_ROOT/toolchain/install}"

CLANG="${CLANG:-$LLVM_ROOT/bin/clang}"
LLVM_OBJDUMP="${LLVM_OBJDUMP:-$LLVM_ROOT/bin/llvm-objdump}"
GEM5="${GEM5_BIN:-$GEM5_ROOT/build/RISCV/gem5.opt}"
RUNTIME="$GEM5_ROOT/example/common"
TEST_IR="$GEM5_ROOT/toolchain/AME_llvm/llvm/test/CodeGen/RISCV/boscztt/boscztt-intrinsics-rv64.ll"

RESULTS_ROOT="${ZTT_RESULTS:-$LAB/results}"
STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/backend-r7-batch.$STAMP"
CASES_DIR="$BATCH_DIR/cases"
SUMMARY="$BATCH_DIR/summary.tsv"

R7_INSNS=(
  mcolgather.ew
  mcolid.ew
  mcolshift.ew.x
  mcolunzip.ew
  mcolzip.ew
  mreduceadd.col
  mreduceadd.row
  mreducemax.col
  mreducemax.row
  mreducemin.col
  mreducemin.row
  mrowgather.ew
  mrowid.ew
  mrowshift.ew.x
  mrowunzip.ew
  mrowzip.ew
  mrowscatadd.ew
  mcolscatadd.ew
  mrowscatmax.ew
  mcolscatmax.ew
)

fail_setup() {
    echo "[FAIL] $*" >&2
    exit 2
}

for f in \
    "$CLANG" "$LLVM_OBJDUMP" "$GEM5" "$TEST_IR" \
    "$RUNTIME/crt0.S" "$RUNTIME/runtime.c" "$RUNTIME/link.ld" \
    "$LAB/case_recipe.py" "$LAB/encode.py" "$LAB/instructions.csv" \
    "$LAB/main.c" "$LAB/trap.S" "$LAB/case_checks.h"
do
    [[ -e "$f" ]] || fail_setup "Missing required file/tool: $f"
done

command -v python3 >/dev/null 2>&1 || fail_setup "python3 not found"
command -v timeout >/dev/null 2>&1 || fail_setup "timeout not found"

mkdir -p "$CASES_DIR" || fail_setup "Cannot create $CASES_DIR"
printf 'CASE\tINSTRUCTION\tSTATUS\tEXIT_CODE\tREPORT_DIR\n' > "$SUMMARY"

# Collect explicitly supplied cases, or discover all R7 cases in the standard
# directories. Variations are included automatically when the directory exists.
if (( $# > 0 )); then
    CASE_FILES=()
    for arg in "$@"; do
        if [[ "$arg" = /* ]]; then
            CASE_FILES+=("$arg")
        else
            CASE_FILES+=("$LAB/$arg")
        fi
    done
else
    mapfile -d '' CASE_FILES < <(
        python3 - "$LAB" <<'PY'
import json
import pathlib
import sys

lab = pathlib.Path(sys.argv[1])
allowed = {
    "mcolgather.ew", "mcolid.ew", "mcolshift.ew.x",
    "mcolunzip.ew", "mcolzip.ew",
    "mreduceadd.col", "mreduceadd.row",
    "mreducemax.col", "mreducemax.row",
    "mreducemin.col", "mreducemin.row",
    "mrowgather.ew", "mrowid.ew", "mrowshift.ew.x",
    "mrowunzip.ew", "mrowzip.ew",
    "mrowscatadd.ew", "mcolscatadd.ew",
    "mrowscatmax.ew", "mcolscatmax.ew",
}
found = set()
for root in (lab / "examples", lab / "r7-variations"):
    if not root.is_dir():
        continue
    for path in root.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        # Skip manifest files and other non-case JSON documents.
        if not isinstance(data, dict):
            continue

        instruction = data.get("instruction")
        if instruction in allowed and all(
            key in data for key in ("fields", "types", "tiles", "expect")
        ):
            found.add(path.resolve())
for path in sorted(found):
    sys.stdout.buffer.write(str(path).encode() + b"\0")
PY
    )
fi

(( ${#CASE_FILES[@]} > 0 )) || fail_setup "No R7 JSON cases found or supplied"

echo "========================================"
echo " LLVM Backend + AME_gem5 R7 Batch"
echo "========================================"
echo "Batch directory: $BATCH_DIR"
echo "Cases selected:  ${#CASE_FILES[@]}"
echo

# Build the LLVM object once. All selected test functions are retained in this
# object; --gc-sections during final linking keeps only the called function.
IR="$BATCH_DIR/backend.ame.ll"
OBJ="$BATCH_DIR/backend.o"
BACKEND_DIS="$BATCH_DIR/backend.dis"

if ! sed \
    's/, 8, 8)/, 4, 4)/g; s/_8_8t/_4_4t/g' \
    "$TEST_IR" > "$IR"; then
    fail_setup "Failed to prepare AME-compatible LLVM IR"
fi

echo "[BUILD] LLVM IR -> RISC-V object"
if ! "$CLANG" \
    --target=riscv64-unknown-elf \
    -march=rv64gcv_boscztt \
    -mboscztt-profile=ame-gem5 \
    -mabi=lp64d \
    -O0 \
    -ffunction-sections \
    -fdata-sections \
    -fno-vectorize \
    -fno-slp-vectorize \
    -c "$IR" -o "$OBJ"; then
    fail_setup "LLVM Backend object generation failed"
fi

if ! "$LLVM_OBJDUMP" \
    -d --mattr=+boscztt,+boscztt-ame-gem5 \
    "$OBJ" > "$BACKEND_DIS"; then
    fail_setup "Could not disassemble LLVM Backend object"
fi

echo "[PASS] LLVM Backend object generated: $OBJ"
echo

# Link flags mirror the already successful mcolzip runner.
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

PASS_COUNT=0
FAIL_COUNT=0
REVIEW_COUNT=0
INDEX=0

for CASE_FILE in "${CASE_FILES[@]}"; do
    INDEX=$((INDEX + 1))
    NAME="$(basename "$CASE_FILE" .json)"
    OUT="$CASES_DIR/$(printf '%03d' "$INDEX").$NAME"
    mkdir -p "$OUT"

    echo "----------------------------------------"
    echo "[RUN] $NAME"
    echo "----------------------------------------"

    if [[ ! -f "$CASE_FILE" ]]; then
        echo "[FAIL] Case file missing: $CASE_FILE"
        printf '%s\t%s\tFAIL\t127\t%s\n' "$NAME" "-" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    # This runner changes the target instruction into a function call. The
    # existing trap checker compares mepc with ztt_target, so expected-trap
    # cases need a dedicated trap-PC adaptation and are deliberately reviewed.
    if python3 - "$CASE_FILE" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
raise SystemExit(0 if d.get("expect_trap") is not None else 1)
PY
    then
        echo "[REVIEW] Expected-trap case needs backend instruction-PC handling"
        printf '%s\t%s\tREVIEW\t0\t%s\n' "$NAME" "-" "$OUT" >> "$SUMMARY"
        REVIEW_COUNT=$((REVIEW_COUNT + 1))
        continue
    fi

    # Generate fresh assembly/checker directly from this JSON case.
    if ! python3 "$LAB/case_recipe.py" "$CASE_FILE" "$OUT"; then
        echo "[FAIL] case_recipe.py failed"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "-" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    # Derive the LLVM test symbol and expected machine word from the same
    # instruction inventory used by case_recipe.py, then patch ztt_target.
    META="$(python3 - "$LAB" "$CASE_FILE" "$OUT/case.S" <<'PY'
import csv
import json
import pathlib
import re
import sys

lab = pathlib.Path(sys.argv[1])
case_path = pathlib.Path(sys.argv[2])
asm_path = pathlib.Path(sys.argv[3])

sys.path.insert(0, str(lab))
from encode import encode

case = json.loads(case_path.read_text(encoding="utf-8"))
instruction = case["instruction"]
function = "test_" + instruction.replace(".", "_")

with (lab / "instructions.csv").open(encoding="utf-8", newline="") as f:
    inventory = {row["instruction"]: row for row in csv.DictReader(f)}
if instruction not in inventory:
    raise SystemExit(f"[FAIL] Instruction not found in instructions.csv: {instruction}")

expected = encode(inventory[instruction], case["fields"])
lines = asm_path.read_text(encoding="utf-8").splitlines()
labels = [i for i, line in enumerate(lines) if line.strip() == "ztt_target:"]
if len(labels) != 1:
    raise SystemExit(f"[FAIL] Expected one ztt_target label, found {len(labels)}")

target_index = labels[0] + 1
if target_index >= len(lines):
    raise SystemExit("[FAIL] ztt_target has no instruction")
m = re.match(r"^\s*\.4byte\s+0x([0-9a-fA-F]{8})\s+#\s*(\S+)\s*$",
             lines[target_index])
if not m:
    raise SystemExit("[FAIL] ztt_target is not followed by a recipe .4byte instruction")
recipe_word = int(m.group(1), 16)
recipe_instruction = m.group(2)
if recipe_instruction != instruction:
    raise SystemExit(
        f"[FAIL] ztt_target instruction mismatch: {recipe_instruction} != {instruction}"
    )
if recipe_word != expected:
    raise SystemExit(
        f"[FAIL] case_recipe encoding mismatch: 0x{recipe_word:08x} != 0x{expected:08x}"
    )

replacement = [
    "addi sp, sp, -16",
    "sd ra, 8(sp)",
    f"call {function}",
    "ld ra, 8(sp)",
    "addi sp, sp, 16",
]
lines[target_index:target_index + 1] = replacement
asm_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{instruction}\t{function}\t0x{expected:08x}")
PY
)"
    if [[ $? -ne 0 || -z "$META" ]]; then
        echo "[FAIL] Could not prepare LLVM backend call"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "-" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    IFS=$'\t' read -r INSN FUNC EXPECTED_WORD <<< "$META"
    echo "[INFO] Instruction: $INSN"
    echo "[INFO] LLVM function: $FUNC"
    echo "[INFO] Expected encoding: $EXPECTED_WORD"

    # Confirm the LLVM test IR contains the expected function definition.
    if ! grep -Eq "^[[:space:]]*define .*@${FUNC}\\(" "$IR"; then
        echo "[FAIL] LLVM IR function not found: $FUNC"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    # Verify the exact 32-bit instruction word inside the corresponding LLVM
    # function, not merely the presence of the mnemonic elsewhere in the file.
    if ! python3 - "$BACKEND_DIS" "$FUNC" "$INSN" "$EXPECTED_WORD" <<'PY'
import re
import sys

path, function, instruction, expected = sys.argv[1:]
expected_value = int(expected, 16)
in_function = False
function_seen = False
matches = []

label_re = re.compile(r"^\s*[0-9a-fA-F]+\s+<([^>]+)>:")
word_re = re.compile(
    r"^\s*[0-9a-fA-F]+:\s+([0-9a-fA-F]{8})\s+.*"
)

with open(path, encoding="utf-8") as f:
    for line in f:
        label = label_re.match(line)
        if label:
            in_function = label.group(1) == function
            function_seen |= in_function
            continue
        if in_function and re.search(r"(?<![\w.])" + re.escape(instruction) + r"(?![\w.])", line):
            m = word_re.match(line)
            if m:
                matches.append(int(m.group(1), 16))

if not function_seen:
    print(f"[FAIL] Function symbol not found in object: {function}", file=sys.stderr)
    raise SystemExit(1)
if len(matches) != 1:
    print(
        f"[FAIL] Expected exactly one {instruction} in {function}, found {len(matches)}",
        file=sys.stderr,
    )
    raise SystemExit(1)
if matches[0] != expected_value:
    print(
        f"[FAIL] Encoding mismatch in {function}: "
        f"LLVM=0x{matches[0]:08x}, case=0x{expected_value:08x}",
        file=sys.stderr,
    )
    raise SystemExit(1)
print(f"[PASS] {function}: {instruction} encoding 0x{expected_value:08x}")
PY
    then
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    ELF="$OUT/probe.elf"
    if ! "$CLANG" \
        "${common_flags[@]}" \
        "$RUNTIME/crt0.S" \
        "$RUNTIME/runtime.c" \
        "$LAB/main.c" \
        "$LAB/trap.S" \
        "$OUT/case.S" \
        "$OUT/case.c" \
        "$OBJ" \
        "${link_flags[@]}" \
        -o "$ELF" >"$OUT/link.log" 2>&1; then
        echo "[FAIL] Runtime + LLVM object linking; see $OUT/link.log"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi
    echo "[PASS] ELF linked"

    if ! "$LLVM_OBJDUMP" \
        -d --mattr=+boscztt,+boscztt-ame-gem5 \
        "$ELF" > "$OUT/probe.dis"; then
        echo "[FAIL] Final ELF disassembly"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    if ! grep -q "$INSN" "$OUT/probe.dis"; then
        echo "[FAIL] Target instruction missing from final ELF"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi
    echo "[PASS] Final ELF contains $INSN"

    CMDLINE="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$ELF")"
    DEBUG_ARGS=()
    if [[ "${ZTT_TRACE:-1}" == 1 ]]; then
        DEBUG_ARGS=(--debug-flags=Exec --debug-file=exec.log)
    fi

    RUN_STATUS=0
    if timeout "${ZTT_TIMEOUT:-60s}" \
        "$GEM5" \
        -d "$OUT/m5out" \
        "${DEBUG_ARGS[@]}" \
        "$GEM5_ROOT/example/ame_config.py" \
        --cpu minor \
        --mem-size 128MiB \
        --cmd "$CMDLINE" \
        2>&1 | tee "$OUT/run.log"; then
        RUN_STATUS=0
    else
        RUN_STATUS=$?
    fi

    sed -n 's/^ACTUAL //p' "$OUT/run.log" > "$OUT/actual.txt"

    if (( RUN_STATUS != 0 )); then
        echo "[FAIL] AME_gem5 execution (exit=$RUN_STATUS)"
        printf '%s\t%s\tFAIL\t%s\t%s\n' "$NAME" "$INSN" "$RUN_STATUS" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    if ! grep -Fxq "PASS case" "$OUT/run.log"; then
        echo "[FAIL] No guest PASS marker"
        printf '%s\t%s\tFAIL\t2\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        continue
    fi

    echo "[PASS] LLVM Backend + AME_gem5: $INSN"
    printf '%s\t%s\tPASS\t0\t%s\n' "$NAME" "$INSN" "$OUT" >> "$SUMMARY"
    PASS_COUNT=$((PASS_COUNT + 1))
    echo "Report directory: $OUT"
    echo
done

echo "========================================"
echo " R7 BACKEND BATCH SUMMARY"
echo "========================================"
echo "PASS:   $PASS_COUNT"
echo "FAIL:   $FAIL_COUNT"
echo "REVIEW: $REVIEW_COUNT"
echo "TOTAL:  ${#CASE_FILES[@]}"
echo
echo "Summary: $SUMMARY"
echo "Reports: $CASES_DIR"
echo "LLVM object: $OBJ"
echo "========================================"

if (( FAIL_COUNT > 0 )); then
    exit 1
fi
if (( PASS_COUNT == 0 )); then
    exit 2
fi
exit 0
