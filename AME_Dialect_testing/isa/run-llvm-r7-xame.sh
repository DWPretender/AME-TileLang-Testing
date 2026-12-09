#!/usr/bin/env bash
# Run one LLVM + AME_gem5 JSON case for each of the 20 R7 instructions.
# Case files are discovered by their top-level JSON "instruction" field, so
# they may live in isa/examples/ or elsewhere under ZTT_R7_CASE_DIR.
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run-llvm-xame.sh"
CASE_ROOT="${ZTT_R7_CASE_DIR:-$LAB_DIR}"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results}"

: "${AME_GEM5:?Please configure AME_GEM5}"
: "${LLVM_ROOT:?Please configure LLVM_ROOT}"
: "${RISCV_PREFIX:?Please configure RISCV_PREFIX}"

if [[ ! -f "$RUNNER" ]]; then
    echo "[FAIL] Missing LLVM runner: $RUNNER" >&2
    exit 2
fi
if [[ ! -d "$CASE_ROOT" ]]; then
    echo "[FAIL] Case directory does not exist: $CASE_ROOT" >&2
    exit 2
fi

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/r7-batch.$STAMP"
mkdir -p "$BATCH_DIR/logs"
SUMMARY="$BATCH_DIR/summary.tsv"

# R7 list from 指令用例设计表.md (Ztt v0.6).
R7_CASES=(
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

# Return one matching JSON path. Prefer the canonical examples/<instruction>.json,
# then <instruction>.json / my_<instruction>.json, then the first sorted match.
resolve_case() {
    python3 - "$CASE_ROOT" "$1" <<'PY'
import json
import os
import sys

root, target = sys.argv[1:]
matches = []
for current, dirs, files in os.walk(root):
    dirs[:] = sorted(
        d for d in dirs
        if d not in {".git", "results", "__pycache__"}
        and not d.startswith(("batch.", "r7-batch.", "llvm."))
    )
    for filename in sorted(files):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(current, filename)
        try:
            with open(path, encoding="utf-8") as stream:
                case = json.load(stream)
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if isinstance(case, dict) and case.get("instruction") == target:
            matches.append(os.path.abspath(path))

if not matches:
    raise SystemExit(1)

preferred = [
    os.path.join(root, "examples", target + ".json"),
    os.path.join(root, target + ".json"),
    os.path.join(root, "my_" + target + ".json"),
]
for candidate in preferred:
    candidate = os.path.abspath(candidate)
    if candidate in matches:
        print(candidate)
        raise SystemExit(0)

print(sorted(matches)[0])
PY
}

printf 'INSTRUCTION\tSTATUS\tEXIT_CODE\tCASE_FILE\tREPORT_DIR\tLOG\n' > "$SUMMARY"

PASS_COUNT=0
FAIL_COUNT=0
REVIEW_COUNT=0
MISSING_COUNT=0

printf '%s\n' '========================================'
printf '%s\n' ' LLVM + AME_gem5 R7 Batch Testing'
printf 'Batch directory: %s\n' "$BATCH_DIR"
printf 'Case root:       %s\n' "$CASE_ROOT"
printf 'Total R7 instructions: %s\n' "${#R7_CASES[@]}"
printf '\n'

for INSTRUCTION in "${R7_CASES[@]}"; do
    NAME="$INSTRUCTION"
    LOG="$BATCH_DIR/logs/$NAME.log"
    CASE_FILE="$(resolve_case "$INSTRUCTION" 2>/dev/null || true)"
    REPORT_DIR=""
    RC=0

    printf '%s\n' '----------------------------------------'
    printf '[RUN] %s\n' "$INSTRUCTION"
    printf '%s\n' '----------------------------------------'

    if [[ -z "$CASE_FILE" ]]; then
        STATUS="MISSING"
        RC=127
        MISSING_COUNT=$((MISSING_COUNT + 1))
        printf '[MISSING] No JSON case with instruction="%s" under %s\n' \
            "$INSTRUCTION" "$CASE_ROOT" | tee "$LOG"
    else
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
            '^\[PASS\]|^PASS case|^ACTUAL |^gem5 exit:|^\[FAIL\]|^Report directory:|badaddr_responder|UNRESOLVED' \
            "$LOG" | tail -24 || true
    fi

    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$INSTRUCTION" "$STATUS" "$RC" "$CASE_FILE" "$REPORT_DIR" "$LOG" >> "$SUMMARY"

    printf '\n[%s] %s (exit=%s)\n\n' "$STATUS" "$INSTRUCTION" "$RC"
done

printf '%s\n' '========================================'
printf '%s\n' ' R7 BATCH TEST SUMMARY'
printf '%s\n' '========================================'
printf 'PASS:    %s\n' "$PASS_COUNT"
printf 'FAIL:    %s\n' "$FAIL_COUNT"
printf 'REVIEW:  %s\n' "$REVIEW_COUNT"
printf 'MISSING: %s\n' "$MISSING_COUNT"
printf '\nSummary: %s\n' "$SUMMARY"
printf 'Logs:    %s\n' "$BATCH_DIR/logs"
printf '%s\n' '========================================'

if (( FAIL_COUNT > 0 || REVIEW_COUNT > 0 || MISSING_COUNT > 0 )); then
    exit 1
fi
