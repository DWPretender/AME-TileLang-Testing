#!/usr/bin/env bash
# Run all 20 R7 AME Dialect probes:
#   pilot/run.sh verify -> pilot/run.sh lower -> buddy-llc -> grep assembly
#
# Put this script in the AME_Dialect_testing project root, alongside pilot/.

set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PILOT_RUN="${PILOT_RUN:-$PROJECT_ROOT/pilot/run.sh}"
BUDDY_BIN="${BUDDY_BIN:-$HOME/AME_Dialect_env/buddy-v0.1.8/bin}"
BUDDY_MATTR="${BUDDY_MATTR:-+m,+xame,+xame-gem5}"
LLC_TIMEOUT="${BUDDY_LLC_TIMEOUT:-60s}"
RESULTS_ROOT="${R7_RESULTS_ROOT:-$PROJECT_ROOT/results}"

# All 20 R7 instructions, in the same order used by the R7 batch tests.
R7_INSNS=(
    "mcolgather.ew"
    "mcolid.ew"
    "mcolshift.ew.x"
    "mcolunzip.ew"
    "mcolzip.ew"
    "mreduceadd.col"
    "mreduceadd.row"
    "mreducemax.col"
    "mreducemax.row"
    "mreducemin.col"
    "mreducemin.row"
    "mrowgather.ew"
    "mrowid.ew"
    "mrowshift.ew.x"
    "mrowunzip.ew"
    "mrowzip.ew"
    "mrowscatadd.ew"
    "mcolscatadd.ew"
    "mrowscatmax.ew"
    "mcolscatmax.ew"
)

fail_setup() {
    echo "[FAIL] $*" >&2
    exit 2
}

for tool in buddy-opt buddy-translate buddy-llc; do
    [[ -x "$BUDDY_BIN/$tool" ]] || \
        fail_setup "Cannot execute $BUDDY_BIN/$tool (check BUDDY_BIN)"
done

[[ -f "$PILOT_RUN" ]] || \
    fail_setup "Cannot find $PILOT_RUN; put this script in the project root"
command -v timeout >/dev/null 2>&1 || fail_setup "timeout command not found"
command -v find >/dev/null 2>&1 || fail_setup "find command not found"
command -v grep >/dev/null 2>&1 || fail_setup "grep command not found"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/r7-ame-dialect-20.$STAMP"
mkdir -p "$BATCH_DIR" || fail_setup "Cannot create $BATCH_DIR"

SUMMARY="$BATCH_DIR/summary.tsv"
printf 'NO\tINSTRUCTION\tSTATUS\tVERIFY\tLOWER\tINTRINSIC\tLLC\tASM_MATCH\tMLIR_FILE\tRESULT_DIR\n' \
    > "$SUMMARY"

PASS_COUNT=0
FAIL_COUNT=0
MISSING_COUNT=0

# Find the source MLIR for one instruction. Prefer source files outside results/.
# If an original source is no longer present, fall back to pilot/run.sh's
# preserved input.mlir copies in earlier result directories.
resolve_mlir() {
    local mnemonic="$1"
    local function_name="${mnemonic//./_}"
    local file
    local matches=()

    while IFS= read -r -d '' file; do
        if grep -Fq "ame.${mnemonic}" "$file" &&
           grep -Eq "func\.func[[:space:]]+@probe_${function_name}([[:space:]]|\()" "$file"; then
            matches+=("$file")
        fi
    done < <(
        find "$PROJECT_ROOT" \
            -type d \( -name .git -o -name build -o -name results -o -name __pycache__ \) -prune -o \
            -type f -name '*.mlir' -print0 2>/dev/null
    )

    # Fallback for the first manually tested probes if only their preserved
    # input.mlir copies remain in results/<case>/.
    if (( ${#matches[@]} == 0 )); then
        while IFS= read -r -d '' file; do
            if grep -Fq "ame.${mnemonic}" "$file" &&
               grep -Eq "func\.func[[:space:]]+@probe_${function_name}([[:space:]]|\()" "$file"; then
                matches+=("$file")
            fi
        done < <(
            find "$RESULTS_ROOT" -type f -name input.mlir -print0 2>/dev/null
        )
    fi

    if (( ${#matches[@]} == 1 )); then
        printf '%s\n' "${matches[0]}"
        return 0
    elif (( ${#matches[@]} > 1 )); then
        echo "[AMBIGUOUS] More than one MLIR source found for $mnemonic:" >&2
        printf '  %s\n' "${matches[@]}" >&2
        return 2
    fi

    return 1
}

echo "============================================================"
echo " R7 AME Dialect: all 20 instructions"
echo "============================================================"
echo "Project:  $PROJECT_ROOT"
echo "Buddy:    $BUDDY_BIN"
echo "MAttr:    $BUDDY_MATTR"
echo "Results:  $BATCH_DIR"
echo

for index in "${!R7_INSNS[@]}"; do
    number=$((index + 1))
    mnemonic="${R7_INSNS[$index]}"
    function_name="${mnemonic//./_}"
    case_name="$(printf '%02d' "$number").${function_name}"
    case_dir="$BATCH_DIR/$case_name"
    lower_dir="$case_dir/lower"

    mkdir -p "$case_dir"

    status="FAIL"
    verify_rc="NA"
    lower_rc="NA"
    intrinsic="NO"
    llc_rc="NA"
    asm_match="NO"
    mlir_file=""

    echo "------------------------------------------------------------"
    printf '[%02d/20] %s\n' "$number" "$mnemonic"
    echo "------------------------------------------------------------"

    if mlir_file="$(resolve_mlir "$mnemonic")"; then
        echo "[SOURCE] $mlir_file"
    else
        resolve_rc=$?
        if (( resolve_rc == 2 )); then
            status="AMBIGUOUS_SOURCE"
        else
            status="MISSING_SOURCE"
        fi
        MISSING_COUNT=$((MISSING_COUNT + 1))
        echo "[FAIL] Cannot resolve one unique MLIR source for $mnemonic"
        printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
            "$number" "$mnemonic" "$status" "$verify_rc" "$lower_rc" \
            "$intrinsic" "$llc_rc" "$asm_match" "$mlir_file" "$case_dir" \
            >> "$SUMMARY"
        continue
    fi

    # 1. Verify the hand-written MLIR.
    if bash "$PILOT_RUN" verify "$mlir_file" \
        > "$case_dir/verify.log" 2>&1; then
        verify_rc=0
        echo "[PASS] verify"
    else
        verify_rc=$?
        status="VERIFY_FAIL"
        echo "[FAIL] verify (exit=$verify_rc)"
        tail -40 "$case_dir/verify.log" || true
    fi

    # 2. Lower AME Dialect -> LLVM dialect -> LLVM IR.
    if [[ "$verify_rc" == "0" ]]; then
        if bash "$PILOT_RUN" lower "$mlir_file" "$lower_dir" \
            > "$case_dir/lower-wrapper.log" 2>&1; then
            lower_rc=0
            echo "[PASS] lower/translate"
        else
            lower_rc=$?
            status="LOWER_FAIL"
            echo "[FAIL] lower/translate (exit=$lower_rc)"
            tail -50 "$case_dir/lower-wrapper.log" || true
        fi
    fi

    # 3. Check the expected intrinsic directly. Do not use pilot/run.sh's
    # legacy 'call void @llvm.riscv.buddy.' diagnostic: this project emits
    # @llvm.riscv.ztt.* intrinsics with matrix/aggregate return types.
    if [[ "$verify_rc" == "0" && "$lower_rc" == "0" ]]; then
        if [[ -s "$lower_dir/buddy.ll" ]] &&
           grep -Fq "@llvm.riscv.ztt.${mnemonic}" "$lower_dir/buddy.ll"; then
            intrinsic="YES"
            echo "[PASS] LLVM intrinsic: llvm.riscv.ztt.${mnemonic}"
        else
            status="INTRINSIC_MISSING"
            echo "[FAIL] Expected intrinsic not found: llvm.riscv.ztt.${mnemonic}"
            grep -nE 'llvm\.riscv\.(ztt|buddy)\.' "$lower_dir/buddy.ll" \
                2>/dev/null | head -30 || true
        fi
    fi

    # 4. Generate target assembly with the XAME gem5 profile.
    if [[ "$intrinsic" == "YES" ]]; then
        asm="$lower_dir/stock-xame-gem5.s"
        llc_log="$lower_dir/stock-xame-gem5.log"

        (
            ulimit -c 0
            timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" \
                "$lower_dir/buddy.ll" \
                -filetype=asm \
                -mtriple=riscv64 \
                -target-abi=lp64d \
                -mattr="$BUDDY_MATTR" \
                -o "$asm"
        ) > "$llc_log" 2>&1
        llc_rc=$?

        if [[ "$llc_rc" == "0" && -s "$asm" ]]; then
            echo "[PASS] buddy-llc"
            # 5. Confirm that the target instruction was actually selected.
            if grep -nF -- "$mnemonic" "$asm" > "$case_dir/asm-match.txt"; then
                asm_match="YES"
                status="PASS"
                PASS_COUNT=$((PASS_COUNT + 1))
                echo "[PASS] assembly contains $mnemonic"
                cat "$case_dir/asm-match.txt"
            else
                status="ASM_MISSING"
                FAIL_COUNT=$((FAIL_COUNT + 1))
                echo "[FAIL] Assembly generated, but $mnemonic was not found"
                tail -40 "$asm" || true
            fi
        else
            status="LLC_FAIL"
            FAIL_COUNT=$((FAIL_COUNT + 1))
            echo "[FAIL] buddy-llc (exit=$llc_rc)"
            tail -60 "$llc_log" || true
        fi
    elif [[ "$status" == "VERIFY_FAIL" ||
            "$status" == "LOWER_FAIL" ||
            "$status" == "INTRINSIC_MISSING" ]]; then
        FAIL_COUNT=$((FAIL_COUNT + 1))
    fi

    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$number" "$mnemonic" "$status" "$verify_rc" "$lower_rc" \
        "$intrinsic" "$llc_rc" "$asm_match" "$mlir_file" "$case_dir" \
        >> "$SUMMARY"

    printf '[RESULT] %s: %s\n\n' "$mnemonic" "$status"
done

echo "============================================================"
echo " R7 AME DIALECT - FINAL SUMMARY"
echo "============================================================"
echo "Total:   ${#R7_INSNS[@]}"
echo "PASS:    $PASS_COUNT"
echo "FAIL:    $FAIL_COUNT"
echo "MISSING: $MISSING_COUNT"
echo "Summary: $SUMMARY"
echo "Results: $BATCH_DIR"
echo "============================================================"

if (( FAIL_COUNT > 0 || MISSING_COUNT > 0 )); then
    exit 1
fi

exit 0
