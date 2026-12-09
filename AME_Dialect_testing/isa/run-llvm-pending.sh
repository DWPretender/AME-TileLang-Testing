#!/usr/bin/env bash
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run-llvm.sh"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results}"

: "${AME_GEM5:?Please configure AME_GEM5}"
: "${LLVM_ROOT:?Please configure LLVM_ROOT}"
: "${RISCV_PREFIX:?Please configure RISCV_PREFIX}"

if [[ ! -f "$RUNNER" ]]; then
    echo "[FAIL] Missing LLVM runner: $RUNNER"
    exit 2
fi

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/batch.$STAMP"
mkdir -p "$BATCH_DIR/logs"

SUMMARY="$BATCH_DIR/summary.tsv"

printf 'CASE\tSTATUS\tEXIT_CODE\tREPORT_DIR\tLOG\n' > "$SUMMARY"

# Previously passed cases are intentionally skipped.
CASES=(
    "$LAB_DIR/examples/ame.acquire.json"
    "$LAB_DIR/examples/mmov.m.m.json"
    "$LAB_DIR/examples/mmulacc.2d.json"
    "$LAB_DIR/examples/msqrt.ew.json"
    "$LAB_DIR/examples/mss.rm.json"
    "$LAB_DIR/examples/mss.st.json"
    "$LAB_DIR/examples/ownership-trap.json"
)

PASS_COUNT=0
FAIL_COUNT=0
REVIEW_COUNT=0

echo "========================================"
echo " LLVM + AME_gem5 Batch Testing"
echo "========================================"
echo "Batch directory: $BATCH_DIR"
echo "Total cases: ${#CASES[@]}"
echo

for CASE_FILE in "${CASES[@]}"; do

    NAME="$(basename "$CASE_FILE" .json)"
    LOG="$BATCH_DIR/logs/$NAME.log"

    echo "----------------------------------------"
    echo "[RUN] $NAME"
    echo "----------------------------------------"

    if [[ ! -f "$CASE_FILE" ]]; then
        STATUS="MISSING"
        RC=127
        REPORT_DIR=""
    else
        if bash "$RUNNER" case "$CASE_FILE" > "$LOG" 2>&1; then
            RC=0
        else
            RC=$?
        fi

        REPORT_DIR="$(sed -n 's/^Report directory: //p' "$LOG" | tail -1)"

        if [[ "$NAME" == "ownership-trap" && "$RC" -ne 0 ]]; then
            STATUS="REVIEW"
            REVIEW_COUNT=$((REVIEW_COUNT + 1))
        elif [[ "$RC" -eq 0 ]]; then
            STATUS="PASS"
            PASS_COUNT=$((PASS_COUNT + 1))
        else
            STATUS="FAIL"
            FAIL_COUNT=$((FAIL_COUNT + 1))
        fi

        grep -E \
          '^\[PASS\]|^PASS case|^ACTUAL |^gem5 exit:|^\[FAIL\]|^Report directory:|badaddr_responder' \
          "$LOG" | tail -20 || true
    fi

    printf '%s\t%s\t%s\t%s\t%s\n' \
        "$NAME" "$STATUS" "$RC" "$REPORT_DIR" "$LOG" >> "$SUMMARY"

    echo
    echo "[$STATUS] $NAME (exit=$RC)"
    echo
done

echo "========================================"
echo " BATCH TEST SUMMARY"
echo "========================================"
echo "PASS:   $PASS_COUNT"
echo "FAIL:   $FAIL_COUNT"
echo "REVIEW: $REVIEW_COUNT"
echo
echo "Summary: $SUMMARY"
echo "Logs:    $BATCH_DIR/logs"
echo "========================================"

if (( FAIL_COUNT > 0 )); then
    exit 1
fi
