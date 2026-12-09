#!/usr/bin/env bash
# Run every R7 variation case (isa/r7-variations/*.json) through the XAME Ruyi
# toolchain (run-llvm-xame.sh). Variation files are enumerated by name so that
# several variants of the same instruction are all executed.
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run-llvm-xame.sh"
CASE_DIR="${ZTT_R7_VAR_DIR:-$LAB_DIR/r7-variations}"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results/r7-var-xame}"

: "${AME_GEM5:?Please configure AME_GEM5}"
: "${LLVM_ROOT:?Please configure LLVM_ROOT}"
: "${RISCV_PREFIX:?Please configure RISCV_PREFIX}"

if [[ ! -f "$RUNNER" ]]; then
    echo "[FAIL] Missing LLVM runner: $RUNNER" >&2
    exit 2
fi
if [[ ! -d "$CASE_DIR" ]]; then
    echo "[FAIL] Case directory does not exist: $CASE_DIR" >&2
    exit 2
fi

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/r7-batch.$STAMP"
mkdir -p "$BATCH_DIR/logs"
SUMMARY="$BATCH_DIR/summary.tsv"

printf 'INSTRUCTION\tSTATUS\tEXIT_CODE\tCASE_FILE\tREPORT_DIR\tLOG\n' > "$SUMMARY"

PASS_COUNT=0
FAIL_COUNT=0
REVIEW_COUNT=0
MISSING_COUNT=0

CASE_FILES=()
while IFS= read -r -d '' f; do
    CASE_FILES+=("$f")
done < <(find "$CASE_DIR" -maxdepth 1 -name '*.json' ! -name 'manifest.json' -print0 | sort -z)

printf '%s\n' '========================================'
printf '%s\n' ' LLVM(XAME Ruyi) + AME_gem5 R7 Variation Batch'
printf 'Batch directory: %s\n' "$BATCH_DIR"
printf 'Case directory:  %s\n' "$CASE_DIR"
printf 'Total variation cases: %s\n' "${#CASE_FILES[@]}"
printf '\n'

for CASE_FILE in "${CASE_FILES[@]}"; do
    NAME="$(basename "$CASE_FILE" .json)"
    INSTRUCTION="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["instruction"])' "$CASE_FILE" 2>/dev/null || echo "?")"
    LOG="$BATCH_DIR/logs/$NAME.log"
    REPORT_DIR=""

    printf '%s\n' '----------------------------------------'
    printf '[RUN] %s (%s)\n' "$NAME" "$INSTRUCTION"
    printf '%s\n' '----------------------------------------'

    if bash "$RUNNER" case "$CASE_FILE" > "$LOG" 2>&1; then
        RC=0
    else
        RC=$?
    fi

    REPORT_DIR="$(sed -n 's/^Report directory: //p' "$LOG" | tail -1)"

    if [[ "$RC" -eq 0 ]] && grep -Fxq 'PASS case' "$LOG"; then
        STATUS="PASS"
        PASS_COUNT=$((PASS_COUNT + 1))
    elif grep -qE 'UNRESOLVED|REVIEW' "$LOG"; then
        STATUS="REVIEW"
        REVIEW_COUNT=$((REVIEW_COUNT + 1))
    else
        STATUS="FAIL"
        FAIL_COUNT=$((FAIL_COUNT + 1))
    fi

    grep -E \
        '^\[PASS\]|^PASS case|^ACTUAL |^gem5 exit:|^\[FAIL\]|^Report directory:|UNRESOLVED' \
        "$LOG" | tail -8 || true

    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$NAME" "$STATUS" "$RC" "$CASE_FILE" "$REPORT_DIR" "$LOG" >> "$SUMMARY"
    printf '\n[%s] %s (exit=%s)\n\n' "$STATUS" "$NAME" "$RC"
done

printf '%s\n' '========================================'
printf '%s\n' ' R7 VARIATION BATCH TEST SUMMARY (XAME Ruyi)'
printf '%s\n' '========================================'
printf 'PASS:    %s\n' "$PASS_COUNT"
printf 'FAIL:    %s\n' "$FAIL_COUNT"
printf 'REVIEW:  %s\n' "$REVIEW_COUNT"
printf 'MISSING: %s\n' "$MISSING_COUNT"
printf '\nSummary: %s\n' "$SUMMARY"
printf 'Logs:    %s\n' "$BATCH_DIR/logs"
printf '%s\n' '========================================'

if (( FAIL_COUNT > 0 || REVIEW_COUNT > 0 )); then
    exit 1
fi
