#!/usr/bin/env bash
# Run the AME Dialect route for every variation in isa/r7-variations/manifest.json.
# Each variation gets its own evidence directory with case.mlir, lowered.mlir,
# buddy.ll, ame_case.s, program.elf, run.log, actual.txt and target.log.
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run.sh"
ROOT="$(cd "$LAB_DIR/.." && pwd)"
MANIFEST="${ZTT_R7_MANIFEST:-$ROOT/isa/r7-variations/manifest.json}"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results}"

: "${AME_GEM5:?Please configure AME_GEM5}"
[[ -f "$RUNNER" ]] || { echo "[FAIL] Missing runner: $RUNNER" >&2; exit 2; }
[[ -f "$MANIFEST" ]] || { echo "[FAIL] Missing manifest: $MANIFEST" >&2; exit 2; }

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/r7-ame-variations.$STAMP"
mkdir -p "$BATCH_DIR/logs"
SUMMARY="$BATCH_DIR/summary.tsv"
RESULTS_JSON="$BATCH_DIR/results.json"

printf 'VARIANT\tINSTRUCTION\tSTATUS\tEXIT_CODE\tSTAGE\tREPORT_DIR\tTARGET_PC\tCASE_FILE\tLOG\n' > "$SUMMARY"
printf '[\n' > "$RESULTS_JSON"

PASS_COUNT=0; FAIL_COUNT=0; BLOCKED_COUNT=0; first=1

COUNT=$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$MANIFEST")
printf '%s\n' '=================================================='
printf '%s\n' ' AME Dialect R7 Variation Batch (Buddy-MLIR + Ruyi + AME_gem5)'
printf 'Batch:     %s\n' "$BATCH_DIR"
printf 'Manifest:  %s\n' "$MANIFEST"
printf 'Variations: %s\n' "$COUNT"
printf '%s\n' '=================================================='

while IFS=$'\t' read -r FILE INSTRUCTION DESC; do
    [[ -z "$FILE" ]] && continue
    CASE_FILE="$ROOT/isa/r7-variations/$FILE"
    NAME="${FILE%.json}"
    LOG="$BATCH_DIR/logs/$NAME.log"
    REPORT_DIR=""; TARGET_PC=""; RC=0; STAGE="-"

    if [[ ! -f "$CASE_FILE" ]]; then
        STATUS="BLOCKED"; RC=127; STAGE="case-missing"
        printf '[BLOCKED] %s: missing %s\n' "$NAME" "$CASE_FILE" | tee "$LOG"
    else
        # Keep this variation's evidence under the batch directory (requirement 7).
        ZTT_RESULTS="$BATCH_DIR/cases" bash "$RUNNER" case "$CASE_FILE" > "$LOG" 2>&1 || RC=$?
        REPORT_DIR="$(sed -n 's/^Artifacts: //p' "$LOG" | tail -1)"
        TARGET_PC="$(sed -n 's/^Target address: //p' "$LOG" | tail -1)"
        # Host-side independent comparison (writes compare.txt into the report dir).
        HOST_MATCH=1
        if [[ -n "$REPORT_DIR" && -f "$REPORT_DIR/actual.txt" ]]; then
            PYTHONDONTWRITEBYTECODE=1 python3 "$LAB_DIR/compare.py" "$REPORT_DIR" > "$REPORT_DIR/compare.log" 2>&1 || HOST_MATCH=0
        fi
        if [[ "$RC" -eq 0 && "$HOST_MATCH" -eq 1 ]] && grep -Fxq 'PASS case' "$LOG"; then
            STATUS="PASS"; PASS_COUNT=$((PASS_COUNT + 1)); STAGE="gem5"
        elif grep -qE 'case file error|Tool not found|no --lower-ame' "$LOG"; then
            STATUS="BLOCKED"; BLOCKED_COUNT=$((BLOCKED_COUNT + 1)); STAGE="generate"
        elif grep -q 'Expected exactly one' "$LOG"; then
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="target-locate"
        elif [[ -n "$REPORT_DIR" && -f "$REPORT_DIR/buddy.ll" && ! -f "$REPORT_DIR/ame_case.s" ]]; then
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="buddy-llc"
        elif [[ -n "$REPORT_DIR" && -f "$REPORT_DIR/lowered.mlir" && ! -f "$REPORT_DIR/buddy.ll" ]]; then
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="buddy-translate"
        elif [[ -n "$REPORT_DIR" && -f "$REPORT_DIR/case.mlir" && ! -f "$REPORT_DIR/lowered.mlir" ]]; then
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="lower-ame"
        elif [[ -n "$REPORT_DIR" && ! -f "$REPORT_DIR/case.mlir" ]]; then
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="generate"
        else
            STATUS="FAIL"; FAIL_COUNT=$((FAIL_COUNT + 1)); STAGE="gem5"
        fi
        grep -E '^(PASS case|FAIL |UNRESOLVED|BLOCKED|Expected exactly|case file error|gem5_exit|case_exit)' "$LOG" | tail -6 || true
    fi

    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$NAME" "$INSTRUCTION" "$STATUS" "$RC" "$STAGE" "$REPORT_DIR" "$TARGET_PC" "$CASE_FILE" "$LOG" >> "$SUMMARY"

    DESC_JSON=$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1], ensure_ascii=False))' "$DESC")
    [[ $first -eq 1 ]] || printf ',\n' >> "$RESULTS_JSON"; first=0
    python3 - "$NAME" "$INSTRUCTION" "$STATUS" "$RC" "$STAGE" "$REPORT_DIR" "$TARGET_PC" "$DESC_JSON" >> "$RESULTS_JSON" <<'PY'
import json, sys
n, i, s, rc, st, rep, pc, desc = sys.argv[1:9]
rec = {"variant": n, "instruction": i, "status": s, "exit": int(rc), "stage": st,
       "report": rep, "target_pc": pc, "description": json.loads(desc)}
rep_dir = rep
if rep_dir:
    from pathlib import Path
    p = Path(rep_dir)
    for key, fn in (("actual", "actual.txt"), ("target_log", "target.log")):
        f = p / fn
        rec[key] = f.read_text(encoding="utf-8", errors="replace").strip() if f.exists() else None
    w = p / "compare.txt"
    if w.exists():
        rec["compare"] = w.read_text(encoding="utf-8", errors="replace").strip()
print(json.dumps(rec, ensure_ascii=False))
PY
    printf '[%s] %-30s %-20s stage=%s target=%s\n' "$STATUS" "$NAME" "$INSTRUCTION" "$STAGE" "${TARGET_PC:--}"
done < <(python3 -c '
import json, sys
for e in json.load(open(sys.argv[1])):
    print("\t".join([e["file"], e["instruction"], e.get("variant", "")]))
' "$MANIFEST")

printf '\n]\n' >> "$RESULTS_JSON"

printf '%s\n' '=================================================='
printf '%s\n' ' R7 AME DIALECT VARIATION SUMMARY'
printf '%s\n' '=================================================='
printf 'PASS:    %s\n' "$PASS_COUNT"
printf 'FAIL:    %s\n' "$FAIL_COUNT"
printf 'BLOCKED: %s\n' "$BLOCKED_COUNT"
printf '\nSummary: %s\nResults: %s\nLogs:    %s\n' "$SUMMARY" "$RESULTS_JSON" "$BATCH_DIR/logs"
printf '%s\n' '=================================================='

(( FAIL_COUNT == 0 && BLOCKED_COUNT == 0 ))
