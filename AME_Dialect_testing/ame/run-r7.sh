#!/usr/bin/env bash
# Run the AME Dialect route for each of the 20 R7 instructions and summarize.
# Case files are discovered by their top-level JSON "instruction" field under
# ZTT_R7_CASE_DIR (default: the isa/ tree), preferring isa/examples/<name>.json.
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run.sh"
CASE_ROOT="${ZTT_R7_CASE_DIR:-$(cd "$LAB_DIR/.." && pwd)/isa}"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results}"

: "${AME_GEM5:?Please configure AME_GEM5}"

for tool in "$RUNNER"; do
    [[ -f "$tool" ]] || { echo "[FAIL] Missing runner: $tool" >&2; exit 2; }
done
[[ -d "$CASE_ROOT" ]] || { echo "[FAIL] Case directory does not exist: $CASE_ROOT" >&2; exit 2; }

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/r7-ame-batch.$STAMP"
mkdir -p "$BATCH_DIR/logs"
SUMMARY="$BATCH_DIR/summary.tsv"

R7_CASES=(
    "mcolgather.ew" "mcolid.ew" "mcolshift.ew.x" "mcolunzip.ew" "mcolzip.ew"
    "mreduceadd.col" "mreduceadd.row" "mreducemax.col" "mreducemax.row"
    "mreducemin.col" "mreducemin.row" "mrowgather.ew" "mrowid.ew"
    "mrowshift.ew.x" "mrowunzip.ew" "mrowzip.ew" "mrowscatadd.ew"
    "mcolscatadd.ew" "mrowscatmax.ew" "mcolscatmax.ew"
)

resolve_case() {
    python3 - "$CASE_ROOT" "$1" <<'PY'
import json, os, sys
root, target = sys.argv[1:]
matches = []
for current, dirs, files in os.walk(root):
    dirs[:] = sorted(d for d in dirs
                     if d not in {".git", "results", "__pycache__"}
                     and not d.startswith(("batch.", "r7-batch.", "llvm.", "ame.", "r7-ame-batch.")))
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
if matches:
    print(sorted(matches)[0])
    raise SystemExit(0)
raise SystemExit(1)
PY
}

printf 'INSTRUCTION\tSTATUS\tEXIT_CODE\tCASE_FILE\tREPORT_DIR\tTARGET_PC\tLOG\n' > "$SUMMARY"

PASS_COUNT=0; FAIL_COUNT=0; MISSING_COUNT=0

printf '%s\n' '========================================'
printf '%s\n' ' AME Dialect (Buddy-MLIR) + Ruyi + AME_gem5 R7 Batch'
printf 'Batch directory: %s\n' "$BATCH_DIR"
printf 'Case root:       %s\n' "$CASE_ROOT"
printf 'Total R7 instructions: %s\n' "${#R7_CASES[@]}"
printf '\n'

for INSTRUCTION in "${R7_CASES[@]}"; do
    LOG="$BATCH_DIR/logs/$INSTRUCTION.log"
    CASE_FILE="$(resolve_case "$INSTRUCTION" 2>/dev/null || true)"
    REPORT_DIR=""; TARGET_PC=""; RC=0

    if [[ -z "$CASE_FILE" ]]; then
        STATUS="MISSING"; RC=127; MISSING_COUNT=$((MISSING_COUNT + 1))
        printf '[MISSING] No JSON case with instruction="%s" under %s\n' "$INSTRUCTION" "$CASE_ROOT" | tee "$LOG"
    else
        if bash "$RUNNER" case "$CASE_FILE" > "$LOG" 2>&1; then
            RC=0
        else
            RC=$?
        fi
        REPORT_DIR="$(sed -n 's/^Artifacts: //p' "$LOG" | tail -1)"
        TARGET_PC="$(sed -n 's/^Target address: //p' "$LOG" | tail -1)"
        if [[ "$RC" -eq 0 ]] && grep -Fxq 'PASS case' "$LOG"; then
            STATUS="PASS"; PASS_COUNT=$((PASS_COUNT + 1))
        else
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1))
        fi
        grep -E '^(PASS case|FAIL |UNRESOLVED|ACTUAL amestatus|Expected exactly|gem5_exit|case_exit)' "$LOG" | tail -8 || true
    fi

    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$INSTRUCTION" "$STATUS" "$RC" "$CASE_FILE" "$REPORT_DIR" "$TARGET_PC" "$LOG" >> "$SUMMARY"
    printf '[%s] %s (exit=%s) target=%s\n\n' "$STATUS" "$INSTRUCTION" "$RC" "${TARGET_PC:--}"
done

printf '%s\n' '========================================'
printf '%s\n' ' R7 AME DIALECT BATCH SUMMARY'
printf '%s\n' '========================================'
printf 'PASS:    %s\n' "$PASS_COUNT"
printf 'FAIL:    %s\n' "$FAIL_COUNT"
printf 'MISSING: %s\n' "$MISSING_COUNT"
printf '\nSummary: %s\n' "$SUMMARY"
printf 'Logs:    %s\n' "$BATCH_DIR/logs"
printf '%s\n' '========================================'

(( FAIL_COUNT == 0 && MISSING_COUNT == 0 ))
