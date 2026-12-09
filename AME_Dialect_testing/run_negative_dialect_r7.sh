#!/usr/bin/env bash
# Negative (level-1) AME Dialect probes for Buddy MLIR v0.1.8.
#
# Each probe under mlir/ is an intentionally invalid MLIR module. For every
# probe the script runs the same four compile stages used by the positive R7
# workflow (verify -> lower -> translate -> llc) and records the first stage
# that rejects the input, or the fact that the input survives the whole
# compile chain.
#
# Outcome kinds:
#   DIAG     stage exits non-zero and prints a diagnostic (expected behaviour)
#   SIGNAL   stage dies from a signal (segfault / abort) instead of reporting
#            a diagnostic: tool-chain robustness defect
#   ACCEPT   every stage exits 0: the input is not rejected at compile time
#
# This is a compile-only run. "ACCEPT" says nothing about whether gem5 would
# trap on the generated code.
set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROBE_ROOT="$PROJECT_ROOT/Negative_AME_Dialect_Probes"
MLIR_ROOT="${NEG_MLIR_ROOT:-$PROBE_ROOT/mlir}"
MANIFEST="${NEG_MANIFEST:-$PROBE_ROOT/manifest.tsv}"
RESULTS_ROOT="${NEG_RESULTS:-$PROJECT_ROOT/results}"
POSITIVE_BASELINE="${NEG_POSITIVE_BASELINE:-$PROJECT_ROOT/R7_Manual_AME_Dialect_Probes/mlir/6.025_mcolgather_ew.mlir}"

BUDDY_BIN="${BUDDY_BIN:-$HOME/AME_Dialect_env/buddy-v0.1.8/bin}"
BUDDY_MATTR="${BUDDY_MATTR:-+m,+xame,+xame-gem5}"
LLC_TIMEOUT="${BUDDY_LLC_TIMEOUT:-60s}"

LOWER_PASSES=(
    --lower-ame
    --expand-strided-metadata
    --convert-arith-to-llvm
    --finalize-memref-to-llvm
    --convert-func-to-llvm=use-bare-ptr-memref-call-conv
    --reconcile-unrealized-casts
)

fail_setup() {
    echo "[FAIL] $*" >&2
    exit 2
}

for tool in buddy-opt buddy-translate buddy-llc; do
    [[ -x "$BUDDY_BIN/$tool" ]] || fail_setup "Cannot execute $BUDDY_BIN/$tool (check BUDDY_BIN)"
done
[[ -d "$MLIR_ROOT" ]] || fail_setup "Probe directory not found: $MLIR_ROOT"
[[ -f "$MANIFEST" ]] || fail_setup "Manifest not found: $MANIFEST"
[[ -f "$POSITIVE_BASELINE" ]] || fail_setup "Positive baseline not found: $POSITIVE_BASELINE"
for cmd in timeout awk; do
    command -v "$cmd" >/dev/null 2>&1 || fail_setup "$cmd not found"
done

# Crash signals reported by the shell as 128+N.
signal_name() {
    case "$1" in
        134) echo SIGABRT ;;
        139) echo SIGSEGV ;;
        136) echo SIGFPE ;;
        137) echo SIGKILL ;;
        124) echo TIMEOUT ;;
        *) echo "SIGNAL_$1" ;;
    esac
}

# Classify one completed stage from its exit code.
classify_rc() {
    local rc="$1"
    if (( rc == 0 )); then
        echo OK
    elif (( rc == 124 )); then
        echo TIMEOUT
    elif (( rc > 128 )); then
        echo "SIGNAL:$(signal_name "$rc")"
    else
        echo DIAG
    fi
}

# Pick the first diagnostic line from a log.
first_diag() {
    grep -m1 -E '(^|: )error:|LLVM ERROR|Assertion|Stack dump' "$1" 2>/dev/null | sed -E 's/^[^:]*\/(N[0-9]+[^:]*):/\1:/'
}

mkdir -p "$RESULTS_ROOT" || fail_setup "Cannot create results directory: $RESULTS_ROOT"
STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/negative-dialect-r7.$STAMP"
mkdir -p "$BATCH_DIR" || fail_setup "Cannot create $BATCH_DIR"
SUMMARY="$BATCH_DIR/summary.tsv"
printf 'ID\tCATEGORY\tOUTCOME\tFIRST_REJECT_STAGE\tKIND\tEXIT\tDIAGNOSTIC\tPROBE\n' > "$SUMMARY"

echo "Buddy bin: $BUDDY_BIN"
echo "Results:  $BATCH_DIR"

# Positive control: the unmodified probe must pass all four stages. If it does
# not, the negative results below cannot be trusted.
echo "------------------------------------------------------------"
echo "[CTRL] positive baseline $(basename "$POSITIVE_BASELINE")"
CTRL_DIR="$BATCH_DIR/00.positive_control"
mkdir -p "$CTRL_DIR"
ctrl_ok=1
if "$BUDDY_BIN/buddy-opt" "$POSITIVE_BASELINE" -o "$CTRL_DIR/verify.mlir" >"$CTRL_DIR/verify.log" 2>&1 \
    && "$BUDDY_BIN/buddy-opt" "$POSITIVE_BASELINE" "${LOWER_PASSES[@]}" -o "$CTRL_DIR/lowered.mlir" >"$CTRL_DIR/lower.log" 2>&1 \
    && "$BUDDY_BIN/buddy-translate" --buddy-to-llvmir "$CTRL_DIR/lowered.mlir" -o "$CTRL_DIR/buddy.ll" >"$CTRL_DIR/translate.log" 2>&1; then
    (
        ulimit -c 0
        timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" "$CTRL_DIR/buddy.ll" \
            -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
            -mattr="$BUDDY_MATTR" -o "$CTRL_DIR/out.s" >"$CTRL_DIR/llc.log" 2>&1
    )
    rc=$?
    if (( rc == 0 )) && grep -q 'mcolgather.ew' "$CTRL_DIR/out.s"; then
        echo "[PASS] baseline passes verify/lower/translate/llc"
    else
        ctrl_ok=0
        echo "[FAIL] baseline llc stage rc=$rc"
    fi
else
    ctrl_ok=0
    echo "[FAIL] baseline verify/lower/translate stage"
    tail -20 "$CTRL_DIR/verify.log" "$CTRL_DIR/lower.log" "$CTRL_DIR/translate.log" 2>/dev/null
fi
if (( ctrl_ok == 0 )); then
    printf 'CTRL\tbaseline\tTOOLCHAIN_BROKEN\t-\t-\t-\t-\t-\n' >> "$SUMMARY"
    echo "[FAIL] Aborting: positive baseline does not pass the compile chain"
    exit 2
fi
printf 'CTRL\tbaseline\tACCEPT\t-\t-\t0\t-\t%s\n' "$POSITIVE_BASELINE" >> "$SUMMARY"

index=0
while IFS=$'\t' read -r id category expect_stage expect_kind description; do
    [[ -z "$id" ]] && continue
    [[ "$id" == "id" && "$category" == "category" ]] && continue
    index=$((index + 1))

    probe="$MLIR_ROOT/$id"*.mlir
    probe=( $probe )
    if (( ${#probe[@]} != 1 )); then
        printf '%s\t%s\tMISSING_PROBE\t-\t-\t-\t-\t-\n' "$id" "$category" >> "$SUMMARY"
        echo "[$id] MISSING: expected exactly one probe file"
        continue
    fi
    probe="${probe[0]}"
    out="$BATCH_DIR/$(printf '%02d' "$index").$id"
    mkdir -p "$out"

    echo "------------------------------------------------------------"
    echo "[$id] $category: $description"
    echo "       $(basename "$probe")"

    stage=verify
    kind=-
    exit_code=-
    diag=-

    # Stage 1: parse + verify.
    "$BUDDY_BIN/buddy-opt" "$probe" -o "$out/verify.mlir" >"$out/verify.log" 2>&1
    rc=$?
    exit_code=$rc
    kind=$(classify_rc "$rc")
    if [[ "$kind" != OK ]]; then
        stage=verify
    else
        # Stage 2: lower.
        stage=lower
        "$BUDDY_BIN/buddy-opt" "$probe" "${LOWER_PASSES[@]}" -o "$out/lowered.mlir" >"$out/lower.log" 2>&1
        rc=$?
        exit_code=$rc
        kind=$(classify_rc "$rc")
    fi

    if [[ "$kind" == OK ]]; then
        # Stage 3: translate to LLVM IR.
        stage=translate
        "$BUDDY_BIN/buddy-translate" --buddy-to-llvmir "$out/lowered.mlir" -o "$out/buddy.ll" >"$out/translate.log" 2>&1
        rc=$?
        exit_code=$rc
        kind=$(classify_rc "$rc")
    fi

    if [[ "$kind" == OK ]]; then
        # Stage 4: code generation.
        stage=llc
        (
            ulimit -c 0
            timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" "$out/buddy.ll" \
                -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
                -mattr="$BUDDY_MATTR" -o "$out/out.s" >"$out/llc.log" 2>&1
        )
        rc=$?
        exit_code=$rc
        kind=$(classify_rc "$rc")
    fi

    if [[ "$kind" == OK ]]; then
        outcome=ACCEPT
        stage=-
        diag=-
        echo "       ACCEPT: survives verify/lower/translate/llc"
        grep -nE 'msettyp|mls\.rm|mss\.rm|mcol[a-z]+\.|mrow[a-z]+\.' "$out/out.s" | sed 's/^/         /' || true
    elif [[ "$kind" == TIMEOUT ]]; then
        outcome=TIMEOUT
        diag="$LLC_TIMEOUT buddy-llc timeout"
        echo "       TIMEOUT at $stage"
    elif [[ "$kind" == SIGNAL:* ]]; then
        outcome=SIGNAL
        diag=$(first_diag "$out/$stage.log")
        echo "       SIGNAL at $stage (${kind#SIGNAL:}) :: $diag"
    else
        outcome=DIAG
        diag=$(first_diag "$out/$stage.log")
        echo "       DIAG at $stage :: $diag"
    fi

    if [[ "$expect_kind" == "-" ]]; then
        verdict=INFO
    elif [[ "$outcome" == "$expect_kind" && ( "$expect_stage" == "-" || "$expect_stage" == "$stage" ) ]]; then
        verdict=AS_EXPECTED
    else
        verdict=UNEXPECTED
    fi
    echo "       -> $outcome ($verdict)"

    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$id" "$category" "$outcome" "$stage" "$kind" "$exit_code" "${diag//$'\t'/ }" "$probe" >> "$SUMMARY"
done < "$MANIFEST"

echo "============================================================"
echo " NEGATIVE AME DIALECT (compile chain) SUMMARY"
echo "============================================================"
awk -F'\t' 'NR>1 && $1!="CTRL" { n++; o[$3]++ }
    END { printf "Total=%d DIAG=%d SIGNAL=%d ACCEPT=%d TIMEOUT=%d\n", n, o["DIAG"], o["SIGNAL"], o["ACCEPT"], o["TIMEOUT"] }' "$SUMMARY"
echo "Summary: $SUMMARY"
echo "Results: $BATCH_DIR"
echo "============================================================"
exit 0
