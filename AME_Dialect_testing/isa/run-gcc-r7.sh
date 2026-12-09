#!/usr/bin/env bash
set -uo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$LAB_DIR/run-gcc.sh"

CASE_ROOTS=(
    "$LAB_DIR/examples"
    "$LAB_DIR/r7-variations"
)

AME_GEM5="${AME_GEM5:-$HOME/AME_gem5-ztt}"
RESULTS_ROOT="${ZTT_RESULTS:-$LAB_DIR/results}"
export AME_GEM5

if [[ ! -f "$RUNNER" ]]; then
    echo "[FAIL] Missing GCC runner: $RUNNER"
    exit 2
fi

for root in "${CASE_ROOTS[@]}"; do
    [[ -d "$root" ]] || {
        echo "[FAIL] Missing case directory: $root"
        exit 2
    }
done

mkdir -p "$RESULTS_ROOT"
RESULTS_ROOT="$(cd "$RESULTS_ROOT" && pwd)"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/gcc-r7-batch.$STAMP"

mkdir -p "$BATCH_DIR/logs" \
         "$BATCH_DIR/inputs" \
         "$BATCH_DIR/reports"

SUMMARY="$BATCH_DIR/summary.tsv"
MANIFEST="$BATCH_DIR/cases.tsv"

# Discover exactly the intended R7 cases.
if ! python3 - "$BATCH_DIR/inputs" "$MANIFEST" \
    "${CASE_ROOTS[@]}" <<'PY'
import json
import re
import sys
from pathlib import Path
from collections import Counter

out = Path(sys.argv[1])
manifest = Path(sys.argv[2])
roots = [Path(x) for x in sys.argv[3:]]

allowed = {
    "mcolgather.ew",
    "mcolid.ew",
    "mcolshift.ew.x",
    "mcolunzip.ew",
    "mcolzip.ew",
    "mreduceadd.col",
    "mreduceadd.row",
    "mreducemax.col",
    "mreducemax.row",
    "mreducemin.col",
    "mreducemin.row",
    "mrowgather.ew",
    "mrowid.ew",
    "mrowshift.ew.x",
    "mrowunzip.ew",
    "mrowzip.ew",
    "mrowscatadd.ew",
    "mcolscatadd.ew",
    "mrowscatmax.ew",
    "mcolscatmax.ew",
}

entries = []
seen = {}

for root in roots:
    root_count = 0

    for path in sorted(root.rglob("*.json")):

        # manifest.json is an index, not an independent test case.
        if path.name == "manifest.json":
            print(f"[SKIP MANIFEST] {path}")
            continue

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"[SKIP] {path}: {e}")
            continue

        if isinstance(data, dict) and isinstance(
            data.get("instruction"), str
        ):
            items = [(path.stem, data)]

        elif isinstance(data, dict) and isinstance(
            data.get("cases"), list
        ):
            items = [
                (item.get("name", f"{path.stem}.{i+1:03d}"), item)
                for i, item in enumerate(data["cases"])
                if isinstance(item, dict)
            ]

        elif isinstance(data, list):
            items = [
                (item.get("name", f"{path.stem}.{i+1:03d}"), item)
                for i, item in enumerate(data)
                if isinstance(item, dict)
            ]

        else:
            continue

        for label, case in items:
            instruction = case.get("instruction")

            if instruction not in allowed:
                continue

            name = str(label)
            slug = re.sub(
                r"[^A-Za-z0-9_.-]+", "_", name
            ).strip("._") or "case"

            if slug in seen:
                print(f"[DUPLICATE] {slug}")
                print(f"  First:  {seen[slug]}")
                print(f"  Second: {path}")
                raise SystemExit(2)

            seen[slug] = path

            case = dict(case)
            case.pop("name", None)
            case.pop("id", None)

            case_file = out / f"{slug}.json"
            case_file.write_text(
                json.dumps(case, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8"
            )

            entries.append((slug, instruction, case_file))
            root_count += 1

    print(f"[SCAN] {root}: {root_count} R7 cases")

counts = Counter(insn for _, insn, _ in entries)
missing = sorted(allowed - set(counts))

print("\n========== R7 Case Coverage ==========")
for insn in sorted(allowed):
    print(f"{insn:24s} {counts[insn]}")

if missing:
    print("\n[FAIL] Missing R7 instructions:")
    for insn in missing:
        print("[MISSING]", insn)
    raise SystemExit(2)

if len(entries) != 40:
    print(f"\n[FAIL] Expected 40 cases, found {len(entries)}")
    raise SystemExit(2)

with manifest.open("w", encoding="utf-8") as f:
    f.write("CASE\tINSTRUCTION\tJSON_PATH\n")
    for name, insn, path in entries:
        f.write(f"{name}\t{insn}\t{path}\n")

print("\n[PASS] Exactly 40 R7 cases discovered")
PY
then
    echo "[FAIL] R7 case discovery failed"
    exit 2
fi

printf 'CASE\tINSTRUCTION\tSTATUS\tEXIT_CODE\tREPORT_DIR\tLOG\n' \
    > "$SUMMARY"

CASE_COUNT=$(($(wc -l < "$MANIFEST") - 1))

if [[ "${ZTT_DRY_RUN:-0}" == 1 ]]; then
    echo "[PASS] Discovery-only check"
    echo "Total cases: $CASE_COUNT"
    echo "Manifest: $MANIFEST"
    exit 0
fi

PASS_COUNT=0
FAIL_COUNT=0
REVIEW_COUNT=0

echo
echo "========================================"
echo " GCC + AME_gem5 R7 Batch Testing"
echo "========================================"
echo "Batch directory: $BATCH_DIR"
echo "Total cases: $CASE_COUNT"
echo

while IFS=$'\t' read -r NAME INSN CASE_FILE; do

    LOG="$BATCH_DIR/logs/$NAME.log"

    echo "----------------------------------------"
    echo "[RUN] $NAME"
    echo "[INFO] Instruction: $INSN"
    echo "----------------------------------------"

    if ZTT_RESULTS="$BATCH_DIR/reports" \
        bash "$RUNNER" case "$CASE_FILE" > "$LOG" 2>&1; then
        RC=0
    else
        RC=$?
    fi

    REPORT_DIR="$(sed -n \
        's/^Report directory: //p' "$LOG" | tail -1)"

    if [[ "$RC" -eq 0 ]]; then
        STATUS="PASS"
        PASS_COUNT=$((PASS_COUNT + 1))
    elif grep -q "UNRESOLVED" "$LOG"; then
        STATUS="REVIEW"
        REVIEW_COUNT=$((REVIEW_COUNT + 1))
    else
        STATUS="FAIL"
        FAIL_COUNT=$((FAIL_COUNT + 1))
    fi

    grep -E \
      '^\[PASS\]|^PASS case|^ACTUAL |^gem5 exit:|^\[FAIL\]|UNRESOLVED|Report directory:' \
      "$LOG" | tail -20 || true

    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$NAME" "$INSN" "$STATUS" "$RC" \
        "$REPORT_DIR" "$LOG" >> "$SUMMARY"

    echo
    echo "[$STATUS] $NAME (exit=$RC)"
    echo

done < <(tail -n +2 "$MANIFEST")

echo "========================================"
echo " GCC R7 BATCH TEST SUMMARY"
echo "========================================"
echo "PASS:   $PASS_COUNT"
echo "FAIL:   $FAIL_COUNT"
echo "REVIEW: $REVIEW_COUNT"
echo "TOTAL:  $CASE_COUNT"
echo
echo "Summary: $SUMMARY"
echo "Manifest: $MANIFEST"
echo "Logs:    $BATCH_DIR/logs"
echo "Reports: $BATCH_DIR/reports"
echo "========================================"

if (( FAIL_COUNT > 0 || REVIEW_COUNT > 0 )); then
    exit 1
fi
